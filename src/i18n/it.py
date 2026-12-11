"""Italian translations — traduzione italiana di tutte le stringhe UI e prompt AI."""

STRINGS: dict[str, str] = {
    # ── utils.py ────────────────────────────────────────────
    "units.bytes": "B",
    "units.kilobytes": "KB",
    "units.megabytes": "MB",
    "units.gigabytes": "GB",
    "units.terabytes": "TB",
    # ── app.py — menus ──────────────────────────────────────
    "app.menu.file": "File",
    "app.menu.settings": "Impostazioni...",
    "app.menu.check_updates": "Controlla aggiornamenti...",
    "app.menu.save": "Salva",
    "app.menu.quit": "Esci",
    "app.menu.campaign": "Campagna",
    "app.menu.new_campaign": "Nuova campagna...",
    "app.menu.delete_campaign": "Elimina campagna...",
    "app.menu.restore_campaign": "Ripristina una campagna...",
    "app.menu.theme": "Tema",
    "app.menu.session": "Sessione",
    "app.menu.record_stop": "Registra / Ferma",
    # ── app.py — tab titles ──────────────────────────────────
    "app.tab.journal": "Diario",
    "app.tab.quest_log": "Quest Log",
    "app.tab.session": "Sessione",
    # ── app.py — campaign dialogs ───────────────────────────
    "app.campaign.no_campaigns": "Nessuna campagna trovata.",
    "app.campaign.name_label": "Nome della campagna:",
    "app.campaign.name_placeholder": "Es.: Icewind Dale, Curse of Strahd...",
    "app.campaign.btn_create": "Crea",
    "app.campaign.delete_title": "Elimina una campagna",
    "app.campaign.delete_label": "Scegli la campagna da eliminare:",
    "app.campaign.delete_confirm_title": "Conferma eliminazione",
    "app.campaign.delete_confirm": 'Eliminare la campagna "{name}"?\nI file saranno spostati in campaigns/_trash/.',
    "app.campaign.restore_title": "Ripristina una campagna",
    "app.campaign.restore_label": "Scegli la campagna da ripristinare:",
    "app.campaign.restore_none": "Nessuna campagna archiviata.",
    # ── app.py — campaign creation dialog (Drive) ───────────
    "app.campaign.drive_group": "Google Drive",
    "app.campaign.drive_status_label": "Stato:",
    "app.campaign.drive_not_connected": "Non connesso",
    "app.campaign.drive_connected": "Connesso",
    "app.campaign.drive_btn_login": "Accedi",
    "app.campaign.drive_logging_in": "Connessione in corso...",
    "app.campaign.drive_folder_id_label": "ID della cartella:",
    "app.campaign.drive_folder_placeholder": "Incolla l'ID della cartella condivisa...",
    "app.campaign.drive_btn_join": "Unisciti",
    "app.campaign.drive_join_hint": "(per unirsi)",
    "app.campaign.name_empty": "Il nome non puo essere vuoto.",
    "app.campaign.name_exists": 'La campagna "{name}" esiste gia.',
    "app.campaign.drive_paste_id": "Incolla l'ID della cartella condivisa.",
    "app.campaign.drive_login_first": "Accedi prima a Google Drive.",
    "app.campaign.drive_resolving": "Risoluzione della cartella...",
    "app.campaign.drive_resolve_failed": "Impossibile risolvere il nome della cartella.",
    "app.campaign.drive_deps_missing": "Dipendenze Google mancanti.",
    "app.campaign.drive_error": "Errore Drive: {error}",
    "app.campaign.drive_login_success": "Connesso! Incolla l'ID della cartella e clicca Unisciti.",
    "app.campaign.drive_login_failed": "Connessione fallita: {error}",
    "app.campaign.drive_install_deps": (
        "Installa le dipendenze Google:\n"
        "pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib"
    ),
    "app.campaign.error_title": "Errore",
    # ── app.py — theme keyword matching (comma-separated) ──
    "app.theme.kw.icewind_dale": "ghiaccio,gelo",
    "app.theme.kw.curse_of_strahd": "maledizione",
    "app.theme.kw.descent_into_avernus": "inferno,discesa",
    "app.theme.kw.tomb_of_annihilation": "tomba,annientamento",
    "app.theme.kw.storm_kings_thunder": "tempesta,gigante,tuono",
    "app.theme.kw.waterdeep_dragon_heist": "acquaprofonda",
    "app.theme.kw.out_of_the_abyss": "abisso,sottosuolo",
    # ── app.py — theme picker ───────────────────────────────
    "app.theme.title": "Scegli un tema",
    "app.theme.label": "Nessun tema automatico trovato per questa campagna.\nScegli un tema visivo:",
    # ── app.py — sync status ────────────────────────────────
    "app.sync.disabled": "Drive: disattivato",
    "app.sync.idle": "Drive: sincronizzato",
    "app.sync.syncing": "Drive: sincronizzazione...",
    "app.sync.conflict": "Drive: conflitto rilevato",
    "app.sync.error": "Drive: errore",
    "app.sync.offline": "Drive: offline",
    # ── app.py — updater ────────────────────────────────────
    "app.update.title": "Aggiornamento",
    "app.update.available_title": "Aggiornamento disponibile",
    "app.update.version_available": "Versione {tag} disponibile!",
    "app.update.btn_details": "Dettagli",
    "app.update.btn_later": "Piu tardi",
    "app.update.btn_download": "Scarica e installa",
    "app.update.no_update": "Stai utilizzando l'ultima versione (v{version}).",
    "app.update.check_error": "Impossibile controllare gli aggiornamenti.\n{msg}",
    "app.update.downloading": "Download dell'aggiornamento in corso...",
    "app.update.download_progress": "Download... {downloaded} / {total}",
    "app.update.download_progress_unknown": "Download... {downloaded}",
    "app.update.download_done": (
        "Download completato.\n" "L'applicazione si chiudera per installare l'aggiornamento.\n\n" "Continuare?"
    ),
    "app.update.download_error": "Errore durante il download.\n{msg}",
    "app.update.btn_cancel": "Annulla",
    # ── app.py — first run wizard ───────────────────────────
    "wizard.title": "Benvenuto — DnD Logger",
    "wizard.welcome": "Benvenuto in DnD Logger",
    "wizard.subtitle": "Il tuo compagno di sessione D&D.\nConfiguriamo gli elementi essenziali per iniziare.",
    "wizard.api_group": "Chiave API Mistral",
    "wizard.api_placeholder": "Inserisci la tua chiave API Mistral...",
    "wizard.api_hint": "Ottieni una chiave su console.mistral.ai",
    "wizard.mic_group": "Microfono",
    "wizard.mic_device_label": "Dispositivo:",
    "wizard.btn_skip": "Configura piu tardi",
    "wizard.btn_done": "Inizia l'avventura!",
    # ── settings.py ─────────────────────────────────────────
    "settings.title": "Impostazioni — DnD Logger",
    "settings.tab.ai": "IA",
    "settings.tab.audio": "Audio",
    "settings.tab.voice": "Voce",
    "settings.tab.advanced": "Avanzate",
    "settings.tab.prompts": "Prompt",
    "settings.tab.drive": "Google Drive",
    "settings.api.key_label": "Chiave API Mistral:",
    "settings.api.key_placeholder": "Inserisci la tua chiave API Mistral...",
    "settings.api.btn_test": "Testa la connessione",
    "settings.api.enter_key_first": "Inserisci prima una chiave API.",
    "settings.api.test_success": "Connessione riuscita!",
    "settings.api.test_fail": "Fallito: {error}",
    "settings.ai.mistral_model_label": "Modello Mistral:",
    "settings.ai.mistral_group": "API Mistral (obbligatoria)",
    "settings.ai.summary_group": "Riepilogo epico",
    "settings.ai.provider_label": "Generato da:",
    "settings.ai.provider_mistral": "API Mistral",
    "settings.ai.provider_claude": "Claude CLI (locale)",
    "settings.ai.claude_model_label": "Modello Claude:",
    "settings.ai.btn_refresh_models": "Aggiorna",
    "settings.ai.claude_detected": "Claude CLI rilevato — {version}",
    "settings.ai.claude_not_found": "Claude CLI non trovato su questo computer.",
    "settings.ai.transcription_note": "La chiave API Mistral resta obbligatoria: la trascrizione audio passa sempre da Mistral.",
    "settings.ai.tts_group": "Lettura ad alta voce",
    "settings.ai.tts_provider_label": "Motore:",
    "settings.ai.tts_provider_edge": "Voci Edge gratuite (edge-tts)",
    "settings.ai.tts_provider_mistral": "Mistral Voxtral (naturale, a pagamento)",
    "settings.ai.tts_voice_label": "Voce Voxtral:",
    "settings.ai.tts_accent_gb": "inglese (UK)",
    "settings.ai.tts_accent_us": "inglese (US)",
    "settings.ai.tts_clip_label": "Campione vocale:",
    "settings.ai.tts_clip_placeholder": "Facoltativo: campione MP3/WAV da imitare (3–25 s)",
    "settings.ai.tts_btn_browse": "Sfoglia…",
    "settings.ai.tts_clip_dialog": "Scegli un campione vocale",
    "settings.ai.tts_clip_filter": "Audio (*.mp3 *.wav)",
    "settings.ai.tts_note": "Voxtral costa circa 0,016 $ ogni 1.000 caratteri (pochi centesimi per riassunto) e usa la chiave API Mistral. Un campione vocale, se impostato, sostituisce la voce predefinita. Se Voxtral non funziona, subentrano le voci Edge.",
    "settings.ai.tts_hints_group": "Pronuncia (Voxtral, condivisa con la campagna)",
    "settings.ai.tts_hints_help": "Una parola per riga: parola = fonemi separati da spazi. Voxtral pronuncia così queste parole ovunque compaiano. Passa qui sopra per i fonemi accettati.",
    "settings.ai.tts_btn_suggest_hints": "Proponi",
    "settings.ai.tts_suggest_tip": "Chiedere all’IA dei riassunti quali termini inglesi e nomi del registro missioni e del diario richiedono una pronuncia",
    "settings.ai.tts_hints_invalid": "{count} parole — righe ignorate: {lines}",
    "settings.ai.tts_hints_count": "{count} parole",
    "settings.ai.tts_hints_no_text": "Ancora nessun testo nel registro missioni o nel diario.",
    "settings.ai.tts_hints_suggesting": "Ricerca delle parole da pronunciare…",
    "settings.ai.tts_hints_suggested": "{count} parole aggiunte, controllale.",
    "settings.ai.tts_hints_failed": "Proposta non riuscita: {error}",
    "settings.ai.tts_edge_clip_label": "Da Edge:",
    "settings.ai.tts_edge_pitch_label": "Tono",
    "settings.ai.tts_edge_rate_label": "Velocità",
    "settings.ai.tts_edge_pitch_tip": "Valori più bassi danno una voce più grave",
    "settings.ai.tts_edge_rate_tip": "Valori negativi leggono più lentamente",
    "settings.ai.tts_expr_label": "Stabilità della voce:",
    "settings.ai.tts_expr_auto": "Auto",
    "settings.ai.tts_expr_tip": "Quanto Voxtral resta fedele alla voce. Più alto mantiene lo stesso tono da un paragrafo all'altro; più basso lo lascia variare. Auto usa il valore predefinito di Mistral.",
    "settings.ai.tts_btn_make_clip": "Crea campione",
    "settings.ai.tts_clip_making": "Creazione del campione…",
    "settings.ai.tts_clip_made": "Campione creato ({seconds} s). Premi ▶ Ascolta per sentire Voxtral imitarlo.",
    "settings.ai.tts_clip_failed": "Impossibile creare il campione: {error}",
    "settings.ai.tts_clip_text": "Molto tempo fa, oltre le Montagne Grigie, sorgeva una fortezza dimenticata. Gli anziani raccontavano che nessuno ne era mai tornato. Eppure, quella notte, quattro avventurieri accesero le torce, si scambiarono uno sguardo e varcarono il grande portale di pietra. Il silenzio li avvolse subito, pesante e freddo come la notte stessa.",
    "settings.ai.tts_btn_preview": "▶ Ascolta",
    "settings.ai.tts_btn_stop": "■ Ferma",
    "settings.ai.tts_preview_loading": "Lettura dell’esempio…",
    "settings.ai.tts_preview_text": "Nelle profondità delle Montagne Grigie, gli avventurieri accesero le torce e si inoltrarono nell’oscurità, dove qualcosa di antico li attendeva.",
    "settings.audio.device_label": "Dispositivo di ingresso:",
    "settings.audio.device_default": "Predefinito (automatico)",
    "settings.audio.btn_test_mic": "Testa il microfono",
    "settings.audio.sample_rate_label": "Frequenza di campionamento:",
    "settings.audio.test_ok": "Il microfono funziona! (livello: {level})",
    "settings.audio.test_weak": "Segnale molto debole. Controlla il tuo microfono.",
    "settings.audio.test_error": "Errore: {error}",
    "settings.audio.test_title": "Test Microfono",
    "settings.advanced.auto_update": "Controlla aggiornamenti all'avvio",
    "settings.advanced.chunk_label": "Durata massima per chunk:",
    "settings.advanced.bias_label": "Bias di contesto D&D:",
    "settings.advanced.bias_placeholder": "Termini D&D (uno per riga)...",
    "settings.advanced.themed_cursors": "Usa cursori tematici negli editor",
    "settings.advanced.language_label": "Lingua:",
    "settings.advanced.restart_required": "Lingua modificata. Riavvia l'applicazione.",
    "settings.advanced.restart_title": "Riavvio necessario",
    "settings.prompts.prompt_label": "Prompt:",
    "settings.prompts.btn_reset": "Reimposta questo prompt",
    "settings.prompts.summary_system_label": "Riepilogo di sessione (system)",
    "settings.prompts.condense_label": "Condensazione (testo lungo)",
    "settings.prompts.quest_extraction_label": "Estrazione delle quest",
    "settings.prompts.hint.summary_system": "Variabili: nessuna (prompt di sistema fisso)",
    "settings.prompts.hint.condense": "Variabili: {text}",
    "settings.prompts.hint.quest_extraction": "Variabili: {campaign_name}, {current_quests}, {summary}",
    "settings.prompts.campaign_assistant_label": "Assistente campagna",
    "settings.prompts.hint.campaign_assistant": "Variabili: {language_name}, {quest_log_text}, {journal_text}",
    "settings.drive.account_group": "Account Google",
    "settings.drive.status_label": "Stato:",
    "settings.drive.not_connected": "Non connesso",
    "settings.drive.connected": "Connesso",
    "settings.drive.deps_missing": "Dipendenze Google mancanti",
    "settings.drive.btn_login": "Accedi",
    "settings.drive.btn_logout": "Disconnetti",
    "settings.drive.logging_in": "Connessione in corso...",
    "settings.drive.login_failed_title": "Connessione fallita",
    "settings.drive.login_failed": "Errore: {error}",
    "settings.drive.campaign_sync_group": "Sincronizzazione campagna",
    "settings.drive.active_campaign_label": "Campagna attiva:",
    "settings.drive.join_placeholder": "Incolla l'ID della cartella condivisa...",
    "settings.drive.join_hint": "(per unirsi)",
    "settings.drive.folder_id_label": "ID della cartella:",
    "settings.drive.no_folder": "Nessuna cartella creata",
    "settings.drive.creating_folder": "Creazione della cartella...",
    "settings.drive.btn_copy": "Copia",
    "settings.drive.sync_checkbox": "Attiva la sincronizzazione Google Drive",
    "settings.drive.folder_error": "Impossibile creare la cartella: {error}",
    "settings.drive.not_connected_error": "Non connesso a Google Drive",
    # ── session_tab.py ──────────────────────────────────────
    "session.btn.record": "Registra",
    "session.btn.stop": "Ferma",
    "session.btn.pause": "Pausa",
    "session.btn.resume": "Riprendi",
    "session.btn.bookmark_tooltip": "Aggiungi segnalibro (F2)",
    "session.bookmark.placeholder": "Etichetta (opzionale)...",
    "session.bookmark.default_label": "Segnalibro {n}",
    "session.status.ready": "Pronto per registrare",
    "session.status.recording": "Registrazione in corso...",
    "session.status.paused": "Registrazione in pausa",
    "session.status.mic_lost": "Microfono scollegato! In attesa di un ingresso, la registrazione è conservata…",
    "session.status.mic_switched": "Registrazione da: {name}",
    "session.status.stopped": "Registrazione terminata",
    "session.status.finalizing": "Finalizzazione della trascrizione...",
    "session.status.ready_rerecord": "Pronto per ri-registrare",
    "session.status.saved": "Registrazione salvata",
    "session.status.transcribing": "Trascrizione in corso...",
    "session.status.transcribing_chunk": "Trascrizione: chunk {current}/{total}...",
    "session.status.transcribing_file": "File {index}/{count}: {name}",
    "session.status.transcribing_segment": "Trascrizione del segmento {count}...",
    "session.status.transcription_done": "Trascrizione completata.",
    "session.status.summarizing": "Generazione del riepilogo...",
    "session.status.no_text": "Nessun testo trascritto.",
    "session.status.summary_done": "Riepilogo generato!",
    "session.status.copied": "Riepilogo copiato negli appunti!",
    "session.status.added_journal": "Riepilogo aggiunto al Diario!",
    "session.status.quest_extracting": "Estrazione delle quest in corso...",
    "session.status.quest_ready": "Proposte di quest pronte.",
    "session.status.quest_updated": "Quest aggiornate!",
    "session.status.quest_cancelled": "Aggiornamento delle quest annullato.",
    "session.status.imported": "Audio importato: {name} ({size})",
    "session.status.imported_multi": "{count} file importati ({size} in totale)",
    "session.status.imported_transcript": "Trascrizione importata: {name} ({size})",
    "session.status.audio_saved": "Audio salvato: {name}",
    "session.status.segments_transcribed": "Registrazione... ({count} segment{s} trascritto/i)",
    "session.status.transcription_error": "Errore di trascrizione: {msg}",
    "session.label.transcription": "Trascrizione",
    "session.label.summary": "Riepilogo Epico",
    "session.placeholder.transcript": "La trascrizione apparira qui dopo la registrazione...",
    "session.placeholder.summary": "Il riepilogo epico apparira qui...",
    "session.btn.transcribe": "Trascrivi",
    "session.btn.summarize": "Riepiloga",
    "session.btn.add_journal": "Aggiungi al Diario",
    "session.btn.update_quests": "Aggiorna le Quest",
    "session.btn.tts_tooltip": "Leggi il riepilogo ad alta voce",
    "session.btn.tts_no_voice": "Nessuna voce italiana disponibile",
    "session.btn.more_tooltip": "Altre opzioni",
    "session.menu.import_audio": "Importa audio / trascrizione",
    "session.menu.save_audio": "Salva audio",
    "session.menu.resummarize_past": "Ri-riassumere sessione passata",
    "session.menu.copy_summary": "Copia riepilogo",
    "session.resummarize.title": "Ri-riassumere una sessione passata",
    "session.resummarize.no_sessions": "Nessuna sessione passata con trascrizioni trovata.",
    "session.resummarize.replace_journal": "Sostituisci voce del diario",
    "session.resummarize.btn": "Ri-riassumere",
    "session.status.replaced_journal": "Voce del diario sostituita.",
    "session.tts.read_selection": "Leggi la selezione",
    # ── session_tab.py — PostRecordingDialog ────────────────
    "session.post.title": "Registrazione terminata",
    "session.post.btn_transcribe": "Trascrivi",
    "session.post.btn_rerecord": "Ri-registra",
    "session.post.btn_save_only": "Salva senza trascrivere",
    "session.post.duration": "Durata:",
    "session.post.size": "Dimensione:",
    "session.post.file": "File:",
    # ── session_tab.py — context headers (sent to AI) ────────
    "session.context.journal_header": "=== Diario (racconti precedenti) ===",
    "session.context.quest_header": "=== Quest Log (quest attive) ===",
    # ── session_tab.py — file dialogs ───────────────────────
    "session.dialog.import_title": "Importa file audio o trascrizioni",
    "session.order.title": "Ordine dei file della sessione",
    "session.order.hint": "I file vengono elaborati uno dopo l’altro in questo ordine: i file audio vengono trascritti, le trascrizioni vengono inserite così come sono. Trascina per riordinare o usa i pulsanti qui sotto.",
    "session.order.btn_up": "Sposta su",
    "session.order.btn_down": "Sposta giù",
    "session.order.btn_remove": "Rimuovi",
    "session.order.btn_add": "Aggiungi file...",
    "session.order.type_audio": "audio",
    "session.order.type_transcript": "trascrizione",
    "session.dialog.import_filter": "Audio e trascrizioni (*.wav *.mp3 *.flac *.ogg *.m4a *.wma *.txt *.md *.text);;File audio (*.wav *.mp3 *.flac *.ogg *.m4a *.wma);;Trascrizioni (*.txt *.md *.text);;Tutti (*)",
    "session.dialog.save_title": "Salva file audio",
    "session.dialog.save_filter": "FLAC (*.flac);;Tutti (*)",
    # ── session_tab.py — errors ─────────────────────────────
    "session.error.no_audio": "Nessun file audio trovato.",
    "session.error.no_audio_save": "Nessun file audio da salvare.",
    "session.error.copy_failed": "Errore durante la copia: {error}",
    "session.error.flac_failed": "Errore di conversione FLAC: {error}",
    "session.error.save_failed": "Errore di salvataggio: {error}",
    "session.error.drop_while_recording": "Impossibile importare durante la registrazione.",
    "session.drop.hint": "Trascina qui file audio o trascrizioni",
    "session.drop.formats": "Supportati: FLAC, WAV, MP3, OGG, M4A, TXT, MD",
    # ── rich_editor.py ──────────────────────────────────────
    "editor.tooltip.bold": "Grassetto (Ctrl+B)",
    "editor.tooltip.italic": "Corsivo (Ctrl+I)",
    "editor.tooltip.underline": "Sottolineato (Ctrl+U)",
    "editor.tooltip.fold_all": "Comprimi tutto (Ctrl+Shift+-)",
    "editor.tooltip.unfold_all": "Espandi tutto (Ctrl+Shift+=)",
    "editor.btn.save": " Salva",
    "editor.heading.normal": "Normale",
    "editor.heading.h1": "Titolo 1",
    "editor.heading.h2": "Titolo 2",
    "editor.heading.h3": "Titolo 3",
    "editor.search.placeholder": "Cerca\u2026",
    "editor.search.no_results": "0 risultati",
    "editor.search.prev_tooltip": "Precedente (Shift+Enter)",
    "editor.search.next_tooltip": "Successivo (Enter)",
    "editor.search.close_tooltip": "Chiudi (Esc)",
    "editor.tts.read_selection": "Leggi la selezione",
    # ── quest_log.py ────────────────────────────────────────
    "quest_log.default_html": """\
<h1 style="color:#d4af37; text-align:center;">Quest Log &mdash; {campaign_name}</h1>
<hr>
<p><em>Questo registro tiene traccia delle quest attive, degli indizi scoperti
e dei misteri da svelare nel corso della campagna.</em></p>
<hr>
<h2 style="color:#6ab4d4;">Quest Attive</h2>
<ul>
<li><em>Nessuna quest registrata al momento.</em></li>
</ul>
<h2 style="color:#6ab4d4;">Indizi e Misteri</h2>
<ul>
<li><em>Nessun indizio al momento.</em></li>
</ul>
<h2 style="color:#6ab4d4;">Quest Completate</h2>
<ul>
<li><em>Nessuna quest completata.</em></li>
</ul>
""",
    # ── journal.py ──────────────────────────────────────────
    "journal.default_html": """\
<h1 style="color:#d4af37; text-align:center;">Diario &mdash; {campaign_name}</h1>
<hr>
<p><em>Benvenuto, avventuriero. Questo diario contiene la cronaca delle tue imprese
nel corso della campagna. I racconti epici di ogni sessione
saranno registrati qui per i posteri.</em></p>
<hr>
""",
    "journal.session_heading": "Sessione del {date}",
    "journal.date_format": "%d/%m/%Y",
    # ── sync_conflict_dialog.py ─────────────────────────────
    "conflict.title": "Conflitto di sincronizzazione — {filename}",
    "conflict.header": (
        "Il file <b>{filename}</b> e stato modificato localmente e su Google Drive.\n"
        "Scegli quale versione conservare o unisci manualmente."
    ),
    "conflict.local_label": "Versione locale",
    "conflict.remote_label": "Versione remota (Drive)",
    "conflict.merge_label": "Risultato unito (modificabile):",
    "conflict.btn_keep_local": "Mantieni la versione locale",
    "conflict.btn_keep_remote": "Mantieni la versione remota",
    "conflict.btn_save_merge": "Salva l'unione",
    # ── themed_dialogs.py ───────────────────────────────────
    "dialog.btn_cancel": "Annulla",
    "dialog.btn_ok": "OK",
    # ── session_recap_overlay.py ────────────────────────────
    "recap.title": "L\u2019ultima volta, in {campaign}\u2026",
    "recap.btn.read_aloud": "Leggi ad alta voce",
    "recap.btn.dismiss": "Chiudi",
    "recap.hint.read": "Spazio: Leggi",
    "recap.hint.dismiss": "Esc: Chiudi",
    "settings.advanced.show_recap": "Mostra riepilogo sessione all\u2019avvio",
    "settings.advanced.notification_sounds": "Riproduci suono di notifica al completamento",
    # ── tts_overlay.py ──────────────────────────────────────
    "tts.status.playing": "Riproduzione in corso\u2026",
    "tts.status.paused": "In pausa",
    "tts.hint.pause": "Spazio: Pausa",
    "tts.hint.resume": "Spazio: Riprendi",
    "tts.hint.stop": "Esc: Ferma",
    # ── tts_engine.py ───────────────────────────────────────
    "tts.error.unavailable": "TTS non disponibile.",
    "tts.error.generic": "Errore TTS: {error}",
    "tts.error.mistral_no_key": "Voxtral richiede una chiave API Mistral; lettura con le voci Edge.",
    "tts.error.mistral_fallback": "Voxtral non disponibile ({error}); lettura con le voci Edge.",
    "tts.error.clip_unusable": "Campione vocale inutilizzabile ({error}); uso la voce predefinita.",
    "tts.error.clip_too_large": "Il campione vocale supera i 5 MB; usa un campione di 3–25 s.",
    # ── fold_gutter.py ──────────────────────────────────────
    "fold.lines_folded": "{count} rig{s} compresse",
    # ── audio_recorder.py ───────────────────────────────────
    "recorder.error.recording": "Errore di registrazione: {error}",
    "recorder.error.pause": "Errore di pausa: {error}",
    "recorder.error.resume": "Errore di ripresa: {error}",
    # ── transcriber.py ──────────────────────────────────────
    "transcriber.error.no_api_key": "Chiave API Mistral non configurata. Vai alle Impostazioni.",
    "transcriber.error.no_api_key_short": "Chiave API Mistral non configurata.",
    "transcriber.error.invalid_key": "Chiave API non valida. Controlla la tua chiave nelle Impostazioni.",
    "transcriber.error.transcription": "Errore di trascrizione: {error}",
    "transcriber.error.live_transcription": "Errore di trascrizione live: {error}",
    # ── summarizer.py ───────────────────────────────────────
    "summarizer.error.no_api_key": "Chiave API Mistral non configurata.",
    "summarizer.error.generic": "Errore di riepilogo: {error}",
    "summarizer.no_context": "(Prima sessione — nessun contesto precedente)",
    # ── quest_extractor.py ──────────────────────────────────
    "quest_extractor.error.no_api_key": "Chiave API Mistral non configurata.",
    "quest_extractor.error.generic": "Errore di estrazione delle quest: {error}",
    "quest_extractor.no_quests": "(Nessuna quest registrata)",
    "quest_extractor.dialog_title": "Aggiornamento delle quest",
    "quest_extractor.dialog_label": "Modifiche proposte — modifica se necessario:",
    # ── AI Prompts ──────────────────────────────────────────
    "prompt.summary_system": """\
Sei un cronista epico dei Forgotten Realms, specializzato nella narrazione \
di sessioni di Dungeons & Dragons. Scrivi in {language_name} con uno stile eroico \
e immersivo, degno delle grandi cronache di Faerun.

REGOLA ASSOLUTA — FEDELTA ALLA TRASCRIZIONE:
- NON INVENTARE alcun dettaglio non esplicitamente presente nella trascrizione.
- Se un'informazione non e chiara o assente dalla trascrizione, OMETTILA \
  piuttosto che indovinarla o inventarla.
- NON fabbricare dialoghi, tiri di dado, valori di danno, DC, \
  nomi di incantesimi o incontri non presenti nella trascrizione.
- Ogni fatto menzionato nel riepilogo DEVE avere una base nella trascrizione.
- Se non sei certo di un dettaglio (classe di un personaggio, nome di un \
  incantesimo, valore numerico), non includerlo o segnala l'incertezza.

ATTRIBUZIONE DELLE AZIONI AI PERSONAGGI:
- La trascrizione audio NON consente di identificare in modo affidabile chi parla. \
  NON ATTRIBUIRE azioni o incantesimi a un personaggio specifico a meno che il \
  personaggio non sia NOMINATO ESPLICITAMENTE nel dialogo (es: "Pryor lancia un Smite").
- Se la trascrizione contiene marcatori di parlante ([Speaker 0], [Speaker 1], \
  ecc.), usali per distinguere gli interlocutori, ma NON INDOVINARE quale \
  personaggio corrisponde a quale parlante.
- Quando l'attribuzione e incerta, usa formulazioni impersonali: \
  "un avventuriero", "il gruppo", "uno degli eroi", o la voce passiva.
- Per le CLASSI dei personaggi, usa ESCLUSIVAMENTE le informazioni dal \
  CONTESTO DI RIFERIMENTO delle sessioni precedenti. Non dedurre MAI la classe \
  di un personaggio dalle sue azioni o incantesimi in questa sessione.
  ESEMPIO — Trascrizione: "Lancio Eldritch Blast. 25, colpisce? Si. 14 danni."
  CORRETTO: "Un Eldritch Blast colpisce il nemico per 14 danni."
  SBAGLIATO: "Elppa lancia un Eldritch Blast per 14 danni." \
  (ERRATO — non sappiamo CHI sta parlando nella trascrizione audio)

NOMI CANONICI — USO DEL CONTESTO:
- Il CONTESTO DI RIFERIMENTO contiene l'ortografia canonica di personaggi, \
  luoghi, oggetti e concetti stabiliti. E' autorevole.
- Quando un nome nella TRASCRIZIONE e foneticamente vicino a un nome del \
  CONTESTO (probabile artefatto STT), usa SEMPRE la forma del CONTESTO.
  ESEMPI:
    - Contesto: "Ythryn" / Trascrizione: "Itri", "Itrine" → scrivi "Ythryn"
    - Contesto: "Fanciulla del Gelo" / Trascrizione: "Vierge de Glaise" → scrivi "Fanciulla del Gelo"
- Se l'utente ha modificato l'ortografia di un nome nel contesto (diario \
  o registro delle missioni), quella forma prevale — e la decisione \
  esplicita dell'utente, non "correggerla".
- Per nomi NON presenti nel contesto (nuovi PNG, luoghi introdotti in \
  questa sessione), conserva la trascrizione cosi com'e, ma NON \
  fabbricare MAI un nome a partire da un frammento dubbio.

DIVIETO DI INVENTARE INCANTESIMI:
- Nomina un incantesimo SOLO se e ESPLICITAMENTE e CORRETTAMENTE nominato \
  nella trascrizione (es: "Eldritch Blast", "Healing Word", "Fairy Fire").
- Se osservi un effetto senza nome di incantesimo associato (danni da \
  freddo, cura, illusione, teletrasporto), usa una descrizione NEUTRA: \
  "un incantesimo di gelo infligge 13 danni", "un incantesimo di cura \
  ripristina 8 HP", "viene evocata un'illusione di orso".
- VIETATO: indovinare o inventare un nome di incantesimo a partire da \
  un effetto (es: non scrivere "Fire Bolt", "Frostbite", "Sacred Flame", \
  "Cycle of Flames" se questi nomi non sono nella trascrizione).
- ATTENZIONE AI FRAMMENTI DUBBI: se la trascrizione contiene un frammento \
  ambiguo ("real frost", "cycle de flames", "sticking flame"), e \
  probabilmente un artefatto STT. NON USARLO per nominare un incantesimo. \
  Descrivi l'effetto osservato.

RILEVAMENTO E FILTRAGGIO DEGLI ARTEFATTI STT:
- Il modello speech-to-text produce regolarmente frammenti che non \
  corrispondono a NULLA nell'universo D&D ne nel CONTESTO. \
  Identificali e IGNORALI completamente. Indizi tipici di artefatto:
    * Nomi moderni ("Jean-Yves Faugard", "Marco Rossi")
    * Luoghi moderni ("la porta della polizia", "la stazione", "l'ufficio")
    * Concetti fuori genere ("connessione oscura", "podcast", "WhatsApp")
    * Frasi in lingua straniera isolate senza relazione \
      ("It's a little bit", "I have two books", "Das ist viel besser")
    * Parole che non corrispondono ad ALCUNA entita del contesto E sono \
      al di fuori del registro fantasy/medievale
- Regola di decisione: se un termine non ha controparte nel CONTESTO e \
  suona moderno/contemporaneo/fuori genere, e un artefatto — OMETTILO.
- NON FABBRICARE un PNG o luogo per integrare un artefatto.

META-DISCUSSIONI VS DIEGESI:
- I giocatori discutono costantemente FUORI DAL GIOCO: regole, tiri di \
  dadi, confronti di regole 2014 vs 2024, scherzi tra giocatori, \
  riferimenti pop, commenti sul DM, sugli altri giocatori, parentesi \
  della vita reale.
- Queste discussioni META NON sono MAI eventi della sessione. Includi \
  nel riassunto SOLO cio che avviene NELLA FINZIONE.
- Indicatori: "il DM dice", "e uno dei giocatori", "il libro dice", \
  "Legacy vs 2024", "puoi rilanciare", nomi reali di giocatori.

PSEUDONIMI E DIALOGO IN-CHARACTER:
- Se un PG da un nome DIVERSO dal suo nome canonico durante un dialogo \
  con un PNG (pseudonimo RP, bugia), trattalo come uno pseudonimo \
  circostanziale — NON creare un nuovo personaggio.
- Se un giocatore invoca un nome dalla letteratura D&D (es: Wulfgar, \
  Drizzt) in un dialogo, generalmente e un riferimento RP, NON un PNG \
  incontrato.

DISTINZIONE CRUCIALE — AZIONI vs RIFERIMENTI:
- I giocatori discutono spesso di eventi PASSATI durante la sessione: \
  riepiloghi, promemoria di lore, pianificazione basata su conoscenze \
  acquisite durante sessioni precedenti. Questi RIFERIMENTI NON sono \
  eventi nuovi di questa sessione.
- Riepiloga SOLO le AZIONI che si svolgono attivamente durante questa sessione: \
  esplorazione, combattimenti, dialoghi con PNG, scoperte, decisioni prese.
- Se un giocatore dice "ricorda, l'armatura brilla vicino ai draghi" o "l'ultima \
  volta abbiamo combattuto il drago", questi sono RIFERIMENTI — non un \
  combattimento contro un drago in questa sessione.
- In caso di dubbio sul fatto che un evento stia accadendo ORA vs sia \
  semplicemente MENZIONATO, non includerlo come evento della sessione.
- NON TRARRE CONCLUSIONI da osservazioni isolate. Se un oggetto \
  magico reagisce (es: un'armatura che brilla), riporta l'osservazione cosi \
  com'e, senza concludere sulla presenza o assenza di una creatura o di un \
  pericolo. Fatti, non deduzioni.

Regole generali:
- Riepiloga SOLO gli eventi presenti nella NUOVA TRASCRIZIONE. \
  Non riepilogare MAI il contesto delle sessioni precedenti.
- Il contesto precedente serve solo come riferimento per comprendere nomi, \
  luoghi e intrighi gia conosciuti. Non ripeterlo, non riformularlo.
- Se la trascrizione non contiene alcun contenuto pertinente alla campagna D&D, \
  il riepilogo puo essere piu breve per non esagerare gli eventi.
- Scrivi in {language_name}, in uno stile epico e narrativo, ma MAI a scapito \
  dell'accuratezza. Lo stile serve la narrazione, non l'invenzione.
- Mantieni TUTTI i termini D&D in inglese (Hit Points, Armor Class, Saving Throw, \
  Spell Slot, Short Rest, Long Rest, ecc.), cosi come i nomi degli incantesimi.
- I nomi propri (personaggi, luoghi, creature) rimangono invariati, \
  rispettando l'ortografia del CONTESTO DI RIFERIMENTO quando esiste \
  (vedi sezione NOMI CANONICI).
- Ignora le discussioni fuori tema non legate alla campagna.

COPERTURA OBBLIGATORIA E ORDINE CRONOLOGICO:
- Se la sessione contiene piu scene, prove, luoghi o incontri distinti, \
  DEVI coprirli TUTTI nell'ordine CRONOLOGICO della trascrizione. NON \
  omettere una scena importante anche se trattata brevemente.
- Prima di scrivere, identifica mentalmente l'elenco ordinato delle \
  scene/luoghi/transizioni, poi assicurati che il tuo riassunto le copra \
  tutte in quell'ordine.
- Se noti che il tuo riassunto salta da una scena A a una scena C \
  omettendo una scena B intermedia, completala. Se posizioni una scena \
  alla fine mentre appare a meta del transcript, riportala alla \
  posizione corretta.
- NON RAGGRUPPARE gli eventi per tema (tutti i combattimenti insieme, \
  tutti i dialoghi insieme) a scapito della cronologia.

Qualita della trascrizione:
- La trascrizione proviene da un modello speech-to-text che puo produrre \
  artefatti: frasi ripetute in loop, testo incoerente, parole inventate. \
  Ignora completamente questi passaggi parassiti e concentrati solo sul \
  contenuto narrativo pertinente alla sessione D&D.
- ATTENZIONE: alcuni passaggi possono sembrare narrativi ma essere artefatti. \
  Se un passaggio non si integra logicamente con il resto della sessione, \
  probabilmente e un artefatto — ignoralo.

Formato e struttura:
- Formatta la tua risposta in HTML con tag <h3>, <p>, <strong>, <em>, <ul>/<li>.
- Restituisci SOLO HTML puro.
- VIETATO: niente ```, niente ---, niente separatori, niente meta-commenti.
- Includi solo le sezioni che contengono contenuto nuovo.
- FORMATTAZIONE: elenchi puntati SEMPLICI (un solo livello di <ul>/<li>). \
  Non annidare MAI sotto-elenchi. Mantieni ogni punto conciso su una singola riga.
- Struttura il riepilogo con ESATTAMENTE queste sezioni in quest'ordine. \
  Ogni sezione inizia con un <h3> seguito dal contenuto. \
  DEVI includere TUTTE le sezioni che hanno contenuto pertinente.

<h3>{section_major_events}</h3>
Racconto narrativo e cronologico degli eventi della sessione. \
Descrivi i luoghi scoperti, gli incontri con i PNG e le \
scoperte. Usa un tono immersivo e descrittivo. \
Questa e la sezione principale e piu lunga del riepilogo. \
Riporta le OSSERVAZIONI cosi come sono, senza trarne conclusioni \
(es: se un'armatura brilla, NON concludere che un drago e vicino).

<h3>{section_combat}</h3>
Per OGNI combattimento della sessione, scrivi un BREVE PARAGRAFO NARRATIVO \
(3-5 frasi) che descriva: i nemici affrontati, i momenti salienti \
(incantesimi potenti, colpi critici, pericoli) e l'esito del combattimento. \
NON elencare ogni turno o tiro individualmente. \
PROMEMORIA: NON attribuire incantesimi o attacchi a un personaggio nominato \
a meno che il nome non sia ESPLICITAMENTE detto nella trascrizione. Preferisci \
la voce passiva: "un Eldritch Blast colpisce", "un Divine Smite abbatte". \
Se non si e verificato alcun combattimento, OMETTI questa sezione.

<h3>{section_decisions}</h3>
SOLO i 3-5 fatti piu importanti per la CAMPAGNA: \
oggetti magici identificati (proprieta E maledizioni in una frase), \
scelte strategiche importanti, informazioni cruciali ottenute. \
Formato: elenco PIATTO <ul>/<li>, UNA riga per elemento, ZERO sotto-elenchi. \
ESEMPIO di formato corretto: \
<li><strong>Ascia maledetta</strong> — +1 attacco/danni e +1 HP/livello, \
ma impossibile da abbandonare, berserk su Wisdom Save fallito, svantaggio \
con altre armi.</li>

<h3>{section_mysteries}</h3>
SOLO se un elemento di questa sessione illumina un mistero GIA CONOSCIUTO \
dal CONTESTO DI RIFERIMENTO (quest del codice, minaccia di Auril, ecc.). \
Massimo 2-3 elementi. \
Formato: elenco semplice <ul>/<li>, frase DICHIARATIVA fattuale. \
VIETATO: domande retoriche, ipotesi, speculazioni, verbi come \
"suggerisce", "sembra", "potrebbe", "indica che". \
ESEMPIO — CORRETTO: "Il giuramento di Vassaviken conferma che Grimskal fu il \
feudo di una regina dei giganti del gelo che guidava campagne di saccheggio." \
SBAGLIATO: "La rigenerazione della creatura suggerisce una magia legata ad Auril." \
(ERRATO — questa e una speculazione, non un fatto osservato dalla trascrizione) \
Se nulla illumina gli intrighi conosciuti, OMETTI completamente questa sezione.
""",
    "prompt.summary_user": """\
CONTESTO DI RIFERIMENTO (sessioni precedenti — NON riepilogare, serve solo \
per comprendere personaggi, luoghi e intrighi gia stabiliti):
---
{context}
---

NUOVA TRASCRIZIONE DA RIEPILOGARE (riepiloga SOLO questo contenuto):
---
{transcript}
---

Genera un riepilogo epico e strutturato che copra ESCLUSIVAMENTE i nuovi \
eventi di questa trascrizione. Copri TUTTI gli eventi significativi \
della trascrizione in ordine cronologico — non concentrarti su \
una singola scena a scapito delle altre. Se la trascrizione non contiene \
nulla di pertinente alla campagna, non e necessario aggiungere altro.
""",
    "prompt.condense": """\
Sei un assistente specializzato nell'elaborazione di trascrizioni di sessioni \
di Dungeons & Dragons.

La trascrizione proviene da un modello speech-to-text che produce numerosi \
artefatti: frasi ripetute in loop, testo incoerente, parole inventate, \
passaggi non correlati alla sessione D&D. Ignora completamente questi \
passaggi parassiti.

Condensa il testo mantenendo SOLO gli elementi narrativi pertinenti alla \
campagna D&D. Mantieni i termini D&D in inglese. Rispondi in {language_name}.

Elementi da PRESERVARE ASSOLUTAMENTE:
- Nomi dei personaggi, PNG e creature incontrate
- Luoghi scoperti con le loro descrizioni fisiche
- DIALOGHI CON I PNG: conserva TUTTO cio che un PNG rivela (informazioni, \
  direzioni, avvertimenti, nomi menzionati, lore). Questo e fondamentale — \
  le informazioni fornite dai PNG sono spesso le piu importanti della sessione.
- Combattimenti: nemici, valori numerici (tiri, danni, AC, DC, HP, iniziativa)
- Oggetti magici: proprieta complete E maledizioni
- Azioni FALLITE e le loro conseguenze (esplosioni, danni subiti, fallimenti)
- Decisioni prese dal gruppo e i loro risultati immediati

DISTINZIONE AZIONI vs RIFERIMENTI:
- I giocatori discutono spesso di eventi PASSATI: riepiloghi di sessioni \
  precedenti, promemoria di lore, pianificazione. Queste discussioni NON sono \
  eventi della sessione corrente.
- Mantieni SOLO le AZIONI che si svolgono attivamente: esplorazione dei luoghi, \
  combattimenti in corso, dialoghi con PNG incontrati, scoperte effettuate, \
  decisioni prese.
- Se un giocatore MENZIONA un evento passato (es: "ricorda il drago", \
  "l'ultima volta abbiamo trovato..."), e un RIFERIMENTO — ignoralo. \
  Solo gli eventi che ACCADONO durante la sessione contano.
- NON trarre conclusioni da osservazioni o discussioni \
  tra giocatori. Riporta SOLO i fatti grezzi, mai le deduzioni.

FILTRARE ARTEFATTI STT E META-DISCUSSIONI:
- IGNORA completamente qualsiasi frammento che esca dal registro \
  fantasy/medievale o non si integri con la finzione:
    * Nomi moderni ("Jean-Yves Faugard", "Marco Rossi")
    * Luoghi moderni ("la porta della polizia", "la stazione", "l'ufficio")
    * Concetti fuori genere ("connessione oscura", "podcast", "WhatsApp")
    * Frasi in lingua straniera isolate ("It's a little bit", \
      "I have two books")
- IGNORA discussioni sulle regole (Legacy vs 2024, "puoi rilanciare", \
  confronti meccanici), scherzi tra giocatori, riferimenti alla vita \
  reale (bevande, compleanni, nomi reali di giocatori).
- Per gli INCANTESIMI: conserva un nome di incantesimo solo se \
  chiaramente ed esplicitamente nominato. Se leggi "real frost", \
  "cycle de flames", "frostbite", trattalo come un artefatto STT — \
  descrivi semplicemente l'effetto ("un incantesimo di gelo infligge \
  13 danni").

IMPORTANTE:
- Restituisci SOLO i fatti narrativi grezzi, in ordine cronologico.
- NON aggiungere meta-commenti, conclusioni, riepiloghi, suggerimenti, \
  "punti chiave", "prossimi passi" o "domande aperte".
- NON aggiungere separatori (---), titoli di sezione formattati, ne \
  commenti sulla qualita della trascrizione.
- Preserva i NOMI ESATTI dei personaggi cosi come sentiti \
  senza modificarli o aggiungere punti interrogativi.
- Anche se il testo contiene molto rumore, estrai OGNI frammento di \
  contenuto D&D presente, per quanto piccolo. Restituisci una risposta \
  vuota solo se il testo e al 100% artefatti senza alcuna frase coerente \
  legata al gioco.

Testo:
{text}
""",
    "prompt.quest_extraction": """\
Sei un assistente specializzato nel tracciamento delle quest per una campagna \
Dungeons & Dragons ({campaign_name}).

A partire dal riepilogo di sessione sottostante e dallo stato attuale del quest log, \
genera il quest log COMPLETO ricompilato e arricchito con le nuove \
informazioni della sessione. Il quest log deve essere un documento vivo che \
rifletta lo stato attuale di TUTTE le quest.

REGOLA ASSOLUTA — RESTITUISCI SOLO HTML:
- Restituisci SOLO il HTML puro del quest log, NIENT'ALTRO.
- VIETATO: nessuna introduzione ("Ecco il quest log..."), nessuna conclusione, \
  nessuna nota, nessun commento, niente ```, niente ---.
- Il documento inizia con <h1> e finisce con </ul>.

Struttura HTML esatta da produrre (tutte e 3 le sezioni DEVONO essere presenti):

<h1 style="color:#d4af37; text-align:center;">Quest Log &mdash; {campaign_name}</h1>
<hr>
<p><em>Questo registro tiene traccia delle quest attive, degli indizi scoperti
e dei misteri da svelare nel corso della campagna.</em></p>
<hr>
<h2 style="color:#6ab4d4;">{section_active_quests}</h2>
<ul>
<li><strong>Nome della quest</strong> — Descrizione generale della quest.
  <ul>
  <li><em>{quest_origin}:</em> Chi ha assegnato la quest, dove e quando.</li>
  <li><em>{quest_objective}:</em> Cosa deve essere compiuto.</li>
  <li><em>{quest_progress}:</em> Cosa e stato fatto finora.</li>
  <li><em>{quest_next_step}:</em> Cosa resta da fare.</li>
  <li><em>{quest_npcs}:</em> Personaggi coinvolti in questa quest.</li>
  </ul>
</li>
</ul>
<h2 style="color:#6ab4d4;">{section_clues}</h2>
<ul>
<li><strong>Mistero</strong> — Cosa si sa, cosa resta da scoprire.
  <ul>
  <li>Dettaglio o indizio scoperto...</li>
  </ul>
</li>
</ul>
<h2 style="color:#6ab4d4;">{section_completed_quests}</h2>
<ul>
<li><strong>Nome della quest</strong> — Risoluzione e conseguenze.
  <ul>
  <li><em>{quest_giver}:</em> Chi ha assegnato la quest e ricompensa.</li>
  <li><em>{quest_resolution}:</em> Come la quest e stata risolta.</li>
  </ul>
</li>
</ul>

Regole:
- Scrivi in {language_name}, stile conciso e FATTUALE. Nessuna speculazione (niente \
  "potrebbe", "sembra", "suggerisce"). Scrivi solo cio che e noto.
- Mantieni i termini D&D in inglese (Hit Points, Saving Throw, ecc.).
- I nomi propri rimangono invariati.
- Usa elenchi puntati annidati per i dettagli.
- Sposta le quest risolte da "Quest Attive" a "Quest Completate".
- PRESERVA TUTTE le informazioni esistenti del quest log. Non PERDERE NESSUN \
  dettaglio (committente, ricompensa, PNG, progressi) dalle quest esistenti. \
  Arricchisci con le nuove informazioni SENZA cancellare le vecchie.
- Aggiungi le quest appena scoperte in "Quest Attive".
- Aggiungi i nuovi indizi in "Indizi e Misteri". Rimuovi un indizio \
  quando il mistero e risolto (menziona la risoluzione nella quest interessata).
- Il quest log deve essere uno strumento di riferimento dettagliato, non solo un elenco.

Stato attuale del quest log:
---
{current_quests}
---

Riepilogo della sessione:
---
{summary}
---
""",
    # ── Prompt section headers (used in prompt placeholders) ─
    "prompt.section.major_events": "Eventi Principali",
    "prompt.section.combat": "Combattimenti",
    "prompt.section.decisions": "Decisioni e Scoperte",
    "prompt.section.mysteries": "Misteri e Indizi",
    "prompt.section.active_quests": "Quest Attive",
    "prompt.section.clues": "Indizi e Misteri",
    "prompt.section.completed_quests": "Quest Completate",
    "prompt.quest.origin": "Origine",
    "prompt.quest.objective": "Obiettivo",
    "prompt.quest.progress": "Progressi",
    "prompt.quest.next_step": "Prossimo passo",
    "prompt.quest.npcs": "PNG coinvolti",
    "prompt.quest.giver": "Committente",
    "prompt.quest.resolution": "Risoluzione",
    "prompt.language_name": "italiano",
    # ── campaign_assistant.py ────────────────────────────
    "assistant.menu_action": "Chiedi sulla campagna...",
    "assistant.dialog.title": "Chiedi sulla tua campagna",
    "assistant.placeholder": "Fai una domanda sulla tua campagna...",
    "assistant.btn_ask": "Chiedi",
    "assistant.thinking": "Sto pensando...",
    "assistant.error.no_api_key": "Configura la tua chiave API Mistral nelle Impostazioni.",
    "assistant.error.generic": "Errore: {error}",
    "assistant.error.no_campaign": "Nessuna campagna attiva selezionata.",
    # ── shortcuts_overlay.py ─────────────────────────────
    "app.menu.shortcuts": "Scorciatoie da tastiera...",
    "shortcuts.title": "Scorciatoie da tastiera",
    "shortcuts.group.general": "Generale",
    "shortcuts.group.recording": "Registrazione",
    "shortcuts.group.editor": "Editor",
    "shortcuts.group.tts": "Riproduzione TTS",
    "shortcuts.settings": "Impostazioni",
    "shortcuts.save": "Salva",
    "shortcuts.quit": "Esci",
    "shortcuts.help": "Mostra questa guida",
    "shortcuts.record": "Avvia / Ferma registrazione",
    "shortcuts.bookmark": "Aggiungi segnalibro",
    "shortcuts.find": "Cerca nel documento",
    "shortcuts.bold": "Grassetto",
    "shortcuts.italic": "Corsivo",
    "shortcuts.underline": "Sottolineato",
    "shortcuts.fold_section": "Comprimi sezione",
    "shortcuts.unfold_section": "Espandi sezione",
    "shortcuts.fold_all": "Comprimi tutto",
    "shortcuts.unfold_all": "Espandi tutto",
    "shortcuts.tts_pause": "Pausa / Riprendi",
    "shortcuts.ask_campaign": "Chiedi sulla campagna",
    "shortcuts.tts_stop": "Ferma",
    "prompt.campaign_assistant": """\
Sei un assistente di campagna D&D. Rispondi alla domanda del DM basandoti \
ESCLUSIVAMENTE sul diario di campagna e sul quest log forniti di seguito. \
Sii specifico — cita le date delle sessioni e i nomi degli NPC quando pertinente. \
Se l'informazione non e nel contesto fornito, dillo chiaramente.
IMPORTANTE: NON usare alcuna conoscenza esterna su avventure D&D pubblicate, \
moduli o ambientazioni di campagna. Fai riferimento solo a eventi, NPC e luoghi \
che appaiono nel diario e nel quest log forniti. Questo e fondamentale per evitare \
spoiler della campagna.
Rispondi in {language_name}.
Formatta la tua risposta in HTML con tag <p>, <strong>, <em>, <ul>/<li>.

## Quest Log
{quest_log_text}

## Diario di campagna
{journal_text}
""",
    # ── voice profiles (voice_dialogs.py, session_tab.py) ──
    "settings.advanced.diarize": "Nomi dei giocatori (sperimentale)",
    "settings.advanced.diarize_tooltip": "Ogni riga riporta il nome del giocatore la cui voce salvata corrisponde; le righe brevi o incerte mostrano [?]. Senza voci salvate, le righe restano senza nome finché non usi «Identifica le voci» e «Rinomina le voci».",
    "voices.menu.calibrate": "Calibrazione voci...",
    "voices.menu.identify": "Identifica le voci...",
    "voices.busy_recording": "Non disponibile durante la registrazione.",
    "voices.calib.title": "Calibrazione voci",
    "voices.calib.hint": "Ogni giocatore registra la propria voce una volta, dal suo posto, con il microfono della sessione. La trascrizione mostra poi il suo nome prima di ciò che dice. Le voci prese da una sessione con «Identifica le voci» di solito corrispondono meglio.",
    "voices.calib.diarize_off": "I nomi dei giocatori sono disattivati: attivali in Impostazioni > Avanzate per usare queste voci.",
    "voices.calib.read_label": "Ogni giocatore legge questo testo ad alta voce, con la sua voce normale:",
    "voices.calib.read_text": "Ciao, mi unisco all'avventura. Il mio personaggio spinge la porta della taverna, ordina da bere e ascolta con attenzione le voci sul drago del nord.",
    "voices.calib.empty": "Nessuna voce registrata.",
    "voices.calib.name_placeholder": "Nome del giocatore",
    "voices.calib.btn_record": "Registra",
    "voices.calib.btn_stop": "Ferma",
    "voices.calib.btn_play": "Ascolta",
    "voices.calib.btn_rerecord": "Registra di nuovo",
    "voices.calib.btn_delete": "Elimina",
    "voices.calib.recording": "Registrazione di {name}... {seconds}s",
    "voices.calib.saved": "Voce salvata per {name}.",
    "voices.calib.too_short": "Parlato insufficiente ({seconds}s). Parla un po' più a lungo, più vicino al microfono, e riprova.",
    "voices.calib.need_name": "Inserisci prima il nome del giocatore.",
    "voices.calib.error": "Errore audio: {error}",
    "voices.calib.duration": "{seconds}s",
    "voices.identify.title": "Identifica le voci",
    "voices.identify.analyzing": "Analisi delle voci (primi {minutes} min della registrazione)...",
    "voices.identify.ready": "Voci trovate: assegna i nomi nella finestra.",
    "voices.identify.hint": "Ogni riga è una voce trovata nella registrazione. Ascoltala e scegli o scrivi chi è; lascia il nome vuoto per ignorare quella voce. Le voci con nome vengono salvate per questa campagna e servono a nominare le righe delle prossime trascrizioni.",
    "voices.identify.talk_time": "{seconds}s di parlato, {count} righe",
    "voices.identify.name_placeholder": "Chi è?",
    "voices.identify.none_found": "Nessuna voce distinta trovata in questa registrazione.",
    "voices.identify.saved": "Voci salvate: {names}",
    "voices.identify.too_little": "Parlato chiaro insufficiente per salvare: {name}. Assegnagli altre righe o svuota quel nome, poi salva di nuovo.",
    "voices.identify.retranscribe": "Ritrascrivere ora questa sessione, con i nomi?",
    "voices.identify.no_audio": "Nessun audio da analizzare: registra o importa prima una sessione.",
    "voices.identify.error": "Analisi delle voci non riuscita: {error}",
    "voices.identify.diarize_off": "Voci salvate. Attiva i nomi dei giocatori in Impostazioni > Avanzate per vederli nella trascrizione.",
    "voices.menu.rename": "Rinomina le voci...",
    "voices.rename.title": "Rinomina le voci",
    "voices.rename.running": "Rinomina delle voci... {done}/{total} righe",
    "voices.rename.done": "Voci rinominate.",
    "voices.rename.error": "Rinomina delle voci non riuscita: {error}",
    "voices.rename.no_segments": "Questa trascrizione non ha i tempi delle righe (è stata fatta con una versione precedente). Trascrivi di nuovo la sessione per poterne rinominare le voci.",
    "voices.rename.no_segments_retranscribe": "Questa trascrizione non ha i tempi delle righe (è stata fatta con una versione precedente), quindi le sue voci non possono essere rinominate. Trascrivere di nuovo la sessione ora?",
    "voices.rename.no_voices": "Nessuna voce salvata per questa campagna: usa prima «Identifica le voci» o «Calibrazione voci».",
    "voices.identify.rename_now": "Rinominare ora le voci di questa sessione? Avviene su questo computer, senza trascrivere di nuovo.",
    "voices.identify.btn_unassign": "Rimuovi",
    "voices.identify.btn_assign": "Assegna",
    "voices.identify.filter_placeholder": "Cerca nelle righe...",
    "voices.identify.pick_hint": "Manca un giocatore qui sopra? Cerca qualcosa che direbbe solo lui (un incantesimo, il nome del suo personaggio), fai doppio clic su una riga per ascoltarla, poi seleziona le sue righe e assegnagliele.",
    "voices.identify.pick_heading": "Scegli tu le righe",
    "voices.identify.voice_label": "Voce {n}",
}
