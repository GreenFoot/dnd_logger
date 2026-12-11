"""Audio recorder using sounddevice with streaming architecture."""

import ctypes
import logging
import os
import queue
import subprocess
import sys
import threading
import time
from datetime import datetime

import numpy as np
import sounddevice as sd
import soundfile as sf
from PySide6.QtCore import QObject, QTimer, Signal

from .i18n import tr
from .utils import ensure_dir, sessions_dir

log = logging.getLogger(__name__)


def _rescan_devices():
    """Restart PortAudio so it sees devices plugged in or removed since it started."""
    try:
        sd._terminate()  # pylint: disable=protected-access
        sd._initialize()  # pylint: disable=protected-access
    except Exception as e:
        log.warning("Could not re-scan audio devices: %s", e)


class AudioRecorder(QObject):
    """Streams mic audio to a WAV file via a writer thread."""

    recording_started = Signal()
    recording_stopped = Signal(str)  # path to WAV
    recording_paused = Signal()
    recording_resumed = Signal()
    level_update = Signal(float)  # 0.0-1.0 RMS level
    duration_update = Signal(int)  # seconds elapsed
    error_occurred = Signal(str)
    silence_detected = Signal()  # emitted once per silence period
    device_lost = Signal()  # the input stopped delivering audio; reconnecting
    device_switched = Signal(str)  # recording resumed from this input after a loss or fallback

    _SENTINEL = None  # signals writer thread to stop
    _SILENCE_THRESHOLD = 0.01  # RMS below this counts as silence
    _SILENCE_BLOCKS = 30  # consecutive silent blocks needed (~1.5s at 50ms/block)
    _STALL_SECONDS = 2.0  # no callback for this long means the input is gone
    _RETRY_SECONDS = 2.0  # delay between reconnection attempts

    # Windows SetThreadExecutionState flags to keep screen awake
    _ES_CONTINUOUS = 0x80000000
    _ES_SYSTEM_REQUIRED = 0x00000001
    _ES_DISPLAY_REQUIRED = 0x00000002

    def __init__(self, config: dict, parent=None):
        super().__init__(parent)
        self._config = config
        self._stream = None
        self._queue = queue.Queue()
        self._writer_thread = None
        self._wav_path = None
        self._caffeinate = None
        self._is_recording = False
        self._is_paused = False
        self._elapsed = 0
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._tick)

        # Watches the input stream for the whole recording: an unplugged mic does not
        # raise anything, PortAudio just stops calling back (macOS) or ends the stream.
        self._watch_timer = QTimer(self)
        self._watch_timer.setInterval(1000)
        self._watch_timer.timeout.connect(self._watch_stream)
        self._last_callback = 0.0
        self._next_retry = 0.0
        self._device_lost = False
        self._device_name = None

        # Silence detection state
        self._silence_frames = 0
        self._silence_emitted = False

        # Pending audio buffer for live transcription
        self._pending_audio = []
        self._pending_samples = 0
        self._taken_samples = 0  # samples already handed to live transcription
        self._pending_lock = threading.Lock()

        self._sf = None

    @property
    def is_recording(self) -> bool:
        """Return True if currently recording."""
        return self._is_recording

    @property
    def is_paused(self) -> bool:
        """Return True if recording is paused."""
        return self._is_paused

    @property
    def is_device_lost(self) -> bool:
        """Return True while the input is gone and the recorder is waiting for one."""
        return self._device_lost

    @property
    def wav_path(self) -> str | None:
        """Return the path to the current WAV file, or None."""
        return self._wav_path

    def start_recording(self, device=None):
        """Start recording audio from the given device."""
        if self._is_recording:
            return
        try:
            sr = self._config.get("sample_rate", 16000)
            ch = self._config.get("channels", 1)

            # Create session folder
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            session_folder = os.path.join(sessions_dir(self._config), f"session_{ts}")
            ensure_dir(session_folder)
            self._wav_path = os.path.join(session_folder, "recording.wav")

            # Open soundfile for writing
            self._sf = sf.SoundFile(self._wav_path, mode="w", samplerate=sr, channels=ch, subtype="PCM_16")

            # Clear queue
            while not self._queue.empty():
                try:
                    self._queue.get_nowait()
                except queue.Empty:
                    break

            # Reset silence detection
            self._silence_frames = 0
            self._silence_emitted = False

            # Reset pending audio buffer
            with self._pending_lock:
                self._pending_audio.clear()
                self._pending_samples = 0
                self._taken_samples = 0

            # Start writer thread
            self._writer_thread = threading.Thread(target=self._writer_loop, daemon=True)
            self._writer_thread.start()

            if device is None:
                device, name, preferred = self._resolve_device()
            else:
                name, preferred = sd.query_devices(device)["name"], True
            self._open_stream(device)
            self._device_name = name
            self._device_lost = False
            self._is_recording = True
            self._is_paused = False
            self._elapsed = 0
            self._timer.start()
            self._watch_timer.start()
            self._keep_screen_awake(True)
            self.recording_started.emit()
            if not preferred:
                self.device_switched.emit(name)

        except Exception as e:
            self.error_occurred.emit(tr("recorder.error.recording", error=e))
            self._cleanup_on_error()

    def pause_recording(self):
        """Pause recording — close the stream but keep the file open."""
        if not self._is_recording or self._is_paused:
            return
        try:
            self._close_stream()
            self._is_paused = True
            self._timer.stop()
            self.recording_paused.emit()
        except Exception as e:
            self.error_occurred.emit(tr("recorder.error.pause", error=e))

    def resume_recording(self):
        """Resume a paused recording on a freshly opened stream.

        The devices are re-scanned, so a mic plugged back in while paused is picked up
        again. When no input can be opened, the recording waits for one, as after a loss.
        """
        if not self._is_recording or not self._is_paused:
            return
        self._is_paused = False
        self.recording_resumed.emit()
        if not self._reconnect():
            self._on_device_lost()
            return
        self._timer.start()
        if self._device_lost:
            self._device_lost = False
            self.device_switched.emit(self._device_name)

    def stop_recording(self) -> str | None:
        """Stop recording and return path to WAV file."""
        if not self._is_recording:
            return None
        self._is_recording = False
        self._is_paused = False
        self._device_lost = False
        self._timer.stop()
        self._watch_timer.stop()
        self._close_stream()

        # Signal writer thread to finish
        self._queue.put(self._SENTINEL)
        if self._writer_thread:
            self._writer_thread.join(timeout=5)
            self._writer_thread = None

        # Close soundfile
        if self._sf:
            try:
                self._sf.close()
            except Exception:
                pass
            self._sf = None

        self._keep_screen_awake(False)
        path = self._wav_path
        self.recording_stopped.emit(path)
        return path

    def take_pending_audio(self) -> tuple | None:
        """Detach the pending live-transcription buffer without encoding it.

        Only the buffer hand-off happens here, because this runs on the GUI thread.
        Concatenating and FLAC-encoding the samples is left to the caller's worker
        thread: the buffer keeps growing for as long as a live chunk is in flight,
        so encoding it here would block the UI for longer the slower the API gets.

        Returns:
            A ``(blocks, samplerate, flac_path, offset, recording)`` tuple to hand to a
            worker, or None when no audio is pending. ``offset`` is where the blocks
            start in the recording, in seconds, and ``recording`` its file name.
        """
        sr = self._config.get("sample_rate", 16000)
        with self._pending_lock:
            if not self._pending_audio:
                return None
            blocks = self._pending_audio
            offset = self._taken_samples / sr
            self._taken_samples += self._pending_samples
            self._pending_audio = []
            self._pending_samples = 0

        session_dir = os.path.dirname(self._wav_path)
        ts = datetime.now().strftime("%H%M%S_%f")
        flac_path = os.path.join(session_dir, f"live_chunk_{ts}.flac")
        return blocks, sr, flac_path, offset, os.path.basename(self._wav_path)

    def _audio_callback(self, indata, frames, time_info, status):
        """Called by PortAudio in its own thread — just enqueue data."""
        self._last_callback = time.monotonic()
        self._queue.put(indata.copy())
        # Calculate RMS for VU meter
        rms = np.sqrt(np.mean(indata.astype(np.float32) ** 2)) / 32768.0
        self.level_update.emit(min(rms * 5, 1.0))  # Scale up for visibility

        # Silence detection
        if rms < self._SILENCE_THRESHOLD:
            self._silence_frames += 1
            if self._silence_frames >= self._SILENCE_BLOCKS and not self._silence_emitted:
                self._silence_emitted = True
                self.silence_detected.emit()
        else:
            self._silence_frames = 0
            self._silence_emitted = False

    def _writer_loop(self):
        """Writer thread: pulls data from queue and writes to disk."""
        while True:
            data = self._queue.get()
            if data is self._SENTINEL:
                break
            try:
                self._sf.write(data)
                with self._pending_lock:
                    self._pending_audio.append(data)
                    self._pending_samples += len(data)
            except Exception:
                break

    def _open_stream(self, device):
        """Open and start an input stream on ``device`` (a PortAudio index, None for the default)."""
        sr = self._config.get("sample_rate", 16000)
        self._stream = sd.InputStream(
            samplerate=sr,
            channels=self._config.get("channels", 1),
            dtype="int16",
            device=device,
            callback=self._audio_callback,
            blocksize=int(sr * 0.05),  # 50ms blocks
        )
        self._last_callback = time.monotonic()
        try:
            self._stream.start()
        except Exception:
            self._close_stream()
            raise

    def _close_stream(self):
        """Abort and close the input stream, ignoring errors from a vanished device."""
        stream, self._stream = self._stream, None
        if stream is None:
            return
        try:
            stream.abort()
        except Exception:
            pass
        try:
            stream.close()
        except Exception:
            pass

    def _resolve_device(self) -> tuple:
        """Re-scan the devices and pick the input to record from.

        PortAudio lists devices only when it initializes, and its indices shift when a
        device comes or goes, so the configured input is looked up again by name. When
        it is gone, the system default input is used instead.

        Returns:
            ``(index, name, preferred)``: the PortAudio index (None for the default
            input), the device name, and whether it is the configured input.
        """
        _rescan_devices()
        name = self._config.get("audio_device_name")
        index = self._config.get("audio_device")
        if name:
            for dev in self.list_devices():
                if dev["name"] == name:
                    return dev["index"], name, True
            log.warning("Input %r not found, recording from the default input", name)
        elif index is not None:
            # Older config without the name: trust the index if it is still an input.
            try:
                dev = sd.query_devices(index)
                if dev["max_input_channels"] > 0:
                    return index, dev["name"], True
            except Exception:
                pass
            log.warning("Input #%s not found, recording from the default input", index)
        default = sd.query_devices(kind="input")["name"]
        return None, default, not name and index is None

    def _watch_stream(self):
        """Notice a vanished input, and retry opening one while it is gone."""
        if not self._is_recording or self._is_paused:
            return
        if self._device_lost:
            if time.monotonic() >= self._next_retry and self._reconnect():
                self._device_lost = False
                self._timer.start()
                self.device_switched.emit(self._device_name)
            return
        stalled = time.monotonic() - self._last_callback > self._STALL_SECONDS
        if stalled or self._stream is None or not self._stream.active:
            self._on_device_lost()

    def _on_device_lost(self):
        """Stop the clock and wait for an input; the WAV file stays open."""
        log.warning("Audio input stopped delivering audio (device %r); waiting for one", self._device_name)
        self._close_stream()
        self._device_lost = True
        self._timer.stop()
        self.level_update.emit(0.0)
        self.device_lost.emit()
        self._next_retry = 0.0
        self._watch_stream()

    def _reconnect(self) -> bool:
        """Try to open an input again. Returns True when audio flows again."""
        self._next_retry = time.monotonic() + self._RETRY_SECONDS
        self._close_stream()
        try:
            device, name, _ = self._resolve_device()
            self._open_stream(device)
        except Exception as e:
            log.info("No audio input available yet: %s", e)
            return False
        log.info("Recording from %r", name)
        self._device_name = name
        return True

    def _tick(self):
        """Update duration counter every second."""
        self._elapsed += 1
        self.duration_update.emit(self._elapsed)

    def _cleanup_on_error(self):
        """Clean up resources after an error."""
        self._watch_timer.stop()
        self._close_stream()
        if hasattr(self, "_sf") and self._sf:
            try:
                self._sf.close()
            except Exception:
                pass
            self._sf = None
        self._is_recording = False
        self._is_paused = False
        self._keep_screen_awake(False)

    def _keep_screen_awake(self, keep_awake: bool):
        """Prevent or allow the system and display to sleep while recording."""
        if sys.platform == "darwin":
            self._caffeinate_mac(keep_awake)
            return
        try:
            if keep_awake:
                flags = self._ES_CONTINUOUS | self._ES_SYSTEM_REQUIRED | self._ES_DISPLAY_REQUIRED
            else:
                flags = self._ES_CONTINUOUS
            ctypes.windll.kernel32.SetThreadExecutionState(flags)
        except Exception:
            pass

    def _caffeinate_mac(self, keep_awake: bool):
        """Run ``caffeinate`` tied to this process for as long as recording lasts."""
        if self._caffeinate and self._caffeinate.poll() is None:
            if keep_awake:
                return
            self._caffeinate.terminate()
        self._caffeinate = None
        if keep_awake:
            try:
                self._caffeinate = subprocess.Popen(["caffeinate", "-dims", "-w", str(os.getpid())])
            except OSError:
                pass

    @staticmethod
    def list_devices() -> list[dict]:
        """Return list of available input devices."""
        devices = []
        try:
            for i, dev in enumerate(sd.query_devices()):
                if dev["max_input_channels"] > 0:
                    devices.append(
                        {
                            "index": i,
                            "name": dev["name"],
                            "channels": dev["max_input_channels"],
                            "sample_rate": dev["default_samplerate"],
                        }
                    )
        except Exception:
            pass
        return devices
