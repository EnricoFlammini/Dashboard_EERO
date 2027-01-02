# Changelog - eero Custom Dashboard & Management Suite

Tutte le modifiche rilevanti, i miglioramenti e le correzioni di bug apportate al progetto sono documentate in questo file.

Il formato è basato su [Keep a Changelog](https://keepachangelog.com/it/1.0.0/) e aderisce al versionamento semantico.

## [1.8.4] - In sviluppo
### Nuovo Stile: Colori, Caratteri e Icone
* **Colori e caratteri (`tokens.css`, `web-app-bridge.css`, `tailwind-colors.js`):** Nuova palette blu e ambra per tema chiaro e scuro, definita in un solo file. Il testo usa Inter, i valori tecnici JetBrains Mono, su tutti i sistemi.
* **Icone (`icon_sprite.html`):** Icone disegnate per l'app, a linee con nodi e un punto ambra, al posto di quelle standard e degli emoji. Le azioni comuni (cerca, modifica, elimina) usano Lucide. Ogni icona è definita una sola volta e richiamata per nome (`tests/test_icon_sprite.py`).
* **Logo:** Nuovo logo nell'intestazione, nella vista kiosk, nella scheda del browser e nell'app installata sul telefono. Il nome dell'app non cambia.
* **Leggibilità:** Link e parole in evidenza di changelog e diagnosi sono ora leggibili anche con il tema chiaro.

### App Nativa Windows (Issue #126)
* **Icona e finestra (`desktop/windows`):** La dashboard gira su Windows 10 e 11 senza Docker. L'icona accanto all'orologio mostra lo stato della rete con gli stessi colori e forme dell'app Mac; la finestra usa WebView2 (o il browser, se manca). Menu in inglese e italiano con riavvio del backend, controllo aggiornamenti e avvio automatico. Una seconda apertura mostra la finestra già aperta.
* **Più vicina all'app Mac (`desktop/windows`):** Una sola copia aperta, la più recente; finestra adattata allo schermo, con dimensione, posizione e zoom ricordati; `Ctrl +`, `Ctrl -`, `Ctrl 0` e `Ctrl R`; stato aggiornato subito dopo la sospensione; versione in «Informazioni». Confronto con l'app Mac in `desktop/windows/SPEC.md`.
* **Installer (`installer.iss`, `eero-dashboard.spec`):** Installazione per il solo utente, senza password di amministratore. I dati restano in `%APPDATA%\eero-dashboard`. Non è ancora firmato.
* **Compilazione e prova automatica (`desktop.yml`):** GitHub compila l'app su Windows, la avvia, controlla pagina, icona e arresto del backend, poi prova l'installer (`tests/test_issue_126_windows_shell.py`).
* **Backend su Windows (`launcher.py`, `enrichment_service.py`):** MQTT e la ricerca dei MAC in rete ora funzionano insieme su Windows, e una porta occupata viene riconosciuta.

### App Nativa macOS (barra dei menu) & Launcher Backend Condiviso (Issues #126, #127)
* **Launcher condiviso e token per avvio (`desktop/backend/launcher.py`, `app/services/desktop_token.py`):** Il backend si lega solo a `127.0.0.1`, riusa la porta scelta al primo avvio (le preferenze della UI sono nel `localStorage`, legato alla porta), stampa la porta su stdout e termina se la shell si chiude. Con `EERO_DESKTOP_TOKEN` impostato ogni richiesta richiede il token (header o cookie HttpOnly); `GET /api/health` resta pubblico. Senza la variabile non cambia nulla (container, esecuzione da sorgente).
* **Shell nativa macOS in Swift (`desktop/macos`):** Icona nella barra dei menu a forma di unità eero con badge di stato (verde / giallo / rosso / grigio, con forme diverse), tre stili icona selezionabili, finestra dimensionata sullo schermo con zoom, Avvio al login, About, Riavvia backend. Anteprima non firmata; guida in `docs/desktop-macos.md`.
* **Icona nel Dock opzionale e `⌘Q` sicuro (`desktop/macos`):** Voce di menu «Mostra nel Dock» (attiva di default; spenta resta solo l'icona nella barra dei menu). `⌘Q` chiude solo la finestra: l'app si chiude soltanto dalla voce «Esci» del suo menu.
* **Avvio silenzioso (`desktop/macos`):** Se eero è già connesso, l'app parte solo nella barra dei menu e non apre la finestra; la finestra si apre da sola solo se serve accedere o se il backend non parte o se il login eero salvato è scaduto (l'app attende il primo aggiornamento del backend prima di decidere).
* **Riavvio automatico del backend e risveglio del Mac (`desktop/macos`):** Se il backend si ferma da solo, l'app lo riavvia (fino a 3 volte, dopo 1, 5 e 15 secondi; un backend rimasto attivo per oltre 60 secondi ottiene un nuovo margine); se continua a fermarsi, apre la finestra con un messaggio e resta «Riavvia backend». Al risveglio del Mac lo stato viene letto subito e poi ogni 5 secondi per 45 secondi.
* **Lingue, icona dell'app e risorse condivise (`desktop/macos`, `desktop/assets`):** Interfaccia della shell in inglese e italiano (segue la lingua del Mac; il backend riceve `DASHBOARD_LANG`), icona dell'app originale, e generatore unico di icone (`.icns`, `.ico`, PNG per la tray) riutilizzabile dall'app Windows.
* **App Mac autonoma e `.dmg` (`desktop/macos`, `desktop.yml`):** Il backend è incluso nell'app «eero Dashboard», senza Python né codice sorgente. La CI crea il `.dmg` per Apple Silicon e, senza garanzie, per Intel. Non è ancora firmata.
* **«Resta connesso» già attivo nelle app desktop (`local_auth.py`, `auth.js`):** Nelle app Mac e Windows la casella «Resta connesso / Ricordami» è già selezionata al primo accesso e dopo ogni disconnessione, e resta visibile per poterla togliere su un computer condiviso. La durata è quella impostata nelle Impostazioni (7, 30, 90 o 365 giorni). Docker, NAS e le altre installazioni non cambiano.
* **«Controlla aggiornamenti», scorciatoia globale e orario dell'ultimo controllo (app Mac):** Il menu apre la pagina aggiornamenti della dashboard, ha una scorciatoia globale opzionale (⌃⌥⌘E) e mostra quando è stato fatto l'ultimo controllo; al primo avvio l'app spiega che vive nella barra dei menu e propone «Apri al login».
* **«Modifiche recenti» e badge nel Dock (app Mac):** Il menu elenca gli ultimi cambi di stato con l'ora e il motivo; con l'icona nel Dock attiva, un «!» compare finché lo stato è giallo o rosso.
* **«Copia diagnostica» e conferma prima di riavviare (app Mac):** Il menu ha la voce «Copia diagnostica», che copia negli appunti versione, porta e stato senza token, password né nome della rete. «Riavvia backend» chiede conferma e avvisa se è in corso un test di velocità.
* **Guida macOS: stato dei test (`docs/desktop-macos.md`):** Nuova sezione «Where this stands» con cosa è già provato (test automatici, CI Apple Silicon e Intel, prova a mano su Mac con due schermi) e cosa no (scaricamento del `.dmg` dal browser, notifiche e MQTT, ripristino backup, Mac Intel reale, firma).
* **Finestra «Informazioni» più formale (app Mac):** Mostra copyright, licenza MIT, il link al progetto e un avviso chiaro: software indipendente, non affiliato, approvato né sponsorizzato da Amazon o eero; eero è un marchio di Amazon.com, Inc. o delle sue affiliate.
* **Icona dell'app uguale al nuovo logo (`desktop/assets`):** L'icona dell'app Mac (e Windows) è ora il logo della dashboard 1.8.4 (tessera blu, rete bianca, centro ambra), generato dallo stesso script delle icone di stato.
* **Notifiche di stato opzionali (app Mac, `StatusNotifier.swift`):** Voce di menu «Notifica i cambi di stato», spenta di default; macOS chiede il permesso la prima volta. Un banner quando la connessione peggiora e quando torna normale. Regole semplici e condivise con l'app Windows: un livello conta solo dopo due controlli di seguito, all'avvio non si notifica mai, «di nuovo a posto» solo dopo un avviso di problema.
* **Scheda aggiornamenti sulle app desktop (`updates_section.html`, `update_modal.html`):** Nelle app Mac e Windows la scheda non mostra più socket Docker né il comando da terminale, ma il pulsante «Scarica la nuova versione da GitHub» (nove lingue). Docker e NAS non cambiano.
* **Numero di build (app Mac):** Una build di rilascio (`DESKTOP_RELEASE=1`, o «Release build» nel workflow) mostra lo stesso `BUILD_NUMBER` dell'immagine Docker; le altre mostrano il numero di commit e la dicitura «build di prova». L'ordine che decide quale copia resta aperta usa sempre il numero di commit.
* **Una sola copia aperta (`InstancePolicy.swift`):** Se si aprono più copie dell'app Mac, resta la più recente e le altre si chiudono da sole.
* **Test e CI (`desktop/backend/smoke_test.py`, `.github/workflows/desktop.yml`, `AGENTS.md`):** Smoke test del contratto (avvio, health, token, riuso porta, arresto), test Swift e controllo formato, workflow separato dall'immagine Docker.

## [1.8.3 Build 2] - In sviluppo
### Campioni del Segnale Cancellati per Errore (Issue #238)
* **Pulizia all'uscita di un dispositivo (`app/services/db.py`):** Quando un dispositivo si scollegava, la dashboard cancellava tutti i suoi campioni deboli (sotto -75 dBm) della giornata UTC invece dei soli ultimi 5 minuti. Ora toglie solo gli ultimi 5 minuti. Lo stesso confronto tra date è stato corretto nello storico del segnale, nella copertura mesh, nelle anomalie IoT e nelle statistiche degli speed test, che potevano includere alcune ore in più (`tests/test_issue_238_signal_cutoff.py`).

## [1.8.3 Build 1]
### Pi-hole: Pulizia dei Record Obsoleti (Issue #99)
* **Registro dei record creati (`app/services/dns_manager.py`):** La dashboard ricorda quali record ha creato in ogni Pi-hole (v5 e v6) e toglie quelli che non servono più: subito se l'indirizzo è passato a un altro dispositivo, dopo 24 ore se il dispositivo è sparito dall'elenco eero. I record creati a mano, quelli già presenti e quelli creati prima di questa versione non vengono toccati (`tests/test_issue_99_pihole_stale_records.py`).
* **Opzioni non salvate:** Le caselle "Potatura indirizzi" ed "Escludi IPv6" delle istanze DNS non venivano salvate e tornavano al valore di base. Ora vengono salvate e rispettate.

### Durata dell'Accesso Configurabile (Issue #198)
* **Scelta dell'amministratore (`local_auth.py`, `db.py`, `automations_section.html`, 9 lingue):** "Resta connesso" può durare 7, 30, 90 o 365 giorni (`POST /api/auth/local/session-length`). Vale dal login successivo.

### Dashboard sotto un Sottopercorso, per Home Assistant Ingress (Issue #123)
* **Percorsi (`app/main.py`, `utils.js`, `app.js`, `index.html`, `kiosk.html`):** La dashboard legge `X-Forwarded-Prefix` (o `X-Ingress-Path` nelle versioni meno recenti di Home Assistant) e usa quel prefisso per pagine, script, immagini e chiamate `/api`. È il primo passo per l'add-on di Home Assistant e vale anche per altri reverse proxy che inviano `X-Forwarded-Prefix`. Alla radice non cambia nulla (`tests/test_issue_123_ingress.py`).

### Notifiche Tagliate sul Telefono (Issue #220)
* **Pannello della campanella (`header.html`):** Sugli schermi stretti il pannello usciva dal bordo sinistro e i testi erano tagliati. Ora occupa la larghezza dello schermo (`tests/test_issue_220_mobile_alerts.py`). Un nome di rete lungo non finisce più sotto la campanella.

### App per Home Assistant, in Prova (Issue #123)
* **Pacchetto (`deploy/home-assistant`):** La dashboard si apre dal menu di Home Assistant OS. Solo Home Assistant può raggiungerla (`EERO_INGRESS_ONLY`), i dati sono nella cartella privata dell'app e finiscono nei backup. L'opzione `mqtt` usa da sola il broker di Home Assistant. Per ora si installa come app locale.
* **Cartella dati (`entrypoint.sh`):** I permessi vengono sistemati sulla cartella indicata da `DATA_DIR`, non solo su `/app/data` (`tests/test_issue_123_ha_app.py`).

### Contatore delle Chiamate al Cloud eero
* **Esito per tipo di chiamata (`app/services/api_health.py`):** La dashboard conta le chiamate al cloud eero riuscite, rifiutate, limitate o senza risposta, per 90 giorni e senza salvare ID o indirizzi MAC. Se una chiamata che funzionava viene rifiutata tre volte di seguito, lo scrive nei log e la segnala come "Non funziona più" (`tests/test_eero_api_health.py`).
* **Riquadro nella sezione Log (`automations_section.html`, 9 lingue):** Riepilogo degli ultimi 7 giorni, da copiare nelle segnalazioni. `GET /api/system/logs/eero-api`.
* **Log vuoti aprendo la pagina dal link:** Aprendo direttamente `/settings/controls` la sezione Log restava vuota fino al clic su Aggiorna. Ora si carica da sola.

### Controllo Notturno delle API eero
* **Script a parte (`scripts/eero_api_check.py`):** Una volta a notte legge le API eero usate dalla dashboard e avvisa se una smette di rispondere, o se un campo sparisce o cambia tipo. Dopo l'accesso fa solo letture. Si usa sul proprio server con un secondo account eero invitato come amministratore, e l'avviso contiene solo nomi di chiamate e campi (`tests/test_eero_api_check.py`).

### Registro delle Interruzioni Internet (Issue #163)
* **Controlli locali (`app/services/outage_monitor.py`):** Ogni 30 secondi la dashboard prova a collegarsi a tre indirizzi pubblici, senza usare le API eero. Due errori di seguito aprono un'interruzione, salvata in `metrics.db` con inizio, fine e causa (provider o rete di casa) e conservata per almeno un anno. Se il cloud eero risponde, o se i controlli non hanno mai funzionato perché bloccati da un firewall, non viene registrato nulla.
* **Statistiche ed esportazione (`analytics_section.html`, `export_section.html`, 9 lingue):** Nuovo riquadro sotto il report SLA con disponibilità, numero, durata totale e interruzione più lunga a 7 o 30 giorni. `GET /api/analytics/outages` ed esportazione CSV/JSON (`outages`).
* **Configurazione:** `OUTAGE_CHECK_TARGETS` cambia gli indirizzi o, con `off`, disattiva i controlli (`tests/test_issue_163_outage_log.py`).

### Installer Proxmox Confermato (Issue #119)
* **Guida (`deploy/proxmox/README.md`, `README.md`):** @chrisheinonen e @1joneselliot hanno provato installazione e aggiornamento su Proxmox VE 9.2, in container Debian 12 e 13. Tolta l'indicazione "beta" e aggiunta l'installazione di `curl`, che nei container nuovi può mancare.

## [1.8.2 Build 18] - 2026-12-31
### Gestione delle Sessioni degli Utenti Locali
* **Sessioni e account (`db.py`, `users.py`):** Quando un amministratore disattiva un utente o ne cambia la password, le sessioni aperte di quell'utente si chiudono subito. Chi cambia la propria password resta collegato sul dispositivo che sta usando.
* **Ultimo amministratore:** L'ultimo amministratore attivo non può essere disattivato, oltre a non poter essere declassato o eliminato (`tests/test_v182_user_sessions.py`). Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b18`.

## [1.8.2 Build 17] - 2026-12-30
### Permessi di Operatori e Viewer: Profili e Altre Funzioni
* **Permessi dedicati ai profili (`auth_service.py`, `profiles.py`, 9 lingue):** In Impostazioni > Utenti ci sono due nuovi interruttori, "Visualizzazione Profili" e "Gestione Profili" (creare, rinominare, eliminare, assegnare dispositivi). Prima la pagina Profili funzionava solo per gli Admin. La pausa di un profilo resta legata al permesso di pausa.
* **Permessi mancanti:** Nell'elenco compaiono anche regole in sola lettura, rete ospiti, stato DNS, modifica dei dispositivi, pianificazioni e speed test, richiesti dalle API ma mai concedibili. Fanno parte dei preset Operatore e, per la sola visualizzazione, Viewer. Agli utenti già creati vanno attivati una volta.
* **Permessi impliciti (`dependencies.py`, `auth.js`):** Chi può gestire profili, regole o rete ospiti può anche vederli. Pagina e server usano lo stesso elenco.
* **Pagina Profili (`profiles_section.html`):** Senza permesso scrive che manca l'accesso, invece di "Nessun profilo trovato" (`tests/test_v182_operator_permissions.py`).
* **Menu (`sidebar.html`, `mobile_drawer.html`):** La voce Profili compare solo a chi può vedere o gestire i profili. Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b17`.

## [1.8.2 Build 16] - 2026-12-30
### Crediti dei Contributori Aggiornati
* **Finestra Informazioni (`about_modal.html`, 9 lingue):** Riscritte tutte le note sui contributori, confrontate una per una con le issue e le PR su GitHub. Erano ferme a versioni precedenti e alcune traduzioni automatiche erano sbagliate. Aggiunte le schede di @richlilly2004, @lnlyssg, @onefish2, @tekzer0, @mrtekkid e @XprofQ. Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b16`.
* **`README.md`:** Stesse note in inglese e italiano, con i contributi della 1.8.2 (#182, #197, #198, #203) e i numeri corretti: la segnalazione #104 è di @jpatchMC, gli avvisi di sicurezza di @carbones73 sono 6 anche nella parte inglese.
* **`docker-compose.yml`:** Le variabili `MQTT_*`, `DISCORD_*`, `PUSHOVER_*`, `DAILY_DIGEST_HOUR`, `EERO_RUNTIME` e `RETENTION_*` erano descritte in `README.md` e `.env.example`, ma non arrivavano al container. Ora vengono passate, con gli stessi valori predefiniti di prima.

## [1.8.2 Build 15] - 2026-12-27
### Revisione di Documentazione, Manuale e FAQ
* **Credenziali dei servizi (`manual/08_troubleshooting.md`, `manual/05_device-details.md`, 9 lingue):** Il manuale in italiano e inglese diceva che le credenziali DNS sono cifrate, ma sono salvate in chiaro in `metrics.db`. Testo corretto, con l'invito a proteggere la cartella `./data` e a non scrivere password nelle note.
* **Manuale (9 lingue):** Nuova FAQ sulla durata dell'accesso locale (#198); `WIDGET_TOKEN` indicato anche per `/metrics` e il widget con `REQUIRE_LOCAL_AUTH=true`; liste richiudibili (#203), elenchi con i soli dispositivi senza profilo, durata personalizzata fino a 7 giorni e installazione senza Docker.
* **Guide di installazione:** Proxmox, Unraid e Synology indicati come beta. La guida Unraid spiega l'installazione manuale, perché il template non è ancora in Community Applications; quella Synology non dice più che il pulsante di aggiornamento non è supportato.
* **`README.md` e `.env.example`:** Rimossi i collegamenti a `ROADMAP.md`, corrette lingue, utente del container e valori predefiniti, aggiunte le variabili mancanti (`WATCHTOWER_URL`, `WATCHTOWER_TOKEN`, `API_DOCS`, `CORS_ORIGINS`).
* **Piè di pagina e finestra Informazioni (9 lingue):** Citano anche Linux e NAS, non solo Docker; corrette alcune traduzioni sbagliate. Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b15`.

## [1.8.2 Build 14] - 2026-12-23
### Port Forwarding & Prenotazioni DHCP Richiudibili (Issue #203)
* **Liste richiudibili (`automations_section.html`, `automations.js`):** In Impostazioni le liste delle regole di port forwarding e delle prenotazioni DHCP partono chiuse, con il numero di voci visibile, così non spingono in basso il resto della pagina. Un clic le apre con altezza massima e scorrimento interno; la scelta viene ricordata nel browser. Una ricerca le apre da sola (`tests/test_issue_203_rules_hub.py`). Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b14`.

## [1.8.2 Build 13] - 2026-12-23
### Durata della Sessione di Login (Issue #198)
* **Rinnovo durante l'uso (`app/services/db.py`, `app/routers/dependencies.py`, `app/main.py`):** La sessione scadeva sempre 7 giorni dopo il login (1 giorno senza "Resta connesso"), anche usando la dashboard ogni giorno. Ora si rinnova mentre la dashboard è in uso e scade solo dopo 7 giorni (o 1) senza aprirla, con un nuovo login richiesto al massimo ogni 90 giorni. Nuova colonna `duration_days` in `user_sessions`, aggiunta da sola all'avvio (`tests/test_issue_198_session_renewal.py`).
* **Opzione "Mai" più chiara (`automations_section.html`, 9 lingue):** Una nota spiega che riguarda solo l'uscita per inattività. Corrette anche traduzioni sbagliate nella stessa sezione e nel login (polacco, greco, tedesco, olandese). Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b13`.

## [1.8.2 Build 12] - 2026-12-23
### Fix aggiornamento 1-click via Watchtower (Issue #121)
* **Token e percorso (`app/services/updater.py`, `app/config.py`):** il trigger Watchtower ora invia `Authorization: Bearer <WATCHTOWER_TOKEN>` (nuova variabile, da far coincidere con `WATCHTOWER_HTTP_API_TOKEN`) e aggiunge `/v1/update` quando `WATCHTOWER_URL` contiene solo host e porta; prima Watchtower rispondeva 401/404.
* **Solo Admin (`app/routers/system.py`):** `POST /api/system/update/trigger` richiede il ruolo Admin (`__admin__`) invece di `action_manage_rules`.
* **Tag e digest (`app/services/updater.py`):** l'aggiornamento tiene traccia del tag in esecuzione (`EERO_IMAGE_TAG` o ispezione del Docker socket) invece di assumere `:latest` e `update_available` considera anche il digest dell'immagine su Docker Hub (un `:test`/`:latest` ricostruito con la stessa versione viene rilevato).
* **Conferma dopo il riavvio:** `update_status.json` in `DATA_DIR` registra la richiesta e all'avvio la chiude come `updated`/`unchanged`; esposto in `GET /api/system/update/status` e come `last_update` in `/api/system/update/check`.
* **Richiesta interrotta dal riavvio:** Watchtower risponde solo dopo aver ricreato il container (cioè il dashboard stesso); timeout o connessione chiusa dopo l'invio sono ora trattati come "aggiornamento avviato" e non come errore. Verificato con Watchtower reale (`nickfedor/watchtower`) su Rancher Desktop: build 6 → 7, stato `updated`.
* **Compose:** `WATCHTOWER_TOKEN` aggiunto a `docker-compose.yml`, `docker-compose.dev.yml` e `deploy/synology/docker-compose.yml`; test in `tests/test_issue_121_watchtower_updater.py`.

### Aggiornamento In-App: Pulsante Non Più Bloccato & Socket Docker
* **Pulsante "in corso" (`app/services/updater.py`, `diagnostics.js`):** Se Watchtower non trova un'immagine nuova la dashboard non si riavvia, e il pulsante restava bloccato su "aggiornamento in corso" fino al riavvio manuale. Ora si sblocca da solo dopo 5 minuti. Se Watchtower rifiuta la richiesta (es. token sbagliato) compare l'errore, invece del messaggio "aggiornamento completato".
* **Docker socket (`app/services/updater.py`, `update_modal.html`, 9 lingue):** Con il solo socket montato la dashboard scaricava la nuova immagine ma riavviava il container con quella vecchia, senza aggiornarsi. Ora l'aggiornamento con 1 clic è disponibile solo con Watchtower; negli altri casi viene mostrato il comando da eseguire. Il socket resta utile per riconoscere tag e digest dell'immagine in uso.
* **Guida Synology (`deploy/synology/`):** L'esempio Watchtower indica anche `WATCHTOWER_TOKEN` e usa il fork mantenuto `nickfedor/watchtower` (`tests/test_v182_b12_updater.py`). Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b12`.

## [1.8.2 Build 11] - 2026-12-22
### Profili: da Assegnare Solo i Dispositivi Senza Profilo
* **Lista "Assegna dispositivi" e form "Nuovo Profilo" (`devices.js`, `profiles_section.html`):** Elencano solo i dispositivi che non appartengono a nessun profilo; prima comparivano anche quelli già assegnati ad altri. Per spostare un dispositivo lo si toglie dal profilo attuale. Se non resta nulla da assegnare compare un messaggio.
* **Profilo mostrato nell'elenco dispositivi (`app/services/poller.py`):** Con eero collegato il profilo di ogni dispositivo viene solo da eero anche qui. Il poller dava ancora precedenza alle vecchie assegnazioni salvate nel database locale, che avrebbero nascosto o mostrato dispositivi sbagliati nella lista (`tests/test_v182_b11_unassigned_picker.py`). Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b11`.

## [1.8.2 Build 10] - 2026-12-22
### Fix Assegnazione Profili: Lista Dispositivi del Profilo
* **Modifica sul profilo invece che sul dispositivo (`app/services/eero/devices.py`):** In collaudo eero ha risposto `200 OK` ma ha ignorato `{"profile": ...}` sul dispositivo, sia sulla 2.3 sia sulla 2.2 (la Build 9 lo ha segnalato correttamente invece di fingere). Ora la dashboard legge il profilo, aggiunge o toglie il dispositivo e riscrive l'elenco completo con `PUT /networks/{id}/profiles/{id}` e `{"devices": [{"url": ...}]}`, lo stesso formato che eero chiede alla creazione (`devices[0].url`). Prova prima la 2.3, poi la 2.2, e conferma solo se eero riporta il dispositivo nell'elenco. La modifica sul dispositivo resta come seconda strada; l'errore mostra entrambi i tentativi (`tests/test_v182_b9_profile_assign.py`). Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b10`.

## [1.8.2 Build 9] - 2026-12-22
### Fix Assegnazione Dispositivi ai Profili su eero Cloud Reale
* **Assegnazione verificata (`app/services/eero/devices.py`, 9 lingue):** Sul cloud eero reale l'assegnazione di un dispositivo a un profilo veniva salvata solo nel database locale, mentre le chiamate a eero andavano su endpoint inesistenti e senza controllare la risposta: la dashboard mostrava dispositivi in un profilo che nell'app eero risultava vuoto. Ora l'assegnazione usa `PUT /networks/{id}/devices/{id}` con `{"profile": "<url profilo>"}` (`null` per toglierla), prima sulla 2.3 e poi sulla 2.2, ed è considerata riuscita solo se eero riporta il nuovo profilo. Se eero non conferma, la dashboard mostra un errore tradotto e non salva nulla.
* **Elenco profili fedele a eero:** Con una sessione eero reale l'elenco dei dispositivi di ogni profilo viene solo da eero (lista del profilo e campo `profile` di ogni dispositivo). Le vecchie assegnazioni locali mai arrivate al cloud non compaiono più; restano usate solo in Demo Mode (`tests/test_v182_b9_profile_assign.py`). Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b9`.

## [1.8.2 Build 8] - 2026-12-22
### Scelta della Porta in Installazione (Linux, Proxmox, Synology)
* **Installer Linux (`deploy/linux/install.sh`):** Alla prima installazione senza `--port` l'installer chiede la porta e propone la prima libera da `8085` (funziona anche con `curl | sudo bash`); senza terminale, o con `EERO_NONINTERACTIVE=1`, usa quella porta libera senza chiedere. `--port` viene validato e rifiutato se la porta è già occupata. Con `--update --port <n>` un'installazione esistente passa alla nuova porta e il servizio viene riavviato.
* **Installer Proxmox LXC (`deploy/proxmox/install/eero-dashboard-install.sh`, `ct/eero-dashboard.sh`):** Stessa domanda alla prima installazione, oppure `PORT=<n>` impostato prima del comando. Il riepilogo finale mostra l'URL con la porta reale invece di `8085` fisso.
* **Synology (`deploy/synology/docker-compose.yml`) e pacchetti `.deb`/`.rpm`:** Porta configurabile con `HOST_PORT`; README con i comandi per cambiare porta (`tests/test_v182_b8_installer_port.py`). Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b8`.

## [1.8.2 Build 7] - 2026-12-22
### Fix Installer Linux e Proxmox: Aggiornamento e Disinstallazione
* **Script eseguibili (`deploy/linux/*.sh`, `deploy/proxmox/**/*.sh`, `entrypoint.sh`):** Gli script erano committati senza bit di esecuzione, per cui `sudo /opt/eero-dashboard/deploy/linux/install.sh --update` e `uninstall.sh`, come indicato nei README, fallivano con `Permission denied`. Ora sono committati come `100755` e `install.sh` ripristina il bit dopo ogni aggiornamento.
* **Aggiornamento git come root (`deploy/linux/install.sh`, `deploy/proxmox/install/eero-dashboard-install.sh`):** Il codice in `/opt/eero-dashboard` appartiene all'utente del servizio, e git eseguito da root lo rifiutava come `dubious ownership`. Gli aggiornamenti ora passano `safe.directory` e ignorano le sole differenze di permessi (`tests/test_v182_b7_installer_scripts.py`). Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b7`.

## [1.8.2 Build 6] - 2026-12-21
### Fix Creazione Profilo con Dispositivi su eero Cloud Reale
* **Creazione in due passi (`app/services/eero/devices.py`, `app/routers/profiles.py`, `devices.js`, 9 lingue):** eero rifiutava `POST /networks/{id}/profiles` con `devices` come lista di stringhe (`400 error.form.errors`, `devices[0].url` required). Ora il profilo viene creato vuoto e i dispositivi scelti vengono assegnati uno per uno con lo stesso percorso dell'assegnazione in blocco. Se qualche assegnazione fallisce, il profilo resta creato e la UI mostra un avviso con il numero di dispositivi da riassegnare (`tests/test_v182_b6_profile_create_devices.py`). Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b6`.

### Fix Wiring & Porte: Porta del Gateway Senza Vicino (Issue #182)
* **Collegamenti ricostruiti dal lato nodo (`app/services/eero/ports.py`, `mesh.py`, `mesh.js`):** eero riporta il vicino solo dal nodo che si collega a monte: una porta del gateway che alimenta uno switch con più nodi cablati dietro risultava "Nessun vicino segnalato", mentre i nodi indicavano correttamente quella porta come uplink. Ora la dashboard inverte questi collegamenti e la porta del gateway elenca tutti i nodi eero che vi si collegano (es. `eero: Living Room (0), Office (0)`). Se ci sono più voci LLDP vengono mostrate tutte, non solo la prima (`tests/test_issue_182_wiring_downstream.py`).

## [1.8.2 Build 5] - 2026-12-21
### Fix Selezione Dispositivi alla Creazione di un Profilo (`/profiles`)
* **Chip dispositivi nel form "Nuovo Profilo" (`app/templates/components/profiles_section.html`):** Il click chiamava `toggleDeviceInNewProfile()`, metodo inesistente, per cui i dispositivi non si potevano selezionare in fase di creazione ma solo con l'assegnazione in blocco dopo. Ora chiama `toggleNewProfileDeviceSelection()`. Nuovo test che verifica che ogni handler `@click` della vista profili esista nei moduli JS (`tests/test_v182_b5_profiles_create.py`). Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b5`.

## [1.8.2 Build 4] - 2026-12-21
### Fix Pausa Dispositivi su eero Cloud Reale (API 2.3 & Verifica della Risposta)
* **Pausa/ripresa dispositivo via `PUT /2.3/networks/{id}/devices/{id}` (`app/services/eero/devices.py`):** Sul cloud eero reale `PUT /2.2/.../devices/{id}` rispondeva `200 OK` ma ignorava `paused`, per cui la dashboard mostrava il dispositivo in pausa mentre restava online. Ora `update_device(paused=...)` invia solo `{"paused": bool}` prima sulla 2.3 e poi sulla 2.2, e considera riuscita la pausa solo se la risposta (o una rilettura `GET`) riporta `paused` uguale al valore richiesto. Lo stato in cache si aggiorna solo dopo la conferma.
* **Errore esplicito invece di una pausa finta (`app/routers/devices.py`, `app/services/timers.py`, 9 lingue):** Se eero non conferma, `POST /api/devices/{id}/pause` risponde `502` con un messaggio tradotto e non crea il timer; un timer di ripresa scaduto resta in coda e viene riprovato finché eero non conferma (`tests/test_v182_b4_device_pause.py`). Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b4`.

## [1.8.2 Build 3] - 2026-12-21
### Fallback Versione Frontend Allineati & Test di Coerenza Versione
* **Fallback `appVersion` / `buildNumber` / `fullVersion` aggiornati (`app/static/js/app.js`):** I valori di riserva usati solo se `window.APP_CONFIG` non viene iniettato da Jinja2 riportavano ancora `1.8.1` / `1` / `1.8.1 build 1`; ora corrispondono a `1.8.2` / `3` / `1.8.2 build 3`.
* **Test di coerenza versione (`tests/test_version_sync.py`):** Nuovo unit test che verifica che i fallback di `app.js` e il `CACHE_NAME` del Service Worker restino allineati a `app.__version__` e `BUILD_NUMBER`, così un bump dimenticato viene intercettato prima del rilascio. Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b3`.

## [1.8.2 Build 2] - 2026-12-21
### Timer Rete Ospiti, Pause Temporizzate, Quiet Hours & Cronologia Notifiche (30 Giorni)
* **Timer Rete Ospiti persistito su SQLite (`app/services/timers.py`, `app/routers/network.py`, `overview_tab.html`, `guest_section.html`, `automations_section.html`):** Nuova tabella `timed_actions`, endpoint `POST /api/network/guest/timer` (preset `1h`, `2h`, `4h`, `8h`, `until_10am`, `none`), countdown in tempo reale e spegnimento automatico eseguito dal `background_poller` anche a browser chiuso.
* **Pause temporizzate con countdown per dispositivi e profili (`app/routers/devices.py`, `app/routers/profiles.py`, `devices.js`, `device_modal.html`, `profiles_section.html`):** Nuovo endpoint `POST /api/devices/{id_or_mac}/pause` ed estensione di `POST /api/profiles/{id}/pause` con preset `30m`, `1h`, `2h`, `until_7am`, patch in-place della cache e riattivazione automatica dal poller alla scadenza.
* **Quiet Hours, protezione update eeroOS & campanella cronologia notifiche 30 giorni (`app/services/notifications.py`, `app/services/db.py`, `app/routers/automations.py`, `header.html`, 9 lingue):** Aggiunta fascia silenziosa notturna configurabile (con bypass opzionale per cadute WAN/cloud), soppressione automatica degli alert `node_offline`/`cloud_unreachable`/`wan_down`/`mesh_warning` durante gli aggiornamenti firmware eeroOS (`delivery_status` = `sent` | `held_quiet_hours` | `suppressed_update`), retention minima 30 giorni su `alert_history`, endpoint `DELETE /api/automations/alerts` e `GET /api/automations/timers`, e dropdown campanella nell'header con contatore non lette. Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b2`.

## [1.8.2 Build 1] - 2026-12-21
### Ecosistema NAS, Proxmox VE Community & Linux Nativo (Issues #119, #120, #121, #122)
* **Script Ufficiale Proxmox VE Community LXC (`deploy/proxmox/` - Issue #119 - @BaRaD5):** Aggiunti `ct/eero-dashboard.sh` (compatibile con lo schema `community-scripts/ProxmoxVE`, Debian 12 unprivileged LXC e `update_script()`), `install/eero-dashboard-install.sh` (utente di servizio `eero`, virtualenv isolato in `/opt/eero-dashboard`, `DATA_DIR=/var/lib/eero-dashboard`) e guida `README.md`.
* **Template Ufficiale Unraid Community Applications (`unraid/eero-dashboard.xml`, `unraid/README.md` - Issue #120 - @rvs007):** Aggiunto manifesto XML `<Container version="2">` pre-configurato con WebUI sulla porta `8085`, volume dati `/mnt/user/appdata/eero-dashboard -> /app/data`, `EERO_RUNTIME=unraid`, icona ufficiale e variabili opzionali per notifiche/MQTT/Kiosk.
* **Deploy & Auto-Update Seamless Synology NAS DSM 7.2+ (`deploy/synology/` - Issue #121 - @jonmacdonald):** Aggiunto `EERO_RUNTIME=synology` e blocco opzionale commentato Watchtower HTTP API sidecar (`WATCHTOWER_SCOPE=eero-dashboard`) per aggiornamenti 1-clic senza montare `/var/run/docker.sock` nel container principale; aggiornata la documentazione DSM.
* **Installer Nativo Linux `systemd`, Raspberry Pi & Pacchetti `.deb` / `.rpm` (`deploy/linux/` - Issue #122 - @jpatchMC):** Aggiunti unit hardened `eero-dashboard.service`, template `eero-dashboard.env.example`, script idempotenti `install.sh` (`--branch`, `--port`, `--data-dir`, `--update`, `--no-apprise`) e `uninstall.sh` (`--purge`), script di build pacchetti nativi `build-deb.sh`, `eero-dashboard.spec`, `build-rpm.sh`, guida `README.md` e test unitari `tests/test_v182_packaging.py`. Bump `CACHE_NAME` a `eero-dashboard-v1.8.2-b1`.

## [1.8.1 Build 7] - 2026-12-21
### Immagini Prodotto Studio per Tutti i Dispositivi Amazon Riconoscibili (Issue #135)
* **12 nuovi render PNG trasparenti RGBA (`app/static/img/products/`):** Aggiunte le immagini studio trasparenti per `echo-dot` (4ª/5ª gen), `echo-dot-gen3`, `echo-4th-gen`, `echo-pop`, `echo-spot`, `echo-show`, `echo-studio`, `fire-tv-stick`, `fire-tv-cube`, `kindle`, `fire-tablet` e `ring-camera`, compatibili con tema chiaro e scuro.
* **Propagazione `model_name` & resolver UI (`app/services/poller.py`, `app/static/js/modules/mesh.js`, `devices_section.html`, `device_modal.html`, `tests/test_issue_135_echo_nodes.py`):** I nodi virtuali *eero Built-in* ora conservano il `model_name`/`manufacturer` reale (es. `Echo Dot (5th Gen)`), `getAmazonProductImage()` e `getEeroProductImage()` risolvono le immagini reali in Topologia Mesh (Basic/Advanced), tabella/card Dispositivi (desktop e mobile) e header della modale dispositivo, con test asset PNG + harness Node. Bump `CACHE_NAME` a `eero-dashboard-v1.8.1-b7`.

### Filtro Compatibilità per Extender `eero Built-in` (Issue #135)
* **Validazione dispositivi compatibili (`app/services/eero/devices.py`, `app/services/poller.py`, `app/routers/devices.py`, `app/static/js/modules/devices.js`, `app/templates/modals/device_modal.html`, 9 lingue):** Aggiunto `is_echo_builtin_eligible()` (`echo_builtin_eligible`) che abilita il toggle *Extender eero Built-in* solo sui dispositivi Amazon Echo supportati (escludendo smartphone, TV, PC, elettrodomestici, Fire TV, Kindle, Ring, Echo Show/Studio/Plus e modelli Echo 1ª–3ª gen). La disattivazione (`false`) resta sempre consentita per pulire toggle precedenti, e l'API rifiuta l'attivazione su dispositivi non compatibili con HTTP `400`. Aggiornate descrizione e nota esplicativa in tutte e 9 le lingue. Bump `CACHE_NAME` a `eero-dashboard-v1.8.1-b6`.

### Fix Nodi Echo Built-in Duplicati & Rinomina `custom_name` (Crash Alpine `x-for` - Issue #135)
* **Deduplicazione per ID/MAC & priorità `custom_name` (`app/services/poller.py`, `tests/test_issue_135_echo_nodes.py`):** Rinominando un dispositivo Amazon Echo marcato come *eero Built-in* (es. da `"none"` a `"Eco Dot"`), `_known_echo_specs` conservava la voce precedente e la sezione `2b` ignorava `custom_name`, generando **due nodi virtuali con identico `id`/`serial`** che mandavano in crash tutti i loop Alpine `x-for="eero in eeros"` (spostando/nascondendo le card). Ora `reconcile_echo_extender_nodes()` dà priorità a `custom_name`, deduplica per ID e MAC sia in `_known_echo_specs` sia in uscita, e `update_cached_device_metadata()` rimuove subito gli alias obsoleti su rinomina o disattivazione del toggle.
* **Protezione difensiva frontend (`app/static/js/modules/mesh.js`, `app/static/js/app.js`):** Aggiunto `dedupeEeros()` su `fetchOverview()` e switch rete per evitare chiavi duplicate nei cicli `x-for`. Bump `CACHE_NAME` a `eero-dashboard-v1.8.1-b5`.

### Fix Luminosità & Toggle LED su Singolo Nodo (`resources.led_action` - Issue #152)
* **Risoluzione URL reale `resources.led_action` per singolo nodo (`app/services/eero/mesh.py`, `app/routers/network.py`, `tests/test_issue_152_led_and_profiles.py`):** Mentre *"Tutti i LED"* funzionava già perché passava il nodo completo (`node=e`) con `resources.led_action`, le chiamate su singolo nodo cadevano sul path hardcoded `/2.2/eeros/{id}/led_action` restituendo HTTP `404` sul cloud eero reale. Ora `toggle_eero_led` e `update_eero_led_brightness` inoltrano il nodo dalla cache (`_find_cached_eero`, zero GET extra), e `set_eero_led` / `set_eero_led_brightness` fanno comunque fallback su `get_eeros()` se il nodo non è fornito. Bump `CACHE_NAME` a `eero-dashboard-v1.8.1-b4`.

### Fix Controllo Luminosità LED su eero Cloud Reale & Cache Topologia In-Place (Issue #152)
* **Endpoint `PUT /2.2/eeros/{id}/led_action` (`app/services/eero/mesh.py`):** Rimosso il fallback a `PUT /eeros/{id}` nudo (che sul cloud eero reale rispondeva `200 OK` ignorando silenziosamente `led_brightness`) e instradate le chiamate luminosità/toggle verso `resources.led_action` (`PUT /2.2/eeros/{id}/led_action` con `{"led_brightness": level}` per `1–100%` e `{"led_on": false}` per `0%`, più riaccensione automatica `{"led_on": true}` se il nodo risultava spento). `set_all_leds_brightness()` ora solleva errore invece di restituire un falso `status: "success"` con `count: 0` quando tutti i nodi falliscono.
* **Aggiornamento cache in-place senza scomparsa dei nodi (`app/services/poller.py`, `app/routers/network.py`):** Aggiunto `background_poller.patch_cached_eero_led()` al posto di `invalidate_cache()` negli endpoint LED così i nodi mesh non spariscono più temporaneamente durante il cambio luminosità.
* **Slider UI sincronizzati & test (`overview_tab.html`, `mesh.js`, `app.js`, `tests/test_issue_152_led_and_profiles.py`):** Aggiunto aggiornamento live `@input` sullo slider del singolo nodo, media reale su `globalLedBrightness` tramite `syncGlobalLedBrightness()`, rollback con `fetchOverview()` in caso di errore e nuovi test unitari su `led_action` e cache in-place. Bump `CACHE_NAME` a `eero-dashboard-v1.8.1-b3`.

### Fix Accordion Impostazioni nel Drawer Mobile (Issue #158 - @Hatton920)
* **Menu Impostazioni su smartphone (`app/static/js/app.js`, `app/templates/modals/mobile_drawer.html`, `tests/test_issue_158_mobile_settings.py`):** Propagato l'hotfix della `v1.8.0 Build 6`: `toggleSettingsMenu()` espande `settingsExpanded` nel drawer mobile (`< 768px`) invece del flyout desktop nascosto, senza chiudere il drawer; aggiornata la cache PWA a `eero-dashboard-v1.8.1-b2`.

### Guide Contestuali Step-by-Step & Espansione Manuale in 9 Lingue (`v1.8.1`)
* **Guide richiudibili nei pannelli tecnici (`app/templates/components/automations_section.html`, 9 lingue):** Aggiunti riquadri *"💡 Guida passo-passo"* con checklist in 3 passaggi per Impostazioni rete eero, DNS Sync (Pi-hole/AdGuard/Technitium), Notifiche (Pushover/Telegram/Discord/Ntfy/Apprise), Home Assistant & MQTT, Regole orarie e Firewall IPv6.
* **Manuale in-app a 17 capitoli (`app/i18n_locales/<lang>/manual/17_kiosk-profiles-settings.md`, 9 lingue):** Nuovo capitolo dedicato a Impostazioni native, Hub regole, `/profiles`, slider LED 0–100%, `/kiosk` + `WIDGET_TOKEN` e aggiornamenti multi-piattaforma, più checklist rapide aggiunte ai capitoli `03`, `04`, `07` e `12` (`tests/test_inapp_guides_and_manual.py`).

### Luminosità LED (0–100%) & Vista Dedicata Gestione Profili eero (Issue #152)
* **Controllo luminosità LED per nodo e globale (`app/services/eero/mesh.py`, `app/services/demo_fixtures.py`, `app/routers/network.py`, `overview_tab.html`, `mesh.js`):** Normalizzato `led_brightness` (`0..100`), aggiunti `set_eero_led_brightness()` / `set_all_leds_brightness()`, endpoint `PUT /api/network/eeros/{eero_id}/led-brightness` e `PUT /api/network/leds/brightness` (`action_edit_devices`), e slider 0–100% con toggle LED sui nodi mesh non-Echo e nella barra globale.
* **Vista dedicata `/profiles` (`app/templates/components/profiles_section.html`, `app/routers/profiles.py`, `app/static/js/modules/devices.js`, sidebar/mobile drawer, 9 lingue):** Nuova schermata completa per cercare, creare inline, rinominare, mettere in pausa/riattivare (`POST /api/profiles/{id}/pause` + `paused` in `PUT /api/profiles/{id}`), eliminare profili e assegnare/rimuovere dispositivi in blocco (`tests/test_issue_152_led_and_profiles.py`).

### Vista Kiosk / Widget Compatta & Token Read-Only `WIDGET_TOKEN` (Issue #116)
* **Nuova vista `/kiosk` e `/widget` (`app/templates/kiosk.html`, `app/main.py`, 9 lingue):** Pagina HTML ultra-leggera priva di sidebar/modali ottimizzata per tablet/iPad a parete e iframe (`?compact=1`, `?refresh=5..300`, `?theme=dark|light`, `?lang=`, `?token=`), alimentata da `GET /api/widget/summary` (zero chiamate cloud) con gestione chiara dello stato `401`.
* **Token opzionale read-only `WIDGET_TOKEN` (`app/config.py`, `app/routers/dependencies.py`, `app/main.py`, `app/routers/widget.py`, `app/routers/metrics.py`):** Quando `REQUIRE_LOCAL_AUTH=true`, consente l'accesso in sola lettura tramite `Authorization: Bearer`, `X-Widget-Token` o `?token=` esclusivamente alle rotte in allowlist (`/api/widget/summary`, `/metrics`, `/api/metrics/prometheus`, `/api/metrics/export`) con confronto constant-time `hmac.compare_digest` (`tests/test_issue_116_kiosk_and_token.py`).

### Fondamenta Multi-Piattaforma Core (`sys._MEIPASS`, `DATA_DIR` OS-standard & Rilevamento Runtime - Issue #118)
* **Risoluzione centralizzata dei percorsi (`app/paths.py`, `app/config.py`, `app/main.py`, `app/i18n.py`, `app/services/updater.py`):** Supporto trasparente ai bundle PyInstaller (`sys.frozen` / `sys._MEIPASS`) per `static/`, `templates/`, `i18n_locales/`, `BUILD_NUMBER` e `changelog.md`, evitando `mkdir()` su directory read-only in modalità frozen.
* **Directory dati standard per sistema operativo (`get_default_data_dir()`):** Fallback automatico quando `DATA_DIR` non è impostato (priorità: `DATA_DIR` → container `/data` HA Add-on o `/app/data` → `./data` locale esistente → `%APPDATA%\eero-dashboard` su Windows, `~/Library/Application Support/eero-dashboard` su macOS, `/var/lib/eero-dashboard` se scrivibile sotto `systemd` oppure `$XDG_DATA_HOME/eero-dashboard` / `~/.local/share/eero-dashboard` su Linux).
* **Rilevamento multi-runtime e UI Aggiornamenti (`app/services/runtime_info.py`, `app/services/updater.py`, `diagnostics.js`, `updates_section.html`, 9 lingue):** Riconoscimento di `ha_addon`, `kubernetes`, `synology`, `unraid`, `docker`, `desktop`, `systemd`, `pypi` e `local` (con override `EERO_RUNTIME`), esposizione di `data_dir`, `is_bundled`, `is_container` e `update_cli_command`, e nuova visualizzazione icone/suggerimenti/percorso dati nella pagina *Verifica aggiornamenti* (`tests/test_issue_118_multiplatform.py`).

## [1.8.0 Build 6] - 2026-12-20

### Fix Accordion Impostazioni nel Drawer Mobile (Issue #158 - @Hatton920)
* **Menu Impostazioni su smartphone (`app/static/js/app.js`, `app/templates/modals/mobile_drawer.html`, `tests/test_issue_158_mobile_settings.py`):** Corretta una regressione introdotta con il flyout laterale compresso in `v1.8.0`: su viewport mobile (`< 768px`), dove `sidebarCollapsed` è inizializzato a `true`, il tap su **Impostazioni** nel drawer apriva il flyout desktop nascosto (`hidden md:block`) invece di espandere l'accordion (`settingsExpanded`). Ora `toggleSettingsMenu()` rileva la vista mobile / drawer aperto, chiude `settingsFlyout` e commuta direttamente `settingsExpanded` senza chiudere il drawer; aggiunti `type="button"` e `:aria-expanded="settingsExpanded"` sul pulsante mobile e test di regressione Node/Python.
* **Aggiornamento cache PWA (`app/static/sw.js`):** Bump `CACHE_NAME` a `eero-dashboard-v1.8.0-b6` per forzare l'aggiornamento del bundle JavaScript sui dispositivi mobile/PWA.

## [1.8.0 Build 5] - 2026-12-20

### Parità UI App eero: Impostazioni Native, Cablaggio & Porte, Trasferimento Dati, Thread, Hub Regole & Sidebar (PR #157, Issues #152, #116, #131 - @todddube, @lnlyssg)
* **Toggle nativi eero via API (`app/services/eero/network.py`, `app/routers/network.py`, `tests/test_eero_ui_parity_settings.py`):**
  * Corretto `POST /api/network/advanced`, che era uno stub: rispondeva `success` senza scrivere nulla sul cloud eero. Ora applica davvero le modifiche.
  * Nuovi `GET /api/network/settings` e `PUT /api/network/settings` per UPnP, Band Steering, WPA3, SQM, Thread, IPv6 upstream (`PUT networks/{id}/settings`), con campi in sola lettura (`mlo_mode`, `power_saving`, `nat_port_randomization`, `is_bridge_mode`, `dns_mode`, `premium_status`, DNS dinamico, flag temporanei, Internet di backup). Il DNS caching non è modificabile: l'endpoint `networks/{id}/dns` risponde 404 su una rete reale. Gli alias legacy (`ipv6_enabled`, `upnp_enabled`, `band_steering_enabled`) restano accettati.
  * Verificato su una rete reale: la scrittura di `band_steering` (off, rilettura, on) funziona; gli altri interruttori usano la stessa rotta ma non sono provati singolarmente. Aggiunta in Impostazioni > Controlli & Ospiti la card **Impostazioni rete eero** (interruttori accessibili con permesso `action_manage_rules`, campi eero in sola lettura, 9 lingue). Esteso inoltre il guard runtime `self.is_demo_mode` in `update_network_settings()`.
* **Hub Port forwarding e prenotazioni DHCP (issue #152):** nuova card in Impostazioni > Controlli & Ospiti che elenca in un unico posto tutte le regole di inoltro porte e le prenotazioni DHCP della rete, con ricerca, conteggi, apertura rapida del dispositivo e cancellazione (permesso `action_manage_rules`, con conferma). Riusa `GET /api/devices/rules/forwards` e le rotte di cancellazione esistenti; nessuna nuova chiamata cloud. Le regole si aggiungono ancora dalla scheda del dispositivo (9 lingue).
* **Menu laterale (espanso e compresso), revisione di usabilità:** (1) corretto un bug per cui le icone del menu compresso venivano schiacciate a ~23px quando la lista era più alta della finestra (ora `flex-shrink: 0` e lista scorrevole); (2) indicatore di scorrimento sfumato con freccia quando ci sono voci sotto la piega (es. Modalità Gaming e Demo su schermi bassi), prima nascoste senza alcun segnale; (3) nel menu compresso «Impostazioni» apre un riquadro laterale con le 5 pagine invece di espandere forzatamente tutto il menu (si chiude con Esc o clic fuori); (4) accessibilità: landmark `nav`, `aria-label` su tutti i pulsanti solo icona, `aria-current` sulla pagina attiva, `aria-expanded`/`aria-pressed`, anello di focus visibile da tastiera; (5) barra d'accento sulla voce attiva; (6) icona Changelog diversa da Note di rilascio e punteggio salute numerico nel menu compresso; (7) scorciatoia `[` per comprimere/espandere il menu.
* **Stato Thread (sola lettura) e grafica rinnovata:** nuova card **Rete Thread** (`GET /api/network/thread`, `tests/test_eero_ui_parity_thread.py`) con stato, nome, canale, PAN ID, border agent e sincronizzazione credenziali; `master_key` e `commissioning_credential` non lasciano mai il server. Le card Cablaggio e porte e Trasferimento dati hanno un nuovo design (porte a tessere colorate per velocità, riepilogo link, barre download/upload a due toni, quota per nodo). Una porta WAN collegata a un altro eero ora è mostrata come **Uplink**.
* **Card Topologia Mesh rinnovate:** striscia di stato colorata, backhaul come pillola colorata, anello con il numero di client connessi e la loro quota sul totale di rete, più un puntino per client colorato per tipo di collegamento (cablato, 6/5/2.4 GHz, ospite; massimo 24, poi «+N») e traffico ↓/↑ per nodo (dai contatori dei client). Stesso design nella vista semplificata.
* **Cablaggio e porte per nodo (`app/services/eero/ports.py`, `tests/test_eero_ui_parity_ports.py`):** nuova card **Cablaggio e porte** in Panoramica con, per ogni nodo eero, stato link, velocità negoziata, ruolo (WAN/LAN/Uplink), vicino eero o LLDP (nome, IP), traffico per porta e avviso di velocità ridotta (`derated_reason`). Usa `ethernet_status.statuses` già restituito da eero, quindi nessuna chiamata cloud aggiuntiva; i nodi wireless non mostrano porte. Aggiunti dati di cablaggio ai fixture demo.
* **Trasferimento dati di rete e per nodo (`app/services/eero/transfer.py`, `GET /api/network/transfer`, `tests/test_eero_ui_parity_transfer.py`):** nuova card **Trasferimento dati** con totali download/upload e ripartizione per nodo mesh dai contatori dei client in cache (zero chiamate cloud). L'endpoint cloud `networks/{id}/transfer` non restituisce dati utili ed è stato rimosso.

## [1.8.0 Build 4] - 2026-12-13

### Rete Ospiti, Widget Homelab API, Fix Compose DNS, Chiusura `Esc` & Prometheus `/metrics` (PR #155, Issues #116, #131, #153, #156 - @todddube, @SecurityJon, @stevehoek)
* **Separazione Dispositivi Rete Ospiti & Telemetria MQTT (Issue #131, PR #155):**
  * Introdotti filtro `"👥 Guest network"` (`?category=guest`), badge **Guest** anche in tabella, pillola cliccabile `"Guests: N"`, nuova card **Guest Wi-Fi** in Panoramica (stato on/off, SSID senza password, elenco ospiti online e QR code), conteggio ospiti sui nodi mesh, dispositivo ospite demo (`dev_12`), nuovo sensore Home Assistant `eero Guest Clients` (`guest_clients` + live telemetry) e attributi `is_guest`/`network_type` sui device tracker (9 lingue).
* **Endpoint Widget Homelab `GET /api/widget/summary` (Issue #116 parte 2, PR #155):**
  * Nuovo endpoint leggero (`app/routers/widget.py`, permesso `view_topology`) servito dalla cache RAM del poller e dall'ultimo speed test per tile Homarr/Dashy/Glance/Homepage, documentato nel README (EN/IT) e nel manuale in-app (9 lingue).
* **Fix DNS nei Compose & Interfaccia Web (Issues #153, #156, PR #155):**
  * Commentato il blocco `dns:` forzato in tutti i 4 file Compose (`docker-compose*.yml`, `deploy/synology/`) per evitare timeout verso il cloud eero su reti con Pi-hole/AdGuard o regole DNS rigorose (con nuova FAQ in 9 lingue e test di guardia).
  * Aggiunta chiusura delle modali tramite tasto **`Esc`** (`@keydown.escape.window`), eliminato il redirect spurio verso `/guests` durante i click immediati all'avvio (`checkLocalAuthSession()`) e derivato correttamente il nodo mesh `source` per i client Demo (`7 / 3 / 1`).
* **Accuratezza Metriche Prometheus `/metrics` (`app/routers/metrics.py`, `tests/test_prometheus_metrics.py`):**
  * Corretto `generate_prometheus_metrics()` per leggere `network["name"]` (con escaping Prometheus), `network["speedtest"]` (`eero_wan_ping_ms` + fallback bufferbloat), nodi online con stato `"green"` e `cloud_status` reale su `eero_cloud_connected`, senza valori sintetici fittizi.

## [1.8.0 Build 3] - 2026-12-08

### Rimozione Soglia 2 Gbps & Provenienza Esplicita `is_demo` per Speed Test Multi-Gigabit (Issue #154 - @mcaptur)
* **Persistenza & Analisi Speed Test > 2 Gbps (`app/services/db.py`, `app/services/speedtest_service.py`, `app/services/poller.py`):**
  * Aggiunta la colonna `is_demo INTEGER DEFAULT 0` alla tabella `speedtests` (con migrazione idempotente `ALTER TABLE` su database esistenti) e centralizzati i predicati `_SPEEDTEST_DEMO_WHERE` / `_SPEEDTEST_REAL_WHERE`.
  * Rimossi ovunque i filtri basati sul throughput (`download_mbps > 2000`, `download_mbps <= 2000`, coppie hardcoded) e ristrette le stringhe legacy demo (`'TIM FTTH 1Gbps / 300Mbps'`, `'Fastweb FTTH 2.5Gbps / 1Gbps'`) in `purge_all_mock_data()`, `get_speedtests()`, `get_speedtest_stats()`, `get_isp_sla_analytics()` e `get_speedtests_for_export()`, impedendo la perdita di record legittimi sopra i 2 Gbps o su ISP reali italiani (`TIM FTTH`, `Fastweb`).
  * La classificazione `is_demo` / `is_mock_test` in `speedtest_service.py` e `poller.py` si basa ora esclusivamente sullo stato reale/autenticato della sessione eero (`is_demo_mode`, `settings.demo_mode`, `is_authenticated`, prefissi `demo_` / `network_demo_`).
  * Aggiunta la suite di regressione [tests/test_issue_154_multigig_speedtest.py](tests/test_issue_154_multigig_speedtest.py) (matrice 1–10 Gbps in Live vs Demo Mode, sopravvivenza a `init_db()`/`purge_all_mock_data()`, statistiche, SLA, export CSV/JSON, migrazione da schema precedente e auto-sync del poller).

### Canale Notifiche Universale Apprise: Teams, Slack, Google Chat, Gotify & 100+ Servizi (PR #111, Discussion #109 - @richlilly2004)
* **Canale In-Process Non-Bloccante (`app/services/notifications.py`, `app/routers/automations.py`, `app/main.py`):**
  * Integrata la libreria `apprise>=1.9.0,<3.0.0` (`requirements.txt` + variabile opzionale `APPRISE_URLS` nei file `.env.example` e Compose) con import lazy e warm-up asincrono in background all'avvio (`schedule_apprise_warm_up()`) per zero latenza al primo avviso.
  * Aggiunti `send_apprise_message()` (eseguito via `asyncio.to_thread` con mappatura automatica delle severità `FAILURE`/`SUCCESS`/`WARNING`/`INFO` e conversione HTML → Markdown tramite `_prepare_apprise_body()`) e collegamento in `_dispatch_all_channels()` e `/api/automations/notifications/test`.
* **UI Modulare, Mascheramento Segreti, Localizzazione & Manuale (`automations_section.html`, `modules/automations.js`, 9 Lingue):**
  * Aggiunti toggle `apprise_enabled`, campo `apprise_urls` (protetto con mascheramento `••••••••` in `_NOTIFICATION_SECRET_FIELDS`), badge `✓ Apprise` nel Daily Digest e feedback nel toast di test.
  * Traduzioni complete in tutte le 9 lingue (`log_ops.json`, `locales/*.json`) e documentazione aggiornata nel capitolo 14 del manuale in-app per Microsoft Teams Workflows, Slack, Google Chat e Gotify.

## [1.8.0 Build 2] - 2026-12-06
* **Trasporto IPv4-Only & Endpoint Senza Dipendenza DNS (`app/services/public_ip.py`):**
  * Aggiunto come provider primario `https://1.1.1.1/cdn-cgi/trace` (IPv4 letterale, immune da blocklist DNS locali Pi-hole/AdGuard e da routing IPv6 assente sui bridge Docker), supportato il parsing `key=value` e aggiornato `api.ipify.org` a `api4.ipify.org`.
  * Forzato il binding IPv4 tramite `_build_ipv4_transport()` (`httpx.AsyncHTTPTransport(local_address="0.0.0.0")`) su `httpx.AsyncClient` in `_lookup()`, prevenendo `ConnectError: All connection attempts failed` su container Docker solo IPv4.
  * Raccolti e concatenati in `lookup_error` tutti gli errori per-URL anziché il solo ultimo provider tentato.
* **Estrazione Cloud IP & Diagnostica `/api/network/debug-raw` (`app/services/eero/network.py`, `app/routers/network.py`, `tests/test_issue_115_public_ip.py`):**
  * Estesa l'ispezione `cloud_public_ip` a `diagnostics.ip` ed esposto il blocco non sensibile `network_ip_fields` (`wan_ip`, `public_ip`, `ip`, `external_ip`, `geo_ip`, `ip_settings`, `connection`, `dhcp`, `dns`) in `/api/network/debug-raw`.

## [1.8.0 Build 1] - 2026-12-06

### Architettura Modulare & Clean Refactoring (Fasi 1–3)
* **Separazione Fixture Demo & Stato Simulato (`demo_fixtures.py`):**
  * Estratti i dati e lo stato simulato della modalità Demo in `app/services/demo_fixtures.py`, alleggerendo il client API live e mantenendo piena isolamento delle sessioni.
* **Modularizzazione Backend `eero_client` per Domini (`app/services/eero/`):**
  * Scomposto il monolite `eero_client.py` nei mixin di dominio sotto `app/services/eero/` (`auth.py`, `base.py`, `devices.py`, `network.py`, `client.py`, ecc.) con dispatcher DRY unificato e retrocompatibilità al 100% degli import esistenti.
* **Componentizzazione Template Jinja2 (`app/templates/components/`, `app/templates/modals/`):**
  * Suddiviso il monolite `app/templates/index.html` in componenti e modali modulari Jinja2, rendendo più rapida e sicura la manutenzione dell'interfaccia web.
* **Modularizzazione Frontend Alpine.js (`app/static/js/modules/`):**
  * Scomposto `app/static/js/app.js` in moduli di dominio e utilità sotto `app/static/js/modules/` mantenendo il 100% di parità funzionale e di sicurezza rispetto a `v1.7.0 Build 10`.

### Embed Homelab Dashboard (`FRAME_ANCESTORS` CSP - Issue #116 parte 1, PR #147 - @todddube, @stevehoek)
* **Supporto Configurabile iFrame CSP (`FRAME_ANCESTORS`):**
  * Aggiunta la variabile d'ambiente opzionale `FRAME_ANCESTORS` per configurare l'header `Content-Security-Policy: frame-ancestors` e consentire l'embed sicuro della dashboard all'interno di homelab dashboard (Homarr, Dashy, Glance, Flame), mantenendo `'self'` come impostazione predefinita sicura.

## [1.7.0 Build 10] - 2026-12-06

### Calcolo `counter_delta()` su 24h, Ranking per Delta Effettivo, Direzione DL/UL Client & Filtro < 1 KB (Issue #151, follow-up #136/#144 - @RowdyAtl)
* **Calcolo Reset-Safe & Ranking su Delta Effettivo nella Finestra "Ultime 24h" (`db.py`):**
  * Sostituito il calcolo `MAX(counter) - MIN(counter)` e l'ordinamento SQL basato sul contatore lifetime (`ORDER BY MAX(rx_bytes) + MAX(tx_bytes)`) nel ramo `period="daily"` di `get_top_bandwidth_hogs()` con lo scorrimento cronologico per singolo dispositivo tramite `counter_delta()`, ordinando e applicando `LIMIT` in Python esclusivamente sul delta effettivo del periodo (`total_bytes`).
  * Prevenuta sia la sovrastima dovuta a singoli reset hardware durante la finestra 24h sia la sottostima causata da reset multipli (roaming Wi-Fi o riconnessioni), impedendo ai dispositivi inattivi con contatori lifetime elevati di scalzare i reali Top Hogs del giorno.
* **Normalizzazione dei Timestamp Misti ISO / SQLite (`db.py`):**
  * Introdotto `_normalize_ts()` e l'espressione SQL `replace(replace(timestamp, 'T', ' '), 'Z', '')` nei filtri di cutoff e nell'ordinamento sia di `get_top_bandwidth_hogs()` sia di `get_device_usage_history()`, eliminando l'inversione lessicografica ASCII tra `' '` e `'T'` su serie miste `"YYYY-MM-DD HH:MM:SS"` e ISO `"...T...Z"`.
* **Allineamento Direzione Download/Upload alla Prospettiva Client (`db.py`, `poller.py`, `network.py`, `metrics.py`, `app.js`, `index.html`):**
  * Riallineata la mappatura alla semantica reale verificata empiricamente su hardware eero (`download_bytes = rx_bytes`, `upload_bytes = tx_bytes`) in tutto il backend (throughput real-time nel poller, serie storiche e riepiloghi `get_device_usage_history()`, classifica `get_top_bandwidth_hogs()` daily/hourly, endpoint `/api/network/top-hogs` e `/api/metrics/top-hogs`) e nel frontend (ordinamento colonne, card dispositivi, tabella e modali dettaglio/consumo), aggiornando `tests/test_issue_144_direction.py`.
* **Filtro `< 1 KB` su `/api/network/top-hogs` & Suite di Regressione (`network.py`, `tests/test_issue_151_top_hogs_daily.py`):**
  * Applicato il filtro `< 1024 B` anche su `/api/network/top-hogs` (in parità con `/api/metrics/top-hogs`) per escludere i dispositivi a `0 B` senza ricadere nei contatori lifetime in cache quando lo storico DB esiste ma tutti i dispositivi hanno `0 B` nella finestra.
  * Aggiunta la suite di test dedicata `tests/test_issue_151_top_hogs_daily.py` a copertura di reset singoli/multipli, ranking delta vs lifetime, timestamp misti e filtro `< 1 KB`.
* **Allineamento Documentazione & Crediti Community:**
  * Aggiornati `changelog.md`, `changelog_summary.md` (EN/IT), `README.md`, `docs/EERO_DASHBOARD_KNOWLEDGE_BASE.md` e il modale *About & Crediti* in tutte le 9 lingue con il riepilogo delle build e tutti i contributori della release `v1.7.0`.

## [1.7.0 Build 9] - 2026-11-29

### Soppressione DNS Stantii in Bridge/Auto Mode & Lookup IP Pubblico Cloud Per-Rete (Issue #115 - @BaRaD5)
* **Pulizia DNS Stantii in Bridge Mode e Router Mode Automatico (`eero_client.py`, `index.html`):**
  * Impostato `is_bridge_mode: true` sulle reti in Bridge Mode e ignorati i server `dns.custom` residui restituiti dal cloud eero sia in Bridge Mode sia in Router Mode con `dns.mode` impostato su `automatic` / `isp`.
  * Nascosta la riga `DNS:` nella card *Primary Gateway* quando la rete opera in Bridge Mode (coerentemente con la gestione di `Subnet`).
* **Risoluzione IP Pubblico Per-Rete via `eero_cloud` & Diagnostica (`public_ip.py`, `config.py`, `app.js`, `network.py`):**
  * Privilegiato il campo IP esterno osservato dal cloud eero per la specifica rete attiva (`ip` / `geo_ip`, sorgente `eero_cloud`) prima del fallback HTTPS esterno, garantendo il corretto rilevamento anche su configurazioni multi-rete.
  * Aggiunto refresh immediato dell'IP pubblico al cambio rete nel selettore header, correzione di `PUBLIC_IP_LOOKUP=` vuoto in `.env` (ora `true` di default), esposizione del campo diagnostico `lookup_error` in `/api/network/public-ip` e relativi test in `tests/test_issue_115_public_ip.py`.

### Fix Salvataggio Toggle Amazon Echo "eero Built-in" (Issue #135, PR #149, PR #150 - @todddube, @markharrison)
* **Refresh Mesh Topology & Controllo Statico Metodi Frontend (`app.js`, `tests/test_issue_135_echo_nodes.py`):**
  * Sostituita la chiamata inesistente `this.fetchMeshNodes()` con `this.fetchOverview()` in `saveDeviceMetadata()`, eliminando il toast di errore `"Save Error: this.fetchMeshNodes is not a function"` al salvataggio del toggle `🔊 Built-in Echo Extender` e aggiornando immediatamente i nodi nella topologia mesh.
  * Aggiunto il test automatizzato `TestIssue135FrontendMethodCalls` per verificare che ogni chiamata `this.<metodo>()` in `app.js` corrisponda a un metodo definito.

## [1.7.0 Build 8] - 2026-11-25

### Gestione Cookie di Sessione Scaduti & Consistenza Header Bearer (PR #148 - @todddube)
* **Prevenzione Pagine Vuote con Sessione Attiva (`app.js`, `dependencies.py`):**
  * Risolto il disallineamento tra autenticazione via header `Authorization: Bearer` (usato da `/api/auth/local/me`) e cookie `session_token` (usato dalle chiamate `fetch` standard come `/api/devices` e `/api/network/overview`), per cui un cookie scaduto causava risposte `401` silenziose svuotando la vista Dispositivi mentre l'utente risultava regolarmente autenticato nell'header (riscontrato su Safari / Synology).
  * Il wrapper globale `window.fetch` in `app.js` allega ora automaticamente il token di sessione locale salvato (`sessionStorage` / `localStorage`) a tutte le chiamate `/api/` same-origin prive di header `Authorization`.
  * In `require_permission` (`app/routers/dependencies.py`), quando `REQUIRE_LOCAL_AUTH` è disattivato, un token scaduto o non valido giunto esclusivamente tramite cookie `session_token` (senza header `Authorization` né `?token=`) viene ignorato e rimosso (`delete_cookie`) proseguendo come richiesta anonima; restano invariati i rifiuti `401` su header Bearer invalidi o con `REQUIRE_LOCAL_AUTH=true` (`tests/test_stale_session_cookie.py`).

### Visibilità IP Pubblico su Card WAN & Numerazione Build CI Unificata (Issue #115, PR #146 - @todddube, @BaRaD5)
* **Visualizzazione Sempre Coerente dell'IP Pubblico sulla Card WAN (`index.html` - Issue #115):**
  * La riga `Public IP:` nella card Stato WAN viene ora mostrata ogni volta che l'indirizzo IP pubblico rilevato differisce dall'IP WAN riportato da eero (coprendo sia Double NAT e CGNAT, sia il caso in cui eero riporti `wan_ip: null` all'avvio o in Bridge Mode), esponendo il badge ambra **Double NAT / CGNAT** solo quando applicabile.
  * Sostituito il placeholder fittizio `0.0.0.0` con la stringa localizzata `dashboard.public_ip_unknown` (`non disponibile` / `unavailable`) quando l'IP WAN di eero è assente.
* **Fonte Unica `BUILD_NUMBER` nella Pipeline Docker Hub (`docker-publish.yml`):**
  * Allineato il workflow di pubblicazione su `main` a leggere `BUILD_NUMBER` dal repository (anziché incrementare automaticamente i tag su Docker Hub a ogni push), aggiunto il controllo preventivo anti-sovrascrittura dei tag `X.Y.Z-build.N` già pubblicati ed esclusa la cartella `.github/**` dai trigger automatici di build Docker, eliminando i falsi avvisi di aggiornamento sulle installazioni `:test`.

## [1.7.0 Build 5] - 2026-11-24

### Direzione Upload/Download Client & Resilienza Contatori Traffico (Issues #136, #144, PR #137 - @rvs007, @SecurityJon, @jpatchMC, @RowdyAtl, @Huyvux12)
* **Normalizzazione Prospettiva Radio AP vs Dispositivo Client (`poller.py`, `db.py`, `network.py`, `app.js`, `index.html` - Issue #144):**
  * Risolta l'inversione tra Download e Upload causata dalla prospettiva hardware delle interfacce radio dei nodi eero (dove `tx_bytes` rappresenta i dati trasmessi dall'AP verso il client, cioè il **Download** del dispositivo, e `rx_bytes` i dati ricevuti dal client, cioè l'**Upload** del dispositivo).
  * Introdotti i campi espliciti `download_bytes` e `upload_bytes` nelle risposte API e riallineati il calcolo del throughput in tempo reale, la classifica Top Bandwidth Hogs, la tabella e le schede Dispositivi, l'ordinamento per colonne e il riepilogo consumi nel modale dispositivo, preservando intatto lo schema grezzo SQLite (`rx_bytes` / `tx_bytes`).
  * Aggiunti test unitari dedicati (`tests/test_issue_144_direction.py`).
* **Protezione da Jitter dei Contatori & Prevenzione Falsi Reset (`db.py` - Issue #136, PR #137 - @RowdyAtl, @Huyvux12):**
  * Nei calcoli delta di consumo (`get_top_bandwidth_hogs`, `get_device_usage_history`), distinte le piccole oscillazioni fisiologiche di telemetria dai veri azzeramenti hardware dei contatori (riavvio nodo/interfaccia), evitando picchi anomali di traffico stimato e garantendo delta zero quando è presente un singolo campione iniziale.
  * Aggiunta suite di test di regressione (`tests/test_issue_136_counter_reset_jitter.py`).

### Rilevamento IP Pubblico WAN, Doppio NAT / CGNAT & Overlay di Manutenzione (Issues #115, #117, PR #139, PR #140 - @todddube, @BaRaD5, @stevehoek)
* **Endpoint IP Pubblico WAN & Rilevamento Automatico Double-NAT / CGNAT (`public_ip.py`, `network.py` - Issue #115, PR #140):**
  * Nuovo servizio `public_ip.py` ed endpoint `GET /api/network/public-ip` (controllato da `PUBLIC_IP_LOOKUP=true`, con cache di 30 minuti e fallback multi-provider HTTPS su `api.ipify.org`, `ipv4.icanhazip.com` e `checkip.amazonaws.com`).
  * Quando l'eero riporta un indirizzo WAN privato RFC 1918 (dietro modem/router ISP in cascata o Bridge Mode) o un range Carrier-Grade NAT (`100.64.0.0/10`), la card Stato WAN espone sia l'IP WAN locale sia il vero IP pubblico esterno con badge diagnostico dedicato (`tests/test_issue_115_public_ip.py`).
* **Overlay Reattivo di Manutenzione all'Avvio e Riparazione SQLite (`maintenance.py`, `main.py` - Issue #117, PR #139):**
  * Durante le fasi prolungate di bootstrap o di auto-riparazione/housekeeping del database SQLite (`repair_if_malformed`), `/api/health` espone lo stato dettagliato di manutenzione e l'interfaccia web mostra una schermata informativa non bloccante con contatore dei secondi trascorsi e ricaricamento automatico appena i servizi sono pronti (`tests/test_issue_117_maintenance.py`).

### Persistenza & Toggle Manuale Nodi Amazon Echo "eero Built-in" (Issue #135 - @markharrison)
* **Risoluzione Stato Standby/Online & Controllo Esplicito per Estensori a Zero Client (`poller.py`, `db.py`, `index.html`):**
  * Eliminata la sovra-inclusione degli speaker Echo privi di funzione extender e affinata la risoluzione dello stato operativo tramite `wireless_mode` e connettività della stazione Wi-Fi (`tests/test_issue_135_echo_nodes.py`).
  * Aggiunto il flag persistente `is_echo_builtin` nella tabella `device_metadata` con relativo toggle manuale (`🔊`) nel modale dettagli dispositivo, consentendo di fissare stabilmente nella topologia mesh anche gli estensori Amazon Echo con 0 client connessi.
  * Incrementato `BUILD_NUMBER` a `5` per forzare il refresh automatico dei file di localizzazione nella cache del browser.

### Toolbar Dispositivi Responsive, Sidebar, Fix Modale Login 1Password & Aggiornamenti Synology (Issues #121, #142, PR #138, PR #141 - @todddube, @DannyFeliz, @jonmacdonald)
* **Toolbar Dispositivi & Navigazione Sidebar (`index.html`, `app.js` - PR #138):**
  * Ottimizzata la barra strumenti della vista Dispositivi per mantenere visibili e accessibili tutti i filtri e selettori anche su tablet e schermi in orientamento verticale (portrait), aggiunte le descrizioni hover sulle voci della sidebar e reso più immediato il selettore del tema.
* **Compatibilità Password Manager sulla Modale di Login Locale (`index.html` - Issue #142):**
  * Sostituito `@click.self` con `@mousedown.self` sullo sfondo della modale di autenticazione locale, evitando che la selezione di una credenziale dal popup di 1Password o altri password manager chiuda accidentalmente la finestra di login.
* **Aggiornamenti Automatici su Synology DSM & FAQ In-App (`deploy/synology/README.md`, Manuale Cap. 08 - Issue #121, PR #141):**
  * Documentata la procedura completa di aggiornamento automatico pianificato tramite *Utilità di pianificazione* (Task Scheduler) di Synology DSM 7.2+ e riallineata la FAQ sugli aggiornamenti container nel capitolo Troubleshooting di tutte le 9 lingue.

## [1.7.0 Build 4] - 2026-11-18

### Preservazione Record DNS Locali Personalizzati su Pi-hole & Risoluzione Nomi Top Bandwidth Hogs (Issue #134, #133 - @SecurityJon)
* **Preservazione Integrale dei Record DNS Locali Personalizzati su Pi-hole (`dns_manager.py` - Issue #134):**
  * Rimosso il controllo inverso IP-to-hostname (`active_ip_to_host`) nelle procedure di sincronizzazione sia per Pi-hole v6 che per Pi-hole v5 legacy.
  * La rimozione automatica dei record obsoleti (`prune_stale_ips`) ora opera rigorosamente con criterio di allowlist: vengono aggiornati o potati unicamente i record i cui domini appartengono agli apparati gestiti dalla dashboard e il cui indirizzo IP è effettivamente variato.
  * Qualsiasi record DNS locale, alias o CNAME configurato manualmente su Pi-hole (es. `plex.home`, `vault.home` puntanti all'IP di un server o NAS sulla LAN) viene preservato integralmente e mai cancellato o sovrascritto.
  * Aggiunti test di regressione dedicati (`test_issue_134_pihole_unmanaged.py`) che validano la conservazione di tutti i record locali non gestiti durante la sincronizzazione batch REST (`PATCH /api/config`) e fallback `PUT/DELETE`.
* **Risoluzione Nomi Dispositivi e Nickname nella Panoramica Top Bandwidth Hogs (`network.py`, `db.py` - Issue #133):**
  * Nelle query aggregate (`GROUP BY mac_address`) sulle tabelle storiche `device_usage_history` e `device_usage_hourly`, introdotta una `LEFT JOIN` con `device_metadata` e la clausola `COALESCE(m.custom_name, h.hostname, h.mac_address)`, impedendo a SQLite di selezionare arbitrariamente l'identificativo MAC grezzo del primo campionamento.
  * L'endpoint `/api/network/top-hogs` ora arricchisce proattivamente ogni elemento restituito con la cache in tempo reale del `background_poller` (`nickname`, `custom_name`, `hostname`) e con le annotazioni persistenti di `device_metadata`, allineando la scheda panoramica al modale di dettaglio dispositivo.
  * Nella registrazione dei nuovi campioni di telemetria (`record_device_usage_samples`), invertito l'ordine di priorità per favorire `custom_name` e il `nickname` eero rispetto all'hostname DHCP di base.
  * Supportato il parametro `hours` in `get_top_bandwidth_hogs` rimuovendo il vecchio stub non implementato.
  * Aggiunti test di regressione dedicati (`test_issue_133_top_hogs_names.py`).
* **Riconoscimento & Ringraziamenti Speciali (@SecurityJon):**
  * Inserito **@SecurityJon** nella *Community Hall of Fame & Special Thanks* in `README.md` (sezioni IT ed EN), nella Knowledge Base di progetto e nel modale in-app *About & Crediti* della Dashboard in tutte le 9 lingue europee.

## [1.7.0 Build 3] - 2026-11-17

### Rilevamento Sessioni Read-Only & Supporto App Password Pi-hole v6 (Issue #132 - @SecurityJon)
* **Verifica Proattiva Permessi di Scrittura nel Test Connessione (`dns_manager.py`):**
  * Introdotta una sonda di scrittura non distruttiva (`PATCH /api/config`) nel test di connettività Pi-hole v6 (`_test_pihole`) per rilevare preventivamente se la sessione dispone dei privilegi per modificare la configurazione dei record DNS.
  * In presenza di sessioni in sola lettura (generate tramite App Password di Pi-hole v6 senza il parametro `app_sudo` abilitato), il test segnala immediatamente l'esito negativo con codice HTTP 403 e messaggio esplicativo `dns.pihole_v6_readonly_error`, prevenendo falsi positivi di connessione riuscita.
* **Gestione Resiliente & Interruzione Immediata durante il Sync (`dns_manager.py`):**
  * In `_sync_single_pihole`, intercettato l'errore HTTP 403 (`read-only` / `not allowed to modify`) sia nella chiamata batch `PATCH` sia nel loop di fallback `PUT`. La sincronizzazione si interrompe istantaneamente restituendo la notifica localizzata, evitando decine di tentativi `PUT` falliti e proteggendo i log di sistema da messaggi ridondanti.
* **Placeholder & Messaggi Guida Localizzati in 9 Lingue (`dns.json`, `locales/*.json`):**
  * Aggiornato il placeholder del campo token/password per Pi-hole in tutte le 9 lingue supportate (en, it, de, es, fr, nl, pl, pt, el), indicando chiaramente che per la v6 è consigliata la Password Web di amministrazione oppure una App Password con `app_sudo` attivo.
  * Aggiunto il messaggio d'aiuto `pihole_v6_readonly_error` in tutte le lingue per guidare l'utente alla risoluzione istantanea senza necessità di interventi su configurazioni o container.
* **Pianificazione Funzionalità Rete Ospiti su Roadmap (Issue #131 - @SecurityJon):**
  * Formalizzata in `ROADMAP.md` sotto la release **v1.8.1** l'integrazione completa dei dispositivi su rete ospiti: mappatura `is_guest` in `_normalize_device()`, badge visivo e filtri rapidi dedicati nella tabella e schede dispositivi, ed esposizione dell'attributo `is_guest` nel topic MQTT per automazioni Home Assistant.

## [1.7.0 Build 2] - 2026-11-17

### Correzioni Notifiche Ntfy, Persistenza Automazioni & Regole Firewall IPv6 (Issue #90 - @le0-o0o)
* **Persistenza Notifiche Ntfy & Automazioni con Local Auth / RBAC (`app.js`, `automations.py`):**
  * Risolto il problema per cui le impostazioni di notifica Ntfy (e altri canali) sembravano salvate ma si resettavano al ricaricamento della pagina. Le chiamate `fetch` su `saveNotificationSettings()`, `fetchNotificationSettings()` e `testNotifications()` ora includono gli header di autenticazione `this.getAuthHeaders()`, prevenendo il rifiuto `401 Unauthorized` / `403 Forbidden` quando è attiva la sicurezza locale (`REQUIRE_LOCAL_AUTH=true`).
  * Estesa la protezione con `this.getAuthHeaders()` e verifica `if (!res.ok)` a tutte le funzioni operative di controllo in background (`saveNightMode`, `fetchNightMode`, `toggleFocusMode`, `fetchFocusMode`, `saveDnsSettings`, `saveAdGuardSettings`, `saveMqttSettings`, `saveDigestSettings`, `triggerDigest`).
  * Inserito il controllo `if (!res.ok)` con parsing del messaggio di errore restituito dal server e notifica toast esplicita all'utente in caso di fallimento.
  * Mascheramento di sicurezza del token privato `ntfy_token` tramite `_NOTIFICATION_SECRET_FIELDS` su `GET /api/automations/notifications`.

* **Risoluzione Robusta & Fallback Endpoint Firewall IPv6 Pinhole (`eero_client.py`, `network.py`):**
  * Risolto l'errore `HTTP 404 Not Found` su `GET /2.2/networks//firewall_rules`: `get_ipv6_firewall_rules`, `add_ipv6_firewall_rule`, `delete_ipv6_firewall_rule`, `run_placement_test`, `get_guardian_vpn_status`, `set_guardian_vpn_status` e `register_eero_node` risolvono ora preventivamente il `current_network_id` invocando `await self.fetch_account_info()` se non ancora presente in memoria.
  * Applicata la sanificazione rigorosa di `clean_net_id` (strip e rimozione dei caratteri slash finali/iniziali).
  * Aggiunto il meccanismo di fallback automatico ad endpoint cloud alternativi (`/networks/{id}/firewall_rules`, `/networks/{id}/ipv6/firewall_rules`, `/networks/{id}/pinholes`) ed estrazione delle regole embedded dai dettagli della rete.
  * Messaggio di diagnostica esplicito ed esplicativo qualora il Cloud API risponda 404 a causa di reti eero in **Bridge Mode** (dove la gestione firewall pinhole è disattivata dall'architettura eero) o con protocollo IPv6 disabilitato nell'app eero.

## [1.7.0] - 2026-11-16

### Dashboard Semplificata per Utenti Base & Controllo Accessi RBAC
* **Vista Semplificata Reattiva:** Introduzione di una modalità alternativa ultra-pulita nella Panoramica (Overview) dedicata agli utenti non tecnici o con profilo Viewer, con persistenza della selezione in `localStorage`.
* **Top Card Essenziali:** Schede WAN, Nodi e Client private di elementi tecnici di disturbo (esclusi IP WAN/LAN, IPv6, subnet, DNS e firmware OS), con punteggio e barra Salute Rete, ISP, conteggio nodi operativi e speed test con andamento sparkline.
* **Immagini Nodi Mesh Ingrandite a 80×80 px:** Card dei dispositivi eero arricchite con riquadri visivi in alta definizione (`w-20 h-20`), badge dedicati (Gateway / Echo Built-in) e rimozione dei pulsanti di riavvio non necessari agli utenti base.
* **Navigazione Rapida:** Riattivata l'interattività completa con click sulla card WAN (apertura modale Salute Rete) e sulla card Client Connessi / conteggio nodi (reindirizzamento immediato ai dispositivi attivi).
* **Nuovi Permessi RBAC Granulari:** Aggiunti `action_toggle_demo` (possibilità di attivare/disattivare la modalità demo) e `action_change_language` (possibilità di modificare la lingua di sistema e interfaccia) nel catalogo delle autorizzazioni per ruoli e utenti locali.

### Vista a Schede Dispositivi & Dettagli Modificabili (PR #107 - @todddube)
* **Schede compatte:** interruttore Elenco/Schede, 3–4 dispositivi per riga con tutti i campi, animazione live durante il traffico, nome/IP cliccabili nell'elenco, ricerca più stretta e filtri più larghi.
* **Modale dettagli:** cambio profilo sul posto con conferma, categoria scelta tramite icone con ripristino automatico, hostname segnalato dal dispositivo, produttore/modello, ultima attività, standard e larghezza Wi-Fi, flag rete ospiti.
* **Sicurezza e MQTT:** `POST /api/devices/{mac}/profile` richiede `action_edit_devices`; limite tracker MQTT portato a 1000 con avviso nel log se superato.
* **Schede Dashboard:** WAN (punteggio salute, badge IPv6, ultimo aggiornamento; clic apre il modale Salute), Gateway (modello, subnet, firmware, nodi mesh online), Client Connessi (ripartizione 6/5/2.4 GHz e cablati, noti/ospiti/nuovi) e Ultimo Speed Test (ping, voto bufferbloat, andamento download, medie e numero di test; clic apre la pagina Speed Test).
* **Scorciatoie verso Dispositivi:** il clic su Client Connessi o sulla riga "Client connessi" di un nodo mesh apre Dispositivi con il filtro "Solo connessi" (e il nodo) già impostato.
* **Correzione aggiornamento elenco:** dopo il salvataggio di categoria/icona/note nel modale, l'elenco si aggiorna subito: `POST /api/devices/{mac}/metadata` aggiorna anche la cache RAM del poller, con le stesse regole di unione dei metadati del ciclo di polling.
* **Documentazione e traduzioni:** capitoli 3, 4, 5 e 12 del manuale (EN/IT), README, backlog in `docs/DEVICE_DETAILS_ENHANCEMENTS.md`; nuove chiavi UI tradotte anche in de, el, es, fr, nl, pl e pt.
* **Immagini Prodotti eero nella Home:** aggiunte le 20 immagini ufficiali dei dispositivi eero (`app/static/img/products/`, helper `getEeroProductImage`) visualizzate accanto a nome e modello di ogni nodo mesh (con icona dedicata per i nodi Echo Built-in).

### Autenticazione Nativa Amazon OAuth2 / PKCE (Issue #93 - @davidpshaw)
* **Flusso OpenID / OAuth2 con PKCE S256 (RFC 7636):**
  * Generazione crittografica di `code_verifier` e `code_challenge` S256 (`generate_amazon_oauth_url`) ed exchange sicuro dell'authorization code (`exchange_amazon_oauth_code`) con l'endpoint token Amazon ed eero Cloud (`/2.2/login/amazon`) tramite flusso `device_auth_access`.
  * Nuovi endpoint REST `GET /api/auth/amazon/login-url` e `POST /api/auth/amazon/exchange` protetti da rate limiter per consentire l'accesso nativo agli account eero collegati ad Amazon senza errori `401 Unauthorized` / `error.login.unknown`.
  * Sezione dedicata **"Accedi con Amazon (OAuth2 / PKCE)"** integrata nella modale di autenticazione Cloud (`index.html`) con **istruzioni guidate in 3 passaggi** visibili immediatamente in tutte e 9 le lingue per copiare l'URL `/ap/maplanding`.

### Nodi Mesh Extender Amazon Echo "eero Built-in" (Issue #96 - @markharrison)
* **Riconoscimento Automatico & Sintesi Nodi `eero Built-in` (`reconcile_echo_extender_nodes`):**
  * Intercettazione automatica degli speaker Amazon Echo (Echo Dot, Echo Spot, Echo 4th Gen) che estendono la rete Wi-Fi tramite **eero Built-in**, correlando i campi `proxied_nodes`, `source.is_proxied_node` e `source.location` con i dispositivi Echo rilevati nella LAN.
  * Visualizzazione dei nodi Echo nella griglia **Mesh Topology & eero Nodes** con badge distintivo **`eero Built-in`**, stato real-time, conteggio dei client agganciati (`connected_clients_count`) e nascondimento automatico del pulsante *"Restart Node"* per i nodi virtuali.
  * Persistenza in RAM dei nodi extender noti tra cicli di polling (`_known_echo_specs`), inclusione degli Echo attivi anche con 0 client associati, isolamento dello stato online del nodo da disconnessioni temporanee dei client e flag `connected=True` sui client Echo per garantire lo stato `home` sul device tracker MQTT di Home Assistant.

### Elezione Corretta Primary Gateway in Bridge Mode (Issues #105, #129 - @ncolon, @tef67)
* **Priorità a `is_primary_node` & Neighbor LLDP Upstream (`_is_gateway_node`):**
  * In modalità Bridge (dove `gateway: false` su tutti gli eero e `gateway_ip` è assente), l'elezione del Gateway Primario verifica in ordine prioritario i flag booleani nativi `is_primary_node: True` e `isPrimaryNode: True` (risolvendo le anomalie di elezione in reti a nodi multipli tutti cablati - Issue #129) e la presenza di un apparato non-eero (`EdgeRouter`, switch/router ISP) tra i neighbor LLDP della porta WAN (`has_upstream_wan_lldp`), evitando che venga eletto arbitrariamente il primo nodo cablato in ordine alfabetico.

### Pi-hole v6, AdGuard Home & DNS Sync Resiliente (Issues #98, #99 - @Hatton920, @jpatchMC)
* **Unico Proprietario per Indirizzo IPv4 (`ip_owner` - Issue #99):**
  * Quando un indirizzo IP viene riassegnato dal DHCP a un nuovo apparato mentre il vecchio client resta in cache come offline, `_prepare_clients_payload()` assegna l'IP esclusivamente al client attivo (o con `last_active` più recente), rimuove gli IP stantii in `_merge_adguard_client_data()` ed esegue il pruning automatico dei record `dns.hosts` in conflitto su Pi-hole v6 (`_sync_single_pihole`) e AdGuard Home (`_sync_single_adguard`).
* **Preferenza IPv4, Custom & Split DNS nel Resolver e Preservazione Credenziali (Issue #98):**
  * Ordinamento prioritario dei record `AF_INET` (IPv4) rispetto ad `AF_INET6` (IPv6) in `_cached_getaddrinfo()` per prevenire `ConnectTimeout` nei container Docker IPv4-only quando un FQDN locale espone anche record `AAAA`.
  * Supporto nativo **Custom & Split DNS** in `dns_cache.py` tramite `CUSTOM_DNS_SERVERS` e `CUSTOM_DNS_DOMAINS` (es. `*.casa.lan=192.168.4.13`), consentendo al container di risolvere FQDN interni tramite server DNS locali (BIND / AdGuard / Pi-hole) con query UDP dirette e fallback automatico al DNS di sistema senza dover modificare `docker-compose.yml`.
  * Formattazione diagnostica esplicita (`_describe_dns_exception`) per le eccezioni `httpx` prive di messaggio testuale e caricamento delle password salvate in `scan_all_adguard_instances()`.
  * Richiesta esplicita di reinserimento password nella UI (`saved_url`) solo quando viene modificato l'URL di un'istanza DNS esistente per prevenire invii involontari di credenziali verso un host differente.

### Home Assistant MQTT: Unità `Mbit/s`, Telemetria Live Rapida, `last_seen_connected`, Rename Dinamico & Purge Gone-Away (Issues #101, #103, #104, #128 - @markharrison, @jpatchMC)
* **Unità Standard `Mbit/s` & Intervallo Telemetria Live Separato (Issue #104):**
  * Aggiornato `unit_of_measurement` da `"Mbps"` a `"Mbit/s"` sui sensori `wan_download` e `wan_upload` per piena conformità con `SensorDeviceClass.DATA_RATE` di Home Assistant.
  * Introdotto `MQTT_LIVE_INTERVAL` / `live_interval` (configurabile da `.env` e dalla modale UI MQTT; `0` = disabilitato) con metodo dedicato `publish_live_telemetry()` per pubblicare ad alta frequenza (es. ogni 5s) i soli sensori live (`wan_download`, `wan_upload`, `clients_count` e `{base_topic}/live`) lasciando `device_tracker` e sensori lenti sull'intervallo standard `publish_interval`.
* **Attributo `last_seen_connected` (Issue #101):** Aggiunto l'attributo `"last_seen_connected"` (valorizzato con `last_active`) sul topic JSON degli attributi di ogni `device_tracker`.
* **Ri-pubblicazione Automatica Discovery al Cambio Nome (Issue #103):** Evoluto `_published_tracker_configs` in dizionario `mac -> hostname` così che il topic `config` venga immediatamente aggiornato quando un dispositivo acquisisce il proprio hostname reale dopo il primo rilevamento OUI.
* **Pulizia Automatica Dispositivi Rimossi da eero ("gone-away" - Issue #128):** Quando un client scompare dalla rete eero per 2 cicli di polling consecutivi (`_stale_device_counter`), viene inviato un payload vuoto retained sul topic di discovery MQTT (`homeassistant/device_tracker/{mac}/config`) per rimuovere l'entità dal registro di Home Assistant eliminando lo stato residuo `"Unknown"`.

### Security Hardening & Enforcement Globale `REQUIRE_LOCAL_AUTH` (Advisory GHSA-r5vj-jfjp-m88q)
* **Middleware Globale `enforce_local_auth` (`app/main.py`):** Quando `REQUIRE_LOCAL_AUTH=true`, ogni richiesta verso `/api/*` e `/metrics` richiede una sessione valida, ad eccezione della allowlist pubblica esplicita (`GET /api/health`, `GET /api/auth/local/status`, `POST /api/auth/local/setup`, `POST /api/auth/local/login`, `POST /api/auth/local/logout`, `GET /api/system/language`). Esposto anche il flag `require_local_auth` in `GET /api/auth/local/status`.
* **Copertura RBAC Completa & Ruolo `"__admin__"` (`app/routers/*`):** Esteso `require_permission(...)` (incluso il controllo `"__admin__"`) a tutte le rotte di lettura, scrittura ed esportazione precedentemente prive di dipendenza (`auth`, `local_auth`, `automations`, `devices`, `network`, `profiles`, `schedules`, `analytics`, `speedtest`, `system`, `metrics` e `/metrics`).
* **Mascheramento Segreti Notifiche (`app/routers/automations.py`):** `GET /api/automations/notifications` maschera ora token e webhook URL con `"••••••••"` (esponendo i booleani `has_<field>`), mentre `POST /api/automations/notifications` preserva i segreti già salvati quando riceve il placeholder mascherato.
* **Hardening Link Markdown & Rate Limiter Proxy (`app.js`, `rate_limiter.py`):** Bloccati i link protocol-relative `//host` in `renderSimpleMarkdown()` e limitata la fiducia negli header `X-Real-IP` / `X-Forwarded-For` in `get_client_ip()` ai soli peer appartenenti a reti proxy private/loopback (`_TRUSTED_PROXY_NETWORKS`).

### Pannelli UI Completi per Pushover, Discord, Webhook & Ntfy (Issues #90, #100 - @rvs007, @le0-o0o)
* **Dispatcher Nativo Ntfy (`send_ntfy_message` - Issue #90):** Supporto completo a server `ntfy.sh` o istanze self-hosted con autenticazione Bearer token, priorità e tag negli alert real-time e nel Daily Digest.
* **Controlli Grafici Completi in Impostazioni → Controlli (Issue #100):** Esposti nella card **Notifiche & Webhook** i toggle di attivazione e i campi credenziali per **Telegram**, **Generic Webhook**, **Discord**, **Pushover** e **Ntfy (sh)**.

### AI Network Diagnostics, Assistente AI Streaming, IPv6 Firewall, Placement Test & Guardian VPN (Issues #90, #102 - @Hatton920, @le0-o0o)
* **Verifica Reale Stato Band Steering (Issue #102):** `diagnostics_service.py` controlla se `band_steering` è già attivo sulla rete prima di suggerirne l'attivazione per i client su 2.4 GHz, proponendo invece consigli mirati di ri-associazione del client o ottimizzazione del posizionamento dei nodi.
* **Gestione Regole Firewall IPv6 (Issue #90):** Nuovi endpoint `GET/POST/DELETE /api/network/ipv6-firewall` e interfaccia visuale in Impostazioni Rete per aprire o revocare porte TCP/UDP sui client IPv6.
* **Placement Test RF, Guardian VPN & Registrazione Nodo via Seriale:** Nuovi endpoint e controlli UI per il test di posizionamento RF dei nodi (`/api/network/placement-test`), stato/toggle Guardian VPN (`/api/network/guardian-vpn`) e aggiunta nodi eero tramite codice seriale (`/api/network/eeros/register`).
* **eero AI Diagnostic Assistant (SSE Streaming):** Assistente interattivo in Impostazioni Rete (`/api/network/assistant`) con analisi contestuale in tempo reale della topologia mesh, salute Wi-Fi e client connessi.

### Espansione a 9 Lingue Europee, Tema OS a 3 Stati & Ricerca Rapida `Ctrl+K` (Issue #86 - @Hatton920)
* **7 Nuove Lingue Europee Complete (`fr`, `es`, `de`, `nl`, `pt`, `pl`, `el`):** Cataloghi frontend (1410 chiavi) e backend (611 chiavi) tradotti al 100% per Francese, Spagnolo, Tedesco, Olandese, Portoghese, Polacco e Greco, oltre a Inglese e Italiano.
* **Selettore Tema a 3 Stati (`Chiaro` / `Scuro` / `Sistema` - Issue #86):** Terzo pulsante esplicito *"Sistema (Auto OS)"* nella sidebar espansa, ciclo a 3 stati nella sidebar compatta e nel drawer mobile con sincronizzazione live `prefers-color-scheme`, meta tag `<meta name="color-scheme" content="light dark">` e sincronizzazione `document.documentElement.style.colorScheme` per il rilevamento nativo del tema OS anche con le estensioni browser Dark Mode disabilitate.
* **Scorciatoia Globale `Ctrl+K` / `Cmd+K`:** Attivazione istantanea della barra di ricerca rapida dispositivi da qualsiasi scheda della dashboard.

### Stabilizzazione Signal Quality & RSSI Historian, Discovery Iniziale e Selettori UI (Issues #110, #112, #113 - @Hatton920, @todddube)
* **Normalizzazione RSSI dBm, Prevenzione Falsi Cablati, Auto-Riparazione SQLite & Popolamento Live Signal Quality (Issue #110):** Parser dedicato `_parse_rssi_dbm` / `parse_rssi_int` in `eero_client.py` e `db.py` per estrarre valori interi in `[-120, -1] dBm` anche da stringhe con unità (`"-78 dBm"`, `"−79 dBm"`, `"-76.4 dBm"`), dizionari annidati (`signal.rx_rssi`, `rx_rate_info`, `wireless_details`) o fallback `signal_avg`, prevenendo la corruzione con gli score a tacche (`1..5`) ed escludendo dal calcolo `eth_speed_cand` gli stati Ethernet privi di carrier (`speed: "NONE"` / `has_carrier: false`) che facevano classificare erroneamente i client Wi-Fi come cablati. L'endpoint `/api/metrics/signal/overview` e `/api/metrics/signal/history` ora uniscono i dispositivi wireless live dalla cache del poller (con fallback client-side `buildLiveSignalOverviewFromDevices()` da `this.devices`, strategia Service Worker network-first per `/static/js/` e `/static/css/` e auto-riparazione SQLite a 3 stadi `repair_if_malformed()` per database corrotti `database disk image is malformed`) così da popolare immediatamente KPI, barre di distribuzione, Weak Signal Watchlist (`< -75 dBm`) e grafico RSSI anche prima dell'accumulo storico SQLite.
* **Soppressione Falsi Positivi "Nuovo Dispositivo" al Primo Login & Isolamento Demo Mode (Issue #112):** Introduzione di `asyncio.Lock()` (`_poll_lock`) nel poller in background, esclusione dei MAC fittizi Demo Mode (`00:1a:2b:3c:4d:*`, `aa:bb:cc:dd:ee:*`) da `_known_macs` e `known_devices` (con pulizia automatica all'avvio del DB) così che il primo ciclo autenticato dopo il login venga sempre trattato come `is_initial_discovery = True` senza tempeste di notifiche per i dispositivi già presenti.
* **Allineamento Selettore Ora Daily Digest & Selettore Dispositivo RSSI in Alpine.js (Issue #113):** Aggiunto binding esplicito `:selected` sulle `<option>` generate dinamicamente con `x-for` nei menu `<select>` dell'orario Daily Digest (`:selected="(h - 1) === Number(digestSettings.hour)"`) e del Signal Historian, garantendo che l'orario salvato nel database venga mostrato correttamente al ricaricamento della pagina.

## [1.6.2] - 2026-10-23

### 🚀 Proposta Intelligente Aggiornamenti con Changelog Ridotto & Decisione Utente
* **✨ Changelog Ridotto Dinamico (`extract_condensed_changelog`):**
  * Analisi e sintesi automatica delle note di rilascio locali (`changelog.md`) o remote (GitHub Releases / Docker Hub) per estrarre 4–8 punti salienti immediati, privi di marcature rumorose o tag Issue/PR.
  * Esposto sia come funzione standalone di modulo che come metodo statico su `UpdaterService`.
* **🌐 Nuovo Endpoint REST (`GET /api/system/update/changelog`):**
  * Restituisce versione bersaglio, changelog ridotto sintetico e note di rilascio integrali per qualsiasi release o per l'aggiornamento pendente.
* **⚡ Banner Reattivo di Proposta Aggiornamento & Decisione Utente:**
  * Banner Fluent in rilievo con badge di transizione versione (`v1.6.2 → vX.Y.Z`) e visualizzazione sintetica delle novità rilevanti.
  * Tre opzioni operative istantanee:
    1. **⚡ Procedi con l'aggiornamento:** trigger diretto 1-click se il socket Docker è presente o apertura facilitata del modale con comando CLI pronto alla copia.
    2. **Note Complete & Dettagli:** consultazione approfondita delle note di rilascio dettagliate.
    3. **Ricordamelo più tardi:** posticipo della notifica per la sessione utente corrente tramite `sessionStorage`.
* **📑 Modale Aggiornamenti & Scheda Impostazioni Potenziati:**
  * Visualizzazione prioritaria dei punti salienti del changelog ridotto con toggle fluido ("Mostra tutte le note complete" / "Nascondi note complete") sia nel modale `#updateModal` che nella scheda Aggiornamenti.
* **🛡️ Suite di Test Pre-Rilascio Estesa (Modulo 37):**
  * 41 nuove asserzioni per la validazione di regex, estrazione dei punti salienti, endpoint REST, parità al 100% delle chiavi i18n (`it.json`/`en.json`) e integrità dei binding Alpine.js (1536 test totali superati al 100%).

### 🛡️ Vulnerability Assessment & Security Hardening
* **🔒 Chiusura & Protezione Granulare Access Control (RBAC):**
  * Protetta la route sensibile di riavvio container `/api/system/update/trigger` con controllo di autorizzazione RBAC (`action_manage_rules`).
  * Aggiunte protezioni di autorizzazione e sessione su `/api/automations/digest`, `/api/automations/notifications/test`, `/api/automations/alerts/read`, `/api/network/leds` e `/api/system/eero-news/refresh`.
* **🚫 Protezione Anti Brute-Force & Sliding Window Rate Limiting:**
  * Introdotto un modulo leggero `InMemoryRateLimiter` a zero dipendenze per mitigare attacchi a dizionario e abusi su login locale (`/api/auth/local/login`) e login cloud eero (`/api/auth/login`, `/api/auth/verify`), applicando una soglia di 5 tentativi/minuto con blocco temporaneo (HTTP 429 Too Many Requests con header `Retry-After`).
* **🌐 Mitigazione SSRF su DNS Manager:**
  * Implementata la funzione `is_safe_dns_url()` in `dns_manager.py` che blocca in modo proattivo richieste verso indirizzi di link-local metadata cloud (`169.254.0.0/16`, `fe80::/10`) e hostname di metadata riservati.
* **🛡️ Prevenzione Client-Side XSS:**
  * Sanitizzazione rigorosa dello schema degli URL in `renderSimpleMarkdown()` (`app.js`), accettando esclusivamente protocolli sicuri (`http://`, `https://`, `mailto:`, `#`, `/`) e neutralizzando protocolli pericolosi come `javascript:`, `data:` o `vbscript:` in tag `<span>` inerti.
  * Isolamento ed escape HTML dei testi dell'AI Diagnostic Summary (`narrative_it` / `narrative_en`) prima del rendering nel DOM.
* **🔒 Header di Sicurezza HTTP & Flag Cookie Dinamico:**
  * Aggiunto middleware in `main.py` per l'iniezione automatica dei security headers raccomandati da OWASP: `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin` e `Permissions-Policy`.
  * Rilevamento dinamico dell'ambiente HTTPS (anche dietro reverse proxy TLS) per abilitare automaticamente il flag `Secure` sui cookie di sessione.

### 🌐 Parità Completa Traduzioni Frontend & Backend (PR #79 - @todddube)
* **💯 100% Parità Cataloghi Linguistici:**
  * Allineati completamente tutti i cataloghi di traduzione: 457 chiavi backend e 1051 chiavi frontend in `en.json` e `it.json`.
  * Risolte tutte le discrepanze residue e aggiunti controlli continui di parità e conformità stringhe.

### 🛡️ Sanificazione Hostname RFC 1123 per Pi-hole v6 & Rimozione 404 Endpoint (Issue #83 - @richlilly2004)
* **🏷️ Sanificazione Rigorosa Hostname DNS (`_sanitize_dns_hostname`):**
  * Introdotta sanificazione conforme a RFC 1123 in `dns_manager.py`: rimozione di caratteri speciali, conversione di parentesi e simboli in trattini `-`, trim dei trattini e fallback ad alias o MAC address.
  * Prevenzione del fallimento a cascata del payload atomico `PATCH /api/config` su Pi-hole v6 causato da apparati con nomi contenenti parentesi (es. `Amazon Echo (G4)`).
* **🧹 Eliminazione 404 Endpoint Probe (`eero_client.py`):**
  * Rimossa la richiesta ridondante a `/2.2/networks/{id}/port_forwards` nel ciclo di polling, eliminando definitivamente lo spam di log di errore 404.

### ⚙️ Persistenza & Caricamento Resiliente Configurazione MQTT (Issue #81 - @jpatchMC)
* **🔄 Compatibilità Payload e Modello Dati REST:**
  * Allineato l'endpoint `/api/automations/mqtt/config` esponendo sia l'oggetto annidato `config` che le chiavi root per massima retrocompatibilità.
  * Aggiunto supporto bi-direzionale in `mqtt_client.py` per i parametri `discovery_prefix` e `homeassistant_prefix`.
  * Destrutturazione difensiva in `app.js` (`res.data.config || res.data`) che assicura il caricamento e il salvataggio affidabile di credenziali e parametri broker.

### 🦊 Risoluzione Glitch Layout Tabella Dispositivi su Firefox (Issue #80 - @jpatchMC)
* **🖥️ Correzione Rendering Gecko Non-Chromium:**
  * Rimosso il blocco `<colgroup>` contenente direttive dinamiche `<col x-show="...">` in `index.html`.
  * Affidamento del reflow e dei vincoli di larghezza direttamente alle celle `th`/`td`, eliminando collassi di colonne, mancati render e sfarfallii allo scroll su Firefox.

### 🔔 Serializzazione Payload Webhook & Isolamento Canali Notifiche (Issue #85 - @Hatton920)
* **📦 Serializzazione Difensiva (`_json_safe`):**
  * Aggiunta serializzazione ricorsiva in `notifications.py` per convertire oggetti complessi (`datetime`, `set`, generatori) in tipi JSON nativi prima della trasmissione.
  * Risolto il blocco silente (`TypeError`) delle notifiche istantanee di nodo offline e nuovo dispositivo verso Home Assistant e webhook generici.
* **🔒 Isolamento Canali & Pre-popolamento MAC:**
  * Isolato l'invio su ciascun canale (Webhook, Discord, Telegram, Pushover) in blocchi `try/except` indipendenti.
  * Corretto il check di abilitazione (`"true" if webhook_url else "false"`) per supportare configurazioni impostate da web UI senza variabile `.env`.
  * Inizializzazione di `_known_macs` su SQLite all'avvio in `poller.py` per azzerare i falsi allarmi "Nuovo Dispositivo" al riavvio del container.

### 🎨 Rifiniture UI/UX, Localizzazione & Nomi Dispositivi Troncati (Issue #84 - @XprofQ)
* **✨ 11 Perfezionamenti Mirati:**
  1. Localizzati tutti gli header e sottotitoli della modale di configurazione iniziale amministratore.
  2. Icone categoria apparati dinamiche in tabella tramite Fluent icons basate su `dev.custom_icon || dev.category || dev.device_type`.
  3. Spinner Live Log Viewer localizzato con `t('logs.loading')`.
  4. Prevenzione dell'a-capo del testo "Mbps" nella card Throughput WAN con `whitespace-nowrap`.
  5. Preservate le note di rilascio GitHub originali in lingua inglese in `updater.py`.
  6. Badge topologia `(Estimated)` / `(Stimata)` localizzato reattivamente tramite `dashboard.backhaul_estimated`.
  7. Dropdown Top Bandwidth Hogs provvisti di etichette fallback corrette ("All" / "Tutti"), estensione a 30 elementi e correzione della logica cablati (`raw_wired !== false`).
  8. Formattazione range qualità segnale Wi-Fi localizzata in entrambe le lingue (`-51 to -65 dBm` / `-51 a -65 dBm`).
  9. Verificata la piena localizzazione della checkbox "Ricordami" nel sign-in amministratore.
  10. Colonna nome apparato `.device-col-name` allargata a `16.5rem`, clamp a 2 righe e tooltip `:title` al passaggio del mouse.
  11. Mesh Device Density localizzato in `clients/node` / `client/nodo` via `analytics.clients_per_node`.

### 🧹 Refactoring Architetturale i18n & Isolamento Test Suite (Issue #82 - @todddube)
* **🗑️ Rimozione Dead Code & Traduttori Legacy:**
  * Eliminata `translatePillarSummaryEn` (~35 righe) e semplificati i getter di salute in `app.js` rimuovendo espressioni regolari e mapping manuali obsoleti.
  * Standardizzate le stringhe d'errore e i log in inglese in `retention_worker.py`.
* **🌐 Elementi Coinvolti Salute Rete Localizzati:**
  * Aggiunto `affected_items_i18n` a tutti gli 8 generatori di penalità in `poller.py` e `suggested_eero_name_i18n` in `diagnostics_service.py`, visualizzati dinamicamente nella lingua del visualizzatore.
* **🛡️ Isolamento Suite di Test Pre-Rilascio:**
  * Inserito fallback automatico a cartella temporanea (`tempfile.mkdtemp()`) in `scripts/run_pre_release_tests.py` se `DATA_DIR` non è definita, proteggendo il database e la sessione reale da cancellazioni durante i test.

### 🔒 Logging Dettagliato Errori Certificato TLS nel DNS Manager (Issue #89 - @todddube)
* **🔍 Diagnostica Immediata `SSLCertVerificationError`:**
  * Intercettazione esplicita degli errori di convalida SSL/TLS (`CERTIFICATE_VERIFY_FAILED`, mismatch di hostname, certificati autofirmati privi di CA di root di sistema) nelle chiamate HTTP client verso AdGuard Home, Pi-hole e Technitium DNS.
  * Registrazione di log di avviso chiari ed esplicativi che indirizzano l'amministratore alla causa specifica (es. import certificato CA o toggle verifica SSL).

### 🕒 Fuso Orario Locale del Browser nei Log di Sistema (Issue #91 - @Hatton920)
* **🌐 Visualizzazione Timestamp nel Fuso Orario del Client:**
  * I timestamp ISO degli eventi nel visualizzatore log di sistema vengono convertiti e renderizzati nell'orario locale del browser client in base alla lingua dell'utente (`it-IT` / `en-US`).
* **🔄 Toggle Rapido Locale / UTC con Persistenza:**
  * Aggiunto pulsante toggle Fluent compatto nell'header del log viewer (`app.js`, `index.html`) per alternare istantaneamente tra fuso orario locale del browser e tempo UTC, memorizzando la scelta in `localStorage`.

### 🧹 Gestione Retention & Pulizia Manuale Indirizzi IPv6 ULA (Issue #88 - @EnricoFlammini)
* **⏱️ Retention Periodica Ridotta a 7 Giorni:**
  * Ridotto il periodo di conservazione degli indirizzi IP scoperti via NDP / AdGuard in `cleanup_stale_discovered_ips()` da 30 a 7 giorni, prevenendo la saturazione della tabella da indirizzi temporanei SLAAC/privacy.
* **🏷️ Limitazione a 5 Indirizzi ULA per Dispositivo:**
  * Capping a un massimo di 5 indirizzi ULA più recenti per apparato nel caricamento in memoria (`poller.py`) e nell'arricchimento visuale (`enrichment_service.py`), con contenitore scrollabile e contatore badge.
* **🧼 Endpoint & Pulsante Reset ULA Manuale:**
  * Introdotto l'endpoint protetto `POST /api/devices/{mac}/clear-ula` (`action_edit_devices`) e il pulsante *"Pulisci ULA"* con conferma e toast di notifica nella modale di dettaglio apparato (`#deviceModal`).

### 🏠 Home Assistant MQTT Device Tracker: Stato Presenza & Scalabilità (Issue #92 - @jpatchMC)
* **📍 Tracciamento Presenza Dispositivi Sconnessi (`not_home`):**
  * Pubblicazione immediata dello stato `not_home` sul topic di stato quando un dispositivo si disconnette dalla rete eero o passa offline, risolvendo il blocco delle automazioni Home Assistant basate su presenza.
* **🚀 Rimozione Hard Limit 50 Dispositivi & Pacing Asincrono:**
  * Esteso il limite massimo di client tracciati contemporaneamente a 250 con pacing non bloccante (`asyncio.sleep(0.005)` ogni 10 dispositivi) per preservare le performance del broker MQTT.
* **🎯 Deduplicazione Config Topic Retained:**
  * Il payload di discovery per ciascun `device_tracker` viene ora pubblicato con flag `retain=True` unicamente al primo rilevamento dell'apparato o al riavvio, eliminando overhead e spam di discovery ad ogni intervallo di telemetria.

### 🌐 Parità Completa Traduzioni & Layout Banda/Canale (PR #94 & PR #95 - @todddube)
* **📐 Disposizione Compatta Frequenza e Canale:**
  * Incolonnamento verticale della frequenza Wi-Fi (2.4 GHz, 5 GHz, 6 GHz) direttamente sopra il numero di canale per una migliore leggibilità su schermi a media risoluzione.
* **💯 Parità Totale Cataloghi i18n:**
  * Allineate le ultime chiavi nei cataloghi di localizzazione frontend e backend.

## [1.6.1] - 2026-10-17

### 🌐 Bilinguismo Completo Impostazioni & Rimozione FOUT Caricamento (PR #78 - @todddube)
* **🌐 Traduzione Integrale Sezioni e Modali Impostazioni (IT/EN):**
  * Risolto il rendering di stringhe hardcoded in lingua italiana quando la lingua selezionata è l'inglese nelle schede Controlli, Utenti, Backup, Esportazione Dati e Aggiornamenti.
  * Localizzate completamente le modali di sistema: Gateway MQTT & Home Assistant Discovery, Schedulazioni Orarie, Pulizia Log e Aggiornamento Container Docker.
  * Sostituiti tutti gli operatori ternari inline `currentLanguage === 'it'` con chiavi dedicate in `en.json` e `it.json` e interpolazione nativa dei parametri (`version`, `minutes`, `time`).
* **⚡ Prevenzione del Flash dei Testi Non Tradotti (FOUT / Loading Flash):**
  * Introdotta la classe transitoria `body.i18n-pending` (`visibility: hidden`) rimossa istantaneamente non appena il payload delle traduzioni JSON è caricato via `setLanguage()`.
  * Integrato un fallback CSS automatico a 4 secondi (`animation: i18n-reveal`) che rivela comunque la pagina in caso di timeout della rete o mancato caricamento dei file di lingua.
* **💯 Parità Perfetta delle Chiavi di Localizzazione:**
  * Allineati al 100% i file `en.json` e `it.json` con 974 chiavi ciascuno, colmando chiavi orfane o mancanti (`logs.management`, `nav.eero_news_short`).

### ⚡ Risoluzione Bug Bufferbloat WAN & Localizzazione Abbreviazioni Durata (Issue #71 - @XprofQ / @todddube)
* **⚡ Correzione Rilevamento Grado Bufferbloat su Frontend (`getBufferbloatGrade`):**
  * Risolto il bug per cui il badge Bufferbloat nella pagina Speed Test restituiva sistematicamente `"n/a Non Disponibile"`, nonostante il test fosse registrato con successo nel database SQLite e visualizzato correttamente nella Live Console.
  * `getBufferbloatGrade()` in `app.js` riconosce ora direttamente i campi `st.bufferbloat_grade`, `st.ping_under_load` e `st.bufferbloat_delta_ms` esposti da backend e database.
* **🌐 Traduzione e Bilinguismo Completo per Bufferbloat (IT/EN):**
  * Rimossi tutti i testi hardcoded in lingua italiana dal calcolatore di rating client.
  * Aggiunte chiavi dedicate in `it.json` ed `en.json` (`label_a_plus` .. `label_f`, `not_available`): le valutazioni sono ora tradotte dinamicamente (`Optimal`, `Very Good`, `Good`, `Fair`, `High Latency`, `Critical`, `Not Available`).
* **🔄 Caricamento Istantaneo Speed Test all'Avvio (`refreshAllData`):**
  * Inserito `this.loadSpeedtestData()` in `refreshAllData()`, assicurando la disponibilità immediata del grafico, dello storico e del rating Bufferbloat fin dal primo caricamento della dashboard senza richiedere il click preventivo sulla scheda Speed Test.
* **📡 Arricchimento Cache Speedtest in Poller (`poller.py`):**
  * `cached_network["speedtest"]` viene arricchita automaticamente con le misurazioni di Bufferbloat dall'ultimo record SQLite valido, colmando il divario con i payload cloud eero nativi che non includono i test sotto carico.
* **⏱️ Abbreviazioni Durata Localizzate in Retention Policy (`index.html`):**
  * Sostituiti i tag statici `7gg`, `15gg`, `1m` nei pulsanti di retention log con espressioni Alpine reattive alla lingua selezionata: `7d`, `15d`, `1mo` per l'inglese, `7gg`, `15gg`, `1m` per l'italiano.
  * Aggiornata la dicitura `retention_30d` in `en.json` in `"1 Month (1mo)"`.

### 🌐 Rilevamento Reti Robusto, Fallback EERO_NETWORK_ID e Guida Zero-Reti (Issue #69 - @tekzer0)
* **📡 Parsing Flessibile e Universale dei Payload eero API:**
  * Risolto il problema per cui account eero con strutture di risposta non convenzionali (singolo oggetto `"network"`, stringa URL o endpoint dedicato `/2.2/networks` restituente array nativo) non venivano scoperti, portando a `Total available networks: 0` e `current_network_id = None`.
  * Supporto universale per chiavi singole e plurali (`networks`, `network`, `shared_networks`, `guest_networks`, `admin_networks`), array nativi o dizionari indicizzati per ID rete.
* **⚙️ Fallback Diretto su Variabile d'Ambiente (`EERO_NETWORK_ID`):**
  * Se l'account autenticato non restituisce alcuna rete dai payload eero e `/networks`, il sistema esegue ora il fallback trasparente su `EERO_NETWORK_ID` configurato in `.env` o docker-compose, consentendo il regolare monitoraggio anche con account ad accesso delegato o limitato.
* **🛡️ Prevenzione Fallback Demo su Sessioni Reali:**
  * Garantito che in caso di sessione reale con 0 reti scoperte il client ritorni liste vuote e non carichi dispositivi di test demo, salvaguardando l'integrità del database, dello storico, del DNS sync e delle notifiche.
* **🖥️ Banner Guida "Nessuna Rete Rilevata" & Inizializzazione Difensiva Alpine:**
  * Aggiunto banner dedicato e localizzato (IT/EN) nella dashboard che informa chiaramente l'utente quando l'account non ha reti associate, con pulsanti rapidi "Riprova Sincronizzazione" e "Cambia Account".
  * Risolto l'errore frontend `availableCategories is not defined` con valore di fallback difensivo per le categorie predefinite quando l'inventario dispositivi è inizialmente vuoto.
  * Aggiornato il Service Worker PWA (`CACHE_NAME = 'eero-dashboard-v1.6.1'`) per forzare l'invalidazione della cache browser su nuove release.

### 🛡️ Prioritizzazione IPv4 LAN, Pruning Record Obsoleti Pi-hole v6 ed Esclusione Dispositivi (Issue #72 - @onefish2)
* **🌐 Prioritizzazione Automatica IPv4 Subnet LAN per Host Multi-Indirizzo:**
  * Risolto il problema per cui macchine Linux con runtime container (Docker/Podman) venivano associate nell'inventario e nella sincronizzazione DNS all'indirizzo del bridge virtuale (`172.17.0.1`, `172.24.0.1`, `10.88.0.1`) anziché al loro vero indirizzo LAN.
  * Introdotta gerarchia a 5 livelli di punteggio in `_sort_ipv4_candidates`: prioritizzazione dell'IP appartenente alla subnet LAN fisica eero (desunta dinamicamente da gateway e netmask) e a IP privati RFC 1918 non terminanti in `.1`, deprioritizzando sistematicamente i bridge virtuali container.
  * Precedenza immediata per prenotazioni DHCP e IP statici configurati, con esportazione completa di `ipv4_candidates` nei dati del dispositivo.
* **🧹 Pruning Intelligente Record DNS Obsoleti Pi-hole v6 (REST API PATCH & DELETE):**
  * Risolto l'accumulo cumulativo infinito di record e vecchi lease DHCP per lo stesso hostname in Pi-hole v6 quando un dispositivo cambia IP o presenta indirizzi multipli.
  * Se `prune_stale_ips` è abilitato (default `True`), la sincronizzazione atomica via PATCH `/api/config` calcola la differenza tra IP attivi e host registrati, eliminando i record non più validi per i dispositivi gestiti.
  * **Preservazione rigorosa dei record unmanaged:** Eventuali record DNS personalizzati aggiunti manualmente dall'utente direttamente in Pi-hole (es. stampanti, server interni non eero) non vengono mai toccati né rimossi.
  * Supporto integrato anche per fallback PUT/DELETE su Pi-hole v6 e rimozione di lease obsoleti su Pi-hole v5 legacy (`customdns&action=delete`).
* **🛑 Toggle "Escludi da Sincronizzazione DNS" per Singolo Dispositivo (`dns_sync_excluded`):**
  * Nuova colonna persistente `dns_sync_excluded` in `device_metadata` con migrazione automatica schema SQLite.
  * Aggiunta checkbox rapida con feedback reattivo nella scheda dettaglio del dispositivo (`#deviceDetailModal`) per escludere apparati la cui risoluzione DNS deve essere gestita altrove o non sincronizzata.
  * Filtraggio automatico e trasparente applicato a tutti i motori DNS (`_prepare_clients_payload`), `/api/devices/export/hosts` e `/api/devices/export/adguard`.

### 📬 Scheduler Daily Digest & Idempotenza ai Riavvii Container (Issue #70 - @stevehoek / @todddube)
* **🛡️ Guardia di Persistenza su SQLite (`last_daily_digest_date`):**
  * Risolto l'invio moltiplicato e ripetuto del riepilogo giornaliero (fino a 13 notifiche in un'ora) causato da riavvii del container durante la finestra oraria programmata.
  * La data dell'ultimo invio viene registrata in modo persistente nella tabella `app_settings` di SQLite: qualsiasi nuovo avvio o riavvio del container verifica il database e salta l'invio se il digest del giorno è già stato inoltrato.
* **⏰ Orario di Invio Flessibile & Timezone (`DAILY_DIGEST_HOUR` e `TZ`):**
  * Aggiunte le impostazioni `daily_digest_hour` (default 21) e `tz` con mappatura alle variabili d'ambiente documentate `DAILY_DIGEST_HOUR` e `TZ`.
  * Risoluzione temporale tramite `_get_local_now()` compatibile con `zoneinfo`, fusi orari IANA di sistema e fallback automatico.
* **🎛️ Gestione Orario da Interfaccia & Trasparenza Stato Invio:**
  * Estesi gli endpoint `GET /api/automations/digest` e `POST /api/automations/digest` per supportare il parametro `hour` (0-23) e mostrare `last_sent_date`.
  * Aggiunto nella dashboard un selettore orario a tendina, badge dinamico e stato visuale che conferma l'avvenuto invio odierno del report.

### ⚡ Ottimizzazione CPU Retention Worker, Compattazione Selettiva & Parse Bitrate (Issue #73 - @mrtekkid)
* **⚡ Compattazione e Tiering Selettivo Incremenale:**
  * `run_compaction_cycle()` verifica in modo intelligente le ore già aggregate in `device_usage_hourly` e `device_signal_hourly`, saltando la rielaborazione ridondante dell'intera cronologia degli ultimi 7 giorni.
  * In condizioni ordinarie viene elaborata esclusivamente l'ora appena conclusa (riduzione dell'overhead di I/O e CPU del 99.4%).
  * Aggiunto parametro `force=True` per consentire ricalcoli manuali forzati su richiesta.
* **🚀 Indici di Espressione SQLite su Timestamp Puliti:**
  * Introdotti indici ad alte prestazioni su espressione `replace(replace(timestamp, 'T', ' '), 'Z', '')` per `device_usage_history` e `device_signal_history`.
  * Le query di aggregazione e filtraggio passano da scansioni complete della tabella (*full table scan*) a ricerche B-tree indicizzate binarie istantanee.
* **🛡️ Parsing Robusto dei Bitrate con Unità di Misura (`parse_bitrate_float`):**
  * Risolto l'errore `ValueError: could not convert string to float: '72.0 MBit/s'` nell'aggregazione dei segnali Wi-Fi.
  * Implementato helper universale `parse_bitrate_float()` capace di analizzare e convertire float/int nativi, formati con unità (`Mbps`, `MBit/s`, `Gbps`, `kbps`) e gestire in sicurezza valori nulli o non validi.
  * Sanitizzazione automatica applicata sia in fase di ricezione dei campioni sia durante i rollup storici.
* **📊 Tracciamento Trasparente degli Errori di Compattazione:**
  * Gli eventuali errori riscontrati durante il ciclo vengono accumulati e riflessi nel riassunto con `status: "warning"` e dettaglio degli errori (`errors: [...]`), garantendo piena visibilità nei log e nelle statistiche di sistema.

### 🛡️ SQLite WAL Hardening, Check Integrità & Backup a Caldo Atomico (Issue #74 - @WillFulmer)
* **🔄 Checkpoint WAL Passivo Regolare & Auto-Checkpoint Limit:**
  * Impostato `PRAGMA wal_autocheckpoint = 1000` durante l'inizializzazione del database.
  * Integrato `PRAGMA wal_checkpoint(PASSIVE)` ad ogni ciclo di manutenzione per svuotare periodicamente le pagine dal file `-wal` al database principale, prevenendo la crescita incontrollata del file WAL.
* **🩺 Controllo Integrità Nativo Database (`GET /api/system/database/integrity`):**
  * Nuovo metodo `check_database_integrity()` ed endpoint API per amministratori che esegue `PRAGMA quick_check` o `PRAGMA integrity_check`, identificando immediatamente eventuali corruzioni di pagina o indici malformati.
* **💾 Backup Online Atomico & Consistente via `VACUUM INTO` (`POST /api/system/database/backup`):**
  * Nuovo metodo `backup_database_file()` ed endpoint API per generare a caldo snapshot SQLite deframmentati, verificati e pronti per il salvataggio esterno, eliminando il rischio di corruzione generato da backup del filesystem eseguiti mentre SQLite scrive in WAL.

### 🌐 Interfaccia & Esperienza Utente: Fix Login Modal, Gestione Baseline Dispositivi & i18n (PR #75, #76, #77 - @todddube)
* **⚡ Risoluzione Flash Modale Login & Resilienza Errori Cloud eero (PR #75):**
  * Eliminato il lampo visivo del form di login eero al ricaricamento della pagina grazie al pre-caricamento di `initial_authenticated` e all'aggiunta della regola CSS `[x-cloak]`.
  * Avvio parallelizzato delle chiamate di bootstrap con `Promise.all`.
  * Errori temporanei del cloud eero non forzano più il logout automatico dell'utente mantenendo valida la sessione salvata.
* **🏷️ Baseline Prima Scansione & Dismissal Badge "NEW" Dispositivi (PR #76):**
  * I dispositivi presenti in rete al momento della prima installazione della dashboard vengono classificati come `baseline` e non mostrano più il badge verde "NEW" per 7 giorni.
  * Migrazione automatica one-time per database esistenti.
  * Nuovo endpoint `POST /api/devices/seen` con validazione MAC, pulsante *"Segna tutti come visti"* e possibilità di cliccare sul badge per rimuoverlo all'istante con opzione di ripristino.
* **🌍 Localizzazione Completa Pagina Dispositivi & Wrapping Nomi Profilo (PR #77):**
  * Localizzazione bilingue (italiano e inglese) per tooltip di traffico cumulativo, stima Wi-Fi, periodi e messaggi di errore.
  * Allargata la colonna Profilo/Utente da 8rem a 11rem con wrapping a 2 righe (`line-clamp-2`) e tooltip su hover per nomi utente particolarmente lunghi.


### 🔐 Gestione Sessioni Locali: Opzione "Ricordami" & Chiusura Sessione al Riavvio Browser (v1.6.1 - Modulo 4)
* **☑️ Checkbox "Resta connesso / Ricordami" nei Modali di Login & Primo Setup:**
  * Integrata opzione checkbox *"Resta connesso / Ricordami"* (`remember_me`) nel modale di autenticazione locale (`#localLoginModal`) e nel wizard di configurazione iniziale amministratore (`#adminSetupModal`).
* **💨 Sessione Volatile Predefinita (Session-Only by Default):**
  * Quando l'opzione "Ricordami" non è spuntata (comportamento predefinito e raccomandato per la massima sicurezza):
    * Il token di autenticazione viene memorizzato unicamente in `sessionStorage` (anziché `localStorage`), venendo automaticamente rimosso alla chiusura della scheda o finestra del browser.
    * Il cookie HTTP `session_token` viene configurato come **session cookie** (privo di parametro `Max-Age` / `Expires`), venendo invalidato e rimosso nativamente dal client alla chiusura del browser.
  * Quando "Ricordami" viene spuntato dall'utente:
    * Il token viene salvato nel `localStorage` del browser e il cookie HTTP viene impostato con persistenza a 7 giorni (`Max-Age=604800`).
* **🛡️ Gatekeeping Rigoroso & Auto-Prompt all'Avvio:**
  * All'apertura della dashboard, se l'utente non possiede una sessione autenticata attiva, l'applicazione visualizza immediatamente il prompt di login locale (o il wizard di setup al primo avvio), mantenendo le viste di sistema protette.
* **🌐 Traduzioni Bilingue & Consolidamento Locales:**
  * Consolidate le definizioni `auth_local` in `it.json` ed `en.json` e aggiunte le etichette bilingue per *"Resta connesso / Ricordami"* (*"Stay signed in / Remember me"*).

### 🛡️ Docker & Security Hardening: Migrazione Alpine Multi-Stage, Utente Non-Root & Trivy CI/CD (v1.6.1 - Modulo 3)
* **🏔️ Migrazione ad Alpine Linux Multi-Stage (`python:3.12-alpine`):**
  * Riprogettato completamente il `Dockerfile` con architettura a due stadi:
    * Stadio *builder* isolato con strumenti di compilazione (`gcc`, `musl-dev`, `python3-dev`, `libffi-dev`) e generazione di virtualenv pulito in `/opt/venv`.
    * Stadio *runner* finale privo di compilatori e file header, contenente solo i runtime minimi indispensabili (`curl`, `tzdata`, `ca-certificates`, `libjpeg-turbo`, `zlib`).
  * **Abbattimento peso dell'immagine di oltre il 65%:** dimensione su disco ridotta da circa 200 MB a ~65 MB, velocizzando drasticamente i download e il riavvio su NAS Synology, QNAP, TrueNAS e Raspberry Pi.
  * **Bonifica totale delle CVE a livello di OS:** eliminate le 85 vulnerabilità segnalate da Docker Scout sulla precedente base Debian Bookworm (2 Critical, 17 High), azzerando l'attack surface.
* **👤 Esecuzione Sicura con Utente Non-Root (`appuser` UID 10001):**
  * Introdotto utente e gruppo dedicati non privilegiati `appuser:appgroup` (UID/GID 10001) con ownership esclusiva della directory dati persistente `/app/data`.
  * Rimosso l'avvio come utente `root`, garantendo piena aderenza al principio del minimo privilegio (*Least Privilege*) e prevenendo privilege escalation dal container verso l'host server.
* **🔄 Self-Healing Trasparente Permessi Volume (`entrypoint.sh` + `su-exec`):**
  * Introdotto script di bootstrap `entrypoint.sh` con `su-exec`: se il container rileva volumi host montati da versioni precedenti con permessi `root`, ne corregge automaticamente la proprietà a `appuser:appgroup` per poi cedere all'istante i privilegi di root, garantendo aggiornamenti zero-configurazione senza richiedere alcun comando manuale all'utente.
* **🩺 Healthcheck Docker Nativo:**
  * Integrata istruzione `HEALTHCHECK` direttamente nel `Dockerfile` verso l'endpoint `/api/health` per un monitoraggio affidabile su Docker Compose, Kubernetes e Synology Container Manager.
* **🔍 Scansione Continua delle Vulnerabilità in CI/CD:**
  * Integrato nel workflow [`.github/workflows/docker-publish.yml`](file:///c:/Users/flamm/Documents/Progetti/03.Prj_Dashboard_EERO/Programma/.github/workflows/docker-publish.yml) il security scanner **Aqua Security Trivy** per analizzare automaticamente le vulnerabilità dell'immagine ad ogni release.

### 🏠 IoT & Smart Home: Pannello & Modale di Configurazione Visuale MQTT / Home Assistant Auto-Discovery
* **🎛️ Card di Controllo & Telemetria MQTT nella Scheda Controlli:**
  * Inserita nuova card dedicata ad alta visibilità nella scheda Controlli & Ospiti (`settings-controls`), con indicatore di stato in tempo reale (*Connesso*, *Disconnesso*, *Disattivato*), switch rapido on/off e metriche di telemetria (messaggi pubblicati, data/ora ultimo invio, eventuale ultimo errore riscontrato).
  * Quadro riassuntivo dei parametri attivi: endpoint broker (`host:port`), base topic (`eero/#`), stato Home Assistant Auto-Discovery e frequenza di pubblicazione telemetria.
* **🪟 Modale di Configurazione Visuale Fluent (`#showMqttModal`):**
  * Permette di configurare integralmente il broker MQTT direttamente dal browser senza dover modificare il file `docker-compose.yml`.
  * Supporto completo per host broker, porta, credenziali con toggle per mostrare/nascondere la password (e indicazione di password protetta/invariata in modifica), topic base personalizzato, toggle Auto-Discovery Home Assistant e prefisso discovery.
* **⚡ Pulsante di Test Connessione in Tempo Reale con Parametri a Caldo:**
  * Aggiunto pulsante di test connessione sia nella card principale sia all'interno del modale di configurazione.
  * Il test dal modale consente di validare a caldo i parametri temporanei digitati (`POST /api/automations/mqtt/test`) prima di salvare le modifiche.
* **🔄 Hot-Reload Asincrono & Persistenza SQLite:**
  * Salvataggio persistente delle configurazioni nel database SQLite locale tramite `POST /api/automations/mqtt/config` e ricaricamento istantaneo in memoria del worker asincrono `mqtt_service` senza riavviare il container Docker.
* **🌐 Localizzazione Bilingue Completa (Italiano / Inglese):**
  * Aggiunte tutte le chiavi `controls.mqtt_*` nei cataloghi di traduzione `it.json` ed `en.json`.

### 🎛️ UI & Tabella Dispositivi: Selettore Colonne & Personalizzazione Visibilità (Issue #60 - @WillFulmer)
* **🎛️ Menu Dropdown Personalizzazione Colonne della Tabella (Desktop >= md):**
  * Introdotto un nuovo pulsante interattivo *"Colonne"* nella barra degli strumenti della tabella dispositivi con badge numerico dinamico delle colonne attive (es. `7/8`).
  * Menu a tendina in stile Windows 11 Fluent con controlli checkbox per alternare istantaneamente la visibilità delle colonne:
    * *Indirizzo IP & MAC* (`address`)
    * *Profilo / Utente* (`profile`)
    * *Nodo Mesh di Connessione* (`node`)
    * *Banda & Canale* (`band`)
    * *Segnale & PHY Link Speed* (`signal`)
    * *Traffico DL / UL* (`traffic`)
    * *Primo Accesso / Joined* (`first_seen` - nuova colonna dedicata con ordinamento e timestamp relativo)
    * *Stato Connessione* (`status`)
    * Colonne *Nome Dispositivo* e *Azioni* preservate come fisse e protette.
* **💾 Persistenza Locale delle Preferenze (`localStorage`):**
  * Le preferenze delle colonne vengono salvate automaticamente nella chiave `eero_device_columns` del browser e mantenute tra le sessioni e i ricaricamenti pagina.
  * Pulsante dedicato *"Ripristina / Reset"* per riportare la vista alla configurazione consigliata di fabbrica.
* **📐 Layout Tabella Fluido & Responsive:**
  * Aggiornato lo stile CSS con `min-width: max-content; width: 100%;` per consentire alla tabella di compattarsi fluidamente sugli schermi laptop senza scrollbar orizzontale quando le colonne superflue vengono nascoste.
  * Colspan dinamico (`:colspan="getActiveColumnsCount() + 2"`) sullo stato di tabella vuota quando nessun dispositivo corrisponde ai filtri.

### 🔒 Security Hardening: Risoluzione Vulnerabilità DNS Automation (GHSA-4qpq-c8xj-jr4r & GHSA-h2mh-hfmh-rgg9 - @carbones73)
* **🛡️ Autorizzazione Endpoint Multi-DNS & Protezione Credenziali (GHSA-4qpq-c8xj-jr4r):**
  * Introdotte le dipendenze di autorizzazione `require_permission("view_dns_sync")` per la lettura (`GET /api/automations/dns`, `GET /adguard`) e `action_sync_dns` per scrittura e test (`POST /api/automations/dns`, `/dns/test`, `POST /adguard`, `/adguard/test`), bloccando l'accesso non autenticato quando `REQUIRE_LOCAL_AUTH=true`.
  * Mascherati sia le password sia i token di autenticazione (`has_password` e `has_token`), impedendo la restituzione dei token Pi-hole e Technitium in chiaro.
  * Introdotta la funzione `_same_registered_instance()`: le credenziali memorizzate non vengono mai inoltrate a URL arbitrari scelti dal chiamante, neutralizzando l'esfiltrazione delle credenziali verso server malevoli (SSRF).
* **🔐 Verifica Certificati TLS per Connessioni HTTPS ai Server DNS (GHSA-h2mh-hfmh-rgg9):**
  * Abilitata di default la verifica rigorosa dei certificati TLS (`verify=True`) per tutte le connessioni verso i server AdGuard Home, Pi-hole e Technitium.
  * Introdotto il flag per-istanza `insecure_tls` con checkbox dedicata nella UI (*"Accetta certificato HTTPS non verificato"* con avviso visivo) per supportare in sicurezza certificati autofirmati (*self-signed*).
  * Garantita la retrocompatibilità per istanze HTTPS preesistenti (impostate con `insecure_tls = true` per evitare interruzioni di servizio).
  * Aggiunti 75 test di regressione e sicurezza dedicati alla suite pre-rilascio (suite portata a 1.207 test complessivi con esito 100% green).

### 🌐 UI & i18n Fix: Localizzazione Bandwidth Hogs & Ripristino Categorie (PR #67 - @todddube)
* **🌐 Traduzione Multilingua Completa Card Top Bandwidth Hogs:**
  * Sostituite le etichette precedentemente hardcoded in italiano (`Categoria:`, `Banda:`, `Nodo:`, `Tutte`, `Tutti i nodi`, `Cablato`, `Resetta`) con chiavi di traduzione `top_hogs.filter_*` in `it.json` ed `en.json`.
  * Tradotto il titolo dell'avviso di sicurezza nel box di setup iniziale dell'amministratore (`auth_local.setup_security_title`: *"Zero-Default Security"* / *"Sicurezza Zero-Default"*).
* **🩹 Ripristino Dropdown Categorie Dispositivi:**
  * Aggiunto il getter mancante `availableCategories` in Alpine.js ([app.js](file:///c:/Users/flamm/Documents/Progetti/03.Prj_Dashboard_EERO/Programma/app/static/js/app.js)), risolvendo il problema del menu a tendina delle categorie precedentemente vuoto e ordinando le opzioni in base al nome localizzato (`formatCategoryName`).
  * Mappati i dispositivi privi di categoria come `Altro` per consentire un filtraggio coerente.

### 🗄️ Homelab Deployments: Template Ufficiale Synology DSM 7.2+ Container Manager (PR #66 & PR #68 - @todddube)
* **🗄️ Template Docker Compose & Guida Ufficiale Synology:**
  * Introdotto template pronto all'uso `deploy/synology/docker-compose.yml` preconfigurato per Synology DSM 7.2+ Container Manager (funzione "Progetti").
  * Configurato percorso di storage persistente compatibile con Synology Hyper Backup (`/volume1/docker/eero-dashboard/data:/app/data`).
  * Inclusa guida passo-passo `deploy/synology/README.md` con accorgimenti specifici per DSM (nomi progetto in minuscolo, creazione preventiva cartella in File Station).
  * Estese le variabili d'ambiente opzionali del template Synology con le nuove integrazioni introdotte in v1.6.0 (DNS fallback, MQTT broker, Discord Webhook, notifiche push Pushover).
* **🔄 Aggiornamenti Automatici Senza Esporre Docker Socket (PR #68):**
  * Introdotta la direttiva `pull_policy: always` che verifica e scarica l'immagine più recente da Docker Hub ad ogni avvio/compilazione del progetto.
  * Aggiunto `stop_grace_period: 30s` per consentire una chiusura pulita del database SQLite prima della ricreazione del container.
  * Aggiunto limite prudenziale di memoria `mem_limit: 512m`.
  * Documentato script pronto per il **Task Scheduler di DSM** (avvio del NAS e cron giornaliero) per aggiornare automaticamente la dashboard (`docker compose pull && docker compose up -d`) senza montare `docker.sock` all'interno del container.
* **🏆 Community Credits:**
  * Aggiunto **@todddube** alla Community Hall of Fame nel modale About dell'interfaccia web e nella documentazione ufficiale `README.md`.

## [1.6.0] - 2026-10-07

### 🩹 Patch Fix: Ingestione e Invalidation Cache Live vs Demo (Bridge Mode & OTP Login)
* **🔄 Invalidation Cache RAM al Cambio Modalità e Login OTP:**
  * Risolto un problema di mancata invalidazione della cache in-memory (`background_poller.invalidate_cache()`) durante il passaggio tra Demo Mode e Live Network (`POST /api/auth/mode`) e al completamento del login con codice SMS OTP (`POST /api/auth/verify`).
  * In `eero_client.verify_login_code()`, garantito il reset immediato del flag demo (`_is_demo_active = False`) e la persistenza del session token live in `saved_live_token`.
  * Rimosso il vincolo di mancata sovrascrittura in `poller.py` quando una rete reale riporta 0 dispositivi, eliminando la persistenza dei dispositivi fittizi demo su reti eero in Bridge Mode.

### 🏆 Community Hall of Fame & Ringraziamenti Speciali nel Modale About
* **🏆 Aggiornamento Crediti & Riconoscimenti Community:**
  * Aggiornati e ampliati i crediti nel modale *About & Crediti* dell'interfaccia utente e nella documentazione ufficiale:
    * **[@jpatchMC](https://github.com/jpatchMC):** Reverse Client Enrichment IPv6 ULA (#57, #65), Local Asset Bundling 100% Offline (#58) e ciclo di auto-pruning.
    * **[@DannyFeliz](https://github.com/DannyFeliz):** Ordinamento "Recently Joined" e badge dinamico ad alta visibilità "NEW" (#60).
    * **[@WillFulmer](https://github.com/WillFulmer):** Generazione QR Code standard per reti ospiti aperte (`T:nopass`) (#63), trasparenza dei canali di recapito nel Daily Digest Report (#64) e feedback su esposizione tempo primo accesso / personalizzazione colonne (#60).
    * **[@jonmacdonald](https://github.com/jonmacdonald):** Risoluzione lock contention SQLite con semaforo `_write_lock`, timeout 60s e pragmi `busy_timeout=60000` (#62).

### 🔐 Modulo 1: Setup Wizard Iniziale Amministratore & Rimozione Credenziali Hardcoded (Zero-Default Security)
* **🔒 Rimozione Credenziali di Default Hardcoded nell'Interfaccia Web:**
  * Rimosso definitivamente il riquadro informativo con username e password `admin / admin` preconfigurati visibili a chiunque nel modale di login.
  * Bonificati i placeholder dei campi di autenticazione per non suggerire credenziali preimpostate a utenti della LAN non autorizzati.
* **✨ Setup Wizard Interattivo al Primo Avvio (First-Run Onboarding):**
  * Introdotto modale guidato *Configurazione Iniziale Amministratore* che si apre automaticamente al primo accesso se nessun account admin è registrato.
  * L'utente sceglie e imposta direttamente il proprio nome utente e password personale sicura (con conferma e validazione robustezza), completando il setup e accedendo in un unico passaggio.
  * Introdotto endpoint di verifica stato `GET /api/auth/local/status` (`setup_required: true/false`) ed endpoint protetto `POST /api/auth/local/setup` con blocco rigoroso di configurazioni multiple.
* **🐳 Supporto Parametri Docker headless via `.env`:**
  * Aggiunte le variabili d'ambiente opzionali `ADMIN_USER` e `ADMIN_PASSWORD` in `docker-compose.yml` e `.env.example`: se valorizzate, l'account viene creato automaticamente all'avvio bypassando il wizard per deployment headless o automatizzati. Se non valorizzate, l'applicazione attende il Setup Wizard web.

### 🔍 Modulo 9: UI ULA Enriched, Traduzioni Inglese & Lifecycle Pruning (Issue #65 - @jpatchMC)
* **🔍 Risoluzione Sincronizzazione UI & Visualizzazione Indirizzi ULA Arricchiti (Issue #65):**
  * Risolto il disallineamento tra backend e frontend in cui gli indirizzi scoperti venivano memorizzati in `ipv6_addresses` e `ipv6_ula` ma non in `ipv6_all`, impedendone la renderizzazione nel template del modale `#deviceModal`.
  * Integrato il fallback di iterazione su `ipv6_all || ipv6_addresses || [ipv6]` per garantire la visualizzazione resiliente di tutti gli indirizzi IPv6 noti o scoperti.
  * Introdotto badge visivo dedicato **`ULA Enriched`** (fucsia/ametista) con tooltip esplicativo sia nel modale dei dettagli, sia nella tabella/scheda principale dei dispositivi accanto all'indirizzo MAC.
* **🌐 Traduzioni Mancanti in Lingua Inglese (Issue #65):**
  * Tradotto il sottotitolo informativo della card *Pianificazioni Orarie* (`schedules.empty_desc`) in inglese.
  * Localizzato il messaggio segnaposto del QR Code Wi-Fi Ospiti (`guests_page.qr_not_available`) quando il codice non è disponibile.
* **🧹 Lifecycle & Auto-Pruning Periodico degli Indirizzi Scoperti Obsoleti:**
  * Collegata la funzione di pulizia `cleanup_stale_discovered_ips(retention_days=30)` al ciclo di manutenzione notturna automatica (`scheduler.py`) e al worker di aggregazione telemetrica (`retention_worker.py`), garantendo che eventuali indirizzi ULA transitori o dismessi non rimangano indefinitamente nel database.
  * Tracciamento accurato del multi-homing IPv6 (supporto di indirizzi multipli per singolo MAC con registrazione puntuale di `first_seen` e `last_seen`).

### 🛠️ Modulo 8: Stabilità Concorrenza SQLite (Issue #62), QR Code Ospiti Aperti (Issue #63) & Canali Daily Digest (Issue #64)
* **🛠️ Risoluzione Lock Contention SQLite & Errori Ripetitivi Log Container (Issue #62 - @jonmacdonald):**
  * Introdotto semaforo di serializzazione `_write_lock` in `DBService` (`app/services/db.py`) per evitare corse critiche concorrenti tra scritture asincrone simultanee.
  * Configurato parametro `timeout=60.0` in `aiosqlite.connect(...)` e applicato `PRAGMA busy_timeout = 60000;` sia in inizializzazione sia in ogni connessione del pool per consentire a SQLite di attendere il rilascio dei lock in caso di carichi elevati.
  * In `app/services/poller.py`, convertiti i campionamenti asincroni slegati (`asyncio.create_task`) in chiamate sequenziali tracciate con `await` e `try/except`, azzerando i messaggi di eccezione non gestita a `stderr` (`Task exception was never retrieved`) che saturavano i registri e causavano crash del container.
* **📱 Generazione QR Code per Reti Wi-Fi Ospiti Aperte / Senza Password (Issue #63 - @WillFulmer):**
  * Rimosso il vincolo bloccante di password obbligatoria in `app/routers/network.py` per le reti ospiti attive.
  * Aggiornato `app/services/qrcode_gen.py` secondo lo standard Wi-Fi Alliance / ZXing: per reti prive di password viene generata la sintassi universale `WIFI:S:<SSID>;T:nopass;H:<hidden>;;`.
  * Aggiornati il pulsante di copia credenziali e i toast per indicare con chiarezza *"Rete aperta (senza password)"*.
* **📊 Trasparenza Canali di Recapito Report Daily Digest (Issue #64 - @WillFulmer):**
  * Estesa la card *Daily Digest Report* in *Controlli & Ospiti* con badge visivi in tempo reale che mostrano i canali attivi configurati per la ricezione del sommario (Telegram, Webhook, Discord, Pushover).
  * Aggiunto avviso descrittivo qualora nessun canale di notifica risulti configurato, con link rapido per scorrere direttamente alla card di configurazione delle notifiche.
  * Localizzazione bilingue completa in `it.json` ed `en.json`.

### 📦 Modulo 6: Local Asset Bundling (Issue #58) & Ordinamento "Recently Joined" (Issue #60)
* **📦 Local Asset Bundling & Resilienza 100% Offline (Issue #58 - @jpatchMC):**
  * Vendoring locale completo di tutte le librerie JavaScript esterne in `app/static/vendor/`:
    * Tailwind CSS (`tailwind.min.js`)
    * Alpine.js (`alpine.min.js`)
    * Chart.js (`chart.umd.min.js`)
    * Lucide Icons (`lucide.min.js`)
  * Self-hosting locale dei font tipografici WOFF2 per **Inter** e **JetBrains Mono** in `app/static/fonts/` con regole `@font-face` in `app/static/css/fonts.css`.
  * Rimossa qualsiasi dipendenza da CDN esterne (`cdn.tailwindcss.com`, `cdn.jsdelivr.net`, `fonts.googleapis.com`, `fonts.gstatic.com`) in `index.html`.
  * La Dashboard ora si avvia e renderizza fluidamente al 100% in LAN isolata anche in assenza totale di connessione Internet / WAN / blackout ISP.
  * Aggiornato il Service Worker PWA (`app/static/sw.js`) per pre-cacheare e servire offline tutte le risorse vendor e i font locali.
* **🆕 Ordinamento "Recently Joined" & Badge "NEW" (Issue #60 - @DannyFeliz):**
  * Propagazione trasparente del timestamp `first_seen` (recuperato dalla tabella persistente `known_devices`) nei dispositivi esposti da `/api/devices` e `poller.py`.
  * Calcolo dinamico dei flag temporali `is_new` (primo accesso negli ultimi 7 giorni) e `is_new_24h` (nelle ultime 24 ore).
  * Aggiunto ordinamento per *"Primo Accesso / Più Recenti"* (`first_seen_desc` e `first_seen_asc`) via query parameter API e menu a tendina Ordinamento Desktop & Mobile.
  * Aggiunto dropdown unificato di ordinamento nella toolbar secondaria Desktop e nei filtri veloci Mobile.
  * Badge visivo compatto ad alta visibilità **`NEW`** (con indicatore animato verde smeraldo) su tabella desktop e schede card mobile per individuare istantaneamente nuovi client connessi alla rete mesh.
  * Esposizione immediata del tempo relativo di primo accesso (`Adesso`, `5m fa`, `2h fa`, `3 gg fa`) direttamente nella riga del dispositivo accanto al nodo/categoria sia su tabella desktop che mobile card, con tooltip e formato completo data/ora nel modale di dettaglio (Issue #60 - @WillFulmer).
  * Riga informativa dedicata nel `#deviceModal` (tab Generale) con data e ora del primo rilevamento in rete e tempo trascorso relativo.
  * Parità bilingue completa delle nuove stringhe in `it.json` ed `en.json`.

### 🔍 Modulo 7: Reverse Client Enrichment & ULA Discovery via NDP / AdGuard Home (Issue #57 - @jpatchMC)
* **🔍 Superamento del Limite di Routing L2 eero sui Pacchetti DNS Locali:**
  * Risolto il limite strutturale delle reti dual-stack in cui i client LAN interrogano server DNS locali (es. AdGuard Home) usando indirizzi IPv6 ULA (*Unique Local Address*, `fd00::/8`). Poiché quel traffico viaggia a livello Layer 2 locale e non viene mai instradato sulla WAN, il cloud eero non ha visibilità su tali indirizzi ULA.
* **🌐 API REST di Ingestion Dedicata (`POST /api/network/enrichment/neighbors`):**
  * Endpoint ad alte prestazioni protetto da permessi RBAC per ricevere mapping `[{"ip": "...", "mac": "..."}]` da agenti esterni, script di cron sull'host AdGuard o sidecar container, garantendo il 100% di compatibilità anche con container Docker bridge isolati o configurazioni multi-server.
  * Endpoint di consultazione e diagnostica: `GET /api/network/enrichment/mappings` e cancellazione puntuale `DELETE /api/network/enrichment/mappings`.
* **📡 Active Neighbor Discovery & ICMP Probe Worker (`app/services/enrichment_service.py`):**
  * Motore di probe ICMP asincrono non bloccante e ispezione della kernel neighbour table (`ip -6 neigh show <ip>` su Linux/Docker o ARP) per risolvere automaticamente i MAC address dei client.
  * Scanner automatico integrato per AdGuard Home (`POST /api/network/enrichment/scan-adguard`): recupera i client orfani/bare IP da `/control/clients` (`auto_clients`) e query log recenti, esegue il probe NDP locale e associa l'IP ULA al corrispondente client eero.
* **💾 Tabella Persistente SQLite `device_discovered_ips`:**
  * Schema indicizzato per storicizzare gli indirizzi scoperti con colonne `mac_address`, `ip_address`, `ip_type`, `source`, `first_seen`, `last_seen` e routine automatica di pulizia record obsoleti.
* **🔄 Chiusura del Ciclo ("Full-Circle" Sync) su AdGuard Home:**
  * Integrazione degli ULA scoperti nel payload dei dispositivi normalizzati (`ipv6_ula`, `ipv6_addresses` e `ipv6_details`).
  * Al ciclo successivo di sincronizzazione DNS (`sync_devices`), la Dashboard invia il client ad AdGuard Home con l'ULA nei suoi `ids`, eliminando automaticamente i client orfani/anonimi da AdGuard e raggruppandoli sotto il nome amichevole ufficiale!
* **🎨 Badge Visivo UI `#deviceModal`:**
  * Badge distintivo color ametista/fucsia **`ULA (NDP / AdGuard)`** con tooltip bilingue (*"Rilevato tramite Neighbor Discovery Protocol (NDP) o AdGuard Home"*) per distinguere visivamente gli indirizzi scoperti da quelli nativi riportati da eero.

### 🪵 Modulo 4: Gestione Log di Sistema, Live Console & Integrazioni Homelab (v1.6.0)
* **🪵 Gestione Log di Sistema & Profondità a Caldo:**
  * Implementato logger asincrono unificato (`app/services/log_service.py`) con scrittura simultanea su file circolare `data/system.log` e persistenza su tabella SQLite indicizzata `system_logs`.
  * Selettore dinamico del livello di log a caldo (`DEBUG`, `INFO`, `WARNING`, `ERROR`) via API e interfaccia utente senza riavvio del container.
  * Politica di retention temporale configurabile (24 Ore, 7 Giorni, 15 Giorni, 1 Mese, Custom o Illimitata) con worker di compattazione e pulizia automatica `retention_worker.py`.
* **🖥️ Live Log Viewer Console (Card 7 in Controlli & Ospiti):**
  * Console in stile terminale acrilico dark con font monospazio (`Fira Code`), filtro full-text live su messaggi e moduli, chip filter per severità, espansione dettagli JSON strutturati e toggle auto-refresh ogni 10 secondi.
  * Strumenti di esportazione istantanea in formato `.log` standard (RFC 5424) o `.json` strutturato.
  * Modale di sicurezza per lo svuotamento irreversibile dei registri con tracciamento audit log e protezione RBAC.
* **🏠 Integrazione MQTT & Home Assistant Auto-Discovery:**
  * Implementato worker asincrono MQTT (`app/services/mqtt_client.py`) con supporto Home Assistant MQTT Auto-Discovery:
    * Sensori telemetrici: `eero WAN Download`, `eero WAN Upload`, `eero Network Health`, `eero Connected Clients`, `eero Mesh Nodes Online`, `eero Bufferbloat Grade`.
    * Sensori binari di connettività: `eero Internet Status` e `eero Cloud Status`.
    * Entità `device_tracker` per ciascun client di rete con stato `home`/`not_home`, IP, MAC e interfaccia di attestazione.
* **📊 Esportazione Metriche Prometheus / OpenMetrics (`/metrics`):**
  * Endpoint standard `/metrics` e `/api/metrics/prometheus` esposto in formato `text/plain; version=0.0.4; charset=utf-8` per scraping diretto da server Prometheus, VictoriaMetrics o Grafana Agent.
  * Dashboard Grafana preconfigurata salvata in `deploy/grafana/eero_dashboard.json` con 13 pannelli analitici (gauge di salute, throughput WAN, latenze bufferbloat, distribuzione frequenze Wi-Fi, nodi mesh).
* **🔔 Dispatcher Notifiche Multi-Canale & Allarmi Specializzati:**
  * Connettori per **Discord Webhook** (embed card grafiche a colori semaforici) e **Pushover** (priorità configurabili).
  * Nuovi allarmi automatici: degrado latenza Bufferbloat (Grade D/F o >100ms), anomalie e interferenze nodi mesh, tentativi di accesso fallito brute-force e stato backup.

### 🛡️ Modulo 3: Notifiche & Disaster Recovery Snapshot (v1.6.0)
* **💾 Disaster Recovery & Backup Snapshots:**
  * Motore di esportazione e ripristino istantaneo di archivi snapshot validati (database SQLite, impostazioni, metadati personalizzati e sessione eero).
  * Validazione crittografica e verifica integrità schemi prima del ripristino per prevenire corruzioni di stato.
* **⏰ Parental Scheduling Interattivo:**
  * Modale di creazione e modifica regole orarie per il controllo parentale a fasce orarie e giorni della settimana per singoli dispositivi o interi profili.

### 📦 Modulo 2: Compattazione Dati Multi-Tier, Bufferbloat & PWA Offline-First (v1.6.0)
* **🗄️ Archiviazione & Compattazione Dati Multi-Tiering:**
  * Compattazione scalabile su 3 livelli di granularità: campionamenti Raw per 48 ore, medie aggregate orarie per 30 giorni e statistiche giornaliere per 365 giorni.
* **⚡ Misurazione Analitica Bufferbloat & Latenza Sotto Carico:**
  * Indicatore analitico con voto da `A+` a `F` e monitoraggio del delta di latenza (a riposo vs in download vs in upload).
* **📱 Progressive Web App (PWA) & Service Worker:**
  * Supporto PWA installabile con `manifest.json` e Service Worker (`sw.js`) per caching e consultazione offline resiliente.

### 🔐 Modulo 1: Autenticazione Locale, RBAC & Smart Automations (v1.6.0)
* **🔐 Autenticazione Locale & Controllo Accessi RBAC:**
  * Sistema di login locale con ruoli distinti (`Admin`, `Operator`, `Viewer`), protezione JWT e matrice granulare di permessi operativi.
* **🌙 Nightly Maintenance Engine:**
  * Worker automatico di manutenzione notturna per ottimizzazioni del database, pulizie cache e backup di sicurezza.

### 📰 Hub Note di Rilascio eeroOS & Community Feedback (Issue #55)
* **📰 Monitoraggio Firmware Ufficiale eeroOS via Zendesk API & Reddit RSS:**
  * Implementato scraper asincrono resiliente (`eero_news_service.py`) per le note di rilascio ufficiali di eero (Zendesk REST API v2 Help Center) con salvataggio persistente su SQLite (`eero_release_notes`) e caching intelligente offline.
  * Integrazione del feed RSS della community `r/amazoneero` con gestione automatica di fallback e timeout.
  * **Confronto Firmware Rete Mesh Locale vs Release Ufficiale:**
    * Rilevamento automatico e classificazione dello stato firmware di ciascun nodo della flotta: *Allineato (Up-to-date)*, *Aggiornamento disponibile (Update Available)* o *Firmware più recente di quello pubblicato (Newer than published)* per rollout progressivi o canali beta.
  * **Nuova Scheda Dedicata "Note di Rilascio" nella UI:**
    * Vista completa con badge colorati per le release, filtro per soli aggiornamenti di sicurezza, toggle recenti/tutte e trigger manuale di sincronizzazione in tempo reale con toast feedback.

### 🤖 AI Network Diagnostics, Roaming Advisor & IoT Night Anomaly Detection (Issue #56 / v1.6.0 Modulo 1)
* **🤖 Diagnostica di Rete Intelligente in Linguaggio Naturale:**
  * Motore di analisi diagnostica che genera executive summary e narrative dettagliate bilingue (italiano e inglese) sullo stato di salute della rete, evidenziando limitazioni fisiche dei cavi Ethernet (100 Mbps PHY), nodi mesh disallineati e carichi anomali.
  * **Checklist di Azioni Correttive Prioritizzate:** Elenco ordinato con priorità granulare (*Critica*, *Alta*, *Media*, *Bassa*) per guidare l'amministratore nella risoluzione delle problematiche.
* **🧭 Roaming Advisor per Sticky Clients:**
  * Algoritmo specializzato per rilevare client mobili (smartphone, tablet, laptop) rimasti agganciati a nodi mesh lontani con segnale degradato (RSSI debole), stimando il guadagno potenziale in dBm e consigliando il nodo eero ottimale verso cui effettuare il roaming.
  * Badge contestuale `Roaming Consigliato` nella tabella dispositivi con tooltip informativo e raccomandazioni pratiche bilingue.
* **🌙 Rilevamento Anomalie Traffico Notturno IoT:**
  * Monitoraggio del traffico di apparati smart home e IoT (relè Shelly, hub Sonoff/Aqara, bridge Hue, telecamere) nelle ore notturne (01:00-06:00).
  * Notifica di volumi di scambio dati anomali verso server esterni e persistenza su tabella SQLite `iot_night_anomalies`.

### 🧭 Deep-Linking Navigazione & Sincronizzazione Stato URL (PR #28 / Issue #45)
* **🧭 Navigazione ad URL Dinamici & Persistenza Filtri:**
  * Sincronizzazione bidirezionale tra lo stato dell'applicazione e la barra degli indirizzi tramite hash e query parameters (`#devices?band=...`, `#analytics`, `#settings`, ecc.).
  * Pieno supporto ai pulsanti Avanti/Indietro del browser, cronologia di navigazione e link diretti condivisibili.
  * Pulizia automatica dei parametri predefiniti dall'URL per mantenere l'indirizzo pulito.

### 📱 Responsive App Shell, Header Windows 11 Fluent & Mobile Drawer (PR #29 / Issue #46)
* **📱 Architettura Responsive per Dispositivi Mobili e Tablet:**
  * Sidebar trasformata in un cassetto scorrevole (drawer) su mobile con scrim semitrasparente (`.mobile-sidebar-scrim`), auto-collasso sotto i 1200px e chiusura automatica alla selezione di una scheda.
  * Accessibilità completa con gestione di `:inert` e `:aria-hidden`.
* **🎛️ Header Shell & Menu Fluent Settings:**
  * Nuova struttura `.app-header` con branding responsive, conservazione del selettore Multi-Network (v1.6.0) e health score pill adattivo.
  * Menu contestuale Fluent Windows 11 (`<details class="header-settings">`) che raggruppa pillole di versione, auto-update, demo, about, tema, lingua, guida e logout.
* **🔽 Dropdown Custom Verso il Basso nella Toolbar Dispositivi:**
  * Sostituzione dei menu `<select>` nativi con 5 dropdown custom verso il basso (Banda, Nodo, Categoria, Profilo, Tipo IP) integrati con il deep-linking URL della PR #28.
  * Pulsante per cancellare rapidamente la ricerca testo e pill con indicatore animato per il toggle "Solo connessi".
* **📱 Tabella Dispositivi Responsive a Schede (Mobile Grid):**
  * Layout a schede con griglia adattiva su schermi piccoli con etichette dinamiche (`:data-label`), preservando le 9 colonne, il traffico DL/UL in tempo reale, i badge IPv6, i badge Static/DHCP e il Roaming Advisor.
* **📈 Frame Grafici Dinamici (`.chart-frame`):**
  * Altezza fluida con `clamp()` per i grafici di Speedtest e del monitor segnale.

---

## [1.5.0] - 2026-09-24

### 🏆 Community Hall of Fame & Special Thanks nel Modale About
* **🏆 Nuova Sezione Riconoscimenti e Crediti Community:**
  * Inserita nel modale *About & Crediti* una nuova sezione con badge *Hall of Fame* dedicata agli utenti della community GitHub e Reddit che hanno reso possibile la costante evoluzione del progetto.
  * **Proposte di Feature & Feedback Community:**
    * **[@jpatchMC](https://github.com/jpatchMC):** Multi-DNS Sync UI (#16, #17), Intelligent Address & IPv6 SLAAC Pruning (#23, #31), preservazione regole client AdGuard (#21), telemetria e switching Layer 2 dispositivi cablati (#36, #40, #42), visibilità e ricerca indirizzi IPv6 dispositivi (#43).
    * **[@Hatton920](https://github.com/Hatton920):** Network Health Score & Penalty Scoring Engine (#15), negoziazione velocità fisica link PHY (#14), distinzione stati rebooting vs offline per i nodi mesh (#34), isolamento e sanitizzazione speedtest (#35), fix collisione nomi nodi mesh (#41).
    * **[@jimcampbell100](https://github.com/jimcampbell100):** Ispiratore e promotore dell'architettura *Multi-Network Fleet Management* (#22) per account con più reti mesh eero.
    * **[@stevehoek](https://github.com/stevehoek):** Switch multi-rete (#37) e localizzazione completa in lingua inglese del Daily Digest Telegram (#38).
    * **[@DannyFeliz](https://github.com/DannyFeliz):** Ottimizzazioni layout responsive UI (#27, #28), persistenza stato navigazione e filtri frequenza radio (#29).
  * **Bug Hunters & Tester:**
    * Ringraziamenti speciali a **[@carbones73](https://github.com/carbones73)** (PR #47-#53: telemetria rigorosa, accuratezza canali 5 GHz UNII-3 vs 6 GHz, isolamento sessioni live da demo, de-drift simulatore ed elezione Primary Gateway; 4 Security Advisories GHSA: hardening CORS/CSRF, sanitizzazione password Wi-Fi, controllo API_DOCS Swagger e permessi 0600 per session.json), **[@BaRaD5](https://github.com/BaRaD5)** (Issue #24: caching locale query DNS), **[@jonmacdonald](https://github.com/jonmacdonald)** (Issue #26: riconciliazione switch gateway), **[@phutmacher](https://github.com/phutmacher)** (Issue #19: elezione primary gateway), **[@txrangersxx](https://github.com/txrangersxx)** (Issue #33: fix resolver network ID), **[@nextlevel2023](https://github.com/nextlevel2023)** (Issue #18: feedback autenticazione Amazon) e **u/djbills** su Reddit (segnalazione disallineamento tag `:latest` su Docker Hub).

### 🌐 Visibilità, Ricerca & Gestione Completa Indirizzi IPv6 (Issue #43)
* **🌐 Esposizione Dual-Stack & Trasparenza Indirizzi IPv6 Client:**
  * Risolta la segnalazione [Issue #43](https://github.com/EnricoFlammini/Dashboard_EERO/issues/43) (`jpatchMC`) per consentire la visualizzazione e la ricerca completa degli indirizzi IPv6 assegnati ai dispositivi.
  * **Pipeline Backend & Distinzione Ambiti IPv6 (`eero_client.py`):**
    * Estesa la routine di normalizzazione per estrarre sia gli indirizzi instradabili Global Unicast / SLAAC (`ipv6_addresses`), sia gli indirizzi Link-Local `fe80::` (`ipv6_link_local`), esponendo la lista consolidata `ipv6_all`.
    * Risolta la discrepanza per cui alcuni client mostravano un indirizzo IPv6 nell'app ufficiale eero ma non nella dashboard: gli indirizzi `fe80:...` vengono ora conservati e mostrati a fini diagnostici nella dashboard.
    * **Preservazione Isolamento DNS AdGuard:** Gli indirizzi non instradabili `fe80:...` continuano ad essere esclusi dalla sincronizzazione verso AdGuard Home (`ids`), garantendo la corretta risoluzione DNS e rispettando il flag `drop_ipv6`.
  * **Ricerca Istantanea per IPv6 nella Tabella Dispositivi (`app.js`):**
    * La barra di ricerca della pagina dispositivi filtra in tempo reale anche in base a prefissi, singoli ottetti o indirizzi IPv6 completi (`ipv6`, `ipv6_all`).
  * **Badge Discreto nella Tabella Client:**
    * Inserito un badge compatto `IPv6` accanto al MAC address con tooltip al passaggio del mouse che elenca tutti gli indirizzi IPv6 associati al dispositivo, preservando l'ordine e la pulizia del layout.
  * **Sezione Dedicata nel Modale Dispositivo con Copia Rapida (`index.html`):**
    * Box dedicato nella scheda Generale del modale dispositivo che elenca tutti gli indirizzi IPv6, con badge cromatici di categoria (*SLAAC / Global* vs *Link-Local*) e pulsante copia negli appunti con 1 clic (`copyToClipboard`) e toast di conferma.

### 🔒 Hardening di Sicurezza & Vulnerability Remediation (Security Advisories / @carbones73)
* **🛑 Protezione Cross-Origin (CORS) & Middleware CSRF (GHSA-jgpm-8wqq-cchm):**
  * Risolta la vulnerabilità per cui l'API veniva esposta con `allow_origins=["*"]` e `allow_credentials=True`, consentendo a pagine web malevole aperte nel browser sulla LAN di interrogare la dashboard o eseguire richieste cross-site di scrittura (reboot, guest Wi-Fi, port forwarding, DNS sync).
  * CORS disabilitato di default a meno che non sia esplicitata la variabile d'ambiente `CORS_ORIGINS`.
  * Introdotto middleware anti-CSRF che blocca con HTTP 403 Forbidden richieste mutanti (POST/PUT/PATCH/DELETE) prive di intestazione o con `Sec-Fetch-Site: cross-site`.
* **🛡️ Bonifica Credenziali Wi-Fi dall'Overview Pubblico (GHSA-8fm4-wcq4-ch2p):**
  * Sanitizzazione ricorsiva in memoria (`_without_wifi_passwords()`) di tutte le chiavi relative a password (`password`, `passphrase`, `psk`, `network_key`, `wpa_key`, `pppoe_password`) dai dettagli di rete memorizzati nella cache RAM del poller.
  * Gli endpoint pubblici `GET /api/network/overview` e `POST /api/network/refresh` non espongono più le password della rete principale o ospiti in chiaro; l'endpoint dedicato `GET /api/network/guest` conserva la password per il QR code e i controlli dedicati.
* **📑 Switch `API_DOCS` & Swagger/OpenAPI Disattivato di Default (GHSA-f9xp-vqq6-f6r4):**
  * Disattivato di default il montaggio automatico della documentazione interattiva FastAPI (`/docs`, `/redoc`, `/openapi.json`) in contesti privi di autenticazione per evitare che funga da console di scrittura per visitatori non autorizzati sulla rete.
  * Nuova opzione di configurazione `API_DOCS=true` indipendente da `DEBUG` (prevenendo il logging a livello DEBUG di parametri sensibili e token).
* **🔐 Permessi Restrittivi `0600` su `session.json` (GHSA-pqh9-q8vm-x9mh):**
  * Creazione del file del token di sessione eero con modalità `0o600` (lettura/scrittura solo per il proprietario del file) tramite `os.open` e `os.fchmod` preventivo al salvataggio e prima del `truncate`.
  * Prevenuta l'esposizione del token di sessione 2FA ad altri account locali sull'host; documentato nei README l'accesso con `sudo` o `docker exec` in ambienti Linux con container root.

### 🛡️ Telemetria Rigorosa, Accuratezza Radiofrequenza & Stabilità Nodi (PR #47–#53)
* **🛡️ Isolamento Sessioni Live ed Eliminazione Leak Dispositivi Demo (PR #47):**
  * Risolto il potenziale fallback in `get_devices()` che, in presenza di un account autenticato con ID rete temporaneamente non risolto, restituiva la lista dei 10 dispositivi demo simulati.
  * In sessione reale, la chiamata restituisce ora una lista vuota `[]` in attesa della risoluzione della rete, prevenendo la generazione di falsi allarmi "Nuovo dispositivo", campionamenti fantasma nel database SQLite e registrazioni fittizie sui server DNS.
* **⚡ Bonifica Dati Speedtest e Rimozione Misure Gigabit Fittizie (PR #48):**
  * Rimossi i valori di default hardcoded (`951.0` Mbps down, `193.0` Mbps up, `9.0` ms ping e `now()`) usati quando la rete eero non ha mai eseguito un test di velocità WAN nativo.
  * In assenza di misurazioni reali dal cloud eero, i valori rimangono a 0 e il timestamp `None`, impedendo al poller di salvare test inventati su SQLite e garantendo che il pulsante manuale di Speedtest Cloud attenda l'effettivo completamento del test hardware.
* **🌐 Elezione Deterministica Primary Gateway per Segmento di Percorso (Issue #26 / PR #49):**
  * Sostituito il matching a sottostringa (`id in url`) in `get_eeros()` e `_is_gateway_node()` con un confronto rigoroso sull'ultimo segmento di percorso dell'URL (es. `str(url).rstrip('/').split('/')[-1] == str(gw_id)`).
  * Risolve l'anomalia per cui un nodo con ID breve (es. `10`) causava l'elezione errata di nodi con ID contenenti la stessa sequenza numerica (es. `104` o `210`).
* **📶 Distinzione Canali 5 GHz UNII-3 (Dispari) vs 6 GHz e Disaccoppiamento Wi-Fi 7 EHT (PR #50):**
  * Corretta la classificazione del backhaul mesh e dei client wireless:
    * La banda 5 GHz UNII-3 impiega canali dispari (149, 153, 157, 161, 165); la logica radio precedente considerava tutti i canali dispari come 6 GHz, etichettando erroneamente i collegamenti 5 GHz.
    * Il protocollo Wi-Fi 7 (PHY `EHT`) opera su 2.4 GHz, 5 GHz e 6 GHz: la presenza di `phy_type == "EHT"` non è più assunta come indice esclusivo di connessione a 6 GHz.
  * Aggiunti 5 test di regressione dedicati che certificano la conformità spettrale delle frequenze e dei canali.
* **🔧 Correzione Risoluzione Network ID per Regole Port Forwarding & Prenotazioni DHCP (Issue #33 / PR #51):**
  * Risolto l'errore `AttributeError` in `get_forwards_and_reservations()` causato dall'invocazione del metodo inesistente `_resolve_network_id()`, sostituito con `fetch_account_info()`.
  * Aggiunto controllo preventivo che evita chiamate HTTP 400/404 verso l'endpoint cloud `/2.2/networks/None/...` quando la rete non è ancora risolta.
* **📶 Trasparenza Segnale Wireless e Rimozione Campione Fittizio -55 dBm (PR #52):**
  * In `_normalize_device()`, i dispositivi wireless privi di misurazione RSSI nel payload cloud eero non ricevono più il valore di fallback sintetico `-55 dBm`, ma mantengono `signal_rssi = None`.
  * Previene l'inquinamento dello storico campioni SQLite (`device_signal_history`), della Weak Signal Watchlist e del Network Health Score con misurazioni inventate.
* **📈 Stabilizzazione Tassi di Trasmissione in Demo Mode (PR #53):**
  * In `_get_demo_devices()`, memorizzato il throughput iniziale di ciascun apparato demo in `_demo_base_rates`.
  * La variazione casuale $[0.85, 1.25]$ viene applicata alla base fissa anziché al valore del ciclo precedente, eliminando il moto browniano con drift positivo che causava la crescita esponenziale del traffico simulato verso terabit/s dopo sessioni prolungate.

### 🔌 Chiarimento Architetturale Telemetria Layer 2 & Dispositivi Cablati Ethernet (Issue #42)
* **🔌 Spiegazione Tecnica Commutazione Hardware Ethernet & Rimozione Disclaimer Abbonamento:**
  * Risolta la segnalazione [Issue #42](https://github.com/EnricoFlammini/Dashboard_EERO/issues/42) (`jpatchMC`): chiarito il comportamento dei dispositivi cablati via Ethernet in relazione agli abbonamenti eero Plus e alla telemetria nativa dell'hardware.
  * **Analisi di Rete & Architettura Switch ASIC eero:**
    * Nei dispositivi eero, le porte Ethernet operano a livello di switch ASIC hardware Layer 2. La commutazione dei pacchetti tra apparati cablati avviene direttamente nel silicio senza transitare come stream di pacchetti software per-client attraverso la CPU o il demone di telemetria locale del router.
    * Di conseguenza, né il kernel locale eero né gli endpoint REST espongono contatori di throughput (Mbps) o volumi di traffico cumulativo (RX/TX bytes) in tempo reale per le porte cablate, anche per gli utenti con abbonamento **eero Plus** attivo (le statistiche mostrate dall'app ufficiale eero derivano da aggregazioni periodiche e asincrone elaborate a intervalli orari/giornalieri sui server cloud AWS).
  * **Bonifica UI e Messaggi Informativi (`it.json`, `en.json`, `index.html`):**
    * Rimossa la dicitura fuorviante che indicava la necessità dell'abbonamento eero Plus per sbloccare la telemetria in tempo reale dei dispositivi cablati.
    * Aggiornato il tooltip contestuale `usage_ethernet_layer2_note` e il modale di trasparenza dati: viene ora chiaramente spiegato che l'indicatore `↓ — / ↑ — (Cablato)` (o `(Wired)`) riflette la commutazione trasparente Layer 2 hardware dello switch eero, prevenendo fraintendimenti per gli utenti dotati di licenza Plus.

### 🚀 CI/CD & Docker Hub Release Isolation
* **🚀 Isolamento Deterministico del Tag `latest` su Docker Hub:**
  * Risolto il problema critico per cui lo spostamento e il build su Docker Hub dei branch di test (`test`) aggiornava automaticamente il puntatore del tag `latest`, scaricando release candidate pre-rilascio (es. `1.5.00-rc1`) al posto della versione stabile di produzione.
  * Aggiunto `flavor: | latest=false` al workflow GitHub Actions `.github/workflows/docker-publish.yml` su tutti i branch (`main`, `test`, `dev`), garantendo che il tag `:latest` non venga mai generato o sovrascritto implicitamente dai commit o push di rami secondari.
  * Ripristinato il tag `latest` su Docker Hub puntandolo stabilmente all'immagine di produzione `1.4.01`.

### 📊 Risoluzione Collisione Nodi Mesh & Localizzazione "Other/Altro" in Analytics (Issue #41)
* **📊 Match Deterministico ed Esatto per Nodi Mesh con Nomi a Sottostringa:**
  * Risolta la segnalazione [Issue #41](https://github.com/EnricoFlammini/Dashboard_EERO/issues/41) (`Hatton920`): nel grafico *Carico per Nodo Mesh* della sezione Analytics, quando due nodi avevano nomi correlati da sottostringa (es. nodo *"Bedroom"* e nodo *"Issac Bedroom"*), l'operatore `in` assegnava erroneamente tutti i dispositivi del nodo più corto a quello più lungo, azzerando il conteggio client di quest'ultimo.
  * **Algoritmo di Matching Rigoroso in `app/routers/analytics.py`:**
    * Sostituito il matching a sottostringa con una sequenza di matching deterministica: priorità assoluta a `node_id`, poi URL cloud univoco dell'eero, poi numero seriale hardware, e infine confronto esatto di uguaglianza stringa (`==`) tra i nomi normalizzati in minuscolo.
* **🌐 Localizzazione Bilingue Vendor e Categorie ("Other" vs "Altro"):**
  * Risolto l'hardcoding della stringa `"Altro"` nel grafico *Top Hardware Vendors* (segnalato da `Hatton920`), nel grafico a ciambella *Categorie di Dispositivi* e nella colonna categoria della tabella apparati.
  * Nuovi formattatori reattivi `formatCategoryName()` e `formatVendorName()` in `app.js` che traducono dinamicamente le etichette delle barre, segmenti e tooltip in base alla lingua attiva dell'interfaccia (`"Other"` in inglese, `"Altro"` in italiano), sincronizzando istantaneamente i grafici al cambio lingua.

### 🌐 Raffinamento Bilingue UI, Badge Cablati & Fix Toggle AdGuard (Issue #40)
* **🌐 Correzione Toggle AdGuard e Localizzazione Dispositivi Ethernet:**
  * Risolta la segnalazione [Issue #40](https://github.com/EnricoFlammini/Dashboard_EERO/issues/40) (`jpatchMC`):
    * Ripristinato il corretto two-way binding nei toggle di configurazione `prune_stale_ips` e `drop_ipv6` nel modale DNS in `app.js`.
    * Localizzati i badge e i tooltip dei dispositivi cablati (*"Wired"* e spiegazione Layer 2 in inglese quando la lingua è `en`, *"Cablato"* in italiano).
    * Tradotte tutte le stringhe residue segnalate nel modale dettaglio dispositivo (`usage_realtime_counters_hint` e `usage_more_info_btn`) e nei toast di salvataggio delle impostazioni DNS.

### 🌐 Localizzazione Multilingua Daily Digest Telegram & Scheda Controlli (Issue #38)
* **🌐 Supporto Bilingue Completo (EN & IT) per Notifiche & Daily Digest Telegram:**
  * Risolta la segnalazione [Issue #38](https://github.com/EnricoFlammini/Dashboard_EERO/issues/38) (`stevehoek`): il report giornaliero di riepilogo inviato su Telegram veniva generato e formattato esclusivamente in italiano anche quando l'utente aveva impostato la dashboard in lingua inglese.
  * **Sincronizzazione Lingua Utente tra Frontend e Backend:**
    * Nuovi endpoint REST `GET /api/system/language` e `POST /api/system/language` per memorizzare e sincronizzare in modo persistente su SQLite la preferenza linguistica dell'utente (`en` o `it`).
    * Quando l'utente seleziona la lingua dal menù a tendina nell'header, la modifica viene propagata istantaneamente al backend.
    * Variabile d'ambiente configurabile `DASHBOARD_LANG` (default: `en`).
  * **Notifiche Telegram & Allarmi Bilingue:**
    * **Daily Digest:** Titoli, etichette di rete, frequenze Wi-Fi (es. *6 GHz: 2 | 5 GHz: 4 | Wired: 1* vs *Cablati: 1*), nodi operativi e stato speedtest formattati accuratamente nella lingua scelta dall'utente.
    * **Intruder Alert / Nuovo Dispositivo:** Messaggi e titoli generati in italiano o inglese (*"🚨 New Device Detected on eero Network!"* vs *"🚨 Nuovo Dispositivo Rilevato nella Rete eero!"*).
    * **Nodo Mesh Offline:** Titolo e corpo del messaggio localizzati.
    * **Test Notifiche:** Messaggio di test coerente con la lingua attiva.
* **🌐 Traduzione Stringhe Mancanti nella Scheda Controlli & QR Ospiti:**
  * Sostituita la descrizione hardcoded in italiano della card Telegram con la chiave reattiva `controls.notifications_desc` (*"Instant alerts on disconnections and new clients"* / *"Avvisi immediati su disconnessioni e nuovi client"*).
  * Tradotta integralmente la card **Aggiornamenti Container & Manutenzione Docker** (`controls.docker_*`): titolo, sottotitolo, etichette versione installata, stato socket Docker (*"🟢 /var/run/docker.sock Detected"* vs *"⚪ Not mounted (CLI Mode)"*), ultima release e pulsanti di aggiornamento con 1 clic.
  * Localizzate le etichette di sincronizzazione e i placeholder della sezione **Multi-Engine DNS Synchronizer** (`controls.dns_last_sync_prefix`, `controls.dns_never_synced`, `controls.dns_server_name_placeholder`, `controls.dns_password_unchanged`).

### 🌐 Correzione Riconciliazione Primary Gateway in Topologie Multi-Ethernet (Issue #36)
* **🌐 Elezione Deterministica del Primary Gateway su Switch e Reti Cablate:**
  * Risolta la segnalazione [Issue #36](https://github.com/EnricoFlammini/Dashboard_EERO/issues/36) (`jpatchMC`) relativa all'errata identificazione del nodo Gateway primario in topologie dove più nodi eero secondari (leaf) sono collegati via Ethernet tramite switch.
  * **Gerarchia di Riconciliazione Rigorosa in `get_eeros()`:** L'elezione del Primary Gateway ora rispetta una precedenza assoluta:
    1. ID/URL univoco fornito direttamente dai metadati di rete eero Cloud (`current_gateway_id`, `current_gateway_url`).
    2. Nome del gateway registrato nella rete (`current_gateway_name`, es. *"Family Room"*).
    3. IP del gateway di subnet LAN (`current_gateway_ip`, tipicamente `192.168.4.1`).
    4. Nodo con flag `is_gateway` confermato da telemetria.
    5. Fallback su porte WAN fisiche solo in assenza di metadati IP e ID.
  * **Demozione e Classificazione Accurata Nodi Foglia:** I nodi secondari cablati via Ethernet (come l'eero *"Office"* con porta gigabit) non vengono più erroneamente marcati come Gateway WAN, ma etichettati accuratamente come `Ethernet (1.0 Gbps)` o `Ethernet (Cablato)`.

### 📶 Smart Signal Watchlist & Bonifica Transitori di Uscita (Fade-out Pruning)
* **📶 Prevenzione Falsi Positivi per Dispositivi Mobili che Escono di Casa:**
  * Risolto il problema per cui smartphone o tablet portati fuori dall'abitazione registravano un ultimo campione di segnale molto debole (es. -89 dBm sul cancello o per strada) che restava visibile per 6 ore nella *Weak Signal Watchlist*, suggerendo erroneamente di riposizionare i beacon eero.
  * **Bonifica Transitori di Uscita (`prune_device_exit_transient_samples`):** Il demone di polling rileva istantaneamente quando un dispositivo wireless si disconnette (`connected: True -> False`) e ripulisce in background gli ultimi campioni critici (< -75 dBm) generati durante l'allontanamento fisico negli ultimi 5 minuti prima della disconnessione.
  * **Filtro di Presenza Attiva in Tempo Reale:** L'endpoint `/api/metrics/signal/overview` filtra le statistiche e la Watchlist solo per i dispositivi wireless attualmente connessi alla rete mesh. I dispositivi disconnessi non inquinano più i KPI di salute e i consigli di riposizionamento beacon.
  * **Interfaccia Pulita (Strict No-Emoji):** Sostituzione delle emoji nell'intestazione della Watchlist con iconografia SVG vettoriale ad alta definizione integrata nel design system dark/light.

### 🌐 Multi-Network Fleet Management & Hot-Swap Dinamico (Issue #22)
* **🌐 Supporto Multi-Rete per Account eero Multipli & Fleet Management:**
  * Risolta la segnalazione [Issue #22](https://github.com/EnricoFlammini/Dashboard_EERO/issues/22) e recepita la richiesta della community (`mayhemkrew`) per supportare account eero con più reti configurate sotto lo stesso account utente (es. casa vacanze, ufficio, parenti).
  * **Selettore Rete Integrato nell'Header (Windows 11 Fluent):** Nuovo selettore a tendina con animazione Fluent, conteggio nodi mesh e client attivi per ciascuna rete.
  * **Persistenza dell'Elezione Rete tra i Cicli di Polling:** Il poller e l'eero client memorizzano la rete attiva selezionata dall'utente (`current_network_id`) prevenendo qualsiasi reset automatico su `networks[0]`.
  * **API REST dedicate:**
    * `GET /api/network/list`: Elenco completo di tutte le reti accessibili (dirette, condivise, guest, admin) con metadati di stato.
    * `POST /api/network/switch`: Switch atomico con invalidazione istantanea della cache in memoria e re-polling immediato.
  * **Simulatore Multi-Rete in Demo Mode:** Creazione di due ambienti simulati indipendenti (*"Casa Rossi Mesh 6E"* e *"Ufficio & Studio Pro Mesh"* con eero Max 7 e porte 2.5 Gbps) per testare e mostrare lo switch in tempo reale a zero configurazione.

### 🧹 Intelligent Address Pruning & Esclusione IPv6 DNS (Issue #31 & #30)
* **🧹 Pruning Automatico IP Obsoleti e Lease SLAAC IPv6 su AdGuard Home:**
  * Risolta la segnalazione [Issue #31](https://github.com/EnricoFlammini/Dashboard_EERO/issues/31) e [Issue #30](https://github.com/EnricoFlammini/Dashboard_EERO/issues/30) (`jpatchMC`) per cui la sincronizzazione con AdGuard Home accumulava centinaia di indirizzi IPv6 temporanei SLAAC scaduti e vecchi lease DHCP per lo stesso client MAC.
  * **Riconciliazione Intelligente:** Implementata la pulizia chirurgica in `_merge_adguard_client_data`: vengono conservati tutti i MAC hardware e i tag/CIDR personalizzati, mentre gli indirizzi IPv6 SLAAC non più presenti nella telemetria attiva di eero vengono rimossi automaticamente dal payload inviato ad AdGuard Home (`/control/clients/update`).
  * **Opzioni Selettive per Istanza DNS:** Aggiunti toggle di configurazione individuali per ciascun server DNS:
    * `prune_stale_ips`: Abilita/disabilita la potatura dei lease obsoleti.
    * `drop_ipv6`: Esclude completamente gli indirizzi IPv6 dalla sincronizzazione per chi gestisce reti solo-IPv4.

### 📈 Device Data Usage Insights Suite (ROADMAP v1.5.0)
* **📈 Monitoraggio Storico Consumo Dati per Singolo Dispositivo:**
  * Implementata la suite di analisi per dispositivo con nuova tabella SQLite ad alte prestazioni `device_usage_history` con indici temporali e MAC dedicati.
  * **Campionamento Continuo Delta Traffico:** Rilevamento continuo dei volumi di download/upload e calcolo throughput effettivo (Mbps) durante i cicli di polling.
  * **Nuova Tab 4 nel Dettaglio Dispositivo:** Scheda "Consumo Dati" con filtri temporali:
    * **Ultime 24h** (campionamento orario/delta)
    * **7 Giorni** (aggregazione giornaliera)
    * **30 Giorni** (aggregazione mensile)
  * **Grafico Interattivo Chart.js:** Visualizzazione grafica con curve di download/upload, indicatori di picco e badge di riepilogo metriche (Download Totale, Upload Totale, Traffico Combinato).
  * **Widget Top Bandwidth Hogs nella Dashboard:** Card nella vista principale per visualizzare istantaneamente la classifica dei dispositivi che consumano più traffico nella rete, con accesso con 1 clic al dettaglio del dispositivo.
  * **Raffinamento UI & Fix Selettore Temporale Widget:** Visualizzazione dedicata e pulita per Download (↓) e Upload (↑) con rimozione del volume totale ridondante, fix del binding dei pulsanti periodo (*Last 24h*, *7 Days*, *30 Days*) e gestione intelligente del delta storico di consumo in `db.py`.
  * **Nuova Colonna Traffico (Download / Upload) nella Tabella Dispositivi:** Esposizione diretta dei volumi di Download (`DL ↓`) e Upload (`UL ↑`) (con eventuale throughput istantaneo attivo) per ciascun client connesso nella pagina Dispositivi, con ordinamento dinamico e bidirezionale indipendente per Download o Upload.
  * **⚡ Fix Telemetria Traffico Dispositivi Cablati (Ethernet) & Gestione Stato Layer 2:**
    * Corretto il bug in `_normalize_device` che sovrascriveva e azzerava i contatori `rx_bytes`, `tx_bytes`, `download_rate_mbps` e `upload_rate_mbps` quando assenti a radice del payload o derivati da `usage`.
    * Introdotto arricchimento periodico via endpoint cloud `/networks/{id}/data_usage/devices` (con cache a 5 min e backoff intelligente) per reti con abbonamento eero Plus attivo.
    * Sostituita la visualizzazione fuorviante `↓ 0 B / ↑ 0 B` con l'indicatore dedicato `↓ — / ↑ — (Cablato)` dotato di tooltip esplicativo sulla natura dello switching Layer 2 hardware degli apparati eero (i contatori pacchetti hardware nativi sono esposti dal kernel eero solo per le stazioni Wi-Fi).
  * **Trasparenza Stima Consumi & Resilienza Reset Hardware (v1.5.0):**
    * **Algoritmo Delta Resiliente a Standby e Roaming (`db.py`):** Risolto il problema di azzeramento o perdita dei volumi scaricati quando un client va in standby, sospensione o cambia nodo mesh (eventi che resettano a zero i contatori fisici Wi-Fi dell'eero). Ora la funzione `get_device_usage_history` calcola l'accumulo iterativo rilevando automaticamente i reset e sommando i volumi prima e dopo l'interruzione.
    * **Pulsanti di Aiuto Contestuale `?` e Badge "Dati Stimati":** Aggiunti badge e pulsanti `?` dedicati accanto a tutti i contatori numerici (Download Totale, Upload Totale, Traffico Combinato e colonna Traffico nella tabella principale).
    * **Modale Informativo Trasparenza Calcolo:** Popover integrato che spiega chiaramente come viene stimata la telemetria senza abbonamento eero Plus (conteggio pacchetti Wi-Fi), il comportamento in caso di standby, la compressione del traffico nei download di giochi/file e la differenza tra contatore cumulativo assoluto a vita e delta nel periodo selezionato.

### 📊 Statistiche & Analytics di Rete, Analisi SLA ISP & Data Export Center (ROADMAP v1.5.0)
* **📊 Nuova Pagina / Vista UI "Statistiche & Analytics":**
  * Introdotta una nuova sezione principale accessibile dalla barra laterale di navigazione con iconografia vettoriale SVG Fluent (strict no-emoji).
  * **4 Card KPI di Sintesi Rete:**
    * *Affidabilità Provider (SLA):* Indice percentuale (0-100%) con badge di salute *SLA OK* / *Degraded*.
    * *Velocità Media WAN:* Throughput aggregato di Download (↓) e Upload (↑) misurato nei test storici.
    * *Latenza & Jitter Medio:* Ping medio e varianza temporale della connessione internet (± ms jitter).
    * *Densità Dispositivi Mesh:* Rapporto medio client/nodo e conteggio apparati attivi rispetto alla capacità dell'infrastruttura.
  * **Griglia 2x2 Grafici di Ripartizione Rete (Chart.js):**
    * *Distribuzione Bande Wi-Fi & Cablato:* Grafico a ciambella (doughnut) per 6 GHz, 5 GHz, 2.4 GHz ed Ethernet con percentuali calcolate in tempo reale.
    * *Carico per Nodo Mesh:* Grafico a barre orizzontali che evidenzia la distribuzione del carico client su ciascun beacon/gateway eero.
    * *Categorie di Dispositivi:* Suddivisione visiva dei client per tipologia (Computer, Smartphone & Tablet, IoT & Smart Home, Entertainment, Altro).
    * *Top Produttori Hardware (OUI):* Riconoscimento fingerprinting dei vendor (Apple, Samsung, Amazon, Google, Sony, Shelly, Espressif, ecc.) basato sui prefissi MAC address.
  * **Trend Prestazioni Linea & Monitoraggio SLA ISP:**
    * Grafico lineare temporale multilinea interattivo con doppio asse Y (Throughput WAN in Mbps e Latenza Ping in ms).
    * Selettore di periodo temporale a 7 giorni e 30 giorni con ricaricamento dinamico.
    * Barra metriche SLA dedicata: *Test Eseguiti*, *Picco Download*, *Picco Upload*, *Latenza Minima*, *Jitter Medio*, *Indice SLA ISP*.
  * **Centro Esportazione Dati (Data Export Center):**
    * Esportazione aperta in formato standard RFC 4180 CSV e JSON strutturato per 4 dataset fondamentali:
      1. *Dispositivi Client (`/api/analytics/export/devices`):* MAC, IP, nome host, frequenza Wi-Fi, nodo mesh, RSSI e traffico.
      2. *Storico Speed Test (`/api/analytics/export/speedtest`):* Risultati dei test di velocità WAN eseguiti dal router.
      3. *Campionamenti Segnale Wi-Fi RSSI (`/api/analytics/export/signal`):* Storico temporale della potenza del segnale per apparato.
      4. *Consumo Dati (`/api/analytics/export/usage`):* Serie storica dei volumi scambiati (RX/TX/Totale MB e pacchetti).

### Tooltip Interattivo con Elenco Dispositivi nei Grafici di Distribuzione (v1.5.0)
* **Anteprima Dispositivi al Passaggio del Mouse sui Grafici Analytics:**
  * Hovering su qualsiasi barra, segmento o slice nei 4 grafici di distribuzione della sezione Analytics mostra ora nel tooltip scuro l'elenco nominativo completo dei dispositivi che compongono quel dato.
  * **Backend (`/api/analytics/distribution`):** L'endpoint restituisce il campo aggiuntivo `"devices": [...]` per ciascuna categoria — frequenze Wi-Fi, carico nodi mesh, categorie dispositivi e top vendor — popolato con i nomi visualizzabili di ciascun client (alias personalizzato → nickname → hostname → IP → MAC).
  * **Helper `_get_device_display_name()`:** Funzione backend dedicata per la risoluzione gerarchica del nome visualizzato di ciascun client, garantendo sempre un'etichetta leggibile dall'utente.
  * **Tooltip Scuro Fisso (Chart.js):** Tutti e 4 i grafici usano un tooltip con sfondo `rgba(15, 23, 42, 0.96)` (nero antracite) marcato con il flag interno `_customDark: true`, che preserva il contrasto e impedisce la sostituzione al cambio tema chiaro/scuro.
  * **Formattazione Strutturata con `formatDevicesTooltipAfterBody()`:** La lista viene visualizzata con intestazione `Dispositivi (N):` (o `Devices (N):` in inglese), voci con bullet `•` e troncamento automatico a 15 elementi con contatore overflow (`... e altri X`).
  * **Integrazione con `updateAllChartsTheme()`:** La funzione di sincronizzazione temi verifica il flag `_customDark` prima di sovrascrivere il `backgroundColor` del tooltip, garantendo la persistenza del rettangolo scuro in tutte le modalità di visualizzazione.

---

## [1.4.02] - 2026-09-19

### ⚡ Fix Lock SQLite all'Avvio durante la Pulizia dei Dati Mock Speedtest (Issue #35)
* **⚡ Risoluzione Errore `database is locked` in fase di Inizializzazione Schema:**
  * Risolta la segnalazione [Issue #35](https://github.com/EnricoFlammini/Dashboard_EERO/issues/35) per cui all'avvio del container la routine `purge_all_mock_data()` in `db.py` falliva con eccezione `OperationalError: database is locked`, impedendo la cancellazione automatica dei record orfani TIM FTTH (`912.45 Mbps / 298.10 Mbps`) dal database SQLite `metrics.db`.
  * **Riutilizzo Connessione Attiva in `init_db`:** Aggiornato il metodo `purge_all_mock_data(conn=db)` per consentire l'esecuzione delle query di pulizia direttamente all'interno della transazione di inizializzazione dello schema, evitando l'apertura di una seconda connessione concorrente e finalizzando tutte le operazioni in un unico `await db.commit()` atomico.
  * **Mantenimento Modalità Standalone:** La routine preserva la gestione con connessione autonoma e commit dedicato quando invocata al di fuori di `init_db()` (es. script o manutenzione).
  * **Copertura Test Estesa:** Aggiunto caso di test dedicato in `scripts/run_pre_release_tests.py` che verifica l'assenza di lock SQLite durante l'esecuzione di `init_db()` in presenza di record mock residui.

---

## [1.4.01] - 2026-09-17 (v1.4.1)

### 🌐 Risoluzione Accurata Primary Gateway & Correzione Nodi PoE (Issue #26)
* **🌐 Riconciliazione Avanzata Primary Gateway Mesh:**
  * Risolta la segnalazione [Issue #26](https://github.com/EnricoFlammini/Dashboard_EERO/issues/26) in cui nodi secondari/extender alimentati tramite iniettore PoE (es. eero Outdoor 7) venivano erroneamente identificati come `PRIMARY GATEWAY (WAN)` al posto del reale router principale (es. eero Max 7) collegato all'ONT/modem su porta 10 Gbps.
  * **Correlazione Autoritaria con Endpoint di Rete (`/2.2/networks/{id}`):** Memorizzazione persistente in sessione dell'identificativo e dell'URL del Gateway autoritativo fornito da eero Cloud (`gateway_eero_id`, `gateway_eero_url`, `gateway_ip`), utilizzato come criterio primario di elezione del nodo router.
  * **Rilevamento Porte WAN Fisiche:** Ispezione delle proprietà delle porte Ethernet del nodo (`isWanPort`, `role: wan`, `type: wan`) con annotazione esplicita `"Port X (WAN)"` ed elezione prioritaria del nodo dotato di uplink WAN verso l'ISP.
  * **Demotion Intelligente Nodi Extender:** Qualora un nodo extender (privo di connessione WAN a monte) fosse stato provvisoriamente etichettato come gateway, viene retrocesso ad apparato mesh preservando il suo reale stato di connessione: se alimentato da iniettore PoE (senza uplink cablato alla rete) viene correttamente identificato come `Wireless Mesh (6 GHz)` o `5 GHz` anziché mostrare etichette fuorvianti.

### 🏷️ Estrazione DNS Personalizzati & Rimozione Fallback IP Sviluppatore (Issue #30)
* **🏷️ Risoluzione Server DNS Personalizzati nel Pannello di Controllo:**
  * Risolta la segnalazione [Issue #30](https://github.com/EnricoFlammini/Dashboard_EERO/issues/30) per cui nella card principale della dashboard venivano mostrati i server DNS `192.168.4.104, 1.1.1.1` nonostante l'utente avesse configurato server DNS personalizzati nell'app eero.
  * **Parsing Ricorsivo Configurazioni DNS Annidate:** Implementata la scansione ad albero in `_normalize_network_details` per estrarre coerentemente gli IP dalle strutture annidate restituite dall'API cloud (`dns.custom.nameservers`, `dns.nameservers`, `dns.ips`, `wan_dns`, `dhcp.dns`).
  * **Rimozione IP Sviluppatore:** Eliminato il fallback hardcoded `192.168.4.104` sia dal backend Python sia dal metodo frontend `formatDnsServers(dns)` in `app.js`.
  * **Fallback Dinamico su Gateway LAN:** Quando non è impostato alcun DNS personalizzato a monte (DNS ISP / caching resolver locale), la dashboard mostra coerentemente l'IP del gateway eero della rete (`gateway_ip` o `192.168.4.1`).

### 📶 Rilevamento Frequenze Backhaul Mesh Wi-Fi 6E / Wi-Fi 7 (6 GHz vs 5 GHz)
* **📶 Riconoscimento Dinamico Backhaul Wireless 6 GHz sui Nodi Mesh:**
  * Risolta la discrepanza per cui la dashboard mostrava `Wireless Mesh (5 GHz)` mentre l'app mobile eero ufficiale riportava `6 GHz` sui nodi mesh Wi-Fi 6E (eero Pro 6E) e Wi-Fi 7 (eero Max 7 / Outdoor 7).
  * **Ispezione Frequenze MHz & Canali PSC:** Estesa la normalizzazione dei nodi (`_normalize_eero_node`) per interpretare frequenze espresse in MHz (`5900 - 7200 MHz`), canali PSC (Preferred Scanning Channels: 37, 53, 69, 85, 101, 117, 133, 181, 197, 213, 229) e canali esclusivi 6 GHz (> 177 o dispari).
  * **Risolto Conflitto Canale 69:** I canali PSC a 6 GHz (in particolare il canale 69) non ricadono più per errore nel range generico dei canali 5 GHz.
  * **Fallback Consapevole dell'Hardware:** In assenza di metadati espliciti di frequenza nel payload REST dell'API cloud eero, il sistema riconosce i modelli hardware Wi-Fi 6E/7 (`eero Pro 6E`, `eero Max 7`) e imposta coerentemente il backhaul su `Wireless Mesh (6 GHz)` in linea con la negoziazione primaria di TrueMesh.
  * **Interfaccia & Stile UI:** Introdotto styling cromatico dedicato (`text-sky-600 dark:text-sky-400`) per evidenziare immediatamente i nodi con collegamento backhaul a 6 GHz.

### 🔍 Fix Filtri Frequenze Elenco Dispositivi (6 GHz, 5 GHz, 2.4 GHz)
* **🔍 Risolto Bug di Visualizzazione Vuota nei Filtri Banda:**
  * Risolto il bug in `app.js` (`filteredDevices`) per cui selezionando i filtri di frequenza wireless (`6GHz`, `5GHz`, `2.4GHz`) la tabella dispositivi risultava vuota a causa della mancata dichiarazione della variabile di filtro `b` (ReferenceError).
  * Rafforzato il matching di banda con l'ispezione delle frequenze MHz (`5900-7200 MHz`), canali PSC Wi-Fi 6E/7 e canali 2.4/5 GHz.

### 📊 Allineamento Descrizione & Payload Webhook Daily Digest (Issue #32)
* **📊 Correzione Testo Descrittivo ed Esposizione Metriche Stabilità Rete:**
  * Risolta la segnalazione [Issue #32](https://github.com/EnricoFlammini/Dashboard_EERO/issues/32) in cui la card del Report Digest Giornaliero riportava una descrizione non allineata ai dati effettivamente inviati via Webhook e Telegram.
  * **Allineamento Stringhe UI (IT & EN):** Aggiornate le traduzioni in `it.json` ed `en.json` per riflettere con precisione le metriche reali generate dal digest: salute e stabilità della linea, ripartizione dei client connessi per banda Wi-Fi (6 GHz, 5 GHz, 2.4 GHz, cablati), stato nodi mesh e velocità WAN/latenza gateway.
  * **Esposizione Alias Semantico `line_stability`:** Introdotto il campo esplicito `"line_stability"` nel payload del webhook `daily_digest` (pari all'Health Score di rete), facilitando l'integrazione diretta su Home Assistant e preservando `health_score` per piena retrocompatibilità.
  * **Documentazione Aggiornata:** Allineata la struttura d'esempio del payload JSON del webhook in `README.md`.

### 📡 Rilevamento Accurato Nodi Mesh Offline & Gestione Riavvii (Issue #34)
* **📡 Risoluzione Rilevamento Nodi Disconnessi & Webhook `node_offline`:**
  * Risolta la segnalazione [Issue #34](https://github.com/EnricoFlammini/Dashboard_EERO/issues/34) per cui nodi eero offline non venivano mai rilevati come disconnessi e il webhook `node_offline` non veniva emesso.
  * **Eliminazione Fallback Fallace:** Rimosso il fallback `node.get("connected", True)` in `_normalize_eero_node()`, che normalizzava forzatamente tutti i nodi a `online` a causa dell'assenza della proprietà `connected` nel payload REST `/eeros`.
  * **Ispezione Telemetria Cloud eero:** Implementata l'ispezione gerarchica e autoritativa dei campi reali `heartbeat_ok`, `status` (`green`, `yellow`, `red`) e `state` (`ONLINE`, `REBOOTING`, `OFFLINE`).
  * **Distinzione Nodi in Reboot vs Offline:** I nodi in fase di riavvio (`state: REBOOTING` o `status: rebooting`) vengono classificati come `"rebooting"`, prevenendo falsi allarmi durante i reboot intenzionali e mostrando nell'interfaccia grafica il badge dedicato in ambra pulsante (*"In Riavvio • Riconnessione..."*).
  * **Triggering Affidabile Allarmi & Webhook:** Al verificarsi di una reale caduta del nodo (`heartbeat_ok: False` o `status: red`), il poller registra tempestivamente la transizione a `offline` ed emette la notifica Telegram e il webhook `node_offline`.

### ⚡ Prevenzione Infiltrazione Dati Mock TIM nello Storico Speedtest (Issue #35)
* **⚡ Blocco Telemetria Demo e Isolamento Dati WAN Reali:**
  * Risolta la segnalazione [Issue #35](https://github.com/EnricoFlammini/Dashboard_EERO/issues/35) per cui in condizioni di glitch transitorio dell'API cloud eero (timeout, rate limit HTTP 429, 502/503), venivano registrati nello storico delle prestazioni i valori demo hardcoded dell'ISP italiano (`TIM FTTH 1Gbps / 300Mbps`, `912.45 Mbps` download, `298.10 Mbps` upload).
  * **Eliminazione Fallback Demo in Sessioni Autenticate:** Modificato `EeroClient` in modo che `get_network_details()`, `get_eeros()` e `fetch_account_info()` mantengano in cache l'ultimo stato noto reale (`_last_network_details`, `_last_eeros`) anziché restituire i dati mock/demo quando l'utente è autenticato.
  * **Filtro di Validazione Poller:** Aggiunta una guardia esplicita nel ciclo di polling (`poller.py`) che scarta qualsiasi telemetria speedtest corrispondente ai profili mock (`TIM FTTH` o `912.45 / 298.10`) se non si è in modalità demo attiva, prevenendone la scrittura sul database SQLite.
  * **Rimozione Fallback Sintetici in `SpeedtestService`:** Eliminati i valori cablati di throughput (`969.9 / 193.2`) e il fallback su provider sintetici (`Wind Tre` / `Fastweb`) durante le sessioni autenticate: in caso di anomalia temporanea delle API eero il test fallisce in modo pulito e tracciato, senza inquinare lo storico con dati fittizi.
  * **Purge Automatico Record Anomali dal Database:** Aggiornata la routine di avvio `purge_all_mock_data()` in `db.py` per ripulire retroattivamente e automaticamente dal database SQLite qualsiasi record orfano contenente dati demo (`TIM FTTH`, `Fastweb / Wind Tre`, `912.45 / 298.10 Mbps`).

---

## [1.4.0] - 2026-09-12

### 🛡️ Supporto Nativo Pi-hole v6 REST API & Bare Hostnames (Issue #25)
* **🛡️ Sincronizzazione Completa con Pi-hole v6 REST API:**
  * Risolta la segnalazione [Issue #25](https://github.com/EnricoFlammini/Dashboard_EERO/issues/25) in cui i test di connessione su Pi-hole v6 avevano esito positivo ma la sincronizzazione restituiva errore HTTP 400 a causa dell'uso del vecchio endpoint v5 (`/admin/api.php?customdns`).
  * Implementata la sincronizzazione nativa tramite la REST API di Pi-hole v6: recupero degli host configurati con `GET /api/config/dns/hosts` e aggiornamento batch atomico con `PATCH /api/config` (con fallback su `PUT /api/config/dns/hosts/{value}`).
  * Supporto per istanze Pi-hole v6 senza password e gestione dell'autenticazione tramite sessione/SID (`POST /api/auth` e header `sid`).
  * Mantenuta piena retrocompatibilità con Pi-hole v5 tramite fallback automatico.
* **🏷️ Supporto Hostname Senza Dominio / Zona Opzionale (Bare Hostnames):**
  * Rimossa la forzatura obbligatoria del suffisso `.lan`: il campo "Zona / Dominio" nel pannello Multi-DNS è ora opzionale.
  * Se il campo è lasciato vuoto, l'applicazione sincronizza direttamente gli hostname puliti (es. `mypc`, `printer`, `nas`) senza aggiungere alcun suffisso di dominio.

### 🔧 Normalizzazione Avanzata Prenotazioni DHCP & Regole Port Forwarding su Eero Cloud
* **🔧 Risoluzione Completa Visualizzazione & Harvesting Port Forwarding:**
  * **Risolto Bug Critico di Routing FastAPI (Shadowing Endpoint Rules):** Risolta la collisione di routing in `devices.py`: la rotta generica catch-all `@router.get("/{device_id_or_mac:path}")` era definita prima di `@router.get("/{mac_address}/rules")`, intercettando qualsiasi chiamata verso `.../rules` e restituendo un oggetto nullo che azzerava la lista delle regole nel modale. Riposizionata la rotta catch-all alla fine del router.
  * **Arricchimento Bidirezionale Dispositivo (`dev_map`):** Risolto il caso reale in cui le regole create dall'app ufficiale eero collegano solo la risorsa `device` senza includere un campo `ip` esplicito nel payload JSON: la dashboard ora incrocia istantaneamente MAC e IP del dispositivo registrato in cache, popolando correttamente le regole.
  * Risolto il disallineamento nei nomi di campo restituiti dall'API eero Cloud (`gateway_port`, `client_port`, `port`, `internal_ip`, associazione a `reservation`), garantendo il mapping bidirezionale con i campi dell'interfaccia (`port_from`, `port_to`, `ip`, `description`).
  * Implementato l'harvesting ricorsivo delle regole di inoltro porte sia da endpoint dedicati (`/forwards` e `/port_forwards`) sia annidate all'interno di ciascun oggetto prenotazione DHCP (`r["forwards"]` o `r["port_forwards"]`), con fallback sulle proprietà di rete `/networks/{id}`, deduplicazione automatica e arricchimento tramite `res_map` e `dev_map`.
  * Ottimizzato il matching delle regole nella scheda del dispositivo (`/api/devices/{mac}/rules`) verificando correlazione multi-criterio: set `target_ips` (IP attivo, IP prenotato, live IP puliti da porte o CIDR), MAC address e puntatori risorsa eero.
  * Aggiunto supporto nel frontend (`index.html`) per porte singole `fwd.port` ed estrazione sicura dell'ID di cancellazione dalle URL delle regole.
* **📋 Risoluzione Ricorsiva Prenotazioni DHCP & Badge "STATIC" Globale:**
  * Risolto il mancato rilevamento delle prenotazioni DHCP e il mancato aggiornamento del badge "STATIC" nella tabella principale dei dispositivi: l'API eero incapsula frequentemente i metadati del dispositivo all'interno di un oggetto o dizionario annidato `device` (es. `{"url": "...", "mac": "...", "nickname": "..."}`) o tramite riferimento URL.
  * Introdotta l'estrazione ricorsiva in `_normalize_reservation` e la correlazione automatica con i dispositivi noti in cache RAM tramite ID e URL del dispositivo.
  * Aggiunta la risoluzione automatica preventiva del `current_network_id` in `get_forwards_and_reservations` prima delle chiamate endpoint, prevenendo richieste HTTP 404/400 se l'ID di rete non è pre-popolato nelle variabili d'ambiente.
  * Sincronizzata la mappa `cloud_reservations` nel poller in background (`poller.py`), assicurando che tutti i dispositivi con prenotazione attiva vengano contrassegnati con `is_static: True` ed evidenziati visivamente con il badge verde `STATIC` nella lista dispositivi.

### ⚡ Ottimizzazione Connection Pooling & In-Memory DNS Caching (Issue #24)
* **⚡ Risoluzione Query DNS Eccessive verso `api-user.e2ro.com`:**
  * Risolta la segnalazione [Issue #24](https://github.com/EnricoFlammini/Dashboard_EERO/issues/24) relativa all'elevato numero di richieste DNS generate dal container (oltre 160.000 query in 30 giorni) registrate nei server DNS di rete (AdGuard Home / Pi-hole).
  * **Persistent HTTP Connection Pooling & Keep-Alive:** `EeroClient` ora mantiene un'istanza condivisa di `httpx.AsyncClient` riutilizzando le connessioni TCP/TLS con keep-alive a 120s. Finché la connessione è attiva nel pool, le richieste API avvengono senza generare alcuna query DNS.
  * **In-Memory DNS TTL Cache (`dns_cache.py`):** implementato un resolver cache thread-safe in memoria con TTL di 300 secondi (5 minuti) attorno a `socket.getaddrinfo`. In caso di riconnessione o timeout, l'IP di `api-user.e2ro.com` viene fornito istantaneamente dalla RAM a 0ms, abbattendo oltre il 99.9% delle query DNS verso l'upstream.
  * **Zero Impatto sulla Frequenza Dati:** la frequenza di aggiornamento della telemetria e dei dispositivi in tempo reale rimane invariata, con una latenza per ciclo del poller ridotta da ~1.5s a ~250ms grazie al riutilizzo della sessione crittografica TLS.

### 🛡️ Opzione Drop IPv6 per Sincronizzazione AdGuard Home (Issue #23)
* **Flag CLI `--drop-ipv6` / `--no-ipv6` e Variabile d'Ambiente `EERO_DROP_IPV6`:**
  * Risolta la richiesta [Issue #23](https://github.com/EnricoFlammini/Dashboard_EERO/issues/23) consentendo di escludere gli indirizzi IPv6 temporanei/rotanti (SLAAC / Privacy Extensions RFC 4941) che possono creare anomalie, conflitti o record duplicati nei log di AdGuard Home.
  * **Epurazione Retroattiva su AdGuard Home:** eseguendo `adguard_sync.py --drop-ipv6`, gli indirizzi IPv6 precedentemente registrati nei client AdGuard vengono automaticamente rimossi dagli identificatori `ids` preservando tutte le regole personalizzate, upstream e filtri.
  * **Parametro Query API:** aggiunto `include_ipv6: bool = Query(True)` all'endpoint REST `GET /api/devices/export/adguard` per permettere l'esportazione selettiva (`?include_ipv6=false`).

### ❤️ Network Health Score Breakdown & Modale Diagnostico Interattivo (Issue #15)
* **❤️ Finestra Modale Diagnostica Interattiva a 4 Pilastri:**
  * Risolta la richiesta [Issue #15](https://github.com/EnricoFlammini/Dashboard_EERO/issues/15) rendendo il badge circolare dello **Health Score** nell'header completamente cliccabile e interattivo in Windows 11 Fluent Design.
  * Accessibilità ottimizzata anche per smartphone e schermi compatti grazie all'access point integrato nella card WAN della tab Overview.
  * Suddivisione analitica dello stato di salute su 4 Pilastri Fondamentali (Totale 100 pt):
    1. 🌐 **Topologia Mesh & Nodi (Max 40 pt):** Monitoraggio nodi mesh online/offline e integrità backhaul (1Gbps/cablato vs wireless mesh degradato).
    2. ⚡ **Gateway WAN & Internet (Max 30 pt):** Raggiungibilità uplink provider, stato gateway e controllo latenza ping.
    3. 📶 **Qualità Segnale Wi-Fi Client (Max 20 pt):** Identificazione precisa dei client con segnale RSSI degradato (< -75 dBm / < -82 dBm) e relative penalità.
    4. 📡 **Distribuzione Canali & Frequenze (Max 10 pt):** Bilanciamento frequenze (6 GHz, 5 GHz, 2.4 GHz) e prevenzione affollamento canali/nodi.
  * **Analisi Puntuale delle Penalità (Active Factors):** Visualizzazione chiara dei fattori attivi che riducono il punteggio con badge d'impatto numerico (es. `-2 pt`, `-20 pt`) ed elenco dei nodi o client coinvolti.
  * **Raccomandazioni Intelligenti Contestuali:** Consigli pratici personalizzati generati dinamicamente per ottimizzare la copertura e le prestazioni della rete.
  * **Nuovo Endpoint REST:** Esposto `GET /api/network/health-breakdown` e arricchita la risposta cache zero-latency `GET /api/network/overview` con il payload `health_details`.
  * **Localizzazione Bilingue Completa (i18n):** Supporto bilingue integrato (IT/EN) nativo per tutti i 4 pilastri, penalità calcolate e raccomandazioni intelligenti con cambio lingua istantaneo.

### 🎨 Windows 11 Fluent Design & Dual Theme Engine (Dark & Light Mode)
* **🎨 Restyling Completo Windows 11 Fluent Design:**
  * Implementato il design system di Windows 11 con Segoe UI Variable font stack, Mica/Acrylic material effects, bordi sottili multistrato (`rgba(0,0,0,0.08)` / `rgba(255,255,255,0.08)`) e ombre morbide stratificate.
  * Palette cromatica calibrata per la massima leggibilità e contrasto in entrambe le modalità:
    * **Tema Chiaro (Light Mode):** Sfondo canvas `#f3f3f3`, pannelli in vetro acrilico bianco opaco (`rgba(255, 255, 255, 0.82)`), testi ad alto contrasto (`#1c1c1c`) e accento blu Fluent `#0067c0`.
    * **Tema Scuro (Dark Mode):** Sfondo canvas `#202020`, card `#2b2b2b`, testi `#ffffff` e accento azzurro Fluent `#60cdff`.
* **☀️ Selettore a 3 Stati & Zero FOUC:**
  * Toggle ergonomico posizionato nell'header con 3 modalità: ☀️ Chiaro, 🌙 Scuro, 💻 Sistema (Auto).
  * Script headless inline anti-flicker e sincronizzazione istantanea in `localStorage` e con le preferenze del sistema operativo (`prefers-color-scheme`).
  * Palette adattiva dinamica per tutti i grafici Chart.js (WAN, Top Hogs, Speedtest, Segnale RSSI) con aggiornamento in tempo reale senza ricaricare la pagina.

### 🛡️ Multi-Engine DNS Synchronizer Suite (AdGuard, Pi-hole & Technitium)
* **🛡️ Sincronizzazione Multi-Engine e Multi-Istanza Simultanea:**
  * Architettura modulare unificata in `DNSManager` (`app/services/dns_manager.py`) capace di gestire $N$ istanze contemporanee eterogenee (es. **2 istanze AdGuard Home + 1 Pi-hole** o Technitium).
  * **Supporto Pi-hole (v5 & v6 REST API):** Sincronizzazione automatica dei record DNS locali (`/api/config/dns/hosts` e `/admin/api.php?customdns`) con associazione istantanea IP-hostname.
  * **Supporto Technitium DNS Server:** Allineamento record diretti A/AAAA nella zona locale e generazione automatica dei record PTR nelle zone inverse `in-addr.arpa` per Reverse DNS lookup.
  * **Test Connettività & Sincronizzazione Flessibile:** Pulsanti per il test della singola istanza o di tutte le istanze simultaneamente, con sincronizzazione massiva globale o mirata.
  * **Isolamento Completo Demo Mode:** Esecuzione completamente sicura e simulata in Demo Mode con zero chiamate di rete esterne.
  * **Piena Retrocompatibilità:** Preservazione trasparente di tutti gli endpoint preesistenti `/api/automations/adguard*` e delle strutture dati.

### 🔄 1-Click Docker Auto-Update & Version Checker
* **🔄 Motore di Auto-Update Docker in-App:**
  * Controllo automatico periodico e manuale di nuove release su Docker Hub (`/v2/repositories/enricoflammini/eero-dashboard/tags`) e GitHub Releases (`/releases/latest`).
  * Badge animato di notifica nell'header per aggiornamenti disponibili.
  * Modale interattivo con visualizzazione changelog e supporto a 3 modalità di installazione:
    1. **Docker Socket (`/var/run/docker.sock`)**: Pull dell'immagine `latest` e ricreazione del container automatica in 1 clic.
    2. **Watchtower Webhook**: Invio del trigger di aggiornamento all'istanza Watchtower configurata.
    3. **Modalità Assistita / CLI**: Visualizzazione e copia a un clic del comando `docker compose pull && docker compose up -d`.
  * Overlay con barra di avanzamento del download e polling di riconnessione automatica (`/api/health`) al riavvio del container.

### 📱 QR Code Wi-Fi Ospiti Dual-Theme & UI Contrast Refinements
* **📱 QR Code Wi-Fi Dinamico Dual-Theme:**
  * Supporto per rendering dinamico con sfondo bianco puro `(255, 255, 255)` e moduli blu Windows 11 Fluent `(0, 103, 192)` in Light Mode, per una scansione nitida e istantanea con qualsiasi fotocamera smartphone.
  * Mantenuto lo sfondo scuro ardesia `(15, 23, 42)` con moduli azzurro cielo `(56, 189, 248)` in Dark Mode.
  * Switch automatico reattivo (Alpine.js) ad ogni variazione del selettore del tema (Chiaro / Scuro / Sistema).
  * Contenitore visivo del QR in `index.html` allineato con sfondo bianco e bordi coordinati senza riquadri grigi residui.
* **🎨 Ottimizzazione Contrasto e Leggibilità Light Mode:**
  * Calibrazione ad alto contrasto di tutti i badge della tabella Dispositivi:
    * **Profilo Utente:** `text-sky-950` su `bg-sky-100` con bordo `border-sky-400`.
    * **STATICO:** `text-emerald-950` su `bg-emerald-100` con bordo `border-emerald-400` e indicatore verde scuro.
    * **DHCP:** `text-slate-900` su `bg-slate-200` con bordo `border-slate-400`.
    * **Bande Wi-Fi:** Badge ad alto contrasto per 5 GHz (`indigo-950`/`indigo-100`), 2.4 GHz (`amber-950`/`amber-100`), 6 GHz (`cyan-950`/`cyan-100`) ed Ethernet (`emerald-950`/`emerald-100`).
    * **Stato Online/Offline:** Verde e grigio ad alta visibilità.
  * Riquadro informativo di conferma prenotazione IP nel modale del Dispositivo ottimizzato con `bg-emerald-100` e testo in grassetto `text-emerald-950`.
  * Header superiore, badge versione e modale About affinati con contrasto ottimale.
* **🛠️ Ripristino Griglia Automazioni & Pulizia Toolbar DNS:**
  * Risolto il layout della pagina *Controlli & QR Ospiti*, ripristinando la corretta griglia responsive a due colonne affiancate.
  * Rimozione di icone duplicate ed emoji statiche dai pulsanti Multi-Engine DNS (`Aggiungi Istanza DNS`, `Testa Tutti`, `Sincronizza Tutti`) e dai pulsanti delle singole istanze (`Test`, `Sync`).
  * Rimosso il pulsante duplicato di aggiunta istanza nel contenitore vuoto.

### 📐 Navigazione a Barra Laterale Collassabile (Sidebar UX) & Controlli Rapidi
* **📐 Menu Laterale Verticale Collassabile (Windows 11 Fluent Design):**
  * Riorganizzazione dell'architettura di navigazione dell'applicazione con passaggio dalla barra a schede orizzontale superiore ad una barra laterale verticale a scomparsa posizionata sulla sinistra (`#sidebarNav`).
  * Supporto a due modalità operative: espanso (`256px` / `w-64`) con etichette descrittive complete ed etichette tasti, e compresso/collassato (`68px` / `w-[68px]`) in modalità compatta ad icone con tooltip nativi informativi al passaggio del mouse (`title`).
  * Layout del contenuto principale dinamico e responsive con transizioni animate fluide (`transition-all duration-300`) che adatta il margine sinistro in base allo stato del menu (`ml-64` espanso, `ml-[68px]` compresso, `ml-0` su dispositivi mobili).
  * Memorizzazione automatica e trasparente dello stato di apertura o chiusura in `localStorage` (`eero_sidebar_collapsed`), preservando l'assetto desiderato dell'utente tra ricaricamenti della pagina e sessioni successive.
* **🎯 Centratura Geometrica delle Icone & Doppio Toggle:**
  * Centratura rigorosa orizzontale e verticale di tutti i pulsanti e delle rispettive icone SVG in modalità collassata (`44x44px` / `w-11 h-11 justify-center mx-auto`), risolvendo ogni disallineamento visivo.
  * Posizionamento intelligente del badge numerico dei dispositivi connessi: in modalità collassata si ancora come micro-pillola ad alto contrasto nell'angolo in alto a destra dell'icona (`top-1 right-1`).
  * Pulsante dedicato per l'espansione e compressione nel footer della barra (`#btnToggleSidebarNav`) con freccia dinamica (`<<` / `>>`) ed etichetta testuale contestuale.
  * Integrazione e sincronizzazione reattiva con il pulsante hamburger (`#btnToggleSidebarNavHeader`) posizionato nell'header superiore dell'interfaccia.
* **🎮 Riposizionamento Controlli Rapidi & Indicatore Visivo Demo Mode ad Alta Visibilità:**
  * Spostamento delle scorciatoie operative rapide **Gaming Focus Mode** (`#btnGamingMode`) e **Demo Mode** (`#btnDemoMode`) nella sezione inferiore della sidebar (`#sidebarControls`), rendendole sempre accessibili indipendentemente dalla pagina visualizzata.
  * Nuova identità cromatica ad alto contrasto per lo stato della **Modalità Demo**:
    * **Demo Attiva:** Il pulsante assume una colorazione verde smeraldo brillante (`bg-emerald-500/20 text-emerald-300 border-emerald-500/40`), animazione a punto pulsante luminoso (`animate-ping`) e dicitura esplicita *"DEMO ATTIVA"*, eliminando ogni dubbio sullo stato di simulazione.
    * **Rete Live (Disattivata):** Stile neutro e discreto (`bg-slate-800/40 text-slate-400 border-slate-700/40`) con etichetta *"LIVE / NORMALE"*.
  * Sincronizzazione dinamica con la pillola di stato interattiva nell'header (`#headerDemoPill`) che visualizza *"✨ DEMO"* in verde smeraldo con indicatore cliccabile per tornare istantaneamente alla rete live.

---

## [1.03.03] - 2026-08-31

### 🌐 Fix Risoluzione Primary Gateway Mesh in Bridge & Routed Mode (#19)
* **🌐 Risoluzione Accurata del Nodo Gateway Principale (Issue #19):**
  * Risolto il bug di casting booleano indiscriminato in cui i campi stringa URL/ID (es. `"/2.2/eeros/104"`) restituiti dall'API eero come puntatore al nodo root venivano valutati come `True` per tutti i beacon/nodi foglia della rete, forzando tutti i nodi su `Gateway (WAN)` ed eleggendo erroneamente il primo nodo alfabetico (es. *Bedroom* al posto di *Wiring Closet*).
  * Introdotto il metodo `_is_gateway_node` in `eero_client.py` per confrontare le chiavi URL, ID, serial e IP locali con il puntatore gateway effettivo, supportando in modo trasparente reti in **Bridge Mode** (con router/DHCP esterno come Peplink, pfSense o modem operatore) e reti standard in **Routed Mode**.
  * Implementato algoritmo di riconciliazione univoca in `get_eeros` per garantire l'elezione di un singolo Primary Gateway certificato anche in caso di ambiguità nei payload cloud.

### 🛡️ Preservazione Regole AdGuard Home & Distinzione Tag Desktop/Laptop (#21)
* **🛡️ Preservazione Integrale Regole e Filtri Client su AdGuard Home (Issue #21):**
  * Risolto il bug di sincronizzazione per cui le chiamate `POST /control/clients/update` verso AdGuard Home azzeravano i parametri custom impostati dall'utente.
  * Implementato il metodo `_merge_adguard_client_data` per ereditare e mantenere al 100% tutte le regole attive: server DNS personalizzati (`upstreams`), servizi bloccati (`blocked_services`), pianificazioni (`blocked_services_schedule`), `parental_enabled`, `safebrowsing_enabled`, `safesearch_enabled`, `use_global_settings`, filtri querylog e tag personalizzati.
  * Unito l'elenco degli identificatori (`ids`) preservando eventuali IP, alias o MAC aggiunti manualmente in AdGuard senza sovrascriverli.
* **🖥️ Distinzione Accurata Tag Desktop / PC vs Laptop (`device_pc` / `device_laptop`):**
  * Perfezionato `map_eero_device_type` e `get_adguard_tags` per distinguere i PC fissi/workstation/tower (assegnando icona `pc` e tag `device_pc`) dai portatili (assegnando icona `laptop` e tag `device_laptop`).

---

## [1.03.02] - 2026-08-30

### ⚡ Fix Formattazione Velocità Backhaul & Rilevamento Frequenze Wi-Fi 6 GHz (#14)
* **⚡ Fix Formattazione Velocità Backhaul 2.5 Gbps:**
  * Risolto il bug di parsing stringa in frontend (`formatBackhaul`) in cui il controllo generico `.includes('5 Gbps')` intercettava la parte terminale di `2.5 Gbps` restituendo erroneamente `Ethernet (5.0 Gbps)`. Sostituito con regex strict con boundary di parola (`/\b2\.5\s*Gbps\b/i`).
* **📶 Supporto e Rilevamento Dinamico Frequenze Wi-Fi 6E & Wi-Fi 7 a 6 GHz:**
  * Esteso il parser `_normalize_device` per interpretare i valori di frequenza numerica espressi in MHz (`5900 MHz - 7200 MHz`), mappando correttamente i dispositivi Wi-Fi 6E/7 (es. iPhone 17 a 6295 MHz e PC Wi-Fi 7 EHT su canale 69 con ampiezza 320 MHz) su **`6 GHz`** / **`6GHz`**.
  * Aggiornato il frontend con classi CSS esclusive e indipendenti (`bg-sky-500/20 text-sky-400`) per evidenziare i dispositivi a 6 GHz ed evitare sovrapposizioni visive con la banda a 5 GHz.
* **🔄 Cache-Busting Automatico Asset Statici (#17):**
  * Aggiunto parametro di versione `?v={{ app_version }}` agli asset CSS e JS in `index.html` per garantire l'aggiornamento automatico della cache del browser ad ogni rilascio.

---

## [1.03.01] - 2026-08-29

### ⚡ Fix Negoziazione Porte Ethernet Nodi Mesh & Telemetria Dispositivi (#14)
* **⚡ Priorità Porta WAN/Upstream su Nodi Mesh Multi-Porta (Issue #14):**
  * Risolto il caso di nodi con più porte attive (es. Bedroom con uplink 2.5 Gbps verso Living Room e porta LAN 1 Gbps): il sistema ora identifica e prioritizza la porta WAN (`isWanPort`, `is_wan_port` o con `neighbour`) rispetto alle porte LAN client locali.
  * Risolto il bug di parsing in cui stringhe di frequenza Wi-Fi (es. `"5GHz"`) venivano scambiate per link Ethernet a 5.0 Gbps (5000 Mbps).
* **🖥️ Parsing Velocità Ethernet Dispositivi Client (`connectivity.ethernet_status`):**
  * Introdotta l'estrazione e decodifica dei codici di velocità `speed` (es. `P2500` ➔ 2.5 Gbps, `P1000` ➔ 1.0 Gbps) direttamente dall'oggetto `connectivity.ethernet_status` dei dispositivi client, consentendo alla UI di mostrare correttamente `2.5 Gbps • Ethernet`.
* **📶 Telemetria RSSI dBm su Nodi Mesh Wireless:**
  * Supportata l'estrazione di valori di segnale anche quando strutturati come dizionari (`signal.rx_rssi`, `signal_dbm`, `mesh_quality`), garantendo la corretta visualizzazione del badge (es. `Wireless Mesh (5 GHz / -58 dBm)`).

### 🏷️ Mapping Automatico Categorie Dispositivi, Tag AdGuard Home & Metadati (#13)
* **🏷️ Categorizzazione Nativa eero Intelligente (Issue #13):**
  * Implementata la funzione `map_eero_device_type` per interpretare automaticamente il campo nativo `device_type` del cloud eero (`laptop`, `phone`, `tv`, `gaming_console`, `camera`, `nas`, `smart_plug`, `printer`, `speaker`) assegnando categoria e icona corrette senza forzare tutto su `"Altro"`.
  * Gerarchia di fallback corretta: Priorità alle personalizzazioni utente salvate nel DB locale SQLite > Categoria/Icona nativa eero > Fallback `"Altro"`.
* **🛡️ Mappatura Tag Ufficiali AdGuard Home:**
  * Integrata la conversione delle categorie e icone nei tag client standard di AdGuard Home (`device_laptop`, `device_pc`, `device_phone`, `device_tablet`, `device_tv`, `device_gameconsole`, `device_nas`, `device_other`) nell'endpoint di esportazione `/api/devices/export/adguard` e nel motore di sincronizzazione automatica.
* **🔧 Risoluzione Robusta Salvataggio Metadati & JSON Error Handling:**
  * Aggiornati gli endpoint `/api/devices/{device_id_or_mac}/metadata` per consentire la ricerca per MAC address, ID eero univoco, URL o indirizzo IP.
  * Inserito controllo preventivo `res.ok` e safe JSON parsing in `app.js` per eliminare l'errore `json parse unexpected character line 1 column 1` in caso di risposte HTTP non riuscite.

### 🛡️ Supporto a Istanze Multiple AdGuard Home & Cache-Busting Asset (#17)
* **🛡️ Sincronizzazione DNS Multi-Server (Issue #17):**
  * Introdotto il supporto per la configurazione e sincronizzazione verso **molteplici istanze target AdGuard Home** (es. DNS Primario, Secondario o failover).
  * Nuova interfaccia grafica nella card AdGuard con gestione dinamica delle istanze (aggiunta `+`, rimozione, toggle abilitazione individuale, stato e ora dell'ultimo sync per ciascuna istanza).
  * Endpoint di test e sync aggiornati per verificare e riconciliare tutti i server contemporaneamente in modo parallelo/sequenziale.
* **🔄 Cache-Busting Automatico & Nota Aggiornamento Browser (Issue #17):**
  * Aggiunto parametro di versione `?v={{ app_version }}` ai link degli asset CSS e JavaScript in `index.html` per forzare l'aggiornamento automatico della cache del browser ad ogni rilascio.
  * Documentato nel file `README.md` (sia in inglese che in italiano) il comportamento della cache del browser e le istruzioni per l'hard reload (`Ctrl + F5` / `Cmd + Shift + R`) all'aggiornamento del container.

### 👥 Supporto Utenti Amministratori Invitati e Reti Condivise (Amazon Workaround)
* **🔑 Risoluzione Flessibile Topologia per Account Multi-Rete e Admin Invitati:**
  * Potenziato il metodo `fetch_account_info` in `eero_client.py` per identificare e mappare le reti mesh non solo da `account.networks`, ma anche dalle strutture `shared_networks`, `guest_networks`, `admin_networks` e tramite fallback automatico sull'endpoint `/2.2/networks`.
  * Garantito il pieno supporto agli utenti con account proprietario Amazon SSO che invitano un account amministratore secondario dall'app mobile eero per accedere alla Dashboard con 2FA OTP.

---

## [1.03.00] - 2026-08-28

### 📦 Docker Hub Multi-Arch, Sincronizzazione AdGuard Home & Ottimizzazioni Mesh (#12)
* **📡 Risoluzione Universale Nodi e Client Mesh (Issue #12):**
  * Introdotto motore di indicizzazione multi-chiave in `poller.py` e `eero_client.py` (`id` numerico, `serial`, `url`, `location`/nome, `ip`) per garantire il matching affidabile dei client connessi su tutte le generazioni eero (eero Pro 7, Pro 6E, eero 6+, Max 7) e versioni eeroOS 7.x.
  * Risolto il bug per cui i dispositivi su nodi beacon potevano risultare tutti associati al Gateway in presenza di payload cloud privi del campo `location`.
* **✨ Switch Istantaneo Modalità Demo / Rete Live (senza perdita di Token):**
  * Aggiunto pulsante interattivo nella barra superiore per passare istantaneamente alla **Modalità Demo** a scopo di test/anteprima e ritornare alla **Rete Live** preservando sempre il token di sessione autenticato senza dover reinserire l'OTP.
* **🛡️ Isolamento e Dati Fittizi per AdGuard e Telegram in Ambiente Demo:**
  * Configurate credenziali e dati fittizi completi (URL `http://192.168.1.50:80`, utente `demo_admin`, token Telegram e webhook demo) per l'ambiente Demo.
  * Inibito l'invio di chiamate di rete reali e notifiche verso server AdGuard o canali Telegram quando la modalità Demo è attiva, prevenendo la trasmissione accidentale di dati simulati.
* **🌡️ Armonizzazione Stato Termico Nodi:**
  * Ottimizzato il rendering dello stato termico e operativo dei nodi mesh, riflettendo accuratamente lo stato di salute reale fornito dalle API ufficiali eero (`thermal_status`: Normale / Nominale).
* **⚡ Velocità Negoziata Ethernet Dispositivi & Backhaul Mesh:**
  * Rimosso il testo fisso `'GbE 1.0 Gbps'`. Ora il sistema rileva e mostra dinamicamente la reale velocità di link per apparati cablati a **10 Gbps**, **5.0 Gbps**, **2.5 Gbps**, **1.0 Gbps** e **100 Mbps**.
  * Ispezione automatica delle porte ethernet fisiche (`ports`/`ethernet_ports`) dei nodi eero per rilevare e mostrare la velocità di backhaul cablato.
* **👤 Sincronizzazione Profilo Famiglia / Utente Cloud eero:**
  * Visualizzazione e filtro in tempo reale dell'assegnazione profilo utente eero sia nella tabella principale che nel modale dettaglio client.
* **📶 Telemetria Segnale RSSI (dBm) & PHY Link Rate nel Modale:**
  * Integrata la visualizzazione avanzata della qualità del segnale in dBm e della velocità di modulazione PHY nel riquadro di connessione del modale.
* **🌍 Rimozione Residui di Testo e Localizzazione Completa:**
  * Localizzati integralmente in inglese e italiano tutti i messaggi di verifica conflitti IP statici, avvisi e notifiche Toast.
* **Distribuzione Ufficiale Docker Hub Multi-Arch:**
  * Configurato workflow GitHub Actions per la compilazione e il push automatico su Docker Hub (`enricoflammini/eero-dashboard`).
  * Supporto nativo alle architetture `linux/amd64` (Server x86, PC, VM) e `linux/arm64` (Raspberry Pi 4/5, NAS Synology/QNAP/TrueNAS, Apple Silicon).
  * Avvio immediato a riga di comando senza compilazione locale tramite `docker run` o `docker compose pull`.
* **Integrazione Nativa AdGuard Home in-App:**
  * Nuova scheda visuale dedicata nel tab **Automazioni & Controlli** per configurare la connessione verso AdGuard Home (URL, Username, Password).
  * Normalizzazione automatica degli URL locali (pulizia frammenti `#`, supporto HTTP e fallback SSL/TLS per certificati self-signed).
  * Pulsante **"Test Connessione"** con riscontro immediato via Toast e verifica delle credenziali.
  * Pulsante **"Sincronizza Ora Tutti i Client"** con matching intelligente per nome, MAC e IP (`/control/clients/add` e `/control/clients/update`).
  * Toggle **"Abilita sincronizzazione automatica continua"** per sincronizzare silenziosamente in background all'accesso di nuovi dispositivi e su base periodica.
* **🔒 Pulsante Disconnessione con Modale di Sicurezza:**
  * Ripristinato il pulsante di logout nella barra superiore accanto alla guida rapida.
  * Introdotto un modale di conferma Glassmorphism con avviso esplicito sulla necessità di richiedere un nuovo codice 2FA OTP al successivo accesso.
* **📊 Fix & Arricchimento Daily Digest Telegram:**
  * Risolto l'errore di generazione del report giornaliero delle 21:00 (e manuale da interfaccia) causato da riferimenti a tabelle storiche obsolete.
  * Il report inviato su Telegram e via Webhook include ora dati reali certificati: Health Score, ISP, nodi mesh online, client attivi totali, suddivisione dettagliata per frequenza (6GHz, 5GHz, 2.4GHz, Cablati), Speed Test Gateway e Latenza Ping.
  * Introdotto un toggle esplicito *"Abilita invio automatico programmato (ore 21:00)"* per consentire all'utente di disattivare la schedulazione del digest mantenendo disponibile l'invio istantaneo on-demand.
* **🎛️ Riorganizzazione Scheda Automazioni & Toggle Notifiche Telegram:**
  * Layout del tab **Controlli & QR Ospiti** riorganizzato a matrice 2x2: *Guest Wi-Fi* (alto-sx), *Integrazione AdGuard Home* (alto-dx), *Notifiche Telegram & Webhook* (basso-sx) e *Report Digest Giornaliero* (basso-dx).
  * Introdotto un toggle esplicito *"Abilita invio notifiche su Telegram"* per attivare/disattivare rapidamente gli avvisi automatici senza cancellare token o chat ID salvati.
* **🛡️ Registro Persistente Dispositivi Noti (Zero Notifiche Duplicate al Riavvio):**
  * Creata la tabella SQLite `known_devices` per memorizzare in modo permanente gli indirizzi MAC e lo stato di notifica dei client di rete.
  * Al riavvio o all'aggiornamento del server/container, il poller carica l'elenco completo dal database, evitando l'invio ripetuto di notifiche Telegram per apparati già noti.
* **📖 Rendering Ottimizzato del Manuale Utente & Changelog In-App Bilingue:**
  * Riscritto il parser Markdown interno (`renderSimpleMarkdown`) con supporto completo a liste numerate ordinate (`<ol>`), sottoelenchi puntati indentati (`<ul>`), collegamenti ipertestuali e formattazione dei paragrafi.
  * Il visualizzatore del Changelog interno all'app è ora bilingue (Italiano e Inglese) e presenta un sommario essenziale dei soli titoli principali delle release, con link diretto per consultare il registro completo su GitHub.
* **❤️ Modale About, Dedica & Informazioni Open Source:**
  * Aggiunto pulsante dedicato *"About"* nella barra superiore accanto al badge di versione.
  * Include dedica alla community homelab & self-hosted (*Crafted with ❤️ by Enrico Flammini*), collegamenti rapidi a repository GitHub (codice e issues), licenza MIT, immagine Docker Hub e sezione Fun Notes.
* **🔀 Ordinamento Dispositivi & Barra dei Titoli Bloccata (Sticky Header):**
  * Introdotta la possibilità di ordinare la tabella dei dispositivi cliccando direttamente su ciascuna intestazione di colonna (Dispositivo/Host, Indirizzo IP numerico IPv4, Profilo, Nodo Mesh, Banda, Segnale RSSI e Stato).
  * La barra dei titoli della tabella rimane ora bloccata in alto (`sticky`) durante lo scorrimento, garantendo visibilità e orientamento costante anche con centinaia di client connessi.
* **⚙️ Normalizzazione Dinamica Dispositivi & Gestione Flessibile Nodi/Sensori:**
  * Risolto il bug di parsing dei dispositivi che poteva impedire la visualizzazione dei client connessi con determinati payload eero Cloud.
  * Reso pienamente dinamico il rendering dei client e dei conteggi (1, 2, N client o stato vuoto dedicato) con fallback automatico tra endpoint `/devices` e dettagli di rete.
  * I campi e i sensori hardware (es. backhaul su gateway standalone, temperature o firmware) vengono ora mostrati solo se effettivamente disponibili sulla versione hardware in uso.
  * Revisionate e completate al 100% tutte le etichette, placeholder e notifiche Toast in lingua inglese e italiana.
* **Esportazione DNS & Webhooks:**
  * Endpoint `GET /api/devices/export/hosts` (standard `/etc/hosts` / `dnsmasq`) e `GET /api/devices/export/adguard` (JSON provisioning).
  * Script standalone CLI [`scripts/adguard_sync.py`](scripts/adguard_sync.py).
  * Specifiche formali e schemi JSON dei payload Webhook nel `README.md`.

---

## [1.02.00] - 2026-08-26

### 📡 Telemetria Frequenze Wi-Fi (2.4/5/6GHz) & Integrazione Utenti Cloud eero
* **Badge Frequenze di Banda & Canale Wi-Fi:** Visualizzazione esplicita della frequenza per ciascun dispositivo nella tabella principale (**6 GHz**, **5 GHz**, **2.4 GHz**, **Cablato Ethernet**) con badge colorati distintivi (Sky Blue `6 GHz`, Indigo `5 GHz`, Amber `2.4 GHz`, Emerald `Ethernet`) ed etichetta canale wireless (`CH 11`, `CH 36`, ecc.).
* **Integrazione Utente / Profilo Cloud eero nei Dispositivi:** Ciascun client mostra la colonna *Profilo / Utente* con badge `👤 [Nome Profilo]`, sincronizzata in tempo reale con i profili configurati nell'App eero ufficiale.
* **Filtri Multi-Criterio Avanzati:**
  * Filtro rapido a tendina per frequenza di banda (*Tutte le Frequenze, 6 GHz, 5 GHz, 2.4 GHz, Cablato*).
  * Filtro per profilo utente (*Tutti i Profili / Non Assegnati / Profilo Specifico*).
  * Filtro per nodo mesh di attestazione (*Gateway / Beacon*).
  * Filtro per tipo di indirizzo IP (*Tutti gli Assegnamenti / Solo IP Statici / Solo IP DHCP*).
* **Ottimizzazione Modale Dettaglio Dispositivo:** Interfaccia snella e focalizzata sulla modifica di Nome Personalizzato, Categoria, Note locali, Assegnazione IP Statico permanente e Regole di Port Forwarding.

---

## [1.01.00] - 2026-08-26

### 🌍 Supporto Multilingua (i18n) & Rilascio Open Source
* **Supporto Internazionale Completo (Italiano & Inglese):** Aggiunta l'architettura di localizzazione dinamica con dizionari JSON dedicati (`it.json` e `en.json`) e helper reattivo `t(key)`.
* **Selettore Lingua nell'Header:** Aggiunto il menu a tendina 🇮🇹 IT / 🇬🇧 EN nella barra superiore per cambiare istantaneamente la lingua dell'intera dashboard senza ricaricare la pagina.
* **Persistenza & Rilevamento Automatico:** Il sistema rileva automaticamente la lingua del browser dell'utente e memorizza la preferenza selezionata in `localStorage`.
* **Standard Open Source GitHub:** Aggiunto file `LICENSE` (licenza MIT), rafforzato `.gitignore` per prevenire il leak accidentale di credenziali o database e documentazione pronta per la community.

---

## [1.00.08] - 2026-08-26

### ⚡ Sincronizzazione Totale Speed Test & Analisi Prestazioni
* **Congruenza Matematica Assoluta:** Risolto il disallineamento tra il valore istantaneo dello speedtest del Gateway (970 Mbps) e la serie storica del database.
* **Sincronizzazione Automatica Gateway eero:** Il poller registra in modo continuo nel database SQLite ogni nuova misurazione reale completata dal Gateway eero, alimentando correttamente il grafico e le statistiche aggregate.
* **Unificazione Single Source of Truth:** L'ultimo punto del grafico, le schede di riepilogo in cima alla pagina Speed Test, la card di anteprima della Dashboard e le statistiche aggregate (Medie, Picchi Massimi, Latenza) attingono ora alla medesima sorgente dati coerente.
* **Esecuzione Test Ottimizzata:** Il trigger manuale dello speed test attende fino a completamento reale della misura hardware da parte del router eero prima di salvare e aggiornare l'interfaccia.

---

## [1.00.07] - 2026-08-26

### 🏷️ Indicatori Visivi Tipo IP nella Tabella Dispositivi
* **Badge Distintivo STATICO vs DHCP:** Ciascun dispositivo nella tabella principale mostra ora chiaramente lo stato dell'indirizzo IP con un badge dedicato:
  * 🟢 **`STATICO`** (Verde Smeraldo) se il dispositivo ha una prenotazione DHCP attiva su Cloud eero o un IP statico configurato.
  * ⚪ **`DHCP`** (Grigio Slate) se il dispositivo ottiene un indirizzo IP in assegnazione dinamica.
* **Filtro Rapido per Tipo di Assegnamento:** Aggiunto un menu a tendina nella barra filtri per isolare al volo *Solo IP Statici* o *Solo DHCP Dinamici*.
* **Sincronizzazione Poller delle Prenotazioni:** Il poller di background interroga le prenotazioni Cloud eero e propaga lo stato statico in tempo reale su tutta la dashboard.

---

## [1.00.06] - 2026-08-26

### 🔄 Assegnazione IP Corrente & Riassegnazione Intelligente
* **Assegnazione IP Corrente del Dispositivo:** Permette di confermare e rendere permanente tramite prenotazione DHCP l'indirizzo IP che il dispositivo sta già utilizzando (tramite lease dinamico).
* **Riassegnazione Automatica da Altre Schede di Rete / Vecchi Host:** Se un IP apparteneva precedentemente a un'altra scheda di rete (es. Wi-Fi vs Ethernet dello stesso PC) o a un vecchio apparato, la dashboard non blocca più l'operazione ma offre il pulsante **`Riassegna e Riserva`**, rimuovendo automaticamente la vecchia prenotazione obsoleta dal Cloud eero prima di registrare la nuova.
* **Alert Contestuali Informativi:** Gli avvisi di occupazione IP per dispositivi client diventano avvisi informativi (badge ambra) che informano sul trasferimento senza impedire l'azione all'amministratore di rete.

---

## [1.00.05] - 2026-08-26

### 🌐 Gestione Nativa IP Statici (DHCP) & Port Forwarding
* **Prenotazioni DHCP Sincronizzate con Cloud eero:** Aggiunta la gestione autentica delle prenotazioni IP statico con creazione (`POST /reservations`) ed eliminazione (`DELETE /reservations/{id}`) in tempo reale tramite Cloud eero.
* **Rilevamento Conflitti IP in Tempo Reale:** L'interfaccia analizza istantaneamente l'IP digitato confrontandolo con il Gateway, i nodi mesh, le altre prenotazioni attive e tutti i dispositivi connessi, impedendo conflitti o collisioni di rete.
* **Gestione Port Forwarding Integrata per Dispositivo:** Tabella interattiva delle porte aperte per ciascun host (Porta WAN, Porta LAN, Protocollo TCP/UDP/Both, Descrizione) con aggiunta e cancellazione con un clic.
* **Nuova Interfaccia Modale a Schede (Tabs):** Organizzazione in 3 sezioni chiare: `Dati & Categoria`, `IP Statico (DHCP)` e `Port Forwarding`.

---

## [1.00.04] - 2026-08-26

### 🛠️ Gestione Dispositivi & Metadati Locali
* **Fix Categoria e Preferiti:** Risolto il disallineamento maiuscole/minuscole sugli indirizzi MAC che impediva la persistenza e il ricaricamento di Categoria, Preferiti, Note e Flag di Gaming Mode in SQLite.
* **Badge Preferiti ⭐ & Filtro Dedicato:** I dispositivi contrassegnati come preferiti mostrano una stella ⭐ accanto al nome e possono essere filtrati al volo dal selettore di categoria (*Solo Preferiti*).
* **Semplificazione Modale Dispositivo:** Rimossa la configurazione confusa della prenotazione IP statico dal popup; introdotto un box informativo chiaro con **IP Attuale** e **Nodo Mesh Collegato**.
* **Rimozione Pulsanti LED Globali:** Eliminati i pulsanti *"Spegni Tutti i LED"* e *"Accendi Tutti i LED"* dalla testata dei Nodi Mesh in linea con i vincoli firmware eero v7.x.
* **Pulizia Completa Database Banda:** Rimosse le tabelle obsolete `wan_metrics` e `device_metrics` e tutti i cicli di scrittura continui di throughput su SQLite.

---

## [1.00.03] - 2026-08-26

### 🏷️ Raffinamento Interfaccia & Nodi Mesh
* **Etichetta "Stato" sulle schede dei Nodi:** Sostituita la precedente dicitura con un'etichetta univoca e pulita **`Stato: Online • Ottimale`**.
* **Rimozione Controlli LED non supportati da Cloud:** Rimosso il pulsante toggle LED dalle schede dei nodi e lo scheduler Notte LED. I nodi eero (in particolare con firmware v7.x) riservano il controllo fisico dei LED all'app mobile ufficiale / BLE; la dashboard evita comandi che verrebbero sovrascritti dal cloud.
* **Pulsante Riavvio Nodi Dedicato:** Mantenuto il comando nativo e verificato di riavvio individuale per ciascun nodo mesh.

---

## [1.00.02] - 2026-08-26

### 🧹 Semplificazione & Allineamento Diretto API eero
* **Rimozione Scheda Storico Banda & WAN:** Eliminata la sezione e i grafici storici non supportati in modo nativo continuo dall'API base eero.
* **Rimozione Contatore WAN nell'Header:** Eliminato il tachimetro di throughput al centro dell'header per mostrare solo informazioni certe e certificate.
* **Rimozione Velocità Live nella Pagina Dispositivi:** Eliminata la colonna di velocità istantanea, sostituita con i dati fisici autentici delle API eero: **Banda & Canale Wi-Fi**, **Segnale RSSI (dBm)** e **Link Speed PHY (es. 780 / 866.7 Mbps)**.
* **Integrità Assoluta:** L'applicazione visualizza esclusivamente ciò che viene inviato senza intermediari dall'infrastruttura eero.

---

## [1.00.01] - 2026-08-26

### 🛡️ Approccio Rigoroso a Dati Reali (No Simulation)
* **Rimozione stime sintetiche di throughput:** Eliminata qualsiasi logica di generazione fittizia o casuale del throughput istantaneo (`download_rate_mbps` / `upload_rate_mbps`) per i dispositivi live in `eero_client.py`.
* **Eliminazione moltiplicazione temporale artificiale:** Rimosso il calcolo stimato su 24h in `metrics.py` basato su velocità fittizie (`avg_rate * 24h * 0.15`). La classifica dei consumi (*Bandwidth Hogs*) mostra unicamente i byte effettivi misurati.
* **Integrità metrica:** I dispositivi Wi-Fi o IoT a riposo che non scambiano traffico o per cui l'API standard non espone contatori riportano fedelmente `0.0 Mbps` e `0 GB`, senza alcuna alterazione o gonfiamento sintetico.

### 🐛 Bug Fixes
* **Risolto falso positivo consumo robot Higgins:** Corretta la lista delle parole chiave in `eero_client.py` e `metrics.py` in cui il dispositivo `"higgins"` (robot lavapavimenti) era erroneamente classificato tra i client ad alto consumo multimediale/streaming.
* **Correzione calcolo Delta 24h in SQLite:** Risolto un bug in `db.py` in cui, in caso di delta nullo (`MAX - MIN = 0`), veniva mostrato erroneamente il contatore cumulativo a vita (`MAX(rx_bytes)`), facendo apparire il traffico storico dell'intero ciclo vitale del dispositivo come se fosse avvenuto nelle ultime 24 ore.
* **Rimozione baseline sintetica WAN:** Eliminata la generazione di campioni fittizi nei grafici WAN in caso di database appena avviato o con pochi campioni.

### 🎨 Interfaccia Utente & Nuove Funzionalità
* **Aggiornamento versione visiva:** La versione dell'applicazione è stata aggiornata a **v1.00.01** sia nell'header che nel footer.
* **Visualizzatore Changelog interattivo:** Cliccando sul badge della versione (`v1.00.01`) o sul link nel footer si apre direttamente un popup modale con la cronologia dettagliata delle modifiche.
* **Gestione elegante degli stati vuoti:** Aggiunto messaggio descrittivo pulito nella tabella e nei grafici dei consumi quando non sono presenti dispositivi con traffico intensivo registrato.
* **Pulizia database locale:** Azzerati i record legacy con campioni simulati/anomali per garantire una ripartenza pulita e autentica.

### 📚 Documentazione & FAQ
* **Aggiornamento Manuale & FAQ integrate:** Aggiornate le sezioni 4 (*Monitoraggio Banda*) e 8 (*FAQ & Risoluzione Problemi*) del manuale integrato per spiegare nel dettaglio la differenza tra dispositivi cablati e Wi-Fi standard e l'approccio a dati rigorosi adottato.

---

## [1.0.0] - 2026-08-25

### 🚀 Release Iniziale
* **Architettura Self-Hosted su Docker:** Containerizzazione completa con FastAPI, Alpine.js, Tailwind CSS e Chart.js.
* **Autenticazione Ufficiale 2FA OTP:** Login sicuro tramite One-Time Password via SMS/Email con persistenza della sessione su disco.
* **In-Memory Zero-Latency Poller:** Monitoraggio continuo della rete mesh con latenza 0ms per l'interfaccia.
* **Bandwidth Historian & WAN Metrics:** Grafici temporali del traffico di rete (24h, 7gg, 30gg) e classifica Top Consumer.
* **Device Management Suite:** Ricerca, filtri per frequenza (2.4/5/6 GHz/Ethernet), personalizzazione icone, note, assegnazione IP statico e pausa internet a un clic.
* **Automazioni & Controlli Rapidi:** Smart Guest Wi-Fi con QR Code dinamico, Gaming/Focus Mode (Low Latency), Scheduler Notturno LED e Speed Test integrato.
* **Sistema di Notifiche:** Supporto per Bot Telegram e Webhook HTTP generici per nuovi dispositivi connessi e nodi offline.
* **Manuale Utente Integrato:** 8 capitoli con guida interattiva e help contestuale.
