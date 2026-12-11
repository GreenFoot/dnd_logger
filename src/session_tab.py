"""Session Tab — recording controls, transcript, and summary display."""

import glob
import json
import logging
import os
import shutil
import time
from datetime import datetime

import soundfile as sf
from PySide6.QtCore import QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import (
    QAction,
    QColor,
    QIcon,
    QKeySequence,
    QPainter,
    QPen,
    QPixmap,
    QShortcut,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from . import themed_dialogs
from .audio_order_dialog import AudioOrderDialog
from .audio_recorder import AudioRecorder
from .freeze_watchdog import FreezeWatchdog
from .i18n import tr
from .quest_extractor import QuestProposalDialog, start_quest_extraction
from .snow_particles import AuroraShimmerOverlay, SnowParticleOverlay
from .summarizer import start_summarization
from .transcriber import (
    ANALYSIS_MAX_MINUTES,
    is_transcript_file,
    load_segments,
    save_segments,
    start_live_transcription,
    start_rename_speakers,
    start_speaker_analysis,
    start_transcription,
)
from .utils import (
    active_campaign_name,
    ensure_dir,
    format_duration,
    format_file_size,
    sessions_dir,
)
from .voice_dialogs import SpeakerNamingDialog, VoiceCalibrationDialog

log = logging.getLogger("dndlogger.session")


class _ThinDivider(QWidget):
    """A thin accent divider line with a small center diamond. Height: 12px."""

    def __init__(self, parent=None, accent_color=None):
        super().__init__(parent)
        self._accent = accent_color or QColor(201, 168, 50)
        self.setFixedHeight(12)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet("background: transparent;")

    def set_accent_color(self, color: QColor):
        """Update the divider accent color and repaint."""
        self._accent = color
        self.update()

    def paintEvent(self, event):
        """Draw a thin accent line with a center diamond ornament."""
        from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        cy = self.height() / 2
        margin = 40

        # Thin accent line
        line_color = QColor(self._accent)
        line_color.setAlpha(70)
        painter.setPen(QPen(line_color, 1.0))
        painter.drawLine(int(margin), int(cy), int(w - margin), int(cy))

        # Center diamond
        diamond = QPainterPath()
        ds = 4
        diamond.moveTo(w / 2, cy - ds)
        diamond.lineTo(w / 2 + ds, cy)
        diamond.lineTo(w / 2, cy + ds)
        diamond.lineTo(w / 2 - ds, cy)
        diamond.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        fill_color = QColor(self._accent)
        fill_color.setAlpha(100)
        painter.setBrush(fill_color)
        painter.drawPath(diamond)

        painter.end()


class _DropOverlay(QWidget):
    """Semi-transparent overlay shown when dragging audio files over the session tab."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def paintEvent(self, event):  # noqa: N802 — Qt override
        """Draw the dashed-border drop zone overlay."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Semi-transparent dark background
        painter.fillRect(self.rect(), QColor(0, 0, 0, 160))

        # Dashed gold border
        pen = QPen(QColor(212, 175, 55), 2, Qt.PenStyle.DashLine)
        painter.setPen(pen)
        margin = 12
        painter.drawRoundedRect(margin, margin, self.width() - 2 * margin, self.height() - 2 * margin, 8, 8)

        # Text
        painter.setPen(QColor(230, 214, 170))
        font = painter.font()
        font.setPointSize(14)
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(self.rect().adjusted(0, -16, 0, 0), Qt.AlignmentFlag.AlignCenter, tr("session.drop.hint"))

        font.setPointSize(10)
        font.setBold(False)
        painter.setFont(font)
        painter.setPen(QColor(180, 165, 130))
        painter.drawText(self.rect().adjusted(0, 20, 0, 0), Qt.AlignmentFlag.AlignCenter, tr("session.drop.formats"))

        painter.end()


def _make_divider() -> QWidget:
    """Create a thin gold divider widget (standalone helper)."""
    return _ThinDivider()


def _make_tts_icon(size: int = 20) -> QIcon:
    """Draw a speaker icon with sound waves for TTS playback."""
    pix = QPixmap(size, size)
    pix.fill(QColor(0, 0, 0, 0))
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    gold = QColor(212, 175, 55)
    p.setPen(QPen(gold, 1.6))
    cy = size // 2

    # Speaker back plate
    p.drawLine(2, cy - 2, 5, cy - 2)
    p.drawLine(2, cy + 2, 5, cy + 2)
    p.drawLine(2, cy - 2, 2, cy + 2)

    # Speaker cone
    p.drawLine(5, cy - 2, 9, cy - 5)
    p.drawLine(5, cy + 2, 9, cy + 5)
    p.drawLine(9, cy - 5, 9, cy + 5)

    # Sound wave arcs
    p.drawArc(11, cy - 4, 4, 8, -45 * 16, 90 * 16)
    p.drawArc(14, cy - 6, 5, 12, -45 * 16, 90 * 16)

    p.end()
    return QIcon(pix)


def _make_bookmark_icon(size: int = 20) -> QIcon:
    """Draw a flag/pennant icon for the bookmark button."""
    pix = QPixmap(size, size)
    pix.fill(QColor(0, 0, 0, 0))
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    gold = QColor(212, 175, 55)
    p.setPen(QPen(gold, 1.6))
    # Flagpole
    p.drawLine(5, 3, 5, 17)
    # Flag (pennant shape)
    from PySide6.QtGui import QPainterPath

    flag = QPainterPath()
    flag.moveTo(5, 3)
    flag.lineTo(16, 6)
    flag.lineTo(5, 10)
    flag.closeSubpath()
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(gold)
    p.drawPath(flag)
    p.end()
    return QIcon(pix)


class PostRecordingDialog(QDialog):
    """Dialog shown after stopping recording with options."""

    TRANSCRIBE = "transcribe"
    RE_RECORD = "re_record"
    SAVE_ONLY = "save_only"

    def __init__(self, wav_path: str, duration: int, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("session.post.title"))
        self.setMinimumWidth(400)
        self.result_action = self.SAVE_ONLY

        layout = QVBoxLayout(self)

        # Info
        size = os.path.getsize(wav_path) if os.path.exists(wav_path) else 0
        info = QLabel(
            f"{tr('session.post.duration')} {format_duration(duration)}\n"
            f"{tr('session.post.size')} {format_file_size(size)}\n"
            f"{tr('session.post.file')} {os.path.basename(wav_path)}"
        )
        info.setObjectName("subheading")
        layout.addWidget(info)
        layout.addSpacing(12)

        # Buttons
        btn_layout = QHBoxLayout()

        btn_transcribe = QPushButton(tr("session.post.btn_transcribe"))
        btn_transcribe.setObjectName("btn_gold")
        btn_transcribe.clicked.connect(lambda: self._choose(self.TRANSCRIBE))

        btn_rerecord = QPushButton(tr("session.post.btn_rerecord"))
        btn_rerecord.clicked.connect(lambda: self._choose(self.RE_RECORD))

        btn_save = QPushButton(tr("session.post.btn_save_only"))
        btn_save.clicked.connect(lambda: self._choose(self.SAVE_ONLY))

        btn_layout.addWidget(btn_transcribe)
        btn_layout.addWidget(btn_rerecord)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    def _choose(self, action):
        self.result_action = action
        self.accept()


class _VerticalDotsButton(QToolButton):
    """QToolButton that paints three bold, evenly-spaced vertical dots."""

    _DOT_RADIUS = 3
    _DOT_SPACING = 8

    def paintEvent(self, event):
        """Paint three vertical dots over the default QToolButton background."""
        # Let QToolButton paint background / border via QSS
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        # Use the current text color from the stylesheet
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(self.palette().buttonText().color()))
        cx = self.width() / 2
        cy = self.height() / 2
        for offset in (-self._DOT_SPACING, 0, self._DOT_SPACING):
            p.drawEllipse(
                QRectF(
                    cx - self._DOT_RADIUS,
                    cy + offset - self._DOT_RADIUS,
                    self._DOT_RADIUS * 2,
                    self._DOT_RADIUS * 2,
                )
            )
        p.end()


class _EscLineEdit(QLineEdit):
    """QLineEdit that hides itself on Escape."""

    def keyPressEvent(self, event):
        """Hide on Escape, default behavior otherwise."""
        if event.key() == Qt.Key.Key_Escape:
            self.hide()
            return
        super().keyPressEvent(event)


class SessionTab(QWidget):
    """Recording, transcription, and summarization UI."""

    transcription_completed = Signal()
    summarization_completed = Signal()
    operation_failed = Signal()

    def __init__(self, config: dict, journal_widget=None, quest_log_widget=None, tts_engine=None, parent=None):
        super().__init__(parent)
        self._config = config
        self._journal = journal_widget
        self._quest_log = quest_log_widget
        self._tts_engine = tts_engine
        self._recorder = AudioRecorder(config, self)
        self._transcription_thread = None
        self._transcription_worker = None
        self._summary_thread = None
        self._summary_worker = None
        self._quest_thread = None
        self._quest_worker = None
        self._analysis_thread = None
        self._analysis_worker = None
        self._rename_thread = None
        self._rename_worker = None
        # (thread, worker) pairs kept alive until QThread.finished fires
        self._active_threads = []
        self._current_wav_path = None
        # Every audio file of the current session, in transcription order. Holds a single
        # path for a recording, and one or more paths when audio files are imported.
        self._audio_paths = []
        self._import_folder = None  # session folder holding imported copies, if any
        self._transcribing_file_label = ""  # "file 2/3" prefix while a batch is transcribed
        self._current_transcript = ""
        self._current_summary = ""
        self._elapsed = 0
        self._pulse_timer = None
        self._pulse_state = 0
        self._freeze_watchdog = None

        # Bookmark state
        self._bookmarks = []  # list of {"timestamp": int, "label": str}
        self._bookmark_pending_ts = 0

        # Re-summarize past session state
        self._resummarize_heading = None  # heading text to replace in journal, or None to append

        # Live transcription state
        self._live_transcript_parts = []  # segment texts only (for counting)
        self._live_ordered_parts = []  # segments + bookmark markers in chronological order
        self._live_items = []  # stored transcript items (lines with timing, bookmarks), for renaming later
        self._last_live_transcription = 0.0
        self._live_tx_thread = None
        self._live_tx_worker = None
        self._live_tx_pending = False
        self._stop_after_current = False
        self._is_final_live_chunk = False

        self.setAcceptDrops(True)
        self._drop_overlay = None

        self._build_ui()
        self._connect_signals()
        self._init_tts()
        self._init_recording_effects()

    def _make_divider(self):
        """Create a divider and track it for theme updates."""
        d = _ThinDivider()
        self._dividers.append(d)
        return d

    def set_divider_accent(self, color):
        """Update accent color on all dividers."""
        for d in self._dividers:
            d.set_accent_color(color)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        self._dividers = []

        # === Recording Controls ===
        rec_layout = QHBoxLayout()

        self.btn_record = QPushButton(tr("session.btn.record"))
        self.btn_record.setObjectName("btn_record")

        self.btn_stop = QPushButton(tr("session.btn.stop"))
        self.btn_stop.setObjectName("btn_stop")
        self.btn_stop.setEnabled(False)

        self.btn_bookmark = QPushButton()
        self.btn_bookmark.setIcon(_make_bookmark_icon())
        self.btn_bookmark.setIconSize(QSize(18, 18))
        self.btn_bookmark.setToolTip(tr("session.btn.bookmark_tooltip"))
        self.btn_bookmark.setObjectName("btn_bookmark")
        self.btn_bookmark.setEnabled(False)

        self.duration_label = QLabel("00:00:00")
        self.duration_label.setObjectName("duration_label")
        self.duration_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        rec_layout.addWidget(self.btn_record)
        rec_layout.addWidget(self.btn_stop)
        rec_layout.addWidget(self.btn_bookmark)
        rec_layout.addWidget(self.duration_label)
        layout.addLayout(rec_layout)

        # VU Meter
        self.vu_meter = QProgressBar()
        self.vu_meter.setRange(0, 100)
        self.vu_meter.setValue(0)
        self.vu_meter.setTextVisible(False)
        self.vu_meter.setMaximumHeight(12)
        layout.addWidget(self.vu_meter)

        # Bookmark inline label input (hidden by default)
        self._bookmark_input = _EscLineEdit()
        self._bookmark_input.setPlaceholderText(tr("session.bookmark.placeholder"))
        self._bookmark_input.setMaximumHeight(28)
        self._bookmark_input.hide()
        self._bookmark_input.returnPressed.connect(self._confirm_bookmark)
        layout.addWidget(self._bookmark_input)

        # Status
        self.status_label = QLabel(tr("session.status.ready"))
        self.status_label.setObjectName("status_label")
        layout.addWidget(self.status_label)

        # ── Ornate divider: Recording ↔ Transcript ──
        layout.addWidget(self._make_divider())

        # === Transcript ===
        self._transcript_label = QLabel(tr("session.label.transcription"))
        self._transcript_label.setObjectName("subheading")
        layout.addWidget(self._transcript_label)

        self.transcript_display = QTextEdit()
        self.transcript_display.setObjectName("transcript_display")
        self.transcript_display.setReadOnly(True)
        self.transcript_display.setPlaceholderText(tr("session.placeholder.transcript"))
        self.transcript_display.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.transcript_display.customContextMenuRequested.connect(
            lambda pos: self._tts_context_menu(self.transcript_display, pos)
        )
        layout.addWidget(self.transcript_display)

        # ── Ornate divider: Transcript ↔ Summary ──
        layout.addWidget(self._make_divider())

        # === Summary ===
        summary_header = QHBoxLayout()
        self._summary_label = QLabel(tr("session.label.summary"))
        self._summary_label.setObjectName("subheading")
        summary_header.addWidget(self._summary_label)

        self.btn_tts = QPushButton()
        self.btn_tts.setIcon(_make_tts_icon())
        self.btn_tts.setIconSize(QSize(18, 18))
        self.btn_tts.setToolTip(tr("session.btn.tts_tooltip"))
        self.btn_tts.setFixedWidth(36)
        self.btn_tts.setEnabled(False)
        summary_header.addWidget(self.btn_tts)
        summary_header.addStretch()
        layout.addLayout(summary_header)

        self.summary_display = QTextEdit()
        self.summary_display.setObjectName("summary_display")
        self.summary_display.setReadOnly(True)
        self.summary_display.setPlaceholderText(tr("session.placeholder.summary"))
        self.summary_display.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.summary_display.customContextMenuRequested.connect(
            lambda pos: self._tts_context_menu(self.summary_display, pos)
        )
        layout.addWidget(self.summary_display)

        # ── Ornate divider: Summary ↔ Actions ──
        layout.addWidget(self._make_divider())

        # === Action Buttons ===
        action_layout = QHBoxLayout()

        self.btn_transcribe = QPushButton(tr("session.btn.transcribe"))
        self.btn_transcribe.setObjectName("btn_primary")
        self.btn_transcribe.setEnabled(False)

        self.btn_add_journal = QPushButton(tr("session.btn.add_journal"))
        self.btn_add_journal.setObjectName("btn_gold")
        self.btn_add_journal.setEnabled(False)

        self.btn_update_quests = QPushButton(tr("session.btn.update_quests"))
        self.btn_update_quests.setObjectName("btn_gold")
        self.btn_update_quests.setEnabled(False)

        # Overflow menu for secondary actions
        self._more_menu = QMenu(self)
        self._act_import = self._more_menu.addAction(tr("session.menu.import_audio"))
        self._act_save_audio = self._more_menu.addAction(tr("session.menu.save_audio"))
        self._act_save_audio.setEnabled(False)
        self._act_resummarize = self._more_menu.addAction(tr("session.menu.resummarize_past"))
        self._more_menu.addSeparator()
        self._act_calibrate = self._more_menu.addAction(tr("voices.menu.calibrate"))
        self._act_identify = self._more_menu.addAction(tr("voices.menu.identify"))
        self._act_rename = self._more_menu.addAction(tr("voices.menu.rename"))
        self._more_menu.addSeparator()
        self._act_copy = self._more_menu.addAction(tr("session.menu.copy_summary"))
        self._act_copy.setEnabled(False)

        self.btn_more = _VerticalDotsButton()
        self.btn_more.setObjectName("btn_more")
        self.btn_more.setText("")
        self.btn_more.setToolTip(tr("session.btn.more_tooltip"))
        self.btn_more.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.btn_more.setMenu(self._more_menu)

        action_layout.addWidget(self.btn_transcribe)
        action_layout.addWidget(self.btn_add_journal)
        action_layout.addWidget(self.btn_update_quests)
        action_layout.addWidget(self.btn_more)
        layout.addLayout(action_layout)

    def _update_action_button(self):
        """Set btn_transcribe text and click handler based on transcript state."""
        try:
            self.btn_transcribe.clicked.disconnect()
        except RuntimeError:
            pass
        if self._current_transcript:
            self.btn_transcribe.setText(tr("session.btn.summarize"))
            self.btn_transcribe.clicked.connect(self._start_summarization)
        else:
            self.btn_transcribe.setText(tr("session.btn.transcribe"))
            self.btn_transcribe.clicked.connect(self._start_transcription)

    def _connect_signals(self):
        self.btn_record.clicked.connect(self._on_record_btn_clicked)
        self.btn_stop.clicked.connect(self._stop_recording)
        self.btn_bookmark.clicked.connect(self._add_bookmark)
        self._bookmark_shortcut = QShortcut(QKeySequence(Qt.Key.Key_F2), self)
        self._bookmark_shortcut.activated.connect(self._add_bookmark)
        self.btn_transcribe.clicked.connect(self._start_transcription)
        self.btn_add_journal.clicked.connect(self._add_to_journal)
        self.btn_update_quests.clicked.connect(self._start_quest_extraction)
        self.btn_tts.clicked.connect(self._speak_summary)

        # Overflow menu actions
        self._act_import.triggered.connect(self._import_audio)
        self._act_save_audio.triggered.connect(self._save_audio)
        self._act_resummarize.triggered.connect(self._show_resummarize_dialog)
        self._act_calibrate.triggered.connect(self._show_voice_calibration)
        self._act_identify.triggered.connect(self._start_speaker_identification)
        self._act_rename.triggered.connect(self._start_rename_speakers)
        self._act_copy.triggered.connect(self._copy_summary)

        self._recorder.recording_started.connect(self._on_recording_started)
        self._recorder.recording_stopped.connect(self._on_recording_stopped)
        self._recorder.recording_paused.connect(self._on_recording_paused)
        self._recorder.recording_resumed.connect(self._on_recording_resumed)
        self._recorder.level_update.connect(self._on_level_update)
        self._recorder.duration_update.connect(self._on_duration_update)
        self._recorder.error_occurred.connect(self._on_error)
        self._recorder.silence_detected.connect(self._on_silence_detected)
        self._recorder.device_lost.connect(self._on_device_lost)
        self._recorder.device_switched.connect(self._on_device_switched)

    def _on_tts_finished(self):
        """Re-enable the TTS button (bound method so it runs on the main thread)."""
        self.btn_tts.setEnabled(True)

    def _init_tts(self):
        """Wire up the shared TTS engine signals."""
        if self._tts_engine:
            self._tts_engine.available.connect(self._on_tts_available)
            self._tts_engine.finished.connect(self._on_tts_finished)
            # Engine may already be initialized if thread started before us
            if self._tts_engine.is_available:
                self._on_tts_available(True)

    def _init_recording_effects(self):
        """Set up recording atmosphere overlays."""
        # Snowflake particles
        self._snow_overlay = SnowParticleOverlay(self, num_particles=12)
        self._snow_overlay.hide()

        # Aurora shimmer
        self._aurora_overlay = AuroraShimmerOverlay(self)
        self._aurora_overlay.hide()

        # Watches the GUI thread for the whole of a recording — a freeze there is
        # invisible to logging, because logging itself never gets to run.
        self._freeze_watchdog = FreezeWatchdog(self)

        # Pulse glow timer for record button (slow breathing)
        self._pulse_timer = QTimer(self)
        self._pulse_timer.setInterval(1500)
        self._pulse_timer.timeout.connect(self._pulse_record_button)
        self._pulse_state = 0  # 3-state cycle: 0, 1, 2

    def _on_tts_available(self, available: bool):
        if not available:
            self.btn_tts.setToolTip(tr("session.btn.tts_no_voice"))

    # --- Recording ---

    def _on_record_btn_clicked(self):
        """Handle the record/pause/resume button click based on current state."""
        if not self._recorder.is_recording:
            self._recorder.start_recording()
        elif self._recorder.is_paused:
            self._recorder.resume_recording()
        else:
            self._recorder.pause_recording()

    def _stop_recording(self):
        self._recorder.stop_recording()

    def _on_recording_started(self):
        # Switch button to Pause mode
        self.btn_record.setText(tr("session.btn.pause"))
        self.btn_record.setObjectName("btn_pause")
        self.btn_record.style().unpolish(self.btn_record)
        self.btn_record.style().polish(self.btn_record)
        self.btn_record.setEnabled(True)
        self.btn_stop.setEnabled(True)
        self.btn_bookmark.setEnabled(True)
        self.btn_transcribe.setEnabled(False)
        self.transcript_display.clear()

        # A new recording replaces any previously imported audio batch
        self._audio_paths = []
        self._import_folder = None
        self.status_label.setText(tr("session.status.recording"))
        self.status_label.setStyleSheet("color: #ff6b6b;")

        # Reset bookmarks
        self._bookmarks.clear()
        self._bookmark_input.hide()

        # Reset live transcription state
        self._live_transcript_parts = []
        self._live_ordered_parts = []
        self._live_items = []
        self._last_live_transcription = 0.0
        self._live_tx_pending = False
        self._stop_after_current = False
        self._is_final_live_chunk = False

        self._freeze_watchdog.start("recording")

        # Start recording atmosphere
        self._pulse_state = 0
        self._pulse_timer.start()
        self._snow_overlay.start()
        self._aurora_overlay.start()

    def _on_recording_paused(self):
        """Switch button to Resume mode."""
        self.btn_record.setText(tr("session.btn.resume"))
        self.btn_record.setObjectName("btn_resume")
        self.btn_record.style().unpolish(self.btn_record)
        self.btn_record.style().polish(self.btn_record)
        self.btn_bookmark.setEnabled(False)
        self.status_label.setText(tr("session.status.paused"))
        self.status_label.setStyleSheet("color: #e8a824;")

        # Pause atmosphere effects
        self._pulse_timer.stop()
        self.btn_record.setStyleSheet("")
        self._snow_overlay.stop()
        self._aurora_overlay.stop()

    def _on_recording_resumed(self):
        """Switch button back to Pause mode."""
        self.btn_record.setText(tr("session.btn.pause"))
        self.btn_record.setObjectName("btn_pause")
        self.btn_record.style().unpolish(self.btn_record)
        self.btn_record.style().polish(self.btn_record)
        self.btn_bookmark.setEnabled(True)
        self.status_label.setText(tr("session.status.recording"))
        self.status_label.setStyleSheet("color: #ff6b6b;")

        # Resume atmosphere effects
        self._pulse_state = 0
        self._pulse_timer.start()
        self._snow_overlay.start()
        self._aurora_overlay.start()

    def _on_recording_stopped(self, wav_path: str):
        # Restore button to Record mode
        self.btn_record.setText(tr("session.btn.record"))
        self.btn_record.setObjectName("btn_record")
        self.btn_record.style().unpolish(self.btn_record)
        self.btn_record.style().polish(self.btn_record)
        self.btn_record.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_bookmark.setEnabled(False)
        self._bookmark_input.hide()
        self.vu_meter.setValue(0)
        self._current_wav_path = wav_path
        self._audio_paths = [wav_path]

        # Save bookmarks
        self._save_bookmarks()

        self._freeze_watchdog.stop()

        # Stop recording atmosphere
        self._pulse_timer.stop()
        self.btn_record.setStyleSheet("")
        self._snow_overlay.stop()
        self._aurora_overlay.stop()

        if self._live_transcript_parts or self._live_tx_pending:
            # Live transcription was active — finalize automatically
            self.status_label.setText(tr("session.status.finalizing"))
            self.status_label.setStyleSheet("color: #d4af37;")

            if self._live_tx_pending:
                # A chunk is still being transcribed — queue finalization
                self._stop_after_current = True
            else:
                self._do_final_live_transcription()
        else:
            # No live transcription happened — original dialog flow
            self.status_label.setText(tr("session.status.stopped"))
            self.status_label.setStyleSheet("color: #7ec8e3;")

            dlg = PostRecordingDialog(wav_path, self._elapsed, self)
            dlg.exec()

            if dlg.result_action == PostRecordingDialog.TRANSCRIBE:
                self._start_transcription()
            elif dlg.result_action == PostRecordingDialog.RE_RECORD:
                self.status_label.setText(tr("session.status.ready_rerecord"))
                self.duration_label.setText("00:00:00")
            else:
                self._update_action_button()
                self.btn_transcribe.setEnabled(True)
                self._act_save_audio.setEnabled(True)
                self.status_label.setText(tr("session.status.saved"))

    def _pulse_record_button(self):
        """Cycle the pause button border through 3 states (slow breathing)."""
        colors = ["#8a5a10", "#c48820", "#e8a824"]
        self._pulse_state = (self._pulse_state + 1) % 3
        color = colors[self._pulse_state]
        obj = self.btn_record.objectName()
        self.btn_record.setStyleSheet(f"QPushButton#{obj} {{ border: 2px solid {color}; }}")

    def _import_audio(self):
        """Import one or more existing audio files for transcription."""
        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            tr("session.dialog.import_title"),
            "",
            tr("session.dialog.import_filter"),
        )
        if file_paths:
            self._import_audio_from_paths(file_paths)

    def _import_audio_from_path(self, file_path):
        """Import a single audio file from the given path."""
        self._import_audio_from_paths([file_path])

    def _import_audio_from_paths(self, file_paths):
        """Import audio files, letting the user set their order when there are several.

        Files already imported for the current session are kept and offered in the
        ordering dialog, so audio can be added in several passes. All files end up in
        the same session folder and are transcribed back to back in the listed order.

        Args:
            file_paths: Newly picked or dropped audio file paths.
        """
        candidates = list(self._audio_paths) if self._import_folder else []
        candidates += [p for p in file_paths if p not in candidates]

        if len(candidates) > 1:
            dlg = AudioOrderDialog(candidates, self)
            if dlg.exec() != QDialog.DialogCode.Accepted:
                return
            candidates = dlg.ordered_paths()
        if not candidates:
            return

        # Reuse the import folder when adding to an existing import, else create one
        session_folder = self._import_folder
        if not session_folder:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            session_folder = os.path.join(sessions_dir(self._config), f"session_{ts}_import")
        ensure_dir(session_folder)

        dest_paths = []
        for src in candidates:
            if os.path.dirname(os.path.abspath(src)) == os.path.abspath(session_folder):
                dest_paths.append(src)  # already imported
                continue
            dest_path = self._unique_dest(session_folder, os.path.basename(src))
            try:
                shutil.copy2(src, dest_path)
            except OSError as e:
                self._on_error(tr("session.error.copy_failed", error=e))
                return
            dest_paths.append(dest_path)

        self._import_folder = session_folder
        self._audio_paths = dest_paths
        # Bookmarks, "save audio" and FLAC cleanup only make sense for real audio
        self._current_wav_path = next((p for p in dest_paths if not is_transcript_file(p)), None)
        self._update_action_button()
        self.btn_transcribe.setEnabled(True)
        self._act_save_audio.setEnabled(self._current_wav_path is not None)

        total_size = sum(os.path.getsize(p) for p in dest_paths if os.path.exists(p))
        if len(dest_paths) == 1:
            key = (
                "session.status.imported_transcript" if is_transcript_file(dest_paths[0]) else "session.status.imported"
            )
            self.status_label.setText(tr(key, name=os.path.basename(dest_paths[0]), size=format_file_size(total_size)))
        else:
            self.status_label.setText(
                tr("session.status.imported_multi", count=len(dest_paths), size=format_file_size(total_size))
            )
        self.status_label.setStyleSheet("color: #7ec8e3;")

    @staticmethod
    def _unique_dest(folder, name):
        """Return a path in folder for name, suffixed if a different file already uses it."""
        dest = os.path.join(folder, name)
        # transcript.txt is where the combined transcript is written — never import onto it
        if not os.path.exists(dest) and name.lower() != "transcript.txt":
            return dest
        stem, ext = os.path.splitext(name)
        i = 2
        while os.path.exists(os.path.join(folder, f"{stem}_{i}{ext}")):
            i += 1
        return os.path.join(folder, f"{stem}_{i}{ext}")

    # --- Drag-and-Drop Audio Import ---

    _AUDIO_EXTENSIONS = {".flac", ".wav", ".mp3", ".ogg", ".m4a", ".wma"}
    _TRANSCRIPT_EXTENSIONS = {".txt", ".md", ".text"}

    def _is_audio_file(self, path):
        """Return True if path has a supported audio extension."""
        return os.path.splitext(path)[1].lower() in self._AUDIO_EXTENSIONS

    def _is_importable_file(self, path):
        """Return True if path is an audio file or an already-written transcript."""
        ext = os.path.splitext(path)[1].lower()
        return ext in self._AUDIO_EXTENSIONS or ext in self._TRANSCRIPT_EXTENSIONS

    def dragEnterEvent(self, event):
        """Accept drag if it contains audio file URLs."""
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if any(self._is_importable_file(url.toLocalFile()) for url in urls):
                event.acceptProposedAction()
                self._show_drop_indicator()
                return
        event.ignore()

    def dragLeaveEvent(self, event):
        """Hide drop indicator when drag leaves."""
        self._hide_drop_indicator()

    def dropEvent(self, event):
        """Import every valid audio or transcript file from the drop."""
        self._hide_drop_indicator()
        if self._recorder.is_recording:
            self.status_label.setText(tr("session.error.drop_while_recording"))
            self.status_label.setStyleSheet("color: #ff6b6b;")
            event.ignore()
            return
        # Drop order is not guaranteed by the OS — sort by name; the ordering dialog
        # shown for multiple files lets the user fix it.
        paths = sorted(
            (url.toLocalFile() for url in event.mimeData().urls() if self._is_importable_file(url.toLocalFile())),
            key=lambda p: os.path.basename(p).lower(),
        )
        if paths:
            self._import_audio_from_paths(paths)

    def _show_drop_indicator(self):
        """Show the drop zone overlay."""
        if self._drop_overlay is None:
            self._drop_overlay = _DropOverlay(self)
        self._drop_overlay.setGeometry(self.rect())
        self._drop_overlay.show()
        self._drop_overlay.raise_()

    def _hide_drop_indicator(self):
        """Hide the drop zone overlay."""
        if self._drop_overlay is not None:
            self._drop_overlay.hide()

    def resizeEvent(self, event):
        """Keep drop overlay sized to widget."""
        super().resizeEvent(event)
        if self._drop_overlay is not None and self._drop_overlay.isVisible():
            self._drop_overlay.setGeometry(self.rect())

    def _save_audio(self):
        """Save the audio as FLAC (converting from source if needed)."""
        src_path = self._current_wav_path or self._recorder.wav_path
        if not src_path or not os.path.exists(src_path):
            self._on_error(tr("session.error.no_audio_save"))
            return

        session_dir = os.path.dirname(src_path)
        flac_path = os.path.join(session_dir, "full_audio.flac")

        # Convert to FLAC if not already done (e.g. before transcription)
        if not os.path.exists(flac_path):
            try:
                data, sr = sf.read(src_path, dtype="int16")
                sf.write(flac_path, data, sr, format="FLAC")
            except Exception as e:
                self._on_error(tr("session.error.flac_failed", error=e))
                return

        base = os.path.splitext(os.path.basename(src_path))[0]
        save_path, _ = QFileDialog.getSaveFileName(
            self,
            tr("session.dialog.save_title"),
            f"{base}.flac",
            tr("session.dialog.save_filter"),
        )
        if not save_path:
            return

        try:
            shutil.copy2(flac_path, save_path)
            self.status_label.setText(tr("session.status.audio_saved", name=os.path.basename(save_path)))
            self.status_label.setStyleSheet("color: #7ec83a;")
        except OSError as e:
            self._on_error(tr("session.error.save_failed", error=e))

    def _on_device_lost(self):
        """Tell the user the mic is gone; the recorder keeps the file open and retries."""
        self.vu_meter.setValue(0)
        self.status_label.setText(tr("session.status.mic_lost"))
        self.status_label.setStyleSheet("color: #e8a824;")

    def _on_device_switched(self, name: str):
        """Recording goes on from ``name`` after the mic was lost or was missing."""
        self.status_label.setText(tr("session.status.mic_switched", name=name))
        self.status_label.setStyleSheet("color: #ff6b6b;")

    def _on_level_update(self, level: float):
        self.vu_meter.setValue(int(level * 100))

    def _on_duration_update(self, seconds: int):
        self._elapsed = seconds
        self.duration_label.setText(format_duration(seconds))

    # --- Bookmarks ---

    def _add_bookmark(self):
        """Show the inline label input to create a bookmark at the current timestamp."""
        if not self._recorder.is_recording or self._recorder.is_paused:
            return
        if self._bookmark_input.isVisible():
            # Already entering a label — cancel it
            self._bookmark_input.hide()
            return
        self._bookmark_pending_ts = self._elapsed
        self._bookmark_input.clear()
        self._bookmark_input.show()
        self._bookmark_input.setFocus()

    def _confirm_bookmark(self):
        """Confirm the bookmark with the entered (or default) label."""
        label = self._bookmark_input.text().strip()
        if not label:
            label = tr("session.bookmark.default_label", n=len(self._bookmarks) + 1)
        ts = getattr(self, "_bookmark_pending_ts", self._elapsed)
        bookmark = {"timestamp": ts, "label": label}
        self._bookmarks.append(bookmark)
        self._bookmark_input.hide()

        # Write bookmark marker directly into the live transcript stream
        marker = f"[Bookmark: {label}]"
        self._live_ordered_parts.append(marker)
        self._live_items.append({"raw": marker})
        self.transcript_display.append(marker)

        self._save_bookmarks()

    def _save_bookmarks(self):
        """Save bookmarks to bookmarks.json in the session folder."""
        wav_path = self._current_wav_path or self._recorder.wav_path
        if not wav_path or not self._bookmarks:
            return
        session_dir = os.path.dirname(wav_path)
        path = os.path.join(session_dir, "bookmarks.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self._bookmarks, f, ensure_ascii=False, indent=2)

    def _inject_bookmarks_proportional(self, text: str) -> str:
        """Insert bookmark markers at proportional positions in a batch transcript."""
        if not self._bookmarks or not text or self._elapsed <= 0:
            return text
        total = self._elapsed
        length = len(text)
        for bm in sorted(self._bookmarks, key=lambda b: b["timestamp"], reverse=True):
            ts = bm["timestamp"]
            marker = f"\n[Bookmark: {bm['label']}]\n"
            pos = min(int((ts / total) * length), length)
            nl = text.rfind("\n", 0, pos + 1)
            if nl == -1:
                nl = 0
            text = text[:nl] + marker + text[nl:]
        return text

    # --- Transcription ---

    def _start_transcription(self):
        paths = [p for p in self._audio_paths if os.path.exists(p)]
        if not paths:
            wav_path = self._current_wav_path or self._recorder.wav_path
            if not wav_path or not os.path.exists(wav_path):
                self._on_error(tr("session.error.no_audio"))
                return
            paths = [wav_path]

        self.status_label.setText(tr("session.status.transcribing"))
        self.status_label.setStyleSheet("color: #d4af37;")
        self.btn_transcribe.setEnabled(False)
        self.transcript_display.clear()
        self._transcribing_file_label = ""
        self._freeze_watchdog.start("transcription")

        self._transcription_thread, self._transcription_worker = start_transcription(paths, self._config)
        self._transcription_worker.file_started.connect(self._on_transcription_file_started)
        self._transcription_worker.progress.connect(self._on_transcription_progress)
        self._transcription_worker.chunk_completed.connect(self._on_chunk_completed)
        self._transcription_worker.completed.connect(self._on_transcription_done)
        self._transcription_worker.error.connect(self._on_error)
        self._track_thread(self._transcription_thread, self._transcription_worker)
        self._transcription_thread.start()

    # --- Stall watchdog ---

    # --- Worker thread lifetime ---

    def _track_thread(self, thread, worker):
        """Keep a worker thread and its worker alive until the thread has stopped.

        A QThread held only by an attribute is destroyed as soon as that attribute
        is rebound for the next run. When the previous thread has not finished yet,
        Qt aborts the whole process, which is what froze the app on the second live
        transcription chunk. Holding the pair in a list and dropping it from
        QThread.finished (delivered on the main thread) makes the lifetime explicit.

        Args:
            thread: The QThread to track.
            worker: The worker object living in that thread.
        """
        entry = (thread, worker)
        self._active_threads.append(entry)
        thread.finished.connect(lambda e=entry: self._retire_thread(e))

    def _retire_thread(self, entry):
        """Drop a finished thread/worker pair once the thread has fully stopped."""
        thread, _worker = entry
        thread.wait()  # safe: called from the main thread on an already-finished thread
        try:
            self._active_threads.remove(entry)
        except ValueError:
            pass

    # --- Live transcription (during recording) ---

    def _on_silence_detected(self):
        """Trigger live transcription when silence is detected during recording."""
        if not self._recorder.is_recording:
            return
        if self._live_tx_pending:
            return  # already transcribing a chunk
        now = time.time()
        if now - self._last_live_transcription < 60:
            return  # respect 60s cooldown

        pending = self._recorder.take_pending_audio()
        if not pending:
            return

        self._last_live_transcription = now
        self._live_tx_pending = True
        self._is_final_live_chunk = False

        self._live_tx_thread, self._live_tx_worker = start_live_transcription(pending, self._config)
        self._live_tx_worker.items_ready.connect(self._on_live_items)
        self._live_tx_worker.completed.connect(self._on_live_tx_done)
        self._live_tx_worker.error.connect(self._on_live_tx_error)
        self._track_thread(self._live_tx_thread, self._live_tx_worker)
        self._live_tx_thread.start()

        count = len(self._live_transcript_parts) + 1
        self.status_label.setText(tr("session.status.transcribing_segment", count=count))
        self.status_label.setStyleSheet("color: #d4af37;")

    def _do_final_live_transcription(self):
        """Transcribe remaining audio after recording stopped."""
        remaining = self._recorder.take_pending_audio()
        if remaining:
            self._is_final_live_chunk = True
            self._live_tx_pending = True

            self._live_tx_thread, self._live_tx_worker = start_live_transcription(remaining, self._config)
            self._live_tx_worker.items_ready.connect(self._on_live_items)
            self._live_tx_worker.completed.connect(self._on_live_tx_done)
            self._live_tx_worker.error.connect(self._on_live_tx_error)
            self._track_thread(self._live_tx_thread, self._live_tx_worker)
            self._live_tx_thread.start()
        else:
            self._finalize_live_transcription()

    def _on_live_items(self, items: list):
        """Keep a live chunk's lines and their timing, so names can be redone after the session."""
        self._live_items.extend(items)

    def _on_live_tx_done(self, text: str):
        """Handle a completed live transcription chunk."""
        self._live_tx_pending = False
        if text.strip():
            self._live_transcript_parts.append(text)
            self._live_ordered_parts.append(text)
            self.transcript_display.append(text)

        if self._is_final_live_chunk:
            self._is_final_live_chunk = False
            self._finalize_live_transcription()
        elif self._stop_after_current:
            # Recording stopped while we were transcribing — now do the final flush
            self._stop_after_current = False
            self._do_final_live_transcription()
        elif not self._recorder.is_device_lost:  # keep the lost-mic warning visible
            count = len(self._live_transcript_parts)
            s = "s" if count > 1 else ""
            self.status_label.setText(tr("session.status.segments_transcribed", count=count, s=s))
            self.status_label.setStyleSheet("color: #ff6b6b;")

    def _on_live_tx_error(self, msg: str):
        """Handle live transcription error — continue recording."""
        self._live_tx_pending = False
        self.status_label.setText(tr("session.status.transcription_error", msg=msg))
        self.status_label.setStyleSheet("color: #ff6b6b;")

        if self._is_final_live_chunk:
            self._is_final_live_chunk = False
            self._finalize_live_transcription()
        elif self._stop_after_current:
            self._stop_after_current = False
            self._do_final_live_transcription()

    def _finalize_live_transcription(self):
        """Combine all live transcript parts (with interleaved bookmarks) into final transcript."""
        full_text = "\n\n".join(self._live_ordered_parts)
        self._current_transcript = full_text
        self.transcript_display.setPlainText(full_text)

        # Save transcript to session directory
        if self._current_wav_path:
            session_dir = os.path.dirname(self._current_wav_path)
            transcript_path = os.path.join(session_dir, "transcript.txt")
            with open(transcript_path, "w", encoding="utf-8") as f:
                f.write(full_text)
            if any("start" in item for item in self._live_items):
                save_segments(session_dir, self._live_items, bookmarks_inline=True)

        self._act_save_audio.setEnabled(True)
        self._update_action_button()
        self.btn_transcribe.setEnabled(True)

        if full_text.strip():
            self.status_label.setText(tr("session.status.transcription_done"))
            self.status_label.setStyleSheet("color: #d4af37;")
        else:
            self.status_label.setText(tr("session.status.no_text"))
            self.status_label.setStyleSheet("color: #7ec8e3;")

    # --- Batch transcription (post-recording) ---

    def _on_transcription_file_started(self, index: int, count: int, name: str):
        """Remember which file of the batch is being transcribed, for the status line."""
        log.info("[ui] file_started %d/%d %s", index, count, name)
        self._transcribing_file_label = tr("session.status.transcribing_file", index=index, count=count, name=name)
        self.status_label.setText(self._transcribing_file_label)

    def _on_transcription_progress(self, current: int, total: int):
        text = tr("session.status.transcribing_chunk", current=current, total=total)
        if self._transcribing_file_label:
            text = f"{self._transcribing_file_label} — {text}"
        self.status_label.setText(text)

    def _on_chunk_completed(self, index: int, text: str):
        log.info("[ui] chunk_completed idx=%d, %d chars", index, len(text))
        self.transcript_display.append(text)
        log.info("[ui] chunk %d appended", index)

    def _on_transcription_done(self, full_text: str):
        log.info("[ui] transcription_done, %d chars", len(full_text))
        self._freeze_watchdog.stop()
        full_text = self._inject_bookmarks_proportional(full_text)
        self._current_transcript = full_text
        self.transcript_display.setPlainText(full_text)
        self.status_label.setText(tr("session.status.transcription_done"))
        self.status_label.setStyleSheet("color: #d4af37;")
        self._update_action_button()
        self.btn_transcribe.setEnabled(True)
        self.transcription_completed.emit()

    # --- Summarization ---

    def _start_summarization(self):
        self.btn_transcribe.setEnabled(False)
        self.status_label.setText(tr("session.status.summarizing"))
        self.status_label.setStyleSheet("color: #d4af37;")

        # Combine journal (narrative flow) and quest log (active quest state)
        journal_context = ""
        if self._journal:
            journal_context = self._journal.get_compact_context()

        quest_context = ""
        if self._quest_log:
            quest_context = self._quest_log.get_compact_context()

        # Build combined context
        context_parts = []
        if journal_context:
            context_parts.append(f"{tr('session.context.journal_header')}\n{journal_context}")
        if quest_context:
            context_parts.append(f"{tr('session.context.quest_header')}\n{quest_context}")
        combined_context = "\n\n".join(context_parts)

        self._summary_thread, self._summary_worker = start_summarization(
            self._current_transcript, combined_context, self._config
        )
        self._summary_worker.completed.connect(self._on_summary_done)
        self._summary_worker.error.connect(self._on_error)
        self._track_thread(self._summary_thread, self._summary_worker)
        self._summary_thread.start()

    def _on_summary_done(self, summary_html: str):
        self._current_summary = summary_html
        self.summary_display.setHtml(summary_html)
        self.status_label.setText(tr("session.status.summary_done"))
        self.status_label.setStyleSheet("color: #7ec83a;")
        self._act_copy.setEnabled(True)
        self.btn_add_journal.setEnabled(True)
        self.btn_update_quests.setEnabled(True)
        self._update_action_button()
        self.btn_transcribe.setEnabled(True)
        self._act_save_audio.setEnabled(bool(self._current_wav_path or self._recorder.wav_path))
        if self._tts_engine.is_available:
            self.btn_tts.setEnabled(True)
        self.summarization_completed.emit()

    # --- Actions ---

    def _copy_summary(self):
        if self._current_summary:
            clipboard = QApplication.clipboard()
            clipboard.setText(self._current_summary)
            self.status_label.setText(tr("session.status.copied"))

    def _add_to_journal(self):
        if self._current_summary and self._journal:
            if self._resummarize_heading:
                replaced = self._journal.replace_section(self._resummarize_heading, self._current_summary)
                if replaced:
                    self.status_label.setText(tr("session.status.replaced_journal"))
                else:
                    self._journal.append_summary(self._current_summary)
                    self.status_label.setText(tr("session.status.added_journal"))
            else:
                self._journal.append_summary(self._current_summary)
                self.status_label.setText(tr("session.status.added_journal"))
            self.status_label.setStyleSheet("color: #d4af37;")
            self.btn_add_journal.setEnabled(False)

    def _start_quest_extraction(self):
        if not self._current_summary:
            return

        current_quests = ""
        if self._quest_log:
            current_quests = self._quest_log.editor.toPlainText()

        self.status_label.setText(tr("session.status.quest_extracting"))
        self.status_label.setStyleSheet("color: #d4af37;")
        self.btn_update_quests.setEnabled(False)

        self._quest_thread, self._quest_worker = start_quest_extraction(
            self._current_summary,
            current_quests,
            self._config,
            campaign_name=active_campaign_name(self._config),
        )
        self._quest_worker.completed.connect(self._on_quest_extraction_done)
        self._quest_worker.error.connect(self._on_error)
        self._track_thread(self._quest_thread, self._quest_worker)
        self._quest_thread.start()

    def _on_quest_extraction_done(self, proposed_html: str):
        self.status_label.setText(tr("session.status.quest_ready"))
        self.status_label.setStyleSheet("color: #7ec83a;")

        current_html = self._quest_log.get_full_html() if self._quest_log else ""
        dlg = QuestProposalDialog(proposed_html, current_html, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            edited_html = dlg.get_html()
            if self._quest_log:
                self._quest_log.replace_quest_log(edited_html)
                self.status_label.setText(tr("session.status.quest_updated"))
                self.status_label.setStyleSheet("color: #d4af37;")
        else:
            self.status_label.setText(tr("session.status.quest_cancelled"))
            self.btn_update_quests.setEnabled(True)

    def _tts_context_menu(self, editor: QTextEdit, pos):
        """Show context menu with TTS option for selected text."""
        menu = editor.createStandardContextMenu()
        selection = editor.textCursor().selectedText()
        if selection and self._tts_engine and self._tts_engine.is_available:
            menu.addSeparator()
            tts_action = QAction(tr("session.tts.read_selection"), menu)
            tts_action.triggered.connect(lambda _checked=False, t=selection: self._speak_text(t))
            menu.addAction(tts_action)
        menu.exec(editor.mapToGlobal(pos))

    def _speak_text(self, text: str):
        """Speak arbitrary text via the shared TTS engine."""
        if text and self._tts_engine and self._tts_engine.is_available:
            self._tts_engine.speak_requested.emit(text)

    def _speak_summary(self):
        if self._current_summary and self._tts_engine and self._tts_engine.is_available:
            self.btn_tts.setEnabled(False)
            self._tts_engine.speak_requested.emit(self._current_summary)

    def _show_resummarize_dialog(self):
        """Show a dialog to pick a past session and re-summarize it."""
        session_base = sessions_dir(self._config)
        if not os.path.isdir(session_base):
            self.status_label.setText(tr("session.resummarize.no_sessions"))
            self.status_label.setStyleSheet("color: #ff6b6b;")
            return

        # Discover sessions with transcripts
        sessions = []
        for name in os.listdir(session_base):
            if not name.startswith("session_"):
                continue
            folder = os.path.join(session_base, name)
            if not os.path.isdir(folder):
                continue
            transcript = os.path.join(folder, "transcript.txt")
            if not os.path.isfile(transcript):
                continue
            # Parse datetime from folder name: session_YYYYMMDD_HHMMSS[_suffix]
            parts = name.split("_")
            if len(parts) < 3:
                continue
            try:
                dt = datetime.strptime(f"{parts[1]}_{parts[2]}", "%Y%m%d_%H%M%S")
            except ValueError:
                continue
            suffix = "_".join(parts[3:]) if len(parts) > 3 else ""
            sessions.append((dt, name, folder, transcript, suffix))

        sessions.sort(key=lambda x: x[0], reverse=True)

        if not sessions:
            self.status_label.setText(tr("session.resummarize.no_sessions"))
            self.status_label.setStyleSheet("color: #ff6b6b;")
            return

        # Build dialog
        dlg = QDialog(self)
        dlg.setWindowTitle(tr("session.resummarize.title"))
        dlg.setMinimumWidth(350)
        layout = QVBoxLayout(dlg)

        session_list = QListWidget()
        for dt, name, folder, transcript, suffix in sessions:
            date_str = dt.strftime("%d/%m/%Y - %H:%M")
            label = date_str
            if suffix:
                label += f" ({suffix})"
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, (dt, transcript))
            session_list.addItem(item)
        session_list.setCurrentRow(0)
        layout.addWidget(session_list)

        # Replace journal entry option with heading picker
        replace_cb = QCheckBox(tr("session.resummarize.replace_journal"))
        replace_cb.setChecked(True)
        layout.addWidget(replace_cb)

        from PySide6.QtWidgets import QComboBox

        heading_combo = QComboBox()
        headings = self._journal.get_session_headings() if self._journal else []
        for h in headings:
            heading_combo.addItem(h)
        heading_combo.setVisible(replace_cb.isChecked() and len(headings) > 0)
        replace_cb.toggled.connect(lambda checked: heading_combo.setVisible(checked and len(headings) > 0))
        layout.addWidget(heading_combo)

        if not headings:
            replace_cb.setChecked(False)
            replace_cb.setEnabled(False)

        buttons = QDialogButtonBox()
        buttons.addButton(tr("session.resummarize.btn"), QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.addButton(QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dlg.accept)
        buttons.rejected.connect(dlg.reject)
        layout.addWidget(buttons)

        # Double-click to accept
        session_list.itemDoubleClicked.connect(dlg.accept)

        if dlg.exec() != QDialog.DialogCode.Accepted:
            return

        selected = session_list.currentItem()
        if not selected:
            return

        _dt, transcript_path = selected.data(Qt.ItemDataRole.UserRole)
        self._resummarize_heading = heading_combo.currentText() if replace_cb.isChecked() else None

        # Load transcript and start summarization
        with open(transcript_path, "r", encoding="utf-8") as f:
            self._current_transcript = f.read()

        self.transcript_display.setPlainText(self._current_transcript)
        self.summary_display.clear()
        self._current_summary = ""
        self._update_action_button()
        self._start_summarization()

    # --- Voice profiles ---

    def _show_voice_calibration(self):
        """Open the dialog where each player records a reference clip of their voice."""
        if self._recorder.is_recording:
            self.status_label.setText(tr("voices.busy_recording"))
            self.status_label.setStyleSheet("color: #ff6b6b;")
            return
        VoiceCalibrationDialog(self._config, self).exec()

    def _session_audio_path(self) -> str | None:
        """Return the current session's first audio file, or None if there is none."""
        for path in self._audio_paths:
            if os.path.exists(path) and not is_transcript_file(path):
                return path
        wav_path = self._current_wav_path or self._recorder.wav_path
        if wav_path and os.path.exists(wav_path):
            return wav_path
        return None

    def _start_speaker_identification(self):
        """Find the voices in the session recording, then let the user name them."""
        if self._recorder.is_recording:
            self.status_label.setText(tr("voices.busy_recording"))
            self.status_label.setStyleSheet("color: #ff6b6b;")
            return
        if self._analysis_thread is not None:
            return  # an analysis is already running
        audio_path = self._session_audio_path()
        if not audio_path:
            self.status_label.setText(tr("voices.identify.no_audio"))
            self.status_label.setStyleSheet("color: #ff6b6b;")
            return

        self._act_identify.setEnabled(False)
        self.status_label.setText(tr("voices.identify.analyzing", minutes=ANALYSIS_MAX_MINUTES))
        self.status_label.setStyleSheet("color: #d4af37;")
        self._analysis_thread, self._analysis_worker = start_speaker_analysis(audio_path, self._config)
        self._analysis_worker.completed.connect(self._on_speaker_analysis_done)
        self._analysis_worker.error.connect(self._on_speaker_analysis_error)
        self._track_thread(self._analysis_thread, self._analysis_worker)
        self._analysis_thread.start()

    def _end_speaker_analysis(self):
        self._analysis_thread = None
        self._analysis_worker = None
        self._act_identify.setEnabled(True)

    def _on_speaker_analysis_error(self, msg: str):
        self._end_speaker_analysis()
        self.status_label.setText(msg)
        self.status_label.setStyleSheet("color: #ff6b6b;")

    def _on_speaker_analysis_done(self, analysis):
        """Show the naming dialog, then offer to re-transcribe with the new names."""
        self._end_speaker_analysis()
        if not analysis.segments:
            self.status_label.setText(tr("voices.identify.none_found"))
            self.status_label.setStyleSheet("color: #ff6b6b;")
            return
        self.status_label.setText(tr("voices.identify.ready"))
        self.status_label.setStyleSheet("color: #7ec8e3;")

        dlg = SpeakerNamingDialog(analysis, self._config, self)
        if dlg.exec() != QDialog.DialogCode.Accepted or not dlg.saved_names:
            return
        self.status_label.setText(tr("voices.identify.saved", names=", ".join(dlg.saved_names)))
        self.status_label.setStyleSheet("color: #7ec83a;")

        if not self._config.get("diarize", False):
            themed_dialogs.information(self, tr("voices.identify.title"), tr("voices.identify.diarize_off"))
            return
        session_dir = self._session_dir()
        if session_dir and load_segments(session_dir) is not None:
            if themed_dialogs.question(self, tr("voices.identify.title"), tr("voices.identify.rename_now")):
                self._start_rename_speakers()
        elif themed_dialogs.question(self, tr("voices.identify.title"), tr("voices.identify.retranscribe")):
            self._start_transcription()

    def _session_dir(self) -> str | None:
        """Return the current session's folder, or None when there is no session audio."""
        audio_path = self._session_audio_path()
        return os.path.dirname(audio_path) if audio_path else None

    def _start_rename_speakers(self):
        """Name the lines of the session's transcript again from the saved voices (no Mistral call)."""
        if self._recorder.is_recording:
            self.status_label.setText(tr("voices.busy_recording"))
            self.status_label.setStyleSheet("color: #ff6b6b;")
            return
        if self._rename_thread is not None:
            return  # already renaming
        session_dir = self._session_dir()
        if not session_dir:
            self.status_label.setText(tr("voices.identify.no_audio"))
            self.status_label.setStyleSheet("color: #ff6b6b;")
            return
        if load_segments(session_dir) is None:
            if themed_dialogs.question(self, tr("voices.rename.title"), tr("voices.rename.no_segments_retranscribe")):
                self._start_transcription()
            return

        self._act_rename.setEnabled(False)
        self.status_label.setText(tr("voices.rename.running", done=0, total="…"))
        self.status_label.setStyleSheet("color: #d4af37;")
        self._rename_thread, self._rename_worker = start_rename_speakers(session_dir, self._config)
        self._rename_worker.progress.connect(self._on_rename_progress)
        self._rename_worker.completed.connect(self._on_rename_done)
        self._rename_worker.error.connect(self._on_rename_error)
        self._track_thread(self._rename_thread, self._rename_worker)
        self._rename_thread.start()

    def _end_rename(self):
        self._rename_thread = None
        self._rename_worker = None
        self._act_rename.setEnabled(True)

    def _on_rename_progress(self, done: int, total: int):
        self.status_label.setText(tr("voices.rename.running", done=done, total=total))

    def _on_rename_error(self, msg: str):
        self._end_rename()
        self.status_label.setText(msg)
        self.status_label.setStyleSheet("color: #ff6b6b;")

    def _on_rename_done(self, text: str):
        """Show the renamed transcript."""
        self._end_rename()
        self._current_transcript = text
        self.transcript_display.setPlainText(text)
        self._update_action_button()
        self.status_label.setText(tr("voices.rename.done"))
        self.status_label.setStyleSheet("color: #7ec83a;")

    def _on_error(self, msg: str):
        self.status_label.setText(msg)
        self.status_label.setStyleSheet("color: #ff6b6b;")
        # Restore record button to initial state
        self.btn_record.setText(tr("session.btn.record"))
        self.btn_record.setObjectName("btn_record")
        self.btn_record.style().unpolish(self.btn_record)
        self.btn_record.style().polish(self.btn_record)
        self.btn_record.setStyleSheet("")
        self.btn_record.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_bookmark.setEnabled(False)
        self._bookmark_input.hide()
        self._freeze_watchdog.stop()
        has_audio = bool(self._current_wav_path or self._recorder.wav_path)
        self._update_action_button()
        self.btn_transcribe.setEnabled(has_audio or bool(self._audio_paths) or bool(self._current_transcript))
        self._act_save_audio.setEnabled(has_audio)
        self.btn_update_quests.setEnabled(bool(self._current_summary))
        self.operation_failed.emit()

    def cleanup(self):
        """Clean up threads and temporary FLAC files on exit."""
        # Remove FLAC files generated during transcription
        self._cleanup_flac_files()

        # Stop recording effects
        if self._freeze_watchdog:
            self._freeze_watchdog.stop()
        if self._pulse_timer:
            self._pulse_timer.stop()
        if self._snow_overlay:
            self._snow_overlay.stop()
        if self._aurora_overlay:
            self._aurora_overlay.stop()

        # TTS engine is shared and cleaned up by DndLoggerApp
        if self._live_tx_thread and self._live_tx_thread.isRunning():
            self._live_tx_thread.quit()
            self._live_tx_thread.wait(2000)
        if self._transcription_thread and self._transcription_thread.isRunning():
            self._transcription_thread.quit()
            self._transcription_thread.wait(2000)
        if self._summary_thread and self._summary_thread.isRunning():
            self._summary_thread.quit()
            self._summary_thread.wait(2000)
        if self._quest_thread and self._quest_thread.isRunning():
            self._quest_thread.quit()
            self._quest_thread.wait(2000)
        if self._analysis_thread and self._analysis_thread.isRunning():
            self._analysis_thread.quit()
            self._analysis_thread.wait(2000)
        if self._rename_thread and self._rename_thread.isRunning():
            self._rename_thread.quit()
            self._rename_thread.wait(2000)

    def _cleanup_flac_files(self):
        """Remove temporary FLAC files from the current session directory."""
        wav_path = self._current_wav_path or getattr(self._recorder, "wav_path", None)
        session_dir = os.path.dirname(wav_path) if wav_path else self._import_folder
        if not session_dir:
            return
        sources = {os.path.abspath(p) for p in self._audio_paths}
        if wav_path:
            sources.add(os.path.abspath(wav_path))
        for flac_file in glob.glob(os.path.join(session_dir, "*.flac")):
            if os.path.abspath(flac_file) in sources:
                continue  # an imported FLAC is the source audio, not a temporary chunk
            try:
                os.remove(flac_file)
            except OSError:
                pass

    def retranslate_ui(self):
        """Re-apply translated strings to all static UI elements."""
        # Record/stop buttons — respect current state
        if self._recorder.is_recording:
            if self._recorder.is_paused:
                self.btn_record.setText(tr("session.btn.resume"))
            else:
                self.btn_record.setText(tr("session.btn.pause"))
        else:
            self.btn_record.setText(tr("session.btn.record"))
        self.btn_stop.setText(tr("session.btn.stop"))

        # Status label — only retranslate if showing a fixed state
        if not self._recorder.is_recording and not self._current_transcript:
            self.status_label.setText(tr("session.status.ready"))

        # Section labels
        self._transcript_label.setText(tr("session.label.transcription"))
        self._summary_label.setText(tr("session.label.summary"))

        # Placeholders
        self._bookmark_input.setPlaceholderText(tr("session.bookmark.placeholder"))
        self.transcript_display.setPlaceholderText(tr("session.placeholder.transcript"))
        self.summary_display.setPlaceholderText(tr("session.placeholder.summary"))

        # Action buttons
        self._update_action_button()
        self.btn_add_journal.setText(tr("session.btn.add_journal"))
        self.btn_update_quests.setText(tr("session.btn.update_quests"))

        # Tooltips
        self.btn_bookmark.setToolTip(tr("session.btn.bookmark_tooltip"))
        self.btn_tts.setToolTip(tr("session.btn.tts_tooltip"))
        self.btn_more.setToolTip(tr("session.btn.more_tooltip"))

        # Overflow menu actions
        self._act_import.setText(tr("session.menu.import_audio"))
        self._act_save_audio.setText(tr("session.menu.save_audio"))
        self._act_resummarize.setText(tr("session.menu.resummarize_past"))
        self._act_calibrate.setText(tr("voices.menu.calibrate"))
        self._act_identify.setText(tr("voices.menu.identify"))
        self._act_rename.setText(tr("voices.menu.rename"))
        self._act_copy.setText(tr("session.menu.copy_summary"))

    def update_config(self, config: dict):
        """Update config after settings change."""
        self._config = config
