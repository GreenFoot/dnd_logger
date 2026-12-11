"""Voice profiles: per-campaign reference clips of each player's voice.

The clips are turned into voiceprints by :mod:`voiceprint`, which names the lines of a
transcript after the player whose voice they match. They are stored per campaign in
``voices/`` (not synced to Drive: they depend on the local microphone and room, and they are
recordings of other people's voices).
"""

import json
import logging
import os
import re

import numpy as np
import soundfile as sf

from .utils import active_campaign_dir, ensure_dir

log = logging.getLogger("dndlogger.voices")

PROFILE_SR = 16000  # sample rate of stored clips
MIN_SPEECH_SECONDS = 3.0  # below this, a recorded clip is rejected as too short
STORED_CLIP_SECONDS = 20.0  # speech kept when saving a clip taken from a session recording

_FRAME_SECONDS = 0.05
_SPEECH_RMS = 0.01  # same threshold as the recorder's silence detection

_INDEX_FILE = "profiles.json"


# ── Audio helpers ─────────────────────────────────────────


def to_mono_int16(data: np.ndarray) -> np.ndarray:
    """Return a 1-D int16 array, averaging channels when there are several.

    Args:
        data: Audio samples, 1-D or (frames, channels), int16 or float in [-1, 1].

    Returns:
        Mono int16 samples.
    """
    if data.ndim == 2:
        data = data.mean(axis=1) if data.shape[1] > 1 else data[:, 0]
    if data.dtype == np.int16:
        return data
    if np.issubdtype(data.dtype, np.floating):
        return np.clip(data * 32767.0, -32768, 32767).astype(np.int16)
    return data.astype(np.int16)


def resample(samples: np.ndarray, sr_from: int, sr_to: int) -> np.ndarray:
    """Resample short mono int16 audio (voice clips, transcription lines) in the frequency domain.

    Cutting or padding the spectrum gives a band-limited result, without the aliasing
    that plain interpolation produces when downsampling. The whole clip is transformed
    at once, so this is meant for clips of seconds to a few minutes, not full sessions.

    Args:
        samples: Mono int16 samples.
        sr_from: Current sample rate.
        sr_to: Target sample rate.

    Returns:
        Mono int16 samples at ``sr_to``.
    """
    if sr_from == sr_to or len(samples) == 0:
        return samples
    n_in = len(samples)
    n_out = int(round(n_in * sr_to / sr_from))
    spectrum = np.fft.rfft(samples.astype(np.float64))
    n_bins = n_out // 2 + 1
    if n_bins <= len(spectrum):
        spectrum = spectrum[:n_bins]
    else:
        spectrum = np.concatenate([spectrum, np.zeros(n_bins - len(spectrum), dtype=spectrum.dtype)])
    out = np.fft.irfft(spectrum, n_out) * (n_out / n_in)
    return np.clip(np.round(out), -32768, 32767).astype(np.int16)


def _voiced_frames(samples: np.ndarray, sr: int) -> np.ndarray:
    """Return a boolean array telling which 50 ms frames contain speech."""
    frame = max(1, int(sr * _FRAME_SECONDS))
    n = len(samples) // frame
    if n == 0:
        return np.zeros(0, dtype=bool)
    frames = samples[: n * frame].astype(np.float32).reshape(n, frame) / 32768.0
    rms = np.sqrt(np.mean(frames**2, axis=1))
    return rms >= _SPEECH_RMS


def speech_seconds(samples: np.ndarray, sr: int) -> float:
    """Return how many seconds of the clip contain speech.

    Args:
        samples: Mono int16 samples.
        sr: Sample rate.

    Returns:
        Seconds of voiced audio.
    """
    return float(np.count_nonzero(_voiced_frames(samples, sr))) * _FRAME_SECONDS


def best_speech_window(samples: np.ndarray, sr: int, seconds: float) -> np.ndarray:
    """Return the ``seconds``-long part of the clip that holds the most speech.

    Shorter clips are returned whole, minus leading and trailing silence.

    Args:
        samples: Mono int16 samples.
        sr: Sample rate.
        seconds: Length of the window to keep.

    Returns:
        The selected samples.
    """
    voiced = _voiced_frames(samples, sr)
    frame = max(1, int(sr * _FRAME_SECONDS))
    if not voiced.any():
        return samples[: int(seconds * sr)]
    first = int(np.argmax(voiced))
    last = len(voiced) - int(np.argmax(voiced[::-1]))
    width = int(seconds / _FRAME_SECONDS)
    if last - first <= width:
        return samples[first * frame : last * frame]
    counts = np.convolve(voiced[first:last].astype(np.int32), np.ones(width, dtype=np.int32), mode="valid")
    start = first + int(np.argmax(counts))
    return samples[start * frame : (start + width) * frame]


def load_audio_mono(path: str, max_seconds: float | None = None) -> tuple[np.ndarray, int]:
    """Read an audio file as mono int16 at its own sample rate, optionally only its beginning.

    The file is read in blocks, so stereo sessions are never held twice in memory.

    Args:
        path: Audio file path.
        max_seconds: Read at most this many seconds from the start, or everything if None.

    Returns:
        ``(samples, sample_rate)``.
    """
    sr = sf.info(path).samplerate
    frames = -1 if max_seconds is None else int(max_seconds * sr)
    parts = [
        to_mono_int16(block)
        for block in sf.blocks(path, blocksize=sr * 30, frames=frames, dtype="int16", always_2d=True)
    ]
    return (np.concatenate(parts) if parts else np.zeros(0, dtype=np.int16)), sr


# ── Profile storage ───────────────────────────────────────


def voices_dir(cfg: dict) -> str:
    """Return the active campaign's voice profile directory, creating it if needed."""
    return ensure_dir(os.path.join(active_campaign_dir(cfg), "voices"))


def _index_path(cfg: dict) -> str:
    return os.path.join(voices_dir(cfg), _INDEX_FILE)


def _read_index(cfg: dict) -> list[dict]:
    path = _index_path(cfg)
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return [p for p in data if isinstance(p, dict) and p.get("name") and p.get("file")]
    except (json.JSONDecodeError, OSError):
        log.warning("Unreadable voice profile index: %s", path)
        return []


def _write_index(cfg: dict, profiles: list[dict]) -> None:
    with open(_index_path(cfg), "w", encoding="utf-8") as f:
        json.dump(profiles, f, indent=2, ensure_ascii=False)


def _slug(name: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_").lower()
    return slug or "player"


def load_profiles(cfg: dict) -> list[dict]:
    """Return the active campaign's voice profiles whose clip still exists.

    Args:
        cfg: App config.

    Returns:
        Profiles in the order they were saved, as ``{"name": str, "file": str, "seconds": float}``.
    """
    folder = voices_dir(cfg)
    return [p for p in _read_index(cfg) if os.path.exists(os.path.join(folder, p["file"]))]


def profile_path(cfg: dict, profile: dict) -> str:
    """Return the absolute path of a profile's clip."""
    return os.path.join(voices_dir(cfg), profile["file"])


def save_profile(cfg: dict, name: str, samples: np.ndarray, sr: int) -> dict:
    """Store a player's reference clip, replacing any previous clip for the same name.

    Args:
        cfg: App config.
        name: Player name shown in transcripts.
        samples: Mono int16 samples.
        sr: Sample rate of ``samples``.

    Returns:
        The saved profile entry.
    """
    name = name.strip()
    clip = resample(samples, sr, PROFILE_SR)
    profiles = _read_index(cfg)
    existing = next((p for p in profiles if p["name"].casefold() == name.casefold()), None)
    used = {p["file"] for p in profiles if p is not existing}
    filename = existing["file"] if existing else f"{_slug(name)}.wav"
    i = 2
    while filename in used:
        filename = f"{_slug(name)}_{i}.wav"
        i += 1
    sf.write(os.path.join(voices_dir(cfg), filename), clip, PROFILE_SR, subtype="PCM_16")

    entry = {"name": name, "file": filename, "seconds": round(len(clip) / PROFILE_SR, 1)}
    if existing:
        profiles[profiles.index(existing)] = entry
    else:
        profiles.append(entry)
    _write_index(cfg, profiles)
    log.info("Voice profile saved: %s (%.1fs)", name, entry["seconds"])
    return entry


def delete_profile(cfg: dict, name: str) -> None:
    """Remove a player's profile and its clip.

    Args:
        cfg: App config.
        name: Player name.
    """
    profiles = _read_index(cfg)
    kept = []
    for p in profiles:
        if p["name"].casefold() == name.casefold():
            try:
                os.remove(os.path.join(voices_dir(cfg), p["file"]))
            except OSError:
                pass
        else:
            kept.append(p)
    _write_index(cfg, kept)


def load_profile_audio(cfg: dict, profile: dict) -> np.ndarray:
    """Return a profile's clip as mono int16 samples at ``PROFILE_SR``."""
    samples, sr = load_audio_mono(profile_path(cfg, profile))
    return resample(samples, sr, PROFILE_SR)


# ── Clips from a recording ────────────────────────────


def clip_from_segments(samples: np.ndarray, sr: int, segments: list[dict]) -> np.ndarray:
    """Build a reference clip from one speaker's segments of a session recording.

    Segments are used in the order given (most typical of the voice first), with their
    edges trimmed (where crosstalk is most likely), until ``STORED_CLIP_SECONDS`` of audio
    is collected.

    Args:
        samples: Mono int16 session audio.
        sr: Sample rate of ``samples``.
        segments: That speaker's segments, times in seconds relative to ``samples``.

    Returns:
        Mono int16 clip (empty when the segments hold no audio).
    """
    edge = 0.15
    gap = np.zeros(int(0.3 * sr), dtype=np.int16)
    parts = []
    total = 0.0
    for seg in segments:
        start = int((seg["start"] + edge) * sr)
        end = int((seg["end"] - edge) * sr)
        if end - start < int(0.5 * sr):
            continue
        piece = samples[start:end]
        if parts:
            parts.append(gap)
        parts.append(piece)
        total += len(piece) / sr
        if total >= STORED_CLIP_SECONDS:
            break
    return np.concatenate(parts) if parts else np.zeros(0, dtype=np.int16)
