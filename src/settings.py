"""Settings dialog and First-Run Wizard."""

import os

from PySide6.QtCore import QObject, Qt, QThread, Signal
from PySide6.QtGui import QBrush, QPalette, QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from . import claude_cli
from . import themed_dialogs as dlg
from .audio_recorder import AudioRecorder
from .campaign_assistant import get_default_campaign_assistant
from .filigree_overlay import GoldFiligreeOverlay
from .i18n import set_language, tr
from .mistral_compat import mistral_class
from .pronunciation import (
    ACCEPTED_PHONEMES,
    campaign_text,
    format_hints,
    parse_hints_text,
    suggest_hints,
)
from .quest_extractor import get_default_quest_extraction
from .summarizer import (
    PROVIDER_CLAUDE_CLI,
    PROVIDER_MISTRAL,
    get_default_condense,
    get_default_summary_system,
)
from .tts_engine import (
    DEFAULT_EXPRESSIVENESS,
    MAX_EXPRESSIVENESS,
    TTS_PROVIDER_EDGE,
    TTS_PROVIDER_MISTRAL,
    create_tts_thread,
    edge_voices_for,
    make_edge_clip,
    mistral_voice_for,
    mistral_voices_for,
)
from .utils import (
    active_campaign_name,
    campaign_drive_config,
    ensure_dir,
    journal_path,
    project_root,
    quest_log_path,
    resource_path,
    save_config,
)


class SettingsDialog(QDialog):
    """Multi-tab settings dialog."""

    def __init__(self, config: dict, parent=None):
        super().__init__(parent)
        self._config = dict(config)  # Work on a copy
        self._initial_language = config.get("language", "en")
        self._current_prompt_index = 0
        self._auth_thread = None
        self._auth_worker = None
        self._folder_thread = None
        self._folder_worker = None
        self._preview = None  # (thread, engine) of the voice preview being played
        self._clip_thread = None
        self._clip_worker = None
        self._hints_thread = None
        self._hints_worker = None
        self._old_previews = []  # stopped previews whose thread has not finished yet
        self.setWindowTitle(tr("settings.title"))
        self.setMinimumWidth(840)
        self._build_ui()
        self._populate()
        self.tabs.setStyleSheet("QTabBar::tab { padding: 8px 14px; }")

    def _build_ui(self):
        layout = QVBoxLayout(self)

        self.tabs = QTabWidget()

        # === AI Tab ===
        ai_tab = QWidget()
        ai_layout = QVBoxLayout(ai_tab)

        # Mistral group — the API key is always required (transcription)
        mistral_group = QGroupBox(tr("settings.ai.mistral_group"))
        api_layout = QFormLayout(mistral_group)

        self.api_key_edit = QLineEdit()
        self.api_key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key_edit.setPlaceholderText(tr("settings.api.key_placeholder"))
        api_layout.addRow(tr("settings.api.key_label"), self.api_key_edit)

        self.btn_test_api = QPushButton(tr("settings.api.btn_test"))
        self.btn_test_api.setObjectName("btn_primary")
        self.btn_test_api.clicked.connect(self._test_api)
        api_layout.addRow("", self.btn_test_api)

        self.api_status = QLabel("")
        api_layout.addRow("", self.api_status)

        # Also used for quest extraction and the campaign assistant
        self.summary_model_edit = QLineEdit()
        self.summary_model_edit.setPlaceholderText("mistral-large-latest")
        api_layout.addRow(tr("settings.ai.mistral_model_label"), self.summary_model_edit)

        transcription_note = QLabel(tr("settings.ai.transcription_note"))
        transcription_note.setStyleSheet("color: #8899aa; font-size: 11px;")
        transcription_note.setWordWrap(True)
        api_layout.addRow("", transcription_note)

        ai_layout.addWidget(mistral_group)

        # Summary generation group — pick the backend used for the epic summary
        summary_group = QGroupBox(tr("settings.ai.summary_group"))
        summary_layout = QFormLayout(summary_group)

        self.provider_combo = QComboBox()
        self.provider_combo.addItem(tr("settings.ai.provider_mistral"), PROVIDER_MISTRAL)
        self.provider_combo.addItem(tr("settings.ai.provider_claude"), PROVIDER_CLAUDE_CLI)
        self.provider_combo.currentIndexChanged.connect(self._on_provider_changed)
        summary_layout.addRow(tr("settings.ai.provider_label"), self.provider_combo)

        claude_row = QHBoxLayout()
        self.claude_model_combo = QComboBox()
        self.btn_refresh_claude = QPushButton(tr("settings.ai.btn_refresh_models"))
        self.btn_refresh_claude.clicked.connect(self._refresh_claude_models)
        claude_row.addWidget(self.claude_model_combo, stretch=1)
        claude_row.addWidget(self.btn_refresh_claude)
        summary_layout.addRow(tr("settings.ai.claude_model_label"), claude_row)

        self.claude_status = QLabel("")
        self.claude_status.setWordWrap(True)
        self.claude_status.setStyleSheet("font-size: 11px;")
        summary_layout.addRow("", self.claude_status)

        ai_layout.addWidget(summary_group)

        ai_layout.addStretch()

        self.tabs.addTab(ai_tab, tr("settings.tab.ai"))

        # === Audio Tab ===
        audio_tab = QWidget()
        audio_layout = QFormLayout(audio_tab)

        self.device_combo = QComboBox()
        self._devices = AudioRecorder.list_devices()
        self.device_combo.addItem(tr("settings.audio.device_default"), None)
        for dev in self._devices:
            self.device_combo.addItem(dev["name"], dev["index"])
        audio_layout.addRow(tr("settings.audio.device_label"), self.device_combo)

        self.btn_test_mic = QPushButton(tr("settings.audio.btn_test_mic"))
        self.btn_test_mic.clicked.connect(self._test_mic)
        audio_layout.addRow("", self.btn_test_mic)

        self.sample_rate_spin = QSpinBox()
        self.sample_rate_spin.setRange(8000, 48000)
        self.sample_rate_spin.setSingleStep(8000)
        audio_layout.addRow(tr("settings.audio.sample_rate_label"), self.sample_rate_spin)

        self.tabs.addTab(audio_tab, tr("settings.tab.audio"))

        # === Voice Tab === read aloud with free Edge voices or Mistral Voxtral
        voice_tab = QWidget()
        voice_layout = QVBoxLayout(voice_tab)
        tts_group = QGroupBox(tr("settings.ai.tts_group"))
        tts_layout = QFormLayout(tts_group)

        self.tts_provider_combo = QComboBox()
        self.tts_provider_combo.addItem(tr("settings.ai.tts_provider_edge"), TTS_PROVIDER_EDGE)
        self.tts_provider_combo.addItem(tr("settings.ai.tts_provider_mistral"), TTS_PROVIDER_MISTRAL)
        self.tts_provider_combo.currentIndexChanged.connect(self._on_tts_provider_changed)
        tts_layout.addRow(tr("settings.ai.tts_provider_label"), self.tts_provider_combo)

        # Filled for the language picked in the Advanced tab, see _refresh_tts_voices
        self.tts_voice_combo = QComboBox()
        tts_layout.addRow(tr("settings.ai.tts_voice_label"), self.tts_voice_combo)

        clip_row = QHBoxLayout()
        self.tts_clip_edit = QLineEdit()
        self.tts_clip_edit.setPlaceholderText(tr("settings.ai.tts_clip_placeholder"))
        self.tts_clip_edit.setClearButtonEnabled(True)
        self.tts_clip_edit.textChanged.connect(lambda _t: self._on_tts_provider_changed())
        self.btn_tts_clip = QPushButton(tr("settings.ai.tts_btn_browse"))
        self.btn_tts_clip.clicked.connect(self._browse_tts_clip)
        clip_row.addWidget(self.tts_clip_edit, stretch=1)
        clip_row.addWidget(self.btn_tts_clip)
        tts_layout.addRow(tr("settings.ai.tts_clip_label"), clip_row)

        # Make a clip from an Edge voice: a free way to get e.g. a deep male narrator
        edge_clip_row = QHBoxLayout()
        self.edge_clip_voice_combo = QComboBox()
        self.edge_clip_pitch_spin = QSpinBox()
        self.edge_clip_pitch_spin.setRange(-40, 20)
        self.edge_clip_pitch_spin.setSuffix(" Hz")
        self.edge_clip_pitch_spin.setValue(-12)
        self.edge_clip_pitch_spin.setToolTip(tr("settings.ai.tts_edge_pitch_tip"))
        self.edge_clip_rate_spin = QSpinBox()
        self.edge_clip_rate_spin.setRange(-40, 20)
        self.edge_clip_rate_spin.setSuffix(" %")
        self.edge_clip_rate_spin.setValue(-8)
        self.edge_clip_rate_spin.setToolTip(tr("settings.ai.tts_edge_rate_tip"))
        self.btn_edge_clip = QPushButton(tr("settings.ai.tts_btn_make_clip"))
        self.btn_edge_clip.clicked.connect(self._make_edge_clip)
        edge_clip_row.addWidget(self.edge_clip_voice_combo, stretch=1)
        edge_clip_row.addWidget(QLabel(tr("settings.ai.tts_edge_pitch_label")))
        edge_clip_row.addWidget(self.edge_clip_pitch_spin)
        edge_clip_row.addWidget(QLabel(tr("settings.ai.tts_edge_rate_label")))
        edge_clip_row.addWidget(self.edge_clip_rate_spin)
        edge_clip_row.addWidget(self.btn_edge_clip)
        tts_layout.addRow(tr("settings.ai.tts_edge_clip_label"), edge_clip_row)

        # Speaker guidance: higher stays closer to the voice from one paragraph to the next
        self.tts_expr_spin = QDoubleSpinBox()
        self.tts_expr_spin.setRange(0.5, MAX_EXPRESSIVENESS)
        self.tts_expr_spin.setSingleStep(0.5)
        self.tts_expr_spin.setDecimals(1)
        self.tts_expr_spin.setSpecialValueText(tr("settings.ai.tts_expr_auto"))
        self.tts_expr_spin.setValue(DEFAULT_EXPRESSIVENESS)
        self.tts_expr_spin.setToolTip(tr("settings.ai.tts_expr_tip"))
        expr_row = QHBoxLayout()
        expr_row.addWidget(self.tts_expr_spin)
        expr_row.addStretch(1)
        tts_layout.addRow(tr("settings.ai.tts_expr_label"), expr_row)

        preview_row = QHBoxLayout()
        self.btn_tts_preview = QPushButton(tr("settings.ai.tts_btn_preview"))
        self.btn_tts_preview.setObjectName("btn_primary")
        self.btn_tts_preview.clicked.connect(self._toggle_tts_preview)
        self.tts_preview_status = QLabel("")
        self.tts_preview_status.setWordWrap(True)
        self.tts_preview_status.setStyleSheet("font-size: 11px;")
        preview_row.addWidget(self.btn_tts_preview)
        preview_row.addWidget(self.tts_preview_status, stretch=1)
        tts_layout.addRow("", preview_row)

        tts_note = QLabel(tr("settings.ai.tts_note"))
        tts_note.setStyleSheet("color: #8899aa; font-size: 11px;")
        tts_note.setWordWrap(True)
        tts_layout.addRow("", tts_note)

        voice_layout.addWidget(tts_group)

        # Pronunciation hints — per campaign, shared with the other players
        hints_group = QGroupBox(tr("settings.ai.tts_hints_group"))
        hints_layout = QVBoxLayout(hints_group)
        hints_help = QLabel(tr("settings.ai.tts_hints_help"))
        hints_help.setStyleSheet("color: #8899aa; font-size: 11px;")
        hints_help.setWordWrap(True)
        hints_help.setToolTip(" ".join(sorted(ACCEPTED_PHONEMES)))
        hints_layout.addWidget(hints_help)
        self.tts_hints_edit = QPlainTextEdit()
        self.tts_hints_edit.setPlaceholderText("Waterdeep = w \u0254 t \u0259 r d i p\nThrow = \u03b8 r o\u028a")
        self.tts_hints_edit.setMinimumHeight(110)
        self.tts_hints_edit.textChanged.connect(self._check_tts_hints)
        hints_layout.addWidget(self.tts_hints_edit)
        hints_row = QHBoxLayout()
        self.btn_tts_hints = QPushButton(tr("settings.ai.tts_btn_suggest_hints"))
        self.btn_tts_hints.setToolTip(tr("settings.ai.tts_suggest_tip"))
        self.btn_tts_hints.clicked.connect(self._suggest_tts_hints)
        self.tts_hints_status = QLabel("")
        self.tts_hints_status.setWordWrap(True)
        self.tts_hints_status.setStyleSheet("font-size: 11px;")
        hints_row.addWidget(self.btn_tts_hints)
        hints_row.addWidget(self.tts_hints_status, stretch=1)
        hints_layout.addLayout(hints_row)
        voice_layout.addWidget(hints_group)
        voice_layout.addStretch()
        # Scroll rather than squeeze: wrapped labels overlap the rows when the tab is too short
        voice_scroll = QScrollArea()
        voice_scroll.setWidgetResizable(True)
        voice_scroll.setFrameShape(QFrame.NoFrame)
        voice_scroll.setWidget(voice_tab)
        self.tabs.addTab(voice_scroll, tr("settings.tab.voice"))

        # === Advanced Tab ===
        adv_tab = QWidget()
        adv_layout = QFormLayout(adv_tab)

        self.auto_update_check = QCheckBox(tr("settings.advanced.auto_update"))
        adv_layout.addRow(self.auto_update_check)

        self.chunk_spin = QSpinBox()
        self.chunk_spin.setRange(10, 300)
        self.chunk_spin.setSuffix(" min")
        adv_layout.addRow(tr("settings.advanced.chunk_label"), self.chunk_spin)

        self.bias_edit = QTextEdit()
        self.bias_edit.setMaximumHeight(120)
        self.bias_edit.setPlaceholderText(tr("settings.advanced.bias_placeholder"))
        adv_layout.addRow(tr("settings.advanced.bias_label"), self.bias_edit)

        self.diarize_check = QCheckBox(tr("settings.advanced.diarize"))
        self.diarize_check.setToolTip(tr("settings.advanced.diarize_tooltip"))
        adv_layout.addRow(self.diarize_check)

        self.themed_cursors_check = QCheckBox(tr("settings.advanced.themed_cursors"))
        adv_layout.addRow(self.themed_cursors_check)

        self.show_recap_check = QCheckBox(tr("settings.advanced.show_recap"))
        adv_layout.addRow(self.show_recap_check)

        self.notification_sounds_check = QCheckBox(tr("settings.advanced.notification_sounds"))
        adv_layout.addRow(self.notification_sounds_check)

        # Language selector
        self.language_combo = QComboBox()
        self.language_combo.addItem("English", "en")
        self.language_combo.addItem("Français", "fr")
        self.language_combo.addItem("Deutsch", "de")
        self.language_combo.addItem("Español", "es")
        self.language_combo.addItem("Italiano", "it")
        self.language_combo.addItem("Nederlands", "nl")
        self.language_combo.addItem("Português", "pt")
        adv_layout.addRow(tr("settings.advanced.language_label"), self.language_combo)
        self.language_combo.currentIndexChanged.connect(lambda _i: self._refresh_tts_voices())

        self.tabs.addTab(adv_tab, tr("settings.tab.advanced"))

        # === Prompts Tab ===
        prompts_tab = QWidget()
        prompts_layout = QVBoxLayout(prompts_tab)

        # Prompt selector
        selector_row = QHBoxLayout()
        selector_row.addWidget(QLabel(tr("settings.prompts.prompt_label")))
        self.prompt_combo = QComboBox()
        self._prompt_keys = [
            ("prompt_summary_system", tr("settings.prompts.summary_system_label"), get_default_summary_system),
            ("prompt_condense", tr("settings.prompts.condense_label"), get_default_condense),
            ("prompt_quest_extraction", tr("settings.prompts.quest_extraction_label"), get_default_quest_extraction),
            (
                "prompt_campaign_assistant",
                tr("settings.prompts.campaign_assistant_label"),
                get_default_campaign_assistant,
            ),
        ]
        for _key, label, _default_fn in self._prompt_keys:
            self.prompt_combo.addItem(label)
        self.prompt_combo.currentIndexChanged.connect(self._on_prompt_selected)
        selector_row.addWidget(self.prompt_combo, stretch=1)
        prompts_layout.addLayout(selector_row)

        # Placeholder info
        self.prompt_info_label = QLabel("")
        self.prompt_info_label.setStyleSheet("color: #8899aa; font-size: 11px;")
        self.prompt_info_label.setWordWrap(True)
        prompts_layout.addWidget(self.prompt_info_label)

        # Prompt editor
        self.prompt_edit = QTextEdit()
        self.prompt_edit.setAcceptRichText(False)
        self.prompt_edit.textChanged.connect(self._on_prompt_text_changed)
        prompts_layout.addWidget(self.prompt_edit, stretch=1)

        # Reset button
        btn_row_prompts = QHBoxLayout()
        btn_row_prompts.addStretch()
        self.btn_reset_prompt = QPushButton(tr("settings.prompts.btn_reset"))
        self.btn_reset_prompt.clicked.connect(self._reset_current_prompt)
        btn_row_prompts.addWidget(self.btn_reset_prompt)
        prompts_layout.addLayout(btn_row_prompts)

        # Internal storage for edited prompts
        self._prompt_texts = {}
        self.tabs.addTab(prompts_tab, tr("settings.tab.prompts"))

        # === Google Drive Tab ===
        drive_tab = QWidget()
        drive_layout = QVBoxLayout(drive_tab)

        # Account group
        account_group = QGroupBox(tr("settings.drive.account_group"))
        account_form = QFormLayout(account_group)

        self.drive_status_label = QLabel(tr("settings.drive.not_connected"))
        self.drive_status_label.setStyleSheet("color: #8899aa;")
        account_form.addRow(tr("settings.drive.status_label"), self.drive_status_label)

        btn_row = QHBoxLayout()
        self.btn_drive_login = QPushButton(tr("settings.drive.btn_login"))
        self.btn_drive_login.setObjectName("btn_primary")
        self.btn_drive_login.clicked.connect(self._drive_login)
        self.btn_drive_logout = QPushButton(tr("settings.drive.btn_logout"))
        self.btn_drive_logout.clicked.connect(self._drive_logout)
        self.btn_drive_logout.setEnabled(False)
        btn_row.addWidget(self.btn_drive_login)
        btn_row.addWidget(self.btn_drive_logout)
        btn_row.addStretch()
        account_form.addRow("", btn_row)

        drive_layout.addWidget(account_group)

        # Campaign sync group
        campaign_group = QGroupBox(tr("settings.drive.campaign_sync_group"))
        campaign_form = QFormLayout(campaign_group)

        campaign_label = QLabel("")
        campaign_label.setStyleSheet("color: #d4af37;")
        self._drive_campaign_label = campaign_label
        campaign_form.addRow(tr("settings.drive.active_campaign_label"), campaign_label)

        join_row = QHBoxLayout()
        self.drive_join_id = QLineEdit()
        self.drive_join_id.setPlaceholderText(tr("settings.drive.join_placeholder"))
        join_row.addWidget(self.drive_join_id)
        join_row.addWidget(QLabel(tr("settings.drive.join_hint")))
        campaign_form.addRow(tr("settings.drive.folder_id_label"), join_row)

        folder_row = QHBoxLayout()
        self.drive_folder_id_label = QLineEdit()
        self.drive_folder_id_label.setReadOnly(True)
        self.drive_folder_id_label.setPlaceholderText(tr("settings.drive.no_folder"))
        self.btn_copy_folder_id = QPushButton(tr("settings.drive.btn_copy"))
        self.btn_copy_folder_id.clicked.connect(self._copy_folder_id)
        folder_row.addWidget(self.drive_folder_id_label, stretch=1)
        folder_row.addWidget(self.btn_copy_folder_id)
        campaign_form.addRow(tr("settings.drive.folder_id_label"), folder_row)

        drive_layout.addWidget(campaign_group)

        # Sync toggle
        self.drive_sync_checkbox = QCheckBox(tr("settings.drive.sync_checkbox"))
        self.drive_sync_checkbox.toggled.connect(self._on_sync_toggled)
        drive_layout.addWidget(self.drive_sync_checkbox)

        drive_layout.addStretch()
        self.tabs.addTab(drive_tab, tr("settings.tab.drive"))

        layout.addWidget(self.tabs)

        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._save_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _populate(self):
        """Fill fields from config."""
        self.api_key_edit.setText(self._config.get("api_key", ""))
        self.summary_model_edit.setText(self._config.get("summary_model", "mistral-large-latest"))

        # Summary backend
        provider = self._config.get("summary_provider", PROVIDER_MISTRAL)
        provider_idx = self.provider_combo.findData(provider)
        self.provider_combo.setCurrentIndex(provider_idx if provider_idx >= 0 else 0)
        self._refresh_claude_models()
        self._on_provider_changed()

        # Read-aloud backend
        tts_idx = self.tts_provider_combo.findData(self._config.get("tts_provider", TTS_PROVIDER_EDGE))
        self.tts_provider_combo.setCurrentIndex(max(tts_idx, 0))
        self._refresh_tts_voices(self._config.get("tts_voice", ""), self._config.get("language", "en"))
        self.tts_clip_edit.setText(self._config.get("tts_voice_clip", ""))
        try:
            expr = float(self._config.get("tts_expressiveness", DEFAULT_EXPRESSIVENESS) or 0)
        except (TypeError, ValueError):
            expr = DEFAULT_EXPRESSIVENESS
        self.tts_expr_spin.setValue(expr if expr >= 1 else self.tts_expr_spin.minimum())
        hints = self._config.get("tts_phoneme_hints") or {}
        self.tts_hints_edit.setPlainText(format_hints(hints if isinstance(hints, dict) else {}))
        self._on_tts_provider_changed()

        # Device
        dev = self._config.get("audio_device")
        if dev is not None:
            idx = self.device_combo.findData(dev)
            if idx >= 0:
                self.device_combo.setCurrentIndex(idx)

        self.sample_rate_spin.setValue(self._config.get("sample_rate", 16000))
        self.auto_update_check.setChecked(self._config.get("auto_update_check", True))
        self.themed_cursors_check.setChecked(self._config.get("themed_cursors", True))
        self.show_recap_check.setChecked(self._config.get("show_session_recap", True))
        self.notification_sounds_check.setChecked(self._config.get("notification_sounds_enabled", True))
        self.chunk_spin.setValue(self._config.get("chunk_duration_minutes", 150))

        bias = self._config.get("context_bias", [])
        self.bias_edit.setPlainText("\n".join(bias))
        self.diarize_check.setChecked(self._config.get("diarize", False))

        # Language
        lang = self._config.get("language", "en")
        lang_idx = self.language_combo.findData(lang)
        if lang_idx >= 0:
            self.language_combo.setCurrentIndex(lang_idx)

        # Prompts — load custom or show default
        for key, _label, _default_fn in self._prompt_keys:
            custom = self._config.get(key, "")
            self._prompt_texts[key] = custom
        self._on_prompt_selected(0)

        # Drive tab — read from campaign config
        cname = active_campaign_name(self._config)
        self._drive_campaign_label.setText(cname)
        drive_cfg = campaign_drive_config(self._config)
        folder_id = drive_cfg.get("drive_campaign_folder_id", "")
        self.drive_folder_id_label.setText(folder_id)
        self.drive_sync_checkbox.setChecked(drive_cfg.get("drive_sync_enabled", False))

        # Check existing credentials
        self._refresh_drive_status()

    def _save_and_accept(self):
        """Save settings to config and close."""
        self._config["api_key"] = self.api_key_edit.text().strip()
        self._config["summary_model"] = self.summary_model_edit.text().strip() or "mistral-large-latest"
        self._config["summary_provider"] = self.provider_combo.currentData()
        self._config["claude_model"] = self.claude_model_combo.currentData() or ""
        self._config["tts_provider"] = self.tts_provider_combo.currentData()
        self._config["tts_voice"] = self._selected_tts_voice()
        self._config["tts_voice_clip"] = self.tts_clip_edit.text().strip()
        self._config["tts_expressiveness"] = self._tts_expressiveness()
        self._config["tts_phoneme_hints"] = parse_hints_text(self.tts_hints_edit.toPlainText())[0]
        self._config["audio_device"] = self.device_combo.currentData()
        # Indices shift when devices come and go: the recorder finds the input by name.
        self._config["audio_device_name"] = (
            self.device_combo.currentText() if self.device_combo.currentData() is not None else None
        )
        self._config["sample_rate"] = self.sample_rate_spin.value()
        self._config["chunk_duration_minutes"] = self.chunk_spin.value()
        self._config["auto_update_check"] = self.auto_update_check.isChecked()
        self._config["themed_cursors"] = self.themed_cursors_check.isChecked()
        self._config["show_session_recap"] = self.show_recap_check.isChecked()
        self._config["notification_sounds_enabled"] = self.notification_sounds_check.isChecked()

        bias_text = self.bias_edit.toPlainText().strip()
        self._config["context_bias"] = [line.strip() for line in bias_text.split("\n") if line.strip()]
        self._config["diarize"] = self.diarize_check.isChecked()

        # Language
        new_lang = self.language_combo.currentData()
        self._config["language"] = new_lang

        # Prompts — save current editor state, then store all
        self._store_current_prompt()
        for key, _label, _default_fn in self._prompt_keys:
            self._config[key] = self._prompt_texts.get(key, "")

        # Drive settings — write into campaigns dict
        cname = active_campaign_name(self._config)
        if "campaigns" not in self._config:
            self._config["campaigns"] = {}
        if cname not in self._config["campaigns"]:
            self._config["campaigns"][cname] = {}

        join_id = self.drive_join_id.text().strip()
        if join_id:
            self._config["campaigns"][cname]["drive_campaign_folder_id"] = join_id
        self._config["campaigns"][cname]["drive_sync_enabled"] = self.drive_sync_checkbox.isChecked()

        save_config(self._config)

        # Apply language change immediately (no restart needed)
        if new_lang != self._initial_language:
            set_language(new_lang)

        self.accept()

    def get_config(self) -> dict:
        """Return the current configuration dictionary.

        Returns:
            A copy of the settings configuration dict.
        """
        return self._config

    # ── Prompts ────────────────────────────────────────────

    _PLACEHOLDER_HINTS = {
        "prompt_summary_system": "settings.prompts.hint.summary_system",
        "prompt_condense": "settings.prompts.hint.condense",
        "prompt_quest_extraction": "settings.prompts.hint.quest_extraction",
        "prompt_campaign_assistant": "settings.prompts.hint.campaign_assistant",
    }

    def _on_prompt_selected(self, index: int):
        """Switch the editor to the selected prompt."""
        # Save text of previously selected prompt
        self._store_current_prompt()
        self._current_prompt_index = index
        key, _label, default_fn = self._prompt_keys[index]
        custom = self._prompt_texts.get(key, "")
        self.prompt_edit.setPlainText(custom if custom else default_fn())
        hint_key = self._PLACEHOLDER_HINTS.get(key, "")
        self.prompt_info_label.setText(tr(hint_key) if hint_key else "")
        self.btn_reset_prompt.setEnabled(bool(custom))

    def _on_prompt_text_changed(self):
        """Enable the reset button when the editor text differs from default."""
        if not hasattr(self, "_current_prompt_index"):
            return
        _key, _label, default_fn = self._prompt_keys[self._current_prompt_index]
        text = self.prompt_edit.toPlainText().strip()
        self.btn_reset_prompt.setEnabled(text != default_fn().strip())

    def _store_current_prompt(self):
        """Save the editor text back to the internal dict."""
        if not hasattr(self, "_current_prompt_index"):
            return
        key, _label, default_fn = self._prompt_keys[self._current_prompt_index]
        text = self.prompt_edit.toPlainText().strip()
        # Store empty string if text matches default (= no customization)
        if text == default_fn().strip():
            self._prompt_texts[key] = ""
        else:
            self._prompt_texts[key] = text
        self.btn_reset_prompt.setEnabled(bool(self._prompt_texts[key]))

    def _reset_current_prompt(self):
        """Reset the current prompt to its built-in default."""
        key, _label, default_fn = self._prompt_keys[self._current_prompt_index]
        self.prompt_edit.setPlainText(default_fn())
        self._prompt_texts[key] = ""
        self.btn_reset_prompt.setEnabled(False)

    # ── Google Drive ────────────────────────────────────────

    def _refresh_drive_status(self):
        """Update the Drive account status label from saved credentials."""
        try:
            from .drive_auth import get_user_email, load_credentials

            creds = load_credentials()
            if creds and creds.valid:
                email = get_user_email(creds)
                self.drive_status_label.setText(email or tr("settings.drive.connected"))
                self.drive_status_label.setStyleSheet("color: #7ec83a;")
                self.btn_drive_login.setEnabled(False)
                self.btn_drive_logout.setEnabled(True)
            else:
                self.drive_status_label.setText(tr("settings.drive.not_connected"))
                self.drive_status_label.setStyleSheet("color: #8899aa;")
                self.btn_drive_login.setEnabled(True)
                self.btn_drive_logout.setEnabled(False)
        except ImportError:
            self.drive_status_label.setText(tr("settings.drive.deps_missing"))
            self.drive_status_label.setStyleSheet("color: #ff6b6b;")
            self.btn_drive_login.setEnabled(False)

    def _drive_login(self):
        """Start the OAuth2 login flow."""
        try:
            from .drive_auth import start_auth_flow

            self.btn_drive_login.setEnabled(False)
            self.btn_drive_login.setText(tr("settings.drive.logging_in"))
            self._auth_thread, self._auth_worker = start_auth_flow()
            self._auth_worker.auth_completed.connect(self._on_auth_completed)
            self._auth_worker.auth_failed.connect(self._on_auth_failed)
            self._auth_thread.start()
        except ImportError:
            dlg.critical(
                self,
                tr("app.campaign.error_title"),
                tr("app.campaign.drive_install_deps"),
            )

    def _on_auth_completed(self, creds):
        """OAuth2 flow completed successfully."""
        self.btn_drive_login.setText(tr("settings.drive.btn_login"))
        self._refresh_drive_status()

    def _on_auth_failed(self, error: str):
        """OAuth2 flow failed."""
        self.btn_drive_login.setText(tr("settings.drive.btn_login"))
        self.btn_drive_login.setEnabled(True)
        dlg.warning(self, tr("settings.drive.login_failed_title"), tr("settings.drive.login_failed", error=error))

    def _drive_logout(self):
        """Disconnect from Google Drive."""
        from .drive_auth import delete_credentials

        delete_credentials()
        self._refresh_drive_status()

    def _on_sync_toggled(self, checked: bool):
        """When sync is ticked on, resolve the Drive folder ID immediately."""
        if not checked:
            return
        # Already have a folder ID (from join field or previous run)?
        if self.drive_folder_id_label.text():
            return

        cname = active_campaign_name(self._config)
        self.drive_folder_id_label.setPlaceholderText(tr("settings.drive.creating_folder"))

        self._folder_worker = _FolderWorker(cname)
        self._folder_thread = QThread()
        self._folder_worker.moveToThread(self._folder_thread)
        self._folder_thread.started.connect(self._folder_worker.run)
        self._folder_worker.finished.connect(self._on_folder_resolved)
        self._folder_worker.error.connect(self._on_folder_error)
        self._folder_thread.start()

    def _on_folder_resolved(self, folder_id: str):
        """Drive folder was created / found — show the ID."""
        if self._folder_thread:
            self._folder_thread.quit()
            self._folder_thread.wait()
            self._folder_thread = None
            self._folder_worker = None
        self.drive_folder_id_label.setText(folder_id)
        self.drive_folder_id_label.setPlaceholderText(tr("settings.drive.no_folder"))
        # Also store it so _save_and_accept persists it
        cname = active_campaign_name(self._config)
        if "campaigns" not in self._config:
            self._config["campaigns"] = {}
        if cname not in self._config["campaigns"]:
            self._config["campaigns"][cname] = {}
        self._config["campaigns"][cname]["drive_campaign_folder_id"] = folder_id

    def _on_folder_error(self, error: str):
        """Drive folder resolution failed."""
        if self._folder_thread:
            self._folder_thread.quit()
            self._folder_thread.wait()
            self._folder_thread = None
            self._folder_worker = None
        self.drive_folder_id_label.setPlaceholderText(tr("settings.drive.no_folder"))
        dlg.warning(self, "Google Drive", tr("settings.drive.folder_error", error=error))

    def _copy_folder_id(self):
        """Copy the campaign folder ID to clipboard."""
        folder_id = self.drive_folder_id_label.text()
        if folder_id:
            from PySide6.QtWidgets import QApplication

            QApplication.clipboard().setText(folder_id)

    # ── AI backend ──────────────────────────────────────────

    def _refresh_claude_models(self, _checked: bool = False):
        """Detect the Claude CLI and repopulate the model list."""
        current = self.claude_model_combo.currentData() or self._config.get("claude_model", "")
        self.claude_model_combo.clear()

        if not claude_cli.is_available(refresh=True):
            self.claude_status.setText(tr("settings.ai.claude_not_found"))
            self.claude_status.setStyleSheet("color: #ff6b6b; font-size: 11px;")
            self.claude_model_combo.setEnabled(False)
            if current:
                self.claude_model_combo.addItem(current, current)
            return

        self.claude_model_combo.setEnabled(True)
        for name in claude_cli.list_models():
            self.claude_model_combo.addItem(name, name)
        if current:
            idx = self.claude_model_combo.findData(current)
            if idx < 0:
                # A model saved earlier that this account no longer lists
                self.claude_model_combo.insertItem(0, current, current)
                idx = 0
            self.claude_model_combo.setCurrentIndex(idx)
        version = claude_cli.get_version()
        self.claude_status.setText(tr("settings.ai.claude_detected", version=version or "?"))
        self.claude_status.setStyleSheet("color: #7ec83a; font-size: 11px;")

    def _on_provider_changed(self, _index: int = 0):
        """Show only the fields relevant to the selected summary provider."""
        uses_claude = self.provider_combo.currentData() == PROVIDER_CLAUDE_CLI
        self.claude_model_combo.setEnabled(uses_claude and claude_cli.is_available())
        self.btn_refresh_claude.setEnabled(uses_claude)

    def _on_tts_provider_changed(self, _index: int = 0):
        """Enable the Voxtral voice fields only when Voxtral reads aloud."""
        uses_mistral = self.tts_provider_combo.currentData() == TTS_PROVIDER_MISTRAL
        for widget in (
            self.tts_voice_combo,
            self.tts_clip_edit,
            self.btn_tts_clip,
            self.edge_clip_voice_combo,
            self.edge_clip_pitch_spin,
            self.edge_clip_rate_spin,
            self.btn_edge_clip,
            self.tts_expr_spin,
        ):
            widget.setEnabled(uses_mistral)
        # A voice clip replaces the preset voice
        self.tts_voice_combo.setEnabled(uses_mistral and not self.tts_clip_edit.text().strip())

    def _refresh_tts_voices(self, voice_id: str | None = None, language: str | None = None):
        """List the Voxtral voices for the chosen language, marked by gender.

        Args:
            voice_id: Voice to select; defaults to the one selected now.
            language: App language; defaults to the one picked in the Advanced tab.
        """
        if voice_id is None:
            voice_id = self._selected_tts_voice()
        if language is None:
            language = self.language_combo.currentData() or "en"
        voice_id = mistral_voice_for(voice_id, language)
        self.tts_voice_combo.blockSignals(True)
        self.tts_voice_combo.clear()
        for vid, name, locale, gender in mistral_voices_for(language):
            sign = "\u2640" if gender == "F" else "\u2642"
            label = f"{name} {sign}"
            if locale.startswith("en"):
                label += f"  \u00b7  {tr('settings.ai.tts_accent_' + locale[3:].lower())}"
            self.tts_voice_combo.addItem(label, vid)
        if self.tts_voice_combo.findData(voice_id) < 0:
            # A saved custom voice set by hand in config.json: keep it selectable
            self.tts_voice_combo.addItem(voice_id, voice_id)
        self.tts_voice_combo.setCurrentIndex(self.tts_voice_combo.findData(voice_id))
        self.tts_voice_combo.blockSignals(False)

        current_edge = self.edge_clip_voice_combo.currentData()
        self.edge_clip_voice_combo.clear()
        for short_name, name, region, gender in edge_voices_for(language):
            sign = "\u2640" if gender == "F" else "\u2642"
            self.edge_clip_voice_combo.addItem(f"{name} {sign}  \u00b7  {region}", short_name)
        self.edge_clip_voice_combo.setCurrentIndex(max(self.edge_clip_voice_combo.findData(current_edge), 0))

    def _check_tts_hints(self):
        """Count the valid pronunciation lines and name the ones Voxtral would refuse."""
        hints, errors = parse_hints_text(self.tts_hints_edit.toPlainText())
        if errors:
            self.tts_hints_status.setText(
                tr("settings.ai.tts_hints_invalid", count=len(hints), lines="; ".join(errors))
            )
            self.tts_hints_status.setStyleSheet("color: #ff6b6b; font-size: 11px;")
        else:
            self.tts_hints_status.setText(tr("settings.ai.tts_hints_count", count=len(hints)) if hints else "")
            self.tts_hints_status.setStyleSheet("color: #8899aa; font-size: 11px;")

    def _suggest_tts_hints(self):
        """Ask the summary AI for pronunciations of the campaign's English terms and names."""
        if self._hints_thread:
            return
        config = dict(self._config)
        config["api_key"] = self.api_key_edit.text().strip()
        config["summary_provider"] = self.provider_combo.currentData()
        config["claude_model"] = self.claude_model_combo.currentData() or ""
        config["summary_model"] = self.summary_model_edit.text().strip() or "mistral-large-latest"
        text = campaign_text([quest_log_path(self._config), journal_path(self._config)])
        if not text.strip():
            self.tts_hints_status.setText(tr("settings.ai.tts_hints_no_text"))
            self.tts_hints_status.setStyleSheet("color: #ff6b6b; font-size: 11px;")
            return
        known = parse_hints_text(self.tts_hints_edit.toPlainText())[0]
        self._hints_worker = _HintsWorker(config, text, self.language_combo.currentData(), known)
        self._hints_thread = QThread()
        self._hints_worker.moveToThread(self._hints_thread)
        self._hints_thread.started.connect(self._hints_worker.run)
        self._hints_worker.finished.connect(self._on_tts_hints_suggested)
        self._hints_worker.error.connect(self._on_tts_hints_error)
        self.btn_tts_hints.setEnabled(False)
        self.tts_hints_status.setText(tr("settings.ai.tts_hints_suggesting"))
        self.tts_hints_status.setStyleSheet("color: #8899aa; font-size: 11px;")
        self._hints_thread.start()

    def _end_hints_worker(self):
        """Release the suggestion worker thread."""
        if self._hints_thread:
            self._hints_thread.quit()
            self._hints_thread.wait()
        self._hints_thread = None
        self._hints_worker = None
        self.btn_tts_hints.setEnabled(True)

    def _on_tts_hints_suggested(self, hints: dict):
        """Append the suggested words to the list, for the user to review."""
        self._end_hints_worker()
        if hints:
            current = self.tts_hints_edit.toPlainText().rstrip()
            added = format_hints(hints)
            self.tts_hints_edit.setPlainText(f"{current}\n{added}" if current else added)
        self._check_tts_hints()
        self.tts_hints_status.setText(
            tr("settings.ai.tts_hints_suggested", count=len(hints)) + "  " + self.tts_hints_status.text()
        )

    def _on_tts_hints_error(self, message: str):
        """Show why no suggestion came back."""
        self._end_hints_worker()
        self.tts_hints_status.setText(tr("settings.ai.tts_hints_failed", error=message))
        self.tts_hints_status.setStyleSheet("color: #ff6b6b; font-size: 11px;")

    def _make_edge_clip(self):
        """Read a sample with the chosen Edge voice and use it as the Voxtral voice clip."""
        voice = self.edge_clip_voice_combo.currentData()
        if not voice or self._clip_thread:
            return
        pitch = self.edge_clip_pitch_spin.value()
        rate = self.edge_clip_rate_spin.value()
        path = os.path.join(
            ensure_dir(os.path.join(project_root(), "tts_clips")), f"{voice}_{pitch:+d}Hz_{rate:+d}pct.mp3"
        )
        self._clip_worker = _EdgeClipWorker(tr("settings.ai.tts_clip_text"), voice, pitch, rate, path)
        self._clip_thread = QThread()
        self._clip_worker.moveToThread(self._clip_thread)
        self._clip_thread.started.connect(self._clip_worker.run)
        self._clip_worker.finished.connect(self._on_edge_clip_done)
        self._clip_worker.error.connect(self._on_edge_clip_error)
        self.btn_edge_clip.setEnabled(False)
        self.tts_preview_status.setText(tr("settings.ai.tts_clip_making"))
        self.tts_preview_status.setStyleSheet("color: #8899aa; font-size: 11px;")
        self._clip_thread.start()

    def _end_edge_clip(self):
        """Release the clip worker thread."""
        if self._clip_thread:
            self._clip_thread.quit()
            self._clip_thread.wait()
        self._clip_thread = None
        self._clip_worker = None
        self.btn_edge_clip.setEnabled(self.tts_provider_combo.currentData() == TTS_PROVIDER_MISTRAL)

    def _on_edge_clip_done(self, path: str, duration: float):
        """Put the new clip in the clip field."""
        self._end_edge_clip()
        self.tts_clip_edit.setText(path)
        self.tts_preview_status.setText(tr("settings.ai.tts_clip_made", seconds=round(duration)))
        self.tts_preview_status.setStyleSheet("color: #7ec83a; font-size: 11px;")

    def _on_edge_clip_error(self, message: str):
        """Show why the clip could not be made."""
        self._end_edge_clip()
        self.tts_preview_status.setText(tr("settings.ai.tts_clip_failed", error=message))
        self.tts_preview_status.setStyleSheet("color: #ff6b6b; font-size: 11px;")

    def _selected_tts_voice(self) -> str:
        """Return the Voxtral voice ID picked in the voice combo.

        Returns:
            The voice ID.
        """
        return self.tts_voice_combo.currentData() or ""

    def _tts_expressiveness(self) -> float:
        """Return the expressiveness picked, 0 for Mistral's default."""
        value = self.tts_expr_spin.value()
        return 0.0 if value < 1 else value

    def _toggle_tts_preview(self):
        """Read a sample sentence with the voice settings shown, or stop that reading."""
        if self._preview:
            self._stop_tts_preview()
            return
        preview_config = {
            "tts_provider": self.tts_provider_combo.currentData(),
            "tts_voice": self._selected_tts_voice(),
            "tts_voice_clip": self.tts_clip_edit.text().strip(),
            "tts_expressiveness": self._tts_expressiveness(),
            "api_key": self.api_key_edit.text().strip(),
            "language": self.language_combo.currentData(),
            "tts_phoneme_hints": parse_hints_text(self.tts_hints_edit.toPlainText())[0],
        }
        thread, engine = create_tts_thread()
        engine.set_config_getter(lambda: preview_config)
        engine.error.connect(self._on_tts_preview_error)
        engine.finished.connect(lambda e=engine: self._on_tts_preview_finished(e))
        self._preview = (thread, engine)
        self.tts_preview_status.setText(tr("settings.ai.tts_preview_loading"))
        self.tts_preview_status.setStyleSheet("color: #8899aa; font-size: 11px;")
        self.btn_tts_preview.setText(tr("settings.ai.tts_btn_stop"))
        thread.start()
        engine.speak_requested.emit(tr("settings.ai.tts_preview_text"))

    def _stop_tts_preview(self):
        """Stop the voice preview without blocking on a request in flight."""
        if not self._preview:
            return
        thread, engine = self._preview
        self._preview = None
        engine.stop()
        thread.quit()
        # The thread ends once its current request returns: keep it alive until then
        self._old_previews.append((thread, engine))
        thread.finished.connect(lambda t=thread: self._forget_preview(t))
        self.btn_tts_preview.setText(tr("settings.ai.tts_btn_preview"))
        self.tts_preview_status.setText("")

    def _forget_preview(self, thread):
        """Drop a finished preview thread."""
        self._old_previews = [p for p in self._old_previews if p[0] is not thread]

    def _on_tts_preview_finished(self, engine):
        """Reset the preview button when the sample has been read."""
        if self._preview and self._preview[1] is engine:
            status = self.tts_preview_status.text()
            self._stop_tts_preview()
            # Keep a fallback/error message visible after the reading
            if status != tr("settings.ai.tts_preview_loading"):
                self.tts_preview_status.setText(status)

    def _on_tts_preview_error(self, message: str):
        """Show why the preview could not use the chosen voice."""
        self.tts_preview_status.setText(message)
        self.tts_preview_status.setStyleSheet("color: #ff6b6b; font-size: 11px;")

    def done(self, r):  # pylint: disable=invalid-name
        """Stop the voice preview when the dialog closes."""
        self._stop_tts_preview()
        for thread in (self._clip_thread, self._hints_thread):
            if thread:
                thread.quit()
                thread.wait(5000)
        for thread, _engine in self._old_previews:
            thread.wait(2000)
        super().done(r)

    def _browse_tts_clip(self):
        """Pick an audio clip whose voice Voxtral should imitate."""
        path, _ = QFileDialog.getOpenFileName(
            self, tr("settings.ai.tts_clip_dialog"), "", tr("settings.ai.tts_clip_filter")
        )
        if path:
            self.tts_clip_edit.setText(path)

    def _test_api(self):
        """Test the Mistral API connection."""
        key = self.api_key_edit.text().strip()
        if not key:
            self.api_status.setText(tr("settings.api.enter_key_first"))
            self.api_status.setStyleSheet("color: #ff6b6b;")
            return
        try:
            mistral_cls = mistral_class()
            client = mistral_cls(api_key=key)
            client.models.list()
            self.api_status.setText(tr("settings.api.test_success"))
            self.api_status.setStyleSheet("color: #7ec83a;")
        except Exception as e:
            self.api_status.setText(tr("settings.api.test_fail", error=e))
            self.api_status.setStyleSheet("color: #ff6b6b;")

    def _test_mic(self):
        """Quick microphone test."""
        try:
            import numpy as np
            import sounddevice as sd

            dev = self.device_combo.currentData()
            sr = self.sample_rate_spin.value()
            data = sd.rec(int(sr * 1), samplerate=sr, channels=1, dtype="int16", device=dev)
            sd.wait()
            rms = np.sqrt(np.mean(data.astype(np.float32) ** 2))
            if rms > 100:
                dlg.information(self, tr("settings.audio.test_title"), tr("settings.audio.test_ok", level=f"{rms:.0f}"))
            else:
                dlg.warning(self, tr("settings.audio.test_title"), tr("settings.audio.test_weak"))
        except Exception as e:
            dlg.critical(self, tr("settings.audio.test_title"), tr("settings.audio.test_error", error=e))


class _FolderWorker(QObject):
    """Resolve the Drive campaign folder ID in a background thread."""

    finished = Signal(str)  # folder_id
    error = Signal(str)

    def __init__(self, campaign_name: str):
        super().__init__()
        self._campaign_name = campaign_name

    def run(self):
        """Resolve or create the Drive campaign folder."""
        try:
            from googleapiclient.discovery import build

            from .drive_auth import load_credentials
            from .drive_sync import DriveFolderManager

            creds = load_credentials()
            if not creds:
                self.error.emit(tr("settings.drive.not_connected_error"))
                return
            service = build("drive", "v3", credentials=creds)
            mgr = DriveFolderManager(service)
            folder_id = mgr.get_or_create_campaign_folder(self._campaign_name)
            self.finished.emit(folder_id)
        except Exception as e:
            self.error.emit(str(e))


class _HintsWorker(QObject):
    """Ask the summary AI for pronunciation hints in a background thread."""

    finished = Signal(dict)  # word -> phonemes
    error = Signal(str)

    def __init__(self, config: dict, text: str, language: str, known: dict):
        super().__init__()
        self._config = config
        self._text = text
        self._language = language
        self._known = known

    def run(self):
        """Query the backend and keep the valid suggestions."""
        try:
            from .summarizer import build_backend

            backend = build_backend(self._config)
            self.finished.emit(suggest_hints(backend, self._text, self._language, self._known))
        except Exception as e:  # pylint: disable=broad-except
            self.error.emit(str(e))


class _EdgeClipWorker(QObject):
    """Make a Voxtral voice clip from an Edge voice in a background thread."""

    finished = Signal(str, float)  # path, duration in seconds
    error = Signal(str)

    def __init__(self, text: str, voice: str, pitch_hz: int, rate_pct: int, path: str):
        super().__init__()
        self._args = (text, voice, pitch_hz, rate_pct, path)

    def run(self):
        """Generate the clip."""
        try:
            duration = make_edge_clip(*self._args)
            self.finished.emit(self._args[4], duration)
        except Exception as e:  # pylint: disable=broad-except
            self.error.emit(str(e))


class FirstRunWizard(QDialog):
    """Shown on first launch when no API key is configured."""

    def __init__(self, config: dict, parent=None):
        super().__init__(parent)
        self._config = config
        self.setWindowTitle(tr("wizard.title"))
        self.setMinimumSize(620, 440)
        self._build_ui()
        self._apply_theme()

    def _build_ui(self):
        layout = QVBoxLayout(self)

        # Banner
        banner_path = resource_path("assets/images/app/banner_dndlogger.png")
        if os.path.exists(banner_path):
            banner_pix = QPixmap(banner_path)
            if not banner_pix.isNull():
                banner_label = QLabel()
                banner_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                banner_label.setPixmap(banner_pix.scaledToWidth(597, Qt.TransformationMode.SmoothTransformation))
                layout.addWidget(banner_label)
                layout.addSpacing(8)
        else:
            # Fallback text title
            title = QLabel(tr("wizard.welcome"))
            title.setObjectName("heading")
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(title)

        subtitle = QLabel(tr("wizard.subtitle"))
        subtitle.setObjectName("subheading")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)
        layout.addSpacing(16)

        # API Key
        api_group = QGroupBox(tr("wizard.api_group"))
        api_layout = QFormLayout(api_group)
        self.api_key_edit = QLineEdit()
        self.api_key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key_edit.setPlaceholderText(tr("wizard.api_placeholder"))
        api_layout.addRow(self.api_key_edit)

        api_hint = QLabel(tr("wizard.api_hint"))
        api_hint.setStyleSheet("color: #8899aa; font-size: 11px;")
        api_layout.addRow(api_hint)
        layout.addWidget(api_group)

        # Audio
        audio_group = QGroupBox(tr("wizard.mic_group"))
        audio_layout = QFormLayout(audio_group)
        self.device_combo = QComboBox()
        self._devices = AudioRecorder.list_devices()
        self.device_combo.addItem(tr("settings.audio.device_default"), None)
        for dev in self._devices:
            self.device_combo.addItem(dev["name"], dev["index"])
        audio_layout.addRow(tr("wizard.mic_device_label"), self.device_combo)
        layout.addWidget(audio_group)

        layout.addStretch()

        # Buttons
        btn_layout = QHBoxLayout()
        self.btn_skip = QPushButton(tr("wizard.btn_skip"))
        self.btn_done = QPushButton(tr("wizard.btn_done"))
        self.btn_done.setObjectName("btn_gold")
        btn_layout.addWidget(self.btn_skip)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_done)
        layout.addLayout(btn_layout)

        self.btn_skip.clicked.connect(self.reject)
        self.btn_done.clicked.connect(self._finish)

    def _apply_theme(self):
        """Apply frost-themed background and overlays to the wizard."""
        # Background
        bg_path = resource_path("assets/images/backgrounds/bg_icewind_dale.png")
        if os.path.exists(bg_path):
            palette = self.palette()
            bg_pix = QPixmap(bg_path)
            if not bg_pix.isNull():
                palette.setBrush(QPalette.ColorRole.Window, QBrush(bg_pix))
                self.setPalette(palette)
                self.setAutoFillBackground(True)

        # Frost corner decorations
        self._filigree_overlay = GoldFiligreeOverlay(self)

    def _finish(self):
        key = self.api_key_edit.text().strip()
        if key:
            self._config["api_key"] = key
        dev = self.device_combo.currentData()
        self._config["audio_device"] = dev
        self._config["audio_device_name"] = self.device_combo.currentText() if dev is not None else None

        save_config(self._config)
        self.accept()

    def get_config(self) -> dict:
        """Return the current configuration dictionary.

        Returns:
            A copy of the settings configuration dict.
        """
        return self._config
