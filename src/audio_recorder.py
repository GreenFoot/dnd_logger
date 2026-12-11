"""Audio recorder using sounddevice with streaming architecture."""

import ctypes
import os
import queue
import subprocess
import sys
import threading
from datetime import datetime

import numpy as np
import sounddevice as sd
import soundfile as sf
from PySide6.QtCore import QObject, QTimer, Signal

from .i18n import tr
from .utils import ensure_dir, sessions_dir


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

    _SENTINEL = None  # signals writer thread to stop
    _SILENCE_THRESHOLD = 0.01  # RMS below this counts as silence
    _SILENCE_BLOCKS = 30  # consecutive silent blocks needed (~1.5s at 50ms/block)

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

            # Determine device index
            dev_index = device
            if dev_index is None:
                dev_index = self._config.get("audio_device", None)

            # Start input stream
            self._stream = sd.InputStream(
                samplerate=sr,
                channels=ch,
                dtype="int16",
                device=dev_index,
                callback=self._audio_callback,
                blocksize=int(sr * 0.05),  # 50ms blocks
            )
            self._stream.start()
            self._is_recording = True
            self._is_paused = False
            self._elapsed = 0
            self._timer.start()
            self._keep_screen_awake(True)
            self.recording_started.emit()

        except Exception as e:
            self.error_occurred.emit(tr("recorder.error.recording", error=e))
            self._cleanup_on_error()

    def pause_recording(self):
        """Pause recording — stop the stream but keep the file open."""
        if not self._is_recording or self._is_paused:
            return
        try:
            if self._stream:
                self._stream.stop()
            self._is_paused = True
            self._timer.stop()
            self.recording_paused.emit()
        except Exception as e:
            self.error_occurred.emit(tr("recorder.error.pause", error=e))

    def resume_recording(self):
        """Resume a paused recording — restart the stream."""
        if not self._is_recording or not self._is_paused:
            return
        try:
            if self._stream:
                self._stream.start()
            self._is_paused = False
            self._timer.start()
            self.recording_resumed.emit()
        except Exception as e:
            self.error_occurred.emit(tr("recorder.error.resume", error=e))

    def stop_recording(self) -> str | None:
        """Stop recording and return path to WAV file."""
        if not self._is_recording:
            return None
        self._is_recording = False
        self._is_paused = False
        self._timer.stop()

        # Stop input stream
        if self._stream:
            try:
                self._stream.stop()
                self._stream.close()
            except Exception:
                pass
            self._stream = None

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
        if status:
            pass  # Could log status flags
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

    def _tick(self):
        """Update duration counter every second."""
        self._elapsed += 1
        self.duration_update.emit(self._elapsed)

    def _cleanup_on_error(self):
        """Clean up resources after an error."""
        if self._stream:
            try:
                self._stream.close()
            except Exception:
                pass
            self._stream = None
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
