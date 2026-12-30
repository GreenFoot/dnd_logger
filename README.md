# D&D Logger

A PySide6 desktop application for recording, transcribing, and summarizing Dungeons & Dragons sessions. Features an embedded D&D Beyond browser, a quest log, a journal, and an AI-powered transcription/summarization pipeline using the Mistral API.

Available in 7 languages (English, French, German, Spanish, Italian, Dutch, Portuguese) with live switching. D&D-specific terms remain in English across all languages.

## Features

- **Audio recording** of game sessions with pause/resume (WAV, converted to FLAC for transcription)
- **AI transcription** via Mistral Voxtral with D&D-specific context bias
- **Speaker names (experimental)** -- players are named from a past recording (or record their voice once), and transcripts show `[Marc]: ...` in front of what they say, recognized locally by a voiceprint model
- **AI summarization** in epic fantasy style, with context chaining for long sessions
- **AI quest extraction** from session summaries with inline diff preview for review
- **Embedded D&D Beyond browser** with persistent login (cookies saved across sessions)
- **Quest log** -- rich text editor with auto-save, section folding, and search (Ctrl+F)
- **Journal** -- separate rich text editor for campaign notes with section folding and search
- **Google Drive sync** -- share quest log, journal, and campaign settings across players via a shared Google Drive folder
- **Text-to-speech** readback of summaries with animated overlay controls (play/pause/stop)
- **Audio import** -- import existing audio files (FLAC, WAV, MP3, OGG, M4A) for transcription
- **7 campaign themes** -- Icewind Dale, Curse of Strahd, Descent into Avernus, Tomb of Annihilation, Storm King's Thunder, Waterdeep Dragon Heist, Out of the Abyss -- with themed QSS, backgrounds, snow/particle overlays, and aurora shimmer effects
- **Editable AI prompts** -- customize the summarization, condensation, and quest extraction prompts in Settings
- **Multilingual UI** -- 7 languages with live switching (no restart required)
- **Dark fantasy styling** (Cinzel font, gold filigree overlays, themed dialogs)

## Project Structure

```
dnd_logger/
├── main.py                    # Entry point
├── requirements.txt           # Python dependencies
├── installer.iss              # Inno Setup installer script
├── setup_appdata.py           # One-time script to migrate data to %APPDATA%
├── src/
│   ├── app.py                 # QMainWindow -- splitter layout, menus, sync engine init
│   ├── audio_recorder.py      # sounddevice InputStream -> queue -> writer thread -> WAV
│   ├── transcriber.py         # Audio chunking (FLAC) + Mistral Voxtral API pipeline
│   ├── voice_profiles.py      # Per-campaign voice clips (storage, audio helpers)
│   ├── voiceprint.py          # Local voiceprint model: names transcript lines, groups voices
│   ├── voice_dialogs.py       # Voice calibration and "identify speakers" dialogs
│   ├── summarizer.py          # Mistral chat summarization (epic fantasy style)
│   ├── session_tab.py         # Record -> transcribe -> summarize UI tab
│   ├── quest_log.py           # Rich text quest log with auto-save
│   ├── journal.py             # Rich text journal editor
│   ├── quest_extractor.py     # AI quest extraction from summaries with diff preview
│   ├── rich_editor.py         # Shared rich text editor base (toolbar, search, folding)
│   ├── fold_manager.py        # Heading/bullet fold region detection and state
│   ├── fold_gutter.py         # Fold toggle gutter widget for editors
│   ├── diff_utils.py          # Shared inline diff highlighting utilities
│   ├── web_panel.py           # QWebEngineView with persistent D&D Beyond profile
│   ├── settings.py            # SettingsDialog + FirstRunWizard (API, Audio, Advanced, Prompts, Drive)
│   ├── themed_dialogs.py      # Themed QMessageBox/QInputDialog replacements
│   ├── drive_credentials.py   # OAuth2 client config (gitignored, user-provided)
│   ├── drive_auth.py          # Google OAuth2 flow, token persistence
│   ├── drive_sync.py          # Google Drive sync engine (poll, upload, conflict detection)
│   ├── sync_conflict_dialog.py # Conflict resolution UI (local vs remote vs merge)
│   ├── tts_engine.py          # edge_tts TTS engine (Microsoft Edge TTS)
│   ├── tts_overlay.py         # Animated TTS playback overlay (play/pause/stop)
│   ├── snow_particles.py      # Snow/particle and aurora shimmer overlays
│   ├── filigree_overlay.py    # Gold filigree corner overlay
│   ├── campaign_assistant.py  # AI-powered Campaign Assistant
│   ├── session_recap_overlay.py # Session recap overlay on startup
│   ├── shortcuts_overlay.py   # Keyboard shortcuts overlay (F1)
│   ├── themed_cursor.py       # Themed gauntlet cursor
│   ├── i18n/                  # Internationalization module
│   │   ├── __init__.py        # tr() lookup, set_language(), get_language()
│   │   ├── en.py              # English translations (source of truth)
│   │   ├── fr.py              # French
│   │   ├── de.py              # German
│   │   ├── es.py              # Spanish
│   │   ├── it.py              # Italian
│   │   ├── nl.py              # Dutch
│   │   └── pt.py              # Portuguese
│   └── utils.py               # Paths, config I/O (personal + shared split), helpers
└── assets/
    ├── fonts/                 # Cinzel font family (.ttf)
    ├── images/                # Icons, backgrounds, tab icons, banners, textures
    └── styles/
        ├── theme_meta.json    # Theme metadata (palette, overlays, particle config)
        ├── icewind_dale.qss   # Icewind Dale theme (default)
        ├── curse_of_strahd.qss
        ├── descent_into_avernus.qss
        ├── tomb_of_annihilation.qss
        ├── storm_kings_thunder.qss
        ├── waterdeep_dragon_heist.qss
        └── out_of_the_abyss.qss
```

## Requirements

- Python 3.11+
- Windows (uses edge_tts for speech synthesis, QWebEngine, Windows-specific paths)

### Python Dependencies

```
PySide6 >= 6.6.0
PySide6-WebEngine >= 6.6.0           # note: included via PySide6-Addons on some installs
sounddevice >= 0.4.6
soundfile >= 0.12.1
mistralai >= 1.0.0
edge_tts
numpy
google-api-python-client >= 2.100.0   # optional, for Google Drive sync
google-auth-httplib2 >= 0.1.1         # optional, for Google Drive sync
google-auth-oauthlib >= 1.1.0         # optional, for Google Drive sync
```

> **Note:** The Google API packages are only required if you want to use the Google Drive sync feature. The app works without them -- the Drive tab in settings will show a "dependencies missing" message.

## Development Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application (use pythonw on Windows to avoid shell killing the app)
pythonw main.py
```

> **Note:** You must use `pythonw` instead of `python` on Windows. Using `python` causes the shell parent process to kill the app when it loses focus.

### First Run

On first launch:
1. A campaign creation dialog prompts for a campaign name (or to join one via Google Drive)
2. A setup wizard prompts for:
   - Mistral API key (required for transcription and summarization)
   - Audio input device selection

### D&D Beyond Login

The embedded browser uses a persistent QWebEngineProfile with `ForcePersistentCookies`, so your D&D Beyond login persists across sessions. **Google OAuth is not supported** in QWebEngine -- use email/password login instead.

## Data Storage

### In Development

All user data is stored in the project root directory:

```
dnd_logger/
├── config.json              # Personal settings (API key, audio, campaign config)
├── drive_token.json         # Google OAuth2 refresh token (gitignored)
├── dnd_logger.log           # Application log (rotating, 2 MB max, 3 backups)
├── models/                  # Voiceprint model, downloaded on first use (~26 MB)
├── campaigns/
│   ├── <campaign_name>/
│   │   ├── quest_log.html       # Quest log content (auto-saved, synced via Drive)
│   │   ├── journal.html         # Journal content (auto-saved, synced via Drive)
│   │   ├── shared_config.json   # Shared settings (synced via Drive)
│   │   ├── drive_sync_state.json # Sync state tracking
│   │   ├── voices/              # Voice profiles: profiles.json + one WAV per player (local, not synced)
│   │   └── sessions/
│   │       └── session_YYYYMMDD_HHMMSS/
│   │           ├── recording.wav       # Raw audio recording
│   │           ├── full_audio.flac     # FLAC conversion
│   │           ├── chunk_NNN.flac      # FLAC chunks (only if audio > 2.5h)
│   │           ├── transcript.txt      # Transcription output
│   │           └── transcript_segments.json # Each line's text, speaker and time in the recording (for renaming speakers)
│   └── _trash/                  # Deleted campaigns (restorable)
└── browser_data/                # QWebEngine profile (cookies, cache, local storage)
```

### As a Compiled Executable

User data is stored in `%APPDATA%\DnDLogger\` with the same structure as above. Bundled assets (fonts, images, stylesheets) remain inside the PyInstaller bundle.

To migrate existing data from a development setup to the exe data directory, run:

```bash
python setup_appdata.py            # skip files that already exist
python setup_appdata.py --force    # overwrite all files
```

This copies `config.json`, campaign data, and `sessions/` to `%APPDATA%\DnDLogger\`.

## Building the Executable

```bash
# Install PyInstaller
pip install pyinstaller

# Build using the spec file (--onedir mode, required for QWebEngine)
pyinstaller dnd_logger.spec --noconfirm
```

The output is in `dist/DnD Logger/`. The entry point is `DnD Logger.exe`.

> **Important:** The `--onefile` mode is not compatible with QWebEngine. The spec file uses `--onedir` with `collect_all` for QtWebEngine data and binaries.

## Creating the Installer

The project includes an [Inno Setup](https://jrsoftware.org/isinfo.php) script to package the app as a standard Windows installer. The installer requires **no admin rights**.

### Prerequisites

Download and install [Inno Setup](https://jrsoftware.org/isdl.php) (free).

### Building the installer

1. First build the exe with PyInstaller (see above)
2. Then compile the installer:

```bash
# From the Inno Setup GUI: open installer.iss and click Build > Compile
# Or from command line (if iscc is in PATH):
iscc installer.iss
```

The output is `installer_output/DnDLogger_Setup.exe`.

### What the installer does

- Installs the app to `%LOCALAPPDATA%\DnD Logger\` (no admin rights needed)
- Creates a Start Menu entry with an uninstaller
- Optionally creates a desktop shortcut
- Offers to launch the app after installation
- Multilingual UI (follows app language setting)

### Install locations summary

| What | Where |
|------|-------|
| App binaries | `%LOCALAPPDATA%\DnD Logger\` |
| User data | `%APPDATA%\DnDLogger\` |

### Distributing

To distribute the app, share **one** of the following:

- **Installer (recommended):** `installer_output/DnDLogger_Setup.exe` -- single file, handles installation and shortcuts
- **Portable:** the entire `dist/DnD Logger/` folder -- run `DnD Logger.exe` directly, no installation needed

## macOS

### Installing the release

Download `DnDLogger_<version>_macOS.dmg` from the GitHub release (Apple Silicon Macs), open it and drag **DnD Logger** into **Applications**.

The app is not signed with an Apple Developer ID, so macOS blocks the first launch. Open it once, then go to **System Settings > Privacy & Security** and click **Open Anyway**. Alternatively, run:

```bash
xattr -dr com.apple.quarantine "/Applications/DnD Logger.app"
```

On the first recording, macOS asks for microphone access: allow it, otherwise recordings are silent.

User data lives in `~/Library/Application Support/DnD Logger/`.

### Building on macOS

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt pyinstaller
.venv/bin/python main.py                                  # run from source
.venv/bin/pyinstaller dnd_logger.spec --noconfirm         # builds dist/DnD Logger.app
```

The release workflow builds the `.dmg` on a macOS runner alongside the Windows installer.

## Audio Pipeline

1. **Recording:** `sounddevice` InputStream captures audio via PortAudio callback into a queue, a writer thread writes to WAV in real time (constant memory usage)
2. **Chunking:** If the recording exceeds 2.5 hours (configurable), it is split into FLAC chunks with 10-second overlap
3. **Conversion:** WAV is converted to FLAC before upload (lossless, ~50-60% smaller)
4. **Transcription:** Each chunk is uploaded to the Mistral Voxtral API with D&D context bias. Retries on rate limits (429)
5. **Summarization:** The transcript is sent to Mistral chat for summarization in epic fantasy style (language matches the app setting). Transcripts exceeding 28k characters use two-stage summarization with context chaining
6. **Quest extraction:** Quests mentioned in the summary can be extracted and added to the quest log

### Speaker names (experimental)

With speaker names on (Settings > Advanced) and voice profiles saved for the campaign, Mistral is asked only for the text and the timing of each line. Each line of at least one second is then compared, on this computer, with the players' saved clips using a voiceprint model (WeSpeaker ResNet34, run with `sherpa-onnx`; downloaded once to `models/`, checksum-verified). A line gets a player's name only when that player clearly matches best; shorter or unclear lines show `[?]` rather than risk a wrong name. This works the same for live and batch transcription, chunk by chunk. Without saved voices, lines have no speaker label; run **Identify speakers** then **Rename speakers** after the session to add names.

Mistral's own speaker separation (diarization) is never used: on a single room microphone it often merges similar voices, its ids restart with every request, and it lowers the transcription quality.

Profiles are created from the Session tab's overflow menu:
- **Identify speakers...** (recommended) -- transcribes the first 60 minutes of the current recording, groups its lines by voice, and suggests a name for each group from the saved voices. Name each group after listening to it; a player who did not get a group of their own can be found in the searchable list of lines (search for a spell or a character name) and assigned line by line. Clips are cut from the recording itself, so they match the table's microphone and room. It then offers to rename the session's speakers.
- **Voice calibration...** -- each player reads a short text into the session microphone. Read-aloud clips tend to match less well than voices taken from a session.

- **Rename speakers...** -- names the lines of the current session's transcript again from the saved voices, on this computer, without transcribing again (about 40 seconds for a 2.5-hour session). Every transcription, live or batch, stores each line's text and its time in the recording in `transcript_segments.json`, which is what makes this possible. Renaming uses the whole session: lines that clearly match a saved clip give each player's voice as heard at this table, and that voice is then used to name more lines, down to 0.8 seconds. Transcripts made before this version have no line timing and must be transcribed again once.

Names are given during live transcription from the voices saved before the session; running **Rename speakers** at the end usually names more lines.

Clips stay on the local machine: they depend on the microphone and room, and they are recordings of other people's voices.

## Configuration

Settings are split across two files:

### `config.json` -- Personal settings (not synced)

| Key | Default | Description |
|-----|---------|-------------|
| `api_key` | `""` | Mistral API key |
| `audio_device` | `null` | Audio input device index |
| `sample_rate` | `16000` | Recording sample rate (Hz) |
| `channels` | `1` | Recording channels (mono) |
| `last_browser_url` | `"https://www.dndbeyond.com"` | Last visited URL in embedded browser |
| `active_campaign` | `""` | Currently active campaign name |
| `campaigns` | `{}` | Per-campaign config (Drive sync enabled, folder ID) |

### `shared_config.json` -- Shared settings (synced via Drive)

| Key | Default | Description |
|-----|---------|-------------|
| `chunk_duration_minutes` | `60` | Max chunk duration before splitting |
| `transcription_model` | `"voxtral-mini-transcribe-3-1"` | Mistral transcription model |
| `summary_model` | `"mistral-large-latest"` | Mistral summarization model |
| `language` | `"en"` | UI and AI prompt language (en/fr/de/es/it/nl/pt) |
| `diarize` | `false` | Speaker names: name transcript lines from the campaign's voice profiles (no labels when there are none) |
| `context_bias` | *(D&D terms)* | Terms to bias transcription toward |

> On first run, shared keys are automatically migrated from `config.json` to `shared_config.json`. If `shared_config.json` is missing, all settings are read from `config.json` as a fallback.

## Google Drive Sync

The app can sync the quest log, journal, and shared campaign settings across multiple players via a shared Google Drive folder.

### Setup (one-time, for the developer)

1. Go to [Google Cloud Console](https://console.cloud.google.com) and create a project
2. Enable the **Google Drive API**
3. Create **OAuth 2.0 credentials** with application type "Desktop app"
4. Paste the `client_id` and `client_secret` into `src/drive_credentials.py`
5. Add test users (< 100) or publish to production

### Usage

1. Open **Settings > Google Drive** and click "Log in" -- a browser window opens for Google login
2. Check **"Enable Google Drive sync"** -- this creates a Drive folder for the active campaign
3. Share the campaign folder ID (shown in settings, copyable) with other players
4. Other players use the "Join" option when creating a new campaign and paste the folder ID

### How it works

- **Upload**: After a local save, the file is uploaded to Drive after a 10-second debounce
- **Download**: Every 30 seconds, the app polls Drive for changes and downloads updated files
- **Conflicts**: If both local and remote changed since the last sync, a conflict resolution dialog appears with side-by-side comparison and a merged editor
- **Files synced**: `quest_log.html`, `journal.html`, `shared_config.json`
- **Status**: A status label in the bottom-right shows the current sync state (idle/syncing/conflict/error/offline)
