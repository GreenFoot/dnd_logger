"""Dialogs for voice profiles: recording players before a session, naming speakers after one."""

import logging

import numpy as np
import sounddevice as sd
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from .i18n import tr
from .voice_profiles import (
    MIN_SPEECH_SECONDS,
    PROFILE_SR,
    clip_from_segments,
    delete_profile,
    load_profile_audio,
    load_profiles,
    save_profile,
    speech_seconds,
)

log = logging.getLogger("dndlogger.voices")

_MAX_RECORD_SECONDS = 20


def _play(samples: np.ndarray, sr: int) -> None:
    """Play a clip, interrupting whatever was playing."""
    try:
        sd.stop()
        sd.play(samples, sr)
    except Exception:  # pylint: disable=broad-except
        log.exception("Playback failed")


class VoiceCalibrationDialog(QDialog):
    """Lets each player record a reference clip of their voice for the active campaign."""

    def __init__(self, config: dict, parent=None):
        """Initialize the dialog.

        Args:
            config: App config (the active campaign's voices are edited).
            parent: Parent widget.
        """
        super().__init__(parent)
        self._config = config
        self._stream = None
        self._blocks = []
        self._recording_name = ""
        self._sample_rate = config.get("sample_rate", 16000)
        self._elapsed = 0.0

        self.setWindowTitle(tr("voices.calib.title"))
        self.setMinimumSize(560, 520)
        layout = QVBoxLayout(self)

        hint = QLabel(tr("voices.calib.hint"))
        hint.setWordWrap(True)
        hint.setObjectName("subheading")
        layout.addWidget(hint)

        if not config.get("diarize", False):
            warn = QLabel(tr("voices.calib.diarize_off"))
            warn.setWordWrap(True)
            warn.setStyleSheet("color: #e8a824;")
            layout.addWidget(warn)

        read_label = QLabel(tr("voices.calib.read_label"))
        layout.addWidget(read_label)
        read_text = QLabel(tr("voices.calib.read_text"))
        read_text.setWordWrap(True)
        read_text.setFrameShape(QFrame.Shape.StyledPanel)
        read_text.setStyleSheet("font-size: 14px; font-style: italic; padding: 10px;")
        layout.addWidget(read_text)

        # Saved voices
        self._rows = QWidget()
        self._rows_layout = QGridLayout(self._rows)
        self._rows_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self._rows)
        layout.addWidget(scroll, 1)

        # New recording
        add_row = QHBoxLayout()
        self._name_edit = QLineEdit()
        self._name_edit.setPlaceholderText(tr("voices.calib.name_placeholder"))
        self._name_edit.returnPressed.connect(self._toggle_recording)
        self._btn_record = QPushButton(tr("voices.calib.btn_record"))
        self._btn_record.setObjectName("btn_record")
        self._btn_record.clicked.connect(self._toggle_recording)
        add_row.addWidget(self._name_edit, 1)
        add_row.addWidget(self._btn_record)
        layout.addLayout(add_row)

        self._level = QProgressBar()
        self._level.setRange(0, 100)
        self._level.setTextVisible(False)
        self._level.setMaximumHeight(10)
        layout.addWidget(self._level)

        self._status = QLabel("")
        self._status.setWordWrap(True)
        layout.addWidget(self._status)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self._timer = QTimer(self)
        self._timer.setInterval(100)
        self._timer.timeout.connect(self._on_tick)

        self._refresh()

    # --- Saved voices list ---

    def _refresh(self):
        """Rebuild the list of saved voices."""
        while self._rows_layout.count():
            item = self._rows_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        profiles = load_profiles(self._config)
        if not profiles:
            empty = QLabel(tr("voices.calib.empty"))
            empty.setStyleSheet("color: gray;")
            self._rows_layout.addWidget(empty, 0, 0)
            return

        for row, profile in enumerate(profiles):
            name = profile["name"]
            self._rows_layout.addWidget(QLabel(f"<b>{name}</b>"), row, 0)
            self._rows_layout.addWidget(
                QLabel(tr("voices.calib.duration", seconds=profile.get("seconds", "?"))), row, 1
            )
            btn_play = QPushButton(tr("voices.calib.btn_play"))
            btn_play.clicked.connect(lambda _c=False, p=profile: self._play_profile(p))
            btn_redo = QPushButton(tr("voices.calib.btn_rerecord"))
            btn_redo.clicked.connect(lambda _c=False, n=name: self._rerecord(n))
            btn_delete = QPushButton(tr("voices.calib.btn_delete"))
            btn_delete.clicked.connect(lambda _c=False, n=name: self._delete(n))
            self._rows_layout.addWidget(btn_play, row, 2)
            self._rows_layout.addWidget(btn_redo, row, 3)
            self._rows_layout.addWidget(btn_delete, row, 4)

    def _play_profile(self, profile: dict):
        try:
            _play(load_profile_audio(self._config, profile), PROFILE_SR)
        except Exception as e:  # pylint: disable=broad-except
            self._set_status(tr("voices.calib.error", error=e), error=True)

    def _rerecord(self, name: str):
        if self._stream is not None:
            return
        self._name_edit.setText(name)
        self._start_recording()

    def _delete(self, name: str):
        if self._stream is not None:
            return
        delete_profile(self._config, name)
        self._refresh()

    # --- Recording ---

    def _set_status(self, text: str, error: bool = False):
        self._status.setText(text)
        self._status.setStyleSheet("color: #ff6b6b;" if error else "color: #7ec83a;")

    def _toggle_recording(self):
        if self._stream is None:
            self._start_recording()
        else:
            self._stop_recording()

    def _start_recording(self):
        name = self._name_edit.text().strip()
        if not name:
            self._set_status(tr("voices.calib.need_name"), error=True)
            self._name_edit.setFocus()
            return
        sd.stop()
        self._blocks = []
        self._recording_name = name
        self._elapsed = 0.0
        try:
            self._stream = sd.InputStream(
                samplerate=self._sample_rate,
                channels=1,
                dtype="int16",
                device=self._config.get("audio_device", None),
                callback=self._on_audio,
                blocksize=int(self._sample_rate * 0.05),
            )
            self._stream.start()
        except Exception as e:  # pylint: disable=broad-except
            self._stream = None
            self._set_status(tr("voices.calib.error", error=e), error=True)
            return
        self._btn_record.setText(tr("voices.calib.btn_stop"))
        self._name_edit.setEnabled(False)
        self._timer.start()
        self._on_tick()

    def _on_audio(self, indata, frames, time_info, status):  # pylint: disable=unused-argument
        """PortAudio callback: keep a copy of each block."""
        self._blocks.append(indata[:, 0].copy())

    def _on_tick(self):
        self._elapsed += self._timer.interval() / 1000.0
        if self._blocks:
            last = self._blocks[-1].astype(np.float32) / 32768.0
            self._level.setValue(int(min(np.sqrt(np.mean(last**2)) * 500, 100)))
        self._set_status(tr("voices.calib.recording", name=self._recording_name, seconds=int(self._elapsed)))
        if self._elapsed >= _MAX_RECORD_SECONDS:
            self._stop_recording()

    def _stop_recording(self):
        self._timer.stop()
        try:
            self._stream.stop()
            self._stream.close()
        except Exception:  # pylint: disable=broad-except
            pass
        self._stream = None
        self._level.setValue(0)
        self._btn_record.setText(tr("voices.calib.btn_record"))
        self._name_edit.setEnabled(True)

        samples = np.concatenate(self._blocks) if self._blocks else np.zeros(0, dtype=np.int16)
        voiced = speech_seconds(samples, self._sample_rate)
        if voiced < MIN_SPEECH_SECONDS:
            self._set_status(tr("voices.calib.too_short", seconds=f"{voiced:.1f}"), error=True)
            return
        try:
            save_profile(self._config, self._recording_name, samples, self._sample_rate)
        except Exception as e:  # pylint: disable=broad-except
            self._set_status(tr("voices.calib.error", error=e), error=True)
            return
        self._set_status(tr("voices.calib.saved", name=self._recording_name))
        self._name_edit.clear()
        self._name_edit.setFocus()
        self._refresh()

    def done(self, result):
        """Stop any recording or playback before closing."""
        if self._stream is not None:
            self._timer.stop()
            try:
                self._stream.stop()
                self._stream.close()
            except Exception:  # pylint: disable=broad-except
                pass
            self._stream = None
        sd.stop()
        super().done(result)


class SpeakerNamingDialog(QDialog):
    """Shows the voices found in a recording and lets the user say who each one is.

    The named voices are saved as voice profiles, cut from the recording itself.
    """

    _SAMPLE_CHARS = 110

    def __init__(self, analysis, config: dict, parent=None):
        """Initialize the dialog.

        Args:
            analysis: :class:`transcriber.SpeakerAnalysis` of the recording.
            config: App config (profiles are saved to the active campaign).
            parent: Parent widget.
        """
        super().__init__(parent)
        self._analysis = analysis
        self._config = config
        self._combos = {}
        self.saved_names = []

        self.setWindowTitle(tr("voices.identify.title"))
        self.setMinimumSize(640, 420)
        layout = QVBoxLayout(self)

        hint = QLabel(tr("voices.identify.hint"))
        hint.setWordWrap(True)
        hint.setObjectName("subheading")
        layout.addWidget(hint)

        grid_host = QWidget()
        grid = QGridLayout(grid_host)
        grid.setAlignment(Qt.AlignmentFlag.AlignTop)
        grid.setColumnStretch(2, 1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(grid_host)
        layout.addWidget(scroll, 1)

        known = [p["name"] for p in load_profiles(config)]
        for row, (speaker, segs) in enumerate(self._speakers()):
            talk = sum(s["end"] - s["start"] for s in segs)
            longest = max(segs, key=lambda s: s["end"] - s["start"])
            sample = longest["text"].strip()
            if len(sample) > self._SAMPLE_CHARS:
                sample = sample[: self._SAMPLE_CHARS].rstrip() + "…"

            title = QLabel(
                f"<b>{speaker}</b><br><span style='color: gray;'>"
                f"{tr('voices.identify.talk_time', seconds=int(talk))}</span>"
            )
            btn_play = QPushButton(tr("voices.calib.btn_play"))
            btn_play.clicked.connect(lambda _c=False, s=longest: self._play_segment(s))
            text = QLabel(f"« {sample} »")
            text.setWordWrap(True)
            combo = QComboBox()
            combo.setEditable(True)
            combo.addItem("")
            combo.addItems(known)
            combo.lineEdit().setPlaceholderText(tr("voices.identify.name_placeholder"))
            combo.setMinimumWidth(150)
            self._combos[speaker] = combo

            grid.addWidget(title, row, 0)
            grid.addWidget(btn_play, row, 1)
            grid.addWidget(text, row, 2)
            grid.addWidget(combo, row, 3)

        self._status = QLabel("")
        self._status.setStyleSheet("color: #ff6b6b;")
        layout.addWidget(self._status)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Save).setObjectName("btn_gold")
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _speakers(self) -> list[tuple[str, list[dict]]]:
        """Return each speaker id with its segments, in order of first appearance."""
        groups = {}
        for seg in self._analysis.segments:
            groups.setdefault(seg["speaker"], []).append(seg)
        return list(groups.items())

    def _play_segment(self, segment: dict):
        sr = self._analysis.sample_rate
        start = int(segment["start"] * sr)
        end = int(min(segment["end"], segment["start"] + 12) * sr)
        _play(self._analysis.samples[start:end], sr)

    def _save(self):
        """Save a voice profile for every named speaker, merging ids given the same name."""
        by_name = {}
        speakers = dict(self._speakers())
        for speaker, combo in self._combos.items():
            name = combo.currentText().strip()
            if name:
                by_name.setdefault(name.casefold(), (name, []))[1].extend(speakers[speaker])

        sr = self._analysis.sample_rate
        too_little = []
        for name, segs in by_name.values():
            clip = clip_from_segments(self._analysis.samples, sr, segs)
            if speech_seconds(clip, sr) < MIN_SPEECH_SECONDS:
                too_little.append(name)
                continue
            save_profile(self._config, name, clip, sr)
            if name not in self.saved_names:
                self.saved_names.append(name)
        if too_little:
            # Keep the dialog open: the user can clear those names and save again.
            self._status.setText(tr("voices.identify.too_little", name=", ".join(too_little)))
            return
        self.accept()

    def done(self, result):
        """Stop playback before closing."""
        sd.stop()
        super().done(result)
