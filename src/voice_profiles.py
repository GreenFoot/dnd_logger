"""Voice profiles: per-campaign reference clips that turn diarized speaker ids into names.

Mistral's diarization only returns anonymous ids (``speaker_1``, ``speaker_2``...) numbered
in order of first appearance, and each request is diarized on its own. To get names, a short
calibration track made of every player's reference clip is prepended to each uploaded chunk.
The ids the API gives to the calibration part are matched to the players who recorded it,
then the calibration segments are dropped and the remaining ids are replaced with names.
Because the calibration always comes first, ids stay consistent from one chunk to the next.

Clips are stored per campaign in ``voices/`` (not synced to Drive: they depend on the local
microphone and room, and they are recordings of other people's voices).
"""

import json
import logging
import os
import re
from dataclasses import dataclass, field

import numpy as np
import soundfile as sf

from .utils import active_campaign_dir, ensure_dir

log = logging.getLogger("dndlogger.voices")

PROFILE_SR = 16000  # sample rate of stored clips and of the calibration track
CLIP_SECONDS = 6.0  # speech kept from each player's clip in the calibration track
GAP_SECONDS = 1.0  # silence between two players in the calibration track
TAIL_SECONDS = 2.0  # silence between the calibration track and the session audio
MIN_SPEECH_SECONDS = 3.0  # below this, a recorded clip is rejected as too short
STORED_CLIP_SECONDS = 12.0  # speech kept when saving a clip taken from a session recording

_FRAME_SECONDS = 0.05
_SPEECH_RMS = 0.01  # same threshold as the recorder's silence detection
_AMBIGUOUS_RATIO = 0.3  # a speaker id whose 2nd best player has this share of the best is ambiguous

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
    """Resample short mono int16 audio (voice clips, calibration track) in the frequency domain.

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
        Profiles in calibration order, as ``{"name": str, "file": str, "seconds": float}``.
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


# ── Calibration track ─────────────────────────────────────


@dataclass
class Calibration:
    """The calibration track prepended to each chunk, and where each player speaks in it.

    Attributes:
        audio: Mono int16 samples at ``PROFILE_SR``, trailing silence included.
        windows: ``(name, start, end)`` in seconds for each player's clip.
        duration: Length of ``audio`` in seconds; the session audio starts here.
    """

    audio: np.ndarray
    windows: list[tuple[str, float, float]] = field(default_factory=list)
    duration: float = 0.0


def build_calibration(cfg: dict) -> Calibration | None:
    """Assemble the calibration track from the active campaign's voice profiles.

    Args:
        cfg: App config.

    Returns:
        The calibration, or None when no usable profile exists.
    """
    parts = []
    windows = []
    pos = 0
    gap = np.zeros(int(GAP_SECONDS * PROFILE_SR), dtype=np.int16)
    for profile in load_profiles(cfg):
        try:
            clip = best_speech_window(load_profile_audio(cfg, profile), PROFILE_SR, CLIP_SECONDS)
        except Exception:  # pylint: disable=broad-except
            log.exception("Skipping unreadable voice clip for %s", profile["name"])
            continue
        if len(clip) == 0:
            continue
        if parts:
            parts.append(gap)
            pos += len(gap)
        windows.append((profile["name"], pos / PROFILE_SR, (pos + len(clip)) / PROFILE_SR))
        parts.append(clip)
        pos += len(clip)
    if not windows:
        return None
    parts.append(np.zeros(int(TAIL_SECONDS * PROFILE_SR), dtype=np.int16))
    audio = np.concatenate(parts)
    return Calibration(audio=audio, windows=windows, duration=len(audio) / PROFILE_SR)


def prepend_calibration(src_path: str, calibration: Calibration, dest_path: str) -> None:
    """Write ``dest_path`` as the calibration track followed by the audio of ``src_path``.

    The source is streamed in blocks so long chunks never sit in memory, and it is
    mixed down to mono (diarization does not need stereo).

    Args:
        src_path: Chunk to transcribe.
        calibration: Calibration track to put in front.
        dest_path: FLAC file to create.
    """
    sr = sf.info(src_path).samplerate
    with sf.SoundFile(dest_path, mode="w", samplerate=sr, channels=1, format="FLAC", subtype="PCM_16") as out:
        out.write(resample(calibration.audio, PROFILE_SR, sr))
        for block in sf.blocks(src_path, blocksize=sr * 30, dtype="int16", always_2d=True):
            out.write(to_mono_int16(block))


def is_calibration_segment(segment: dict, calibration: Calibration) -> bool:
    """Return True if a transcribed segment belongs to the calibration track.

    Args:
        segment: Segment dict with ``start`` and ``end`` in seconds.
        calibration: The calibration that was prepended.

    Returns:
        True when the middle of the segment lies before the session audio.
    """
    middle = (segment["start"] + segment["end"]) / 2
    return middle < calibration.duration - TAIL_SECONDS / 2


def map_speakers(segments: list[dict], calibration: Calibration) -> dict[str, str]:
    """Match the API's speaker ids to player names using the calibration part.

    Each id is given the player whose clip it overlaps most. An id that overlaps two
    players almost as much (two similar voices merged into one id) is left unmapped,
    so it shows up as ``speaker_N`` rather than under the wrong name.

    Args:
        segments: Segment dicts with ``start``, ``end`` and ``speaker``.
        calibration: The calibration that was prepended.

    Returns:
        Mapping from speaker id to player name.
    """
    votes: dict[str, dict[str, float]] = {}
    for seg in segments:
        speaker = seg.get("speaker")
        if not speaker:
            continue
        for name, w_start, w_end in calibration.windows:
            overlap = min(seg["end"], w_end) - max(seg["start"], w_start)
            if overlap > 0:
                votes.setdefault(speaker, {}).setdefault(name, 0.0)
                votes[speaker][name] += overlap

    mapping = {}
    for speaker, by_name in votes.items():
        ranked = sorted(by_name.items(), key=lambda kv: kv[1], reverse=True)
        if len(ranked) > 1 and ranked[1][1] >= _AMBIGUOUS_RATIO * ranked[0][1]:
            log.warning(
                "Voices of %s sound alike: %s left unnamed in this chunk", " / ".join(n for n, _ in ranked), speaker
            )
            continue
        mapping[speaker] = ranked[0][0]

    missing = {name for name, _s, _e in calibration.windows} - set(mapping.values())
    if missing:
        log.warning("Calibration voices not recognized in this chunk: %s", ", ".join(sorted(missing)))
    return mapping


def clip_from_segments(samples: np.ndarray, sr: int, segments: list[dict]) -> np.ndarray:
    """Build a reference clip from one speaker's segments of a session recording.

    The longest segments are used first, with their edges trimmed (where crosstalk is
    most likely), until ``STORED_CLIP_SECONDS`` of audio is collected.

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
    for seg in sorted(segments, key=lambda s: s["end"] - s["start"], reverse=True):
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
