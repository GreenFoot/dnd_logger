"""Audio chunking and Mistral Voxtral transcription pipeline."""

import json
import logging
import os
import re
import time

import numpy as np
import soundfile as sf
from PySide6.QtCore import QObject, QThread, Signal

from .i18n import tr
from .mistral_compat import mistral_class
from .utils import DEFAULT_TRANSCRIPTION_MODEL
from .voice_profiles import load_audio_mono
from .voiceprint import (
    GROUP_MIN_SECONDS,
    AudioReader,
    best_match,
    embed,
    group_center,
    group_voices,
    longest_lines,
    name_segments,
    name_session,
    player_voiceprints,
    segment_audio,
)

log = logging.getLogger("dndlogger.transcriber")


def flac_stem(audio_path: str) -> str:
    """Return a filesystem-safe stem used to name the FLAC files derived from an audio file.

    Several source files can live in the same session directory, so chunk names are
    namespaced per source instead of using fixed ``full_audio.flac`` / ``chunk_NNN.flac``.

    Args:
        audio_path: Path of the source audio file.

    Returns:
        A sanitized stem, never empty.
    """
    stem = os.path.splitext(os.path.basename(audio_path))[0]
    stem = re.sub(r"[^A-Za-z0-9_-]+", "_", stem).strip("_")
    return stem or "audio"


class AudioChunker:
    """Splits a WAV file into chunks if it exceeds max duration."""

    OVERLAP_SECONDS = 10

    @staticmethod
    def chunk_audio(wav_path: str, max_minutes: int = 150) -> list[str]:
        """Split WAV into chunks with 10s overlap. Returns list of file paths."""
        info = sf.info(wav_path)
        total_seconds = info.duration
        max_seconds = max_minutes * 60

        sr = info.samplerate
        chunk_dir = os.path.dirname(wav_path)
        stem = flac_stem(wav_path)

        if total_seconds <= max_seconds:
            # Already a FLAC that fits in one request — upload it as-is.
            if os.path.splitext(wav_path)[1].lower() == ".flac":
                return [wav_path]
            flac_path = os.path.join(chunk_dir, f"{stem}__full.flac")
            data, _ = sf.read(wav_path, dtype="int16")
            sf.write(flac_path, data, sr, format="FLAC")
            return [flac_path]

        overlap_samples = int(AudioChunker.OVERLAP_SECONDS * sr)
        chunk_samples = int(max_seconds * sr)

        chunks = []
        data, _ = sf.read(wav_path, dtype="int16")

        total_samples = len(data)
        start = 0
        idx = 0

        while start < total_samples:
            end = min(start + chunk_samples, total_samples)
            chunk_data = data[start:end]

            chunk_path = os.path.join(chunk_dir, f"{stem}__chunk_{idx:03d}.flac")
            sf.write(chunk_path, chunk_data, sr, format="FLAC")
            chunks.append(chunk_path)

            idx += 1
            start = end - overlap_samples
            if end >= total_samples:
                break

        return chunks


def _strip_stt_artifacts(text: str, min_repeats: int = 5, min_words: int = 2, max_words: int = 15) -> str:
    """Collapse consecutive repetitions of a phrase that Voxtral sometimes emits in loops.

    A phrase of N words (min_words <= N <= max_words) repeated min_repeats times or more in
    immediate succession is reduced to two occurrences (kept rather than one to preserve
    legitimate doublings like "non, non").
    """
    for nwords in range(min_words, max_words + 1):
        pattern = re.compile(r"((?:\b\S+\b[^\w]*){" + str(nwords) + r"})(\1){" + str(min_repeats - 1) + r",}")
        text = pattern.sub(r"\1\1", text)
    return text


def _request_transcription(client, upload_path: str, config: dict, retries: int = 3):
    """Send one audio file to the Mistral Voxtral API, retrying on rate limits.

    The text comes back with segment timestamps. Mistral's own speaker separation is never
    asked for: it merges similar voices and lowers the text quality; speakers are named
    locally from voiceprints instead.

    Args:
        client: Mistral client.
        upload_path: Audio file to upload.
        config: Campaign configuration dict.
        retries: Attempts before giving up.

    Returns:
        The API response.

    Raises:
        RuntimeError: If the API key is rejected.
    """
    _BIAS_VALID = re.compile(r"^[a-zA-Z0-9_-]+$")  # pylint: disable=invalid-name
    raw_bias = config.get("context_bias", [])
    context_bias = []
    for b in raw_bias:
        entry = b.replace(" ", "_").replace("&", "")
        if entry and _BIAS_VALID.match(entry):
            context_bias.append(entry)
    language = config.get("language", "fr")
    model = config.get("transcription_model", DEFAULT_TRANSCRIPTION_MODEL)

    for attempt in range(retries):
        try:
            with open(upload_path, "rb") as f:
                kwargs = dict(
                    model=model,
                    file={"file_name": os.path.basename(upload_path), "content": f},
                    language=language,
                    context_bias=context_bias or None,
                    timestamp_granularities=["segment"],
                )
                return client.audio.transcriptions.complete(**kwargs)
        except Exception as e:
            err_str = str(e)
            if "401" in err_str:
                raise RuntimeError(tr("transcriber.error.invalid_key"))
            if "429" in err_str and attempt < retries - 1:
                wait = 15 * (2**attempt)  # 15s, 30s, 60s
                time.sleep(wait)
                continue
            if attempt == retries - 1:
                raise
    return None


def _segments_of(result) -> list[dict]:
    """Return the response's segments as plain dicts, without speaker (empty if there are none)."""
    return [
        {
            "start": float(getattr(seg, "start", 0.0) or 0.0),
            "end": float(getattr(seg, "end", 0.0) or 0.0),
            "speaker": None,
            "text": getattr(seg, "text", str(seg)),
        }
        for seg in getattr(result, "segments", None) or []
    ]


UNKNOWN_SPEAKER = "?"


def format_segments(segments: list[dict]) -> str:
    """Render segments as ``[speaker]: text`` lines (plain text where the speaker is None).

    Consecutive segments from the same speaker are joined on one line, except unrecognized
    ones (``[?]``), which may come from different people.

    Args:
        segments: Segment dicts with ``speaker`` and ``text``.

    Returns:
        The transcript text.
    """
    lines = []
    last = None
    for seg in segments:
        text = seg["text"].strip()
        if not text:
            continue
        speaker = seg["speaker"]
        if speaker and speaker != UNKNOWN_SPEAKER and lines and speaker == last:
            lines[-1] += " " + text
        else:
            lines.append(f"[{speaker}]: {text}" if speaker else text)
        last = speaker
    return "\n".join(lines)


def _transcribe_file(client, chunk_path: str, config: dict, retries: int = 3, voiceprints=None):
    """Transcribe a single audio file using Mistral Voxtral API with retry logic.

    The lines come back with their timing, so they can be named later (Rename speakers)
    without transcribing again. With speaker names on and saved voices, each line is named
    after the player whose voiceprint it matches (``[?]`` when none clearly does);
    otherwise the text has no speaker labels.

    Args:
        client: Mistral client.
        chunk_path: Audio file to transcribe.
        config: Campaign configuration dict.
        retries: Attempts before giving up.
        voiceprints: Player voiceprints from :func:`load_voiceprints`, or None.

    Returns:
        ``(text, segments)``: the transcript text, and its segment dicts (``start``,
        ``end`` in seconds from the start of the file, ``speaker``, ``text``), empty when
        the API returned none.
    """
    result = _request_transcription(client, chunk_path, config, retries)
    segments = _segments_of(result)
    if config.get("diarize", False) and voiceprints and segments:
        samples, sr = load_audio_mono(chunk_path)
        for seg, name in zip(segments, name_segments(samples, sr, segments, voiceprints)):
            seg["speaker"] = name or UNKNOWN_SPEAKER
        return format_segments(segments), segments
    return (result.text if hasattr(result, "text") else str(result)), segments


def load_voiceprints(config: dict):
    """Return the saved players' voiceprints, or None when speaker labels are off or no voice is saved."""
    if not config.get("diarize", False):
        return None
    try:
        return player_voiceprints(config) or None
    except Exception:  # pylint: disable=broad-except
        log.exception("Could not load the voiceprints; transcribing without names")
        return None


SEGMENTS_FILE = "transcript_segments.json"
_OVERLAP_TOLERANCE = 0.5  # seconds; lines of a chunk starting before this much of the last kept line are repeats


def segment_items(segments: list[dict], source: str, offset: float) -> list[dict]:
    """Turn a chunk's segments into stored transcript items, with times in the source recording.

    Args:
        segments: Segment dicts from :func:`_transcribe_file`, times relative to the chunk.
        source: File name of the recording, in the session folder.
        offset: Where the chunk starts in the recording, in seconds.

    Returns:
        Item dicts (``file``, ``start``, ``end``, ``speaker``, ``text``).
    """
    return [
        {
            "file": source,
            "start": round(seg["start"] + offset, 3),
            "end": round(seg["end"] + offset, 3),
            "speaker": seg["speaker"],
            "text": seg["text"].strip(),
        }
        for seg in segments
        if seg["text"].strip()
    ]


def append_items(items: list[dict], new: list[dict]) -> None:
    """Append a chunk's items, dropping the lines repeated by the overlap with the previous chunk."""
    last_end = next((it["end"] for it in reversed(items) if it.get("file") == (new[0]["file"] if new else None)), None)
    for item in new:
        if last_end is not None and item["start"] < last_end - _OVERLAP_TOLERANCE:
            continue
        items.append(item)


def save_segments(session_dir: str, items: list[dict], bookmarks_inline: bool = False) -> None:
    """Write the transcript's lines and their timing next to ``transcript.txt``.

    Args:
        session_dir: Session folder.
        items: Segment items, and ``{"raw": text}`` items for text without timing
            (imported transcripts, bookmarks, chunks returned without segments).
        bookmarks_inline: True when bookmark markers are already among ``items``.
    """
    path = os.path.join(session_dir, SEGMENTS_FILE)
    data = {"version": 1, "bookmarks_inline": bookmarks_inline, "items": items}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def load_segments(session_dir: str) -> dict | None:
    """Return the stored lines of a session's transcript, or None when there are none."""
    path = os.path.join(session_dir, SEGMENTS_FILE)
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    if not any("start" in item for item in data.get("items", [])):
        return None
    return data


def _load_bookmarks(session_dir: str) -> list[dict]:
    try:
        with open(os.path.join(session_dir, "bookmarks.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return []


def render_items(data: dict, session_dir: str) -> str:
    """Rebuild the transcript text from stored items.

    Bookmarks that are not stored inline are placed before the first line of the first
    recording that starts after them.

    Args:
        data: Stored transcript, as from :func:`load_segments`.
        session_dir: Session folder (for ``bookmarks.json``).

    Returns:
        The transcript text.
    """
    items = list(data["items"])
    if not data.get("bookmarks_inline"):
        first = next((it["file"] for it in items if "start" in it), None)
        for bm in sorted(_load_bookmarks(session_dir), key=lambda b: b["timestamp"], reverse=True):
            pos = next(
                (k for k, it in enumerate(items) if it.get("file") == first and it["start"] >= bm["timestamp"]),
                len(items),
            )
            items.insert(pos, {"raw": f"[Bookmark: {bm['label']}]"})

    parts, run = [], []
    for item in items + [{"raw": None}]:
        if "start" in item:
            run.append(item)
            continue
        if run:
            parts.append(_strip_stt_artifacts(format_segments(run)))
            run = []
        if item["raw"]:
            parts.append(item["raw"])
    return "\n\n".join(part for part in parts if part.strip())


TRANSCRIPT_EXTENSIONS = {".txt", ".md", ".text"}


def is_transcript_file(path: str) -> bool:
    """Return True if path is an already-written transcript rather than audio."""
    return os.path.splitext(path)[1].lower() in TRANSCRIPT_EXTENSIONS


def read_transcript_file(path: str) -> str:
    """Read an existing transcript file, tolerating non-UTF-8 encodings.

    Transcripts written by other tools on Windows are often cp1252 rather than UTF-8,
    so fall back through the usual suspects instead of producing replacement chars.

    Args:
        path: Path of the transcript file.

    Returns:
        The file contents.
    """
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            with open(path, "r", encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    # latin-1 maps every byte, so this last attempt cannot fail
    with open(path, "r", encoding="latin-1") as f:
        return f.read()


class TranscriptionWorker(QObject):
    """Runs transcription in a QThread via Mistral Voxtral API."""

    progress = Signal(int, int)  # current, total
    file_started = Signal(int, int, str)  # file index (1-based), file count, file name
    chunk_completed = Signal(int, str)  # index, text
    completed = Signal(str)  # full transcript
    error = Signal(str)

    def __init__(self, wav_paths, config: dict):
        """Initialize the worker.

        Args:
            wav_paths: A single file path, or a list of paths processed in the given
                order (one session recorded across several files). Audio files are
                transcribed; existing transcript files (.txt/.md) are inserted as-is,
                so audio and transcripts can be mixed freely in one batch.
            config: Campaign configuration dict.
        """
        super().__init__()
        self._wav_paths = [wav_paths] if isinstance(wav_paths, str) else list(wav_paths)
        self._config = config

    def run(self):
        """Build the session transcript from every input file, in order."""
        client = None
        try:
            max_minutes = self._config.get("chunk_duration_minutes", 150)
            paths = self._wav_paths

            # The API is only needed when at least one input is audio.
            if any(not is_transcript_file(path) for path in paths):
                api_key = self._config.get("api_key", "")
                if not api_key:
                    self.error.emit(tr("transcriber.error.no_api_key"))
                    return
                client = mistral_class()(api_key=api_key)

            # Chunk every audio file up front so progress covers the whole batch.
            per_file_chunks = [
                [] if is_transcript_file(path) else AudioChunker.chunk_audio(path, max_minutes) for path in paths
            ]
            total = sum(len(chunks) for chunks in per_file_chunks)
            file_count = len(paths)
            voiceprints = load_voiceprints(self._config) if total else None
            if voiceprints:
                log.info("Naming speakers from saved voices: %s", ", ".join(voiceprints))
            full_text_parts = []
            items = []
            done = 0

            log.info("Transcription batch: %d file(s), %d audio chunk(s)", file_count, total)

            for file_index, (path, chunks) in enumerate(zip(paths, per_file_chunks)):
                log.info(
                    "File %d/%d: %s (%d chunk(s))", file_index + 1, file_count, os.path.basename(path), len(chunks)
                )
                if file_count > 1:
                    self.file_started.emit(file_index + 1, file_count, os.path.basename(path))

                if is_transcript_file(path):
                    # Already transcribed by someone else — take it verbatim, and in
                    # particular do not run the STT artifact cleanup over it.
                    text = read_transcript_file(path).strip()
                    log.info("  read existing transcript, %d chars", len(text))
                    full_text_parts.append(text)
                    items.append({"raw": text})
                    # No chunk_completed here: an imported transcript can be hundreds of
                    # KB, and completed() sets the full text in the display anyway, so
                    # appending it first would only build the same document twice.
                    continue

                file_parts = []
                step = max(max_minutes * 60 - AudioChunker.OVERLAP_SECONDS, 1)
                for chunk_index, chunk_path in enumerate(chunks):
                    done += 1
                    self.progress.emit(done, total)
                    text, segments = _transcribe_file(client, chunk_path, self._config, voiceprints=voiceprints)
                    if segments:
                        append_items(items, segment_items(segments, os.path.basename(path), chunk_index * step))
                    else:
                        items.append({"raw": text})
                    log.info("  chunk %d/%d transcribed, %d chars", done, total, len(text))
                    file_parts.append(text)
                    self.chunk_completed.emit(done - 1, text)
                full_text_parts.append(_strip_stt_artifacts("\n\n".join(file_parts)))
                log.info("  artifact cleanup done for %s", os.path.basename(path))

            full_text = "\n\n".join(part for part in full_text_parts if part.strip())

            # Save transcript next to the first input file (all files share a session dir)
            session_dir = os.path.dirname(paths[0])
            transcript_path = os.path.join(session_dir, "transcript.txt")
            with open(transcript_path, "w", encoding="utf-8") as f:
                f.write(full_text)
            save_segments(session_dir, items)

            log.info("Transcript written to %s (%d chars)", transcript_path, len(full_text))
            self.completed.emit(full_text)

        except Exception as e:
            log.exception("Transcription failed")
            self.error.emit(tr("transcriber.error.transcription", error=e))

        finally:
            # Release the connection pool and event loop instead of leaving them
            # to the garbage collector, which tears them down in bursts.
            if client is not None:
                client.__exit__(None, None, None)


class LiveTranscriptionWorker(QObject):
    """Transcribes a single audio chunk for live/incremental transcription."""

    items_ready = Signal(list)  # stored transcript items for this chunk, emitted before completed
    completed = Signal(str)  # transcribed text
    error = Signal(str)

    def __init__(self, source, config: dict):
        """Initialize the worker.

        Args:
            source: Either the path of an existing FLAC chunk, or a
                ``(blocks, samplerate, flac_path, offset, recording)`` tuple handed over
                by :meth:`AudioRecorder.take_pending_audio`, in which case the FLAC is
                encoded here rather than on the GUI thread, and the lines' timing is
                stored relative to the recording.
            config: Campaign configuration dict.
        """
        super().__init__()
        self._source = source
        self._config = config

    def _encode_source(self) -> str:
        """Return the FLAC path to upload, encoding the pending buffer if needed."""
        if isinstance(self._source, str):
            return self._source
        blocks, samplerate, flac_path = self._source[:3]
        sf.write(flac_path, np.concatenate(blocks), samplerate, format="FLAC")
        return flac_path

    def run(self):
        """Transcribe a single audio chunk and emit the result."""
        flac_path = None
        try:
            mistral_cls = mistral_class()
            api_key = self._config.get("api_key", "")
            if not api_key:
                self.error.emit(tr("transcriber.error.no_api_key_short"))
                return

            flac_path = self._encode_source()
            voiceprints = load_voiceprints(self._config)
            # Closing the client releases its connection pool and event loop. Left to
            # the garbage collector they pile up and are torn down in bursts instead.
            with mistral_cls(api_key=api_key) as client:
                text, segments = _transcribe_file(client, flac_path, self._config, voiceprints=voiceprints)
            text = _strip_stt_artifacts(text)
            if segments and not isinstance(self._source, str) and len(self._source) >= 5:
                self.items_ready.emit(segment_items(segments, self._source[4], self._source[3]))
            elif text.strip():
                self.items_ready.emit([{"raw": text}])

            self.completed.emit(text)

        except Exception as e:
            self.error.emit(tr("transcriber.error.live_transcription", error=e))

        finally:
            # Clean up the temp FLAC chunk whether or not the upload succeeded
            if flac_path:
                try:
                    os.remove(flac_path)
                except OSError:
                    pass


def start_transcription(wav_paths, config: dict) -> tuple[QThread, TranscriptionWorker]:
    """Create a transcription worker in a new thread.

    Args:
        wav_paths: A single path, or an ordered list of audio and/or transcript paths.
        config: Campaign configuration dict.

    Returns:
        The (thread, worker) pair; the caller starts the thread.
    """
    thread = QThread()
    worker = TranscriptionWorker(wav_paths, config)
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    worker.completed.connect(thread.quit)
    worker.error.connect(thread.quit)
    return thread, worker


def start_live_transcription(source, config: dict) -> tuple[QThread, LiveTranscriptionWorker]:
    """Create a live transcription worker in a new thread.

    Args:
        source: A FLAC path, or the tuple returned by ``take_pending_audio()``.
        config: Campaign configuration dict.

    Returns:
        The (thread, worker) pair; the caller starts the thread.
    """
    thread = QThread()
    worker = LiveTranscriptionWorker(source, config)
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    worker.completed.connect(thread.quit)
    worker.error.connect(thread.quit)
    return thread, worker


# ── Speaker analysis (naming voices after a session) ──────

ANALYSIS_MAX_MINUTES = 60
_MIN_GROUP_SECONDS = 10.0  # smaller groups are left out of the voice list (their lines stay pickable)
_MAX_GROUPS = 12


class SpeakerAnalysis:
    """Result of a speaker analysis: the analyzed audio, its lines and the voices found.

    Attributes:
        samples: Mono int16 audio (the start of the recording), at its own sample rate.
        segments: Segment dicts (``start``, ``end``, ``text``), times relative to ``samples``.
        sample_rate: Sample rate of ``samples``.
        groups: For each voice found, the indices of its segments, most typical first.
        suggestions: For each group, the saved player its voice matches, or None.
    """

    def __init__(self, samples, segments: list[dict], sample_rate: int, groups=None, suggestions=None):
        self.samples = samples
        self.segments = segments
        self.sample_rate = sample_rate
        self.groups = groups or []
        self.suggestions = suggestions or [None] * len(self.groups)


class SpeakerAnalysisWorker(QObject):
    """Transcribes the start of a recording and groups its lines by voice."""

    completed = Signal(object)  # SpeakerAnalysis
    error = Signal(str)

    def __init__(self, audio_path: str, config: dict):
        """Initialize the worker.

        Args:
            audio_path: Session recording to analyze.
            config: Campaign configuration dict.
        """
        super().__init__()
        self._audio_path = audio_path
        self._config = config

    def run(self):
        """Transcribe up to ``ANALYSIS_MAX_MINUTES`` of audio, group its voices and emit the result."""
        tmp_path = os.path.join(os.path.dirname(self._audio_path), "voice_analysis.flac")
        try:
            api_key = self._config.get("api_key", "")
            if not api_key:
                self.error.emit(tr("transcriber.error.no_api_key"))
                return
            samples, sr = load_audio_mono(self._audio_path, max_seconds=ANALYSIS_MAX_MINUTES * 60)
            sf.write(tmp_path, samples, sr, format="FLAC")
            with mistral_class()(api_key=api_key) as client:
                result = _request_transcription(client, tmp_path, self._config)
            segments = [seg for seg in _segments_of(result) if seg["text"].strip()]
            self.completed.emit(self._group(samples, sr, segments))
        except Exception as e:
            log.exception("Speaker analysis failed")
            self.error.emit(tr("voices.identify.error", error=e))
        finally:
            try:
                os.remove(tmp_path)
            except OSError:
                pass

    def _group(self, samples, sr, segments: list[dict]) -> SpeakerAnalysis:
        """Group the analyzed lines by voice and match each group to the saved voices."""
        rows = longest_lines(segments, GROUP_MIN_SECONDS)
        vectors = np.stack([embed(segment_audio(samples, sr, segments[i]), sr) for i in rows]) if rows else None
        groups, suggestions = [], []
        if vectors is not None:
            known = player_voiceprints(self._config)
            for members in group_voices(vectors):
                seconds = sum(segments[rows[m]]["end"] - segments[rows[m]]["start"] for m in members)
                if seconds < _MIN_GROUP_SECONDS or len(groups) >= _MAX_GROUPS:
                    continue
                center = group_center(vectors, members)
                members = sorted(members, key=lambda m: float(vectors[m] @ center), reverse=True)
                groups.append([rows[m] for m in members])
                suggestions.append(best_match(center, known))
        log.info(
            "Speaker analysis: %d line(s), %d grouped, %d voice(s) found",
            len(segments),
            len(rows),
            len(groups),
        )
        return SpeakerAnalysis(samples, segments, sr, groups, suggestions)


def start_speaker_analysis(audio_path: str, config: dict) -> tuple[QThread, SpeakerAnalysisWorker]:
    """Create a speaker analysis worker in a new thread.

    Args:
        audio_path: Session recording to analyze.
        config: Campaign configuration dict.

    Returns:
        The (thread, worker) pair; the caller starts the thread.
    """
    thread = QThread()
    worker = SpeakerAnalysisWorker(audio_path, config)
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    worker.completed.connect(thread.quit)
    worker.error.connect(thread.quit)
    return thread, worker


# ── Renaming the speakers of a transcribed session ────────


class RenameSpeakersWorker(QObject):
    """Names the lines of a stored transcript again from the saved voices, without Mistral."""

    progress = Signal(int, int)  # lines done, total
    completed = Signal(str)  # the new transcript text
    error = Signal(str)

    def __init__(self, session_dir: str, config: dict):
        """Initialize the worker.

        Args:
            session_dir: Session folder holding ``transcript_segments.json`` and the recordings.
            config: Campaign configuration dict (its saved voices are used).
        """
        super().__init__()
        self._session_dir = session_dir
        self._config = config

    def run(self):
        """Rename every stored line, then rewrite ``transcript.txt`` and the stored lines."""
        reader = None
        try:
            data = load_segments(self._session_dir)
            if data is None:
                self.error.emit(tr("voices.rename.no_segments"))
                return
            prints = player_voiceprints(self._config)
            if not prints:
                self.error.emit(tr("voices.rename.no_voices"))
                return
            reader = AudioReader(self._session_dir)
            lines = [item for item in data["items"] if "start" in item]
            names = name_session(lines, reader, prints, progress=self.progress.emit)
            for item, name in zip(lines, names):
                if name is not False:  # False: audio missing, keep the line's name
                    item["speaker"] = name or UNKNOWN_SPEAKER
            save_segments(self._session_dir, data["items"], data.get("bookmarks_inline", False))
            text = render_items(data, self._session_dir)
            with open(os.path.join(self._session_dir, "transcript.txt"), "w", encoding="utf-8") as f:
                f.write(text)
            log.info("Speakers renamed: %d of %d line(s) named", sum(1 for n in names if n), len(lines))
            self.completed.emit(text)
        except Exception as e:
            log.exception("Renaming speakers failed")
            self.error.emit(tr("voices.rename.error", error=e))
        finally:
            if reader is not None:
                reader.close()


def start_rename_speakers(session_dir: str, config: dict) -> tuple[QThread, RenameSpeakersWorker]:
    """Create a speaker renaming worker in a new thread.

    Args:
        session_dir: Session folder to rename.
        config: Campaign configuration dict.

    Returns:
        The (thread, worker) pair; the caller starts the thread.
    """
    thread = QThread()
    worker = RenameSpeakersWorker(session_dir, config)
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    worker.completed.connect(thread.quit)
    worker.error.connect(thread.quit)
    return thread, worker
