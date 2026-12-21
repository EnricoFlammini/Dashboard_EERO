# eero Custom Dashboard & Management Suite — Knowledge Base Completa (v1.8.2)

> **Documento di Riferimento per NotebookLM, Sviluppatori e Amministratori di Sistema**  
> *Versione di riferimento del software:* **v1.8.2 (Build 2)**  
> *Autore e Maintainer:* **Enrico Flammini**  
> *Licenza:* **MIT (Open Source)**  
> *Repository Ufficiale:* [GitHub - EnricoFlammini/Dashboard_EERO](https://github.com/EnricoFlammini/Dashboard_EERO)  
> *Immagine Docker Ufficiale:* [`enricoflammini/eero-dashboard`](https://hub.docker.com/r/enricoflammini/eero-dashboard) (Multi-Arch `linux/amd64`, `linux/arm64`)

---

## Indice dei Contenuti

1. [Panoramica del Progetto & Visione](#1-panoramica-del-progetto--visione)
2. [Architettura del Sistema & Stack Tecnologico](#2-architettura-del-sistema--stack-tecnologico)
3. [Autenticazione Cloud eero & Gestione Sessione](#3-autenticazione-cloud-eero--gestione-sessione)
4. [Funzionalità Chiave della Suite](#4-funzionalità-chiave-della-suite)
   * 4.1 [Multi-Network Fleet Management & Hot-Swap (v1.5.0 - Issue #22)](#41-multi-network-fleet-management--hot-swap-v150---issue-22)
   * 4.2 [Intelligent Address Pruning & Esclusione IPv6 DNS (v1.5.0 - Issue #31 & #30)](#42-intelligent-address-pruning--esclusione-ipv6-dns-v150---issue-31--30)
   * 4.3 [Device Data Usage Insights Suite & Top Bandwidth Hogs (v1.5.0)](#43-device-data-usage-insights-suite--top-bandwidth-hogs-v150)
   * 4.4 [Windows 11 Fluent Design & Dual-Theme Engine (v1.4.0)](#44-windows-11-fluent-design--dual-theme-engine-v140)
   * 4.5 [Sidebar Navigation Collassabile & Controlli Rapidi (v1.4.0)](#45-sidebar-navigation-collassabile--controlli-rapidi-v140)
   * 4.6 [Network Health Score Breakdown a 4 Pilastri (v1.4.0 - Issue #15)](#46-network-health-score-breakdown-a-4-pilastri-v140---issue-15)
   * 4.7 [Multi-Engine DNS Synchronizer (AdGuard, Pi-hole, Technitium)](#47-multi-engine-dns-synchronizer-adguard-pi-hole-technitium)
   * 4.8 [Storicizzazione Segnale Wi-Fi RSSI & Mesh Coverage (v1.4.0)](#48-storicizzazione-segnale-wi-fi-rssi--mesh-coverage-v140)
   * 4.9 [Auto-Update Docker In-App a 1-Clic (/api/system/update)](#49-auto-update-docker-in-app-a-1-clic-apisystemupdate)
   * 4.10 [Prenotazioni DHCP & Port Forwarding](#410-prenotazioni-dhcp--port-forwarding)
   * 4.11 [Gaming Focus Mode (Bassa Latenza)](#411-gaming-focus-mode-bassa-latenza)
   * 4.12 [Smart Guest Wi-Fi & QR Code Dual-Theme](#412-smart-guest-wi-fi--qr-code-dual-theme)
   * 4.13 [Notifiche Telegram, Webhook & Daily Digest](#413-notifiche-telegram-webhook--daily-digest)
   * 4.14 [Speed Test & Analisi Prestazioni Gateway](#414-speed-test--analisi-prestazioni-gateway)
   * 4.15 [Modalità Demo (Simulatore Integrato Dual-Network)](#415-modalità-demo-simulatore-integrato-dual-network)
   * 4.16 [Statistiche & Analytics di Rete, SLA ISP & Data Export Center (v1.5.0)](#416-statistiche--analytics-di-rete-sla-isp--data-export-center-v150)
   * 4.17 [Telemetria Switching Hardware Layer 2 & Dispositivi Cablati (Issue #40 & #42)](#417-telemetria-switching-hardware-layer-2--dispositivi-cablati-issue-40--42)
   * 4.18 [Community Hall of Fame & Crediti Open Source](#418-community-hall-of-fame--crediti-open-source)
   * 4.19 [Hardening di Sicurezza & Vulnerability Remediation (4 GHSA Advisories)](#419-hardening-di-sicurezza--vulnerability-remediation-4-ghsa-advisories)
   * 4.20 [Visibilità & Ricerca Indirizzi IPv6 Dispositivi (Issue #43)](#420-visibilità--ricerca-indirizzi-ipv6-dispositivi-issue-43)
   * 4.21 [System Monitoring & Live Log Viewer Console (v1.6.0)](#421-system-monitoring--live-log-viewer-console-v160)
   * 4.22 [Homelab & Home Automation: MQTT & Home Assistant Auto-Discovery (v1.6.0)](#422-homelab--home-automation-mqtt--home-assistant-auto-discovery-v160)
   * 4.23 [Metriche Native Prometheus & Dashboard Grafana Ufficiale (v1.6.0)](#423-metriche-native-prometheus--dashboard-grafana-ufficiale-v160)
   * 4.24 [Multi-Channel Notification Dispatcher & Allarmi Specializzati (v1.6.0)](#424-multi-channel-notification-dispatcher--allarmi-specializzati-v160)
   * 4.25 [Reverse Client Enrichment IPv6 ULA & Neighbor Discovery (v1.6.0 - Issue #57)](#425-reverse-client-enrichment-ipv6-ula--neighbor-discovery-v160---issue-57)
   * 4.26 [Local Asset Bundling & Resilienza 100% Offline (v1.6.0 - Issue #58)](#426-local-asset-bundling--resilienza-100-offline-v160---issue-58)
   * 4.27 [Ordinamento "Recently Joined" & Badge "NEW" (v1.6.0 - Issue #60)](#427-ordinamento-recently-joined--badge-new-v160---issue-60)
   * 4.28 [Concorrenza SQLite WAL, Busy Timeout & Transazioni Atomiche (v1.6.0 - Issue #62)](#428-concorrenza-sqlite-wal-busy-timeout--transazioni-atomiche-v160---issue-62)
   * 4.29 [QR Code Wi-Fi Ospiti per Reti Aperte & Gestione Stato (v1.6.0 - Issue #63)](#429-qr-code-wi-fi-ospiti-per-reti-aperte--gestione-stato-v160---issue-63)
   * 4.30 [Multi-Channel Daily Digest Delivery Transparency (v1.6.0 - Issue #64)](#430-multi-channel-daily-digest-delivery-transparency-v160---issue-64)
   * 4.31 [Perfezionamento Discovery IPv6 ULA & Filtri Tabella Client (v1.6.0 - Issue #65)](#431-perfezionamento-discovery-ipv6-ula--filtri-tabella-client-v160---issue-65)
   * 4.32 [Local RBAC & Setup Wizard Iniziale Amministratore (v1.6.0)](#432-local-rbac--setup-wizard-iniziale-amministratore-v160)
   * 4.33 [Prioritizzazione IPv4 LAN Subnet & Pruning Pi-hole v6 (v1.6.1 - Issue #72)](#433-prioritizzazione-ipv4-lan-subnet--pruning-pi-hole-v6-v161---issue-72)
   * 4.34 [Rilevamento Reti Robusto, Fallback EERO_NETWORK_ID e Guida Zero-Reti (v1.6.1 - Issue #69)](#434-rilevamento-reti-robusto-fallback-eero_network_id-e-guida-zero-reti-v161---issue-69)
   * 4.35 [Scheduler Daily Digest Idempotente ai Riavvii Container (v1.6.1 - Issue #70)](#435-scheduler-daily-digest-idempotente-ai-riavvii-container-v161---issue-70)
   * 4.36 [Risoluzione Bug Bufferbloat WAN & Localizzazione Abbreviazioni Durata (v1.6.1 - Issue #71)](#436-risoluzione-bug-bufferbloat-wan--localizzazione-abbreviazioni-durata-v161---issue-71)
   * 4.37 [Compattazione Selettiva Multi-Tier, Indici Timestamp & Parsing Bitrate (v1.6.1 - Issue #73, #74)](#437-compattazione-selettiva-multi-tier-indici-timestamp--parsing-bitrate-v161---issue-73-74)
   * 4.38 [Bilinguismo Completo Impostazioni, Modali & Prevenzione FOUT (v1.6.1 - PR #78, #75, #76, #77)](#438-bilinguismo-completo-impostazioni-modali--prevenzione-fout-v161---pr-78-75-76-77)
   * 4.39 [Personalizzazione Colonne Tabella Dispositivi & Densità UI (v1.6.1 - Issue #60)](#439-personalizzazione-colonne-tabella-dispositivi--densità-ui-v161---issue-60)
   * 4.40 [Pannello Visuale Configurazione MQTT, Home Assistant Discovery & Hot-Reload (v1.6.1)](#440-pannello-visuale-configurazione-mqtt-home-assistant-discovery--hot-reload-v161)
   * 4.41 [Hardening Docker Multi-Stage Alpine Linux & Utente Non-Root (v1.6.1)](#441-hardening-docker-multi-stage-alpine-linux--utente-non-root-v161)
   * 4.42 [Template Ufficiale Synology DSM 7.2+ Container Manager (v1.6.1 - PR #66)](#442-template-ufficiale-synology-dsm-72-container-manager-v161---pr-66)
   * 4.43 [Parità Traduzioni, RFC 1123, MQTT, Firefox & Webhook Isolation (v1.6.2)](#443-parità-traduzioni-rfc-1123-mqtt-firefox--webhook-isolation-v162)
   * 4.45 [Logging TLS, Fuso Orario Locale, Retention ULA & MQTT Tracker (v1.6.2 - Issues #88, #89, #91, #92)](#445-logging-tls-fuso-orario-locale-retention-ula--mqtt-tracker-v162---issues-88-89-91-92)
   * 4.46 [Release v1.7.0 — Devices Card View, Amazon OAuth2/PKCE, Echo Built-in, Bridge Mode, IPv6 Firewall, AI Assistant & 9 Lingue Europee](#446-release-v170--devices-card-view-amazon-oauth2pkce-echo-built-in-bridge-mode-ipv6-firewall-ai-assistant--9-lingue-europee)
5. [Specifiche del Database SQLite (`metrics.db`)](#5-specifiche-del-database-sqlite-metricsdb)
6. [Catalogo Completo API REST (Endpoint Reference)](#6-catalogo-completo-api-rest-endpoint-reference)
7. [Variabili d'Ambiente & Configurazione (`.env`)](#7-variabili-dambiente--configurazione-env)
8. [Storico Bug Risolti, Cause Radice (RCA) & Issue di Riferimento](#8-storico-bug-risolti-cause-radice-rca--issue-di-riferimento)
9. [Guida al Troubleshooting & FAQ per l'Utente](#9-guida-al-troubleshooting--faq-per-lutente)

---

## 1. Panoramica del Progetto & Visione

**eero Custom Dashboard & Management Suite** è un'applicazione web containerizzata e self-hosted progettata per colmare il divario tra l'ecosistema mobile proprietario di **Amazon eero** e le esigenze avanzate di utenti prosumer, sistemisti e appassionati di homelab.

### Principi Fondamentali
1. **Telemetria Hardware Autentica e Certificata al 100%:** Rifiuto categorico di metriche fittizie o stime sintetiche; tutti i dati (bande Wi-Fi 2.4/5/6 GHz, canali radio, bitrate PHY, potenze RSSI, indirizzi IP, lease DHCP, porte fisiche WAN/LAN) derivano direttamente dalla telemetria ufficiale eero.
2. **Zero-Latency In-Memory RAM Cache:** Un motore asincrono di polling in background interroga periodicamente le API cloud di eero, mantenendo lo stato sincronizzato in memoria RAM. L'interfaccia utente web risponde a tutte le richieste in **0 ms**, proteggendo l'account da rate-limiting cloud.
3. **Zero Telemetria Esterna & Privacy-First:** Nessuna raccolta di telemetria analitica verso terzi. I dati di rete rimangono confinati nel container Docker locale e nel volume SQLite persistente.
4. **Resilienza e Isolamento Demo:** Separazione rigorosa tra la sessione Live e la modalità Demo/Simulatore, permettendo di testare e validare tutte le funzioni senza inviare comandi reali alla rete fisica e senza sovrascrivere il token di sessione dell'utente.

---

## 2. Architettura del Sistema & Stack Tecnologico

### Stack Tecnologico
* **Backend:** Python 3.12 (Multi-Stage Alpine Linux `python:3.12-alpine`, non-root user `appuser:appgroup` UID/GID 10001, container footprint compatto ~65MB), FastAPI >= 0.115, Uvicorn >= 0.32, Pydantic v2.
* **HTTP Client & Connection Pooling:** `httpx.AsyncClient` con DNS cache in memoria (`InMemoryDnsCache`, TTL 300s) e Keep-Alive per minimizzare l'overhead di handshaking TLS verso `api-user.e2ro.com`.
* **Database Relazionale Locale:** SQLite in modalità WAL (*Write-Ahead Logging*) gestito asincronamente con `aiosqlite`, locking scritture serializzato (`asyncio.Lock`), `busy_timeout` a 60s e auto-checkpoint passivo periodico.
* **Frontend:** Architettura Single-Page Application reattiva e ultraleggera con Semantic HTML5, Vanilla CSS e Tailwind CSS, Alpine.js (v3.14+) per il reactive data binding e Chart.js (v4.4+) per i grafici temporali, 100% offline-ready con font e vendor bundle locali.
* **Containerizzazione & Sicurezza:** Immagini Docker multi-architettura (`linux/amd64` per PC/Server x86 e `linux/arm64` per Raspberry Pi / Apple Silicon / NAS Synology e QNAP) verificate automaticamente in CI/CD con Aqua Security Trivy (0 vulnerabilità Critical / High).

### Diagramma dei Componenti

```
 +-------------------------------------------------------------------------+
 |                              FRONTEND SPA                               |
 |       Alpine.js 3.14 + Tailwind CSS + Windows 11 Fluent Design System   |
 +--------------------+-------------------------------+--------------------+
                      |                               |
              HTTP/JSON (0 ms)                REST API (Commands)
                      v                               v
 +--------------------+-------------------------------+--------------------+
 |                        FASTAPI ROUTERS LAYER                            |
 |  /api/network | /api/devices | /api/automations | /api/metrics | ...     |
 +--------------------+-------------------------------+--------------------+
                      |                               |
                      v                               v
 +--------------------+----------------+    +---------+--------------------+
 |       BACKGROUND POLLER (RAM)       |    |         SQLITE ENGINE        |
 |  • Cache In-Memory (Zero Rate-Limit)|    |  • aiosqlite (WAL Mode)      |
 |  • Campionamento Segnale RSSI       |    |  • metrics.db persistente    |
 |  • Campionamento Delta Traffico     |    |  • Dispositivi Noti          |
 |  • Calcolo Dinamico Health Score    |    |  • Storico Speedtest & Usage |
 +--------------------+----------------+    +------------------------------+
                      |
           Async HTTPS (TLS + DNS Cache)
                      v
 +-------------------------------------------------------------------------+
 |                        AMAZON EERO CLOUD REST API                       |
 |             api-user.e2ro.com (Endpoint 2.2 / Login 2FA OTP)            |
 +-------------------------------------------------------------------------+
```

---

## 3. Autenticazione Cloud eero & Gestione Sessione

### Flusso di Autenticazione Ufficiale (2FA OTP)
1. L'utente inserisce il proprio numero di telefono internazionale (es. `+393331234567`) o la propria email dell'account Amazon/eero.
2. Il server invoca l'endpoint cloud `POST /2.2/login` ricevendo un `user_token` temporaneo.
3. eero invia all'utente un codice di verifica a 6 cifre (One-Time Password via SMS o email).
4. L'utente invia il codice al dashboard: il sistema invoca `POST /2.2/login/verify` confermando la sessione e ottenendo il token di autenticazione definitivo permanente.
5. Il token e l'identificativo della rete attiva vengono memorizzati in `data/session.json` (volume Docker montato `/app/data`).

### Token Persistente da Variabile d'Ambiente
È possibile impostare `EERO_USER_TOKEN` direttamente nel file `.env` o nel `docker-compose.yml`. All'avvio, il sistema verifica la presenza del token configurato ed effettua il bypass automatico del login interattivo.

### Preservazione Token Reale in Demo Mode
Quando l'utente attiva la **Modalità Demo**, il token Live reale viene preservato in `saved_live_token`. L'applicazione commuta l'ambiente sui dati simulati senza invalidare né cancellare il cookie di sessione autenticato. Facendo clic su *"Torna a Live"*, la dashboard ripristina la sessione autenticata senza dover ripetere la 2FA.

---

## 4. Funzionalità Chiave della Suite

### 4.1 Multi-Network Fleet Management & Hot-Swap (v1.5.0 - Issue #22)
* **Contesto & Risoluzione:** Utenti che gestiscono molteplici reti eero sotto un unico account (abitazione principale, ufficio, seconda casa, rete dei genitori) in precedenza venivano forzati alla sola prima rete restituita dall'API (`networks[0]`).
* **Mappatura Completa dell'Account:** Ispezione di tutte le chiavi dell'account eero: `networks`, `shared_networks`, `admin_networks` e chiamata di fallback a `/2.2/networks`.
* **Hot-Swap Dinamico:** Cambio a caldo della rete selezionata tramite l'endpoint `POST /api/network/switch` con payload `{"network_id": "..."}`.
* **Persistenza Rete Attiva:** La scelta dell'utente viene salvata in `current_network_id` sia in RAM sia su disco in `session.json`. Durante ogni ciclo di polling in background, il sistema interroga esclusivamente la rete attiva scelta, prevenendo reset involontari.
* **UI Windows 11 Fluent Dropdown:** Se l'account gestisce $\ge 2$ reti, il nome della rete nell'header diventa un menu a tendina interattivo con chevron e indicatore del numero di nodi e client connessi.
* **Dual-Network in Demo Mode:** Include due reti simulate (*"Casa Rossi Mesh 6E"* e *"Ufficio & Studio Pro Mesh"*) per testare e mostrare lo switch in tempo reale.

### 4.2 Intelligent Address Pruning & Esclusione IPv6 DNS (v1.5.0 - Issue #31 & #30)
* **Contesto & Risoluzione:** La sincronizzazione con AdGuard Home causava l'accumulo di centinaia di indirizzi IPv6 SLAAC temporanei e vecchi lease DHCP per il medesimo dispositivo, congestionando la tabella client di AdGuard.
* **Riconciliazione Deterministica con `ipaddress`:** Il metodo `_merge_adguard_client_data` di `DNSManager` classifica gli identificatori mediante analisi deterministica:
  * **MAC Address hardware:** Preservati sempre.
  * **Custom CIDR subnet e Host Aliases:** Preservati sempre (es. `custom-alias.lan`, `storage.local`, `192.168.4.0/24`).
  * **Indirizzi IPv4:** Viene mantenuto l'IP attivo; se il dispositivo è offline, si preserva l'ultimo noto.
  * **Indirizzi IPv6 SLAAC:** Vengono potati chirurgicamente tutti gli indirizzi IPv6 temporanei non più presenti nella telemetria attiva di eero.
* **Controlli per Istanza DNS:**
  * `prune_stale_ips` (default: `true`): Abilita la pulizia dei lease e SLAAC obsoleti.
  * `drop_ipv6` (default: `false`): Esclude totalmente gli indirizzi IPv6 dalla sincronizzazione per infrastrutture con stack locale esclusivamente IPv4.

### 4.3 Device Data Usage Insights Suite & Top Bandwidth Hogs (v1.5.0)
* **Telemetria Consumi per Dispositivo:** Tabella SQLite dedicata `device_usage_history` con indici compositi per MAC e timestamp.
* **Campionamento Delta Traffico:** Ad ogni ciclo del poller vengono calcolati il delta di byte trasferiti in download e upload e la velocità effettiva di trasferimento in Mbps.
* **Algoritmo Delta Resiliente a Reset Hardware:** Il calcolo dei consumi di periodo in `db.py` non esegue una banale differenza tra ultimo e primo campione (`last - first`), ma accumula iterativamente gli incrementi e rileva gli azzeramenti dei contatori hardware Wi-Fi (causati da standby, disconnessioni o roaming mesh), evitando la perdita o la sottostima dei dati scaricati.
* **Tab 4 "Consumo Dati" nel Modale Dispositivo:**
  * Selettore di intervallo temporale: **Ultime 24h** (campionamento orario/a intervalli), **7 Giorni** (giornaliero), **30 Giorni** (mensile).
  * KPI aggregati: **Download Totale**, **Upload Totale**, **Traffico Combinato** corredati da pulsanti `?` di approfondimento contestuale e badge esplicativo "Dati Stimati".
  * Grafico temporale interattivo Chart.js con linee per download (blu) e upload (verde smeraldo).
  * **Modale Trasparenza Calcolo Dati (`showUsageInfoModal`):** Documentazione integrata che illustra la stima dai pacchetti fisici (per reti senza eero Plus), l'effetto della compressione di rete rispetto allo spazio su disco dei giochi/installer, e la differenza tra contatore cumulativo assoluto e delta di periodo.
* **Widget Dashboard "Top Bandwidth Hogs":** Card nella schermata principale con la classifica dei dispositivi che consumano più dati nella rete, evidenziando i primi 3 classificati (Oro, Argento, Bronzo) e offrendo l'apertura con 1-click del dettaglio dispositivo.

### 4.4 Windows 11 Fluent Design & Dual-Theme Engine (v1.4.0)
* Materiali visivi Mica e Acrylic con trasparenze graduate in CSS Vanilla.
* Font Segoe UI Variable con fallback su Inter e JetBrains Mono per dati di rete (IP, MAC, Mbps).
* Motore a doppio tema (Chiaro / Scuro / Sistema) con script anti-FOUC nell'head che previene sfarfallii all'avvio.
* Riadattamento cromatico dinamico delle griglie e delle palette di Chart.js al cambio tema.

### 4.5 Sidebar Navigation Collassabile & Controlli Rapidi (v1.4.0)
* Barra di navigazione verticale espandibile (`256px`) e collassabile (`68px`) con memoria di stato in `localStorage`.
* Icone perfettamente centrate a 44x44px in modalità compatta con micro-badge d'angolo per il conteggio dei client.
* Controlli rapidi integrati: pulsante **Gaming Mode** e pulsante **Simulatore Rete (Demo Mode)** con indicatore verde smeraldo pulsante quando la modalità demo è attiva.

### 4.6 Network Health Score Breakdown a 4 Pilastri (v1.4.0 - Issue #15)
Algoritmo ponderato che calcola un punteggio di salute da 0 a 100% analizzando 4 pilastri:
1. **Topologia Mesh & Nodi (35 pt):** Presenza e stabilità del Gateway, stato operativo dei nodi (`online`, `rebooting`, `offline`), qualità del backhaul cablato o wireless (6 GHz / 5 GHz).
2. **Gateway WAN & Connettività (25 pt):** Stato uplink internet, disponibilità IP pubblico, latenza ping verso gateway e server speedtest.
3. **Qualità Segnale Wi-Fi Client (25 pt):** Valutazione della distribuzione RSSI dei dispositivi wireless (percentuale di client con segnale $\ge -65\text{ dBm}$ vs deboli $< -75\text{ dBm}$).
4. **Distribuzione Spettro & Canali (15 pt):** Bilanciamento dei client tra le bande 6 GHz, 5 GHz e 2.4 GHz per prevenire saturazione sui 2.4 GHz.

Finestra modale con spiegazione dettagliata in bilingue, elenco delle penalità attive per dispositivo/nodo e raccomandazioni correttive concrete.

### 4.7 Multi-Engine DNS Synchronizer (AdGuard, Pi-hole, Technitium)
* Sincronizzazione automatica e continua dei nomi host e degli indirizzi IP dei dispositivi verso server DNS locali.
* Supporto per istanze simultanee eterogenee:
  * **AdGuard Home:** Autenticazione HTTP Basic, tag client (`device_laptop`, `device_phone`, ecc.), upstreams personalizzati.
  * **Pi-hole:** Autenticazione token WEBPASSWORD / session SID, gestione `/admin/api.php?customdns`.
  * **Technitium DNS Server:** Autenticazione session token, creazione zone autoritative PTR e record A/AAAA.
* Test di connettività per singola istanza o globale e pulsante "Sync Now".

### 4.8 Storicizzazione Segnale Wi-Fi RSSI & Mesh Coverage (v1.4.0)
* Tabella SQLite `device_signal_history`.
* Rilevamento continuo del livello RSSI (dBm), banda e frequenza.
* Indicatore visivo del segnale medio dell'intera abitazione.
* Rilevamento continuo del livello RSSI (dBm), banda e frequenza.
* Indicatore visivo del segnale medio dell'intera abitazione.
* **Smart Signal Watchlist & Prevenzione Falsi Positivi:** Monitoraggio dei dispositivi con segnale critico ($< -75\text{ dBm}$) con consigli per il riposizionamento dei nodi mesh. Include due innovazioni fondamentali:
  * **Bonifica Transitori di Uscita (*Exit Transient Pruning*):** Quando un dispositivo mobile lascia l'abitazione, il segnale degrada drasticamente prima dello sgancio definitivo. Il poller rileva la disconnessione (`connected: True -> False`) e purga in automatico gli ultimi campioni critici registrati nei 5 minuti precedenti, impedendo che lo smartphone rimanga bloccato nella watchlist per 6 ore dopo essere uscito di casa.
  * **Filtro di Presenza Attiva in Tempo Reale:** La watchlist e i KPI di salute mesh considerano esclusivamente i client wireless attualmente connessi alla rete.

### 4.9 Auto-Update Docker In-App a 1-Clic (`/api/system/update`)
* Verifica oraria di nuove versioni disponibili confrontando i tag su Docker Hub e GitHub Releases.
* Badge animato nell'header quando è disponibile un aggiornamento.
* Ricreazione automatica del container in 1 clic tramite socket Docker (`/var/run/docker.sock`), webhook Watchtower o istruzioni assistite da riga di comando.

### 4.10 Prenotazioni DHCP & Port Forwarding
* Visualizzazione istantanea delle prenotazioni IP statiche con badge dedicato nella tabella principale.
* Risoluzione preventiva dei conflitti di IP (segnalazione di collisioni con subnet o altri client).
* Gestione completa del Port Forwarding cloud eero (porta esterna WAN, porta interna LAN, protocollo TCP/UDP, descrizione del servizio).

### 4.11 Gaming Focus Mode (Bassa Latenza)
* Automazione low-latency con un solo clic: mette temporaneamente in pausa il traffico di background di apparati secondari, TV o dispositivi IoT per azzerare bufferbloat e jitter durante videoconferenze o sessioni di gioco online.

### 4.12 Smart Guest Wi-Fi & QR Code Dual-Theme
* Generazione istantanea del QR Code standard Wi-Fi (`WIFI:S:...;T:WPA;P:...;;`) per la connessione immediata degli ospiti senza digitare la chiave di rete.
* Rendering dual-theme: matrice con sfondo bianco puro in Light Mode e ardesia scuro in Dark Mode per garantire scansione ottica ottimale da qualsiasi fotocamera.
* Attivazione/disattivazione della rete ospiti cloud e generazione di password casuali robuste.

### 4.13 Notifiche Telegram, Webhook & Daily Digest
* **Intruder Alert (Nuovo Dispositivo):** Alert immediato all'apparire di un nuovo MAC address non presente nella tabella SQLite `known_devices`.
* **Mesh Node Offline:** Notifica tempestiva in caso di caduta di un nodo mesh.
* **Daily Digest:** Report serale (ore 21:00) con riepilogo su stabilità di rete, velocità WAN, stato nodi e ripartizione bande.
* Supporto per bot Telegram e webhook JSON generici compatibili con Home Assistant.

### 4.14 Speed Test & Analisi Prestazioni Gateway
* **Esecuzione NATIVA sull'Hardware del Router Gateway eero:** A differenza di altri applicativi che eseguono benchmark locali sul container Docker (colli di bottiglia su bridge virtuali, CPU dell'host o Wi-Fi), il test viene scatenato direttamente sul processore del Gateway eero verso i server di test Amazon/eero tramite chiamata REST `POST /2.2/networks/{network_id}/speedtest`.
* **Campionamento Reale della Porta WAN verso l'ISP:** La misurazione riflette la reale capacità fisica di linea della fibra/rame dell'ISP senza alcuna influenza da parte dell'hardware o della rete in cui gira il container Docker.
* **Sincronizzazione Automatica Test Notturni eero:** Il router eero esegue nativamente test periodici notturni per ottimizzare il QoS/SQM di rete; la dashboard intercetta tali misurazioni da eero Cloud e le storicizza su SQLite.
* **Storico Dati su SQLite:** Grafici storici Chart.js di Download, Upload e Latenza Ping.
* **Protezione e Purga Dati Mock:** Rimozione garantita dei record fittizi (`912.45 Mbps / 298.10 Mbps`) per prevenire alterazioni dello storico reale (Issue #35).

### 4.15 Modalità Demo (Simulatore Integrato Dual-Network)
* Simulazione realistica completa a zero configurazione, senza bisogno di credenziali eero.
* Due reti simulate:
  1. **Casa Rossi Mesh 6E:** Topologia a 3 nodi con gateway eero Pro 6E, nodi mesh wireless 6 GHz e dispositivi consumer.
  2. **Ufficio & Studio Pro Mesh:** Rete avanzata con gateway eero Max 7, porte 2.5/10 Gbps, nodi extender PoE e server locali (Proxmox, TrueNAS, switch gestiti).

### 4.16 Statistiche & Analytics di Rete, SLA ISP & Data Export Center (v1.5.0)
* **Nuova Vista UI Dedicata:** Scheda "Statistiche & Analytics" accessibile dalla sidebar principale, disegnata con linee guida Windows 11 Fluent e rigorosa assenza di emoji (iconografia SVG pura).
* **4 Card KPI di Sintesi Rete:**
  1. *Affidabilità Provider (SLA):* Indice percentuale (0-100%) calcolato ponderando la costanza delle velocità misurate rispetto alla banda massima contrattuale registrata e la presenza di test degradati (<70% del picco).
  2. *Velocità Media WAN:* Velocità media aggregata di Download e Upload registrata nei test storici.
  3. *Latenza & Jitter Medio:* Tempo medio di ping e varianza millisecondica (jitter) che misura la stabilità della linea internet.
  4. *Densità Dispositivi Mesh:* Rapporto medio client/nodo e conteggio apparati attivi rispetto alla capacità dell'infrastruttura.
* **Griglia 2x2 Grafici di Ripartizione Rete (Chart.js):**
  * *Distribuzione Frequenze:* Analisi a ciambella della ripartizione dei client tra 6 GHz (Wi-Fi 6E/7), 5 GHz, 2.4 GHz e connessioni fisiche Ethernet.
  * *Carico Nodi Mesh:* Grafico a barre orizzontali del numero di client associati a ciascun beacon eero.
  * *Categorie Dispositivi:* Suddivisione visiva dei client per tipologia d'uso.
  * *Top Produttori Hardware (OUI):* Fingerprinting dei dispositivi basato sui primi 3 ottetti del MAC address per riconoscere i vendor dominanti nella rete.
  * **Tooltip Interattivo con Elenco Dispositivi:** Hovering su qualsiasi elemento dei 4 grafici mostra nel tooltip scuro (sfondo `rgba(15, 23, 42, 0.96)`) l'elenco nominativo completo dei dispositivi che compongono quel dato, con intestazione `Dispositivi (N):`, voci puntate `•` e troncamento automatico a 15 con contatore overflow. Il nome visualizzato per ciascun client è risolto con precedenza: alias personalizzato → nickname → hostname → IP → MAC.
* **Trend Temporale & Monitoraggio SLA ISP:**
  * Grafico multilinea a doppio asse Y (Throughput WAN vs Ping) con periodo selezionabile (7 o 30 giorni).
  * Tabella KPI con picco download/upload, ping minimo e numero test condotti.
* **Centro Esportazione Dati Aperto (Data Export Center):**
  * Esportazione istantanea con 1 clic in formato CSV RFC 4180 o JSON formattato UTF-8 con header HTTP `Content-Disposition: attachment`.
  * 4 Dataset esportabili: `devices` (anagrafica e dettagli tecnici client), `speedtest` (storico WAN), `signal` (serie temporale RSSI dBm), `usage` (volumi dati consumati).

### 4.17 Telemetria Switching Hardware Layer 2 & Dispositivi Cablati (Issue #40 & #42)
* **Architettura Switching ASIC Hardware:** Nei router ed extender eero, le porte Ethernet LAN/WAN commutano i frame a livello Layer 2 (Data Link) direttamente nei circuiti ASIC hardware. La commutazione non passa attraverso il demone software per-client o la CPU locale.
* **Assenza di Contatori Realtime nel Kernel eero:** A differenza dei client Wi-Fi (dove il sottosistema wireless 802.11 traccia frame e byte per ciascuna associazione radio), il kernel Linux degli apparati eero non espone contatori di byte/secondo o throughput istantaneo per le interfacce cablate.
* **Chiarimento Abbonamento eero Plus:** Nemmeno con una sottoscrizione eero Plus attiva sono disponibili contatori in tempo reale per apparati cablati nelle API del router (le statistiche mostrate dall'app ufficiale eero derivano da aggregazioni periodiche asincrone a blocchi temporali su server cloud AWS). Tutti i disclaimer fuorvianti che richiedevano l'abbonamento Plus sono stati rimossi.
* **Rappresentazione Accurata nella UI:** La dashboard espone il valore trasparente `↓ — / ↑ — (Cablato)` (o `(Wired)` in inglese) e include tooltip e popover esplicativi sulla natura hardware della commutazione.

### 4.18 Community Hall of Fame & Crediti Open Source
* **Riconoscimento Contributi Community:** Nel modale *About & Crediti*, una sezione dedicata con badge *Hall of Fame* riconosce gli utenti di GitHub e Reddit che hanno fornito proposte di feature, issue, PR e feedback tecnici:
  * `@todddube`: PR #107 (Vista a Schede Dispositivi, dettagli modificabili e immagini ufficiali prodotti eero), PR #138 (toolbar Dispositivi responsive e miglioramenti sidebar), PR #139 (overlay di manutenzione avvio/SQLite #117), PR #140 & #146 (IP pubblico WAN & rilevamento Double-NAT/CGNAT #115, source `BUILD_NUMBER` su `main`), PR #148 (fix cookie di sessione scaduti e consistenza header Bearer), PR #149 & #150 (fix salvataggio toggle Echo Built-in con `fetchOverview()` e test statico metodi frontend #135), PR #66 & #141 (template Synology DSM 7.2+ e Task Scheduler auto-update #121), PR #78/#79/#94/#95 (parità completa traduzioni, rimozione FOUT e impilamento compatto banda/canale), PR #75–#77, co-autore Issue #70 (idempotenza Daily Digest) e Issue #71 (Bufferbloat rating).
  * `@onefish2`: Prioritizzazione subnet LAN fisica eero per host multi-IP (Docker/Podman bridge), pruning atomico lease obsoleti Pi-hole v6 e switch esclusione DNS per singolo client (Issue #72).
  * `@mrtekkid`: Compattazione selettiva incrementale multi-tier retention worker, taglio del 99.4% dell'overhead CPU, indici B-tree su espressioni temporali e parsing bitrate per stringhe con unità (Issue #73).
  * `@tekzer0`: Parsing universale account eero API (array, dict, chiavi singolari), fallback su `EERO_NETWORK_ID` e banner informativo zero-reti guidato (Issue #69).
  * `@XprofQ`: Risoluzione bug calcolo e visualizzazione badge Bufferbloat WAN e localizzazione rating (Issue #71), più 11 rifiniture UI/UX su icone, wrapping WAN e nomi troncati (Issue #84).
  * `@SecurityJon`: Rilevamento permessi di sessione e gestione read-only con App Password su Pi-hole v6 (Issue #132), preservazione integrale record DNS locali personalizzati durante il sync (Issue #134), risoluzione accurata nickname/nomi personalizzati in Top Bandwidth Hogs (Issue #133) e verifica direzione download/upload client (Issue #144).
  * `@markharrison`: Rilevamento nodi extender Amazon Echo "eero Built-in", risoluzione stato standby e toggle manuale di persistenza (#96, #135), più miglioramenti tracker offline e telemetria live MQTT Home Assistant (#92, #104).
  * `@rvs007`: Controlli UI notifiche Pushover & Discord (#100), segnalazione anomalie direzionali traffico (#144) e proposta telemetria radio Wi-Fi per nodo (#145).
  * `@Huyvux12`: Calcolo delta resiliente `counter_delta()` per prevenire falsi reset dei consumi da jitter di telemetria (#136, PR #137).
  * `@RowdyAtl`: Scoperta del jitter/falsi reset nei contatori di traffico (#136), analisi del calcolo `counter_delta()` su 24h, ranking per delta di periodo, filtro `< 1 KB` e verifica empirica della direzione Download/Upload lato client (#151).
  * `@jpatchMC`: Multi-DNS Sync UI, IPv6 SLAAC Pruning, telemetria Layer 2 (#16, #21, #23, #31, #36, #40, #42), visibilità e ricerca indirizzi IPv6 (#43), Reverse Client Enrichment ULA via NDP (#57, #65), Local Asset Bundling 100% Offline (#58) e fix tabella Dispositivi Firefox / persistenza MQTT (#80, #81).
  * `@Hatton920`: Health Score Breakdown, velocità link PHY, stato nodi rebooting vs offline, sanitizzazione speedtest (#14, #15, #34, #35, #41) e serializzazione payload webhook (#85).
  * `@jimcampbell100`: Multi-Network Fleet Management (#22).
  * `@stevehoek`: Switch multi-rete (#37), localizzazione inglese Daily Digest (#38, #70), overlay di manutenzione (#117) e embed Homelab / Kiosk (#116).
  * `@DannyFeliz`: Layout responsive mobile/tablet (#27, #28, #29, #46), ordinamento "Recently Joined" e badge "NEW" (#60) e fix modale login 1Password (#142).
  * `@carbones73`: Telemetria rigorosa, accuratezza canali 5 GHz UNII-3 vs 6 GHz, isolamento sessioni live da demo, stabilizzazione drift simulatore ed elezione deterministica Primary Gateway (#47, #48, #49, #50, #51, #52, #53); Security Advisories GHSA (hardening CORS/CSRF, sanitizzazione password Wi-Fi, switch documentazione interattiva `API_DOCS`, permessi `0600` per `session.json`, autorizzazione Multi-DNS, verifica TLS sicura e enforcement `REQUIRE_LOCAL_AUTH`).
  * `@WillFulmer`: Generazione QR Code standard Wi-Fi per reti ospiti aperte senza password (#63), trasparenza canali di recapito Daily Digest (#64), personalizzazione colonne tabella client (#60) e check integrità database SQLite con backup a caldo `VACUUM INTO` (#74).
  * `@jonmacdonald`: Risoluzione lock contention SQLite, concorrenza asincrona con busy timeout a 60s (#62) ed elezione switch gateway in topologie complesse (#26).
  * *Bug Hunters & Tester:* `@BaRaD5` (cache DNS locale, IP pubblico WAN & DNS stantii Bridge Mode #115), `@davidpshaw` (Amazon OAuth2 PKCE #93), `@le0-o0o` (Firewall IPv6 & Ntfy #90), `@ncolon` e `@tef67` (elezione gateway Bridge Mode #105, #129), `@richlilly2004` (Pi-hole RFC 1123 #83 & PR Apprise #111), `@phutmacher` (elezione gateway), `@txrangersxx` (network ID resolver), `@nextlevel2023` (feedback login Amazon) e `u/djbills` (isolamento tag Docker Hub).
* **Tassonomia Giuridica Standard:** Per tutelare pienamente la paternità intellettuale, l'architettura e il copyright dell'applicazione in capo all'autore esclusivo (**Enrico Flammini**), tutti i collaboratori sono designati esclusivamente con lo status standard di **Contributor** e le sezioni intitolate **"Community Feature Proposals & Feedback"**, escludendo qualsiasi dicitura ("co-designer") suscettibile di fraintendimenti di titolarità.

### 4.19 Hardening di Sicurezza & Vulnerability Remediation (4 GHSA Advisories)
In risposta a 4 segnalazioni di sicurezza GitHub Security Advisory (remediation sviluppata con la collaborazione di `@carbones73`), la suite include:
1. **Protezione Cross-Origin (CORS) & Middleware Anti-CSRF (GHSA-jgpm-8wqq-cchm):** Chiusura di `allow_origins=["*"]`. Il supporto CORS è disabilitato di default e attivabile tramite `CORS_ORIGINS`. Un middleware dedicato ispeziona `Sec-Fetch-Site` e blocca con `HTTP 403 Forbidden` qualsiasi richiesta mutante (POST, PUT, PATCH, DELETE) cross-site non autorizzata dal browser.
2. **Sanitizzazione Password Wi-Fi dall'Overview di Rete (GHSA-8fm4-wcq4-ch2p):** Prima che i dettagli di rete entrino nella RAM cache del poller, la funzione `_without_wifi_passwords()` rimuove ricorsivamente tutte le chiavi contenenti password (`password`, `passphrase`, `psk`, `network_key`, `wpa_key`, `pppoe_password`). Gli endpoint pubblici `/api/network/overview` e `/api/network/refresh` non espongono mai le credenziali Wi-Fi. La password ospiti rimane accessibile esclusivamente dall'endpoint dedicato `GET /api/network/guest` per il QR code e la modifica protetta.
3. **Toggle Documentazione Interattiva API_DOCS (GHSA-f9xp-vqq6-f6r4):** Le interfacce FastAPI `/docs`, `/redoc` e `/openapi.json` sono disattivate di default per evitare l'esposizione di console di esecuzione non autenticate. Possono essere abilitate esplicitamente con `API_DOCS=true` nel file `.env`.
4. **Permessi File Restrittivi 0600 su session.json (GHSA-pqh9-q8vm-x9mh):** Il token di sessione 2FA viene salvato in `data/session.json` impostando la modalità `0o600` (`fchmod` prima del troncamento del file), prevenendo l'accesso al token da parte di altri account locali sull'host.

### 4.20 Visibilità & Ricerca Indirizzi IPv6 Dispositivi (Issue #43)
*(Richiesta da GitHub Issue #43 - @jpatchMC)*
* **Esposizione Dual-Stack Integrale:** La pipeline di estrazione e normalizzazione in `eero_client.py` rileva ed espone sia gli indirizzi IPv6 instradabili Global Unicast / SLAAC (`ipv6_addresses`), sia gli indirizzi di collegamento locale Link-Local `fe80::` (`ipv6_link_local`), unificandoli nella collezione `ipv6_all`.
* **Isolamento Risoluzione DNS:** Gli indirizzi Link-Local non instradabili (`fe80:...`) restano rigorosamente esclusi dal payload sincronizzato verso AdGuard Home (`ids`), preservando la stabilità del resolver DNS e rispettando il flag `drop_ipv6`.
* **Ricerca Istantanea per IPv6:** Il filtro reattivo della tabella dispositivi in `app.js` esegue il matching dinamico su prefissi, singoli ottetti o indirizzi IPv6 completi.
* **Badge Discreto & Tooltip:** Badge visivo compatto `IPv6` nella tabella client con tooltip al passaggio del mouse contenente l'elenco completo degli indirizzi.
* **Box Dedicato con Copia Rapida:** Scheda Generale del modale dispositivo con conteggio indirizzi, categorizzazione visiva (*SLAAC / Global* vs *Link-Local*) e pulsante rapido di copia negli appunti con feedback visivo (`copyToClipboard`).

### 4.21 System Monitoring & Live Log Viewer Console (v1.6.0)
* **Buffer Circolare RAM a Zero I/O:** `LogService` mantiene in memoria un ring buffer (`collections.deque`) da 1.000 a 10.000 record con lock asincrono thread-safe per servire le interrogazioni della UI in **0 ms** senza impattare il disco.
* **Persistenza Selettiva SQLite:** Salvataggio asincrono batch dei record di log nella tabella `system_logs` di `metrics.db`.
* **Criteri di Retention Integrati:** Configurazione flessibile per giorni (`LOG_RETENTION_DAYS`, default: 7 giorni) o conteggio massimo righe (`LOG_MAX_ENTRIES`, default: 5.000 righe). Il worker periodico `RetentionWorker` esegue automaticamente la pulizia a ogni ciclo senza bloccare le altre operazioni del database.
* **Switch Dinamico a Caldo del Log Level:** Possibilità di modificare al volo il livello di cattura (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`) dall'interfaccia o via REST (`POST /api/system/logs/config`) senza riavviare il container Docker.
* **Console UI Interattiva (Card 7 in Controlli):**
  * Console in stile terminale con font monospace, timestamp precisi e color-coding semantico (blu per INFO, ambra per WARNING, rosso per ERROR, viola per DEBUG).
  * Auto-refresh a frequenza personalizzabile (2s, 5s, 10s, disattivato) con indicatore di stato e contatore record.
  * Filtro per livello minimo e barra di ricerca full-text istantanea.
  * Download del file di log grezzo formattato RFC-5424 (`/api/system/logs/download`) con timestamp nel nome file.
  * Modale di sicurezza a 2 passaggi con conferma per lo svuotamento chirurgico dei log memorizzati (`DELETE /api/system/logs/clear`).

### 4.22 Homelab & Home Automation: MQTT & Home Assistant Auto-Discovery (v1.6.0)
* **Client MQTT Asincrono Resiliente (`aiomqtt` / `paho-mqtt`):** Connessione verso qualsiasi broker locale o cloud (es. Mosquitto, EMQX) con riconnessione automatica con backoff esponenziale in caso di caduta temporanea del broker.
* **Home Assistant MQTT Auto-Discovery:** Pubblicazione automatica dei payload JSON di autoconfigurazione sul prefisso standard (default: `homeassistant/sensor/...`) all'avvio e ad ogni cambio rete.
* **Entità Registrate su Home Assistant:**
  * Sensori di stato WAN: Download Speed, Upload Speed, Ping Gateway, IP Pubblico, Uptime rete.
  * Sensori per Nodi Mesh eero: Connettività nodo, backhaul (cablato/wireless), IP nodo, modello hardware e versione firmware.
  * Sensori aggregati: Numero client online, dispositivi per frequenza (2.4/5/6 GHz, Ethernet), Health Score globale di rete.
* **Telemetria Periodica & Event-Driven:** Invio telemetria a ogni ciclo del poller (`POLL_INTERVAL`), sincronizzato con gli stati di standby e riavvio.

### 4.23 Metriche Native Prometheus & Dashboard Grafana Ufficiale (v1.6.0)
* **Endpoint Root & API Prometheus:** Esposizione del formato ufficiale OpenMetrics su `GET /metrics` e `GET /api/metrics/prometheus` con `Content-Type: text/plain; version=0.0.4; charset=utf-8`.
* **Metriche Esportate (Gauges e Counters):**
  * `eero_network_health_score`: Punteggio di salute complessivo calcolato a 4 pilastri.
  * `eero_wan_status` & `eero_wan_ip_info`: Stato di connessione Internet e metadati ISP.
  * `eero_speedtest_download_mbps`, `eero_speedtest_upload_mbps`, `eero_speedtest_ping_ms`: Ultimi valori certificati dal gateway hardware.
  * `eero_devices_total`, `eero_devices_online`, `eero_devices_wired`, `eero_devices_guest`: Censimento dispositivi per tipologia.
  * `eero_devices_by_band{band="2.4ghz|5ghz|6ghz"}`: Client distribuiti sulle singole frequenze radio.
  * `eero_mesh_node_status{serial="...", model="..."}`: Stato operativo di ciascun access point mesh.
  * `eero_device_bandwidth_mbps{mac="...", name="..."}`: Throughput istantaneo dei singoli client monitorati.
* **Dashboard Grafana Pre-Configurata (`deploy/grafana/eero_dashboard.json`):**
  * 13 pannelli pronti all'uso divisi in sezioni logiche: Stato WAN & SLA Gateway, Mesh Topology & Node Health, Client Inventory & Band Distribution, Top Bandwidth Hogs & Live Gauges.

### 4.24 Multi-Channel Notification Dispatcher & Allarmi Specializzati (v1.6.0)
* **Nuovi Canali di Notifica Integrati:**
  * **Discord Webhooks:** Notifiche ricche con formattazione Embed, avatar del bot, timestamp ISO e bordi colorati in base alla gravità dell'evento (verde per ripristini, arancione per warning, rosso per emergenze).
  * **Pushover API:** Notifiche push ad alta priorità verso smartphone, smartwatch e desktop, con supporto per parametri `priority` e suoni di avviso personalizzati.
* **Nuovi Allarmi Intelligenti Specializzati:**
  1. **Low Wi-Fi Signal Threshold:** Avviso immediato quando un dispositivo critico registra una degradazione prolungata dell'RSSI al di sotto della soglia impostata (es. < -80 dBm).
  2. **ISP Speedtest Degradation Alert:** Notifica automatica se la velocità WAN scende sotto una soglia critica definita rispetto al contratto dell'utente.
  3. **IP Conflict / Duplicate Lease Warning:** Rilevamento preventivo di conflitti di indirizzi IP statici o leasing sovrapposti.
  4. **Mesh Node Offline Alert:** Notifica tempestiva in caso di disconnessione o caduta di un nodo mesh secondario con identificazione del seriale e della posizione.

### 4.25 Reverse Client Enrichment IPv6 ULA & Neighbor Discovery (v1.6.0 - Issue #57)
* **Contesto Architetturale & Causa Radice:**
  Nelle reti dual-stack IPv6 con server DNS locale (AdGuard Home, Pi-hole), i client interrogano il DNS locale tramite il loro indirizzo ULA (*Unique Local Address*, `fd00::/8`). Poiché questo traffico è confinato a livello switch/mesh Layer 2 e non viene instradato sulla WAN, il cloud eero non ha visibilità su tali indirizzi ULA e non li include nel payload `get_devices()`.
* **Meccanismo di Risoluzione a 2 Vie:**
  1. **Active Probe & Pull Scanner:** Il modulo `enrichment_service.py` interroga periodicamente AdGuard Home (`/control/clients`), identifica gli indirizzi orfani in `auto_clients`, invia un probe ICMPv6 asincrono non invasivo e ispeziona la tabella di vicinato del kernel (`ip -6 neigh`) per risolvere il MAC address fisico associato.
  2. **Ingestion REST API Universale (`POST /api/network/enrichment/neighbors`):** Permette a qualsiasi script cron, demone o agent esterno in esecuzione sull'host del server DNS di inviare le coppie `[{"ip": "...", "mac": "..."}]` direttamente alla dashboard, garantendo compatibilità anche con container Docker isolati.
* **Full-Circle DNS Sync:**
  Gli indirizzi ULA scoperti vengono memorizzati nella tabella persistente `device_discovered_ips` e fusi nel modello del dispositivo. Al ciclo successivo di sincronizzazione DNS verso AdGuard, il client ufficiale acquisisce l'indirizzo ULA nei suoi identificatori `ids`, eliminando automaticamente i client orfani/anonimi su AdGuard.
* **Interfaccia Utente:**
  Nel modale del dispositivo (`#deviceModal`), gli ULA scoperti via rete mostrano il badge fucsia/ametista `ULA (NDP / AdGuard)` con tooltip esplicativo, differenziandosi dagli indirizzi nativi comunicati dal cloud.

### 4.26 Local Asset Bundling & Resilienza 100% Offline (v1.6.0 - Issue #58)
* **Motivazione & Offline-First Philosophy (@jpatchMC):**
  Nei casi di interruzione della connettività Internet/WAN (blackout ISP o disconnessione gateway), una dashboard per il monitoraggio della rete locale LAN deve continuare a funzionare ininterrottamente. Nelle versioni precedenti, il caricamento di risorse UI da CDN esterne (`cdn.tailwindcss.com`, `cdn.jsdelivr.net`, `fonts.googleapis.com`) causava blocchi visivi, fallback di rendering o mancata esecuzione degli script Alpine/Chart.js in assenza di WAN.
* **Vendoring Locale Completo (`app/static/vendor/`):**
  Tutte le librerie frontend esterne sono ora pacchettizzate e distribuite direttamente dal web server FastAPI interno:
  * `tailwind.min.js`: Motore Tailwind standalone per styling e design system Fluent.
  * `alpine.min.js`: Framework reattivo UI per gestione stato, drawer, modali e filtri.
  * `chart.umd.min.js`: Libreria di rendering grafici per telemetria real-time e storici.
  * `lucide.min.js`: Icon set vettoriale moderno.
* **Self-Hosting Locale Font WOFF2 (`app/static/fonts/` & `fonts.css`):**
  Tutti i pesi necessari per i font di sistema **Inter** (300, 400, 500, 600, 700, 800) e **JetBrains Mono** (400, 500, 600) sono scaricati localmente come file WOFF2 ad alta efficienza di compressione e serviti con regole `@font-face` relative da `/static/css/fonts.css`.
* **Integrazione PWA & Service Worker (`app/static/sw.js`):**
  Tutti gli asset vendor e font locali sono inseriti nella lista `STATIC_ASSETS` pre-cacheata dal Service Worker PWA all'installazione, garantendo avvio istantaneo da cache locale e 0 chiamate WAN verso l'esterno.

### 4.27 Ordinamento "Recently Joined" & Badge "NEW" (v1.6.0 - Issue #60)
* **Contesto & Risoluzione Necessità Utente (@DannyFeliz):**
  Nelle reti mesh domestiche e aziendali con decine o centinaia di dispositivi, individuare rapidamente un nuovo dispositivo appena connesso (es. console, ospite, IoT appena installato) risultava disagevole senza poter ordinare cronologicamente per momento di primo ingresso in rete.
* **Integrazione Backend (`poller.py` & `/api/devices`):**
  Il background poller associa a ciascun dispositivo il rispettivo timestamp `first_seen` memorizzato nella tabella SQLite `known_devices`. Calcola inoltre in memoria i flag booleani:
  * `is_new`: `True` se il primo accesso è avvenuto negli ultimi 7 giorni.
  * `is_new_24h`: `True` se il primo accesso è avvenuto nelle ultime 24 ore.
  L'endpoint `/api/devices` supporta i parametri query `sort_by=first_seen_desc`, `sort_by=first_seen_asc` e `is_new_only=true`.
* **Esperienza Utente & UI Control:**
  1. **Menu Ordinamento Unificato:** Dropdown di ordinamento rapido integrato nella griglia della toolbar secondaria desktop e nei filtri veloci mobile, con opzione dedicata *"Primo Accesso / Più Recenti"*.
  2. **Badge Visivo "NEW":** Badge compatto verde smeraldo con indicatore a pulsazione visiva sia nella colonna dispositivo della tabella desktop sia nelle schede card mobile.
  3. **Filtro Categoria "Nuovi":** Pill rapida con indicatore cromatico verde per visualizzare esclusivamente i dispositivi rilevati di recente.
  4. **Ispezione Modale Dettagliata:** Nel `#deviceModal` (tab Generale), un blocco informativo dedicato mostra la data e ora esatta del primo rilevamento del dispositivo sulla rete mesh.

### 4.28 Concorrenza SQLite WAL, Busy Timeout & Transazioni Atomiche (v1.6.0 - Issue #62)
* **Contesto & Causa Radice (@jonmacdonald):**
  Nei deployment Docker sotto carichi elevati (polling ad alta frequenza, scritture concorrenti di telemetria RSSI, throughput e log applicativi), le chiamate concorrenti a SQLite generavano sporadicamente l'eccezione `sqlite3.OperationalError: database is locked`, oltre a generare messaggi di errore non tracciati a `stderr` (`Task exception was never retrieved`) quando task in background venivano lanciati con `asyncio.create_task` senza gestione errori.
* **Architettura di Serializzazione e Resilienza:**
  1. **Semaforo di Scrittura `_write_lock`:** In `DBService` (`app/services/db.py`), tutte le transazioni di scrittura concorrenti vengono serializzate tramite `asyncio.Lock()`, azzerando il rischio di collisione scritture tra thread asincroni.
  2. **Configurazione Connessione & Pragmi WAL:** Il timeout di connessione di `aiosqlite.connect(...)` è elevato a 60.0 secondi, con esecuzione preventiva dei pragmi `PRAGMA journal_mode = WAL;`, `PRAGMA busy_timeout = 60000;` e `PRAGMA synchronous = NORMAL;` su ogni connessione del pool.
  3. **Sequential Poller Execution:** Nel ciclo del poller (`poller.py`), i compiti di campionamento e persistenza storici vengono eseguiti sequenzialmente con blocchi `try/except` protetti, prevenendo task pendenti o eccezioni non intercettate.

### 4.29 QR Code Wi-Fi Ospiti per Reti Aperte (WPA:nopass) & Gestione Stato (v1.6.0 - Issue #63)
* **Contesto & Requisito Utente (@WillFulmer):**
  Nelle reti eero con rete Ospiti abilitata ma priva di password di protezione (rete aperta pubblica o per visitatori), il generatore QR Code falliva o sollevava eccezione richiedendo obbligatoriamente una chiave WPA. Inoltre, quando la rete ospiti era disabilitata, veniva comunque generato un QR Code non valido.
* **Risoluzione & Standard ZXing / Wi-Fi Alliance:**
  1. **Sintassi Universale Reti Aperte:** Il servizio `qrcode_gen.py` genera ora la stringa standard `WIFI:S:<SSID>;T:nopass;H:<hidden>;;` quando il parametro password è vuoto o non impostato.
  2. **Gestione Stato Rete Ospiti Disabilitata:** Se la rete ospiti è spenta dall'app o dalla dashboard, la UI nasconde il codice e mostra un messaggio contestuale localizzato (`guests_page.qr_not_available`) con avviso per l'amministratore.
  3. **Copia Credenziali e Feedback Visivo:** Il pulsante di copia negli appunti e i toast informativi indicano esplicitamente lo stato *"Rete aperta (senza password)"*.

### 4.30 Multi-Channel Daily Digest Delivery Transparency (v1.6.0 - Issue #64)
* **Contesto & Requisito Utente (@WillFulmer):**
  L'utente non aveva immediata visibilità visiva su quali canali di notifica (Telegram, Webhook, Discord, Pushover) fossero effettivamente abilitati e pronti a ricevere il report giornaliero serale *Daily Digest*.
* **Risoluzione UI & Trasparenza Recapito:**
  1. **Badge di Stato Canali Attivi:** Nella card *Daily Digest Report* in *Controlli & Ospiti*, sono visualizzati badge distintivi colorati per ciascun canale configurato e pronto (Telegram, Webhook, Discord, Pushover).
  2. **Avviso & Link Rapido di Configurazione:** Se nessun canale di notifica risulta configurato, la card espone un messaggio descrittivo con pulsante/link diretto che scorre all'istante l'utente alla sezione di configurazione notifiche.

### 4.31 Perfezionamento Discovery IPv6 ULA & Filtri Tabella Client (v1.6.0 - Issue #65)
* **Contesto & Causa Radice (@jpatchMC):**
  Su client dual-stack con lease DHCP locali su AdGuard Home, gli indirizzi IPv6 ULA scoperti via NDP venivano associati nel modello dati (`ipv6_ula` e `ipv6_addresses`) ma non sempre convergevano in `ipv6_all`, causando la mancata visualizzazione all'interno della modale `#deviceModal` e rendendo impossibile la ricerca testuale nella tabella dispositivi.
* **Risoluzione & Auto-Pruning:**
  1. **Fallback Resiliente Modale:** Nel rendering del modale client, il template itera su `ipv6_all || ipv6_addresses || [ipv6]`, garantendo la visualizzazione completa di tutti gli indirizzi noti o scoperti.
  2. **Badge Distintivo UI `ULA Enriched`:** Assegnazione del badge ametista/fucsia dedicato `ULA Enriched` sia nella modale dei dettagli, sia nella tabella/scheda principale dei dispositivi accanto all'indirizzo MAC.
  3. **Auto-Pruning Notturno degli Indirizzi Obsoleti:** Integrazione del metodo `cleanup_stale_discovered_ips(retention_days=30)` nel worker di manutenzione notturna programmata, rimuovendo automaticamente indirizzi transitori o dismessi dopo 30 giorni di inattività.

### 4.32 Local RBAC & Setup Wizard Iniziale Amministratore (v1.6.0)
* **Contesto & Obiettivo di Sicurezza:**
  Nelle precedenti versioni di sviluppo, le credenziali amministrative (`admin / admin`) erano hardcoded nei file o suggerite direttamente nella schermata di login, costituendo un rischio potenziale in installazioni esposte sulla LAN o reverse proxy.
* **Architettura Zero-Default Security & Onboarding:**
  1. **Setup Wizard al Primo Avvio:** All'apertura della dashboard, il frontend interroga l'endpoint `GET /api/auth/local/status`. Se non esiste alcun account registrato (`setup_required: true`), viene visualizzato automaticamente il modale a tutto schermo di configurazione iniziale che obbliga l'utente a scegliere il proprio username e una password robusta con conferma.
  2. **Rimozione Credenziali Predefinite:** Eliminati tutti i default visibili e placeholder nella UI (`admin / admin`).
  3. **Endpoint di Inizializzazione Protetto (`POST /api/auth/local/setup`):** Consente la creazione del primo utente amministratore solo ed esclusivamente se nessun utente è presente nel database. Chiamate successive ricevono `400 Bad Request` per prevenire attacchi di re-inizializzazione.
  4. **Supporto Headless / Automazioni Docker:** È possibile pre-configurare le variabili d'ambiente `ADMIN_USER` e `ADMIN_PASSWORD` nel file `.env` o `docker-compose.yml`. Al boot, l'applicazione crea automaticamente l'account amministratore bypassando il wizard per deploy non presidiati.
### 4.33 Prioritizzazione IPv4 LAN Subnet & Pruning Pi-hole v6 (v1.6.1 - Issue #72)
* **Prioritizzazione Subnet LAN per Host Multi-Indirizzo:**
  Risolto il problema per cui host Linux con bridge container (Docker/Podman `172.17.x.x`, `172.24.x.x`) venivano associati a IP virtuali non raggiungibili. Algoritmo a 5 livelli di priorità in `_sort_ipv4_candidates`: preferenza assoluta all'IP appartenente alla subnet LAN fisica eero (desunta dinamicamente da gateway e netmask) e deprioritizzazione dei bridge container terminanti in `.1`.
* **Pruning Record Obsoleti Pi-hole v6 (REST API PATCH):**
  Se `prune_stale_ips` è attivo, la sincronizzazione atomica rimuove vecchi lease e record obsoleti appartenenti alla zona gestita (es. `.lan`), preservando al 100% i record DNS personalizzati e unmanaged aggiunti manualmente dall'utente.
* **Toggle Esclusione Singolo Dispositivo:**
  Colonna persistente `dns_sync_excluded` in `device_metadata` con switch rapido nella scheda dettaglio apparato (`#deviceDetailModal`), escludendo selettivamente i client dalla sincronizzazione DNS.

### 4.34 Rilevamento Reti Robusto, Fallback EERO_NETWORK_ID e Guida Zero-Reti (v1.6.1 - Issue #69)
* **Parsing Universale Payload eero API:**
  Supporto per risposte singolari o atipiche (`network`, `networks`, `shared_networks`, array raw o dizionari indicizzati per ID) senza eccezioni.
* **Fallback Variabile d'Ambiente (`EERO_NETWORK_ID`):**
  Se l'account eero autenticato non restituisce alcuna rete dall'endpoint, il sistema attiva il fallback su `EERO_NETWORK_ID` consentendo il monitoraggio anche per account con permessi delegati o limitati.
* **Isolamento Dati Demo da Sessioni Reali:**
  Garantito che in caso di sessione reale con 0 reti scoperte non vengano mai caricati apparati demo fittizi a tutela dell'integrità del database.
* **Banner Guida "Nessuna Rete Rilevata":**
  Banner informativo reattivo con pulsanti rapidi "Riprova Sincronizzazione" e "Cambia Account", con categorie di fallback difensive in Alpine.js.

### 4.35 Scheduler Daily Digest Idempotente ai Riavvii Container (v1.6.1 - Issue #70)
* **Guardia Persistente su SQLite (`last_daily_digest_date`):**
  Prevenzione dello spam di notifiche duplicate ai riavvii del container tramite registrazione permanente della data di invio nella tabella `app_settings`.
* **Orario di Invio Flessibile & Timezone (`DAILY_DIGEST_HOUR` e `TZ`):**
  Configurazione da ambiente o da interfaccia utente dell'orario desiderato (00:00 - 23:00, default 21:00) con risoluzione temporale `_get_local_now()` compatibile con `zoneinfo`.

### 4.36 Risoluzione Bug Bufferbloat WAN & Localizzazione Abbreviazioni Durata (v1.6.1 - Issue #71)
* **Riconoscimento Metriche Bufferbloat Frontend:**
  `getBufferbloatGrade()` in `app.js` riconosce prioritariamente `st.bufferbloat_grade`, `st.ping_under_load` e `st.bufferbloat_delta_ms` memorizzati in SQLite e arricchiti in RAM cache dal poller, risolvendo il falso positivo `"n/a Non Disponibile"`.
* **Localizzazione Bilingue Rating e Abbreviazioni Durata:**
  Valutazioni tradotte dinamicamente in base alla lingua (IT/EN) e abbreviazioni responsive nei pulsanti di retention (`7d`/`7gg`, `15d`/`15gg`, `1mo`/`1m`).

### 4.37 Compattazione Selettiva Multi-Tier, Indici Timestamp & Parsing Bitrate (v1.6.1 - Issue #73, #74)
* **Compattazione Incrementale Selettiva:**
  Elaborazione circoscritta alle sole ore non ancora aggregate in `device_usage_hourly` e `device_signal_hourly` (riduzione CPU del 99.4%).
* **Indici di Espressione su Timestamp & Parser Bitrate Universale:**
  Indici B-tree su espressione pulita `replace(replace(timestamp, 'T', ' '), 'Z', '')` e helper `parse_bitrate_float()` per gestire formati con unità (`Mbps`, `MBit/s`, `Gbps`).
* **Verifica Integrità & Backup Deframmentato Atomico a Caldo:**
  Endpoint `GET /api/system/database/integrity` e `POST /api/system/database/backup` basato su `VACUUM INTO`.

### 4.38 Bilinguismo Completo Impostazioni, Modali & Prevenzione FOUT (v1.6.1 - PR #78, #75, #76, #77)
*(Contributo Community — PR #78, #75, #76, #77 - @todddube)*
* **Traduzione Integrale Schede e Modali Impostazioni (IT/EN):**
  Risolto il rendering di stringhe hardcoded in italiano nelle sezioni Controlli, Gestione Utenti RBAC, Backup Database, Esportazione Dati e Aggiornamenti. Tutte le modali di sistema (Gateway MQTT & Home Assistant Discovery, Schedulazioni Orarie, Pulizia Log e Aggiornamento Container Docker) passano ora per chiavi strutturate con parità assoluta al 100% tra `en.json` e `it.json` (974 chiavi ciascuno).
* **Eliminazione degli Operatori Ternari Inline:**
  Sostituiti tutti i costrutti inline `currentLanguage === 'it'` sparsi nell'HTML con chiavi dedicate e interpolazione nativa dei parametri dinamici (`version`, `minutes`, `time`).
* **Prevenzione del Flash dei Testi Non Tradotti (FOUT / Loading Flash):**
  Introdotta la classe transitoria `body.i18n-pending` (`visibility: hidden`) applicata al tag `<body>` e rimossa all'istante non appena il payload delle traduzioni JSON è caricato via `setLanguage()`. Integrato un fallback CSS automatico a 4 secondi (`animation: i18n-reveal`) che sblocca la visibilità della pagina in caso di timeout della rete o mancato caricamento dei file di lingua.
* **Risoluzione Flash Modale Login all'Avvio (PR #75):**
  Eliminato il lampo visivo del form di login eero al ricaricamento della pagina grazie al pre-caricamento di `initial_authenticated` e alla direttiva Alpine.js `[x-cloak]`.
* **Abbreviazioni Durata Dinamiche nei Controlli di Retention:**
  Sostituzione dei badge statici nei pulsanti di retention log con espressioni reattive alla lingua attiva: `7d`, `15d`, `1mo` in inglese; `7gg`, `15gg`, `1m` in italiano.

### 4.39 Personalizzazione Colonne Tabella Dispositivi & Densità UI (v1.6.1 - Issue #60)
*(Richiesta da GitHub Issue #60 - @WillFulmer)*
* **Menu Selettore Colonne Dinamico (Column Visibility Dropdown):**
  Pulsante dedicato nella barra degli strumenti della tabella dispositivi con badge conteggio attivo (`7/8`) che apre un elenco di checkbox Fluent per mostrare o nascondere a piacimento le singole colonne:
  * *Indirizzo IP & MAC* (`address`)
  * *Profilo / Utente* (`profile`)
  * *Nodo Mesh di Connessione* (`node`)
  * *Banda & Connessione (Wi-Fi 2.4/5/6 GHz, Ethernet)* (`band`)
  * *Qualità Segnale & PHY Link Speed* (`signal`)
  * *Velocità e traffico cumulativo (DL / UL)* (`traffic`)
  * *Primo Accesso (`Joined / First Seen` con ordinamento e date relative)*
  * *Stato Connessione (Online / Offline)* (`status`)
  *(Le colonne identificative Nome apparato e Menu Azioni rimangono fisse e protette).*
* **Persistenza Locale delle Preferenze (`localStorage`):**
  Salvataggio automatico immediato in `localStorage` (`eero_device_columns`) per mantenere l'impostazione visiva tra sessioni e ricaricamenti pagina, con pulsante rapido di ripristino valori predefiniti (*Reset / Ripristina*).
* **Layout Tabella Adattivo & Responsive:**
  Adattamento dinamico del layout CSS e ricalcolo automatico del `colspan` sulle righe vuote o messaggi di nessun dispositivo trovato.

### 4.40 Pannello Visuale Configurazione MQTT, Home Assistant Discovery & Hot-Reload (v1.6.1)
* **Gestione Broker MQTT & Home Assistant Discovery In-App:**
  Card e modale dedicati per configurare i parametri del broker MQTT direttamente dal browser, senza necessità di editare manualmente variabili d'ambiente o file `docker-compose.yml`:
  * Toggle client MQTT (`mqtt_enabled`)
  * Host broker (IP/Hostname Mosquitto o Home Assistant) e porta TCP (default `1883`)
  * Credenziali di autenticazione opzionali (Username / Password con campo oscurabile)
  * Prefisso Base Topic (default `eero`)
  * Switch Home Assistant MQTT Discovery (`mqtt_discovery_enabled`) e prefisso discovery (default `homeassistant`)
  * Intervallo di pubblicazione telemetria (default `60s`)
* **Test Connessione Broker in Tempo Reale:**
  Pulsante *"Test Connessione"* collegato all'endpoint `POST /api/automations/mqtt/test` per verificare la raggiungibilità e autenticazione del broker in tempo reale (anche con parametri non ancora salvati nel form).
* **Persistenza su Database & Hot-Reload a Caldo:**
  Salvataggio dei parametri in SQLite via `POST /api/automations/mqtt/config` e ricaricamento istantaneo a caldo del servizio asincrono `mqtt_service` senza riavviare il container Docker.

### 4.41 Hardening Docker Multi-Stage Alpine Linux & Utente Non-Root (v1.6.1)
* **Migrazione Base Image ad Alpine Linux Multi-Stage (`python:3.12-alpine`):**
  Adozione dell'architettura Multi-Stage Build nel `Dockerfile`:
  * **Stage 1 (Builder):** Isolamento degli strumenti di compilazione C (`gcc`, `musl-dev`, `python3-dev`, `libffi-dev`) ed installazione delle dipendenze in virtualenv `/opt/venv`.
  * **Stage 2 (Runner):** Immagine runtime finale contenente esclusivamente runtime essenziali (`curl`, `tzdata`, `ca-certificates`, `libjpeg-turbo`, `zlib`), escludendo header, compilatori e package manager di compilazione.
* **Riduzione Dimensioni Container (-68%):**
  Passaggio da un peso immagine Debian slim di ~200MB a ~65MB su Alpine Linux, velocizzando i tempi di pull e riducendo l'impronta di memoria su NAS e microcontrollori.
* **Esecuzione con Utente Non-Root (Principle of Least Privilege):**
  Creazione dell'utente non privilegiato `appuser:appgroup` (UID/GID 10001) e assegnazione rigorosa della proprietà dei volumi `/app/data`, impedendo privilege escalation verso il sistema operativo host.
* **Azzeramento Vulnerabilità (0 Critical, 0 High) & Aqua Trivy CI/CD:**
  Eliminazione delle 85 vulnerabilità Debian (2 Critical, 17 High, 10 Medium, 56 Low), attestando l'immagine a zero falle note con audit automatizzato `Aqua Security Trivy Action` ad ogni push su GitHub Actions.

### 4.42 Template Ufficiale Synology DSM 7.2+ Container Manager (v1.6.1 - PR #66)
* **Template Pronto all'Uso per Synology NAS:**
  File [`docker-compose.yml`](deploy/synology/docker-compose.yml) ottimizzato specificamente per Synology Container Manager su DSM 7.2+.
* **Bind Mount Compatibile con Hyper Backup:**
  Mappatura del volume `/volume1/docker/eero-dashboard/data` con permessi preconfigurati per consentire il backup automatico e incrementale tramite Synology Hyper Backup.
* **Guida Completa di Deploy:**
  Documentazione passo-passo inclusa in `deploy/synology/README.md` con istruzioni per configurazione porte, variabili d'ambiente e procedura di aggiornamento a zero downtime tramite *Azione → Compila*.

### 4.43 Parità Traduzioni, RFC 1123, MQTT, Firefox & Webhook Isolation (v1.6.2)
* **Parità Completa Traduzioni Frontend & Backend (PR #79 - @todddube):**
  100% di parità tra i cataloghi linguistici: 457 chiavi backend e 1051 chiavi frontend in `en.json` e `it.json` con audit automatizzato in CI/CD.
* **Sanificazione Hostname RFC 1123 per Pi-hole v6 (Issue #83 - @richlilly2004):**
  Sanificazione conforme a RFC 1123 (`_sanitize_dns_hostname` in `dns_manager.py`) per evitare che caratteri speciali (parentesi, apostrofi) provochino il rigetto a cascata (HTTP 400) del payload atomico `PATCH /api/config` su Pi-hole v6. Rimozione inoltre delle chiamate 404 ridondanti a `/port_forwards`.
* **Persistenza & Caricamento Resiliente Configurazione MQTT (Issue #81 - @jpatchMC):**
  Esposizione simultanea dell'oggetto `config` e delle chiavi root su `/api/automations/mqtt/config`, supporto bi-direzionale alias per `discovery_prefix` / `homeassistant_prefix` e destrutturazione difensiva in `app.js`.
* **Risoluzione Glitch Rendering Tabella su Firefox (Issue #80 - @jpatchMC):**
  Eliminazione del blocco `<colgroup>` dinamico in `index.html` e delega del layout alle celle native `th`/`td` per prevenire collassi o sfarfallii su motore Gecko.
* **Serializzazione Payload Webhook & Isolamento Canali (Issue #85 - @Hatton920):**
  Serializzatore ricorsivo `_json_safe()` in `notifications.py` per convertire oggetti complessi in tipi JSON nativi prima della trasmissione verso Home Assistant, isolamento di ciascun canale (Webhook, Discord, Telegram, Pushover) in blocchi `try/except` indipendenti e pre-caricamento di `_known_macs` all'avvio da SQLite per evitare falsi allarmi al riavvio del container.
* **11 Rifiniture UI/UX, Localizzazione & Nomi Dispositivi Troncati (Issue #84 - @XprofQ):**
  Icone dinamiche di categoria Fluent, colonna `.device-col-name` allargata a `16.5rem` con 2-line clamp e tooltip `:title`, Throughput WAN `whitespace-nowrap`, dropdown Top Bandwidth Hogs estesi a 30 elementi con logica cablati corretta e note di rilascio GitHub originali bilingue.
* **Refactoring Architetturale i18n & Isolamento Test Suite (Issue #82 - @todddube):**
  Rimozione di traduttori legacy e regex (~90 righe potate in `app.js`), esposizione di `affected_items_i18n` e `suggested_eero_name_i18n` renderizzati nella lingua dell'utente e fallback automatico a cartella temporanea (`tempfile.mkdtemp()`) in `run_pre_release_tests.py` se `DATA_DIR` non è definita.

### 4.44 Hardening di Sicurezza Applicativa & Vulnerability Mitigation (v1.6.2)
A seguito di un Vulnerability Assessment sistematico sul codice sorgente condotto secondo gli standard OWASP Top 10 e CWE, sono stati integrati i seguenti presidi di difesa in profondità:
* **Chiusura Access Control (RBAC):** Protezione delle route operative `/api/system/update/trigger` (`action_manage_rules`), `/api/automations/digest` (lettura con `view_logs`, modifica con `action_manage_rules`), `/api/automations/notifications/test`, `/api/automations/alerts/read`, `/api/network/leds` e `/api/system/eero-news/refresh`.
* **Rate Limiting Anti Brute-Force (`InMemoryRateLimiter`):** Modulo con sliding window a 60 secondi e blocco temporaneo di 5 minuti dopo 5 tentativi consecutivi errati, applicato sia al login locale (`/api/auth/local/login`) sia alle route OTP cloud eero (`/api/auth/login`, `/api/auth/verify`). Restituisce HTTP 429 Too Many Requests con header standard `Retry-After`.
* **Mitigazione SSRF su DNS Manager (`is_safe_dns_url`):** Blocco proattivo di destinazioni verso indirizzi di link-local metadata cloud (`169.254.0.0/16`, `fe80::/10`) e hostname di metadata di istanze virtuali (`metadata.google.internal`, `instance-data`).
* **Prevenzione XSS Client-Side:** Sanitizzazione degli schemi URL nei link markdown in `renderSimpleMarkdown()` (accettati solo `http://`, `https://`, `mailto:`, `/`, `#`; schemi pericolosi come `javascript:` vengono neutralizzati in `<span>` statici) ed escape HTML di sicurezza nel modulo narrativo di AI Diagnostic Summary.
* **HTTP Security Headers & Cookie Secure Dinamico:** Middleware automatico in `main.py` per l'iniezione degli header difensivi OWASP (`X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`) e attivazione automatica del flag `Secure` sui cookie di sessione quando le richieste transitano su HTTPS o reverse proxy con terminazione TLS (`x-forwarded-proto == "https"`).

### 4.45 Logging TLS, Fuso Orario Locale, Retention ULA & MQTT Tracker (v1.6.2 - Issues #88, #89, #91, #92)
* **Diagnostica & Logging Dettagliato Errori Certificato TLS (Issue #89 - @jpatchMC):**
  * `_tls_error_result(url, exc, engine)` in `app/services/dns_manager.py` ora esamina la catena `__cause__` e `__context__` per estrarre esplicitamente `ssl.SSLCertVerificationError` (`CERTIFICATE_VERIFY_FAILED`, hostname mismatch, CA autofirmata non fidata).
  * Emissione di `logger.warning()` strutturato nei log di sistema visibili nel Live Log Viewer, fornendo indicazioni chiare sulla necessità di importare il certificato root dell'istanza (AdGuard Home, Pi-hole, Technitium) o disabilitare il toggle "Verifica SSL".
* **Fuso Orario Locale del Browser nei Log & Toggle UTC (Issue #91 - @jpatchMC):**
  * I timestamp ISO degli eventi (`l.timestamp`) vengono renderizzati tramite `formatLogTimestamp(ts)` sfruttando le API native `Intl.DateTimeFormat` nel fuso orario del browser client con la locale attiva (`en-US` / `it-IT`).
  * Aggiunto pulsante toggle Fluent compatto nell'header del log viewer (`app.js`, `index.html`) per alternare istantaneamente tra fuso orario locale e UTC assoluto, con persistenza della preferenza in `localStorage` (`eero_log_tz_mode`).
* **Retention IPv6 ULA a 7 Giorni & Reset Manuale Chirurgico (Issue #88 - @EnricoFlammini / @jpatchMC):**
  * In `retention_worker.py`, il periodo di conservazione per gli IP scoperti via NDP / AdGuard in `cleanup_stale_discovered_ips(retention_days=7)` è stato ridotto da 30 a 7 giorni, prevenendo l'accumulo di prefissi privacy effimeri.
  * Capping a 5 indirizzi più recenti per singolo MAC address in memoria (`poller.py`) e nell'arricchimento (`enrichment_service.py`), con contenitore scrollabile e contatore badge nella UI.
  * Nuovo endpoint protetto `POST /api/devices/{mac}/clear-ula` (`action_edit_devices`) in `devices.py` e metodo `delete_discovered_ips_for_mac(mac)` in `db.py` che consentono il reset manuale immediato tramite pulsante *"Pulisci ULA"* con modale di conferma e toast di notifica.
* **Home Assistant MQTT Device Tracker Presenza & Deduplicazione Discovery (Issue #92 - @markharrison):**
  * **Stato `not_home`:** Pubblicazione automatica dello stato `not_home` sul topic `state_topic` (`eero/device_tracker/.../state`) quando un apparato si disconnette o passa offline, sbloccando le automazioni di presenza in Home Assistant.
  * **Rimozione Hard Limit 50 Dispositivi & Pacing Asincrono:** Esteso il limite massimo di dispositivi tracciati contemporaneamente da 50 a 250 con pacing non bloccante (`asyncio.sleep(0.005)` ogni 10 apparati) per azzerare spike e congestioni sul broker.
  * **Deduplicazione Config Topic Retained:** La configurazione di discovery MQTT (`retain=True`) viene pubblicata esclusivamente alla prima rilevazione dell'apparato (`_published_tracker_configs`) o al riavvio del worker, evitando riscritture inutili e spam ad ogni intervallo di telemetria.
* **Layout Banda e Canale Wi-Fi Sovrapposti & Parità Totale Traduzioni (PR #94 & PR #95 - @todddube):**
  * Disposizione verticale compatta con frequenza Wi-Fi (2.4 GHz, 5 GHz, 6 GHz) posizionata sopra il canale radio per massimizzare la visibilità orizzontale su display a risoluzione media.
  * 100% di parità garantita su 483 chiavi backend e 1312 chiavi frontend senza alcun testo inline, con validazione continua in `run_pre_release_tests.py` (1594 test superati).

### 4.46 Release v1.7.0 — Devices Card View, Amazon OAuth2/PKCE, Echo Built-in, Bridge Mode, IPv6 Firewall, AI Assistant & 9 Lingue Europee
* **Vista a Schede Dispositivi, Dettagli Modificabili & Card Dashboard Cliccabili (PR #107 - @todddube):**
  * Interruttore Lista/Schede nella scheda Dispositivi con griglia compatta 3–4 colonne, animazione live durante il traffico e nome/IP cliccabili nell'elenco.
  * Modale dettagli ampliato con cambio profilo cloud inline (`POST /api/devices/{mac}/profile`, protetto da `action_edit_devices`), selettore categoria basato su icone con Auto-detect reset, `reported_hostname`, produttore/modello, `last_active`, standard/larghezza Wi-Fi e aggiornamento immediato della cache RAM del poller (`BackgroundPoller._apply_device_metadata`) al salvataggio dei metadati.
  * Card Home cliccabili (WAN Status con health bar e badge IPv6, Primary Gateway con nodi mesh online, Connected Clients per banda 6/5/2.4 GHz + cablati, Last Speed Test con sparkline) e **immagini ufficiali dei 20 modelli eero** (`app/static/img/products/`, helper `getEeroProductImage`) accanto a ciascun nodo mesh.
* **Autenticazione Nativa Amazon OAuth2 / PKCE (Issue #93):**
  * Flusso OpenID/PKCE (`S256`) basato su `device_auth_access` (`GET /api/auth/amazon/login-url`, `POST /api/auth/amazon/exchange`) con istruzioni guidate in 3 passaggi visibili subito nella modale di accesso in tutte le 9 lingue.
* **Nodi Amazon Echo "eero Built-in" & Elezione Primary Gateway in Bridge Mode (Issues #96, #105, #129):**
  * `reconcile_echo_extender_nodes` sintetizza i nodi virtuali Amazon Echo estensori (`eero Built-in` badge, correlazione IP LAN, persistenza `_known_echo_specs` tra cicli di polling, supporto stato presenza Home Assistant `home` sul device tracker e pulsante Restart nascosto).
  * `_is_gateway_node` e `_normalize_eero_node` verificano con priorità i flag booleani nativi `is_primary_node: True` e `isPrimaryNode: True` (risolvendo le anomalie in configurazioni bridge a nodi multipli tutti cablati - Issue #129) e la presenza di neighbor LLDP upstream non-eero (`has_upstream_wan_lldp=True`) sulla porta WAN.
* **Pi-hole v6, AdGuard Home, Custom/Split DNS & Resolver DNS IPv4-First (Issues #98, #99):**
  * Unicità del proprietario IPv4 (`ip_owner`), pruning automatico dei lease riassegnati, ordinamento `AF_INET` IPv4-first in `dns_cache.py`, **Custom & Split DNS** nativo via UDP (`CUSTOM_DNS_SERVERS`, `CUSTOM_DNS_DOMAINS`), `_describe_dns_exception` con fallback al nome della classe e preservazione credenziali salvo cambio URL.
* **Home Assistant MQTT (con Live Telemetry Interval & Purge Gone-Away), Multi-Notifier UI, AI Assistant, IPv6 Firewall, Tema 3-Stati & 9 Lingue (Issues #86, #90, #100-#104, #128):**
  * Unità WAN `Mbit/s`, intervallo separato `MQTT_LIVE_INTERVAL` / `live_interval` (`publish_live_telemetry`), attributo `last_seen_connected`, cap tracker MQTT a `1000`, ri-pubblicazione discovery alla rinomina, pulizia automatica entità dimenticate o rimosse da eero ("gone-away" - Issue #128) con payload vuoto retained dopo 2 cicli consecutivi di assenza, UI completa per Telegram/Webhook/Discord/Pushover/Ntfy, verifica `band_steering` in `diagnostics_service.py`, AI Diagnostic Assistant SSE (`/api/network/assistant`), Placement Test (`/api/network/placement-test`), Guardian VPN (`/api/network/guardian-vpn`), registrazione nodo via seriale (`/api/network/eeros/register`), Firewall IPv6 (`/api/network/ipv6-firewall`), tema a 3 stati (Light/Dark/System), scorciatoia `Ctrl+K` e parità al 100% su 9 lingue europee (611 chiavi backend, 1463 chiavi frontend).
* **Security Hardening & Enforcement Globale `REQUIRE_LOCAL_AUTH` (Advisory GHSA-r5vj-jfjp-m88q):**
  * Middleware HTTP `enforce_local_auth` con allowlist pubblica `_LOCAL_AUTH_PUBLIC_ROUTES`, copertura RBAC completa (`require_permission` + ruolo `"__admin__"`), mascheramento segreti (`••••••••`) in `GET/POST /api/automations/notifications`, blocco link `//host` in `renderSimpleMarkdown` e validazione `_TRUSTED_PROXY_NETWORKS` in `get_client_ip` (1753/1753 test superati).
* **Stabilizzazione Signal Quality & RSSI Historian, Discovery Iniziale Poller & Selettori UI (Issues #86, #110, #112, #113):**
  * Normalizzazione RSSI dBm (`_parse_rssi_dbm` in `eero_client.py` e `parse_rssi_int` in `db.py`) per stringhe con unità (`"-78 dBm"`), float e dict annidati nel range `[-120, -1]`, più fallback live dai dispositivi wireless della cache del poller in `get_signal_overview(live_devices=...)` e `/api/metrics/signal/history`.
  * Lock asincrono `_poll_lock` (`asyncio.Lock()`) in `BackgroundPoller` ed esclusione dei cicli Demo Mode/non autenticati da `_known_macs` e `known_devices` (con pulizia automatica in `init_db()`), garantendo `is_initial_discovery = True` al primo poll reale dopo il login.
  * Sincronizzazione `<meta name="color-scheme" content="light dark">` + `document.documentElement.style.colorScheme` in `applyTheme()` e binding `:selected` esplicito sulle `<option>` `x-for` dei `<select>` Daily Digest (`digestSettings.hour`) e Signal Historian (`selectedSignalDeviceMac`).
* **Dashboard Semplificata per Utenti Base & Estensione Permessi RBAC Granulari:**
  * Modalità alternativa con toggle reattivo Base/Avanzata (memorizzato in `localStorage`), con impostazione automatica su Base per gli utenti con ruolo `viewer`.
  * Schede top semplificate e private di dettagli tecnici (esclusi IP WAN/LAN, IPv6, subnet, DNS e firmware OS), con foto e riquadri hardware dei nodi eero ingranditi a 80×80 px (`w-20 h-20`), badge Gateway/Echo Built-in, interattività ripristinata su WAN Status (Health modal) e Client Connessi / conteggio nodi (apertura Dispositivi filtrati).
  * Nuovi permessi granulari RBAC: `action_toggle_demo` (controllo/toggle modalità demo) e `action_change_language` (cambio lingua di sistema e interfaccia) con assegnazione predefinita all'amministratore e gestione nel catalogo utenti locali.
* **IP Pubblico WAN, Double-NAT / CGNAT, Overlay di Manutenzione, Direzione Traffico Client & Stabilizzazione Build 5–8 (Issues #115, #117, #121, #132-#136, #142, #144, PR #137-#141, PR #146, PR #148):**
  * Lookup IP pubblico esterno (`app/services/public_ip.py`, `GET /api/network/public-ip`, `PUBLIC_IP_LOOKUP=true`, cache 30 min) con rilevamento automatico Double-NAT / CGNAT (`100.64.0.0/10`), visualizzazione nella card WAN ogni volta che differisce dall'IP WAN riportato da eero (senza placeholder `0.0.0.0`) e numerazione build CI unificata su `BUILD_NUMBER` (#115, PR #140, PR #146).
  * Overlay reattivo di manutenzione (`app/services/maintenance.py`, `/api/health`) durante il bootstrap o l'auto-riparazione SQLite con ricaricamento automatico a completamento (#117, PR #139), più propagazione automatica dell'header `Authorization: Bearer` in `window.fetch` e rimozione trasparente dei cookie `session_token` scaduti con `REQUIRE_LOCAL_AUTH=false` per prevenire pagine vuote da autenticati (PR #148).
  * Normalizzazione prospettiva radio AP vs client (`tx_bytes` AP → `download_bytes` client, `rx_bytes` AP → `upload_bytes` client) su poller, Top Bandwidth Hogs, tabella/schede, ordinamento e riepiloghi consumi senza alterare lo schema SQLite (#144), affiancata da protezione anti-jitter sui contatori (#136, PR #137) e arricchimento nomi personalizzati nei Top Hogs (#133).
  * Sonda permessi scrittura `app_sudo` per App Password Pi-hole v6 (#132) e preservazione incondizionata dei record DNS locali manuali tramite allowlist (#134).
  * Flag persistente `is_echo_builtin` su `device_metadata` con toggle manuale (`🔊`) per gli estensori Echo a 0 client e risoluzione stato standby (#135), toolbar Dispositivi responsive per tablet/portrait (PR #138), protezione modale login da chiusura accidentale con 1Password (`@mousedown.self`, #142) e guida aggiornamenti automatici via Task Scheduler su Synology DSM (#121, PR #141).

---

## 5. Specifiche del Database SQLite (`metrics.db`)

Il database si trova in `data/metrics.db` (percorso configurabile via `DATA_DIR`). Viene aperto in modalità WAL con parametri ad alta concorrenza (`PRAGMA journal_mode=WAL; PRAGMA busy_timeout=60000; PRAGMA synchronous=NORMAL;`) e serializzazione scritture tramite semaforo `asyncio.Lock()` per garantire massima resilienza tra letture e scritture asincrone.

### Tabelle dello Schema

#### 1. `app_settings`
Memorizza impostazioni e preferenze dell'applicazione (DNS instances, canali di notifica, retention, `last_daily_digest_date`).
* `key` (TEXT PRIMARY KEY)
* `value` (TEXT)
* `updated_at` (DATETIME)

#### 2. `device_metadata` (v1.4.0, v1.6.1)
Metadati personalizzati, tag e preferenze per singolo dispositivo client.
* `mac_address` (TEXT PRIMARY KEY)
* `nickname` (TEXT)
* `category` (TEXT)
* `notes` (TEXT)
* `is_favorite` (INTEGER DEFAULT 0)
* `dns_sync_excluded` (INTEGER DEFAULT 0) — Esclusione dalla sincronizzazione DNS (v1.6.1)
* `custom_ip` (TEXT)
* `updated_at` (DATETIME)

#### 3. `known_devices`
Registro dei MAC address noti per prevenire notifiche duplicate di "nuovo dispositivo".
* `mac_address` (TEXT PRIMARY KEY)
* `first_seen` (DATETIME)
* `last_seen` (DATETIME)
* `hostname` (TEXT)
* `ip` (TEXT)
* `is_guest` (BOOLEAN)
* `nickname` (TEXT)

#### 4. `speedtests`
Storico dei risultati dei test di velocità WAN eseguiti dal gateway eero e rating Bufferbloat.
* `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
* `timestamp` (DATETIME DEFAULT CURRENT_TIMESTAMP)
* `download_mbps` (REAL)
* `upload_mbps` (REAL)
* `ping_ms` (REAL)
* `jitter` (REAL DEFAULT 0.0)
* `server_name` (TEXT)
* `source` (TEXT) — `eero_gateway` o `manual`
* `ping_under_load` (REAL)
* `bufferbloat_grade` (TEXT) — A+, A, B, C, D, F
* `bufferbloat_delta_ms` (REAL)
* `is_demo` (INTEGER DEFAULT 0) — Provenienza esplicita `1=Demo/Mock`, `0=Reale` (Issue #154)

#### 4. `device_signal_history`
Campionamenti continui dei parametri radio Wi-Fi dei client connessi.
* `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
* `timestamp` (DATETIME DEFAULT CURRENT_TIMESTAMP)
* `mac_address` (TEXT NOT NULL)
* `hostname` (TEXT)
* `ip` (TEXT)
* `signal_dbm` (INTEGER)
* `frequency_band` (TEXT) — `2.4 GHz`, `5 GHz`, `6 GHz`, `Ethernet`
* `channel` (INTEGER)
* `rx_rate_mbps` (REAL)
* `connected_node_name` (TEXT)
* `is_demo` (INTEGER DEFAULT 0)

#### 5. `device_usage_history` (v1.5.0)
Campionamento del volume dati e throughput per singolo client.
* `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
* `timestamp` (DATETIME DEFAULT CURRENT_TIMESTAMP)
* `mac_address` (TEXT NOT NULL)
* `network_id` (TEXT NOT NULL)
* `rx_bytes` (REAL NOT NULL DEFAULT 0)
* `tx_bytes` (REAL NOT NULL DEFAULT 0)
* `download_mbps` (REAL NOT NULL DEFAULT 0)
* `upload_mbps` (REAL NOT NULL DEFAULT 0)
* `is_demo` (INTEGER DEFAULT 0)

*Indici:*
* `idx_device_usage_mac_time` (`mac_address`, `timestamp`)
* `idx_device_usage_net_time` (`network_id`, `timestamp`)
* `idx_device_usage_time` (`timestamp`)

#### 6. `system_logs` (v1.6.0)
Persistenza dei log applicativi e diagnostici del sistema con supporto a retention per data e numero massimo di record.
* `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
* `timestamp` (DATETIME DEFAULT CURRENT_TIMESTAMP)
* `level` (TEXT NOT NULL) — `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`
* `logger_name` (TEXT NOT NULL) — modulo o router generatore (es. `app.services.poller`)
* `message` (TEXT NOT NULL) — corpo del messaggio di log
* `context_json` (TEXT) — metadati opzionali serializzati in JSON

*Indici:*
* `idx_system_logs_timestamp` (`timestamp`)
* `idx_system_logs_level` (`level`)
* `idx_system_logs_logger` (`logger_name`)

#### 7. `device_discovered_ips` (v1.6.0 Modulo 7 - Issue #57)
Associazioni IP-MAC scoperte tramite Neighbor Discovery Protocol (NDP), probe ICMPv6 asincroni o API di ingestion esterna (es. server AdGuard Home).
* `mac_address` (TEXT NOT NULL) — Indirizzo MAC dell'apparato fisico
* `ip_address` (TEXT NOT NULL) — Indirizzo IPv6 (ULA/GUA) o IPv4
* `ip_type` (TEXT DEFAULT 'ULA') — Tipologia indirizzo (`ULA`, `GUA`, `IPv4`)
* `source` (TEXT DEFAULT 'ndp_enrichment') — Sorgente della scoperta (`ndp_enrichment`, `adguard_agent`, ecc.)
* `first_seen` (DATETIME DEFAULT CURRENT_TIMESTAMP) — Data prima rilevazione
* `last_seen` (DATETIME DEFAULT CURRENT_TIMESTAMP) — Data ultimo rinnovo / probe riuscita
*PRIMARY KEY (`mac_address`, `ip_address`)*

*Indici:*
* `idx_discovered_ips_mac` (`mac_address`)
* `idx_discovered_ips_time` (`last_seen`)

#### 8. `local_users` (v1.6.0 Modulo 1)
Utenti locali per autenticazione web, ruoli e permessi RBAC.
* `username` (TEXT PRIMARY KEY) — Nome utente univoco
* `password_hash` (TEXT NOT NULL) — Hash PBKDF2/SHA-256 della password
* `role` (TEXT NOT NULL DEFAULT 'viewer') — Ruolo utente (`admin`, `operator`, `viewer`)
* `permissions_json` (TEXT) — Dizionario permessi serializzato in JSON
* `created_at` (DATETIME DEFAULT CURRENT_TIMESTAMP) — Data creazione utente
* `last_login` (DATETIME) — Data ultimo accesso riuscito

#### 9. `device_usage_hourly` (v1.6.0, v1.6.1)
Roll-up orario pre-aggregato del consumo per client e rete, popolato dal compattatore incrementale (`run_compaction_cycle`).
* `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
* `hour_timestamp` (TEXT NOT NULL) — Formato ISO `YYYY-MM-DDTHH:00:00`
* `mac_address` (TEXT NOT NULL)
* `network_id` (TEXT NOT NULL)
* `rx_bytes_total` (REAL NOT NULL DEFAULT 0)
* `tx_bytes_total` (REAL NOT NULL DEFAULT 0)
* `download_mbps_avg` (REAL NOT NULL DEFAULT 0)
* `upload_mbps_avg` (REAL NOT NULL DEFAULT 0)
* `samples_count` (INTEGER NOT NULL DEFAULT 1)

#### 10. `device_usage_daily` (v1.6.0, v1.6.1)
Roll-up giornaliero consolidato per conservazione a lungo termine delle statistiche di traffico.
* `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
* `date_str` (TEXT NOT NULL) — Formato ISO `YYYY-MM-DD`
* `mac_address` (TEXT NOT NULL)
* `network_id` (TEXT NOT NULL)
* `rx_bytes_total` (REAL NOT NULL DEFAULT 0)
* `tx_bytes_total` (REAL NOT NULL DEFAULT 0)
* `download_mbps_avg` (REAL NOT NULL DEFAULT 0)
* `upload_mbps_avg` (REAL NOT NULL DEFAULT 0)
* `samples_count` (INTEGER NOT NULL DEFAULT 1)

#### 11. `device_signal_hourly` (v1.6.0, v1.6.1)
Roll-up orario della potenza segnale Wi-Fi RSSI media e campioni registrati.
* `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
* `hour_timestamp` (TEXT NOT NULL)
* `mac_address` (TEXT NOT NULL)
* `signal_dbm_avg` (REAL NOT NULL)
* `signal_dbm_min` (INTEGER NOT NULL)
* `signal_dbm_max` (INTEGER NOT NULL)
* `frequency_band` (TEXT)
* `samples_count` (INTEGER NOT NULL DEFAULT 1)

#### 12. `device_schedules` (v1.6.0)
Regole di programmazione oraria / Parental Scheduling per mettere in pausa o consentire l'accesso Wi-Fi a specifici dispositivi o profili.
* `id` (TEXT PRIMARY KEY) — Identificativo univoco UUID
* `name` (TEXT NOT NULL) — Nome regola (es. "Studio pomeridiano", "Notte ragazzi")
* `target_type` (TEXT NOT NULL) — `device` o `profile`
* `target_id` (TEXT NOT NULL) — MAC address o ID del profilo
* `days_of_week_json` (TEXT NOT NULL) — Array giorni serializzato (es. `["mon", "tue", ...]`)
* `start_time` (TEXT NOT NULL) — Orario inizio `HH:MM`
* `end_time` (TEXT NOT NULL) — Orario fine `HH:MM`
* `action` (TEXT NOT NULL DEFAULT 'pause') — `pause` o `resume`
* `is_active` (INTEGER NOT NULL DEFAULT 1)
* `created_at` (DATETIME DEFAULT CURRENT_TIMESTAMP)

#### 13. `user_sessions` (v1.6.0, v1.6.1)
Gestione delle sessioni web locali con supporto a token JWT e persistenza estesa con opzione "Ricordami".
* `session_id` (TEXT PRIMARY KEY) — Token di sessione univoco crittograficamente sicuro
* `username` (TEXT NOT NULL)
* `created_at` (DATETIME DEFAULT CURRENT_TIMESTAMP)
* `expires_at` (DATETIME NOT NULL)
* `remember_me` (INTEGER NOT NULL DEFAULT 0)

#### 14. `alert_history` (v1.6.0)
Registro permanente di tutti gli allarmi e notifiche inviate attraverso i dispatcher (Telegram, Webhook, Discord, Pushover).
* `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
* `timestamp` (DATETIME DEFAULT CURRENT_TIMESTAMP)
* `event_type` (TEXT NOT NULL) — `new_device`, `node_offline`, `daily_digest`, `speedtest_alert`, ecc.
* `title` (TEXT NOT NULL)
* `message` (TEXT NOT NULL)
* `severity` (TEXT NOT NULL DEFAULT 'info') — `info`, `warning`, `critical`
* `channels_json` (TEXT) — Array dei canali di recapito con rispettivo esito

#### 15. `iot_traffic_anomalies` (v1.6.0)
Tracciamento delle anomalie di traffico insolito rilevate durante le ore notturne per apparati Smart Home / IoT.
* `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
* `timestamp` (DATETIME DEFAULT CURRENT_TIMESTAMP)
* `mac_address` (TEXT NOT NULL)
* `hostname` (TEXT)
* `device_type` (TEXT)
* `anomaly_score` (REAL NOT NULL)
* `delta_bytes` (REAL NOT NULL)
* `normal_baseline_bytes` (REAL NOT NULL)
* `resolved` (INTEGER NOT NULL DEFAULT 0)

#### 16. `eero_release_notes` (v1.6.0)
Cache locale delle release notes e note di rilascio ufficiali di eeroOS estratte via Zendesk API e Reddit.
* `version` (TEXT PRIMARY KEY) — Es. "v7.6.2-12"
* `release_date` (DATETIME)
* `title` (TEXT)
* `content_markdown` (TEXT NOT NULL)
* `source_url` (TEXT)
* `scraped_at` (DATETIME DEFAULT CURRENT_TIMESTAMP)

---

## 6. Catalogo Completo API REST (Endpoint Reference)

Tutti gli endpoint rispondono in formato JSON con intestazione `application/json` (eccetto `/metrics` che risponde in formato OpenMetrics testo standard `text/plain`).

| Metodo | Endpoint | Descrizione | Parametri / Payload |
| :--- | :--- | :--- | :--- |
| **GET** | `/metrics` | Metriche native in formato OpenMetrics per scraping Prometheus (v1.6.0) | Nessuno |
| **GET** | `/api/metrics/prometheus` | Alias endpoint Prometheus per integrazione Homelab (v1.6.0) | Nessuno |
| **GET** | `/api/auth/status` | Stato autenticazione cloud eero e modalità Demo/Live | Nessuno |
| **GET** | `/api/auth/local/status` | Verifica se il Setup Wizard amministratore iniziale è necessario (v1.6.0) | Nessuno |
| **POST** | `/api/auth/local/setup` | Inizializza l'account amministratore al primo avvio (Zero-Default Security) (v1.6.0) | `{"username": "...", "password": "..."}` |
| **POST** | `/api/auth/local/login` | Accesso locale con credenziali utente e generazione token JWT sessione (v1.6.0) | `{"username": "...", "password": "..."}` |
| **POST** | `/api/auth/local/logout` | Disconnessione sessione locale e cancellazione cookie/token (v1.6.0) | Nessuno |
| **GET** | `/api/auth/local/me` | Profilo, ruolo e permessi dell'utente locale attualmente autenticato (v1.6.0) | Nessuno |
| **GET** | `/api/users` | Elenco utenti locali registrati (riservato agli amministratori) (v1.6.0) | Nessuno |
| **POST** | `/api/users` | Crea un nuovo utente locale con ruolo e permessi (v1.6.0) | `{"username": "...", "password": "...", "role": "..."}` |
| **PUT** | `/api/users/{username}` | Aggiorna password, ruolo o permessi di un utente locale (v1.6.0) | `{"password": "...", "role": "...", "permissions": {...}}` |
| **DELETE** | `/api/users/{username}` | Elimina un account utente locale (v1.6.0) | Nessuno |
| **POST** | `/api/auth/login` | Avvia procedura 2FA eero inviando codice OTP | `{"identifier": "+39333..."}` |
| **POST** | `/api/auth/verify` | Verifica codice OTP e salva sessione permanente | `{"code": "123456", "user_token": "..."}` |
| **POST** | `/api/auth/mode` | Commuta tra Modalità Demo e Modalità Live | `{"demo": true/false}` |
| **POST** | `/api/auth/logout` | Disconnette la sessione cloud e ripulisce la cache | Nessuno |
| **GET** | `/api/network/list` | Elenco di tutte le reti dell'account e rete attiva (v1.5.0) | Nessuno |
| **POST** | `/api/network/switch` | Switch dinamico a caldo della rete attiva (v1.5.0) | `{"network_id": "..."}` |
| **GET** | `/api/health` | Stato operativo applicazione ed eventuale fase di manutenzione all'avvio / riparazione SQLite (v1.7.0 - #117) | Nessuno |
| **GET** | `/api/network/overview` | Panoramica stato WAN, nodi mesh e Health Score | Nessuno |
| **GET** | `/api/network/public-ip` | Indirizzo IPv4 pubblico esterno e rilevamento Double-NAT / CGNAT (v1.7.0 - #115) | `?force=true` opzionale |
| **GET** | `/api/network/top-hogs` | Classifica dispositivi con maggior consumo dati (v1.5.0) | `?period=daily|weekly|monthly&limit=5` |
| **GET** | `/api/network/health-breakdown` | Dettaglio diagnostico a 4 pilastri dell'Health Score | Nessuno |
| **POST** | `/api/network/enrichment/neighbors` | Ingestion esterna mapping IP-MAC da AdGuard/cron (v1.6.0) | `{"source": "...", "mappings": [...]}` |
| **GET** | `/api/network/enrichment/mappings` | Elenco di tutti gli indirizzi ULA scoperti via NDP/AdGuard | `?limit=500` |
| **DELETE** | `/api/network/enrichment/mappings` | Elimina una specifica associazione IP-MAC scoperta | `{"mac": "...", "ip": "..."}` |
| **POST** | `/api/network/enrichment/scan-adguard` | Scansione attiva on-demand client orfani su AdGuard Home | Nessuno |
| **POST** | `/api/network/refresh` | Forza re-polling immediato dai server eero Cloud | Nessuno |
| **POST** | `/api/network/reboot` | Riavvia l'intera rete mesh eero | Nessuno |
| **POST** | `/api/network/eeros/{serial}/reboot` | Riavvia un singolo nodo mesh specifico | Nessuno |
| **GET** | `/api/devices` | Elenco completo di tutti i dispositivi client connessi/noti | Nessuno |
| **GET** | `/api/devices/{mac}/usage` | Storico consumo dati per dispositivo (v1.5.0) | `?period=daily|weekly|monthly` |
| **GET** | `/api/devices/{mac}/rules` | Prenotazioni DHCP e regole di port forwarding del client | Nessuno |
| **POST** | `/api/devices/{mac}/rules/reservation` | Crea o aggiorna prenotazione IP statico sul cloud eero | `{"ip": "192.168.4.50"}` |
| **DELETE** | `/api/devices/{mac}/rules/reservation` | Rimuove prenotazione IP statico dal cloud eero | Nessuno |
| **POST** | `/api/devices/{mac}/rules/forward` | Crea regola di port forwarding per il dispositivo | `{"port_from": 80, "port_to": 80, "protocol": "tcp", "description": "Web"}` |
| **DELETE** | `/api/devices/{mac}/rules/forward/{rule_id}` | Elimina una specifica regola di inoltro porte | Nessuno |
| **POST** | `/api/devices/{mac}/clear-ula` | Pulisce chirurgicamente gli indirizzi IPv6 ULA scoperti per il dispositivo (v1.6.2 - Issue #88) | Nessuno |
| **POST** | `/api/devices/metadata` | Salva metadati locali (nome personalizzato, categoria, note, ⭐) | `{"mac": "...", "custom_name": "...", ...}` |
| **GET** | `/api/devices/export/hosts` | Esporta lista host in formato standard `/etc/hosts` | `?domain_suffix=lan` |
| **GET** | `/api/devices/export/adguard` | Esporta lista client in formato REST per AdGuard Home | `?include_ipv6=true/false` |
| **GET** | `/api/automations/dns` | Elenco istanze Multi-Engine DNS e stato sincronizzazione | Nessuno |
| **POST** | `/api/automations/dns` | Salva configurazione istanze DNS (AdGuard, Pi-hole, Technitium) | `{"enabled": true, "instances": [...]}` |
| **POST** | `/api/automations/dns/test` | Esegue test di connettività verso istanza/e DNS | Opzionale `{"instance_id": "..."}` |
| **POST** | `/api/automations/dns/sync` | Avvia sincronizzazione massiva immediata dei client | Opzionale `{"instance_id": "..."}` |
| **GET** | `/api/automations/gaming` | Stato modalità a bassa latenza (Gaming Mode) | Nessuno |
| **POST** | `/api/automations/gaming/toggle` | Attiva o disattiva la Gaming Mode | `{"enabled": true/false}` |
| **GET** | `/api/automations/guest` | Dati e stato rete Wi-Fi Ospiti e QR Code | Nessuno |
| **POST** | `/api/automations/guest` | Aggiorna configurazione rete ospiti (SSID, password, abilitazione) | `{"enabled": true, "name": "...", "password": "..."}` |
| **POST** | `/api/automations/notifications/test` | Invia notifica di test su Telegram, Webhook, Discord o Pushover (v1.6.0) | `{"channel": "telegram"\|"webhook"\|"discord"\|"pushover"}` |
| **GET** | `/api/metrics/speedtest` | Storico misurazioni speed test e statistiche aggregate | Nessuno |
| **POST** | `/api/metrics/speedtest/run` | Avvia un nuovo test di velocità sul gateway eero | Nessuno |
| **GET** | `/api/metrics/signal/overview` | Panoramica potenza segnale Wi-Fi e Watchlist deboli | Nessuno |
| **GET** | `/api/metrics/signal/history` | Storico temporale potenza RSSI per un client | `?mac_address=...&hours=24` |
| **POST** | `/api/automations/digest` | Configura preferenze Daily Digest (abilitazione, orario 0-23) (v1.6.1) | `{"enabled": true, "hour": 21}` |
| **GET** | `/api/automations/digest` | Restituisce configurazione Daily Digest, orario e `last_sent_date` (v1.6.1) | Nessuno |
| **GET** | `/api/devices/{mac}/metadata` | Restituisce metadati e preferenze client (`dns_sync_excluded`) (v1.6.1) | Nessuno |
| **POST** | `/api/devices/{mac}/metadata` | Salva metadati client inclusa esclusione DNS (v1.6.1) | `{"dns_sync_excluded": true, ...}` |
| **GET** | `/api/system/database/integrity` | Esegue check integrità SQLite (`PRAGMA quick_check`) (v1.6.1) | Nessuno |
| **POST** | `/api/system/database/backup` | Genera snapshot atomico deframmentato a caldo (`VACUUM INTO`) (v1.6.1) | Nessuno |
| **GET** | `/api/system/update/check` | Verifica disponibilità aggiornamenti Docker/GitHub | `?force=true` |
| **POST** | `/api/system/update/trigger` | Avvia aggiornamento automatico 1-clic del container | Nessuno |
| **GET** | `/api/system/logs/config` | Restituisce livello logging attivo e parametri retention (v1.6.0) | Nessuno |
| **POST** | `/api/system/logs/config` | Aggiorna a caldo livello di log e retention (v1.6.0) | `{"level": "INFO", "retention_days": 7, "max_entries": 5000}` |
| **GET** | `/api/system/logs` | Interroga log di sistema filtrati (RAM / SQLite) (v1.6.0) | `?level=INFO&search=...&limit=100&offset=0&source=all` |
| **DELETE** | `/api/system/logs/clear` | Svuota chirurgicamente i log in RAM e su database (v1.6.0) | Nessuno |
| **GET** | `/api/system/logs/download` | Esporta file .log grezzo testuale (RFC-5424) (v1.6.0) | `?level=DEBUG&limit=5000` |
| **GET** | `/api/analytics/distribution` | Distribuzione frequenze Wi-Fi, carico nodi mesh, categorie e vendor OUI con campo `devices: [...]` per ciascuna categoria (v1.5.0) | Nessuno |
| **GET** | `/api/analytics/isp-sla` | Trend temporale e indice SLA affidabilità provider internet (v1.5.0) | `?days=7|30` |
| **GET** | `/api/analytics/export/{data_type}` | Esportazione dataset (devices, speedtest, signal, usage) in formato CSV o JSON (v1.5.0) | `?format=csv|json&limit=500` |
| **GET** | `/api/manual/chapters` | Elenco capitoli e argomenti del manuale integrato | `?lang=it|en` |
| **GET** | `/api/manual/chapter/{id}` | Contenuto HTML formattato di un capitolo del manuale | `?lang=it|en` |
| **GET** | `/api/manual/changelog` | Restituisce il sommario formattato del changelog e release notes (v1.6.0) | `?lang=it|en` |
| **GET** | `/api/system/language` | Restituisce la preferenza di lingua attiva e persistita su SQLite (v1.5.0) | Nessuno |
| **POST** | `/api/system/language` | Salva e sincronizza la lingua di sistema per dashboard e digest (v1.5.0) | `{"language": "<codice>"}` — qualsiasi codice in `SUPPORTED_LANGUAGES` (`app/i18n.py`, attualmente `en`, `it`); altri codici → HTTP 400 |
| **GET** | `/api/automations/mqtt/config` | Restituisce lo stato e la configurazione del broker MQTT (v1.6.1) | Nessuno |
| **POST** | `/api/automations/mqtt/config` | Salva la configurazione MQTT e aggiorna il client a caldo (hot-reload) (v1.6.1) | `{"enabled": true, "broker": "...", "port": 1883, ...}` |
| **POST** | `/api/automations/mqtt/test` | Verifica la connessione al broker MQTT in tempo reale anche con parametri non salvati (v1.6.1) | Opzionale `{"broker": "...", "port": 1883, ...}` |
| **GET** | `/api/system/eero-news` | Restituisce feed e cronologia release notes ufficiali eeroOS (v1.6.0) | Nessuno |
| **POST** | `/api/system/eero-news/refresh` | Forza scansione e aggiornamento feed release notes eeroOS (v1.6.0) | Nessuno |
| **GET** | `/api/system/backup` | Esporta dump JSON strutturato completo del database per backup e migrazioni (v1.6.0) | Nessuno |
| **POST** | `/api/system/restore` | Ripristina configurazione, utenti e metadati da file di backup JSON (v1.6.0) | File di backup JSON (multipart / payload) |
| **GET** | `/api/system/database/stats` | Statistiche su conteggio righe e dimensioni tabelle SQLite (v1.6.0) | Nessuno |
| **POST** | `/api/system/database/compact` | Forza esecuzione immediata del ciclo di compattazione e roll-up storico (v1.6.0, v1.6.1) | `?force=true` |
| **GET** | `/api/schedules` | Elenco di tutte le regole di Parental Scheduling / schedulazioni attive (v1.6.0) | Nessuno |
| **POST** | `/api/schedules` | Crea una nuova regola di pianificazione oraria per client o profilo (v1.6.0) | `{"name": "...", "target_type": "...", "days": [...], ...}` |
| **GET** | `/api/schedules/{schedule_id}` | Dettaglio di una singola schedulazione oraria (v1.6.0) | Nessuno |
| **PUT** | `/api/schedules/{schedule_id}` | Modifica una schedulazione oraria esistente (v1.6.0) | Payload schedulazione aggiornato |
| **DELETE** | `/api/schedules/{schedule_id}` | Elimina una schedulazione oraria dal database (v1.6.0) | Nessuno |
| **POST** | `/api/schedules/{schedule_id}/toggle` | Attiva o disattiva rapidamente una regola oraria (v1.6.0) | `{"active": true/false}` |
| **POST** | `/api/schedules/evaluate` | Valuta immediatamente tutte le regole schedulate e applica le azioni sui dispositivi (v1.6.0) | Nessuno |
| **GET** | `/api/profiles` | Elenco dei Profili Utente configurati nel cloud eero con apparati associati (v1.6.0) | Nessuno |
| **POST** | `/api/profiles` | Crea un nuovo profilo utente sulla rete eero (v1.6.0) | `{"name": "..."}` |
| **PUT** | `/api/profiles/{profile_id}` | Rinomina o aggiorna un profilo utente eero esistente (v1.6.0) | `{"name": "..."}` |
| **DELETE** | `/api/profiles/{profile_id}` | Elimina un profilo utente dalla rete eero (v1.6.0) | Nessuno |
| **POST** | `/api/profiles/{profile_id}/assign` | Assegna o rimuove un client dal profilo utente (v1.6.0) | `{"mac": "...", "action": "assign"|"unassign"}` |

---

## 7. Variabili d'Ambiente & Configurazione (`.env`)

| Variabile | Valore Predefinito | Descrizione |
| :--- | :--- | :--- |
| `DATA_DIR` | `./data` | Percorso locale del volume persistente per sessioni e database |
| `POLL_INTERVAL` | `10` | Intervallo di campionamento e polling verso eero Cloud (secondi) |
| `HISTORY_RETENTION_DAYS` | `30` | Giorni di mantenimento storico campionamenti segnale e speedtest |
| `SPEEDTEST_INTERVAL_HOURS` | `12` | Frequenza test di velocità pianificati automatici (ore) |
| `DEMO_MODE` | `false` | Se `true`, forza l'avvio in modalità simulazione |
| `ADMIN_USER` | `"admin"` | Username dell'amministratore per bootstrap headless (v1.6.0) |
| `ADMIN_PASSWORD` | `""` | Password dell'amministratore per setup headless (se vuota, si avvia il wizard web al primo avvio) (v1.6.0) |
| `REQUIRE_LOCAL_AUTH` | `false` | Se `true`, richiede autenticazione locale obbligatoria per le chiamate API (v1.6.0) |
| `EERO_USER_TOKEN` | `""` | Token permanente per bypassare il login interattivo 2FA |
| `DAILY_DIGEST_HOUR` | `21` | Orario programmato (0-23) per l'invio del report Daily Digest (v1.6.1) |
| `TZ` | `"Europe/Rome"` | Fuso orario per l'interpretazione di date e orari del digest (v1.6.1) |
| `EERO_NETWORK_ID` | `""` | ID opzionale della rete preferita da avviare come attiva / fallback (v1.6.1) |
| `LOG_LEVEL` | `"INFO"` | Livello minimo di logging (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`) (v1.6.0) |
| `LOG_RETENTION_DAYS` | `7` | Giorni di conservazione dei log applicativi nel database SQLite (v1.6.0) |
| `LOG_MAX_ENTRIES` | `5000` | Numero massimo di righe conservate nella tabella `system_logs` (v1.6.0) |
| `MQTT_ENABLED` | `false` | Se `true`, avvia il client MQTT e l'auto-discovery per Home Assistant (v1.6.0) |
| `MQTT_BROKER` | `""` | Hostname o IP del broker MQTT (es. `192.168.4.10`) (v1.6.0) |
| `MQTT_PORT` | `1883` | Porta TCP del broker MQTT (v1.6.0) |
| `MQTT_USERNAME` | `""` | Username opzionale per autenticazione broker MQTT (v1.6.0) |
| `MQTT_PASSWORD` | `""` | Password opzionale per autenticazione broker MQTT (v1.6.0) |
| `MQTT_TOPIC_PREFIX` | `"eero"` | Prefisso dei topic MQTT per la pubblicazione telemetria (v1.6.0) |
| `MQTT_DISCOVERY_PREFIX` | `"homeassistant"` | Prefisso per Home Assistant MQTT Discovery (v1.6.0) |
| `DISCORD_WEBHOOK_URL` | `""` | URL webhook Discord per notifiche ricche con messaggi Embed (v1.6.0) |
| `PUSHOVER_USER_KEY` | `""` | User Key dell'account Pushover per notifiche push mobili (v1.6.0) |
| `PUSHOVER_API_TOKEN` | `""` | API Application Token per l'integrazione Pushover (v1.6.0) |
| `TELEGRAM_BOT_TOKEN` | `""` | Token API Telegram per invio allarmi e digest |
| `TELEGRAM_CHAT_ID` | `""` | ID numerico chat/canale Telegram destinatario delle notifiche |
| `WEBHOOK_URL` | `""` | Endpoint HTTP POST per eventi JSON verso Home Assistant / script |
| `DOCKER_SOCKET_PATH` | `/var/run/docker.sock` | Percorso socket Docker per consentire l'auto-update in-app |
| `WATCHTOWER_URL` | `""` | URL opzionale webhook Watchtower per triggerare il pull dell'immagine |
| `UPDATE_CHECK_INTERVAL_HOURS`| `6` | Frequenza controllo nuove versioni su Docker Hub (ore) |
| `PUBLIC_IP_LOOKUP` | `true` | Se `true`, esegue lookup HTTPS multi-provider (cache 30 min) del vero IPv4 pubblico quando l'eero ha IP WAN privato/CGNAT (v1.7.0 - #115) |
| `MQTT_LIVE_INTERVAL` | `0` | Intervallo rapido in secondi (`0` = disattivato) per la pubblicazione telemetria WAN live su MQTT (v1.7.0 - #104) |
| `CUSTOM_DNS_SERVERS` | `""` | Server DNS locali separati da virgola per risoluzione FQDN interni nel container (v1.7.0 - #98) |
| `CUSTOM_DNS_DOMAINS` | `""` | Regole split-DNS per dominio specifico, es. `*.casa.lan=192.168.4.13` (v1.7.0 - #98) |
| `DASHBOARD_LANG` | `"en"` | Lingua predefinita della dashboard e delle notifiche: qualsiasi codice in `SUPPORTED_LANGUAGES` (`en`, `it`, `fr`, `es`, `de`, `nl`, `pt`, `pl`, `el`) |
| `CORS_ORIGINS` | `""` | Origini consentite per chiamate Cross-Origin (separate da virgola, es. `http://localhost:3000`) |
| `API_DOCS` | `false` | Se `true`, abilita la documentazione interattiva Swagger UI (`/docs`, `/redoc`, `/openapi.json`) |

---

## 8. Storico Bug Risolti, Cause Radice (RCA) & Issue di Riferimento

Questa sezione documenta le cause radice dei bug riscontrati durante lo sviluppo e la relativa soluzione architetturale.

### Issue #38 — Telegram Daily Digest & Controls Tab Localization
* **Sintomo:** Il report giornaliero inviato su Telegram (Daily Digest) risultava sempre in italiano anche quando l'interfaccia utente era impostata in inglese (`currentLanguage: 'en'`). Inoltre, nella scheda *Controlli & QR Ospiti* erano presenti testi fissi in italiano (descrizione notifiche Telegram, card *Aggiornamenti Container & Manutenzione Docker*, e dettagli di stato del DNS Synchronizer).
* **Causa Radice:** In `NotificationService` i messaggi formattati per Telegram (`notify_digest`, `notify_new_device`, `notify_node_offline`) erano scritti direttamente in italiano senza supporto multilingua e il backend non disponeva di alcuna sincronizzazione o persistenza della lingua selezionata dal client. Nell'HTML, vari elementi della scheda Controlli non utilizzavano i binding reattivi `x-text="t(...)"`.
* **Risoluzione:**
  * Implementati gli endpoint `GET /api/system/language` e `POST /api/system/language` e salvataggio della chiave `system_language` in SQLite (`metrics.db`).
  * In `app.js`, `setLanguage()` propaga la lingua selezionata al backend, sincronizzando automaticamente le schedulazioni notturne del digest (ore 21:00).
  * `NotificationService` adatta dinamicamente testi e titoli in inglese o italiano in base alla lingua salvata (o al parametro opzionale `language` passato via API).
  * Aggiunte le chiavi mancanti in `it.json` ed `en.json` (`controls.notifications_desc`, `controls.docker_*`, `controls.dns_*`) e aggiornati i tag in `index.html`.

### Issue #22 — Multi-Network Fleet Management
* **Sintomo:** Utenti con più reti mesh eero sul proprio account (es. casa e ufficio) non potevano visualizzare né gestire la seconda rete; la dashboard restava vincolata a `networks[0]`.
* **Causa Radice:** In `fetch_account_info()` la rete veniva forzata indiscriminatamente a `networks[0]`, sovrascrivendo qualsiasi selezione precedente ad ogni ciclo di polling.
* **Risoluzione:** Introdotto l'attributo `available_networks`, l'endpoint REST `/api/network/switch` e la logica di conservazione di `current_network_id` in sessione persistente.

### Issue #31 & Issue #30 — SLAAC IPv6 Accumulation & Stale Lease Pruning in AdGuard
* **Sintomo:** La sincronizzazione automatica verso AdGuard Home accumulava centinaia di indirizzi IPv6 SLAAC obsoleti e vecchi lease DHCP per lo stesso client MAC, rendendo illeggibile la lista client.
* **Causa Radice:** Il merge non distingueva tra indirizzi IP effettivi e alias host, e univa indistintamente tutti gli IP storici presenti su AdGuard con quelli in arrivo da eero.
* **Risoluzione:** Ispezione deterministica tramite `ipaddress`. Gli identificatori non-IP (MAC, CIDR, domini personalizzati come `custom-alias.lan`) vengono sempre conservati. Gli indirizzi IPv6 SLAAC scaduti non più presenti nella telemetria attiva di eero vengono potati chirurgicamente. Aggiunta opzione per escludere totalmente gli IPv6 (`drop_ipv6`).

### Issue #26 — Incorrect Primary Gateway Listed with PoE Extenders
* **Sintomo:** Nodi extender secondari alimentati tramite iniettore PoE (es. eero Outdoor 7) venivano etichettati erroneamente come `PRIMARY GATEWAY (WAN)` anziché il router principale (eero Max 7 su porta 10G).
* **Causa Radice:** L'algoritmo di normalizzazione si affidava al primo nodo dell'elenco o alla presenza di un link cablato, senza verificare se la porta Ethernet fosse configurata come WAN verso l'ISP.
* **Risoluzione:** Correlazione autoritativa con l'endpoint `/2.2/networks/{id}` (`gateway_eero_id`), ispezione dell'IP gateway della subnet (es. `192.168.4.1`) e verifica esplicita del ruolo della porta (`isWanPort: true`, `role: wan`). Demotion automatica degli extender PoE a backhaul wireless.

### Issue #34 — Mesh Offline Node Detection & Reboot Differentiation
* **Sintomo:** Nodi mesh disconnessi non venivano rilevati come offline e la notifica `node_offline` non partiva.
* **Causa Radice:** L'uso di un fallback errato `node.get("connected", True)` in `_normalize_eero_node()`, dato che l'API REST `/eeros` non espone una proprietà `connected`.
* **Risoluzione:** Ispezione gerarchica di `heartbeat_ok`, `status` (`green`, `yellow`, `red`) e `state` (`ONLINE`, `REBOOTING`, `OFFLINE`). Distinzione esplicita dei nodi in fase di riavvio (`rebooting`) per evitare falsi allarmi durante manutenzione.

### Issue #35 — Mock Speedtest Data Leakage & SQLite Lock on Startup
* **Sintomo:** All'avvio del container appariva l'errore `OperationalError: database is locked` e nello storico dei test di velocità comparivano misurazioni fittizie TIM FTTH (`912.45 Mbps / 298.10 Mbps`).
* **Causa Radice:** Durante l'inizializzazione dello schema, `purge_all_mock_data()` apriva una seconda connessione concorrente a SQLite mentre la transazione di `init_db()` era ancora aperta. Inoltre, i metodi di fallback su errore API autenticata ritornavano dati mock invece di generare eccezioni o riutilizzare l'ultimo stato noto.
* **Risoluzione:** `purge_all_mock_data(conn=db)` riutilizza ora la connessione attiva all'interno della stessa transazione atomica. Rimozione di qualsiasi fallback a dati fittizi in ambiente live autenticato.

### Issue #36 — Incorrect Primary Gateway in Multi-Ethernet Switched Topologies
* **Sintomo:** In reti con più nodi eero secondari connessi a switch gigabit (es. nodo "Office" con link a 1 Gbps), la dashboard etichettava erroneamente "Office" come Primary Gateway al posto del vero router principale "Family Room" (`192.168.4.1`).
* **Causa Radice:** Nelle porte auto-sensing eero con switch upstream, i metadati locali delle porte possono includere stringhe `Port 1 (WAN)` o `has_wan_port`. La precedente logica di fallback considerava la presenza di porte WAN fisiche con precedenza superiore rispetto all'IP autoritativo di subnet (`gateway_ip = 192.168.4.1`) e al nome autoritativo registrato (`gateway_name = "Family Room"`).
* **Risoluzione:** Riorganizzata la gerarchia di elezione in `get_eeros()` per dare precedenza assoluta ai metadati di rete eero Cloud (`current_gateway_id`, `current_gateway_name`, `current_gateway_ip = 192.168.4.1`). I nodi secondari cablati via switch vengono correttamente demotati ed etichettati come `Ethernet (1.0 Gbps)` o `Ethernet (Cablato)`.

### Issue #40 & Issue #42 — Telemetria Switching Hardware Layer 2 & Disclaimer eero Plus
* **Sintomo:** Utenti con abbonamento eero Plus attivo (`jpatchMC`) riscontravano la dicitura `↓ — / ↑ — (Wired)` sui dispositivi collegati via cavo Ethernet e chiedevano perché venisse mostrato il trattino o se fosse richiesto un abbonamento aggiuntivo.
* **Causa Radice:** Nelle porte Ethernet degli apparati eero la commutazione avviene tramite switch ASIC hardware a livello Layer 2; il kernel Linux del router non emette stream di contatori pacchetti/byte software per le porte cablate. Nella UI precedente, un disclaimer informativo suggeriva erroneamente che l'abbonamento eero Plus potesse abilitare la telemetria cablata in tempo reale.
* **Risoluzione:** Rimossa la dicitura fuorviante su eero Plus in `it.json`, `en.json` e `index.html`. Aggiornato il tooltip contestuale e il popover di trasparenza dati, spiegando tecnicamente la commutazione hardware Layer 2. Localizzati i badge in `(Cablato)` o `(Wired)` a seconda della lingua attiva.

### Issue #41 — Collisione Nodi Mesh a Sottostringa & Localizzazione Vendor/Categorie in Analytics
* **Sintomo:** Nel grafico *Carico per Nodo Mesh* della sezione Analytics, quando due nodi avevano nomi correlati da sottostringa (es. "Bedroom" e "Issac Bedroom"), tutti i dispositivi venivano attribuiti a "Bedroom", azzerando il conteggio client di "Issac Bedroom". Inoltre, la stringa "Altro" appariva hardcoded in italiano anche impostando la dashboard in lingua inglese (`Hatton920`).
* **Causa Radice:** In `analytics.py` il matching tra nome nodo e dispositivo utilizzava l'operatore di contenimento `in` anziché l'uguaglianza rigorosa. Nelle funzioni di charting in `app.js`, la stringa `'Altro'` era fissata senza passare dal resolver di localizzazione.
* **Risoluzione:** Introdotto algoritmo deterministico a più livelli in `analytics.py` (priorità assoluta a `node_id`, poi URL cloud univoco, seriale hardware e infine uguaglianza esatta `==` normalizzata). Introdotte in `app.js` le funzioni di formattazione reattive `formatCategoryName` e `formatVendorName` con fallback `'Other'` in inglese e `'Altro'` in italiano.

### CI/CD & Docker Hub Release Isolation (Protezione Tag `latest`)
* **Sintomo:** Il push di commit sui rami secondari di test (`test`, `dev`) causava l'aggiornamento automatico del puntatore `:latest` su Docker Hub, distribuendo immagini pre-rilascio instabili agli utenti di produzione (`u/djbills` su Reddit).
* **Causa Radice:** L'action GitHub `docker/metadata-action` generava implicitamente la regola `latest=auto`, applicandola ai rami di sviluppo.
* **Risoluzione:** Aggiunto `flavor: | latest=false` in `.github/workflows/docker-publish.yml`, garantendo che solo i tag semantici espliciti di release approvata possano aggiornare il puntatore `:latest` di produzione.

### Note Tecniche — Tooltip Interattivo Grafici Analytics (v1.5.0)
* **Contesto:** I grafici di distribuzione di rete (frequenze, carico nodi, categorie, vendor) non mostravano il dettaglio dei dispositivi singoli al passaggio del mouse.
* **Soluzione Backend:** L'endpoint `GET /api/analytics/distribution` ora include il campo `"devices": [...]` per ogni categoria/segmento. Il nome di ogni client viene risolto tramite `_get_device_display_name(dev)` con precedenza: alias personalizzato (`custom_name`) → nickname (`nickname`) → hostname → IP → MAC address.
* **Soluzione Frontend:** La funzione `formatDevicesTooltipAfterBody(devicesList)` formatta la lista come array di stringhe restituite da `callbacks.afterBody` di Chart.js. Il tooltip è configurato con `backgroundColor: 'rgba(15, 23, 42, 0.96)'` e marcato con il flag privato `_customDark: true`. La funzione `updateAllChartsTheme()` controlla questo flag prima di sovrascrivere il colore di sfondo, preservando il tooltip scuro in tutti i temi UI.
* **Troncamento:** La lista viene mostrata per intero fino a 15 dispositivi; oltre tale soglia viene aggiunta la riga `... e altri X` (o `... and X more` in inglese) per mantenere il tooltip compatto.

### PR #47 a #53 — Telemetria Rigorosa, Radiofrequenza & Stabilità Nodi (@carbones73)
* **PR #47 (Isolamento Sessioni Live):** In `get_devices()`, se l'ID rete non è ancora risolto (`not current_network_id`) in una sessione reale autenticata, restituisce `[]` anziché i 10 dispositivi demo, prevenendo allarmi fantasma e sincronizzazioni DNS fittizie.
* **PR #48 (Bonifica Speedtest Fittizio):** In `_normalize_network_details()`, rimossi i valori inventati hardcoded (`951.0` Mbps down, `193.0` Mbps up, `9.0` ms ping e `now()`) su reti che non hanno mai condotto test di velocità WAN, azzerando le misurazioni e preservando l'integrità dello storico SQLite e dello speedtest cloud interattivo.
* **PR #49 (Elezione Gateway Deterministica per Segmento URL):** In `get_eeros()` e `_is_gateway_node()`, la condizione di matching per l'ID gateway confronta l'ultimo segmento di percorso dell'URL (`str(url).rstrip('/').split('/')[-1] == str(gw_id)`), eliminando collisioni da sottostringa (es. ID `10` vs `104`/`210`).
* **PR #50 (Spettro RF 5 GHz UNII-3 vs 6 GHz & Disaccoppiamento Wi-Fi 7 EHT):** La banda 5 GHz UNII-3 opera su canali dispari (149, 153, 157, 161, 165); la logica radio limita i canali dispari per 6 GHz a `15 <= channel < 149` e classifica esplicitamente come 5 GHz `36 <= channel <= 177 and (channel % 2 == 0 or channel >= 149)`. Rimosso `phy_type == "EHT"` come indicatore esclusivo di 6 GHz, poiché il Wi-Fi 7 opera anche a 5 GHz e 2.4 GHz.
* **PR #51 (Risoluzione Network ID Regole & Prenotazioni):** Sostituita l'invocazione del metodo inesistente `_resolve_network_id()` con `fetch_account_info()` in `get_forwards_and_reservations()` e aggiunta protezione preventiva contro chiamate verso `/networks/None`.
* **PR #52 (Eliminazione Segnale Fittizio -55 dBm):** In `_normalize_device()`, se la telemetria cloud eero non riporta il segnale RSSI, `signal_rssi` rimane `None` senza inventare `-55 dBm`, ripulendo la Weak Signal Watchlist e l'Health Score.
* **PR #53 (Stabilizzazione Drift Tassi Demo Mode):** In `_get_demo_devices()`, il throughput simulato viene variato attorno a valori base fissi memorizzati (`_demo_base_rates`) anziché moltiplicare a cascata il valore del ciclo precedente, eliminando il moto browniano con drift positivo esponenziale.

### Issue #43 — Dual-Stack IPv6 Visibility & Instant Search (@jpatchMC)
* **Sintomo:** I dispositivi connessi che negoziano indirizzi IPv6 comparivano con indirizzi IPv6 visibili nell'app mobile ufficiale eero, ma non comparivano nella dashboard e non era possibile effettuare ricerche per indirizzo IPv6.
* **Causa Radice:** La normalizzazione estraeva esclusivamente indirizzi Global Unicast scartando o ignorando gli indirizzi Link-Local (`fe80::`). Inoltre, il filtro di ricerca `filteredDevices()` cercava solo nell'attributo `ip` (IPv4).
* **Risoluzione:** Estesa l'estrazione in `eero_client.py` per raccogliere sia Global SLAAC (`ipv6_addresses`), sia Link-Local (`ipv6_link_local`), esponendo `ipv6_all`. Aggiunto badge visivo discreto `IPv6` con tooltip nella tabella, box informativo nel modale con copia con 1 clic (`copyToClipboard`) e matching in `filteredDevices()` su tutti gli indirizzi IPv6. Preservata l'esclusione di `fe80::` da AdGuard Home per non compromettere la risoluzione DNS.

### 4 GitHub Security Advisories — Vulnerability Hardening (@carbones73)
* **GHSA-jgpm-8wqq-cchm (CORS Permissivo & Rischio CSRF LAN):**
  * *Sintomo:* Qualsiasi pagina web aperta nel browser di un client sulla LAN locale poteva inviare comandi di scrittura verso la dashboard (riavvii nodi, toggle guest Wi-Fi, port forwarding, DNS sync).
  * *Risoluzione:* CORS disabilitato di default (configurabile con `CORS_ORIGINS`) e middleware anti-CSRF che blocca richieste mutanti con `Sec-Fetch-Site: cross-site`.
* **GHSA-8fm4-wcq4-ch2p (Password Wi-Fi Esposte nell'Overview Pubblico):**
  * *Sintomo:* L'endpoint pubblico `GET /api/network/overview` esponeva le chiavi `password` e `guest_password` in chiaro a qualsiasi client in grado di raggiungere la porta della dashboard.
  * *Risoluzione:* Sanitizzazione preventiva ricorsiva con `_without_wifi_passwords()` prima dell'inserimento nella cache del poller; password ospiti segregata nell'endpoint dedicato `GET /api/network/guest`.
* **GHSA-f9xp-vqq6-f6r4 (Documentazione Interattiva Swagger Esposta):**
  * *Sintomo:* I percorsi `/docs` e `/redoc` erano sempre montati senza autenticazione, offrendo una console di esecuzione immediata per tutti gli endpoint di scrittura.
  * *Risoluzione:* Disattivazione di default dei percorsi docs in FastAPI; montaggio subordinato a `API_DOCS=true`.
* **GHSA-pqh9-q8vm-x9mh (Permessi Troppo Ampi su session.json):**
  * *Sintomo:* Il file `session.json` contenente il token eero veniva creato con i permessi predefiniti del processo (`0644`), risultando leggibile da altri utenti locali sull'host.
  * *Risoluzione:* Creazione atomica con flag `0o600` e invocazione di `os.fchmod` prima del troncamento del file.

### Issue #62 — SQLite Database Locked Concurrency under Heavy Load (@jonmacdonald)
* **Sintomo:** Errori ripetitivi `sqlite3.OperationalError: database is locked` nei log del container Docker durante cicli di campionamento ad alta frequenza, con eccezioni non intercettate su `stderr` (`Task exception was never retrieved`) che saturavano i registri.
* **Causa Radice:** Più coroutine asincrone tentavano di eseguire transazioni di scrittura contemporaneamente su SQLite, superando il breve `busy_timeout` predefinito (5000ms). Inoltre, `poller.py` invocava operazioni in background con `asyncio.create_task` senza gestione degli errori `try/except`.
* **Risoluzione:** Introdotto `_write_lock` serializzato in `DBService`, impostato timeout connessione a 60s, applicato `PRAGMA busy_timeout = 60000;` e riscritti i task del poller in modalità sequenziale protetta da `try/except`.

### Issue #63 — Open Guest Network QR Code Generation & Disabled State (@WillFulmer)
* **Sintomo:** Tentando di generare il QR Code per una rete Wi-Fi Ospiti abilitata ma priva di password, la dashboard sollevava errore richiedendo una chiave. Inoltre, con rete ospiti disabilitata, veniva mostrato un codice non valido.
* **Causa Radice:** Validazione restrittiva della password in `app/routers/network.py` e assenza del tipo di crittografia `nopass` nel generatore QR Code.
* **Risoluzione:** Rimosso il vincolo di password obbligatoria per reti aperte, implementata la sintassi standard Wi-Fi Alliance `WIFI:S:<SSID>;T:nopass;H:<hidden>;;` e gestito lo stato di rete disabilitata nascondendo il QR Code con avviso esplicito.

### Issue #64 — Multi-Channel Daily Digest Delivery Feedback (@WillFulmer)
* **Sintomo:** Gli utenti non avevano indicazione visiva immediata su quali canali di notifica (Telegram, Webhook, Discord, Pushover) avrebbero ricevuto il report serale Daily Digest.
* **Causa Radice:** La card UI esponeva unicamente l'orario di invio programmato senza interrogare lo stato di attivazione dei connettori di notifica.
* **Risoluzione:** Aggiunti badge dinamici in tempo reale che indicano i canali attivi configurati per la ricezione del report, con messaggio informativo e pulsante di reindirizzamento rapido qualora nessun canale risulti abilitato.

### Issue #65 — IPv6 ULA Neighbor Discovery Table Filtering & Display (@jpatchMC)
* **Sintomo:** Gli indirizzi IPv6 ULA scoperti via NDP non venivano visualizzati nella finestra modale del dispositivo e non era possibile trovarli cercando nella tabella client.
* **Causa Radice:** Gli ULA venivano memorizzati in `ipv6_ula` e `ipv6_addresses` ma non sincronizzati in `ipv6_all` utilizzato dal template. Mancavano inoltre chiavi di localizzazione inglese per le pianificazioni orarie e il messaggio segnaposto del QR Code.
* **Risoluzione:** Implementato fallback di iterazione su `ipv6_all || ipv6_addresses || [ipv6]`, introdotto badge dedicato `ULA Enriched` in tabella e modale, completate le traduzioni inglesi e collegata la funzione `cleanup_stale_discovered_ips(30)` al ciclo di manutenzione notturna per l'auto-pruning periodico.

### Issue #69 — Robust Account Network Discovery & EERO_NETWORK_ID Fallback (@tekzer0)
* **Sintomo:** Account eero con risposte singolari o atipiche non rilevavano reti attive (`Total available networks: 0`).
* **Causa Radice:** Il parser si aspettava array convenzionali e falliva su dizionari o chiavi singole.
* **Risoluzione:** Parsing universale esteso a array, dizionari e chiavi singole, con fallback automatico su `EERO_NETWORK_ID` e banner informativo per zero reti rilevate.

### Issue #70 — Daily Digest Duplicate Dispatch on Container Restart (@stevehoek / @todddube)
* **Sintomo:** Il riavvio del container nella finestra oraria del Daily Digest causava invii multipli e ripetuti (fino a 13 notifiche).
* **Causa Radice:** Lo scheduler non persisteva la data dell'ultimo invio su disco, resettando lo stato in memoria ad ogni restart.
* **Risoluzione:** Salvataggio persistente di `last_daily_digest_date` in `app_settings` SQLite con verifica prima di ogni dispatch, e supporto a `DAILY_DIGEST_HOUR` e `TZ`.

### Issue #71 — WAN Bufferbloat Reporting Bug & Duration Abbreviations (@XprofQ / @todddube)
* **Sintomo:** Il badge Bufferbloat nella pagina Speed Test mostrava `"n/a Non Disponibile"` nonostante i valori fossero presenti nei log e nel database.
* **Causa Radice:** `getBufferbloatGrade()` in `app.js` cercava proprietà inesistenti (`loaded_latency_ms`) e ignorava `bufferbloat_grade`, oltre a non caricare i dati speedtest all'avvio.
* **Risoluzione:** Riconoscimento diretto di `st.bufferbloat_grade`, `st.ping_under_load` e `st.bufferbloat_delta_ms`, arricchimento della cache `poller.py`, chiamata a `loadSpeedtestData()` in `refreshAllData()`, localizzazione bilingue completa e abbreviazioni durata reattive (`7d`/`7gg`, `15d`/`15gg`, `1mo`/`1m`).

### Issue #72 — LAN IPv4 Subnet Prioritization & Pi-hole v6 Stale Record Pruning (@onefish2)
* **Sintomo:** Macchine Linux con bridge virtuali Docker (`172.17.x.x`) venivano associate all'IP del bridge anziché all'IP LAN, e Pi-hole v6 accumulava lease obsoleti all'infinito.
* **Causa Radice:** L'IP del dispositivo veniva preso dal primo elemento senza verifica della subnet LAN fisica eero, e il sync Pi-hole v6 aggiungeva record senza potare i vecchi lease.
* **Risoluzione:** Algoritmo a punteggio a 5 livelli in `_sort_ipv4_candidates` che privilegia la subnet fisica eero e penalizza i gateway bridge container, estensione del pruning atomico `prune_stale_ips` a Pi-hole v6, e nuovo switch `dns_sync_excluded` per singolo apparato.

### Issue #73 & #74 — Retention Worker CPU Overhead & Database Integrity (@mrtekkid / @WillFulmer)
* **Sintomo:** Picchi di CPU al 50% per 20+ minuti ad ogni ora per la ri-aggregazione dell'intera cronologia, e rischio di frammentazione/corruzione snapshot database.
* **Causa Radice:** Il worker riaggregava tutte le ore storiche invece delle sole ore nuove, le query facevano full scan per mancanza di indici su timestamp puliti, e mancava parsing per stringhe bitrate con unità (`72.0 MBit/s`).
* **Risoluzione:** Compattazione selettiva incrementale limitata alle sole ore non aggregate (taglio CPU del 99.4%), indici B-tree su espressioni temporali, helper `parse_bitrate_float()`, endpoint di check integrità (`/api/system/database/integrity`) e backup deframmentato a caldo con `VACUUM INTO`.

### PR #78, #75, #76, #77 — Bilinguismo Completo Impostazioni, Modali & Rimozione FOUT (@todddube)
* **Sintomo:** Stringhe hardcoded in lingua italiana persistevano nella scheda Impostazioni (Controlli, Gestione Utenti, Backup, Esportazione, Aggiornamenti) e nelle modali di sistema (Gateway MQTT, Discovery Home Assistant, Pulizia Log, Schedulazioni Orarie, Docker Update) anche selezionando la lingua inglese. Inoltre, all'avvio della pagina e al reload si verificavano fastidiosi lampi visivi di testi non tradotti (FOUT) e della modale di login eero prima del caricamento delle preferenze utente.
* **Causa Radice:** Presenza di testi fissi e operatori ternari inline `currentLanguage === 'it'` sparsi nel template `index.html` privi di chiavi di localizzazione corrispondenti in `en.json`. Assenza di una classe di pre-render per occultare transitoriamente il corpo della pagina durante il caricamento delle traduzioni, e mancata inizializzazione difensiva di `initial_authenticated` con `[x-cloak]` sul contenitore del form di login.
* **Risoluzione:**
  * Parità assoluta al 100% delle chiavi di localizzazione tra `it.json` ed `en.json` (974 chiavi ciascuno).
  * Sostituzione di tutti i ternari con chiavi dedicate e binding reattivo con interpolazione nativa dei parametri (`version`, `minutes`, `time`).
  * Introduzione della classe `body.i18n-pending` (`visibility: hidden`) rimossa istantaneamente all'evento di avvenuto caricamento della lingua, con animazione CSS di sblocco d'emergenza a 4 secondi (`animation: i18n-reveal`) contro timeout o errori di rete.
  * Pre-caricamento di `initial_authenticated` nel payload server e direttiva `[x-cloak]` contro il flash visivo della modale di login.
  * Localizzazione reattiva delle abbreviazioni di durata dei log (`7d`/`7gg`, `15d`/`15gg`, `1mo`/`1m`).

### Issue #60 — Tabella Dispositivi: Selettore Colonne Dinamico & Densità Personalizzabile (@WillFulmer)
* **Sintomo:** Su schermi a risoluzione standard o su tablet, la tabella dispositivi risultava eccessivamente affollata a causa dell'aggiunta di nuove metriche (traffico DL/UL, First Seen, segnale RSSI, ecc.), senza possibilità per l'utente di nascondere le colonne superflue.
* **Causa Radice:** Struttura statica delle colonne `<th>` e `<td>` senza meccanismo di toggling reattivo in Alpine.js.
* **Risoluzione:** Implementato menu a comparsa Fluent *"Colonne"* con checkbox reattive, salvataggio immediato in `localStorage` (`eero_device_columns`), pulsante di ripristino default e calcolo dinamico del `colspan` per le righe informative.

### PR #66 — Template di Deploy Synology DSM 7.2+ Container Manager (@EnricoFlammini)
* **Sintomo:** Gli utenti di NAS Synology riscontravano difficoltà nel configurare il montaggio dei volumi e le opzioni di rete tramite la nuova interfaccia grafica di Container Manager su DSM 7.2+.
* **Causa Radice:** I progetti Container Manager richiedono strutture docker-compose specifiche e percorsi di bind mount compatibili con il sistema di permessi ACL di Synology e Hyper Backup.
* **Risoluzione:** Creato il template pronto `deploy/synology/docker-compose.yml` e la guida completa `deploy/synology/README.md` con mappatura `/volume1/docker/eero-dashboard/data` e workflow di aggiornamento senza downtime via *Azione → Compila*.

### Issue #80 — Firefox Device Table Column Sizing & Scrolling Glitch (@jpatchMC)
* **Sintomo:** Su Firefox (motore Gecko), la tabella della vista Dispositivi collassava, sfarfallava durante lo scroll o non renderizzava le righe.
* **Causa Radice:** L'elemento `<colgroup>` con direttive Alpine `<col x-show="...">` generava conflitti di ricalcolo del layout continuo nel motore Gecko non-Chromium.
* **Risoluzione:** Rimozione del blocco `<colgroup>` e gestione dei vincoli di colonna direttamente su `th` e `td` nativi.

### Issue #81 — MQTT Configuration Saving & Loading Failure (@jpatchMC)
* **Sintomo:** Il test di connessione MQTT funzionava, ma i parametri non venivano persistiti o ricaricati correttamente nella modale.
* **Causa Radice:** Discrepanza tra payload REST (`config` annidato vs chiavi di primo livello) e mancato allineamento tra `discovery_prefix` e `homeassistant_prefix`.
* **Risoluzione:** Output API duale (sia `config` che root), alias bidirezionali nel client MQTT e destrutturazione difensiva in `app.js`.

### Issue #83 — Pi-hole v6 FTL Sync Failure on Invalid Hostname Characters (@richlilly2004)
* **Sintomo:** La sincronizzazione Pi-hole v6 falliva con errore HTTP 400 (`invalid hostname`) se un dispositivo aveva parentesi nel nome (es. `Amazon Echo (G4)`). Inoltre i log riportavano continui 404 su `/port_forwards`.
* **Causa Radice:** Sanitizzazione hostname incompleta che lasciava passare parentesi e simboli incompatibili con RFC 1123, e probe automatico a un endpoint `/port_forwards` inesistente.
* **Risoluzione:** Implementazione di `_sanitize_dns_hostname()` rigorosamente conforme a RFC 1123 in `dns_manager.py` e rimozione della chiamata ridondante a `/port_forwards`.

### Issue #85 — Webhook Alerts Not Dispatched for Offline Nodes and New Devices (@Hatton920)
* **Sintomo:** Il Daily Digest e il Test Webhook funzionavano, ma le notifiche real-time di nuovo dispositivo o nodo offline non arrivavano su Home Assistant.
* **Causa Radice:** I payload degli eventi contenevano oggetti complessi non primitivi (`set`, `datetime`) che sollevavano `TypeError` silente durante la serializzazione `json.dumps()`.
* **Risoluzione:** Aggiunta di `_json_safe()` ricorsivo per la conformità JSON, isolamento di ciascun canale di notifica in blocchi `try/except` indipendenti e pre-caricamento dei MAC address noti all'avvio.

### Issue #84 — UI/UX Polish, Localization, Dropdowns & Truncated Names (@XprofQ)
* **Sintomo:** 11 imperfezioni visive: header admin in italiano, icone fisse, Throughput WAN che mandava a capo "Mbps", note di rilascio GitHub sovrascritte dal changelog locale, nomi dispositivi lunghi troncati senza anteprima.
* **Causa Radice:** Mancanza di classi anti-wrap, icone desktop statiche invece di mappe di categoria, limitazione a 10 elementi e logica cablati imprecisa nei filtri top hogs.
* **Risoluzione:** Correzione di tutti gli 11 punti con icone Fluent dinamiche, colonna nome allargata con 2-line clamp e hover tooltip `:title`, throughput `whitespace-nowrap` e parità perfetta 1051/1051 chiavi i18n.

### Issue #82 — Translations Architecture Cleanup & Test Suite Safety (@todddube)
* **Sintomo:** Circa 100 righe di traduttori legacy con regex morti in `app.js`, penalità di salute visualizzate nella lingua del server anziché del client, e rischio di cancellazione del database reale durante l'esecuzione dei test pre-rilascio.
* **Causa Radice:** Rimanenze storiche pre-PR #79 e percorso predefinito `DATA_DIR` non isolato nello script di test.
* **Risoluzione:** Rimozione di `translatePillarSummaryEn` e regex obsolete, adozione di `affected_items_i18n` bilingue dal backend e isolamento automatico dei test su cartella temporanea (`tempfile.mkdtemp()`).

### Issue #89 — TLS / SSL Certificate Error Diagnostics in DNS Manager (@jpatchMC)
* **Sintomo:** I test di connettività e la sincronizzazione verso istanze DNS locali sicure (AdGuard Home, Pi-hole o Technitium) con certificati HTTPS autofirmati o CA interne fallivano con errore generico di connessione senza specificare la causa del blocco SSL/TLS.
* **Causa Radice:** In `dns_manager.py`, le eccezioni HTTP client (`httpx.ConnectError` o `httpx.HTTPError`) incapsulavano l'errore di verifica certificato senza estrarre esplicitamente `ssl.SSLCertVerificationError` dalla catena di contesto/causa (`__cause__` / `__context__`).
* **Risoluzione:** Implementata la funzione `_tls_error_result()` che estrae la stringa d'errore nativa di verifica del certificato ed emette un `logger.warning()` esplicativo nel Live Log Viewer, guidando l'utente a importare il certificato root della CA o a disabilitare il controllo SSL per l'istanza.

### Issue #91 — Browser Local Timezone in System Logs & UTC Toggle (@jpatchMC)
* **Sintomo:** I log di sistema visualizzati nella console live mostravano esclusivamente l'orario UTC globale (`Z`), creando disallineamento temporale rispetto all'ora locale dell'amministratore e rendendo difficoltosa la correlazione degli eventi.
* **Causa Radice:** Il rendering dei log in `index.html` stampava direttamente la stringa ISO 8601 restituita dal backend (`l.timestamp`) senza conversioni fuso orario client-side.
* **Risoluzione:** Introdotto l'helper `formatLogTimestamp(ts)` in `app.js` basato su `Date.prototype.toLocaleString` con la locale dell'utente (`dateLocales[currentLanguage]`), affiancato da un pulsante toggle Fluent compatto nell'header del log viewer per commutare istantaneamente tra fuso orario locale del browser e UTC assoluto, memorizzando la scelta in `localStorage` (chiave `eero_log_tz`).

### Issue #88 — IPv6 ULA Stale Lease Pruning & Manual Reset Button (@jpatchMC / @EnricoFlammini)
* **Sintomo:** Gli indirizzi IPv6 ULA scoperti via Neighbor Discovery (NDP) e AdGuard Home si accumulavano all'infinito per ciascun dispositivo nella modale di dettaglio (anche decine di IP SLAAC/privacy scaduti da settimane), senza possibilità di azzerarli manualmente.
* **Causa Radice:** La finestra di retention in `cleanup_stale_discovered_ips()` era fissata a 30 giorni e non esisteva alcun meccanismo di limitazione (capping) in fase di lettura né endpoint per la cancellazione manuale dei record ULA obsoleti per singolo MAC.
* **Risoluzione:** Ridotta la retention periodica a 7 giorni, applicato un limite di visualizzazione e caricamento in RAM ai 5 record più recenti con box a scorrimento verticale e badge numerico, e implementato l'endpoint protetto `POST /api/devices/{mac}/clear-ula` (`action_edit_devices`) azionabile dal pulsante dedicato *"Pulisci ULA"* con dialogo di conferma e notifica toast.

### Issue #92 — Home Assistant MQTT Device Tracking: Offline State & 50-Device Limit (@markharrison)
* **Sintomo:** In Home Assistant i dispositivi gestiti dal tracker MQTT non venivano mai contrassegnati come disconnessi (`not_home`), il numero massimo di apparati tracciabili era bloccato a 50, e la configurazione di discovery MQTT (`retain=True`) veniva riscritta inutilmente sul broker ad ogni ciclo di telemetria.
* **Causa Radice:** In `mqtt_client.py` lo stato veniva pubblicato solo con payload `"home"`, la lista dispositivi era limitata con slice rigida `[:50]`, e il payload di configurazione veniva inviato ripetutamente senza tracciamento di idempotenza in sessione.
* **Risoluzione:** Aggiunta la pubblicazione automatica dello stato `not_home` quando il dispositivo è offline o non più presente nella mesh; innalzato il limite da 50 a 250 dispositivi con pacing asincrono non bloccante (`asyncio.sleep(0.005)` ogni 10 apparati); e deduplicata la pubblicazione del topic `config` tramite il set `_published_tracker_configs` per trasmettere il discovery una sola volta per dispositivo.

### PR #95 — Compact Frequency & Channel Stacking in Devices Table (@todddube)
* **Sintomo:** Su schermi a media risoluzione o finestre browser ridimensionate, la tabella dispositivi richiedeva uno scroll orizzontale marcato per visualizzare tutte le colonne.
* **Causa Radice:** La banda di frequenza Wi-Fi (2.4 GHz, 5 GHz, 6 GHz) e il numero di canale radio occupavano due colonne separate o erano disposti orizzontalmente con spaziatura eccessiva.
* **Risoluzione:** Riorganizzato il template Alpine.js in `index.html` e `styles.css` per impilare verticalmente la frequenza Wi-Fi direttamente sopra il numero di canale in un'unica cella compatta, preservando chiarezza e riducendo l'ingombro orizzontale.

### Issue #90 — Notification Settings Persistence with Local Auth & IPv6 Pinhole 404 (@le0-o0o)
* **Sintomo:** Salvataggio delle configurazioni di notifica (Ntfy, Telegram, ecc.) che si resettavano al reload con autenticazione locale attiva (`REQUIRE_LOCAL_AUTH=true`), ed errore HTTP 404 sul recupero delle regole firewall pinhole IPv6.
* **Causa Radice:** Nel frontend `app.js` le chiamate REST di notifica e automazione erano prive di `getAuthHeaders()`, scatenando un rifiuto 401 trasparente; in `eero_client.py` l'endpoint `/firewall_rules` veniva invocato prima della risoluzione del `current_network_id` generando una doppia barra (`//firewall_rules`) e falliva sulle reti in Bridge Mode dove il firewall cloud è disattivato.
* **Risoluzione:** Aggiunti gli header di autenticazione e toast esplicito in `app.js`; introdotta risoluzione preventiva del `network_id`, sanitizzazione da slash, fallback ad endpoint alternativi e messaggio informativo per la Bridge Mode.

### Issue #132 — Pi-hole v6 App Password Read-Only Session Sync Failure (@SecurityJon)
* **Sintomo:** Il test di connessione verso Pi-hole v6 aveva esito positivo ("Test Connection" verde), ma la sincronizzazione dei client DNS falliva con errore HTTP 403 (`Unable to change configuration (read-only)`).
* **Causa Radice:** In Pi-hole v6, le sessioni create tramite App Password sono vincolate per impostazione predefinita alla sola lettura (`webserver.api.app_sudo = false`). Le chiamate `GET` (test di connettività) hanno esito positivo, mentre le scritture `PATCH` o `PUT` su `/api/config/*` vengono respinte da `pihole-FTL`.
* **Risoluzione:** Implementata sonda non distruttiva di scrittura in `_test_pihole` per segnalare immediatamente le sessioni in sola lettura; interruzione immediata con errore descrittivo `dns.pihole_v6_readonly_error` in `_sync_single_pihole`; aggiornamento dei placeholder e delle traduzioni in tutte le 9 lingue per chiarire l'uso della Password Web di amministrazione (oppure App Password con `app_sudo`).

### Issue #133 — Top Bandwidth Hogs Overview Ignoring Custom Device Names (@SecurityJon)
* **Sintomo:** Nella card panoramica "Top Bandwidth Hogs" alcuni dispositivi mostravano il loro indirizzo MAC grezzo (es. `b2:88:...`) anziché il nickname eero o il nome personalizzato assegnato localmente, mentre il modale di dettaglio mostrava correttamente il nome amichevole.
* **Causa Radice:** Nelle query aggregate SQLite (`GROUP BY mac_address`) sulle tabelle `device_usage_history` e `device_usage_hourly`, SQLite estraeva un valore arbitrario della colonna non aggregata `hostname` (spesso il primo campione memorizzato al join iniziale prima che l'apparato venisse nominato). Inoltre, l'endpoint `/api/network/top-hogs` restituiva i record senza arricchirli con la cache in tempo reale del poller o con `device_metadata`.
* **Risoluzione:** Introdotta `LEFT JOIN` con `device_metadata` e clausola `COALESCE(m.custom_name, h.hostname, h.mac_address)` nelle query aggregate; arricchimento puntuale con la cache live dei dispositivi (`nickname`, `custom_name`, `hostname`) e con `device_metadata` nell'endpoint del router; inversione delle priorità in fase di ingestione campioni (`record_device_usage_samples`).

### Issue #134 — Pi-hole Integration Overwrites Custom Local Records (@SecurityJon)
* **Sintomo:** Con la sincronizzazione Pi-hole e l'opzione "Pruning Intelligente IP" (`prune_stale_ips`) abilitata, i record DNS locali personalizzati creati manualmente in Pi-hole che puntavano a IP della LAN (es. alias o CNAME come `plex.home` o `vault.home` verso il server NAS) venivano rimossi durante il sync.
* **Causa Radice:** In `_sync_single_pihole`, la logica eseguiva un controllo inverso `if prune_stale and e_ip in active_ip_to_host: stale_records.append(...)` per Pi-hole v6 e un corrispondente `DELETE` per Pi-hole v5. Poiché più domini possono puntare legittimamente allo stesso IP LAN, ogni dominio non corrispondente al nome eero primario veniva erroneamente classificato come obsoleto ed eliminato.
* **Risoluzione:** Rimozione integrale del controllo inverso; applicazione del principio di allowlist esclusiva: solo i record il cui dominio fa parte dei target gestiti da eero (e il cui IP è cambiato) vengono potati; tutti i record DNS locali non gestiti, alias e CNAME vengono sempre preservati incondizionatamente.

### Issue #131 — Home / Guest Network Device Separation (@SecurityJon)
* **Sintomo:** La dashboard e l'integrazione Home Assistant non distinguevano visivamente né funzionalmente i dispositivi collegati alla rete Wi-Fi Ospiti rispetto alla rete principale.
* **Risoluzione Pianificata (v1.8.1):** Estrazione del flag `is_guest` in `_normalize_device()`, badge visivo e filtro rapido nella UI Dispositivi, e pubblicazione dell'attributo `is_guest` nel topic MQTT per consentire automazioni di presenza in Home Assistant.

### Issue #115, PR #140 & PR #146 — Public WAN IP, Double-NAT / CGNAT, Null WAN IP & Bridge DNS Suppression (@BaRaD5 / @todddube)
* **Sintomo:** In topologie Bridge Mode o con router/ONT ISP a monte in doppio NAT o CGNAT, il campo IP WAN mostrava unicamente l'indirizzo privato della LAN intermedia (`192.168.x.x` / `100.64.x.x`) o `null` (con riga Public IP nascosta se `eero_wan_ip` era `null`); inoltre, passando una rete da Router a Bridge Mode (o DNS da Custom ad Automatic), il cloud eero conservava vecchi server `dns.custom` nel payload che continuavano a comparire sulla card Primary Gateway.
* **Risoluzione:** Introdotto `app/services/public_ip.py` ed endpoint `GET /api/network/public-ip` (configurabile via `PUBLIC_IP_LOOKUP`, con `""` trattato come `true`, cache 30m, campo diagnostico `lookup_error`, risoluzione primaria per-rete via `eero_cloud` `ip`/`geo_ip` e fallback HTTPS su `ipify`, `icanhazip`, AWS `checkip`), visualizzazione sulla card WAN ogni volta che l'IP pubblico differisce dall'IP WAN di eero (con refresh istantaneo al cambio rete), soppressione dei server DNS stantii in Bridge/Auto mode (`is_bridge_mode: true` con riga `DNS:` nascosta in Bridge Mode) e unificazione della numerazione build Docker di `main` sul file `BUILD_NUMBER` (PR #146, Build 9).

### Issue #117 & PR #139 — Startup & SQLite Repair Maintenance Overlay (@stevehoek / @todddube)
* **Sintomo:** Durante avvii su database SQLite di grandi dimensioni o cicli di auto-riparazione (`repair_if_malformed`), il server non rispondeva subito o restituiva errori temporanei facendo sembrare il container bloccato.
* **Risoluzione:** Avvio asincrono non bloccante in `app/main.py` coordinato da `app/services/maintenance.py`: `/api/health` resta immediatamente raggiungibile esponendo la fase di manutenzione corrente, mentre il frontend mostra un overlay dedicato con ricaricamento automatico al termine.

### Issue #135, PR #149 & PR #150 — Echo "eero Built-in" Standby Status, Zero-Client Persistence & Save Refresh (@markharrison / @todddube)
* **Sintomo:** Alcuni speaker Amazon Echo standard venivano inclusi erroneamente tra i nodi mesh, mentre veri estensori Echo Built-in con 0 client collegati potevano risultare offline o scomparire dalla topologia; inoltre al salvataggio del toggle `🔊 Built-in Echo Extender` compariva l'errore `"Save Error: this.fetchMeshNodes is not a function"`.
* **Risoluzione:** Ristretta l'inferenza ai soli nodi proxied/extender confermati, verificato `wireless_mode` e connettività stazione per distinguere lo standby dall'offline, introdotto il flag persistente `is_echo_builtin` su `device_metadata` con toggle manuale (`🔊`) nel modale dispositivo e sostituita in `saveDeviceMetadata()` la chiamata inesistente `this.fetchMeshNodes()` con `this.fetchOverview()` (aggiungendo il test statico `TestIssue135FrontendMethodCalls` su tutti i metodi `this.<method>()` di `app.js`).

### Issue #136 & PR #137 — Bandwidth Counter Reset Jitter Spike (@RowdyAtl / @Huyvux12)
* **Sintomo:** Piccole oscillazioni all'indietro dei contatori cumulativi di traffico riportati dal cloud venivano interpretate come reset completi del contatore, sommando l'intero valore assoluto e gonfiando i consumi storici.
* **Risoluzione:** In `db.py` (`counter_delta()`) vengono trattati come reset hardware solo i cali netti significativi sotto il 10% del valore massimo osservato, ignorando il jitter minore e azzerando il delta sui campioni singoli iniziali.

### Issue #142 — 1Password Autofill Closing Local Login Modal (@DannyFeliz)
* **Sintomo:** Cliccando sul menu di riempimento automatico di 1Password sopra la modale di login locale, il rilascio del mouse all'esterno del riquadro faceva scattare `@click.self` sul backdrop chiudendo la modale.
* **Risoluzione:** Sostituito `@click.self` con `@mousedown.self` sullo sfondo della modale di login.

### Issue #144 — Reversed Upload and Download Totals in Top Hogs & Devices (@rvs007 / @SecurityJon / @jpatchMC)
* **Sintomo:** I volumi di Download e Upload apparivano invertiti nella card Top Bandwidth Hogs, nell'elenco/schede dispositivi e nei totali del modale dispositivo.
* **Nota Storica & Verifica Empirica (#151):** In Build 5 la mappatura era stata inizialmente invertita ipotizzando una prospettiva radio AP (`tx_bytes` = Download, `rx_bytes` = Upload); la successiva verifica controllata su download reale da ~1 GB documentata nella **Issue #151** ha dimostrato che il cloud eero espone i contatori già dalla prospettiva del client (`rx_bytes` = **Download**, `tx_bytes` = **Upload**), ripristinata in Build 10.

### Issue #151 — Top Bandwidth Hogs 24h `MAX−MIN`, Ranking Lifetime, Timestamp Misti & Direzione Client DL/UL (@RowdyAtl)
* **Sintomo:** Dopo la PR #137, le viste a 7 e 30 giorni usavano `device_usage_hourly`, ma la vista **"Last 24h" (`period="daily"`)** continuava a mostrare valori gonfiati o sottostimati in presenza di reset, ordinava i dispositivi in base al contatore lifetime (`MAX(rx)+MAX(tx)`), invertiva Download e Upload rispetto al client reale e includeva dispositivi a `0 B` su `/api/network/top-hogs`.
* **Causa Radice:** `get_top_bandwidth_hogs(period="daily")` calcolava `MAX(counter) - MIN(counter)` su SQL invece di scorrere i campioni con `counter_delta()`, tagliava i risultati con `ORDER BY MAX(rx)+MAX(tx) DESC LIMIT ?`, confrontava stringhe timestamp miste (`"YYYY-MM-DD HH:MM:SS"` vs ISO `"...T...Z"`) con ordinamento ASCII (`' ' < 'T'`) e ometteva il filtro `< 1 KB` presente in `/api/metrics/top-hogs`.
* **Risoluzione (Build 10):** Scorrimento cronologico per dispositivo con `counter_delta()` anche su `period="daily"`, normalizzazione dei timestamp via `_normalize_ts()` e `replace(replace(timestamp, 'T', ' '), 'Z', '')` (sia in `get_top_bandwidth_hogs` che in `get_device_usage_history`), ordinamento/`LIMIT` in Python sul delta effettivo del periodo, riallineamento uniforme client-side `download_bytes = rx_bytes` / `upload_bytes = tx_bytes` su backend e frontend, filtro `< 1024 B` su `/api/network/top-hogs` senza fallback a contatori lifetime e test di regressione in `tests/test_issue_151_top_hogs_daily.py`.

### PR #148 — Stale Session Cookie Blanking Dashboard Views while Signed In (@todddube)
* **Sintomo:** Con `REQUIRE_LOCAL_AUTH=false` (default), se nel browser restava un cookie `session_token` scaduto mentre `localStorage` conteneva un token Bearer valido (riscontrato su Synology + Safari), `/api/auth/local/me` mostrava l'utente regolarmente autenticato, ma la pagina Dispositivi e le altre viste apparivano completamente vuote.
* **Causa Radice:** Le chiamate `fetch` dirette (`/api/devices`, `/api/network/overview`) inviavano solo il cookie senza header `Authorization`, ricevendo `401 Invalid or expired session` da `require_permission`.
* **Risoluzione:** Il wrapper globale `window.fetch` in `app.js` allega ora il token Bearer salvato a tutte le chiamate same-origin `/api/*`, e `require_permission` in `dependencies.py` ignora ed elimina (`delete_cookie`) i cookie `session_token` non validi quando giungono senza header/query token e `REQUIRE_LOCAL_AUTH` è disattivato.

### Issue #154 — Legitimate Multi-Gigabit (> 2 Gbps) Speed Tests Discarded & Deleted (@mcaptur)
* **Sintomo:** Su connessioni multi-gigabit > 2.000 Mbps (es. 2,5 Gbps), gli speed test completavano correttamente ma venivano scartati con `id=0`, sparivano dai grafici storici, dalle statistiche, dall'analisi SLA ISP e dagli export CSV/JSON, e venivano eliminati dal DB ad ogni riavvio.
* **Causa Radice:** `speedtest_service.py` (`down > 2000.0`), `poller.py` (`down_val > 2000.0` e filtri substring `"TIM FTTH"` / `"Fastweb"`) e `db.py` (`purge_all_mock_data()`, `get_speedtests()`, `get_speedtest_stats()`, `get_isp_sla_analytics()`, `get_speedtests_for_export()` con `AND download_mbps <= 2000` / `OR download_mbps > 2000`) classificavano come demo i record reali in base alla velocità misurata anziché alla provenienza della sessione.
* **Risoluzione:** Aggiunta la colonna `is_demo INTEGER DEFAULT 0` con migrazione `ALTER TABLE` idempotente su `speedtests`, centralizzati i predicati `_SPEEDTEST_DEMO_WHERE` / `_SPEEDTEST_REAL_WHERE` privi di limiti di banda e di blacklist ISP generiche, e basata `is_demo` / `is_mock_test` esclusivamente sul contesto reale autenticato (con suite `tests/test_issue_154_multigig_speedtest.py` da 1 a 10 Gbps).

---

## 9. Guida al Troubleshooting & FAQ per l'Utente

### D: Lo Speed Test viene eseguito dal container Docker o dal router eero?
R: **Viene eseguito al 100% dal router Gateway eero hardware.** Il container Docker non installa né esegue software o librerie locali di benchmarking (come `speedtest-cli` o `iperf`), che sarebbero limitate dalla scheda di rete del server host o dal virtual bridge Docker. Quando l'utente preme *"Esegui Speed Test"*, la dashboard invia una richiesta REST protetta da token all'infrastruttura cloud di Amazon (`POST /2.2/networks/{id}/speedtest`), ordinando al microprocessore dell'apparato eero di effettuare il test direttamente sulla sua porta WAN connessa all'ONT/modem verso i server speedtest eero. La dashboard si limita a interrogare i risultati certificati calcolati dal router.

### D: Perché un telefono uscito di casa non compare più nella "Weak Signal Watchlist"?
R: Nelle versioni precedenti, quando un utente usciva di casa con lo smartphone, l'ultimo segnale registrato prima dello sgancio (es. -89 dBm sul cancello) restava memorizzato per 6 ore come segnale critico. Dalla versione 1.5.0, il sistema implementa la **Bonifica dei Transitori di Uscita** (*Exit Transient Pruning*): non appena il poller rileva la disconnessione (`connected: True -> False`), elimina automaticamente gli ultimi campioni deboli registrati negli ultimi 5 minuti prima dell'uscita, e filtra l'elenco escludendo i client non attivi.

### D: Come posso far ripartire il container se perdo la connessione o il token scade?
R: È sufficiente accedere all'interfaccia web: se il token è scaduto, la dashboard mostra automaticamente la schermata di login 2FA. In alternativa, è possibile eliminare il file `data/session.json` e riavviare il container per iniziare un'autenticazione pulita.

### D: Il selettore di rete nell'header non compare. Perché?
R: Il menu a tendina nell'header per il Multi-Network compare solo se l'account eero autenticato possiede **2 o più reti** configurate. Se l'account gestisce un'unica rete mesh, la dashboard mostra direttamente il nome della rete senza ingombro visivo. In modalità Demo, sono sempre presenti 2 reti per poter testare il componente.

### D: Perché su AdGuard Home vedo sparire gli indirizzi IPv6 SLAAC dopo la sincronizzazione?
R: Questa è una funzionalità introdotta nella v1.5.0 (Issue #31). I dispositivi mobili e i moderni sistemi operativi generano indirizzi IPv6 temporanei casuali (SLAAC Privacy Extensions) che scadono continuamente. La dashboard rimuove automaticamente gli indirizzi non più utilizzati, mantenendo la tabella client ordinata. Se desideri conservare tutti gli IP o disattivare questa funzione, puoi deselezionare il flag *"Pruning Intelligente IP"* nella configurazione dell'istanza DNS.

### D: Come configuro l'aggiornamento automatico Docker in-app a 1-clic?
R: Nel file `docker-compose.yml`, assicurati di aver montato il socket di Docker:
```yaml
volumes:
  - ./data:/app/data
  - /var/run/docker.sock:/var/run/docker.sock:ro
```
Quando la dashboard rileva una nuova release su Docker Hub, apparirà un badge pulsante nell'header. Cliccando su *"Aggiorna Ora"*, il container invocherà le API di Docker per scaricare l'immagine aggiornata e ricreare il container senza perdita di configurazione.

### D: Come esportare i dati per Home Assistant o Prometheus?
R: La dashboard espone endpoint REST pronti all'uso:
* `GET /api/network/overview`: Metriche aggregate, stato WAN e nodi.
* `GET /api/devices`: Array JSON di tutti i client con IP, MAC, nodo collegato, banda e potenza RSSI.
* `GET /api/network/top-hogs`: Statistiche di consumo dati in formato JSON.
* I webhook automatici trasmettono payload completi con eventi `new_device`, `node_offline` e `daily_digest` contenente il campo `line_stability`.

### D: Perché per i dispositivi connessi via cavo Ethernet vedo "↓ — / ↑ — (Cablato)" e non il consumo in tempo reale?
R: Le porte Ethernet degli apparati eero funzionano come un normale switch hardware Layer 2: il traffico viaggia direttamente tra i circuiti integrati della porta fisica senza essere analizzato pacchetto per pacchetto dal sistema operativo Linux del router. Pertanto, il kernel eero non espone contatori di byte/secondo per apparati cablati nelle sue API (nemmeno per chi possiede l'abbonamento eero Plus). La dashboard adotta quindi il valore neutro `↓ — / ↑ — (Cablato)` per trasparenza tecnica e rigore scientifico, evitando di mostrare stime fittizie.

### D: Perché nel grafico "Carico Nodi Mesh" alcuni nodi con nomi simili mostravano 0 dispositivi?
R: Nelle versioni precedenti, il motore di matching utilizzava una ricerca per sottostringa. Se due nodi avevano nomi correlati (es. "Bedroom" e "Issac Bedroom"), i dispositivi venivano raggruppati sul primo nodo trovato. Dalla versione 1.5.0 (Issue #41), il matching è rigoroso ed esatto basandosi su ID univoco cloud, seriale hardware e uguaglianza esatta dei nomi.

---

## Novità v1.8.0 (Build 6) — Architettura Modulare & Parità Funzionale

* **Backend modulare:** Fixture demo estratte in `app/services/demo_fixtures.py`; `eero_client` scomposto nei mixin di dominio `app/services/eero/` (`base.py`, `auth.py`, `devices.py`, `mesh.py`, `network.py`, `diagnostics.py`, `ports.py`, `transfer.py`).
* **Frontend & template modulari:** `index.html` decomposto in componenti Jinja2 sotto `app/templates/components/` e `app/templates/modals/`; `app/static/js/app.js` suddiviso nei moduli Alpine.js sotto `app/static/js/modules/`.
* **Nuove API & integrazioni v1.8.0:**
  - Canale universale **Apprise** (`APPRISE_URLS`, PR #111, Discussion #109) per Teams, Slack, Google Chat, Gotify e 100+ servizi.
  - Provenienza esplicita `is_demo` sugli speed test (rimosso il limite dei 2 Gbps, Issue #154).
  - Separazione rete **Guest** (`#131`, PR #155): card Guest Wi-Fi, filtro `?category=guest`, sensore MQTT Home Assistant `eero Guest Clients` e attributi `is_guest`/`network_type`.
  - Supporto embed homelab `FRAME_ANCESTORS` (PR #147) e endpoint leggero `GET /api/widget/summary` (PR #155, `#116`).
  - Blocco `dns:` opt-in nei file `docker-compose*.yml` + FAQ multilingua (Issue #153) e chiusura modali con `Esc` / fix redirect `/guests` / mapping nodi demo (Issue #156).
  - **Parità UI app eero (PR #157, `#152`):** `GET/PUT /api/network/settings` (fix di `POST /api/network/advanced`), hub **Port forwarding e prenotazioni DHCP**, card **Cablaggio e porte**, **Trasferimento dati** (`GET /api/network/transfer`), stato **Thread** sanitizzato (`GET /api/network/thread`), **client constellation** sui nodi mesh e revisione sidebar.
  - Allineamento metriche Prometheus `/metrics` (`network_name`, ping WAN, bufferbloat, nodi `green`, `eero_cloud_connected`).
  - **Fix drawer mobile (Build 6, Issue #158):** `toggleSettingsMenu()` espande l'accordion **Impostazioni** dentro il drawer mobile (`< 768px`) invece del flyout desktop nascosto.

---

## Novità v1.8.1 — Core Multi-Piattaforma, `/kiosk`, LED Brightness, `/profiles`, Guide & Icone Amazon

* **Path & Runtime (`app/paths.py`, `app/services/runtime_info.py` - Issue #118):** Risoluzione trasparente dei path per bundle PyInstaller (`sys._MEIPASS`), fallback `DATA_DIR` standard per OS (`%APPDATA%`, `~/Library/Application Support`, `$XDG_DATA_HOME` / `/var/lib/eero-dashboard`, `/data`, `/app/data`) e rilevamento runtime (`ha_addon`, `kubernetes`, `synology`, `unraid`, `docker`, `desktop`, `systemd`, `pypi`, `local`) con override `EERO_RUNTIME`.
* **Vista Kiosk & `WIDGET_TOKEN` (`app/templates/kiosk.html` - Issue #116):** Rotte `/kiosk` e `/widget` ottimizzate per tablet/iframe (`?compact=1`, `?refresh=`, `?theme=`, `?lang=`, `?token=`), più token opzionale read-only `WIDGET_TOKEN` (`hmac.compare_digest`) limitato a `/api/widget/summary` e `/metrics`.
* **Luminosità LED & Vista Profili (`app/services/eero/mesh.py`, `app/templates/components/profiles_section.html` - Issue #152):** Controllo luminosità `0–100%` tramite `PUT {resources.led_action}` con patch cache in-place (`patch_cached_eero_led`) e pagina dedicata `/profiles` (ricerca, creazione/rinomina, pausa/riattivazione, assegnazione in blocco).
* **Immagini Prodotto Amazon & Guardia `eero Built-in` (`app/static/img/products/`, `app/services/eero/devices.py` - Issue #135):** 12 asset PNG trasparenti RGBA (Echo Dot/4th/Pop/Spot/Show/Studio, Fire TV Stick/Cube, Kindle, Fire Tablet, Ring/Blink), propagazione `model_name`/`manufacturer` reale sui nodi virtuali, deduplicazione per ID/MAC su rinomina `custom_name` e guardia `is_echo_builtin_eligible()` (`HTTP 400` su attivazione per dispositivi non compatibili).
* **Guide Contestuali & Manuale a 17 Capitoli (9 Lingue):** Riquadri guida in 3 passaggi nei pannelli tecnici e nuovo Capitolo 17 (`17_kiosk-profiles-settings.md`).

---

## Novità v1.8.2 (Build 2) — Packaging Multi-Piattaforma, Timer Persistenti, Quiet Hours & Campanella Notifiche

* **Ecosistema NAS, Proxmox & Linux Nativo (`#119`–`#122`):**
  - `deploy/proxmox/`: `ct/eero-dashboard.sh` e `install/eero-dashboard-install.sh` (LXC Debian 12 unprivileged, utente `eero`, `/opt/eero-dashboard/.venv`, `DATA_DIR=/var/lib/eero-dashboard`, `update_script()`).
  - `unraid/eero-dashboard.xml`: template ufficiale Unraid CA `<Container version="2">` (porta `8085->8000`, `/mnt/user/appdata/eero-dashboard -> /app/data`, `EERO_RUNTIME=unraid`).
  - `deploy/synology/`: `EERO_RUNTIME=synology` e blocco sidecar opzionale Watchtower HTTP API commentato (`WATCHTOWER_SCOPE=eero-dashboard`), con `# dns:` mantenuto commentato (`#153`).
  - `deploy/linux/`: unit hardened `eero-dashboard.service`, `eero-dashboard.env.example` (tracciato in git via `!*.env.example`), `install.sh` / `uninstall.sh`, `build-deb.sh`, `eero-dashboard.spec` e `build-rpm.sh`.
  - Test di validazione in `tests/test_v182_packaging.py`.
* **Timer Persistenti SQLite (`app/services/timers.py`, tabella `timed_actions`):**
  - Schema: `action_key` (UNIQUE), `action_type` (`guest_wifi_off` | `device_unpause` | `profile_unpause`), `target_id`, `target_label`, `expires_at` (ISO UTC), `created_at`, `metadata` (JSON).
  - Hook automatico in `background_poller._run_periodic_jobs()` (`timed_action_service.process_due_timers()`).
  - Nuovi endpoint / estensioni:
    - `POST /api/network/guest/timer` (preset `1h`, `2h`, `4h`, `8h`, `until_10am`, `none`) + campo `timer` su `GET/POST /api/network/guest`.
    - `POST /api/devices/{device_id_or_mac}/pause` (preset `30m`, `1h`, `2h`, `until_7am`, `none`; registrato prima della rotta catch-all) + `pause_timer` su `GET /api/devices`.
    - `POST /api/profiles/{profile_id}/pause` esteso con preset/durata + `pause_timer` su `GET /api/profiles`.
    - `GET /api/automations/timers` (elenco timer attivi).
* **Quiet Hours, Protezione Update eeroOS & Cronologia Notifiche 30 Giorni (`app/services/notifications.py`, `app/services/db.py`, `app/templates/components/header.html`):**
  - Colonna `delivery_status TEXT DEFAULT 'sent'` su `alert_history` (`sent` | `held_quiet_hours` | `suppressed_update`) con retention minima 30 giorni in `cleanup_old_data()`.
  - Chiavi opzionali in `NotificationSettingsRequest`: `quiet_hours_enabled`, `quiet_hours_start`, `quiet_hours_end`, `quiet_hours_allow_wan_down`, `suppress_alerts_during_eero_update`.
  - Endpoint `GET /api/automations/alerts` (ora include `unread_count` e finestra 30 giorni) e `DELETE /api/automations/alerts` (`action_manage_rules`).
  - Campanella notifiche nell'header con contatore non lette, badge stato consegna, "Segna lette" e "Svuota" (admin).
  - Test completi in `tests/test_v182_timers_and_alerts.py` (logica timer, Quiet Hours, soppressione update eeroOS, endpoint REST e parità i18n 9 lingue).
