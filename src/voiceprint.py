"""Speaker recognition with a local voiceprint (speaker embedding) model.

A WeSpeaker ResNet34 model, run with sherpa-onnx, turns a few seconds of speech into a
vector: two clips of the same person give close vectors. Transcription lines are named by
comparing their vector with the vectors of the campaign's saved voice clips. Everything
runs on this computer; only the model itself is downloaded, once.
"""

import hashlib
import logging
import os
import threading

import numpy as np
import soundfile as sf

from .utils import project_root
from .voice_profiles import (
    PROFILE_SR,
    load_profile_audio,
    load_profiles,
    profile_path,
    resample,
    to_mono_int16,
)

log = logging.getLogger("dndlogger.voices")

MODEL_FILE = "wespeaker_en_voxceleb_resnet34_LM.onnx"
MODEL_URL = (
    "https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/"
    "wespeaker_en_voxceleb_resnet34_LM.onnx"
)
MODEL_SHA256 = "ce2c5db3fb2c438f1d58de35577c951bc27ea0d41ef74968de4a480a1a59e39b"

MIN_SEGMENT_SECONDS = 1.0  # shorter lines carry too little voice to be recognized
MATCH_MIN_SCORE = 0.25  # a line is named only if its best player scores at least this...
MATCH_MIN_MARGIN = 0.06  # ...and beats the second best player by this much
SHORT_SEGMENT_SECONDS = 0.8  # when renaming a whole session, lines down to this length are tried...
SHORT_MIN_MARGIN = 0.08  # ...with a wider margin below MIN_SEGMENT_SECONDS
SESSION_MIN_SCORE = 0.30  # minimum score when renaming a whole session
GROUP_MIN_SECONDS = 1.5  # lines used to group the voices of a recording
GROUP_THRESHOLD = 0.35  # two groups whose average similarity is below this stay apart
_GROUP_MAX_LINES = 1000

_lock = threading.Lock()
_state: dict = {}  # holds the loaded model extractor
_print_cache: dict = {}


def model_path() -> str:
    """Return where the voiceprint model is stored."""
    return os.path.join(project_root(), "models", MODEL_FILE)


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def ensure_model() -> str:
    """Download the voiceprint model if it is not there yet, and return its path.

    Returns:
        Path of the verified model file.

    Raises:
        RuntimeError: If the download fails or the file does not match its checksum.
    """
    path = model_path()
    if os.path.exists(path):
        return path
    import requests  # pylint: disable=import-outside-toplevel

    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".part"
    log.info("Downloading the voiceprint model (%s)", MODEL_URL)
    try:
        with requests.get(MODEL_URL, stream=True, timeout=60) as response:
            response.raise_for_status()
            with open(tmp, "wb") as f:
                for block in response.iter_content(1 << 20):
                    f.write(block)
        if _sha256(tmp) != MODEL_SHA256:
            raise RuntimeError("the downloaded voiceprint model does not match its checksum")
        os.replace(tmp, path)
    except Exception as e:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise RuntimeError(f"could not download the voiceprint model: {e}") from e
    return path


def _get_extractor():
    if "extractor" not in _state:
        import sherpa_onnx  # pylint: disable=import-outside-toplevel

        config = sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=ensure_model(), num_threads=2)
        _state["extractor"] = sherpa_onnx.SpeakerEmbeddingExtractor(config)
    return _state["extractor"]


def embed(samples: np.ndarray, sr: int) -> np.ndarray:
    """Return the unit-length voiceprint of a mono int16 clip.

    Args:
        samples: Mono int16 samples.
        sr: Sample rate of ``samples``.

    Returns:
        1-D float vector of length 1.
    """
    audio = resample(samples, sr, PROFILE_SR).astype(np.float32) / 32768.0
    with _lock:
        extractor = _get_extractor()
        stream = extractor.create_stream()
        stream.accept_waveform(PROFILE_SR, audio)
        stream.input_finished()
        vector = np.array(extractor.compute(stream), dtype=np.float32)
    norm = np.linalg.norm(vector)
    return vector / norm if norm else vector


def segment_audio(samples: np.ndarray, sr: int, segment: dict) -> np.ndarray:
    """Return the samples of one transcription segment."""
    return samples[int(segment["start"] * sr) : int(segment["end"] * sr)]


def player_voiceprints(cfg: dict) -> dict[str, np.ndarray]:
    """Return the voiceprint of every saved voice of the active campaign.

    Results are cached until a clip changes on disk.

    Args:
        cfg: App config.

    Returns:
        Mapping from player name to voiceprint (empty when no voice is saved).
    """
    prints = {}
    for profile in load_profiles(cfg):
        path = profile_path(cfg, profile)
        key = (path, os.path.getmtime(path))
        if key not in _print_cache:
            _print_cache[key] = embed(load_profile_audio(cfg, profile), PROFILE_SR)
        prints[profile["name"]] = _print_cache[key]
    return prints


def _decide(scores: dict[str, float], min_score: float, min_margin: float) -> str | None:
    """Return the best-scoring name if it scores at least ``min_score`` and leads by ``min_margin``."""
    if not scores:
        return None
    ranked = sorted(((score, name) for name, score in scores.items()), reverse=True)
    score, name = ranked[0]
    second = ranked[1][0] if len(ranked) > 1 else -1.0
    if score < min_score or score - second < min_margin:
        return None
    return name


def best_match(vector: np.ndarray, prints: dict[str, np.ndarray]) -> str | None:
    """Return the player whose voiceprint clearly matches ``vector``, or None.

    Args:
        vector: Voiceprint of a piece of speech.
        prints: Player voiceprints from :func:`player_voiceprints`.

    Returns:
        The player name, or None when no player stands out.
    """
    return _decide({name: float(vector @ p) for name, p in prints.items()}, MATCH_MIN_SCORE, MATCH_MIN_MARGIN)


def name_segments(samples: np.ndarray, sr: int, segments: list[dict], prints: dict) -> list[str | None]:
    """Name each transcription segment after the player who said it.

    Args:
        samples: Mono int16 audio the segment times refer to.
        sr: Sample rate of ``samples``.
        segments: Segment dicts with ``start`` and ``end``.
        prints: Player voiceprints from :func:`player_voiceprints`.

    Returns:
        One player name per segment, or None where the voice is not recognized
        (line too short, or no player clearly closest).
    """
    names = []
    for seg in segments:
        if seg["end"] - seg["start"] < MIN_SEGMENT_SECONDS:
            names.append(None)
            continue
        names.append(best_match(embed(segment_audio(samples, sr, seg), sr), prints))
    return names


def group_voices(vectors: np.ndarray, threshold: float = GROUP_THRESHOLD) -> list[list[int]]:
    """Group voiceprints by speaker (average-linkage clustering on cosine similarity).

    Args:
        vectors: Unit voiceprints, one row per line.
        threshold: Groups whose average similarity falls below this are not merged.

    Returns:
        Lists of row indices, largest group first.
    """
    n = len(vectors)
    if n == 0:
        return []
    sim = vectors @ vectors.T
    np.fill_diagonal(sim, -np.inf)
    sizes = np.ones(n)
    alive = np.ones(n, dtype=bool)
    members = [[i] for i in range(n)]
    while alive.sum() > 1:
        flat = int(np.argmax(sim))
        i, j = divmod(flat, n)
        if sim[i, j] < threshold:
            break
        # Lance-Williams update for average linkage: merge j into i.
        merged = (sizes[i] * sim[i] + sizes[j] * sim[j]) / (sizes[i] + sizes[j])
        sim[i, :] = merged
        sim[:, i] = merged
        sim[i, i] = -np.inf
        sim[j, :] = -np.inf
        sim[:, j] = -np.inf
        sizes[i] += sizes[j]
        members[i] += members[j]
        alive[j] = False
    groups = [members[i] for i in range(n) if alive[i]]
    return sorted(groups, key=len, reverse=True)


def group_center(vectors: np.ndarray, indices: list[int]) -> np.ndarray:
    """Return the unit average voiceprint of a group."""
    center = vectors[indices].mean(axis=0)
    norm = np.linalg.norm(center)
    return center / norm if norm else center


def longest_lines(segments: list[dict], min_seconds: float, limit: int = _GROUP_MAX_LINES) -> list[int]:
    """Return the indices of the segments long enough to group, longest first, capped at ``limit``."""
    usable = [i for i, s in enumerate(segments) if s["end"] - s["start"] >= min_seconds]
    usable.sort(key=lambda i: segments[i]["end"] - segments[i]["start"], reverse=True)
    return sorted(usable[:limit])


class AudioReader:
    """Reads pieces of the session's recordings by time, without loading them whole."""

    def __init__(self, folder: str):
        """Initialize the reader.

        Args:
            folder: Session folder holding the recordings.
        """
        self._folder = folder
        self._files = {}

    def read(self, name: str, start: float, end: float) -> tuple[np.ndarray, int] | None:
        """Return the mono int16 samples of ``name`` between ``start`` and ``end`` (seconds), with their rate.

        Returns None when the recording is missing or unreadable.
        """
        if name not in self._files:
            try:
                self._files[name] = sf.SoundFile(os.path.join(self._folder, name))
            except (OSError, RuntimeError):
                log.warning("Recording %s not found: its lines keep their names", name)
                self._files[name] = None
        f = self._files[name]
        if f is None:
            return None
        sr = f.samplerate
        f.seek(max(0, int(start * sr)))
        data = f.read(max(0, int((end - start) * sr)), dtype="int16")
        return to_mono_int16(data), sr

    def close(self):
        """Close the open recordings."""
        for f in self._files.values():
            if f is not None:
                f.close()


def name_session(segments: list[dict], reader: AudioReader, prints: dict, progress=None) -> list:
    """Name every line of a whole session, using the session itself to sharpen the voices.

    A first pass names the lines of at least ``MIN_SEGMENT_SECONDS`` that clearly match a
    saved clip. Their average voiceprint per player is that player's voice as heard at this
    table, on this microphone. Each line down to ``SHORT_SEGMENT_SECONDS`` is then named after
    the player whose clip or session voice it matches best, when one clearly stands out.

    Args:
        segments: Stored segment items (``file``, ``start``, ``end``).
        reader: Reader for the session's recordings.
        prints: Player voiceprints from :func:`player_voiceprints`.
        progress: Optional ``callable(done, total)``.

    Returns:
        One entry per segment: a player name, None when no player stands out, or
        ``False`` when the line's audio could not be read (its name should be kept).
    """
    total = len(segments)
    vectors = [None] * total
    for k, seg in enumerate(segments):
        if progress and k % 50 == 0:
            progress(k, total)
        if seg["end"] - seg["start"] < SHORT_SEGMENT_SECONDS:
            continue
        piece = reader.read(seg["file"], seg["start"], seg["end"])
        vectors[k] = False if piece is None else embed(*piece)

    def usable(k):
        return vectors[k] is not None and vectors[k] is not False

    session_voice = {}
    first = [
        (
            best_match(vectors[k], prints)
            if usable(k) and segments[k]["end"] - segments[k]["start"] >= MIN_SEGMENT_SECONDS
            else None
        )
        for k in range(total)
    ]
    for name in prints:
        mine = [vectors[k] for k in range(total) if first[k] == name]
        if mine:
            center = np.mean(mine, axis=0)
            session_voice[name] = center / np.linalg.norm(center)

    names = []
    for k in range(total):
        if not usable(k):
            names.append(vectors[k])  # None (too short) or False (audio missing)
            continue
        v = vectors[k]
        scores = {
            name: max(float(v @ p), float(v @ session_voice[name]) if name in session_voice else -1.0)
            for name, p in prints.items()
        }
        short = segments[k]["end"] - segments[k]["start"] < MIN_SEGMENT_SECONDS
        names.append(_decide(scores, SESSION_MIN_SCORE, SHORT_MIN_MARGIN if short else MATCH_MIN_MARGIN))
    if progress:
        progress(total, total)
    return names
