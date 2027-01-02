# Changelog - Sommario Versioni

Di seguito sono riassunti i titoli principali delle release. Il registro completo con tutti i dettagli tecnici è consultabile su GitHub.

## v1.8.3
* **Ricerca e Azioni Rapide (Issue #164):** Ctrl+K / Cmd+K, o la lente in alto, trova dispositivi, nodi eero, profili, pagine e impostazioni, e avvia uno speed test, un cambio di tema o una pausa rapida.
* **Trova il Mio eero e Riavvii Protetti (Issue #165):** Il pulsante **Trova** fa lampeggiare la luce di un nodo per circa 15 secondi. I riavvii programmati vengono saltati durante un aggiornamento di eeroOS.
* **NextDNS (Issue #124 - @XprofQ):** I nomi dei dispositivi possono essere salvati come Rewrites in un profilo NextDNS. I tuoi Rewrites non vengono mai toccati.
* **pipx (Issue #125):** `pipx install eero-dashboard` installa la dashboard come pacchetto Python, senza Docker.
* **Registro delle Interruzioni Internet (Issue #163):** Controlli locali ogni 30 secondi registrano quando Internet cade, per quanto tempo e perché, con la disponibilità a 7 o 30 giorni ed esportazione CSV/JSON. `OUTAGE_CHECK_TARGETS=off` li disattiva.
* **Pulizia di Pi-hole (Issue #99 - @Hatton920):** La dashboard ricorda i record che crea in Pi-hole e toglie quelli che non servono più. I record creati a mano non vengono mai toccati.
* **Durata dell'Accesso (Issue #198 - @Hatton920):** "Resta connesso" può durare 7, 30, 90 o 365 giorni.
* **App per Home Assistant, Sperimentale (Issue #123 - @tekzer0):** La dashboard si può aprire dal menu di Home Assistant e funziona anche in un sottopercorso dietro un reverse proxy.
* **Chiamate al Cloud eero:** La sezione Log mostra quali chiamate al cloud eero funzionano e quali smettono di funzionare.
* **Notifiche sul Telefono (Issue #220 - @Hatton920):** Il pannello delle notifiche non è più tagliato sugli schermi stretti.
* **Storico del Segnale (Issue #238 - @Shellshocked443):** Quando un dispositivo si scollega vengono tolti solo i campioni deboli degli ultimi 5 minuti, non più quelli di tutta la giornata.

## v1.8.2
* **Permessi di Operatori e Viewer:** Profili, rete ospiti, modifica dei dispositivi, pianificazioni e speed test si possono ora concedere anche a chi non è amministratore, in **Impostazioni > Utenti**.
* **Pause e Profili Confermati da eero:** La pausa di un dispositivo, la creazione di un profilo e l'assegnazione dei dispositivi vengono scritte sul cloud eero e verificate con la sua risposta: la dashboard non mostra più modifiche che eero ha ignorato. Gli elenchi di assegnazione mostrano solo i dispositivi senza profilo.
* **Accesso, Hub Regole e Cablaggio (Issues #198, #203, #182 - @Hatton920, @jpatchMC):** L'accesso locale si rinnova mentre usi la dashboard, le liste di port forwarding e prenotazioni DHCP si possono chiudere e le porte del gateway mostrano tutti i nodi dietro uno switch.
* **Aggiornamento a 1 Clic con Watchtower (PR #197 - @todddube):** Corretta la richiesta a Watchtower (`WATCHTOWER_TOKEN`), aggiunto il controllo del digest dell'immagine e il pulsante non resta più bloccato; senza Watchtower la dashboard mostra il comando da eseguire.
* **Scelta della Porta negli Installer:** Gli installer Linux e Proxmox chiedono la porta e propongono la prima libera da `8085`.
* **Timer Rete Ospiti, Pause Temporizzate, Quiet Hours & Cronologia Notifiche (30 giorni):** Aggiunti spegnimento automatico Guest Wi-Fi (`1h/2h/4h/8h/10:00`), pause temporizzate con countdown per dispositivi e profili (`30m/1h/2h/07:00`), fascia silenziosa notturna (con bypass WAN down), blocco falsi allarmi durante update eeroOS e campanella cronologia notifiche 30 giorni nell'header (9 lingue).
* **Ecosistema NAS, Proxmox VE & Linux Nativo (Issues #119–#122):** Aggiunti lo script LXC `community-scripts/ProxmoxVE` (`deploy/proxmox/`), il template Unraid (`unraid/eero-dashboard.xml`), il supporto `EERO_RUNTIME=synology` con esempio Watchtower HTTP API sidecar per Synology DSM 7.2+ (`deploy/synology/`), l'installer nativo Linux `systemd` (`install.sh` / `uninstall.sh`) e gli script di packaging `.deb` e `.rpm` (`deploy/linux/`).

## v1.8.1
* **Guide In-App Step-by-Step & Manuale a 17 Capitoli (9 Lingue):** Aggiunti riquadri guida in 3 passaggi in Impostazioni rete eero, DNS Sync, Notifiche (Pushover/Telegram/Discord/Ntfy/Apprise), MQTT, Regole orarie e Firewall IPv6, nuovo Capitolo 17 (`17_kiosk-profiles-settings.md`) e checklist rapide nei capitoli `03`, `04`, `07` e `12`.
* **Luminosità LED (0–100%) & Vista Dedicata Profili eero (Issue #152):** Aggiunti slider per singolo nodo e globali (`PUT /api/network/eeros/{id}/led-brightness`, `PUT /api/network/leds/brightness`) e la nuova vista `/profiles` con ricerca, creazione/rinomina inline, pausa/riattivazione con 1 clic (`POST /api/profiles/{id}/pause`) e assegnazione dispositivi in blocco (9 lingue).
* **Vista Kiosk Compatta & Token Read-Only `WIDGET_TOKEN` (Issue #116):** Aggiunte le viste leggere `/kiosk` e `/widget` (senza sidebar, `?compact=1`, `?refresh=`, `?theme=`, `?lang=`, `?token=`, 9 lingue) basate su `GET /api/widget/summary`, più il token opzionale read-only `WIDGET_TOKEN` (confronto `hmac.compare_digest`) limitato a `/api/widget/summary`, `/metrics`, `/api/metrics/prometheus` e `/api/metrics/export` quando `REQUIRE_LOCAL_AUTH=true`.
* **Fondamenta Multi-Piattaforma Core (Issue #118):** Introdotto `app/paths.py` con supporto ai bundle PyInstaller (`sys._MEIPASS`) e fallback `DATA_DIR` standard per OS (Linux XDG / `systemd`, Windows `%APPDATA%`, macOS `Application Support`, HA Add-on `/data`, Docker `/app/data`); esteso il rilevamento runtime (`docker`, `kubernetes`, `synology`, `unraid`, `ha_addon`, `systemd`, `desktop`, `pypi`, `local`) con comandi/suggerimenti di aggiornamento specifici, percorso dati e traduzioni in 9 lingue nella pagina Aggiornamenti.

## v1.8.0
* **Hotfix Impostazioni su Mobile (Build 6, Issue #158 - @Hatton920):** Corretto il tap su **Impostazioni** nel drawer mobile (`< 768px`), che apriva il flyout desktop nascosto invece di espandere l'accordion interno (`settingsExpanded`); aggiunti `:aria-expanded`, test di regressione e bump della cache PWA.
* **Parità UI App eero: Impostazioni Native, Hub Regole, Cablaggio, Trasferimento, Thread, Constellation & Sidebar (PR #157, Issues #152, #116, #131 - @todddube, @lnlyssg):** Corretto `POST /api/network/advanced` (prima era uno stub) e introdotti `GET`/`PUT /api/network/settings` per UPnP, Band Steering, WPA3, SQM, Thread e IPv6 upstream più MLO, risparmio energetico, modalità DNS, DDNS, flag temporanei, Internet di backup e stato eero Plus in sola lettura (con protezione `is_demo_mode`); aggiunto l'hub unificato **Port forwarding e prenotazioni DHCP** in Impostazioni > Controlli & Ospiti; aggiunte le card **Cablaggio e porte**, **Trasferimento dati** (`GET /api/network/transfer`) e **Rete Thread** (`GET /api/network/thread`, segreti filtrati + TTL fetch 5 min); rinnovate le schede nodi mesh con la **client constellation** (anello + puntini per tipo di link/ospiti); migliorata l'usabilità della sidebar espansa/compressa (9 lingue, tracker `docs/eero-ui-parity.md`).
* **Dispositivi Rete Ospiti, API Widget Homelab, Fix DNS Compose & Rifiniture UI (PR #155, Issues #116, #131, #153, #156 - @todddube, @SecurityJon, @stevehoek):** Aggiunti card Guest Wi-Fi, badge Guest in tabella/schede, filtro `?category=guest`, sensore MQTT Home Assistant `eero Guest Clients` e attributi `is_guest`/`network_type` (`#131`); introdotto `GET /api/widget/summary` dalla cache RAM per tile Homarr/Dashy/Glance (`#116`); reso opt-in il blocco `dns:` nei file Compose per non bloccare il DNS locale (`#153`); aggiunta chiusura modali con **`Esc`**, fix del redirect precoce su `/guests`, mapping nodi demo (`#156`) e riallineamento metriche Prometheus `/metrics` (`network_name`, ping WAN, bufferbloat, nodi `green`, `eero_cloud_connected`).
* **Persistenza Speed Test Multi-Gigabit & Provenienza Esplicita (Issue #154 - @mcaptur):** Rimossa la soglia dei 2.000 Mbps e i filtri generici per ISP da `speedtest_service.py`, `poller.py` e `db.py` (`purge_all_mock_data()`, storico, statistiche, SLA ISP ed export CSV/JSON), introducendo la colonna esplicita `is_demo` su `speedtests` con migrazione automatica dello schema affinché i test WAN multi-gigabit (2.5 Gbps, 5 Gbps, 10 Gbps+) restino salvati anche dopo i riavvii.
* **Canale Notifiche Universale Apprise (PR #111, Discussion #109 - @richlilly2004):** Integrato `apprise` in-process via `asyncio.to_thread` con pre-caricamento all'avvio, mappatura severità, conversione HTML → Markdown, mascheramento segreti (`apprise_urls`), variabile `APPRISE_URLS`, controlli UI modulari e manuale in 9 lingue per Microsoft Teams Workflows, Slack, Google Chat, Gotify e oltre 100 servizi.
* **Architettura Modulare & Clean Refactoring:** Estratte le fixture demo in `app/services/demo_fixtures.py`, scomposto `eero_client` in mixin di dominio sotto `app/services/eero/` con dispatcher DRY unificato, suddiviso `index.html` in componenti e modali Jinja2 (`app/templates/components/`, `app/templates/modals/`) e modularizzato `app/static/js/app.js` in moduli di dominio sotto `app/static/js/modules/` con parità funzionale al 100% rispetto a `v1.7.0 Build 10`.
* **Supporto Embed Homelab (`FRAME_ANCESTORS` CSP - Issue #116 parte 1, PR #147 - @todddube, @stevehoek):** Variabile d'ambiente configurabile `FRAME_ANCESTORS` per impostare `Content-Security-Policy: frame-ancestors`, consentendo l'embed sicuro in dashboard Homelab (Homarr, Dashy, Glance, Flame) mantenendo `'self'` di default.

## v1.7.0
* **Persistenza Speed Test Multi-Gigabit & Provenienza Esplicita `is_demo` (Issue #154 - @mcaptur):** Rimossa la soglia dei 2.000 Mbps e i filtri generici per ISP da `speedtest_service.py`, `poller.py` e `db.py` (`purge_all_mock_data()`, storico, statistiche, SLA ISP ed export CSV/JSON), introducendo la colonna esplicita `is_demo` su `speedtests` con migrazione automatica dello schema affinché i test WAN multi-gigabit (2.5 Gbps, 5 Gbps, 10 Gbps+) restino salvati anche dopo i riavvii.
* **IP Pubblico WAN, Doppio NAT / CGNAT, Pulizia DNS Bridge, Overlay Manutenzione & Fix Cookie Scaduti (Issues #115, #117, PR #139, PR #140, PR #146, PR #148 - @todddube, @BaRaD5, @stevehoek):** Rilevamento automatico (`GET /api/network/public-ip`, `PUBLIC_IP_LOOKUP`) con risoluzione cloud `eero_cloud` per-rete, diagnostica `lookup_error` e visualizzazione nella card WAN ogni volta che l'IPv4 esterno differisce dall'IP WAN di eero (Double NAT, CGNAT e IP WAN assente senza placeholder `0.0.0.0`), soppressione dei server DNS stantii in Bridge Mode e modalità automatica, schermata informativa non bloccante durante l'avvio o l'auto-riparazione SQLite, numerazione build Docker unificata su `BUILD_NUMBER` e propagazione automatica del token Bearer con pulizia dei cookie `session_token` scaduti.
* **Direzione DL/UL Client, `counter_delta()` su 24h, Ranking per Delta Effettivo & Protezione Jitter (Issues #133, #136, #144, #151, PR #137 - @RowdyAtl, @Huyvux12, @SecurityJon, @rvs007, @jpatchMC):** Allineata la mappatura lato client (`rx_bytes` come Download, `tx_bytes` come Upload) su throughput live, Top Bandwidth Hogs, tabelle/schede e riepiloghi consumi; aggiornata la vista 24h (`daily`) dei Top Hogs con scorrimento cronologico `counter_delta()`, normalizzazione dei timestamp misti ISO/SQLite, ordinamento e `LIMIT` sul delta effettivo di periodo (anziché contatore lifetime), filtro `< 1 KB` su `/api/network/top-hogs` e nomi personalizzati nei Top Hogs.
* **Rilevamento Sessioni Read-Only Pi-hole v6 & Preservazione Record DNS Locali (Issues #132, #134 - @SecurityJon):** Verifica proattiva dei permessi di scrittura (`app_sudo`) nel test connessione Pi-hole v6 e potatura rigorosa tramite allowlist che preserva sempre intatti tutti i record DNS e CNAME creati manualmente.
* **Dashboard Semplificata per Utenti Base & Controllo Accessi RBAC Esteso:** Nuova modalità alternativa con interruttore reattivo Base/Avanzata persistito nel browser, 4 schede essenziali ad alto impatto visivo con immagini hardware ingrandite a 80×80 px, navigazione rapida a Salute Rete e Dispositivi, ed estensione delle autorizzazioni granulari RBAC con `action_toggle_demo` e `action_change_language`.
* **Vista a Schede Dispositivi, Toolbar Responsive, Dettagli Modificabili & Immagini Prodotti (PR #107, PR #138, PR #141, Issues #121, #142 - @todddube, @DannyFeliz, @jonmacdonald):** Interruttore Elenco/Schede con schede compatte animate in tempo reale, toolbar Dispositivi ottimizzata per tablet/portrait, descrizioni hover sulla sidebar, modale login compatibile con 1Password, cambio profilo/categoria inline, card Home cliccabili con immagini ufficiali hardware eero e guida agli aggiornamenti automatici tramite Utilità di pianificazione Synology DSM.
* **Supporto Estensori Echo Built-in & Toggle Persistente (Issues #96, #135, PR #149, PR #150 - @markharrison, @todddube):** Riconoscimento dei nodi virtuali Amazon Echo con badge dedicato "eero Built-in", distinzione accurata standby/offline, interruttore manuale persistente (`🔊`) per estensori con 0 client collegati e refresh istantaneo della topologia mesh al salvataggio (`fetchOverview`).
* **Autenticazione Amazon OAuth2/PKCE (Issue #93 - @davidpshaw):** Integrazione del flusso PKCE S256 (`device_auth_access`) per login Amazon/eero con istruzioni guidate immediate in tutte e 9 le lingue, scambio token protetto e compatibilità retroattiva con OTP via email.
* **Elezione Gateway Primario in Bridge Mode (Issues #105, #129 - @ncolon, @tef67):** Algoritmo prioritario basato su `is_primary_node` / `isPrimaryNode` e rilevamento porta LLDP upstream non-eero per topologie cablate con router a monte.
* **Deduplicazione IP, Custom/Split DNS & Telemetria MQTT Live (Issues #98, #99, #101, #103, #104, #128 - @jpatchMC, @markharrison, @Hatton920):** Unico proprietario IPv4 attivo, resolver UDP Custom & Split DNS, unità WAN standardizzata a `Mbit/s`, intervallo rapido `MQTT_LIVE_INTERVAL`, rimozione automatica dei client dimenticati ("gone-away") e rinomina istantanea dei discovery topic su Home Assistant.
* **Canali di Notifica Multipli, Hardening Local Auth & 9 Lingue Europee (GHSA-r5vj-jfjp-m88q, Issues #86, #90, #100, #102, #110, #112, #113 - @carbones73, @le0-o0o, @rvs007, @Hatton920, @stevehoek, @richlilly2004):** Enforcement globale `REQUIRE_LOCAL_AUTH` e mascheramento segreti notifiche, pannelli UI completi per Pushover/Discord/Webhook/Ntfy, firewall IPv6, test posizionamento RF, Guardian VPN, fallback live Signal Quality, tema a 3 stati e parità 100% di stringhe e manuale utente in 9 lingue europee.

## v1.6.2
* **Parità Completa Traduzioni Frontend & Backend (PR #79 - @todddube):** Parità al 100% dei cataloghi linguistici (457 chiavi backend e 1051 chiavi frontend in `en.json` e `it.json`), audit automatizzato e validazione continua in CI/CD.
* **Sanificazione Hostname RFC 1123 per Pi-hole v6 & Rimozione 404 Endpoint (Issue #83 - @richlilly2004):** Sanificazione rigorosa degli hostname per sincronizzazione Pi-hole v6 (conversione caratteri speciali e parentesi in trattini) e rimozione delle chiamate ridondanti a `/port_forwards`.
* **Persistenza & Caricamento Resiliente Configurazione MQTT (Issue #81 - @jpatchMC):** Allineamento payload API, supporto bi-direzionale per `discovery_prefix` / `homeassistant_prefix` e destrutturazione difensiva nel frontend.
* **Risoluzione Glitch Layout Tabella Dispositivi su Firefox (Issue #80 - @jpatchMC):** Eliminazione del tag `<colgroup>` dinamico a favore di definizioni native a celle per prevenire collassi o sfarfallii su Gecko.
* **Serializzazione Payload Notifiche Webhook & Isolamento Canali (Issue #85 - @Hatton920):** Serializzatore difensivo `_json_safe()`, ripristino avvisi istantanei di nodi offline e nuovi dispositivi su Home Assistant, e popolamento di `_known_macs` all'avvio.
* **Rifiniture UI/UX, Localizzazione & Nomi Dispositivi Troncati (Issue #84 - @XprofQ):** 11 perfezionamenti mirati: icone dinamiche fluent in tabella, tooltip e line-clamp a 2 righe per nomi lunghi, throughput WAN `whitespace-nowrap`, dropdown estesi a 30 con conteggio cablati corretto e note di rilascio GitHub originali.
* **Refactoring Architetturale i18n & Isolamento Test Suite (Issue #82 - @todddube):** Eliminazione traduttori legacy e regex (~90 righe potate), `affected_items_i18n` renderizzati nella lingua del visualizzatore e isolamento del database di test su cartella temporanea (`tempfile.mkdtemp`).

## v1.6.1
* **Localizzazione Completa Impostazioni & Eliminazione FOUT Caricamento (PR #78 - @todddube):** Traduzione al 100% di tutte le schede e modali Impostazioni (Controlli, Utenti, Backup, Export, Aggiornamenti, MQTT, Schedulazioni, Pulizia Log), interpolazione nativa dei parametri e rimozione del flash di testo all'avvio (`body.i18n-pending`).
* **Prioritizzazione IPv4 Subnet LAN, Pruning Record Obsoleti Pi-hole v6 ed Esclusione Dispositivi (Issue #72):** Algoritmo a 5 livelli in `_sort_ipv4_candidates` che privilegia gli IP appartenenti alla subnet LAN fisica eero e penalizza i bridge container (`172.17.x.x`), potatura automatica (`prune_stale_ips`) dei vecchi record su Pi-hole v6 preservando i record manuali, e nuovo switch "Escludi da sincronizzazione DNS" (`dns_sync_excluded`).
* **Rilevamento Reti Robusto, Fallback EERO_NETWORK_ID e Guida Zero-Reti (Issue #69):** Parsing flessibile per payload eero singolari o atipici, fallback trasparente su variabile d'ambiente `EERO_NETWORK_ID`, banner guida reattivo "Nessuna Rete Rilevata" e protezione assoluta da inquinamento del database con dati demo su sessioni reali.
* **Scheduler Daily Digest Idempotente ai Riavvii & Orario Flessibile (Issue #70):** Tracciamento persistente su SQLite di `last_daily_digest_date` per eliminare lo spam di notifiche duplicate ai riavvii, orario di invio configurabile (`DAILY_DIGEST_HOUR` (0-23) e `TZ`) con selettore orario interattivo nella card riepilogo.
* **Risoluzione Bug Bufferbloat WAN & Localizzazione Abbreviazioni Durata (Issue #71):** Riconoscimento immediato di `bufferbloat_grade`, `ping_under_load` e `bufferbloat_delta_ms` dal frontend `app.js` e arricchimento della cache `poller.py`, rating localizzati dinamicamente (IT/EN) e abbreviazioni di durata responsive (`7d`/`7gg`, `15d`/`15gg`, `1mo`/`1m`).
* **Compattazione Selettiva Multi-Tier, Indici Timestamp & Parsing Bitrate (Issue #73, #74):** Compattazione incrementale selettiva delle sole ore non ancora aggregate (risparmio CPU del 99.4%), indici B-tree su espressioni temporali SQLite, parser universale dei bitrate con unità di misura e strumenti di verifica integrità e backup deframmentato a caldo (`VACUUM INTO`).

## v1.6.0
* **Modulo 1 - Autenticazione Locale, RBAC & Smart Automations:** Gestione accessi multi-utente con ruoli `Admin`, `Operator` e `Viewer`, parental scheduling avanzato a fasce orarie e giorni della settimana, motore di manutenzione notturna programmata e backup di emergenza.
* **Modulo 2 - Compattazione Dati Multi-Tier, Bufferbloat & PWA Offline-First:** Compattazione scalabile SQLite (Raw 48h -> Oraria 30gg -> Giornaliera 365gg), indicatore analitico Bufferbloat con grading da A+ a F e latenze a riposo/carico, supporto Progressive Web App (PWA) con Service Worker per consultazione offline.
* **Modulo 3 - Notifiche & Disaster Recovery Snapshot:** Sistema di esportazione e ripristino snapshot crittografati/validati della configurazione, gestione scheduler parentale interattivo da interfaccia.
* **Modulo 4 - Gestione Log di Sistema, Live Console & Integrazioni Homelab:** Card di controllo per profondità di logging a caldo (`DEBUG`, `INFO`, `WARNING`, `ERROR`), retention temporale configurabile (24h, 7gg, 15gg, 1m, custom), Live Console Viewer acrilica con ricerca e filtri per severità, download log (.log / .json) e svuotamento sicuro con modale di conferma; integrazione MQTT con Home Assistant Auto-Discovery e device tracking; esportazione metrica nativa Prometheus/OpenMetrics (`/metrics`) con dashboard Grafana (13 pannelli); dispatcher notifiche multi-canale esteso a Discord Webhook e Pushover con avvisi per degrado bufferbloat, interferenze mesh, brute-force e backup.
* **Hub Note di Rilascio eeroOS & Community Feedback (Issue #55):** Monitoraggio firmware ufficiale via Zendesk REST API e feed Reddit r/amazoneero, con confronto allineamento flotta locale vs release cloud (Up-to-date, Update Available, Newer than published).
* **AI Network Diagnostics, Roaming Advisor & IoT Night Anomaly Detection (Issue #56):** Diagnostica intelligente in linguaggio naturale con narrative bilingue (IT/EN), checklist correttiva prioritaria, rilevamento sticky client con raccomandazione roaming e monitoraggio anomalie traffico notturno IoT.
* **Deep-Linking Navigazione & Sincronizzazione Stato URL (PR #28 / Issue #45):** Routing completo con sincronizzazione bidirezionale dell'URL hash/query e supporto cronologia browser e link diretti condivisibili.
* **Responsive App Shell, Header Windows 11 Fluent & Mobile Drawer (PR #29 / Issue #46):** Sidebar scorrevole con scrim su schermi mobile, header responsive con menu impostazioni Fluent, tabella dispositivi a schede su schermi piccoli e frame grafici ad altezza dinamica.
* **Modulo 6 - 100% Offline-First & Asset Locali (Issue #58) & Dispositivi "Recently Joined" (Issue #60):** Vendoring locale completo di librerie (Tailwind CSS, Alpine.js, Chart.js, Lucide Icons) e font WOFF2 (`Inter`, `JetBrains Mono`) per funzionamento 100% offline e air-gapped; tracciamento data primo accesso (`first_seen`), badge animato smeraldo "NEW" e ordinamento per data d'ingresso.
* **Modulo 7 - Reverse Client Enrichment & Scoperta IPv6 ULA (Issue #57):** Risoluzione del limite di routing L2 eero per query DNS locali; API REST di ingestion (`/api/network/enrichment/neighbors`), worker di probe ICMP/NDP, tabella persistente `device_discovered_ips` e chiusura del ciclo con sync "full-circle" su AdGuard Home; badge fucsia "ULA Enriched" con tooltip contestuale.
* **Modulo 8 - Concorrenza SQLite WAL, QR Code Wi-Fi Ospiti Aperti & Trasparenza Notifiche (Issue #62, #63, #64):** Risoluzione definitiva lock contention SQLite con serializzazione tramite `_write_lock`, timeout 60s e pragma `busy_timeout=60000`; generazione QR Code standard Wi-Fi conforme a ZXing per reti ospiti aperte (`T:nopass;`) e gestione dello stato di rete disattivata; trasparenza canali di recapito (Telegram, Discord, Pushover, Webhook) nel Daily Digest Report.
* **Modulo 9 - Perfezionamento Discovery IPv6 ULA, Badge ULA Enriched & Filtri Tabella Client (Issue #65):** Risoluzione visualizzazione e sincronizzazione IPv6 ULA su client dual-stack con fallback resiliente `ipv6_all || ipv6_addresses || [ipv6]`; completamento localizzazioni mancanti in inglese; lifecycle e auto-pruning notturno degli indirizzi scoperti obsoleti dopo 30 giorni.
* **Setup Wizard Iniziale Amministratore (Zero-Default Security):** Modale di onboarding guidato al primo accesso web per l'impostazione sicura di username e password admin; rimozione definitiva delle credenziali hardcoded da interfaccia e supporto al deploy headless Docker via `ADMIN_USER` e `ADMIN_PASSWORD`.

---

## v1.5.0
* **Statistiche & Analytics di Rete, Analisi SLA ISP & Data Export Center:** Nuova vista con grafici di ripartizione frequenze, carico nodi mesh, categorie, vendor e trend SLA con esportazione CSV/JSON.
* **Device Data Usage Insights Suite:** Nuova scheda "Consumo Dati" con selettore temporale (Ultime 24h, 7 Giorni, 30 Giorni), curve Chart.js e widget Top Bandwidth Hogs.
* **Multi-Network Fleet Management & Hot-Swap Dinamico (Issue #22):** Gestione di account multi-rete eero con switch immediato e conservazione della rete attiva nei cicli di polling.
* **Intelligent Address Pruning & Esclusione IPv6 DNS (Issue #31 & #30):** Pruning automatico di IP obsoleti e lease SLAAC IPv6 scaduti su AdGuard Home e DNS multipli.
* **Localizzazione Multilingua Daily Digest Telegram & Scheda Controlli (Issue #38):** Supporto bilingue completo EN/IT per report giornalieri, avvisi e preferenze utente.
* **Risoluzione Collisione Nodi Mesh & Localizzazione "Other/Altro" (Issue #41):** Match deterministico esatto per nomi a sottostringa e localizzazione dinamica di categorie e vendor.
* **Correzione Primary Gateway in Topologie Multi-Ethernet (Issue #36):** Gerarchia di elezione rigorosa del gateway primario su switch e reti cablate.
* **Chiarimento Telemetria Hardware Layer 2 & Dispositivi Cablati (Issue #40 & #42):** Eliminazione disclaimer fuorvianti e corretta spiegazione della commutazione hardware Ethernet.
* **Isolamento Release CI/CD Docker Hub:** Build isolate per branch di test senza sovrascrittura accidentale del tag `latest` stabile.
* **Community Hall of Fame & Crediti:** Sezione speciale nel modale About con ringraziamenti ai contributori e ai tester della community.
* **Telemetria Rigorosa, Accuratezza RF & Stabilità Nodi (PR #47-#53):** Correzioni per canali 5 GHz UNII-3 vs 6 GHz, isolamento sessione live/demo, elezione Primary Gateway per segmento URL, bonifica speedtest/RSSI sintetici e risoluzione network ID su regole/riserve (crediti a @carbones73).
* **Hardening di Sicurezza & Vulnerability Remediation (4 Advisory GHSA):** Protezione Cross-Origin e middleware CSRF (`CORS_ORIGINS`), sanitizzazione credenziali Wi-Fi dall'overview pubblico, disattivazione documentazione interattiva `/docs` di default (`API_DOCS`) e permessi `0600` su `session.json` (crediti a @carbones73).
* **Visibilità & Ricerca Indirizzi IPv6 (Issue #43):** Estrazione dual-stack Global Unicast e Link-Local (`fe80::`), ricerca per IPv6 nella tabella client e sezione dedicata nel modale dispositivo con copia con 1 clic (crediti a @jpatchMC).
* **Simulatore Multi-Rete in Demo Mode:** Ambienti simulati indipendenti e simultanei (Casa Rossi Mesh 6E e Ufficio & Studio Pro Mesh).

---

## v1.4.02
* **Fix Lock SQLite all'Avvio durante la Pulizia dei Dati Mock Speedtest (Issue #35)**

---

## v1.4.01
* **Fix Risoluzione Accurata Primary Gateway con Nodi PoE e Mesh Misti (Issue #26)**
* **Risoluzione Server DNS Personalizzati & Rimozione Fallback IP Sviluppatore (Issue #30)**
* **Riconoscimento Dinamico Backhaul Wireless 6 GHz sui Nodi Mesh Wi-Fi 6E / Wi-Fi 7**
* **Fix Risoluzione Bug Filtri di Frequenza Tabella Dispositivi (ReferenceError)**
* **Allineamento Metriche Daily Digest & Esposizione Campo `line_stability` nei Webhook (Issue #32)**
* **Rilevamento Accurato Nodi Mesh Offline & Distinzione Nodi in Fase di Riavvio (Issue #34)**
* **Prevenzione Infiltrazione Dati Mock TIM nello Storico Speedtest & Purge SQLite (Issue #35)**

---

## v1.4.0
* **Restyling Windows 11 Fluent Design & Dual Theme Engine (Dark & Light Mode)**
* **Navigazione a Barra Laterale Collassabile (Stile Windows 11 Fluent) con Memoria di Stato**
* **Riposizionamento Controlli Rapidi (Gaming Focus & Demo Mode) con Indicatore Verde Smeraldo ad Alta Visibilità**
* **Network Health Score Breakdown & Modale Diagnostico Interattivo a 4 Pilastri (Issue #15)**
* **Multi-Engine DNS Synchronizer (Istanze Multiple Simultanee: AdGuard, Pi-hole, Technitium)**
* **Motore di Auto-Update Docker in-App a 1 Clic (/api/system/update)**
* **Rilevamento Automatico Nuove Versioni Docker Hub & GitHub Releases**
* **Registro Storico Continuo del Segnale RSSI dei Client Wireless (SQLite)**
* **Nuova Sezione Qualità Wi-Fi & Copertura Mesh con Grafici Interattivi**
* **Watchlist Dispositivi con Segnale Critico & Suggerimenti Ottimizzazione**
* **Fix & Normalizzazione Riserve DHCP Cloud ("Altre Riserve Attive")**
* **Fix & Normalizzazione Regole Port Forwarding Multi-Formato per Dispositivo**
* **Supporto Nativo Pi-hole v6 REST API & Hostname Senza Dominio (Issue #25)**

---

## v1.03.03
* **Fix Risoluzione Accurata Primary Gateway Mesh in Bridge & Routed Mode (Issue #19)**
* **Preservazione Integrale Regole, Filtri, Upstreams e Blacklist AdGuard Home su Sync (Issue #21)**
* **Distinzione Accurata Tag Desktop / PC vs Laptop (`device_pc` / `device_laptop`)**
* **Eliminazione Falsi Positivi Gateway su Nodi Satellite da Stringhe URL API eero**
* **Risoluzione Univoca e Certificata del Gateway Principale & Backhaul Badging**

---

## v1.03.02
* **Fix Formattazione Velocità Backhaul 2.5 Gbps su Card Nodi Mesh (Issue #14)**
* **Riconoscimento Frequenze e Canali Wi-Fi 6E & Wi-Fi 7 a 6 GHz (5900-7200 MHz, EHT 320MHz)**
* **Isolamento Grafico Badge 6 GHz e Prevenzione Sovrapposizione con 5 GHz**
* **Cache-Busting Automatico Asset Statici (Issue #17)**
* **Supporto Account Amministratori Invitati e Reti Condivise**
* **Mapping Categorie Native eero e Tag Ufficiali AdGuard (Issue #13)**

---

## v1.03.01
* **Fix Rilevamento Velocità Porte Ethernet Nodi Mesh (Issue #14)**
* **Distinzione Rigorosa Backhaul Wi-Fi vs Client Cablati su Nodi Satellite**
* **Velocità Link Ethernet Dispositivi Reale (Zero Hardcoding)**
* **Estrazione Avanzata Segnale Wireless RSSI (dBm) sui Beacon**

---

## v1.03.00
* **Risoluzione Universale Nodi e Client Mesh Multi-Generazione (Pro 7 / 6E / 6+)**
* **Switch Istantaneo Modalità Demo / Rete Live senza perdita Token**
* **Rilevamento Dinamico Velocità Ethernet 2.5G/10G & Telemetria Segnale dBm/PHY**
* **Sincronizzazione Profili Famiglia / Utente Cloud eero in Tabella e Dettaglio**
* **Distribuzione Ufficiale Docker Hub Multi-Arch (amd64/arm64)**
* **Integrazione Nativa AdGuard Home in-App (DNS & DHCP Sync)**
* **Pulsante Disconnessione Sicura con Modale di Conferma OTP**
* **Fix & Arricchimento Report Daily Digest Telegram**
* **Riorganizzazione Scheda Automazioni & Toggle Notifiche Dedicati**
* **Registro Persistente Dispositivi Noti (Zero Notifiche Duplicate al Riavvio)**
* **Ordinamento Dispositivi & Intestazione Fissa**
* **Normalizzazione Dinamica Dispositivi & Gestione Flessibile Nodi/Sensori**
* **Modale About & Dedica Open Source**
* **Rendering Ottimizzato del Manuale & Liste Markdown**
* **Esportazione DNS (/etc/hosts, JSON) & Webhooks**

---

## v1.02.00
* **Telemetria Frequenze Wi-Fi (2.4 / 5 / 6 GHz) & Canali Radio**
* **Integrazione Profili Famiglia / Utente Cloud eero**
* **Filtri Multi-Criterio Avanzati su Tabella Client**

---

## v1.01.00
* **Supporto Multilingua Dinamico (Italiano & Inglese)**
* **Selettore Lingua nell'Header & Persistenza Preferenze**
* **Standard Open Source GitHub & Licenza MIT**

---

## v1.00.08
* **Sincronizzazione Totale Speed Test & Statistiche Gateway**

---

## v1.00.07
* **Indicatori Visivi Tipo IP (Badge STATICO vs DHCP)**

---

## v1.00.06
* **Assegnazione IP Corrente & Riassegnazione Intelligente**

---

## v1.00.05
* **Gestione Nativa IP Statici (DHCP) & Port Forwarding**

---

## v1.00.04
* **Gestione Dispositivi, Icone, Categorie e Preferiti**

---

## v1.00.01 - v1.00.03
* **Eliminazione Dati Fittizi a Favore di Telemetria Certificata 100%**

---

## v1.0.0
* **Release Iniziale: Architettura Self-Hosted Docker, 2FA OTP & Poller**
