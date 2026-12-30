"""Text-to-Speech engine: Mistral Voxtral TTS or the free edge-tts voices.

Splits text into sentences and pipelines generation with playback:
sentence N+1 is generated in a background thread while sentence N plays,
so the only gap between sentences is the player open/play overhead.

The backend is picked by the ``tts_provider`` config key. Voxtral sounds far
more natural but is billed per character; any Voxtral failure (no API key,
network, content moderation) falls back to edge-tts for that piece of text.

Playback backend is platform-specific: Windows MCI (winmm) on Windows,
the built-in ``afplay`` command on macOS.
"""

import asyncio
import base64
import ctypes
import html
import logging
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

from PySide6.QtCore import QObject, QThread, Signal, Slot

from .i18n import tr
from .pronunciation import hints_for_text

log = logging.getLogger(__name__)

TTS_PROVIDER_EDGE = "edge"
TTS_PROVIDER_MISTRAL = "mistral"

MISTRAL_TTS_URL = "https://api.mistral.ai/v1/audio/speech"
# Voxtral speaker guidance: at 3 the voice drifts less between requests than with Mistral's default
DEFAULT_EXPRESSIVENESS = 3.0
MAX_EXPRESSIVENESS = 4.0
MISTRAL_TTS_MODEL = "voxtral-mini-tts-3-1"

# Voxtral needs context for a natural tone: a lone short sentence sounds off, and pieces cut
# across headings and paragraphs lose their intonation. It is sent one paragraph per request;
# headings and short lines join the next paragraph, long paragraphs are cut between sentences.
_MISTRAL_MIN_CHARS = 150
_MISTRAL_MAX_CHARS = 800

# Voxtral 3 preset voices: voice_id -> (name, locale, gender), as listed in Mistral's docs.
# Mistral offers few voices outside English, so Settings lists the app language's own voices,
# then the English ones (which read other languages with an English accent).
MISTRAL_VOICES = {
    "voice_592": ("Marie", "fr", "F"),
    "voice_3137": ("Manon", "fr", "F"),
    "voice_589": ("Léa", "fr", "F"),
    "voice_3141": ("Camille", "fr", "F"),
    "voice_481": ("Heidi", "de", "F"),
    "voice_483": ("Elena", "es", "F"),
    "voice_482": ("Lorenzo", "it", "M"),
    "voice_3145": ("Lotte", "nl", "F"),
    "voice_480": ("Gabriela", "pt", "F"),
    "voice_1787": ("Mary", "en-GB", "F"),
    "voice_1786": ("Sky", "en-GB", "F"),
    "voice_590": ("Harriet", "en-GB", "F"),
    "voice_1788": ("David", "en-GB", "M"),
    "voice_591": ("Fred", "en-GB", "M"),
    "voice_3149": ("Hugo", "en-GB", "M"),
    "voice_3147": ("Howard", "en-GB", "M"),
    "voice_478": ("Sheila", "en-US", "F"),
    "voice_447": ("Margaret", "en-US", "F"),
    "voice_485": ("Rob", "en-US", "M"),
    "voice_3150": ("James", "en-US", "M"),
}

# Reference clips are sent base64-encoded with every request: Mistral wants 3 to 25 seconds.
MAX_VOICE_CLIP_BYTES = 5 * 1024 * 1024


def mistral_voices_for(language: str) -> list[tuple[str, str, str, str]]:
    """List the preset voices offered for an app language.

    Args:
        language: App language code (``en``, ``fr``...).

    Returns:
        ``(voice_id, name, locale, gender)`` tuples: the language's own voices first,
        then the English ones, women before men within each group.
    """
    language = language or "en"

    def group(locales):
        voices = [(vid, *info) for vid, info in MISTRAL_VOICES.items() if info[1] in locales]
        return sorted(voices, key=lambda v: (v[2] != "en-GB", v[3] != "F")) if "en-GB" in locales else voices

    english = group(("en-GB", "en-US"))
    if language == "en":
        return english
    native = sorted(group((language,)), key=lambda v: v[3] != "F")
    return native + english


def default_mistral_voice(language: str) -> str:
    """Return the preset Voxtral voice used when none is chosen.

    Args:
        language: App language code (``en``, ``fr``...).

    Returns:
        A Voxtral voice ID: the language's first voice, or Hugo (UK) for English.
    """
    native = [v for v in mistral_voices_for(language) if not v[2].startswith("en")]
    if not native:
        return "voice_3149"
    return native[0][0]


def mistral_voice_for(voice_id: str, language: str) -> str:
    """Return the voice to use for ``language`` given the one saved in config.

    A preset that is not offered for the language (picked before a language change)
    gives way to the language default; an ID Mistral's preset list does not know,
    such as a saved custom voice, is kept.

    Args:
        voice_id: Voice ID from config, possibly empty.
        language: App language code.

    Returns:
        A Voxtral voice ID.
    """
    if not voice_id:
        return default_mistral_voice(language)
    if voice_id in MISTRAL_VOICES and voice_id not in (v[0] for v in mistral_voices_for(language)):
        return default_mistral_voice(language)
    return voice_id


# Edge voices that can make a Voxtral voice clip, per app language: (short_name, name, region, gender).
EDGE_VOICES = {
    "fr": [
        ("fr-FR-RemyMultilingualNeural", "Rémy", "FR", "M"),
        ("fr-FR-YvesNeural", "Yves", "FR", "M"),
        ("fr-BE-GerardNeural", "Gérard", "BE", "M"),
        ("fr-CH-FabriceNeural", "Fabrice", "CH", "M"),
        ("fr-FR-YvetteNeural", "Yvette", "FR", "F"),
        ("fr-BE-CharlineNeural", "Charline", "BE", "F"),
        ("fr-CH-ArianeNeural", "Ariane", "CH", "F"),
    ],
    "en": [
        ("en-GB-RyanNeural", "Ryan", "UK", "M"),
        ("en-GB-ThomasNeural", "Thomas", "UK", "M"),
        ("en-US-ChristopherNeural", "Christopher", "US", "M"),
        ("en-US-GuyNeural", "Guy", "US", "M"),
        ("en-US-RogerNeural", "Roger", "US", "M"),
        ("en-US-BrianNeural", "Brian", "US", "M"),
        ("en-US-AndrewNeural", "Andrew", "US", "M"),
        ("en-US-EricNeural", "Eric", "US", "M"),
        ("en-US-SteffanNeural", "Steffan", "US", "M"),
        ("en-GB-SoniaNeural", "Sonia", "UK", "F"),
        ("en-GB-LibbyNeural", "Libby", "UK", "F"),
        ("en-US-AriaNeural", "Aria", "US", "F"),
        ("en-US-JennyNeural", "Jenny", "US", "F"),
        ("en-US-MichelleNeural", "Michelle", "US", "F"),
    ],
    "de": [("de-DE-ChristophNeural", "Christoph", "DE", "M"), ("de-DE-TanjaNeural", "Tanja", "DE", "F")],
    "es": [
        ("es-ES-AlvaroNeural", "Álvaro", "ES", "M"),
        ("es-ES-ElviraNeural", "Elvira", "ES", "F"),
        ("es-ES-XimenaNeural", "Ximena", "ES", "F"),
    ],
    "it": [
        ("it-IT-DiegoNeural", "Diego", "IT", "M"),
        ("it-IT-GiuseppeMultilingualNeural", "Giuseppe", "IT", "M"),
        ("it-IT-ElsaNeural", "Elsa", "IT", "F"),
        ("it-IT-IsabellaNeural", "Isabella", "IT", "F"),
    ],
    "nl": [
        ("nl-NL-MaartenNeural", "Maarten", "NL", "M"),
        ("nl-BE-ArnaudNeural", "Arnaud", "BE", "M"),
        ("nl-NL-ColetteNeural", "Colette", "NL", "F"),
        ("nl-NL-FennaNeural", "Fenna", "NL", "F"),
        ("nl-BE-DenaNeural", "Dena", "BE", "F"),
    ],
    "pt": [
        ("pt-PT-DuarteNeural", "Duarte", "PT", "M"),
        ("pt-BR-AntonioNeural", "Antônio", "BR", "M"),
        ("pt-PT-RaquelNeural", "Raquel", "PT", "F"),
        ("pt-BR-FranciscaNeural", "Francisca", "BR", "F"),
    ],
}

# Voxtral accepts clips of 3 to 25 seconds
_CLIP_MAX_SECONDS = 24.0


def edge_voices_for(language: str) -> list[tuple[str, str, str, str]]:
    """List the Edge voices that can make a voice clip for an app language.

    Args:
        language: App language code (``en``, ``fr``...).

    Returns:
        ``(short_name, name, region, gender)`` tuples, men first.
    """
    return EDGE_VOICES.get(language or "en", EDGE_VOICES["en"])


def make_edge_clip(text: str, voice: str, pitch_hz: int, rate_pct: int, path: str) -> float:
    """Read ``text`` with an Edge voice into an MP3 short enough to be a Voxtral voice clip.

    Sentences are dropped from the end until the clip lasts at most 24 seconds.

    Args:
        text: Text to read, several sentences.
        voice: Edge voice short name, e.g. ``fr-FR-YvesNeural``.
        pitch_hz: Pitch shift in Hz (negative is lower).
        rate_pct: Speed change in percent (negative is slower).
        path: MP3 file to write.

    Returns:
        The clip duration in seconds.
    """
    import edge_tts
    import soundfile as sf

    sentences = [s for s in re.split(r"(?<=[.!?…])\s+", text.strip()) if s]
    while True:
        communicate = edge_tts.Communicate(" ".join(sentences), voice, rate=f"{rate_pct:+d}%", pitch=f"{pitch_hz:+d}Hz")
        asyncio.run(communicate.save(path))
        duration = sf.info(path).duration
        if duration <= _CLIP_MAX_SECONDS or len(sentences) == 1:
            return duration
        sentences.pop()


def mistral_speech(
    text: str,
    api_key: str,
    voice_id: str = "",
    ref_audio: str = "",
    phoneme_hints: dict | None = None,
    expressiveness: float = 0,
    timeout: float = 60,
) -> bytes:
    """Synthesize speech with Mistral Voxtral TTS.

    Args:
        text: Text to speak.
        api_key: Mistral API key.
        voice_id: Preset or saved voice ID; ignored when ``ref_audio`` is given.
        ref_audio: Base64 MP3/WAV clip to clone the voice from.
        phoneme_hints: Word -> phonemes for words of ``text`` to pronounce a set way.
        expressiveness: Voxtral speaker guidance (1 to 4), higher stays closer to the voice; 0 for the default.
        timeout: Request timeout in seconds.

    Returns:
        MP3 audio bytes.

    Raises:
        RuntimeError: If the API rejects the request or returns no audio.
        requests.RequestException: On network errors.
    """
    import requests

    body = {"model": MISTRAL_TTS_MODEL, "input": text, "response_format": "mp3"}
    if ref_audio:
        body["ref_audio"] = ref_audio
    else:
        body["voice_id"] = voice_id
    if phoneme_hints:
        body["phoneme_hints"] = phoneme_hints
    if expressiveness >= 1:
        body["expressiveness"] = min(float(expressiveness), MAX_EXPRESSIVENESS)
    resp = requests.post(
        MISTRAL_TTS_URL,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=body,
        timeout=timeout,
    )
    if resp.status_code != 200:
        detail = resp.text[:300].strip()
        raise RuntimeError(f"HTTP {resp.status_code}: {detail}")
    if resp.headers.get("Content-Type", "").startswith("audio/"):
        return resp.content
    audio = resp.json().get("audio_data")
    if not audio:
        raise RuntimeError("no audio in response")
    return base64.b64decode(audio)


class _MciPlayer:
    """Plays an MP3 file through Windows MCI (winmm).

    MCI aliases are thread-local, so every method must be called from the same thread.
    """

    def __init__(self):
        self._winmm = ctypes.windll.winmm

    def _send(self, command: str) -> str:
        buf = ctypes.create_unicode_buffer(256)
        self._winmm.mciSendStringW(command, buf, 256, None)
        return buf.value

    def play(self, path: str):
        """Open and start playing a file."""
        self._send(f'open "{path}" type mpegvideo alias tts_clip')
        self._send("play tts_clip")

    def pause(self):
        """Pause the current clip."""
        self._send("pause tts_clip")

    def resume(self):
        """Resume the current clip."""
        self._send("resume tts_clip")

    def is_done(self) -> bool:
        """Return whether the current clip has finished playing."""
        return self._send("status tts_clip mode") in ("stopped", "")

    def close(self):
        """Stop and release the current clip."""
        self._send("stop tts_clip")
        self._send("close tts_clip")


class _AfplayPlayer:
    """Plays an MP3 file through macOS ``afplay``, pausing with SIGSTOP/SIGCONT."""

    def __init__(self):
        if not shutil.which("afplay"):
            raise OSError("afplay not found")
        self._proc = None

    def play(self, path: str):
        """Start playing a file."""
        self._proc = subprocess.Popen(["afplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def pause(self):
        """Pause the current clip."""
        if self._proc and self._proc.poll() is None:
            self._proc.send_signal(signal.SIGSTOP)

    def resume(self):
        """Resume the current clip."""
        if self._proc and self._proc.poll() is None:
            self._proc.send_signal(signal.SIGCONT)

    def is_done(self) -> bool:
        """Return whether the current clip has finished playing."""
        return self._proc is None or self._proc.poll() is not None

    def close(self):
        """Stop the current clip."""
        if self._proc and self._proc.poll() is None:
            self._proc.send_signal(signal.SIGCONT)
            self._proc.terminate()
            try:
                self._proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self._proc.kill()
        self._proc = None


def _create_player():
    """Return an audio player for the current platform."""
    if sys.platform == "win32":
        return _MciPlayer()
    if sys.platform == "darwin":
        return _AfplayPlayer()
    raise OSError(f"No TTS playback backend for {sys.platform}")


class TTSEngine(QObject):
    """TTS playback using Mistral Voxtral or Microsoft Edge TTS in a background thread.

    While one sentence plays, the next sentence's audio is generated
    in parallel so transitions are nearly instantaneous.
    """

    started = Signal()
    finished = Signal()
    paused = Signal()
    resumed = Signal()
    error = Signal(str)
    available = Signal(bool)
    speak_requested = Signal(str)

    VOICE = "fr-FR-RemyMultilingualNeural"

    # Split on sentence-ending punctuation followed by whitespace, or on newlines
    _SENTENCE_RE = re.compile(r"(?<=[.!?…])\s+|\n+")

    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_available = False
        self._playing = False
        self._paused = False
        self._stop_requested = False
        self._player = None
        self._config_getter = None
        # Per-speak backend settings: (api_key, voice_id, ref_audio) or None for edge-tts
        self._mistral = None
        self._mistral_failed = False
        self._clip_cache = (None, None, "")  # (path, mtime, base64)
        self.speak_requested.connect(self._on_speak)

    def set_config_getter(self, getter):
        """Give the engine access to the live app config.

        Args:
            getter: Callable returning the current config dict.
        """
        self._config_getter = getter

    def _voice_clip_b64(self, path: str) -> str:
        """Return the base64 voice clip at ``path``, cached until the file changes."""
        mtime = os.path.getmtime(path)
        if self._clip_cache[0] == path and self._clip_cache[1] == mtime:
            return self._clip_cache[2]
        if os.path.getsize(path) > MAX_VOICE_CLIP_BYTES:
            raise ValueError(tr("tts.error.clip_too_large"))
        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode("ascii")
        self._clip_cache = (path, mtime, data)
        return data

    def _mistral_settings(self):
        """Read the Voxtral settings for this speak request.

        Returns:
            ``(api_key, voice_id, ref_audio, phoneme_hints, expressiveness)``, or None to use edge-tts.
        """
        config = self._config_getter() if self._config_getter else {}
        if config.get("tts_provider", TTS_PROVIDER_EDGE) != TTS_PROVIDER_MISTRAL:
            return None
        api_key = config.get("api_key", "")
        if not api_key:
            self.error.emit(tr("tts.error.mistral_no_key"))
            return None
        voice_id = mistral_voice_for(config.get("tts_voice", ""), config.get("language", "en"))
        ref_audio = ""
        clip = config.get("tts_voice_clip", "")
        if clip:
            try:
                ref_audio = self._voice_clip_b64(clip)
            except (OSError, ValueError) as e:
                log.warning("Voice clip %s unusable: %s", clip, e)
                self.error.emit(tr("tts.error.clip_unusable", error=e))
        hints = config.get("tts_phoneme_hints") or {}
        try:
            expressiveness = float(config.get("tts_expressiveness", DEFAULT_EXPRESSIVENESS) or 0)
        except (TypeError, ValueError):
            expressiveness = DEFAULT_EXPRESSIVENESS
        return api_key, voice_id, ref_audio, hints if isinstance(hints, dict) else {}, expressiveness

    def init_engine(self):
        """Check that edge-tts (the fallback backend) is importable. Call from worker thread."""
        try:
            import edge_tts  # noqa: F401

            self._player = _create_player()
            self._is_available = True
            self.available.emit(True)
        except Exception:
            self._is_available = False
            self.available.emit(False)

    @property
    def is_available(self) -> bool:
        """Return whether the TTS engine is ready."""
        return self._is_available

    @property
    def is_speaking(self) -> bool:
        """Return whether audio is currently playing."""
        return self._playing

    @property
    def is_paused(self) -> bool:
        """Return whether playback is paused."""
        return self._paused

    # Tags that end a block of text: their end becomes a paragraph break
    _BLOCK_END_RE = re.compile(r"(?i)<br\s*/?>|</(?:p|div|h[1-6]|li|tr|blockquote|pre)\s*>")

    def _clean_text(self, text: str) -> str:
        """Strip HTML tags and normalize whitespace, keeping one paragraph per line."""
        clean = self._BLOCK_END_RE.sub("\n", text)
        clean = re.sub(r"<[^>]+>", " ", clean)
        clean = html.unescape(clean).replace("\u2029", "\n")  # QTextCursor.selectedText() paragraph mark
        # Removed inline tags (<strong>...) leave a space before commas and periods
        lines = (re.sub(r" +([,.)])", r"\1", re.sub(r"\s+", " ", line)).strip() for line in clean.split("\n"))
        return "\n".join(line for line in lines if line)

    @classmethod
    def _mistral_pieces(cls, text: str) -> list[str]:
        """Cut cleaned text into paragraph-sized pieces for Voxtral.

        Args:
            text: Output of ``_clean_text``, one paragraph per line.

        Returns:
            Pieces of whole sentences, each at least ``_MISTRAL_MIN_CHARS`` long when the
            text allows and at most ``_MISTRAL_MAX_CHARS`` unless one sentence is longer.
        """
        pieces = []
        pending = ""  # short paragraphs (headings...) waiting to join the next one
        for para in text.split("\n"):
            if not re.search(r"[.!?…:;»\"')]$", para):
                para += "."  # read a heading or list item as a statement
            para = f"{pending} {para}" if pending else para
            if len(para) < _MISTRAL_MIN_CHARS:
                pending = para
                continue
            pending = ""
            pieces.extend(cls._cut_paragraph(para))
        if pending:
            if pieces and len(pieces[-1]) + len(pending) <= _MISTRAL_MAX_CHARS:
                pieces[-1] = f"{pieces[-1]} {pending}"
            else:
                pieces.append(pending)
        return pieces

    @staticmethod
    def _cut_paragraph(para: str) -> list[str]:
        """Cut a long paragraph between sentences into near-equal pieces."""
        if len(para) <= _MISTRAL_MAX_CHARS:
            return [para]
        sentences = [s for s in re.split(r"(?<=[.!?…])\s+", para) if s]
        count = -(-len(para) // _MISTRAL_MAX_CHARS)  # ceil
        target = len(para) / count
        pieces, current = [], ""
        for sentence in sentences:
            if current and len(current) >= target:
                pieces.append(current)
                current = sentence
            else:
                current = f"{current} {sentence}" if current else sentence
        if current:
            if pieces and len(current) < _MISTRAL_MIN_CHARS:
                pieces[-1] = f"{pieces[-1]} {current}"
            else:
                pieces.append(current)
        return pieces

    def _split_sentences(self, text: str) -> list[str]:
        """Split text into sentences for incremental playback."""
        sentences = self._SENTENCE_RE.split(text)
        result = []
        for s in sentences:
            s = s.strip()
            if not s:
                continue
            # Merge very short fragments with the previous sentence
            if result and len(s) < 10:
                result[-1] = result[-1] + " " + s
            else:
                result.append(s)
        return result

    @staticmethod
    def _new_tmp() -> str:
        """Create a new temporary MP3 file and return its path."""
        tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
        path = tmp.name
        tmp.close()
        return path

    @staticmethod
    def _safe_unlink(path: str | None):
        """Delete a file, ignoring errors."""
        if path:
            try:
                os.unlink(path)
            except OSError:
                pass

    def _generate_audio(self, sentence: str, path: str):
        """Generate MP3 for a piece of text (blocking network call).

        Uses Voxtral when enabled; falls back to edge-tts if Voxtral fails.
        """
        if self._mistral:
            api_key, voice_id, ref_audio, all_hints, expressiveness = self._mistral
            try:
                hints = hints_for_text(all_hints, sentence)
                try:
                    audio = mistral_speech(sentence, api_key, voice_id, ref_audio, hints, expressiveness)
                except RuntimeError as e:
                    # One bad hint rejects the whole request: read it without hints rather than with Edge
                    if not hints or not str(e).startswith(("HTTP 422", "HTTP 400")):
                        raise
                    log.warning("Voxtral rejected pronunciation hints %s: %s", sorted(hints), e)
                    hints = {}
                    audio = mistral_speech(sentence, api_key, voice_id, ref_audio, expressiveness=expressiveness)
                with open(path, "wb") as f:
                    f.write(audio)
                log.info(
                    "TTS: %d chars read by Voxtral (%s, expressiveness %s)%s",
                    len(sentence),
                    "voice clip" if ref_audio else voice_id,
                    expressiveness or "default",
                    f", hints: {', '.join(sorted(hints))}" if hints else "",
                )
                return
            except Exception as e:  # pylint: disable=broad-except
                log.warning("Voxtral TTS failed, using edge-tts: %s", e)
                if not self._mistral_failed:
                    self._mistral_failed = True
                    self.error.emit(tr("tts.error.mistral_fallback", error=e))

        import edge_tts

        communicate = edge_tts.Communicate(sentence, self.VOICE)
        asyncio.run(communicate.save(path))
        log.info("TTS: %d chars read by Edge (%s)", len(sentence), self.VOICE)

    def _bg_generate(self, sentence: str, result: list):
        """Background thread: generate audio only. result = [path, error]."""
        try:
            self._generate_audio(sentence, result[0])
        except Exception as e:
            result[1] = e

    @Slot(str)
    def _on_speak(self, text: str):
        """Generate and play speech with pipelined sentence generation."""
        if not self._is_available:
            self.error.emit(tr("tts.error.unavailable"))
            return
        try:
            clean = self._clean_text(text)
            if not clean:
                self.finished.emit()
                return

            self._stop_requested = False
            self._paused = False
            self._mistral_failed = False
            self._mistral = self._mistral_settings()
            self.started.emit()

            sentences = self._mistral_pieces(clean) if self._mistral else self._split_sentences(clean)
            if not sentences:
                self.finished.emit()
                return

            # Generate first sentence synchronously (nothing to play yet)
            current_path = self._new_tmp()
            self._generate_audio(sentences[0], current_path)

            for i in range(len(sentences)):
                if self._stop_requested:
                    self._safe_unlink(current_path)
                    break

                # Respect pause between sentences
                while self._paused and not self._stop_requested:
                    time.sleep(0.05)

                if self._stop_requested:
                    self._safe_unlink(current_path)
                    break

                # Pipeline: start generating next sentence in background
                bg_thread = None
                next_result = [None, None]  # [path, error]
                if i + 1 < len(sentences) and not self._stop_requested:
                    next_result[0] = self._new_tmp()
                    bg_thread = threading.Thread(
                        target=self._bg_generate,
                        args=(sentences[i + 1], next_result),
                        daemon=True,
                    )
                    bg_thread.start()

                # Play current sentence (non-blocking + poll)
                self._playing = True
                self._player.play(current_path)

                _was_paused = False
                while not self._stop_requested:
                    # Handle pause/resume from the worker thread
                    # (MCI aliases are thread-local on Windows)
                    if self._paused and not _was_paused:
                        self._player.pause()
                        _was_paused = True
                    elif not self._paused and _was_paused:
                        self._player.resume()
                        _was_paused = False

                    if self._player.is_done():
                        break
                    time.sleep(0.02)

                self._player.close()
                self._playing = False
                self._safe_unlink(current_path)

                # Wait for background generation if still running
                if bg_thread:
                    bg_thread.join(timeout=150)

                if self._stop_requested:
                    self._safe_unlink(next_result[0])
                    break

                if next_result[1]:
                    # Generation failed — skip that sentence
                    self._safe_unlink(next_result[0])
                    continue

                # Advance: next becomes current
                current_path = next_result[0]

            self.finished.emit()

        except Exception as e:
            self._playing = False
            if not self._stop_requested:
                self.error.emit(tr("tts.error.generic", error=e))
            else:
                self.finished.emit()

    def pause(self):
        """Request pause. The worker thread applies it to the player."""
        if self._playing and not self._paused:
            self._paused = True
            self.paused.emit()

    def resume(self):
        """Request resume. The worker thread applies it to the player."""
        if self._paused:
            self._paused = False
            self.resumed.emit()

    def stop(self):
        """Request stop. The worker thread closes the clip."""
        self._stop_requested = True
        self._paused = False


def create_tts_thread() -> tuple[QThread, TTSEngine]:
    """Create a TTS engine in its own thread."""
    thread = QThread()
    engine = TTSEngine()
    engine.moveToThread(thread)
    thread.started.connect(engine.init_engine)
    return thread, engine
