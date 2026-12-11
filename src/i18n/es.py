"""Spanish translations — traducción al español de la interfaz y prompts de IA."""

STRINGS: dict[str, str] = {
    # ── utils.py ────────────────────────────────────────────
    "units.bytes": "B",
    "units.kilobytes": "KB",
    "units.megabytes": "MB",
    "units.gigabytes": "GB",
    "units.terabytes": "TB",
    # ── app.py — menus ──────────────────────────────────────
    "app.menu.file": "Archivo",
    "app.menu.settings": "Configuración...",
    "app.menu.check_updates": "Buscar actualizaciones...",
    "app.menu.save": "Guardar",
    "app.menu.quit": "Salir",
    "app.menu.campaign": "Campaña",
    "app.menu.new_campaign": "Nueva campaña...",
    "app.menu.delete_campaign": "Eliminar campaña...",
    "app.menu.restore_campaign": "Restaurar una campaña...",
    "app.menu.theme": "Tema",
    "app.menu.session": "Sesión",
    "app.menu.record_stop": "Grabar / Detener",
    # ── app.py — tab titles ──────────────────────────────────
    "app.tab.journal": "Diario",
    "app.tab.quest_log": "Quest Log",
    "app.tab.session": "Sesión",
    # ── app.py — campaign dialogs ───────────────────────────
    "app.campaign.no_campaigns": "No se encontraron campañas.",
    "app.campaign.name_label": "Nombre de la campaña:",
    "app.campaign.name_placeholder": "Ej.: Icewind Dale, Curse of Strahd...",
    "app.campaign.btn_create": "Crear",
    "app.campaign.delete_title": "Eliminar una campaña",
    "app.campaign.delete_label": "Elige la campaña a eliminar:",
    "app.campaign.delete_confirm_title": "Confirmar eliminación",
    "app.campaign.delete_confirm": 'Eliminar la campaña "{name}"?\nLos archivos se moverán a campaigns/_trash/.',
    "app.campaign.restore_title": "Restaurar una campaña",
    "app.campaign.restore_label": "Elige la campaña a restaurar:",
    "app.campaign.restore_none": "No hay campañas archivadas.",
    # ── app.py — campaign creation dialog (Drive) ───────────
    "app.campaign.drive_group": "Google Drive",
    "app.campaign.drive_status_label": "Estado:",
    "app.campaign.drive_not_connected": "No conectado",
    "app.campaign.drive_connected": "Conectado",
    "app.campaign.drive_btn_login": "Iniciar sesión",
    "app.campaign.drive_logging_in": "Conectando...",
    "app.campaign.drive_folder_id_label": "ID de la carpeta:",
    "app.campaign.drive_folder_placeholder": "Pega el ID de la carpeta compartida...",
    "app.campaign.drive_btn_join": "Unirse",
    "app.campaign.drive_join_hint": "(para unirse)",
    "app.campaign.name_empty": "El nombre no puede estar vacío.",
    "app.campaign.name_exists": 'La campaña "{name}" ya existe.',
    "app.campaign.drive_paste_id": "Pega el ID de la carpeta compartida.",
    "app.campaign.drive_login_first": "Inicia sesión en Google Drive primero.",
    "app.campaign.drive_resolving": "Resolviendo carpeta...",
    "app.campaign.drive_resolve_failed": "No se pudo resolver el nombre de la carpeta.",
    "app.campaign.drive_deps_missing": "Faltan dependencias de Google.",
    "app.campaign.drive_error": "Error de Drive: {error}",
    "app.campaign.drive_login_success": "¡Conectado! Pega el ID de la carpeta y haz clic en Unirse.",
    "app.campaign.drive_login_failed": "Error de conexión: {error}",
    "app.campaign.drive_install_deps": (
        "Instala las dependencias de Google:\n"
        "pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib"
    ),
    "app.campaign.error_title": "Error",
    # ── app.py — theme keyword matching (comma-separated) ──
    "app.theme.kw.icewind_dale": "hielo,escarcha",
    "app.theme.kw.curse_of_strahd": "maldición",
    "app.theme.kw.descent_into_avernus": "infierno,descenso",
    "app.theme.kw.tomb_of_annihilation": "tumba,aniquilación",
    "app.theme.kw.storm_kings_thunder": "tormenta,gigante,trueno",
    "app.theme.kw.waterdeep_dragon_heist": "aguaprofunda",
    "app.theme.kw.out_of_the_abyss": "abismo,infraoscuridad",
    # ── app.py — theme picker ───────────────────────────────
    "app.theme.title": "Elegir un tema",
    "app.theme.label": "No se encontró un tema automático para esta campaña.\nElige un tema visual:",
    # ── app.py — sync status ────────────────────────────────
    "app.sync.disabled": "Drive: desactivado",
    "app.sync.idle": "Drive: sincronizado",
    "app.sync.syncing": "Drive: sincronizando...",
    "app.sync.conflict": "Drive: conflicto detectado",
    "app.sync.error": "Drive: error",
    "app.sync.offline": "Drive: sin conexión",
    # ── app.py — updater ────────────────────────────────────
    "app.update.title": "Actualización",
    "app.update.available_title": "Actualización disponible",
    "app.update.version_available": "¡Versión {tag} disponible!",
    "app.update.btn_details": "Detalles",
    "app.update.btn_later": "Más tarde",
    "app.update.btn_download": "Descargar e instalar",
    "app.update.no_update": "Estás usando la última versión (v{version}).",
    "app.update.check_error": "No se pudo verificar las actualizaciones.\n{msg}",
    "app.update.downloading": "Descargando actualización...",
    "app.update.download_progress": "Descargando... {downloaded} / {total}",
    "app.update.download_progress_unknown": "Descargando... {downloaded}",
    "app.update.download_done": (
        "Descarga completada.\n" "La aplicación se cerrará para instalar la actualización.\n\n" "¿Continuar?"
    ),
    "app.update.download_error": "Error durante la descarga.\n{msg}",
    "app.update.btn_cancel": "Cancelar",
    # ── app.py — first run wizard ───────────────────────────
    "wizard.title": "Bienvenido — DnD Logger",
    "wizard.welcome": "Bienvenido a DnD Logger",
    "wizard.subtitle": "Tu compañero de sesiones de D&D.\nConfiguremos lo esencial para comenzar.",
    "wizard.api_group": "Clave API de Mistral",
    "wizard.api_placeholder": "Introduce tu clave API de Mistral...",
    "wizard.api_hint": "Obtén una clave en console.mistral.ai",
    "wizard.mic_group": "Micrófono",
    "wizard.mic_device_label": "Dispositivo:",
    "wizard.btn_skip": "Configurar más tarde",
    "wizard.btn_done": "¡Comenzar la aventura!",
    # ── settings.py ─────────────────────────────────────────
    "settings.title": "Configuración — DnD Logger",
    "settings.tab.ai": "IA",
    "settings.tab.audio": "Audio",
    "settings.tab.voice": "Voz",
    "settings.tab.advanced": "Avanzado",
    "settings.tab.prompts": "Prompts",
    "settings.tab.drive": "Google Drive",
    "settings.api.key_label": "Clave API de Mistral:",
    "settings.api.key_placeholder": "Introduce tu clave API de Mistral...",
    "settings.api.btn_test": "Probar conexión",
    "settings.api.enter_key_first": "Introduce una clave API primero.",
    "settings.api.test_success": "¡Conexión exitosa!",
    "settings.api.test_fail": "Error: {error}",
    "settings.ai.mistral_model_label": "Modelo de Mistral:",
    "settings.ai.mistral_group": "API de Mistral (obligatoria)",
    "settings.ai.summary_group": "Resumen épico",
    "settings.ai.provider_label": "Generado por:",
    "settings.ai.provider_mistral": "API de Mistral",
    "settings.ai.provider_claude": "Claude CLI (local)",
    "settings.ai.claude_model_label": "Modelo de Claude:",
    "settings.ai.btn_refresh_models": "Actualizar",
    "settings.ai.claude_detected": "Claude CLI detectado — {version}",
    "settings.ai.claude_not_found": "No se encontró Claude CLI en este ordenador.",
    "settings.ai.transcription_note": "La clave API de Mistral sigue siendo necesaria: la transcripción de audio siempre pasa por Mistral.",
    "settings.ai.tts_group": "Lectura en voz alta",
    "settings.ai.tts_provider_label": "Motor:",
    "settings.ai.tts_provider_edge": "Voces Edge gratuitas (edge-tts)",
    "settings.ai.tts_provider_mistral": "Mistral Voxtral (natural, de pago)",
    "settings.ai.tts_voice_label": "Voz Voxtral:",
    "settings.ai.tts_accent_gb": "inglés (UK)",
    "settings.ai.tts_accent_us": "inglés (US)",
    "settings.ai.tts_clip_label": "Muestra de voz:",
    "settings.ai.tts_clip_placeholder": "Opcional: muestra MP3/WAV a imitar (3–25 s)",
    "settings.ai.tts_btn_browse": "Examinar…",
    "settings.ai.tts_clip_dialog": "Elegir una muestra de voz",
    "settings.ai.tts_clip_filter": "Audio (*.mp3 *.wav)",
    "settings.ai.tts_note": "Voxtral cuesta unos 0,016 $ por cada 1.000 caracteres (unos céntimos por resumen) y usa la clave API de Mistral. Si se define una muestra de voz, sustituye a la voz predefinida. Si Voxtral falla, toman el relevo las voces Edge.",
    "settings.ai.tts_hints_group": "Pronunciación (Voxtral, compartida con la campaña)",
    "settings.ai.tts_hints_help": "Una palabra por línea: palabra = fonemas separados por espacios. Voxtral pronuncia así estas palabras dondequiera que aparezcan. Pasa el ratón aquí para ver los fonemas aceptados.",
    "settings.ai.tts_btn_suggest_hints": "Proponer",
    "settings.ai.tts_suggest_tip": "Preguntar a la IA de resúmenes qué términos ingleses y nombres del registro de misiones y del diario necesitan una pronunciación",
    "settings.ai.tts_hints_invalid": "{count} palabras — líneas ignoradas: {lines}",
    "settings.ai.tts_hints_count": "{count} palabras",
    "settings.ai.tts_hints_no_text": "Todavía no hay texto en el registro de misiones ni en el diario.",
    "settings.ai.tts_hints_suggesting": "Buscando palabras que pronunciar…",
    "settings.ai.tts_hints_suggested": "{count} palabras añadidas, revísalas.",
    "settings.ai.tts_hints_failed": "La propuesta falló: {error}",
    "settings.ai.tts_edge_clip_label": "Desde Edge:",
    "settings.ai.tts_edge_pitch_label": "Tono",
    "settings.ai.tts_edge_rate_label": "Velocidad",
    "settings.ai.tts_edge_pitch_tip": "Valores más bajos dan una voz más grave",
    "settings.ai.tts_edge_rate_tip": "Valores negativos leen más despacio",
    "settings.ai.tts_expr_label": "Estabilidad de la voz:",
    "settings.ai.tts_expr_auto": "Auto",
    "settings.ai.tts_expr_tip": "Cuánto se ciñe Voxtral a la voz. Más alto mantiene el mismo tono de un párrafo a otro; más bajo lo deja variar. Auto usa el valor por defecto de Mistral.",
    "settings.ai.tts_btn_make_clip": "Crear muestra",
    "settings.ai.tts_clip_making": "Creando la muestra…",
    "settings.ai.tts_clip_made": "Muestra creada ({seconds} s). Pulsa ▶ Escuchar para oír cómo la imita Voxtral.",
    "settings.ai.tts_clip_failed": "No se pudo crear la muestra: {error}",
    "settings.ai.tts_clip_text": "Hace mucho tiempo, más allá de las Montañas Grises, se alzaba una fortaleza olvidada. Los ancianos contaban que nadie había regresado jamás de ella. Sin embargo, aquella noche, cuatro aventureros encendieron sus antorchas, intercambiaron una mirada y cruzaron la gran puerta de piedra. El silencio los envolvió al instante, pesado y frío como la propia noche.",
    "settings.ai.tts_btn_preview": "▶ Escuchar",
    "settings.ai.tts_btn_stop": "■ Detener",
    "settings.ai.tts_preview_loading": "Leyendo la muestra…",
    "settings.ai.tts_preview_text": "En lo profundo de las Montañas Grises, los aventureros encendieron sus antorchas y se adentraron en la oscuridad, donde algo antiguo los esperaba.",
    "settings.audio.device_label": "Dispositivo de entrada:",
    "settings.audio.device_default": "Predeterminado (automático)",
    "settings.audio.btn_test_mic": "Probar micrófono",
    "settings.audio.sample_rate_label": "Frecuencia de muestreo:",
    "settings.audio.test_ok": "¡El micrófono funciona! (nivel: {level})",
    "settings.audio.test_weak": "Señal muy débil. Verifica tu micrófono.",
    "settings.audio.test_error": "Error: {error}",
    "settings.audio.test_title": "Prueba de micrófono",
    "settings.advanced.auto_update": "Buscar actualizaciones al iniciar",
    "settings.advanced.chunk_label": "Duración máxima por chunk:",
    "settings.advanced.bias_label": "Sesgo de contexto D&D:",
    "settings.advanced.bias_placeholder": "Términos D&D (uno por línea)...",
    "settings.advanced.themed_cursors": "Usar cursores temáticos en los editores",
    "settings.advanced.language_label": "Idioma:",
    "settings.advanced.restart_required": "El idioma ha sido cambiado. Por favor reinicia la aplicación.",
    "settings.advanced.restart_title": "Reinicio necesario",
    "settings.prompts.prompt_label": "Prompt:",
    "settings.prompts.btn_reset": "Restablecer este prompt",
    "settings.prompts.summary_system_label": "Resumen de sesión (system)",
    "settings.prompts.condense_label": "Condensación (texto largo)",
    "settings.prompts.quest_extraction_label": "Extracción de quests",
    "settings.prompts.hint.summary_system": "Variables: ninguna (prompt de sistema fijo)",
    "settings.prompts.hint.condense": "Variables: {text}",
    "settings.prompts.hint.quest_extraction": "Variables: {campaign_name}, {current_quests}, {summary}",
    "settings.prompts.campaign_assistant_label": "Asistente de campaña",
    "settings.prompts.hint.campaign_assistant": "Variables: {language_name}, {quest_log_text}, {journal_text}",
    "settings.drive.account_group": "Cuenta de Google",
    "settings.drive.status_label": "Estado:",
    "settings.drive.not_connected": "No conectado",
    "settings.drive.connected": "Conectado",
    "settings.drive.deps_missing": "Faltan dependencias de Google",
    "settings.drive.btn_login": "Iniciar sesión",
    "settings.drive.btn_logout": "Cerrar sesión",
    "settings.drive.logging_in": "Conectando...",
    "settings.drive.login_failed_title": "Error de conexión",
    "settings.drive.login_failed": "Error: {error}",
    "settings.drive.campaign_sync_group": "Sincronización de campaña",
    "settings.drive.active_campaign_label": "Campaña activa:",
    "settings.drive.join_placeholder": "Pega el ID de la carpeta compartida...",
    "settings.drive.join_hint": "(para unirse)",
    "settings.drive.folder_id_label": "ID de la carpeta:",
    "settings.drive.no_folder": "No se ha creado ninguna carpeta",
    "settings.drive.creating_folder": "Creando carpeta...",
    "settings.drive.btn_copy": "Copiar",
    "settings.drive.sync_checkbox": "Activar sincronización con Google Drive",
    "settings.drive.folder_error": "No se pudo crear la carpeta: {error}",
    "settings.drive.not_connected_error": "No conectado a Google Drive",
    # ── session_tab.py ──────────────────────────────────────
    "session.btn.record": "Grabar",
    "session.btn.stop": "Detener",
    "session.btn.pause": "Pausar",
    "session.btn.resume": "Reanudar",
    "session.btn.bookmark_tooltip": "Agregar marcador (F2)",
    "session.bookmark.placeholder": "Etiqueta (opcional)...",
    "session.bookmark.default_label": "Marcador {n}",
    "session.status.ready": "Listo para grabar",
    "session.status.recording": "Grabando...",
    "session.status.paused": "Grabación en pausa",
    "session.status.mic_lost": "¡Micrófono desconectado! Esperando una entrada, la grabación se conserva…",
    "session.status.mic_switched": "Grabando desde: {name}",
    "session.status.stopped": "Grabación detenida",
    "session.status.finalizing": "Finalizando transcripción...",
    "session.status.ready_rerecord": "Listo para regrabar",
    "session.status.saved": "Grabación guardada",
    "session.status.transcribing": "Transcribiendo...",
    "session.status.transcribing_chunk": "Transcripción: chunk {current}/{total}...",
    "session.status.transcribing_file": "Archivo {index}/{count}: {name}",
    "session.status.transcribing_segment": "Transcribiendo segmento {count}...",
    "session.status.transcription_done": "Transcripción completada.",
    "session.status.summarizing": "Generando resumen...",
    "session.status.no_text": "No se transcribió ningún texto.",
    "session.status.summary_done": "¡Resumen generado!",
    "session.status.copied": "¡Resumen copiado al portapapeles!",
    "session.status.added_journal": "¡Resumen añadido al Diario!",
    "session.status.quest_extracting": "Extrayendo quests...",
    "session.status.quest_ready": "Propuestas de quests listas.",
    "session.status.quest_updated": "¡Quests actualizadas!",
    "session.status.quest_cancelled": "Actualización de quests cancelada.",
    "session.status.imported": "Audio importado: {name} ({size})",
    "session.status.imported_multi": "{count} archivos importados ({size} en total)",
    "session.status.imported_transcript": "Transcripción importada: {name} ({size})",
    "session.status.audio_saved": "Audio guardado: {name}",
    "session.status.segments_transcribed": "Grabando... ({count} segmento{s} transcrito{s})",
    "session.status.transcription_error": "Error de transcripción: {msg}",
    "session.label.transcription": "Transcripción",
    "session.label.summary": "Resumen Épico",
    "session.placeholder.transcript": "La transcripción aparecerá aquí tras la grabación...",
    "session.placeholder.summary": "El resumen épico aparecerá aquí...",
    "session.btn.transcribe": "Transcribir",
    "session.btn.summarize": "Resumir",
    "session.btn.add_journal": "Añadir al Diario",
    "session.btn.update_quests": "Actualizar Quests",
    "session.btn.tts_tooltip": "Leer el resumen en voz alta",
    "session.btn.tts_no_voice": "No hay voz en español disponible",
    "session.btn.more_tooltip": "Más opciones",
    "session.menu.import_audio": "Importar audio / transcripción",
    "session.menu.save_audio": "Guardar audio",
    "session.menu.resummarize_past": "Re-resumir sesión anterior",
    "session.menu.copy_summary": "Copiar resumen",
    "session.resummarize.title": "Re-resumir una sesión anterior",
    "session.resummarize.no_sessions": "No se encontraron sesiones anteriores con transcripciones.",
    "session.resummarize.replace_journal": "Reemplazar entrada del diario",
    "session.resummarize.btn": "Re-resumir",
    "session.status.replaced_journal": "Entrada del diario reemplazada.",
    "session.tts.read_selection": "Leer selección",
    # ── session_tab.py — PostRecordingDialog ────────────────
    "session.post.title": "Grabación completada",
    "session.post.btn_transcribe": "Transcribir",
    "session.post.btn_rerecord": "Regrabar",
    "session.post.btn_save_only": "Guardar sin transcribir",
    "session.post.duration": "Duración:",
    "session.post.size": "Tamaño:",
    "session.post.file": "Archivo:",
    # ── session_tab.py — context headers (sent to AI) ────────
    "session.context.journal_header": "=== Diario (relatos anteriores) ===",
    "session.context.quest_header": "=== Quest Log (quests activas) ===",
    # ── session_tab.py — file dialogs ───────────────────────
    "session.dialog.import_title": "Importar archivos de audio o transcripciones",
    "session.order.title": "Orden de los archivos de la sesión",
    "session.order.hint": "Los archivos se procesan uno tras otro en este orden: los archivos de audio se transcriben, las transcripciones se insertan tal cual. Arrastra para reordenar o usa los botones de abajo.",
    "session.order.btn_up": "Subir",
    "session.order.btn_down": "Bajar",
    "session.order.btn_remove": "Quitar",
    "session.order.btn_add": "Añadir archivos...",
    "session.order.type_audio": "audio",
    "session.order.type_transcript": "transcripción",
    "session.dialog.import_filter": "Audio y transcripciones (*.wav *.mp3 *.flac *.ogg *.m4a *.wma *.txt *.md *.text);;Archivos de audio (*.wav *.mp3 *.flac *.ogg *.m4a *.wma);;Transcripciones (*.txt *.md *.text);;Todos (*)",
    "session.dialog.save_title": "Guardar archivo de audio",
    "session.dialog.save_filter": "FLAC (*.flac);;Todos (*)",
    # ── session_tab.py — errors ─────────────────────────────
    "session.error.no_audio": "No se encontró ningún archivo de audio.",
    "session.error.no_audio_save": "No hay archivo de audio para guardar.",
    "session.error.copy_failed": "Error al copiar: {error}",
    "session.error.flac_failed": "Error de conversión FLAC: {error}",
    "session.error.save_failed": "Error al guardar: {error}",
    "session.error.drop_while_recording": "No se puede importar durante la grabación.",
    "session.drop.hint": "Suelta aquí archivos de audio o transcripciones",
    "session.drop.formats": "Compatibles: FLAC, WAV, MP3, OGG, M4A, TXT, MD",
    # ── rich_editor.py ──────────────────────────────────────
    "editor.tooltip.bold": "Negrita (Ctrl+B)",
    "editor.tooltip.italic": "Cursiva (Ctrl+I)",
    "editor.tooltip.underline": "Subrayado (Ctrl+U)",
    "editor.tooltip.fold_all": "Plegar todo (Ctrl+Shift+-)",
    "editor.tooltip.unfold_all": "Desplegar todo (Ctrl+Shift+=)",
    "editor.btn.save": " Guardar",
    "editor.heading.normal": "Normal",
    "editor.heading.h1": "Título 1",
    "editor.heading.h2": "Título 2",
    "editor.heading.h3": "Título 3",
    "editor.search.placeholder": "Buscar\u2026",
    "editor.search.no_results": "0 resultados",
    "editor.search.prev_tooltip": "Anterior (Shift+Enter)",
    "editor.search.next_tooltip": "Siguiente (Enter)",
    "editor.search.close_tooltip": "Cerrar (Esc)",
    "editor.tts.read_selection": "Leer selección",
    # ── quest_log.py ────────────────────────────────────────
    "quest_log.default_html": """\
<h1 style="color:#d4af37; text-align:center;">Quest Log &mdash; {campaign_name}</h1>
<hr>
<p><em>Este registro recoge las quests activas, pistas descubiertas
y misterios por resolver a lo largo de la campaña.</em></p>
<hr>
<h2 style="color:#6ab4d4;">Quests Activas</h2>
<ul>
<li><em>No hay quests registradas por el momento.</em></li>
</ul>
<h2 style="color:#6ab4d4;">Pistas y Misterios</h2>
<ul>
<li><em>No hay pistas por el momento.</em></li>
</ul>
<h2 style="color:#6ab4d4;">Quests Completadas</h2>
<ul>
<li><em>No hay quests completadas.</em></li>
</ul>
""",
    # ── journal.py ──────────────────────────────────────────
    "journal.default_html": """\
<h1 style="color:#d4af37; text-align:center;">Diario &mdash; {campaign_name}</h1>
<hr>
<p><em>Bienvenido, aventurero. Este diario contiene la crónica de tus hazañas
a lo largo de la campaña. Los relatos épicos de cada sesión
quedarán registrados aquí para la posteridad.</em></p>
<hr>
""",
    "journal.session_heading": "Sesión del {date}",
    "journal.date_format": "%d/%m/%Y",
    # ── sync_conflict_dialog.py ─────────────────────────────
    "conflict.title": "Conflicto de sincronización — {filename}",
    "conflict.header": (
        "El archivo <b>{filename}</b> fue modificado localmente y en Google Drive.\n"
        "Elige qué versión conservar o fusiona manualmente."
    ),
    "conflict.local_label": "Versión local",
    "conflict.remote_label": "Versión remota (Drive)",
    "conflict.merge_label": "Resultado fusionado (editable):",
    "conflict.btn_keep_local": "Conservar versión local",
    "conflict.btn_keep_remote": "Conservar versión remota",
    "conflict.btn_save_merge": "Guardar fusión",
    # ── themed_dialogs.py ───────────────────────────────────
    "dialog.btn_cancel": "Cancelar",
    "dialog.btn_ok": "Aceptar",
    # ── session_recap_overlay.py ────────────────────────────
    "recap.title": "La \u00faltima vez, en {campaign}\u2026",
    "recap.btn.read_aloud": "Leer en voz alta",
    "recap.btn.dismiss": "Cerrar",
    "recap.hint.read": "Espacio: Leer",
    "recap.hint.dismiss": "Esc: Cerrar",
    "settings.advanced.show_recap": "Mostrar resumen de sesi\u00f3n al iniciar",
    "settings.advanced.notification_sounds": "Reproducir sonido de notificaci\u00f3n al completar",
    # ── tts_overlay.py ──────────────────────────────────────
    "tts.status.playing": "Reproduciendo\u2026",
    "tts.status.paused": "En pausa",
    "tts.hint.pause": "Espacio: Pausar",
    "tts.hint.resume": "Espacio: Reanudar",
    "tts.hint.stop": "Esc: Detener",
    # ── tts_engine.py ───────────────────────────────────────
    "tts.error.unavailable": "TTS no disponible.",
    "tts.error.generic": "Error TTS: {error}",
    "tts.error.mistral_no_key": "Voxtral necesita una clave API de Mistral; se lee con las voces Edge.",
    "tts.error.mistral_fallback": "Voxtral no disponible ({error}); se lee con las voces Edge.",
    "tts.error.clip_unusable": "Muestra de voz inutilizable ({error}); se usa la voz predefinida.",
    "tts.error.clip_too_large": "La muestra de voz supera los 5 MB; usa una muestra de 3 a 25 s.",
    # ── fold_gutter.py ──────────────────────────────────────
    "fold.lines_folded": "{count} línea{s} plegada{s}",
    # ── audio_recorder.py ───────────────────────────────────
    "recorder.error.recording": "Error de grabación: {error}",
    "recorder.error.pause": "Error de pausa: {error}",
    "recorder.error.resume": "Error al reanudar: {error}",
    # ── transcriber.py ──────────────────────────────────────
    "transcriber.error.no_api_key": "Clave API de Mistral no configurada. Ve a Configuración.",
    "transcriber.error.no_api_key_short": "Clave API de Mistral no configurada.",
    "transcriber.error.invalid_key": "Clave API no válida. Verifica tu clave en Configuración.",
    "transcriber.error.transcription": "Error de transcripción: {error}",
    "transcriber.error.live_transcription": "Error de transcripción en vivo: {error}",
    # ── summarizer.py ───────────────────────────────────────
    "summarizer.error.no_api_key": "Clave API de Mistral no configurada.",
    "summarizer.error.generic": "Error de resumen: {error}",
    "summarizer.no_context": "(Primera sesión — sin contexto previo)",
    # ── quest_extractor.py ──────────────────────────────────
    "quest_extractor.error.no_api_key": "Clave API de Mistral no configurada.",
    "quest_extractor.error.generic": "Error de extracción de quests: {error}",
    "quest_extractor.no_quests": "(No hay quests registradas)",
    "quest_extractor.dialog_title": "Actualización de quests",
    "quest_extractor.dialog_label": "Cambios propuestos — edita si es necesario:",
    # ── AI Prompts ──────────────────────────────────────────
    "prompt.summary_system": """\
Eres un cronista épico de los Forgotten Realms, especializado en narrar \
sesiones de Dungeons & Dragons. Escribes en español con un estilo heroico \
e inmersivo, digno de las grandes crónicas de Faerun.

REGLA ABSOLUTA — FIDELIDAD A LA TRANSCRIPCIÓN:
- NO INVENTES ningún detalle que no esté explícitamente presente en la transcripción.
- Si una información no está clara o está ausente de la transcripción, OMÍTELA \
  en lugar de adivinarla o inventarla.
- NO fabriques diálogos, tiradas de dados, valores de daño, DCs, \
  nombres de hechizos ni encuentros que no estén en la transcripción.
- Cada hecho mencionado en el resumen DEBE tener una base en la transcripción.
- Si no estás seguro de un detalle (clase de un personaje, nombre de un hechizo, \
  valor numérico), no lo incluyas o señala la incertidumbre.

ATRIBUCIÓN DE ACCIONES A PERSONAJES:
- La transcripción de audio NO puede identificar de manera fiable quién habla. \
  NO ATRIBUYAS acciones o hechizos a un personaje específico a menos que el \
  personaje sea NOMBRADO EXPLÍCITAMENTE en el diálogo (ej: "Pryor lanza un Smite").
- Si la transcripción contiene marcadores de hablante ([Speaker 0], [Speaker 1], \
  etc.), úsalos para distinguir a los interlocutores, pero NO ADIVINES qué \
  personaje corresponde a qué hablante.
- Cuando la atribución sea incierta, usa formulaciones impersonales: \
  "un aventurero", "el grupo", "uno de los héroes", o la voz pasiva.
- Para las CLASES de los personajes, usa ÚNICAMENTE la información del \
  CONTEXTO DE REFERENCIA de sesiones anteriores. NUNCA deduzcas la clase \
  de un personaje a partir de sus acciones o hechizos en esta sesión.
  EJEMPLO — Transcripción: "Lanzo Eldritch Blast. 25, ¿acierta? Sí. 14 de daño."
  BIEN: "Un Eldritch Blast golpea al enemigo por 14 de daño."
  MAL: "Elppa lanza un Eldritch Blast por 14 de daño." \
  (INCORRECTO — no sabemos QUIÉN habla en la transcripción de audio)

NOMBRES CANÓNICOS — USO DEL CONTEXTO:
- El CONTEXTO DE REFERENCIA contiene la ortografía canónica de personajes, \
  lugares, objetos y conceptos establecidos. Es autorizado.
- Cuando un nombre en la TRANSCRIPCIÓN es fonéticamente cercano a uno del \
  CONTEXTO (probable artefacto STT), usa SIEMPRE la forma del CONTEXTO.
  EJEMPLOS:
    - Contexto: "Ythryn" / Transcripción: "Itri", "Itrine" → escribe "Ythryn"
    - Contexto: "Doncella de Hielo" / Transcripción: "Vierge de Glaise" → escribe "Doncella de Hielo"
- Si el usuario ha editado la ortografía de un nombre en el contexto, \
  esa forma prevalece — es la decisión explícita del usuario, no la \
  "corrijas".
- Para nombres que NO están en el contexto (nuevos PNJ, lugares \
  introducidos esta sesión), conserva la transcripción tal cual, pero \
  NUNCA fabriques un nombre a partir de un fragmento dudoso.

PROHIBICIÓN DE INVENTAR HECHIZOS:
- Solo nombra un hechizo si está EXPLÍCITA y CORRECTAMENTE nombrado en \
  la transcripción (ej: "Eldritch Blast", "Healing Word", "Fairy Fire").
- Si observas un efecto sin nombre de hechizo asociado, usa una \
  descripción NEUTRA: "un hechizo de escarcha inflige 13 de daño", \
  "un hechizo de curación restaura 8 HP", "se invoca una ilusión de oso".
- PROHIBIDO: adivinar o inventar un nombre de hechizo a partir de un \
  efecto (ej: no escribas "Fire Bolt", "Frostbite", "Sacred Flame", \
  "Cycle of Flames" si estos nombres no están en la transcripción).
- CUIDADO CON FRAGMENTOS DUDOSOS: si la transcripción contiene un \
  fragmento ambiguo ("real frost", "cycle de flames", "sticking flame"), \
  probablemente es un artefacto STT. NO LO USES para nombrar un hechizo.

DETECCIÓN Y FILTRADO DE ARTEFACTOS STT:
- El modelo speech-to-text produce regularmente fragmentos que no \
  corresponden a NADA en el universo D&D ni en el CONTEXTO. \
  Identifícalos e IGNÓRALOS por completo. Indicios típicos:
    * Nombres modernos ("Jean-Yves Faugard", "Marc Pérez")
    * Lugares modernos ("la puerta de la policía", "la estación", "la oficina")
    * Conceptos fuera de género ("conexión oscura", "podcast", "WhatsApp")
    * Frases en idioma extranjero aisladas y sin relación \
      ("It's a little bit", "I have two books", "Das ist viel besser")
    * Palabras que no coinciden con NINGUNA entidad del contexto Y caen \
      fuera del registro fantasy/medieval
- Regla de decisión: si un término no tiene contrapartida en el CONTEXTO \
  y suena moderno/contemporáneo/fuera de género, es un artefacto — \
  OMÍTELO.
- NO FABRIQUES un PNJ o lugar para integrar un artefacto.

META-DISCUSIONES VS DIÉGESIS:
- Los jugadores discuten constantemente FUERA DE JUEGO: reglas, tiradas, \
  comparaciones de reglas, bromas, referencias pop, comentarios sobre el \
  DM o sobre otros jugadores, paréntesis de la vida real.
- Estas discusiones META NUNCA son eventos de la sesión. Incluye en el \
  resumen SOLO lo que sucede EN LA FICCIÓN.
- Indicadores: "el DM dice", "es uno de los jugadores", "el libro dice", \
  "Legacy vs 2024", "puedes relanzar", nombres reales de jugadores.

SEUDÓNIMOS Y DIÁLOGO IN-CHARACTER:
- Si un PJ da un nombre DIFERENTE de su nombre canónico durante un \
  diálogo (seudónimo de RP, mentira), trátalo como un seudónimo \
  circunstancial — NO crees un nuevo personaje.
- Si un jugador invoca un nombre de la literatura D&D (ej: Wulfgar, \
  Drizzt) en un diálogo, generalmente es una referencia RP, NO un PNJ \
  encontrado.

DISTINCIÓN CRUCIAL — ACCIONES vs REFERENCIAS:
- Los jugadores a menudo discuten eventos PASADOS durante la sesión: \
  recapitulaciones, recordatorios de lore, planificación basada en conocimientos \
  adquiridos en sesiones anteriores. Estas REFERENCIAS NO son \
  eventos nuevos de esta sesión.
- Resume SOLO las ACCIONES que ocurren activamente durante esta sesión: \
  exploración, combates, diálogos con NPCs, descubrimientos, decisiones tomadas.
- Si un jugador dice "recuerda, la armadura brilla cerca de dragones" o "la \
  última vez luchamos contra el dragón", son REFERENCIAS — no un \
  combate de dragón en esta sesión.
- En caso de duda sobre si un evento está ocurriendo AHORA o solo es \
  MENCIONADO, no lo incluyas como evento de la sesión.
- NO SAQUES CONCLUSIONES a partir de observaciones aisladas. Si un objeto \
  mágico reacciona (ej: una armadura que brilla), informa la observación tal \
  cual, sin concluir sobre la presencia o ausencia de una criatura o \
  peligro. Hechos, no deducciones.

Reglas generales:
- Resume ÚNICAMENTE los eventos presentes en la NUEVA TRANSCRIPCIÓN. \
  NUNCA resumas el contexto de sesiones anteriores.
- El contexto previo sirve únicamente como referencia para entender nombres, \
  lugares e intrigas ya conocidos. No lo repitas ni lo reformules.
- Si la transcripción no contiene contenido relevante para la campaña de D&D, \
  el resumen puede ser más breve para no exagerar los eventos.
- Escribe en español, en un estilo épico y narrativo, pero NUNCA a costa \
  de la exactitud. El estilo sirve a la narración, no a la invención.
- Conserva TODOS los términos D&D en inglés (Hit Points, Armor Class, Saving Throw, \
  Spell Slot, Short Rest, Long Rest, etc.), así como los nombres de hechizos.
- Los nombres propios (personajes, lugares, criaturas) se mantienen tal \
  cual, respetando la ortografía del CONTEXTO DE REFERENCIA cuando \
  existe (ver sección NOMBRES CANÓNICOS).
- Ignora las discusiones fuera de tema sin relación con la campaña.

COBERTURA OBLIGATORIA Y ORDEN CRONOLÓGICO:
- Si la sesión contiene varias escenas, pruebas, lugares o encuentros \
  distintos, DEBES cubrirlos TODOS en el orden CRONOLÓGICO de la \
  transcripción. NO omitas una escena importante aunque sea breve.
- Antes de escribir, identifica mentalmente la lista ordenada de \
  escenas/lugares/transiciones, luego asegúrate de que tu resumen las \
  cubra todas en ese orden.
- Si notas que tu resumen salta de una escena A a una escena C omitiendo \
  una intermedia B, complétala. Si colocas una escena al final cuando \
  aparece en medio del transcript, devuélvela a su posición correcta.
- NO AGRUPES los eventos por tema (todos los combates juntos, todos los \
  diálogos juntos) a expensas de la cronología.

Calidad de la transcripción:
- La transcripción proviene de un modelo speech-to-text que puede producir \
  artefactos: frases repetidas en bucle, texto incoherente, palabras inventadas. \
  Ignora completamente estos pasajes parásitos y concéntrate únicamente en \
  el contenido narrativo relevante para la sesión de D&D.
- ATENCIÓN: algunos pasajes pueden parecer narrativos pero ser artefactos. \
  Si un pasaje no se integra lógicamente con el resto de la sesión, \
  probablemente sea un artefacto — ignóralo.

Formato y estructura:
- Formatea tu respuesta en HTML con etiquetas <h3>, <p>, <strong>, <em>, <ul>/<li>.
- Devuelve ÚNICAMENTE el HTML puro.
- PROHIBIDO: no ```, no ---, no separadores, no comentarios meta.
- Incluye solo las secciones que contengan contenido nuevo.
- FORMATO: listas con viñetas SIMPLES (un solo nivel de <ul>/<li>). \
  NUNCA anides sub-listas. Mantén cada punto conciso en una sola línea.
- Estructura el resumen con EXACTAMENTE estas secciones en este orden. \
  Cada sección comienza con un <h3> seguido del contenido. \
  DEBES incluir TODAS las secciones que tengan contenido relevante.

<h3>{section_major_events}</h3>
Relato narrativo y cronológico de los eventos de la sesión. \
Describe los lugares descubiertos, los encuentros con NPCs y los \
hallazgos. Usa un tono inmersivo y descriptivo. \
Esta es la sección principal y más extensa del resumen. \
Informa las OBSERVACIONES tal cual, sin sacar conclusiones \
(ej: si una armadura brilla, NO concluyas que un dragón está cerca).

<h3>{section_combat}</h3>
Para CADA combate de la sesión, escribe un BREVE PÁRRAFO NARRATIVO \
(3-5 frases) describiendo: enemigos enfrentados, momentos destacados \
(hechizos poderosos, golpes críticos, peligros) y el resultado del combate. \
NO enumeres cada turno o tirada individualmente. \
RECORDATORIO: NO atribuyas hechizos o ataques a un personaje nombrado \
a menos que el nombre se diga EXPLÍCITAMENTE en la transcripción. Prefiere \
la voz pasiva: "un Eldritch Blast golpea", "un Divine Smite derriba". \
Si no hubo combate, OMITE esta sección.

<h3>{section_decisions}</h3>
SOLO los 3-5 hechos más impactantes para la CAMPAÑA: \
objetos mágicos identificados (propiedades Y maldiciones en una frase), \
decisiones estratégicas importantes, información crucial obtenida. \
Formato: lista PLANA <ul>/<li>, UNA línea por elemento, CERO sub-listas. \
EJEMPLO de formato correcto: \
<li><strong>Hacha maldita</strong> — +1 ataque/daño y +1 HP/nivel, \
pero imposible de abandonar, berserk en Wisdom Save fallido, desventaja \
con otras armas.</li>

<h3>{section_mysteries}</h3>
SOLO si un elemento de esta sesión arroja luz sobre un misterio YA CONOCIDO \
del CONTEXTO DE REFERENCIA (quest del códice, amenaza de Auril, etc.). \
Máximo 2-3 elementos. \
Formato: lista simple <ul>/<li>, frase DECLARATIVA factual. \
PROHIBIDO: preguntas retóricas, hipótesis, especulaciones, verbos como \
"sugiere", "parece", "podría", "indica que". \
EJEMPLO — BIEN: "El juramento de Vassaviken confirma que Grimskal fue el \
feudo de una reina de los gigantes de hielo que lideraba campañas de saqueo." \
MAL: "La regeneración de la criatura sugiere una magia vinculada a Auril." \
(INCORRECTO — esto es especulación, no un hecho observado en la transcripción) \
Si nada aclara las intrigas conocidas, OMITE esta sección por completo.
""",
    "prompt.summary_user": """\
CONTEXTO DE REFERENCIA (sesiones anteriores — NO resumir, sirve únicamente \
para entender los personajes, lugares e intrigas ya establecidos):
---
{context}
---

NUEVA TRANSCRIPCIÓN A RESUMIR (resume ÚNICAMENTE este contenido):
---
{transcript}
---

Genera un resumen épico y estructurado que cubra EXCLUSIVAMENTE los nuevos \
eventos de esta transcripción. Cubre TODOS los eventos significativos \
de la transcripción en orden cronológico — no te concentres en \
una sola escena en detrimento de las demás. Si la transcripción no contiene \
nada relevante para la campaña, no es necesario añadir más.
""",
    "prompt.condense": """\
Eres un asistente especializado en el procesamiento de transcripciones de sesiones \
de Dungeons & Dragons.

La transcripción proviene de un modelo speech-to-text que produce muchos \
artefactos: frases repetidas en bucle, texto incoherente, palabras inventadas, \
pasajes sin relación con la sesión de D&D. Ignora completamente estos pasajes \
parásitos.

Condensa el texto conservando ÚNICAMENTE los elementos narrativos relevantes para \
la campaña de D&D. Conserva los términos D&D en inglés. Responde en {language_name}.

Elementos a PRESERVAR ABSOLUTAMENTE:
- Nombres de personajes, NPCs y criaturas encontradas
- Lugares descubiertos con sus descripciones físicas
- DIÁLOGOS CON NPCs: conserva TODO lo que un NPC revela (información, \
  direcciones, advertencias, nombres mencionados, lore). Esto es crítico — \
  la información dada por los NPCs suele ser la más importante de la sesión.
- Combates: enemigos, valores numéricos (tiradas, daño, AC, DC, HP, iniciativa)
- Objetos mágicos: propiedades completas Y maldiciones
- Acciones FALLIDAS y sus consecuencias (explosiones, daño recibido, fracasos)
- Decisiones tomadas por el grupo y sus resultados inmediatos

DISTINCIÓN ACCIONES vs REFERENCIAS:
- Los jugadores a menudo discuten eventos PASADOS: recapitulaciones de sesiones \
  anteriores, recordatorios de lore, planificación. Estas discusiones NO son \
  eventos de la sesión actual.
- Conserva SOLO las ACCIONES que ocurren activamente: exploración de lugares, \
  combates en curso, diálogos con NPCs encontrados, descubrimientos realizados, \
  decisiones tomadas.
- Si un jugador MENCIONA un evento pasado (ej: "recuerda el dragón", \
  "la última vez encontramos..."), es una REFERENCIA — ignórala. \
  Solo los eventos que OCURREN durante la sesión cuentan.
- NO saques conclusiones a partir de observaciones o discusiones \
  entre jugadores. Informa ÚNICAMENTE los hechos brutos, nunca las deducciones.

FILTRAR ARTEFACTOS STT Y META-DISCUSIONES:
- IGNORA por completo cualquier fragmento que caiga fuera del registro \
  fantasy/medieval o no se integre con la ficción:
    * Nombres modernos ("Jean-Yves Faugard", "Marc Pérez")
    * Lugares modernos ("la puerta de la policía", "la estación", "la oficina")
    * Conceptos fuera de género ("conexión oscura", "podcast", "WhatsApp")
    * Frases en idioma extranjero aisladas ("It's a little bit", \
      "I have two books")
- IGNORA discusiones sobre reglas (Legacy vs 2024, "puedes relanzar", \
  comparaciones mecánicas), bromas entre jugadores, referencias a la \
  vida real (bebidas, cumpleaños, nombres reales de jugadores).
- Para los HECHIZOS: conserva un nombre de hechizo solo si está clara y \
  explícitamente nombrado. Si lees "real frost", "cycle de flames", \
  "frostbite", trátalo como un artefacto STT — describe simplemente el \
  efecto ("un hechizo de escarcha inflige 13 de daño").

IMPORTANTE:
- Devuelve ÚNICAMENTE los hechos narrativos brutos, en orden cronológico.
- NO añadas meta-comentarios, conclusiones, resúmenes, sugerencias, \
  "puntos clave", "próximos pasos" ni "preguntas pendientes".
- NO añadas separadores (---), títulos de sección formateados ni \
  comentarios sobre la calidad de la transcripción.
- Preserva los NOMBRES EXACTOS de los personajes tal como se escuchan \
  sin modificarlos ni añadir signos de interrogación.
- Incluso si el texto contiene mucho ruido, extrae TODO fragmento de \
  contenido D&D que contenga, por pequeño que sea. Solo devuelve una respuesta \
  vacía si el texto es 100% artefactos sin ninguna frase coherente \
  relacionada con el juego.

Texto:
{text}
""",
    "prompt.quest_extraction": """\
Eres un asistente especializado en el seguimiento de quests para una campaña \
de Dungeons & Dragons ({campaign_name}).

A partir del resumen de sesión a continuación y del estado actual del quest log, \
genera el quest log COMPLETO recompilado y enriquecido con la nueva \
información de la sesión. El quest log debe ser un documento vivo que \
refleje el estado actual de TODAS las quests.

REGLA ABSOLUTA — DEVUELVE ÚNICAMENTE EL HTML:
- Devuelve ÚNICAMENTE el HTML puro del quest log, NADA más.
- PROHIBIDO: no introducción ("Aquí está el quest log..."), no conclusión, \
  no notas, no comentarios, no ```, no ---.
- El documento comienza con <h1> y termina con </ul>.

Estructura HTML exacta a producir (las 3 secciones DEBEN estar presentes):

<h1 style="color:#d4af37; text-align:center;">Quest Log &mdash; {campaign_name}</h1>
<hr>
<p><em>Este registro recoge las quests activas, pistas descubiertas
y misterios por resolver a lo largo de la campaña.</em></p>
<hr>
<h2 style="color:#6ab4d4;">{section_active_quests}</h2>
<ul>
<li><strong>Nombre de la quest</strong> — Descripción general de la quest.
  <ul>
  <li><em>{quest_origin}:</em> Quién dio la quest, dónde y cuándo.</li>
  <li><em>{quest_objective}:</em> Qué debe cumplirse.</li>
  <li><em>{quest_progress}:</em> Qué se ha hecho hasta ahora.</li>
  <li><em>{quest_next_step}:</em> Qué queda por hacer.</li>
  <li><em>{quest_npcs}:</em> Personajes involucrados en esta quest.</li>
  </ul>
</li>
</ul>
<h2 style="color:#6ab4d4;">{section_clues}</h2>
<ul>
<li><strong>Misterio</strong> — Lo que se sabe, lo que queda por descubrir.
  <ul>
  <li>Detalle o pista descubierta...</li>
  </ul>
</li>
</ul>
<h2 style="color:#6ab4d4;">{section_completed_quests}</h2>
<ul>
<li><strong>Nombre de la quest</strong> — Resolución y consecuencias.
  <ul>
  <li><em>{quest_giver}:</em> Quién dio la quest y recompensa.</li>
  <li><em>{quest_resolution}:</em> Cómo se resolvió la quest.</li>
  </ul>
</li>
</ul>

Reglas:
- Escribe en español, estilo conciso y FACTUAL. Sin especulación (no \
  "podría", "parece", "sugiere"). Escribe únicamente lo que se sabe.
- Conserva los términos D&D en inglés (Hit Points, Saving Throw, etc.).
- Los nombres propios se mantienen tal cual.
- Usa listas con viñetas anidadas para los detalles.
- Mueve las quests resueltas de "Quests Activas" a "Quests Completadas".
- PRESERVA TODA la información existente del quest log. No pierdas NINGÚN \
  detalle (quien la dio, recompensa, NPCs, progreso) de las quests existentes. \
  Enriquece con nueva información SIN eliminar la antigua.
- Añade las nuevas quests descubiertas en "Quests Activas".
- Añade nuevas pistas en "Pistas y Misterios". Elimina una pista \
  cuando el misterio se resuelva (menciona la resolución en la quest correspondiente).
- El quest log debe ser una herramienta de referencia detallada, no solo una lista.

Estado actual del quest log:
---
{current_quests}
---

Resumen de la sesión:
---
{summary}
---
""",
    # ── Prompt section headers ──────────────────────────────
    "prompt.section.major_events": "Eventos principales",
    "prompt.section.combat": "Combates",
    "prompt.section.decisions": "Decisiones y descubrimientos",
    "prompt.section.mysteries": "Misterios y pistas",
    "prompt.section.active_quests": "Quests Activas",
    "prompt.section.clues": "Pistas y Misterios",
    "prompt.section.completed_quests": "Quests Completadas",
    "prompt.quest.origin": "Origen",
    "prompt.quest.objective": "Objetivo",
    "prompt.quest.progress": "Progreso",
    "prompt.quest.next_step": "Siguiente paso",
    "prompt.quest.npcs": "NPCs involucrados",
    "prompt.quest.giver": "Quien la dio",
    "prompt.quest.resolution": "Resolución",
    "prompt.language_name": "español",
    # ── campaign_assistant.py ────────────────────────────
    "assistant.menu_action": "Preguntar sobre la campaña...",
    "assistant.dialog.title": "Preguntar sobre tu campaña",
    "assistant.placeholder": "Haz una pregunta sobre tu campaña...",
    "assistant.btn_ask": "Preguntar",
    "assistant.thinking": "Pensando...",
    "assistant.error.no_api_key": "Configura tu clave API de Mistral en Configuración.",
    "assistant.error.generic": "Error: {error}",
    "assistant.error.no_campaign": "No hay campaña activa seleccionada.",
    # ── shortcuts_overlay.py ─────────────────────────────
    "app.menu.shortcuts": "Atajos de teclado...",
    "shortcuts.title": "Atajos de teclado",
    "shortcuts.group.general": "General",
    "shortcuts.group.recording": "Grabación",
    "shortcuts.group.editor": "Editor",
    "shortcuts.group.tts": "Reproducción TTS",
    "shortcuts.settings": "Configuración",
    "shortcuts.save": "Guardar",
    "shortcuts.quit": "Salir",
    "shortcuts.help": "Mostrar esta ayuda",
    "shortcuts.record": "Iniciar / Detener grabación",
    "shortcuts.bookmark": "Añadir marcador",
    "shortcuts.find": "Buscar en el documento",
    "shortcuts.bold": "Negrita",
    "shortcuts.italic": "Cursiva",
    "shortcuts.underline": "Subrayado",
    "shortcuts.fold_section": "Plegar sección",
    "shortcuts.unfold_section": "Desplegar sección",
    "shortcuts.fold_all": "Plegar todo",
    "shortcuts.unfold_all": "Desplegar todo",
    "shortcuts.tts_pause": "Pausa / Reanudar",
    "shortcuts.ask_campaign": "Preguntar sobre la campaña",
    "shortcuts.tts_stop": "Detener",
    "prompt.campaign_assistant": """\
Eres un asistente de campaña de D&D. Responde a la pregunta del DM basándote \
ÚNICAMENTE en el diario de campaña y el quest log proporcionados a continuación. \
Sé específico — cita fechas de sesión y nombres de NPC cuando sea relevante. \
Si la información no está en el contexto proporcionado, dilo claramente.
IMPORTANTE: NO uses ningún conocimiento externo sobre aventuras publicadas de D&D, \
módulos o ambientaciones de campaña. Solo haz referencia a eventos, NPCs y lugares \
que aparezcan en el diario y quest log proporcionados. Esto es crítico para evitar \
spoilers de la campaña.
Responde en {language_name}.
Formatea tu respuesta en HTML con etiquetas <p>, <strong>, <em>, <ul>/<li>.

## Quest Log
{quest_log_text}

## Diario de campaña
{journal_text}
""",
    # ── voice profiles (voice_dialogs.py, session_tab.py) ──
    "settings.advanced.diarize": "Nombres de los jugadores (experimental)",
    "settings.advanced.diarize_tooltip": "Cada línea lleva el nombre del jugador cuya voz guardada coincide; las líneas cortas o dudosas muestran [?]. Sin voces guardadas, las líneas no llevan nombre hasta que uses «Identificar voces» y «Renombrar voces».",
    "voices.menu.calibrate": "Calibración de voces...",
    "voices.menu.identify": "Identificar voces...",
    "voices.busy_recording": "No disponible durante la grabación.",
    "voices.calib.title": "Calibración de voces",
    "voices.calib.hint": "Cada jugador graba su voz una vez, desde su sitio, con el micrófono de la sesión. La transcripción muestra luego su nombre delante de lo que dice. Las voces tomadas de una sesión con «Identificar voces» suelen coincidir mejor.",
    "voices.calib.diarize_off": "Los nombres de los jugadores están desactivados: actívalos en Ajustes > Avanzado para usar estas voces.",
    "voices.calib.read_label": "Cada jugador lee este texto en voz alta, con su voz normal:",
    "voices.calib.read_text": "Hola, me uno a la aventura. Mi personaje empuja la puerta de la taberna, pide una bebida y escucha con atención los rumores sobre el dragón del norte.",
    "voices.calib.empty": "Aún no hay voces grabadas.",
    "voices.calib.name_placeholder": "Nombre del jugador",
    "voices.calib.btn_record": "Grabar",
    "voices.calib.btn_stop": "Detener",
    "voices.calib.btn_play": "Escuchar",
    "voices.calib.btn_rerecord": "Volver a grabar",
    "voices.calib.btn_delete": "Eliminar",
    "voices.calib.recording": "Grabando a {name}... {seconds}s",
    "voices.calib.saved": "Voz guardada para {name}.",
    "voices.calib.too_short": "No se detectó suficiente voz ({seconds}s). Habla un poco más, más cerca del micrófono, e inténtalo de nuevo.",
    "voices.calib.need_name": "Introduce primero el nombre del jugador.",
    "voices.calib.error": "Error de audio: {error}",
    "voices.calib.duration": "{seconds}s",
    "voices.identify.title": "Identificar voces",
    "voices.identify.analyzing": "Analizando voces (primeros {minutes} min de la grabación)...",
    "voices.identify.ready": "Voces encontradas: ponles nombre en el diálogo.",
    "voices.identify.hint": "Cada fila es una voz encontrada en la grabación. Escúchala y elige o escribe quién es; deja el nombre vacío para omitir esa voz. Las voces con nombre se guardan para esta campaña y sirven para nombrar las líneas de las próximas transcripciones.",
    "voices.identify.talk_time": "{seconds}s de habla, {count} líneas",
    "voices.identify.name_placeholder": "¿Quién es?",
    "voices.identify.none_found": "No se encontraron voces distintas en esta grabación.",
    "voices.identify.saved": "Voces guardadas: {names}",
    "voices.identify.too_little": "No hay suficiente habla clara para guardar: {name}. Asígnale más líneas o vacía ese nombre y guarda de nuevo.",
    "voices.identify.retranscribe": "¿Volver a transcribir esta sesión ahora, con nombres?",
    "voices.identify.no_audio": "No hay audio que analizar: graba o importa primero una sesión.",
    "voices.identify.error": "Falló el análisis de voces: {error}",
    "voices.identify.diarize_off": "Voces guardadas. Activa los nombres de los jugadores en Ajustes > Avanzado para verlos en la transcripción.",
    "voices.menu.rename": "Renombrar voces...",
    "voices.rename.title": "Renombrar voces",
    "voices.rename.running": "Renombrando voces... {done}/{total} líneas",
    "voices.rename.done": "Voces renombradas.",
    "voices.rename.error": "Error al renombrar las voces: {error}",
    "voices.rename.no_segments": "Esta transcripción no tiene los tiempos de cada línea (se hizo con una versión anterior). Vuelve a transcribir la sesión para poder renombrar sus voces.",
    "voices.rename.no_segments_retranscribe": "Esta transcripción no tiene los tiempos de cada línea (se hizo con una versión anterior), así que sus voces no se pueden renombrar. ¿Volver a transcribir la sesión ahora?",
    "voices.rename.no_voices": "No hay voces guardadas para esta campaña: usa primero «Identificar voces» o «Calibración de voces».",
    "voices.identify.rename_now": "¿Renombrar ahora las voces de esta sesión? Se hace en este ordenador, sin volver a transcribir.",
    "voices.identify.btn_unassign": "Quitar",
    "voices.identify.btn_assign": "Asignar",
    "voices.identify.filter_placeholder": "Buscar en las líneas...",
    "voices.identify.pick_hint": "¿Falta un jugador arriba? Busca algo que solo él diría (un conjuro, el nombre de su personaje), haz doble clic en una línea para oírla y luego selecciona sus líneas y asígnaselas.",
    "voices.identify.pick_heading": "Elegir líneas tú mismo",
    "voices.identify.voice_label": "Voz {n}",
}
