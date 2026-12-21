# 🗺️ Piano di Rilascio & Roadmap di Sviluppo (Release Plan)

Questo documento definisce il piano di rilascio strutturato per le prossime versioni di **eero Custom Dashboard & Management Suite**, a partire dalla versione attuale **1.02.00**.  
I rilasci seguono il formato di versionamento del progetto (`MAJOR.MINOR.PATCH`).

---

## 📌 Riepilogo Versioni Pianificate

| Versione | Focus Principale | Obiettivo Chiave |
| :--- | :--- | :--- |
| **v1.03.00** | 🚢 **Docker Hub CI/CD & 🛡️ Native AdGuard Sync** | Distribuzione automatica Docker Hub (amd64/arm64) + Sincronizzazione nativa AdGuard Home in-app |
| **v1.4.0** | 🎨 **Windows 11 Fluent Dual-Theme, 📐 Sidebar UX, 🛡️ Multi-Engine DNS, 🔄 1-Click Update, 📶 Signal Stats & ❤️ Health Breakdown (Issue #15)** | Design System Windows 11 Fluent (Dark/Light), Navigazione Sidebar collassabile con controlli rapidi, Multi-DNS (AdGuard/Pi-hole/Technitium), Docker Auto-Update 1-clic, Storicizzazione RSSI, Health Score Breakdown |
| **v1.4.1 (v1.4.01)** | ⚡ **Fix Elezione Primary Gateway Mesh (Issue #26), Rilevamento Backhaul Wi-Fi 6 GHz & Fix Filtri Banda Dispositivi** | Risoluzione elezione corretta Gateway primario con PoE e link multi-porta (Issue #26), riconoscimento e styling backhaul 6 GHz sui nodi mesh, fix ReferenceError nei filtri frequenza dispositivi. |
| **v1.6.0** | 📰 **eeroOS Release Notes Hub, 🤖 AI Network Diagnostics, 🔐 Local RBAC, ⏱️ Smart Automations, 🏡 Homelab Bridge & 🔍 Reverse Client Enrichment (Issue #57)** | Hub autonomo note di rilascio eeroOS (Zendesk REST API & r/amazoneero); Diagnostica intelligente in linguaggio naturale, Gestione Utenti Locali & RBAC granulare, Sticky Clients & Roaming Advisor, Anomaly Detection traffico notturno, Parental Scheduling, Gestione Log di Sistema, Home Assistant MQTT Auto-Discovery, Metriche Prometheus, Multi-Notifier, Local Asset Bundling (Issue #58), Device First Seen Sorting & Relative Time (Issue #60) e Reverse Client Enrichment IPv6 ULA via NDP / AdGuard (Issue #57). |
| **v1.6.1** | 🎛️ **Table Columns, 🏠 MQTT UI, 🛡️ Hardening, 🔐 "Ricordami" Auth & 🗄️ Synology DSM** | Selettore visuale colonne + Modale visuale MQTT / Home Assistant + Hardening CVE Docker Scout + Gestione sessioni con opzione "Ricordami" + Template di deploy per Synology DSM 7.2+ Container Manager (PR #66). |
| **v1.6.2** | 🚀 **Auto-Update Prompt, 🌐 100% i18n, 🛡️ Pi-hole RFC 1123, 🏠 MQTT Tracking, 🔒 TLS Logs, 🕒 Local TZ, 🧹 ULA Retention & 🎨 UI Polish** | Proposta aggiornamenti con changelog ridotto, parità traduzioni 100% e manuale Markdown per lingua (PR #79, PR #94, PR #97, Issue #82), Pi-hole v6 RFC 1123 (Issue #83), persistenza & tracking MQTT con stato not_home (Issue #81, #92), logging SSLCertVerificationError (Issue #89), visualizzazione log in fuso orario locale browser (Issue #91), retention ULA 7gg & pulizia manuale (Issue #88), fix Firefox (Issue #80), serializzazione webhook (Issue #85), layout compatto banda/canale e auto-fit colonne (PR #95, PR #97) e rifiniture UI/UX (Issue #84). |
| **v1.7.0** | 🚀 **Amazon OAuth (#93), 🔊 Echo Nodes (#96), 🌉 Bridge Gateway Fix (#105, #129), 🛡️ Pi-hole & DNS (#98, #99), 🏠 MQTT & Pushover UI (#100, #101, #103, #104, #128), 🤖 AI Checklist (#102), 🛡️ IPv6 Firewall & Ntfy (#90), 🎨 System Theme (#86), 🌍 European i18n & 🌟 Simplified Basic Dashboard** | Autenticazione nativa Amazon OAuth2/PKCE (#93), nodi mesh extender Amazon Echo "eero Built-in" con persistenza e stato presenza Home Assistant (#96), elezione Gateway primario in Bridge Mode via `is_primary_node` & LLDP (#105, #129), deduplicazione IP e pruning conflitti Pi-hole (#99), risoluzione DNS custom e preservazione credenziali (#98), UI completa per Pushover & Discord (#100), fix MQTT (`Mbit/s` #104, `last_seen_connected` #101, auto-update nome discovery #103, pulizia entità rimosse "gone-away" #128), verifica stato Band Steering in AI Diagnostics (#102), regole firewall IPv6 & ntfy (#90), tema OS a 3 stati (#86), AI Chatbot, placement test, espansione a 7 nuove lingue europee e dashboard alternativa super-semplificata per utenti base. |
| **v1.8.0** | 🧹 **Clean Architecture, Code Modularization & Technical Debt Elimination** | Rifattorizzazione profonda e semplificazione del codice: estrazione mock demo in fixture separate, modularizzazione di `eero_client.py` per domini, scomposizione di `app.js` in moduli/store ESM puliti, divisione di `index.html` in componenti Jinja2 e consolidamento helper DRY con parità funzionale al 100% e test di regressione. |
| **v1.8.1** | 🚀 **Core Multi-Platform Foundations, 🔔 Apprise Notifications, 🌐 Public WAN IP, 🖥️ Homelab Kiosk/iFrame, 🛠️ Maintenance UI, 📖 In-App Guides, 👥 Guest Network, 🎛️ Native eero Settings & 🖼️ Amazon Product Icons (#110, #111, #115-#118, #131, #135, #152, #159)** | *(In `:test`)* Fondamenta per distribuzioni multi-piattaforma (`DATA_DIR` per OS, `sys._MEIPASS`), canale notifiche universale **Apprise** (#111), vero IP pubblico WAN anche dietro doppio NAT (#115), embed Homelab e vista `/kiosk` con `WIDGET_TOKEN` (#116), banner manutenzione SQLite (#117), guide contestuali passo-passo e manuale a 17 capitoli in 9 lingue (#159), rete ospiti con sensore HA (#131), impostazioni native eero, slider LED 0–100%, vista `/profiles` e hub Port Forwarding/DHCP (#152), 12 immagini prodotto Amazon e filtro compatibilità eero Built-in (#135). |
| **v1.8.2** | 🗄️ **NAS & Proxmox Ecosystem, ⏱️ Guest Timer, ⏸️ Timed Pauses & 🔔 Quiet Hours (#119-#122, #160-#162)** | Template ufficiale **Unraid CA** (#120), deploy/auto-update **Synology NAS** (#121), script **Proxmox VE Community** LXC (#119), installer nativo Linux `systemd` / `.deb` / `.rpm` (#122), **Timer Guest Wi-Fi** (#160), **Pause temporizzate con countdown** fino a 7 giorni (dispositivi/profili, #161), **Quiet Hours**, soppressione falsi allarmi durante update eeroOS e **cronologia notifiche in-app** (30 giorni, #162). |
| **v1.8.3** | 🏠 **Home Assistant Add-on, 🛡️ NextDNS Sync, 📦 PyPI, 📉 Outage Log, ⌘ `Ctrl+K` & 🔦 Blink/Reboot (#123-#125, #163-#165)** | Add-on ufficiale **Home Assistant OS** con Ingress (#123), sync **NextDNS** Rewrites (#124), pacchetto **PyPI/`pipx`** (#125), **Registro cadute Internet (Outage Log)** unito al report ISP SLA (#163), **Command Palette globale `Ctrl+K`** (#164), **Blink LED ("Trova il mio eero")** e **riavvio programmato mesh** con blocco automatico durante update eeroOS (#165). |
| **v1.8.4** | 🖥️ **Native Desktop Apps (Windows/macOS), 🪟 Tray Quick View, 🔐 SHA-256 & 💾 Selective Backup (#126, #127, #166, #167)** | App nativa Windows `.exe`/`.msi` (System Tray + WebView2, #126) e macOS `.dmg` Universal Binary Apple Silicon/Intel (Menu Bar + WebKit, #127), **Tray Quick View** compatto e pubblicazione automatica checksum **SHA-256** nelle release CI (#166), e **Backup & Restore selettivo JSON** (#167). |
| **v1.8.5** | 🤖 **AI Copilot, 🩺 Log Doctor, 📡 Radio Telemetry (#145), ⬆️ Live eeroOS Progress & 🕒 Presence Timeline (#145, #168-#172)** | Assistente diagnostico locale offline (`Log Doctor` #168 + `Setup Copilot` #169 + LLM/Ollama opzionale #170), statistiche radio Wi-Fi storiche a 24h per nodo/banda (#145), **avanzamento live aggiornamenti eeroOS & storico firmware per nodo** (#171), **timeline presenze 7 giorni** nel modale dispositivo e mini-card **"Chi è in casa"** in Panoramica (#172). |
| **v1.9.0** | 🌐 **Multi-Network Architecture & Simultaneous Polling (#114)** | Supporto completo alla gestione contemporanea di più reti eero da una singola istanza della dashboard: poller multi-tenant, caching isolato per `network_id` e navigazione indipendente in schede del browser separate senza conflitti server-side (#114 - `@stevehoek`). |
| **v1.9.1** | 🗺️ **Interactive Network Map (Graph View) (#173)** | Mappa topologica interattiva SVG/Canvas (`WAN -> Gateway -> Nodi Mesh -> Client`) con zoom, pan, fullscreen, collegamenti colorati per qualità segnale (cablato solido / Wi-Fi tratteggiato), filtri per banda/offline e azioni rapide al clic (dettagli, pausa, Wake-on-LAN) (#173). |
| **v1.10.0** | ⭐ **Optional eero Plus Support & Advanced Wi-Fi / Admin Management (#174, #175)** | Rilevamento automatico abbonamento **eero Plus** (filtri contenuti per profilo, blocco ad/minacce, storico consumi cloud, soglie giornaliere/mensili, nascosti se non attivo, #174) e gestione avanzata Wi-Fi (SSID/password con indicatore robustezza, preset DNS WAN Cloudflare/Google/Quad9 e gestione amministratori di rete, #175). |

---

```mermaid
gantt
    title Roadmap di Rilascio (da v1.03.00)
    dateFormat  YYYY-MM-DD
    section v1.03.00 - Distribuzione & AdGuard Sync
    GitHub Actions CI/CD Multi-Arch       :done, v1_3a, 2026-08-25, 3d
    Docker Hub Setup & Compose Update    :done, v1_3b, after v1_3a, 2d
    Native AdGuard Home In-App Sync UI   :done, v1_3c, after v1_3b, 2d
    section v1.4.0 - Temi, Multi-DNS, Segnale & Auto-Update
    Schema SQLite & Background Poller RSSI:done, v1_4a, 2026-08-29, 2d
    Auto-Update Engine & Docker Hub Check :done, v1_4b, after v1_4a, 1d
    Multi-Engine DNS (AdGuard, Pi-hole, Technitium):done, v1_4c, after v1_4b, 2d
    Windows 11 Fluent Theme Engine (Dark & Light):done, v1_4d, after v1_4c, 2d
    Collapsible Sidebar & Quick Controls UX:done, v1_4g, after v1_4d, 1d
    QR Code Dual-Theme & UI Contrast Polish:done, v1_4e, after v1_4g, 1d
    Health Score Breakdown & Modale (Issue #15):done, v1_4f, after v1_4e, 1d
    section v1.4.1 (v1.4.01) - Patch Fix Gateway & 6 GHz (Issue #26)
    Fix Elezione Gateway Primario & PoE (Issue #26):done, v1_41a, 2026-09-14, 1d
    Rilevamento Backhaul Mesh 6 GHz & Filtri Banda:done, v1_41b, after v1_41a, 1d
    section v1.5.00 - Multi-Network & Statistiche
    Multi-Network Switcher & Poller Hot-Swap (Issue #22):done, v1_5a, 2026-09-12, 3d
    Activity Log Dispositivi (Daily/Weekly/Monthly):done, v1_5b, after v1_5a, 4d
    UI Statistiche Globali & Carico Nodi :done, v1_5c, after v1_5b, 3d
    Diagnostica SLA ISP & Export CSV/JSON :done, v1_5d, after v1_5c, 3d
    Tooltip Dispositivi Grafici Analytics :done, v1_5e, after v1_5d, 1d
    section v1.6.0 - AI Diagnostics, RBAC, Automations & Homelab
    eeroOS Release Notes & Community Hub :done, v1_6_news, 2026-09-25, 2d
    Local RBAC & User Management Engine               :done, v1_6a, 2026-09-24, 4d
    AI Natural Language Diagnostics & Roaming Advisor :done, v1_6b, after v1_6a, 4d
    Anomaly Detection Traffico Notturno IoT           :done, v1_6c, after v1_6b, 3d
    Parental Scheduling & Speedtest Bufferbloat Engine :done, v1_6d, after v1_6c, 4d
    Data Retention Worker, PWA & Backup Wizard         :done, v1_6g, after v1_6d, 4d
    Home Assistant MQTT Auto-Discovery & Prometheus    :done, v1_6e, after v1_6g, 5d
    Multi-Notifier Dispatcher & System Logs Engine     :done, v1_6f, after v1_6e, 3d
    Local Asset Bundling & Offline UI (Issue #58)     :done, v1_6_assets, after v1_6f, 2d
    Device Sort by First Seen & New Badge (Issue #60) :done, v1_6_recent, after v1_6_assets, 2d
    Reverse NDP & AdGuard ULA Enrichment (Issue #57)  :done, v1_6_ndp, after v1_6_recent, 2d
    section v1.6.1 - Columns, MQTT, Security, Auth & Deploy
    Selettore Colonne Tabella Dispositivi (Issue #60) :done, v1_61_cols, 2026-10-10, 2d
    Pannello Visuale Configurazione MQTT & HA Discovery:done, v1_61_mqtt, after v1_61_cols, 2d
    Hardening Immagine Docker & Mitigazione CVE Scout  :done, v1_61_sec, after v1_61_mqtt, 2d
    Gestione Sessioni e Opzione 'Ricordami' Auth       :done, v1_61_auth, after v1_61_sec, 2d
    Template Deploy Synology DSM 7.2 (PR #66)          :done, v1_61_syno, 2026-10-10, 1d
    section v1.6.2 - Auto-Update Prompt, i18n, RFC 1123, MQTT & ULA
    Auto-Update Banner, Changelog Ridotto & Security   :done, v1_62_prompt, 2026-10-23, 3d
    Pi-hole v6 RFC 1123, Webhook & Firefox Fix         :done, v1_62_fixes, after v1_62_prompt, 2d
    Logging Dettagliato TLS & Certificati (Issue #89)  :done, v1_62_tls, 2026-10-29, 1d
    Fuso Orario Locale Browser nei Log (Issue #91)     :done, v1_62_tz, 2026-10-29, 1d
    Retention ULA 7gg & Reset Manuale (Issue #88)      :done, v1_62_ula, 2026-10-29, 1d
    MQTT Device Tracker not_home & Pacing (Issue #92)  :done, v1_62_mqtt, 2026-10-29, 1d
    Parità i18n & Layout Banda/Canale (PR #94, PR #95) :done, v1_62_ui, 2026-10-29, 1d
    section v1.7.0 - Mobile Parity, Amazon Auth & European i18n
    Amazon OAuth2 / PKCE Login Flow (Issue #93)        :done, v1_7_auth, 2026-11-05, 4d
    eero Cloud AI Streaming Assistant                 :done, v1_7_chat, after v1_7_auth, 3d
    Mesh Node Placement Test & Guardian VPN Entitlements:done, v1_7_diag, after v1_7_chat, 2d
    Mobile Parity IPv6 Firewall & Ntfy (Issue #90)     :done, v1_7_firewall, after v1_7_diag, 3d
    Mobile Onboarding 1:1 (Create Net, Serial Claim)  :done, v1_7_onboard, after v1_7_firewall, 4d
    European i18n (FR, ES, DE, NL, PT, PL, EL)        :done, v1_7_i18n, after v1_7_onboard, 4d
    Follow System Theme 3-State (Issue #86)            :done, v1_7_theme, after v1_7_i18n, 1d
    Amazon Echo 'eero Built-in' Nodes (Issue #96)      :done, v1_7_echo, after v1_7_theme, 2d
    Bridge Gateway, Pi-hole IP Owner, MQTT & UI Fixes (#98-#105):done, v1_7_fixes, 2026-11-06, 3d
    Devices Card View, Richer Home Cards & Product Images (PR #107):done, v1_7_cards, after v1_7_fixes, 2d
    Simplified Basic Dashboard & RBAC (action_demo, action_lang):done, v1_7_simple, after v1_7_cards, 1d
    section v1.8.0 - Clean Architecture & Modularization
    Demo Fixtures Extraction & Backend Split            :done, v1_80_clean_be, after v1_7_simple, 3d
    Modular ESM Split of app.js & Alpine Stores         :done, v1_80_clean_fe, after v1_80_clean_be, 4d
    Template De-monolithing index.html Partials         :done, v1_80_clean_tpl, after v1_80_clean_fe, 2d
    Full Regression Test Suite Hardening                :done, v1_80_clean_tests, after v1_80_clean_tpl, 2d
    section v1.8.1 - Core Foundations, Apprise & Quick Wins
    Path & Runtime Detection (DATA_DIR / MEIPASS) (#118):done, v1_81_core, after v1_80_clean_tests, 2d
    Apprise Universal Notifications (#111)              :done, v1_81_apprise, after v1_81_core, 2d
    Public WAN IP & Double-NAT Detection (#115)         :done, v1_81_wan, after v1_81_apprise, 1d
    Homelab Embed iFrame & Kiosk Mode (#116)            :done, v1_81_kiosk, after v1_81_wan, 1d
    Maintenance & Housekeeping Mode UI Overlay (#117)   :done, v1_81_maint, after v1_81_kiosk, 1d
    In-App Step-by-Step Guides (#159)                  :done, v1_81_guides, after v1_81_maint, 2d
    Guest Network Device Separation & MQTT (#131)       :done, v1_81_guest, after v1_81_guides, 2d
    Native eero Settings, LED Brightness & Port Forwards (#152) :done, v1_81_eero_settings, after v1_81_guest, 3d
    Amazon Product Icons & eero Built-in Guard (#135)   :done, v1_81_amazon, after v1_81_eero_settings, 1d
    section v1.8.2 - NAS, Proxmox & Quick Automations
    Unraid Community Apps XML Template (#120)           :done, v1_82_unraid, after v1_81_amazon, 2d
    Synology Container Manager Seamless Update (#121)   :done, v1_82_syno, after v1_82_unraid, 2d
    Proxmox VE Community Script LXC (#119)              :done, v1_82_proxmox, after v1_82_syno, 2d
    Linux Native systemd Installer, .deb & .rpm (#122)  :done, v1_82_linux, after v1_82_proxmox, 2d
    Guest Wi-Fi Timer & Persistent Auto-Off (#160)      :done, v1_82_guest_timer, after v1_82_linux, 1d
    Timed Device & Profile Pauses (#161)                :done, v1_82_timed_pause, after v1_82_guest_timer, 2d
    Quiet Hours, Update Alert Hold & 30d Bell (#162)    :done, v1_82_quiet_hours, after v1_82_timed_pause, 2d
    section v1.8.3 - Home Assistant, NextDNS & Controls
    Home Assistant OS Add-on with Ingress (#123)        :v1_83_ha, after v1_82_quiet_hours, 3d
    NextDNS Cloud Rewrites Sync REST API (#124)         :v1_83_nextdns, after v1_83_ha, 2d
    PyPI (pipx) Package Distribution (#125)             :v1_83_pypi, after v1_83_nextdns, 1d
    Internet Outage Log & Unified ISP Report (#163)     :v1_83_outage, after v1_83_pypi, 2d
    Global Ctrl+K Command Palette (#164)                :v1_83_cmdk, after v1_83_outage, 2d
    Blink LED Locator & Scheduled Mesh Reboot (#165)    :v1_83_blink, after v1_83_cmdk, 2d
    section v1.8.4 - Desktop Apps, Quick View & Backup
    Windows Native Desktop App (.exe) (#126)            :v1_84_win, after v1_83_blink, 3d
    macOS Native Desktop App (.dmg) (#127)              :v1_84_mac, after v1_84_win, 3d
    Tray Quick View & CI SHA-256 Checksums (#166)       :v1_84_tray, after v1_84_mac, 2d
    Selective Backup & Restore (JSON Preview) (#167)    :v1_84_backup, after v1_84_tray, 2d
    section v1.8.5 - AI Copilot, Updates & Presence
    Log Doctor & Offline KB Matching (#168)             :v1_85_doc, after v1_84_backup, 3d
    Setup Copilot & Preventive Config Validation (#169) :v1_85_copilot, after v1_85_doc, 2d
    Optional Conversational LLM / Ollama Module (#170)  :v1_85_llm, after v1_85_copilot, 2d
    Per-Node Wi-Fi Radio Stats & 24h Graph (#145)       :v1_85_radio, after v1_85_llm, 3d
    Live eeroOS Update Progress & History (#171)        :v1_85_eeroos, after v1_85_radio, 2d
    7-Day Presence Timeline & Who's Home Card (#172)    :v1_85_presence, after v1_85_eeroos, 2d
    section v1.9.0 - Multi-Network Architecture
    Multi-Network Simultaneous Polling & Cache (#114)   :v1_9_multinet, after v1_85_presence, 5d
    section v1.9.1 - Interactive Network Map
    Interactive Graph View (#173)                       :v1_91_map, after v1_9_multinet, 5d
    section v1.10.0 - eero Plus & Advanced Wi-Fi/Admin
    Optional eero Plus Detection & Cloud Features (#174):v1_10_plus, after v1_91_map, 4d
    Advanced Wi-Fi, WAN DNS Presets & Admins (#175)     :v1_10_wifi, after v1_10_plus, 3d
```

---

## ⚡ Attività Immediate (Pre-v1.03.00 — Documentazione & Integrazioni DNS / Webhook)

> **Obiettivo:** Fornire alla community gli schemi completi del payload Webhook e le guide pratiche per integrare e sincronizzare automaticamente i lease DHCP/nomi host con **AdGuard Home**, **Pi-hole** e script di terze parti (senza richiedere bump di versione dell'applicazione).

- [x] **Documentazione Payload Webhook (`README.md`):**
  - Specifiche dettagliate e JSON schema per tutti gli eventi supportati: `new_device`, `node_offline`, `daily_digest`, `test_ping`.
- [x] **Guida Integrazione AdGuard Home & Pi-hole (`README.md`):**
  - Istruzioni per interrogare la REST API dei dispositivi (`GET /api/devices`).
  - Endpoint dedicati: `GET /api/devices/export/hosts` e `GET /api/devices/export/adguard`.
  - Script pronto di sincronizzazione automatica in [`scripts/adguard_sync.py`](scripts/adguard_sync.py).

---

## 🚀 Dettaglio delle Release

### 📦 Release v1.03.00 — Docker Hub Distribution & 🛡️ Native AdGuard Sync in-App

> **Obiettivo:** Rendere l'applicazione immediatamente fruibile con 1 clic da Docker Hub (senza compilazione locale) e integrare la configurazione visuale di sincronizzazione continua dei nomi host verso **AdGuard Home** direttamente dall'interfaccia utente.

#### 1. Workflow GitHub Actions (`.github/workflows/docker-publish.yml`)
- [x] Configurazione di `docker/setup-qemu-action` e `docker/setup-buildx-action`.
- [x] Compilazione automatica multi-piattaforma per:
  - `linux/amd64` (Server standard x86_64, VM, PC)
  - `linux/arm64` (Raspberry Pi 4/5, NAS Synology/QNAP/TrueNAS ARM, Apple Silicon)
- [x] Trigger automatico su:
  - Push su branch `main` (tag `latest`)
  - Creazione di Release / Git Tag (tag di versione es. `v1.03.00`, `1.03.00`)
- [x] Autenticazione sicura tramite GitHub Repository Secrets (`DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`).

#### 2. Ottimizzazione Immagine & Configurazione
- [x] Aggiornamento di `docker-compose.yml`:
  ```yaml
  services:
    eero-dashboard:
      image: enricoflammini/eero-dashboard:latest
      build:
        context: .
        dockerfile: Dockerfile
  ```
- [x] Verifica della dimensione finale dell'immagine (Python slim) e rimozione dei file di build residui via `.dockerignore`.

#### 3. 🛡️ Integrazione Nativa AdGuard Home in-App (Pannello UI)
- [x] **Interfaccia di Configurazione Visuale:** Scheda dedicata nel modale Impostazioni con URL AdGuard, credenziali Basic Auth, toggle di abilitazione e pulsante *"Test Connessione"*.
- [x] **Sincronizzazione Automatica Background:** Il poller aggiorna automaticamente i client su AdGuard (`/control/clients/add` e `/control/clients/update`) all'accesso di nuovi host o su base oraria.
- [x] **Pulsante "Sincronizza Ora":** Trigger manuale per forzare l'allineamento istantaneo di tutta la tabella dispositivi verso AdGuard Home con notifica Toast di esito.

#### 4. Aggiornamento Documentazione
- [x] Aggiornamento `README.md` con il comando rapido `docker run`:
  ```bash
  docker run -d --name eero-dashboard -p 8085:8000 -v $(pwd)/data:/app/data enricoflammini/eero-dashboard:latest
  ```
- [x] Aggiunta di badge Docker Hub (pull count, image size) nel README.

#### 5. 📢 Annuncio di Release & Community Post (Reddit)
- [ ] **Nuovo Post Dedicato:** Pubblicazione di un post di rilascio sui subreddit di riferimento (**r/eero**, **r/selfhosted**, **r/Adguard**, **r/homelab**):
  - Focus sulle due novità principali: Immagine Docker Hub pronta con `docker run` immediato e Sincronizzazione Nativa AdGuard Home in-app.
  - Video breve / GIF dimostrativa o screenshot del nuovo pannello.
- [ ] **Follow-up nei commenti precedenti:** Notifica di risposta agli utenti (`PudgyPatch`, ecc.) che avevano richiesto la feature con link al rilascio.

---

### 📶 Release v1.4.0 — Storicizzazione Livello di Segnale (RSSI) & 🔄 1-Click Docker Auto-Update

> **Obiettivo:** Introdurre la storicizzazione continua su database SQLite del livello di segnale RSSI (dBm) per ciascun client di rete, arricchendo la pagina **Speed Test & Quality** con statistiche dedicate sulla qualità della copertura mesh, e implementare il **rilevamento e l'aggiornamento automatico con 1 clic del container Docker** direttamente dall'interfaccia utente.

#### 1. Storicizzazione su Database SQLite (`device_signal_history`)
- [x] **Nuova Tabella SQLite:** Creazione della tabella `device_signal_history` (`timestamp`, `mac_address`, `hostname`, `signal_rssi`, `frequency_band`, `connected_eero_name`, `rx_bitrate`) con indici ottimizzati su `(mac_address, timestamp)` e `timestamp`.
- [x] **Campionamento Background Continuo:** Il poller registra in batch a ogni ciclo di polling i campioni di segnale RSSI di tutti i dispositivi wireless attivi.
- [x] **Policy di Retention Automatica:** Pulizia automatica dei campioni più vecchi di 7/14 giorni per garantire elevate performance e dimensioni ridotte del database.

#### 2. Sezione "Qualità Wi-Fi & Copertura Mesh" (Pagina Speed Test & Quality)
- [x] **Distribuzione Qualità Segnale Rete:** 
  - Indicatori visuali e percentuali per fasce di segnale: *Eccellente* (≥ -50 dBm 🟢), *Buono* (-51 a -65 dBm 🔵), *Sufficiente* (-66 a -75 dBm 🟡), *Critico* (< -75 dBm 🔴).
  - Badge sintetico con il **Livello di Segnale Medio (RSSI)** dell'intera abitazione.
- [x] **Dispositivi con Segnale Debole (Weak Signal Watchlist):**
  - Tabella filtrata con gli apparati che presentano segnale critico o instabile.
  - Indicazione del nodo mesh e della frequenza agganciata con consigli di posizionamento/ottimizzazione mesh.
- [x] **Grafico Storico Segnale Interattivo (Chart.js):**
  - Menu a tendina per selezionare qualsiasi client connesso o noto.
  - Grafico temporale interattivo dell'andamento RSSI (dBm) nelle ultime 24h / 7 giorni con fasce di riferimento (Ottimale, Limite, Critico).
  - KPI dedicati per il client selezionato: Segnale Attuale, Minimo, Massimo, Media nel periodo.

#### 3. Endpoint REST API & Localizzazione
- [x] Endpoint `GET /api/metrics/signal/overview` per le statistiche aggregate di copertura.
- [x] Endpoint `GET /api/metrics/signal/history` per l'estrazione delle serie temporali per MAC address.
- [x] Traduzione 100% bilingue (Italiano e Inglese) in `it.json` ed `en.json`.
- [x] Aggiornamento del Capitolo 6 e Capitolo 8 del Manuale Utente integrato.

#### 4. 🔄 Auto-Update Engine & Notifiche Nuove Versioni Docker Hub (1-Click Update)
- [x] **Controllo Automatico Nuove Versioni (`/api/system/update/check`):**
  - Poller periodico che interroga le API pubbliche di Docker Hub (`/v2/repositories/enricoflammini/eero-dashboard/tags`) e GitHub Releases.
  - Notifica visiva nell'header: badge animato *"🎉 Nuova versione v1.4.x disponibile!"* con changelog sintetico.
- [x] **Pulsante "Aggiorna Container Ora" (In-App Self Update):**
  - Supporto per installazioni con Docker Socket montato (`/var/run/docker.sock`): esecuzione del pull dell'immagine `latest`, ricreazione sicura del container mantenendo i volumi (`/app/data`), porte ed env, e riavvio automatico.
  - Supporto per Watchtower: trigger webhook dedicato (`POST http://watchtower:8080/v1/update`).
  - Modalità assistita: visualizzazione e copia rapida con 1 clic del comando `docker compose pull && docker compose up -d`.
- [x] **Overlay di Aggiornamento & Riconnessione Automatica:**
  - Schermata modale con barra di avanzamento del download/riavvio.
  - Polling di riconnessione automatica del browser e ricaricamento a caldo appena il nuovo container è *healthy*.

#### 5. 🛡️ Multi-Engine DNS Synchronizer Suite (AdGuard, Pi-hole & Technitium)
- [x] **Integrazione Pi-hole (v5 & v6 REST API):**
  - Sincronizzazione automatica bidirezionale `IP <-> Hostname` su Local DNS Records (`/api/config/dns/hosts` e `/admin/api.php?customdns`).
  - Assegnazione dinamica alias client nella tabella network di Pi-hole per visualizzare i nomi reali degli apparati.
- [x] **Integrazione Technitium DNS Server & Reverse PTR Zones:**
  - Sincronizzazione automatica dei record diretti **A / AAAA** nella zona locale selezionata (es. `dispositivo.lan`).
  - Creazione, allineamento e aggiornamento automatico dei record **PTR** nelle rispettive zone inverse `in-addr.arpa` per Reverse DNS lookup istantaneo (`nslookup IP`).
- [x] **Interfaccia Unificata Multi-Engine DNS & Supporto Istanze Multiple Simultanee:**
  - Scheda estesa nelle Automazioni con configurazione dinamica di N istanze simultanee eterogenee (es. 2 AdGuard Home + 1 Pi-hole).
  - Test di connettività per singola istanza o globale simultaneo.
  - Sincronizzazione multi-istanza e multi-server con 1 solo clic o in background.
  - Piena retrocompatibilità per API preesistenti `/api/automations/adguard*`.

#### 6. 🎨 Windows 11 Fluent Design & Dual Theme Engine (Dark & Light Mode)
- [x] **Design System Windows 11 Fluent:**
  - Segoe UI Variable font stack, Mica/Acrylic material effects, bordi sottili stratificati (`#0000000f` / `#ffffff14`).
  - Palette coerente con Windows 11: Light mode `#f3f3f3` canvas, `#ffffff` glass panels, accent `#0067c0`; Dark mode `#202020` canvas, `#2b2b2b` cards, accent `#60cdff`.
- [x] **Selettore a 3 Stati:**
  - Toggle intuitivo nell'header: ☀️ Chiaro, 🌙 Scuro, 💻 Sistema (Auto).
  - Script anti-FOUC headless inline e persistenza istantanea in `localStorage`.
- [x] **Palette Dinamica Grafici (Chart.js):**
  - Adattamento real-time delle palette e delle griglie di tutti i grafici (WAN, Top Hogs, Speedtest, Segnale RSSI).

#### 7. 📐 Navigazione a Barra Laterale Collassabile (Sidebar UX) & Controlli Rapidi
- [x] **Barra Laterale Collassabile (Stile Windows 11 Fluent):**
  - Sostituzione della navigazione orizzontale a schede con un menu verticale a sinistra fisso e compattabile (`#sidebarNav`).
  - Due stati operativi fluidi (`transition-all duration-300`): espanso a 256px (`w-64`) e compresso a 68px (`w-[68px]`).
  - Margini adattivi del layout principale (`ml-64` / `ml-[68px]` / `ml-0` mobile) e memorizzazione automatica dello stato in `localStorage` (`eero_sidebar_collapsed`).
  - Centratura geometrica rigorosa 44x44px di pulsanti e icone SVG in modalità collassata con micro-badge d'angolo per i dispositivi.
  - Doppio pulsante di espansione/collasso: pulsante dedicato con glifi dinamici (`<<` / `>>`) nel footer della sidebar e pulsante hamburger sincronizzato nell'header superiore.
- [x] **Riposizionamento Controlli Rapidi & Indicatore Visivo Modalità Demo:**
  - Spostamento di **Gaming Focus Mode** e **Demo Mode** nella sezione inferiore della sidebar (`#sidebarControls`), garantendone l'accessibilità da qualsiasi schermata.
  - Indicatore cromatico verde smeraldo brillante ad alta visibilità (`bg-emerald-500/20 text-emerald-300 border-emerald-500/40`) con punto luminoso pulsante e dicitura esplicita *"DEMO ATTIVA"* quando la modalità demo è attiva (contrapposto allo stile discreto e neutro in modalità live *"LIVE / NORMALE"*).
  - Pillola di stato interattiva nell'header superiore (`#headerDemoPill`) sincronizzata con click-to-live immediato.

#### 8. 🔧 Correzioni Live & Normalizzazione Cloud DHCP Reservations / Port Forwarding
- [x] **Risoluzione Routing FastAPI (Shadowing Endpoint Rules):** Riposizionamento della rotta catch-all `/{device_id_or_mac:path}` alla fine del router, sbloccando la corretta ricezione dei payload `forwards` e `reservations` nel modale dispositivo.
- [x] **Estrazione Ricorsiva & Correlazione `dev_map` / `res_map`:** Supporto per regole create dall'app eero prive di IP esplicito con solo puntatore `device`, e per prenotazioni DHCP con oggetti dispositivo annidati o riferimenti URI.
- [x] **Harvesting Ricorsivo & Fallback Intelligente:** Scansione di `/forwards`, fallback su `/port_forwards` e `/networks/{id}`, e raccolta automatica delle regole nidificate dentro ogni reservation (`forwards`, `port_forwards`, `ports`, `port_forward_rules`, `rules`).
- [x] **Sincronizzazione Badge "STATIC" Globale:** Mappatura immediata MAC/IP nel poller di background, garantendo l'assegnazione accurata del flag `is_static: True` nella lista principale dei dispositivi.

---

### ⚡ Release v1.4.1 (v1.4.01) — 🌐 Fix Elezione Primary Gateway (Issue #26), 🏷️ Parsing DNS Personalizzati (Issue #30) & 📶 Riconoscimento Mesh 6 GHz

> **Obiettivo:** Risolvere la corretta elezione del nodo Primary Gateway su reti mesh con apparati multi-porta PoE (Issue #26), correggere l'estrazione dei server DNS personalizzati eliminando fallback hardcoded (Issue #30), perfezionare il riconoscimento delle frequenze wireless a 6 GHz sui nodi mesh Wi-Fi 6E/7 e risolvere il filtro di banda dei dispositivi.

#### 1. 🌐 Elezione Accurata Primary Gateway Mesh (Issue #26)
*(Risolta - GitHub Issue #26: "Incorrect PRIMARY GATEWAY listed")*
- [x] **Incrocio Autoritativo con Metadati di Rete (`/2.2/networks/{id}`):** Memorizzazione dell'ID e URL ufficiale del Gateway primario fornito dal cloud eero (`gateway_eero_id`, `gateway_eero_url`) con correlazione diretta durante la riconciliazione dei nodi in `get_eeros()`.
- [x] **Correlazione IP Gateway Subnet Router:** Elezione prioritaria basata sulla corrispondenza dell'IP del nodo con il gateway della subnet (es. `192.168.4.1`), prevenendo che nodi extender alimentati via iniettore PoE (es. eero Outdoor 7) vengano scambiati per il router primario.
- [x] **Ispezione Avanzata Porte WAN Fisiche:** Tracciamento del ruolo porta WAN (`isWanPort`, `role: wan`) e annotazione esplicita `"Port X (WAN)"` per eliminare il fallback indiscriminato sul primo nodo dell'array (`nodes[0]`).
- [x] **Demotion e Ricalcolo Backhaul Nodi Extender:** Assicurare che gli apparati extender (es. eero Outdoor 7 alimentati a PoE) mostrino il loro reale backhaul wireless e che l'effettivo router collegato alla WAN (es. eero Max 7 a 10 Gbps) sia contrassegnato come `PRIMARY GATEWAY (WAN)`.

#### 2. 🏷️ Estrazione Server DNS Personalizzati & Rimozione Fallback IP Sviluppatore (Issue #30)
*(Risolta - GitHub Issue #30: "seems like the wrong dns is listed on main page")*
- [x] **Parsing Ricorsivo Configurazioni DNS Annidate:** Estesa l'estrazione in `_normalize_network_details` per navigare correttamente la struttura JSON dell'API eero Cloud (`dns.custom.nameservers`, `dns.nameservers`, `dns.ips`).
- [x] **Eliminazione Fallback IP Statico `192.168.4.104`:** Rimosso sia nel backend Python sia nel metodo frontend `formatDnsServers(dns)` in `app.js`.
- [x] **Fallback Coerente su Gateway IP LAN:** In assenza di DNS a monte personalizzati (modalità ISP o DHCP standard), il fallback ricade dinamicamente sul gateway di rete (`gateway_ip` o `192.168.4.1`).

#### 3. 📶 Riconoscimento Backhaul Mesh Wi-Fi 6E / Wi-Fi 7 a 6 GHz
- [x] **Parsing Frequenze MHz & Canali PSC:** Interpretazione dei valori numerici `5900 - 7200 MHz` e canali PSC (`37, 53, 69, 85, 101, 117, 133, 181, 197, 213, 229`), eliminando il conflitto in cui il canale 69 veniva etichettato come 5 GHz.
- [x] **Fallback Hardware 6 GHz:** In assenza di metadati espliciti dall'API cloud, riconoscimento dei modelli hardware Wi-Fi 6E/7 (`eero Pro 6E`, `eero Max 7`, `eero Outdoor 7`) e assegnazione coerente del backhaul su `Wireless Mesh (6 GHz)` in linea con la priorità del motore TrueMesh.
- [x] **Badge Cromatico Dedicato:** Evidenziazione visiva con accento sky (`text-sky-600 dark:text-sky-400`).

#### 4. 🔍 Fix Filtri Frequenze Elenco Dispositivi Client (ReferenceError)
- [x] **Risoluzione Bug Variabile non Definita in `filteredDevices`:** Risolto l'errore JavaScript che svuotava la tabella dei dispositivi alla selezione dei filtri `2.4GHz`, `5GHz` e `6GHz`.

---

### 📊 Release v1.5.00 (v1.5.0) — 🌐 Multi-Network Fleet Management & 📊 Device Data Usage Insights Suite

> **Obiettivo:** Introdurre il **supporto completo agli account multi-rete / multi-sede con switch istantaneo in-app (Issue #22)** e lo **storico di consumo dati per singolo dispositivo (Activity Log by Device: Daily, Weekly, Monthly)** mutuato dall'app ufficiale eero, corredato da analisi dettagliate di ripartizione del carico mesh, monitoraggio SLA ISP ed esportazione aperta dei dati (CSV/JSON).

#### 1. 🌐 Gestione Account Multi-Rete & Live Network Switcher (Issue #22 - Multiple eero mesh on one account)
*(Richiesta da GitHub Issue #22 e feedback community su Reddit)*
- [x] **Mappatura Completa Reti Account (`eero_client.py`):**
  - Estrazione e normalizzazione di tutte le reti accessibili all'account (`networks`, `shared_networks`, `admin_networks`, con fallback `/2.2/networks`).
  - Salvataggio dell'elenco normalizzato `available_networks = [{"id": "...", "name": "...", "url": "..."}, ...]`.
- [x] **Persistenza Rete Attiva & Endpoint REST:**
  - Persistenza della preferenza della rete attiva in `session.json` e nella tabella `app_settings` (SQLite) per preservare la selezione tra riavvii del container.
  - Nuovo endpoint `GET /api/network/list`: elenco reti disponibili e ID rete correntemente attiva.
  - Nuovo endpoint `POST /api/network/switch`: cambio a caldo della rete attiva (`{"network_id": "..."}`), riconfigurazione immediata del poller (`poller.refresh_all()`) e invalidazione cache in memoria senza riavviare il container.
- [x] **Selettore a Tendina Dinamico nella UI (Fluent Header Dropdown):**
  - Se l'account possiede una sola rete: visualizzazione standard del nome rete (zero ingombro visivo).
  - Se l'account possiede 2 o più reti: il nome rete nell'header diventa un dropdown interattivo Windows 11 Fluent con chevron e badge di stato.
  - Cambio rete istantaneo con toast informativo e aggiornamento a caldo di widget, topologia mesh, tabella dispositivi e metriche senza refresh completo della pagina web.
- [x] **Supporto Multi-Rete in Demo Mode:**
  - Aggiunta di una seconda rete simulata in `_demo_state` (es. *"Ufficio & Studio Pro Mesh"*) per consentire il test immediato dello switch in modalità Demo e nei test automatizzati (`scripts/run_pre_release_tests.py`).

#### 2. 📈 Storico Consumo Dati per Singolo Dispositivo ("By Device" Activity Log & Bandwidth Usage)
*(Richiesta da feedback community su r/eero / r/selfhosted)*
- [x] **Integrazione Endpoint Cloud eero Data Usage:**
  - Interrogazione degli endpoint Cloud eero `/2.2/networks/{network_id}/data_usage/devices` e aggregazione continua del delta trasferito.
  - Cache intelligente e aggregazione background con memorizzazione su SQLite nella tabella `device_usage_history` per non sovraccaricare le API eero.
- [x] **Ripartizione a 3 Cadente Temporali (Daily, Weekly, Monthly):**
  - **Giornaliero (Daily):** Consumo delle ultime 24h con campionamento orario/delta e calcolo throughput effettivo (Mbps).
  - **Settimanale (Weekly):** Consumo giorno per giorno negli ultimi 7 giorni.
  - **Mensile (Monthly):** Consumo cumulativo negli ultimi 30 giorni.
- [x] **Visualizzazione Interattiva nella UI (Modale Dispositivo & Vista Dedicata):**
  - Nuova scheda *"Consumo Dati"* all'interno del modale dispositivo (`#deviceModal`).
  - Grafico temporale interattivo (Chart.js) per download (Mbps) e upload (Mbps) con palette Windows 11 Fluent.
  - Badge sintetici con KPI immediati: *Download Totale*, *Upload Totale*, *Traffico Combinato*.
- [x] **Classifica Top Consumer per Finestra Temporale (Top Bandwidth Hogs):**
  - Card dedicata nella dashboard principale con classifica dinamica e apertura diretta della scheda consumo dispositivo.

#### 3. Sezione "Statistiche & Analytics" (Nuova Tab / Vista UI)
- [x] **Distribuzione & Carico di Rete:** Frequenze Wi-Fi (2.4 GHz vs 5 GHz vs 6 GHz), Carico per nodo mesh, Categorie dispositivi, Vendor / Produttori (OUI).
- [x] **Trend Prestazioni Linea & SLA ISP:** Medie orarie, jitter, packet loss e indice di affidabilità del provider internet calcolato sui test storici.
- [x] **Esportazione Dati (CSV / JSON):** Esportazione elenco dispositivi, storico speedtest, campionamento segnale RSSI e storico consumo dati per reporting esterno o integrazione Grafana/Home Assistant.
- [x] **Tooltip Interattivo con Elenco Dispositivi (Grafici Analytics):** Al passaggio del mouse su barre, segmenti e slice dei 4 grafici di distribuzione, il tooltip scuro mostra l'elenco nominativo completo dei dispositivi che compongono quel dato (alias → hostname → IP → MAC), con intestazione conteggio, bullet points e troncamento automatico a 15.

#### 4. 🛡️ Telemetria Rigorosa, Accuratezza RF & Stabilità Nodi (PR #47–#53 - @carbones73)
*(Risolte da @carbones73 con PR #47, #48, #49, #50, #51, #52, #53 e test di regressione dedicati)*
- [x] **Isolamento Sessione Live (PR #47):** Eliminato il fallback sui dispositivi demo simulati in `get_devices()` in assenza temporanea di ID rete risolto su sessioni reali autenticate.
- [x] **Bonifica Speedtest Fittizio (PR #48):** Rimozione dei valori di fallback hardcoded 951/193 Mbps e timestamp `now()` su reti senza misurazioni WAN attive.
- [x] **Elezione Deterministica Primary Gateway (Issue #26 / PR #49):** Confronto rigoroso per segmento di percorso URL (`split('/')[-1] == str(gw_id)`) evitando falsi positivi da sottostringa (es. ID `10` vs `104`/`210`).
- [x] **Accuratezza Spettro RF 5 GHz UNII-3 vs 6 GHz (PR #50):** Corretta la classificazione dei canali dispari UNII-3 (149-165) a 5 GHz e disaccoppiato il flag Wi-Fi 7 EHT dalla frequenza 6 GHz.
- [x] **Risoluzione Network ID Regole e Prenotazioni (Issue #33 / PR #51):** Chiamata al metodo corretto `fetch_account_info()` e salvaguardia chiamate `/networks/None`.
- [x] **Trasparenza Segnale Senza Placeholder -55 dBm (PR #52):** Mantenimento di `signal_rssi = None` in assenza di lettura e pulizia dello storico RSSI e Health Score.
- [x] **Stabilizzazione Tassi Simulati Demo Mode (PR #53):** Ancoraggio delle variazioni casuali alla base fissa iniziale (`_demo_base_rates`) prevenendo drift moltiplicativo esponenziale.

#### 5. 🔒 Hardening di Sicurezza & Vulnerability Remediation (Security Advisories - @carbones73)
*(Patch di sicurezza fornite da @carbones73 per 4 GitHub Security Advisories con test di regressione inclusi)*
- [x] **Protezione CORS & CSRF Middleware (GHSA-jgpm-8wqq-cchm):** Chiusura di `allow_origins=["*"]`, introduzione di `CORS_ORIGINS` e blocco preventivo richieste mutanti (POST/PUT/PATCH/DELETE) con `Sec-Fetch-Site: cross-site`.
- [x] **Sanitizzazione Password Wi-Fi dall'Overview di Rete (GHSA-8fm4-wcq4-ch2p):** Rimozione ricorsiva preventiva di chiavi contenenti password (`password`, `passphrase`, `psk`, `network_key`, ecc.) dalla cache pubblica `/api/network/overview`.
- [x] **Interactive API Docs Toggle `API_DOCS` (GHSA-f9xp-vqq6-f6r4):** Montaggio di `/docs`, `/redoc` e `/openapi.json` condizionato alla variabile `API_DOCS=true` (disattivato di default per proteggere endpoint di scrittura).
- [x] **Permessi File Restrittivi `0600` per `session.json` (GHSA-pqh9-q8vm-x9mh):** Creazione atomica con `0o600` e `fchmod` prima del troncamento per proteggere il token cloud 2FA da altri utenti sull'host.

#### 6. 🌐 Visibilità & Ricerca Indirizzi IPv6 Dispositivi (Issue #43 - @jpatchMC)
*(Risolta - GitHub Issue #43: "ip6 addresses visable within devices page")*
- [x] **Estrazione Dual-Stack Completa (Global SLAAC & Link-Local):** Aggiornata la pipeline di normalizzazione in `eero_client.py` per estrarre sia gli indirizzi IPv6 Global Unicast / ULA (`ipv6_addresses`), sia gli indirizzi Link-Local `fe80::` (`ipv6_link_local`), esponendo la collezione unificata `ipv6_all` nel modello dati.
- [x] **Isolamento Resolver DNS AdGuard:** Gli indirizzi Link-Local non instradabili (`fe80:...`) restano rigorosamente esclusi dal payload inviato ad AdGuard Home (`ids`), preservando la corretta risoluzione DNS e rispettando il flag `drop_ipv6`.
- [x] **Ricerca Istantanea per Indirizzo IPv6 nella Tabella Dispositivi:** Esteso il filtro reattivo `filteredDevices()` in `app.js` per effettuare matching su prefissi, ottetti completi o indirizzi IPv6 interi (`ipv6`, `ipv6_addresses`, `ipv6_link_local`).
- [x] **Badge Discreto IPv6 nella Tabella Client:** Aggiunto un badge compatto `IPv6` accanto al MAC address con tooltip hover che mostra la lista completa degli indirizzi associati all'apparato.
- [x] **Sezione Dedicata nel Modale Dispositivo con Copia con 1 Clic:** Box informativo nella scheda Generale del modale dispositivo con conteggio indirizzi, badge cromatici di categoria (*SLAAC / Global* vs *Link-Local*) e pulsante rapido di copia negli appunti con feedback visivo.

---

### 🤖 Release v1.6.0 — 🤖 AI Network Diagnostics, 🔐 Local RBAC, ⏱️ Smart Automations & 🏡 Homelab Bridge

> **Obiettivo:** Trasformare la suite in un sistema diagnostico e operativo completo per ambienti Homelab e Small Business, introducendo un motore di **diagnostica euristica e in linguaggio naturale** per l'analisi di rete, un modulo avanzato di **Controllo degli Accessi Basato sui Ruoli (Local RBAC & User Management - Issue #39)** con permessi granulari di lettura e azione per proteggere la rete senza esporre le credenziali Amazon/eero, un sistema di **pianificazione profili e automazioni (Parental Scheduling & Bufferbloat SLA)**, l'integrazione nativa con **Home Assistant (MQTT Discovery) e Prometheus (`/metrics`)**, il supporto a **nuovi canali di notifica self-hosted (Discord, Gotify, NTFY, Pushover)**, **routing URL persistente & layout responsive (PR #28 e PR #29 - @DannyFeliz)**, **resilienza cloud poller & bonifica valori placeholder (Issue #55 e #56 - @carbones73, Issue #57 - @jpatchMC)** e un **worker asincrono di compattazione e data retention** per mantenere il database SQLite snello e performante nel lungo periodo.

#### 1. 🤖 AI Network Diagnostics & Intelligent Health Score
* [x] **Natural Language Health Analysis (Diagnosi Descrittiva Dinamica):**
  * Generazione dinamica di sintesi diagnostiche descrittive e contestuali all'interno del modale *Network Health Score*.
  * Spiegazione discorsiva dei fattori di penalità: attenuazione RSSI anomala ($< -75\text{ dBm}$), sovraffollamento della banda 2.4 GHz rispetto a 5/6 GHz, link PHY sottodimensionati o negoziazioni Ethernet degradate a 100 Mbps anziché 1 Gbps / 2.5 Gbps su porte e switch cablati.
  * Generazione di consigli guidati e pratici (es. *"Il nodo Studio negozia a 100 Mbps: verificare il cavo Ethernet Cat5e/Cat6 o la porta dello switch intermedio"*).
* [x] **Sticky Clients & Roaming Advisor (Issue #43 - @jpatchMC):**
  * Riscontro alla richiesta di roaming client sollevata in Issue #43: non potendo forzare la de-autenticazione dal cloud eero (gestita autonomamente dal firmware TrueMesh 802.11k/v), introduzione di un'euristica mirata per identificare i dispositivi mobili agganciati a nodi mesh distanti con RSSI debole pur essendo in prossimità di nodi con segnale nettamente superiore ($\Delta \text{RSSI} \ge 20\text{ dBm}$).
  * Badge visuale *"Roaming Sub-Ottimale"* nel modale apparato e nella lista client con suggerimenti operativi per favorire il riposizionamento beacon o il roaming.
* [x] **Anomaly Detection sul Traffico Notturno IoT:**
  * Analizzatore statistico su serie storiche SQLite (`device_usage_history`) durante le ore notturne (01:00 - 06:00).
  * Rilevamento automatico di anomalie (outlier statistici) per download/upload anomali su telecamere IP, sensori domotici o smart TV, con notifica immediata di potenziale compromissione o loop di rete.

#### 2. 🔐 Local Role-Based Access Control (RBAC) & User Management (Issue #39)
*(In risposta alla richiesta della community in Issue #39: "Read-Only Mode / Role-Based Access Control (RBAC) for Local Dashboard")*
* **Architettura a Sessione Cloud Unificata & Utenti Locali Indipendenti:**
  * Mantenimento della connessione a monte verso eero Cloud imperniata sull'unico token principale già autenticato con 2FA dall'amministratore di rete (`session.json`).
  * Nessuna necessità di distribuire credenziali Amazon/eero o codici OTP secondari a familiari, colleghi o ospiti.
  * Gli utenti locali autenticano la loro sessione direttamente contro la dashboard mediante credenziali semplici e sicure (username e password memorizzate localmente).
* **Schema Dati SQLite (`metrics.db`) & Bootstrap Trasparente:**
  * Nuova tabella relazionale `local_users` (`id`, `username`, `password_hash`, `is_admin`, `permissions`, `created_at`, `last_login`).
  * Hashing crittografico leggero e robusto standard Python (`hashlib.pbkdf2_hmac` con salt crittografico casuale, digest SHA-256 e 100.000 iterazioni, senza librerie binarie C o dipendenze esterne pesanti).
  * Inizializzazione trasparente al primo avvio dell'utente `admin` predefinito, con possibilità di pre-configurazione o override tramite variabili d'ambiente opzionali `ADMIN_USER` e `ADMIN_PASSWORD`.
* **Matrice dei Permessi Granulari (Read & Action Scopes):**
  * **Ambiti di Visibilità (Read Scopes):**
    * `view_topology`: Visualizzazione della mappa dei nodi mesh, stato operativo e tipologia di backhaul.
    * `view_devices`: Accesso all'elenco dei dispositivi connessi/noti, indirizzi IP, MAC e frequenze radio.
    * `view_rules`: Consultazione delle prenotazioni DHCP e delle regole di Port Forwarding attive.
    * `view_guest_wifi`: Visualizzazione dello stato della rete Wi-Fi Ospiti e scansione del QR code.
    * `view_speedtest`: Consultazione dello storico delle misurazioni WAN e dei grafici di prestazione SLA.
    * `view_dns_sync`: Monitoraggio dello stato delle istanze Multi-Engine DNS e dei log di sincronizzazione.
  * **Ambiti di Operatività & Modifica (Write/Action Scopes):**
    * `action_reboot_nodes`: Autorizzazione al riavvio dell'intera rete mesh o di singoli beacon eero.
    * `action_edit_devices`: Modifica di nomi personalizzati, categorie, note e preferiti (⭐).
    * `action_manage_rules`: Creazione, modifica e cancellazione di prenotazioni IP statiche e regole di inoltro porte.
    * `action_toggle_guest`: Abilitazione/disabilitazione della rete ospiti e rigenerazione della password.
    * `action_run_speedtest`: Esecuzione di nuovi test di velocità on-demand sull'hardware del gateway.
    * `action_sync_dns`: Esecuzione forzata manuale della sincronizzazione verso i server DNS locali.
  * **Privilegi Superadmin Esclusivi:**
    * Gestione completa (creazione, modifica permessi, reset password, eliminazione) degli account locali.
    * Autorizzazione all'avvio dell'aggiornamento automatico del container Docker in-app (`/api/system/update/trigger`).
* **Backend Security & Endpoints FastAPI:**
  * Nuove rotte di autenticazione locale: `POST /api/auth/local/login`, `POST /api/auth/local/logout`, `GET /api/auth/local/me`.
  * Endpoint CRUD di gestione utenti riservati al superadmin: `GET|POST|PUT|DELETE /api/users`.
  * Dependency injection riutilizzabile `require_permission(perm_key)` su tutte le rotte operative per bloccare con `HTTP 403 Forbidden` qualsiasi tentativo di bypass o richiesta non autorizzata.
* **Interfaccia Utente Reattiva (Alpine.js + Tailwind):**
  * Modale dedicato *"Gestione Utenti & Permessi"* accessibile solo agli amministratori, con elenco utenti, badge di ruolo e switch a griglia (toggle interattivi iOS-style) per abilitare/disabilitare ciascun permesso.
  * Condizionamento visuale dinamico dell'interfaccia con direttive Alpine `x-show` e `x-if` per nascondere o disabilitare sezioni della sidebar e pulsanti operativi (es. pulsanti di reboot, modifiche regole o toggle rete ospiti) in base ai claim autorizzativi restituiti dalla sessione.

#### 3. ⏱️ Smart Automations, Schedules & ISP Monitoring
* **Parental & Device Scheduling (Profili e Gruppi di Dispositivi):**
  * Creazione e gestione di gruppi logici (es. *"Bambini / Console"*, *"Smart TV"*, *"IoT Guest"*).
  * Motore di schedulazione temporale con regole ricorrenti (giorni feriali, fine settimana, orari notturni) per sospendere o ripristinare automaticamente l'accesso a internet dei client appartenenti al gruppo tramite le API cloud eero (`paused: true/false`).
  * Interfaccia visuale drag-and-drop o griglia a blocchi orari per configurare con facilità le finestre di pausa.
* **Speedtest & Bufferbloat Scheduler Avanzato:**
  * Pianificazione automatizzata e flessibile dei test di velocità WAN (es. ogni 6 ore, ogni 12 ore o in finestre orarie dedicate).
  * Analisi comparata della latenza: calcolo del bufferbloat tramite campionamento del ping sotto carico (durante upload/download attivo) rispetto al ping a riposo (idle).
  * Monitoraggio continuativo dello SLA contrattuale con allarme automatico (Telegram, Webhook, Discord) in caso di violazione prolungata delle soglie minime garantite.
* **Auto-Maintenance Notturna:**
  * Monitoraggio continuo dei tassi di errore pacchetti (drop rate) e dei tempi di attività (uptime) dei nodi mesh.
  * Opzione per abilitare il riavvio programmato facoltativo e sequenziale dei nodi o dell'intera rete durante fasce orarie notturne a impatto zero (es. ore 04:30), prevenendo memory leak o blocchi firmware.

#### 4. 🏡 Espansione Ecosistema Homelab & Notifiche
* **Integrazione Home Assistant & MQTT Auto-Discovery:**
  * Client MQTT asincrono integrato con pubblicazione automatica di topic e configurazioni Home Assistant Discovery (`homeassistant/binary_sensor/...`, `homeassistant/sensor/...`, `homeassistant/switch/...`).
  * Device Tracker di presenza in tempo reale per tutti i dispositivi noti (stato `home`/`not_home` sincronizzato con l'associazione fisica Wi-Fi/LAN).
  * Entità sensore per stato e salute dei nodi mesh, throughput WAN, latenza ping e numero di client connessi.
  * Switch interattivi in Home Assistant per controllare con un clic la Rete Ospiti e la modalità Gaming Focus Mode.
* **Endpoint Metriche Prometheus (`/metrics`):**
  * Esposizione nativa delle metriche applicative e di rete in formato standard OpenMetrics / Prometheus.
  * Metriche esportate: `eero_device_count{band, node}`, `eero_wan_download_mbps`, `eero_wan_upload_mbps`, `eero_ping_latency_ms`, `eero_node_status{node, status}`, `eero_sla_reliability_score`.
  * Fornitura di un template dashboard Grafana preconfezionato (`integrations/grafana/dashboard.json`).
* **Canali di Notifica Self-Hosted Espansi (Multi-Notifier Dispatcher):**
  * Architettura modulare `NotificationDispatcher` per l'inoltro multi-canale parallelo o selettivo degli allarmi (`new_device`, `node_offline`, `anomaly_detected`, `sla_breach`, `daily_digest`).
  * Supporto nativo per **Discord** (con rich embeds formattati e badge colorati), **Gotify** (notifiche push su server self-hosted con priorità configurabile), **NTFY** (notifiche push HTTP pub-sub universali) e **Pushover** (con suoni personalizzati e token applicativo).
* **Estensione Multi-Engine DNS (Blocky & Unbound):**
  * Supporto all'ecosistema DNS homelab esteso oltre ad AdGuard, Pi-hole e Technitium.
  * Integrazione con **Blocky** (lightweight DNS proxy per Kubernetes/Docker) e **Unbound** (server ricorsivo per homelab avanzati con sincronizzazione automatica dei record A/PTR locali).

#### 5. ⚡ Database Retention, Compattazione & Ottimizzazioni UX
* **Data Retention & Aggregation Worker:**
  * Worker asincrono in background per compattazione e aggregazione trasparente del database SQLite `metrics.db`.
  * Architettura di tiering temporale: campioni grezzi a granularità elevata (10s) conservati per 7 giorni; rollup orario per dati tra 8 e 30 giorni; aggregati giornalieri/mensili per analisi storiche a lungo termine (fino a 90 giorni).
  * Manutenzione periodica programmata del database SQLite in modalità WAL con esecuzione di `PRAGMA optimize;` e `VACUUM;` notturno per garantire dimensioni del database contenute (< 100 MB).
* **Activity Log Multi-Filtro (Top Bandwidth Hogs):**
  * Filtri avanzati e interattivi per la classifica e il grafico dei consumi per dispositivo: filtraggio simultaneo per categoria apparato (Computer, Smartphone, IoT, Entertainment), per banda di frequenza (2.4 GHz, 5 GHz, 6 GHz, Cablato) o per nodo mesh di attestazione.
* **Ottimizzazioni Layout Responsive UI (PR #29 / Issue #46 - @DannyFeliz):**
  * Riorganizzazione dell'header con menu a comparsa (gear menu) su smartphone e tablet per eliminare l'affollamento dei comandi.
  * Sidebar collassabile e reflow della tabella apparati in card responsive leggibili su schermi stretti (320px–1024px) senza scroll orizzontale forzato.
  * Adattamento touch-friendly per KPI card, grafici, modali di dettaglio, prenotazioni IP statici e inoltro porte.
* **Persistenza Stato Navigazione & Filtri Dispositivi via URL (PR #28 / Issue #45 - @DannyFeliz):**
  * Percorsi stabili serviti per ciascuna vista principale (`/`, `/devices`, `/speedtest`, `/controls`, `/manual`) con routing sincronizzato tramite HTML5 History API.
  * Sincronizzazione real-time dei filtri di ricerca e frequenza con la query string dell'URL (inclusi caratteri Unicode ed emoji), con piena persistenza su ricaricamento pagina (F5) e navigazione con i tasti *Avanti* e *Indietro* del browser.
  * Prevenzione del flash visivo di righe non filtrate durante il caricamento asincrono iniziale di profili e dispositivi.
* **Progressive Web App (PWA) & Backup Wizard:**
  * Aggiunta di Web App Manifest (`manifest.json`), service worker per caching offline degli asset statici (CSS, JS, icone SVG) e supporto alla modalità *standalone* a tutto schermo su pannelli touch a parete (Wall Dashboard), tablet e smartphone.
  * Wizard guidato di esportazione e importazione configurazione JSON (`GET /api/system/backup`, `POST /api/system/restore`) per salvataggio e ripristino sicuro di alias personalizzati, impostazioni DNS, preferenze notifiche e parametri di automazione senza richiedere dump manuali del database.

#### 6. 📰 Hub "Novità e Note di Rilascio eeroOS" & Community Updates (Zendesk & Reddit Public Hub)
* **Backend Poller & Scraping Autonomo (`app/services/eero_news_service.py`):**
  * Client HTTP asincrono che interroga periodicamente l'API pubblica e non autenticata del centro supporto eero: `GET https://eero.zendesk.com/api/v2/help_center/en-us/articles/209636523.json` (con fallback su `https://support.eero.com/...`).
  * Parsing HTML avanzato con regex/parser mirato privo di dipendenze esterne: estrazione automatica di versione, data di rilascio, elenco puntato delle novità, highlights di sicurezza e classificazione semantica automatica dei tag (*Sicurezza*, *Wi-Fi 7 / 6 GHz*, *Stabilità*, *Prestazioni*, *Smart Home*).
  * Cache a lunga durata con poller di background programmato ogni 6 ore, garantendo impatto nullo sul traffico di rete e zero rate limiting.
* **Correlazione Firmware Locale (eero Client API):**
  * Interrogazione e monitoraggio della versione firmware attualmente installata su ciascun nodo del mesh locale (`/2.2/networks/{id}/updates` e `get_eeros()`).
  * Rilevamento in tempo reale dell'allineamento della rete rispetto all'ultima release ufficiale eero (`is_up_to_date`) e dello stato di roll-out graduale (`update_available`).
* **Feed Community Resiliente (Reddit r/amazoneero):**
  * Integrazione con l'endpoint pubblico Reddit (`r/amazoneero`) per recuperare gli ultimi thread di discussione e benchmark su stabilità e bug dei firmware appena rilasciati.
  * Gestione trasparente e tollerante ai fallimenti: fallback immediato su feed interno curato in caso di restrizioni 403 o assenza di connettività.
* **Persistenza Dedicata SQLite (`metrics.db`):**
  * Nuova tabella `eero_release_notes` per l'archiviazione persistente delle versioni, date, array JSON dei contenuti e flag di sicurezza.
  * Endpoint REST dedicati: `GET /api/system/eero-news` e `POST /api/system/eero-news/refresh`.
* **Frontend Alpine.js Windows 11 Fluent Design:**
  * Nuova voce di navigazione nella sidebar collassabile con icona SVG a tema giornale/feed (coerente con lo stile senza emoji dell'interfaccia) e badge pulsante per update disponibili.
  * Banner di stato acrilico superiore: Card verde acrilica se la rete è allineata all'ultima versione; Card ambra/blu con avviso di rolling release graduale se è disponibile un firmware più recente.
  * Accordion espandibili per ogni release con badge colorati, lista puntata, barra di ricerca istantanea e filtri rapidi (*Tutte*, *Sicurezza*, *Wi-Fi 7*, *Stabilità*).
  * Supporto Dual-Theme (Light & Dark Mode) e localizzazione bilingue IT / EN completa (`it.json`, `en.json`).

#### 7. 🛡️ Resilienza Cloud Poller, Trasparenza Dati & IPv6 ULA (Issue #55, #56 - @carbones73 & Issue #57 - @jpatchMC)
* **Gestione Resiliente Fallimenti Cloud eero & Stale State (Issue #55 - @carbones73):**
  * Rilevamento esplicito delle mancate risposte o errori HTTP (401 Unauthorized, 503 Outage) in `get_network_details()` e `get_eeros()`.
  * Blocco dell'avanzamento fasullo del timestamp `last_poll_time` in caso di errore, esposizione del flag `data_stale: true`, timestamp `last_successful_poll` e contatore `consecutive_failed_polls`.
  * Sospensione dei falsi allarmi `node_offline` su dati non aggiornati durante un'interruzione cloud.
  * Banner UI informativo per avviso di rete non raggiungibile e prompt di re-autenticazione immediata in caso di sessione scaduta (HTTP 401).
  * Notifica automatica multi-canale (`cloud_unreachable` / `cloud_recovered`) dopo N fallimenti consecutivi.
* **Bonifica Valori Placeholder e Normalizzazione Rigorosa (Issue #56 - @carbones73):**
  * Eliminazione dei fallback hardcoded arbitrari che simulano misurazioni reali:
    * `public_ip`: mantenimento a `null` (anziché `0.0.0.0` o IP LAN gateway) con visualizzazione "n/a" nell'interfaccia.
    * `gateway_ip`: mantenimento a `null` (anziché forzatura su subnet predefinita `192.168.4.1`), adeguando lo step 3 dell'elezione del primary gateway e i template UI.
    * `rx_bytes` / `tx_bytes`: rimozione della stima sintetica `packets * 1420` / `packets * 280` spacciata per contatore reale.
    * Frequenza Wi-Fi nodi: etichettatura esplicita `(stimata)` o omissione della banda qualora dedotta unicamente dal modello hardware (es. Pro 6E / Max 7) in assenza di canale operativo effettivo.
* **Supporto & Reverse Client Enrichment Indirizzi IPv6 ULA vs GUA (Issue #57 - @jpatchMC):**
  * **Fase 1 (Completata in v1.6.0-rc1):** Classificazione deterministica RFC 4193 e RFC 4291 in `eero_client.py` con partizionamento in `ipv6_gua`, `ipv6_ula`, `ipv6_link_local`, badges colorati in `#deviceModal` e sincronizzazione sicura sui server DNS escludendo i Link-Local `fe80::`.
  * **Fase 2 (Reverse Client Enrichment & NDP Discovery - v1.6.0-rc2):**
    * Risoluzione del limite di routing L2/L3 eero (i pacchetti DNS LAN verso AdGuard non attraversano la WAN e non vengono visti dal cloud eero).
    * Ingestion API dedicata (`POST /api/network/enrichment/neighbors`) per consentire a script/cron esterni su host AdGuard di inviare coppie ULA ↔ MAC.
    * Native Pull & Probe Worker in `dns_manager.py`: scansione dei client non assegnati (`auto_clients`) da AdGuard Home, probe ICMPv6 asincrono non bloccante e risoluzione MAC tramite tabella di vicinato (`ip -6 neigh`).
    * Persistenza in tabella SQLite `device_discovered_ips` e arricchimento reattivo del payload dispositivi.
    * Risincronizzazione "Full-Circle" verso AdGuard: unione automatica dell'indirizzo ULA scoperto al client nominato in AdGuard, azzerando i client anonimi.
    * Badge visuale UI dedicato `ULA (DISCOVERED)` o `ULA (NDP)` e tooltip informativo nel `#deviceModal`.

#### 8. 📦 Local Asset Bundling & Total Offline Independence (Issue #58) & 🆕 Ordinamento "Recently Joined" (Issue #60)
* **Local Asset Bundling & Funzionamento 100% Offline (Issue #58 - @jpatchMC):**
  * Eliminazione di tutte le dipendenze da CDN esterne (`cdn.tailwindcss.com`, `cdn.jsdelivr.net`, `unpkg.com`, `fonts.googleapis.com`) che impediscono il caricamento dell'interfaccia durante i blackout Internet o outage dell'operatore (ISP outage).
  * Packaging e distribuzione locale delle librerie in `app/static/vendor/` (`tailwind`, `alpine.min.js`, `chart.umd.min.js`, `lucide.min.js`) e self-hosting dei font (Inter, JetBrains Mono WOFF2) in `app/static/fonts/`.
  * Garanzia di caricamento istantaneo e consultazione della dashboard locale sulla LAN anche con linea WAN scollegata.
* **Ordinamento e Filtro Dispositivi per "Primo Accesso / Più Recenti" (Issue #60 - @DannyFeliz):**
  * Propagazione del timestamp `first_seen` (già presente e storicizzato nella tabella `known_devices`) all'interno del payload dell'endpoint `/api/devices`.
  * Aggiunta del criterio di ordinamento *"Primo Accesso / Più Recenti"* (`first_seen` decrescente) nel dropdown personalizzato dei dispositivi in `index.html` e `app.js`.
  * Badge visivo compatto `"NEW"` per gli apparati visti per la prima volta nelle ultime 24 ore o 7 giorni e toggle filtro rapido per isolare i nuovi arrivati.

---

#### 📋 Checklist di Sviluppo Modulare per la Release v1.6.0

##### Modulo 1: Backend FastAPI, Auth & Engine Core (Completato)
- [x] Implementazione modulo di autenticazione locale e sessioni utente (`app/routers/local_auth.py`).
- [x] Router CRUD di gestione utenti locali riservato all'amministratore (`app/routers/users.py`).
- [x] Dependency injection `require_permission(perm_key)` con blocco `HTTP 403 Forbidden` per protezione rotte API.
- [x] Implementazione del motore diagnostico euristico in linguaggio naturale (`app/services/diagnostics_service.py`).
- [x] Algoritmo di rilevamento *Sticky Clients & Roaming Advisor* basato su differenziale RSSI nodi mesh vicini (Issue #43).
- [x] Analizzatore euristico notturno per rilevamento anomalie di traffico su dispositivi IoT/telecamere.
- [x] Motore di scheduling orario (`app/services/scheduler.py`) per automazioni e gruppi dispositivi (Parental Control).
- [x] Calcolo e tracciamento dell'indice di bufferbloat nei cicli di speedtest (`ping_under_load` vs `ping_idle`).
- [x] Routine di manutenzione notturna automatica con monitoraggio drop rate e riavvio opzionale programmato.
- [x] Endpoint REST dedicati per backup/ripristino (`/api/system/backup` e `/api/system/restore`).
- [x] Gestione esplicita errori HTTP cloud eero, flag data_stale e contatore fallimenti poller (Issue #55 - @carbones73).
- [x] Bonifica dei fallback placeholder fittizi (0.0.0.0, 192.168.4.1, stime byte e presunzioni frequenze) a favore di valori null / (stimati) reali (Issue #56 - @carbones73).
- [x] Estensione modello IPv6 per rilevamento/derivazione indirizzi ULA in coesistenza con GUA (Issue #57 - @jpatchMC).
- [x] Wizard visuale di primo avvio per Setup Amministratore (Zero-Default Security) con rotte `GET /api/auth/local/status` e `POST /api/auth/local/setup`, bonifica credenziali hardcoded da UI e supporto headless bypass Docker con `ADMIN_USER` / `ADMIN_PASSWORD`.

##### Modulo 2: Database SQLite & Data Retention Engine (`metrics.db`) (Completato)
- [x] Nuova tabella `local_users` per account locali con hashing PBKDF2/SHA-256 e schema permessi JSON.
- [x] Routine di bootstrap trasparente al primo avvio per utente `admin` predefinito (supporto env `ADMIN_USER`/`ADMIN_PASSWORD`).
- [x] Nuova tabella `device_schedules` per profili, finestre temporali e regole di accensione/spegnimento connettività.
- [x] Nuova tabella `iot_traffic_anomalies` per la storicizzazione delle anomalie di traffico rilevate.
- [x] Worker asincrono di compattazione tiering (`retention_worker.py`): rollup orario/giornaliero e pulizia campioni grezzi.
- [x] Job periodico di compattazione e manutenzione SQLite WAL (`PRAGMA optimize` e `VACUUM`).

##### Modulo 3: Frontend Alpine.js, Tailwind CSS & PWA (Completato)
- [x] Menu di navigazione unificato (desktop sidebar e mobile drawer) senza titoli di categoria e rimozione ingranaggio header.
- [x] Riorganizzazione barra di navigazione laterale (Sidebar) e mobile drawer con gerarchia a 6 sezioni fisse: 1. Dashboard & Mesh, 2. Dispositivi, 3. Speed test, 4. Ospiti, 5. Qualità e analytics, 6. Impostazioni (Accordion espandibile).
- [x] Ristrutturazione viste e separazione delle responsabilità: vista pura 'Speed test' (prestazioni e bufferbloat, senza metriche segnale), vista 'Ospiti' rapida per condivisione (QR code acrilico e copia credenziali negli appunti), vista unificata 'Qualità e analytics' (KPI segnale, grafici distribuzione e SLA ISP senza Data Export Center).
- [x] Menu ad albero 'Impostazioni' con animazione Fluent chevron e 4 sub-rotte dedicate: Controlli & Ospiti (`/settings/controls`), Gestione Utenti & Permessi (`/settings/users`), Backup & Ripristino (`/settings/backup`), Verifica aggiornamenti (`/settings/updates`) con monitoraggio SQLite e Docker Hub.
- [x] Modale dedicato *"Gestione Utenti & Permessi"* con tabella utenti e switch a griglia (toggle iOS-style) per ciascun permesso.
- [x] Condizionamento reattivo della UI (visibilità voci sidebar e pulsanti operativi) in base ai claim autorizzativi dell'utente loggato (`can(...)`).
- [x] Interfaccia di login locale per sessioni multi-utente con gestione scadenza token e logout pulito.
- [x] Integrazione delle diagnosi descrittive dinamiche in linguaggio naturale nel modale *Network Health Score*.
- [x] Badge *"Roaming Sub-Ottimale"* e schede consiglio per dispositivi con connessione non ideale (Issue #43).
- [x] Interfaccia visuale drag-and-drop / griglia oraria per la gestione delle pianificazioni (Parental Scheduling).
- [x] Selettori multi-filtro avanzati per la classifica Top Bandwidth Hogs (per categoria, frequenza e nodo mesh).
- [x] Ottimizzazioni layout responsive mobile e tablet, menu unificato e schede apparati adattive (PR #29 / Issue #46).
- [x] Persistenza stato navigazione, routing stabile e filtri dispositivi via URL e HTML5 History API (PR #28 / Issue #45).
- [x] Banner visivo per stato telemetria stale / cloud disconnesso e notifica di ri-autenticazione per token scaduto 401 (Issue #55).
- [x] Aggiornamento UI per visualizzazione trasparente di valori non disponibili ("n/a") al posto dei fallback arbitrari (Issue #56).
- [x] PWA Manifest (`manifest.json`), icone responsive e service worker per installazione su pannelli a parete / tablet.
- [x] Modale guidato per l'esportazione e il ripristino con 1 clic del backup di configurazione in formato JSON.

##### Modulo 4: Gestione Log di Sistema, Live Console & Integrazioni Homelab (Completato)
- [x] Logger asincrono unificato (`app/services/log_service.py`), tabella SQLite `system_logs` e file rotativo `data/system.log`.
- [x] Configurazione profondità log a caldo (`DEBUG`, `INFO`, `WARNING`, `ERROR`), retention temporale flessibile (24h, 7gg, 15gg, 1m, custom) e worker di pulizia `retention_worker.py`.
- [x] UI Card 7 in Controlli & Ospiti con Live Console Viewer, ricerca full-text, chip per severità, download log (.log/.json) e modale di svuotamento sicuro.
- [x] Client MQTT asincrono con Home Assistant Auto-Discovery (`app/services/mqtt_client.py`) per telemetria WAN/Mesh, sensori binari e device tracking.
- [x] Endpoint nativo OpenMetrics/Prometheus (`GET /metrics` e `GET /api/metrics/prometheus`) e template dashboard Grafana (13 pannelli) in `deploy/grafana/eero_dashboard.json`.
- [x] Dispatcher multi-canale di notifica con connettori nativi per Discord Webhook e Pushover, allarmi per degrado bufferbloat, interferenze mesh, brute-force e backup.
- [x] Aggiornamento documentazione tecnica, 4 nuovi capitoli manuale integrato (`app/routers/manual.py`) e test pre-release (1033 test superati al 100%).

##### Modulo 5: 📰 eeroOS Release Notes & Community Updates Hub (Completato)
- [x] Client HTTP asincrono e parser HTML Zendesk (`app/services/eero_news_service.py`).
- [x] Correlazione firmware locale e calcolo stato di allineamento flotta mesh (`is_up_to_date` / `update_available`).
- [x] Connettore feed community Reddit (`r/amazoneero`) con gestione resiliente di fallback su blocco 403 / offline.
- [x] Tabella dedicata SQLite `eero_release_notes` con indici, serializzazione JSON e salvataggio automatico.
- [x] Poller periodico di background a intervallo di 6 ore integrato in `BackgroundPoller`.
- [x] Endpoint REST FastAPI: `GET /api/system/eero-news` e `POST /api/system/eero-news/refresh`.
- [x] Nuova voce di navigazione nella sidebar con icona SVG Windows 11 Fluent (senza emoji) e badge dinamico.
- [x] Vista dedicata con banner di stato acrilico (Verde per rete allineata, Ambra/Blu per rolling release disponibile).
- [x] Accordion espandibile per ciascuna release con chip tag (Sicurezza, Wi-Fi 7 / 6 GHz, Stabilità, Prestazioni) e ricerca real-time.
- [x] Supporto completo Dual-Theme (Dark/Light mode) e localizzazione bilingue IT / EN (`it.json`, `en.json`).
- [x] Mock realistici per Demo Mode e suite di test unitari/integrazione (478 test superati al 100%).

##### Modulo 6: 📦 Local Asset Bundling (Issue #58) & 🆕 Ordinamento "Recently Joined" (Issue #60) (Completato al 100%)
- [x] Packaging e bundle locale di tutte le librerie in `app/static/vendor/` (`tailwind.min.js`, `alpine.min.js`, `chart.umd.min.js`, `lucide.min.js`) ed eliminazione dipendenze CDN esterne (Issue #58 - @jpatchMC).
- [x] Self-hosting locale dei file font WOFF2 per Inter e JetBrains Mono in `app/static/fonts/` con regole `@font-face` in `app/static/css/fonts.css` (Issue #58).
- [x] Garanzia caricamento 100% offline della dashboard e gestione eero su LAN in assenza totale di connettività WAN/ISP con pre-caching PWA Service Worker (Issue #58).
- [x] Propagazione del campo `first_seen` da `known_devices` nel payload JSON dell'endpoint `/api/devices` e calcolo flag temporali `is_new` e `is_new_24h` (Issue #60 - @DannyFeliz).
- [x] Implementazione del sorting per *"Primo Accesso / Più Recenti"* in `app.js` e aggiunta dell'opzione nel dropdown desktop della toolbar e mobile in `index.html` (Issue #60).
- [x] Badge compatto visivo `"NEW"` su tabella desktop e card mobile, pill/chip di filtro rapido "Nuovi" e visualizzazione data primo accesso nel modal dispositivo (Issue #60).
- [x] Esposizione immediata del tempo relativo di primo accesso (`formatFirstSeenRelative`) e data formattata completa direttamente nella riga del dispositivo (accanto al nodo/categoria) su tabella desktop, card mobile e finestra modale dispositivo (Issue #60 - @WillFulmer).
- [x] Localizzazione bilingue completa delle nuove stringhe in `it.json` ed `en.json` (Issue #60).
- [x] Test di regressione automatizzati completi in `scripts/run_pre_release_tests.py` (1093/1093 test superati al 100%).

##### Modulo 7: 🔍 Reverse Client Enrichment & ULA Discovery via NDP / AdGuard (Issue #57 - @jpatchMC) (Completato al 100%)
- [x] Creazione tabella SQLite `device_discovered_ips` in `app/services/db.py` (colonne: `mac_address`, `ip_address`, `ip_type`, `source`, `first_seen`, `last_seen`) e metodi async CRUD.
- [x] Endpoint REST FastAPI dedicato di Ingestion: `POST /api/network/enrichment/neighbors` per ricevere mapping ULA/GUA ↔ MAC da agenti, script cron su AdGuard host o sidecar.
- [x] Endpoint di consultazione e diagnostica: `GET /api/network/enrichment/mappings` e trigger manuale scansione `POST /api/network/enrichment/scan-adguard`.
- [x] Worker di Pull & Probe in `enrichment_service.py` & `dns_manager.py`: recupero client non associati (`auto_clients`) dall'API AdGuard `/control/clients`, probe ICMPv6 asincrono e risoluzione MAC via kernel neighbour table (`ip -6 neigh`).
- [x] Fusione trasparente degli IP scoperti nel modello dispositivi (`ipv6_ula`, `ipv6_addresses` e `ipv6_details` con flag `origin: "ndp_discovered"`) in `poller.py` ed `enrichment_service.py`.
- [x] Risincronizzazione "Full-Circle" verso AdGuard: inclusione automatica degli ULA scoperti nel payload del client nominato, per eliminare i client anonimi su AdGuard Home.
- [x] Badge UI dedicato `ULA (NDP / AdGuard)` con stile cromatico fucsia/ametista distintivo e tooltip informativo nel `#deviceModal`.
- [x] Test di regressione automatizzati in `scripts/run_pre_release_tests.py` (Test 23.4: Ingestion API, Validazione IP, Merge e DNS Sync propagation, 1048/1048 passati).

##### Modulo 8: 🛠️ Stabilità SQLite, QR Code Reti Ospiti Aperte & UX Digest (Issue #62, #63, #64) (Completato al 100%)
- [x] Risoluzione lock contention SQLite (`database is locked` e task orfani non gestiti) con `_write_lock`, timeout 60s e `PRAGMA busy_timeout = 60000;` (Issue #62 - @jonmacdonald).
- [x] Attesa sequenziale controllata dei campionamenti telemetrici in `poller.py` con eliminazione degli errori a stderr del container (Issue #62).
- [x] Supporto standard Wi-Fi `T:nopass` per la generazione del QR Code su reti ospiti prive di password (Issue #63 - @WillFulmer).
- [x] Aggiornamento pulsanti e toast di copia credenziali per reti ospiti aperte (`open_network_label`) (Issue #63).
- [x] Card Daily Digest Report estesa con indicazione esplicita dei canali di recapito attivi (Telegram, Webhook, Discord, Pushover) e link rapido alla card di configurazione (Issue #64 - @WillFulmer).
- [x] Test di regressione automatizzati aggiunti alla suite pre-rilascio (1104/1104 test superati al 100%).

##### Modulo 9: 🔍 UI ULA Enriched, Traduzioni Inglese & Lifecycle Pruning (Issue #65) (Completato al 100%)
- [x] Sincronizzazione dinamica degli indirizzi ULA scoperti nel campo `ipv6_all` del modello dati dispositivi (`poller.py` ed `enrichment_service.py`), consentendo la corretta visualizzazione di tutti gli IP arricchiti nel modale `#deviceModal` (Issue #65 - @jpatchMC).
- [x] Badge dedicato ad alta visibilità `ULA Enriched` (fucsia) sia nell'elenco indirizzi IPv6 del modale dettagli, sia nella tabella dispositivi per i client che presentano IP arricchiti via Reverse NDP / AdGuard.
- [x] Correzione traduzioni mancanti in lingua inglese:
  - Sottotitolo della card Pianificazioni Orarie (`schedules.empty_desc`).
  - Testo di fallback quando il QR Code ospiti non è disponibile (`guests_page.qr_not_available`).
- [x] Integrazione dell'invecchiamento e pulizia automatica `cleanup_stale_discovered_ips(retention_days=30)` nel ciclo di manutenzione notturna (`scheduler.py`) e nel worker di retention (`retention_worker.py`).
- [x] Test di regressione automatizzati estesi (1123/1123 test superati al 100%, inclusi test su rotte di Setup Amministratore e Zero-Default Security).
---

### 📦 Prossima Release (v1.6.1 / Prossimo Aggiornamento) — 🎛️ Personalizzazione Colonne Tabella & Raffinamenti UX (Issue #60)

> **Obiettivo:** Estendere la tabella principale dei dispositivi consentendo all'utente di scegliere liberamente quali colonne visualizzare e personalizzare la densità informativa, rispondendo al feedback della community (Issue #60 - @WillFulmer).

#### 1. Selettore Colonne & Personalizzazione Visibilità (Opzione B)
- [x] **Menu Selettore Colonne Dinamico (Column Visibility Dropdown):**
  - Aggiunta di un pulsante selettore colonne (`Columns` / `Colonne`) nella barra degli strumenti della tabella dispositivi con badge conteggio attivo (`7/8`).
  - Elenco checkbox Fluent per attivare o disattivare a piacimento le singole colonne della tabella:
    - *Indirizzo IP & MAC* (`address`)
    - *Profilo / Utente* (`profile`)
    - *Nodo Mesh di Connessione* (`node`)
    - *Banda & Connessione (Wi-Fi 2.4/5/6 GHz, Ethernet)* (`band`)
    - *Qualità Segnale & PHY Link Speed* (`signal`)
    - *Velocità e traffico cumulativo (DL / UL)* (`traffic`)
    - *Colonna dedicata 'Primo Accesso' (`Joined / First Seen` con ordinamento e date relative)*
    - *Stato Connessione (Online / Offline)* (`status`)
    - *Colonne fisse protette: Nome e Azioni*
- [x] **Persistenza Locale delle Preferenze (`localStorage`):**
  - Salvataggio immediato in `localStorage` (`eero_device_columns`) per mantenere le preferenze tra sessioni e ricaricamenti pagina.
  - Pulsante di ripristino configurazione predefinita (*Reset / Ripristina*).
- [x] **Layout Tabella Adattivo & Responsive:**
  - Adattamento fluido della larghezza (`min-width: max-content; width: 100%`) e compattazione coerente con il design system Windows 11 Fluent.
  - Colspan dinamico sulla riga vuota dei filtri (`:colspan="getActiveColumnsCount() + 2"`).

#### 2. 🏠 Pannello & Modale di Configurazione Visuale MQTT / Home Assistant Auto-Discovery
- [x] **Modale / Form di Configurazione UI per MQTT:**
  - Card e modale dedicati per configurare i parametri del broker MQTT direttamente dal browser, senza dover modificare a mano il `docker-compose.yml`:
    - Toggle On/Off Client MQTT (`mqtt_enabled`)
    - Broker Host (IP o hostname del broker, es. Mosquitto o Home Assistant) e Porta (default: `1883`)
    - Credenziali opzionali (Username / Password con campo password oscurabile)
    - Base Topic (default: `eero`)
    - Toggle Home Assistant Auto-Discovery (`mqtt_discovery_enabled`) e prefisso discovery (default: `homeassistant`)
    - Intervallo di pubblicazione telemetria in secondi (default: `60`s)
- [x] **Pulsante "Test Connessione Broker" in Tempo Reale:**
  - Chiamata diretta all'endpoint `POST /api/automations/mqtt/test` con feedback visivo immediato (badge di connessione riuscita con riepilogo broker/topic o messaggio d'errore contestuale), con supporto al test preventivo dei parametri non salvati del modale.
- [x] **Persistenza & Ricaricamento a Caldo (Hot-Reload):**
  - Salvataggio dei parametri nel database SQLite via `POST /api/automations/mqtt/config` e aggiornamento a caldo del client asincrono `mqtt_service` senza necessità di riavviare il container Docker.

#### 3. 🛡️ Hardening Immagine Docker & Mitigazione Vulnerabilità Docker Hub (Multi-Stage Alpine, Non-Root User & Trivy CI/CD)
- [x] **Migrazione Base Image ad Alpine Linux Multi-Stage (`python:3.12-alpine`):**
  - Adozione dell'architettura **Multi-Stage Build** nel `Dockerfile`:
    - Stadio `builder`: isolamento dei tool di compilazione (`gcc`, `musl-dev`, `python3-dev`, `libffi-dev`) e installazione delle dipendenze in un ambiente virtuale `/opt/venv`.
    - Stadio `runner`: runtime finale pulitissima con solo runtime essenziali (`curl`, `tzdata`, `ca-certificates`, `libjpeg-turbo`, `zlib`), escludendo header, compilatori e package manager non necessari.
  - **Riduzione drastica della dimensione:** abbattimento del peso dell'immagine da ~200MB a ~65MB (-68% di spazio su disco, download/pull immediati su Synology DSM, TrueNAS, Raspberry Pi).
  - **Bonifica CVE Docker Scout:** eliminazione delle 85 vulnerabilità della base Debian (2 Critical, 17 High, 10 Medium, 56 Low), portando il target dello scanner a 0 Critical e 0 High.
- [x] **Esecuzione Container con Utente Non-Root (Principle of Least Privilege):**
  - Creazione e utilizzo di un utente non privilegiato di sistema (`appuser:appgroup` con UID/GID 10001) nel `Dockerfile`.
  - Configurazione dei permessi e della proprietà dei volumi persistenti (`/app/data`) a `appuser:appgroup` per prevenire privilege escalation verso l'host o il NAS.
  - Aggiunta della direttiva `HEALTHCHECK` nativa per Docker Compose e Container Manager.
- [x] **Audit di Sicurezza Dipendenze Python (`pip-audit`):**
  - Analisi delle dipendenze con `pip-audit`: confermato esito a zero vulnerabilità note nel codice e nelle librerie applicative.
- [x] **Integrazione Security Scanner Automatico nella CI/CD (`docker-publish.yml`):**
  - Aggiunto step automatizzato con **Aqua Security Trivy Action** nel workflow GitHub Actions per verificare le vulnerabilità su OS e librerie ad ogni pubblicazione multi-arch.

#### 4. 🔐 Gestione Sessioni Locali: Opzione "Ricordami" & Chiusura Sessione al Riavvio Browser
- [x] **Checkbox "Ricordami / Remember Me" nel Modale di Login Locale:**
  - Aggiunta di un'opzione checkbox *"Resta connesso / Ricordami"* nel form di login (`#localLoginModal`) e nel wizard di setup iniziale amministratore (`#adminSetupModal`).
- [x] **Modalità Predefinita a Sessione Volatile (Session-Only by Default):**
  - **Comportamento predefinito (senza "Ricordami"):**
    - Il session token viene salvato unicamente in `sessionStorage` (anziché `localStorage`) e il cookie HTTP `session_token` viene configurato come **session cookie** (privo di `max_age` o `expires`), venendo distrutto dal browser alla chiusura della finestra/scheda.
    - Ad ogni riapertura dell'applicazione o nuovo avvio del browser, l'utente deve inserire obbligatoriamente le proprie credenziali per accedere.
  - **Comportamento con "Ricordami" abilitato:**
    - Persistenza estesa nel `localStorage` del browser e cookie con durata definita (7 giorni, `Max-Age=604800`).
- [x] **Gatekeeping Immediato all'Avvio (Strict Login Prompt):**
  - All'apertura della pagina, se l'utente non possiede una sessione valida attiva per la scheda corrente, presentazione automatica del modale di login per autenticarsi prima di sbloccare la consultazione dei nodi e dei dispositivi della dashboard (o del setup wizard amministratore al primo avvio).

#### 5. 🗄️ Homelab Deployments: Template Ufficiale Synology DSM 7.2+ Container Manager (PR #66 & PR #68)
- [x] **Template Ufficiale `deploy/synology/docker-compose.yml`:**
  - File Docker Compose *ready-to-paste* per la funzione "Progetti" di Synology Container Manager.
  - Mappatura persistente `/volume1/docker/eero-dashboard/data:/app/data` compatibile con Synology Hyper Backup.
  - Integrazione completa delle variabili d'ambiente (incluse quelle di v1.6.0: DNS fallback, MQTT, Discord, Pushover).
  - Direttiva `pull_policy: always`, `stop_grace_period: 30s` e `mem_limit: 512m` (PR #68).
  - Healthcheck Docker e raccomandazioni di sicurezza.
- [x] **Guida Passo-Passo DSM 7.2+ & Aggiornamenti Automatici (`deploy/synology/README.md`):**
  - Istruzioni dedicate per File Station, restrizioni di naming (solo minuscole per Container Manager), e porte alternative (8085).
  - Script pronto per il **Task Scheduler di DSM** (avvio e cron giornaliero) per aggiornare automaticamente la dashboard (`pull && up -d && prune`) in totale sicurezza senza montare `docker.sock` su NAS (PR #68).
- [x] **Documentazione [README.md](file:///c:/Users/flamm/Documents/Progetti/03.Prj_Dashboard_EERO/Programma/README.md) & Crediti Community:**
  - Sezione dedicata e link in italiano e inglese nella documentazione generale e citazione di Todd Dube nei riconoscimenti della community.

#### 6. 🔒 Security Hardening DNS & i18n Fixes (GHSA-4qpq-c8xj-jr4r, GHSA-h2mh-hfmh-rgg9 & PR #67)
- [x] **Protezione Endpoint Multi-DNS & Neutralizzazione Esfiltrazione Credenziali (GHSA-4qpq-c8xj-jr4r - @carbones73):**
  - Dipendenze `require_permission` su endpoint DNS/AdGuard e isolamento del riutilizzo credenziali con `_same_registered_instance()`.
  - Mascheramento token e password in `GET /api/automations/dns` (`has_password`, `has_token`).
- [x] **Verifica Certificati TLS Server DNS HTTPS & Opt-out Self-Signed (GHSA-h2mh-hfmh-rgg9 - @carbones73):**
  - Connessioni HTTPS verso AdGuard/Pi-hole/Technitium verificate di default (`verify=True`).
  - Flag per-istanza `insecure_tls` con checkbox e avviso nella UI, preservando retrocompatibilità per istanze preesistenti.
  - 75 test di regressione/sicurezza offline aggiunti alla suite (totale 1.207 test al 100%).
- [x] **Localizzazione Filtri Bandwidth Hogs & Ripristino Categorie Alpine.js (PR #67 - @todddube):**
  - Stringhe tradotte in `it.json`/`en.json`, getter `availableCategories` ripristinato e formattazione bilingue.

#### 7. ⚡ Ottimizzazioni Database & Retention Engine (Issue #73 & #74)
- [x] **Compattazione e Tiering Selettivo Incrementale (Issue #73 - @mrtekkid):**
  - Rielaborazione intelligente circoscritta alle sole ore e giorni non ancora aggregati, evitando di ricalcolare l'intera cronologia passata ad ogni ciclo e abbattendo il tempo di CPU da oltre 20 minuti a frazioni di secondo.
  - Aggiunto parametro `force=True` per compattazione manuale on-demand.
- [x] **Indici di Espressione su Timestamp e Sanificazione Bitrate (Issue #73):**
  - Nuovi indici SQLite ad albero B su espressione `replace(replace(timestamp, 'T', ' '), 'Z', '')` per azzerare i tempi di scansione su `device_usage_history` e `device_signal_history`.
  - Risoluzione del crash su stringhe bitrate come `'72.0 MBit/s'` tramite l'helper `parse_bitrate_float()` con supporto esteso a float, int, `Mbps`, `Gbps`, `kbps`.
- [x] **Hardening WAL, Controllo Integrità & Backup Atomico a Caldo (Issue #74 - @WillFulmer):**
  - Configurazione `PRAGMA wal_autocheckpoint = 1000` e checkpoint WAL passivo ad ogni ciclo di manutenzione per prevenire la crescita esponenziale del file `-wal`.
  - Endpoint `GET /api/system/database/integrity` con `PRAGMA quick_check` / `integrity_check`.
  - Endpoint `POST /api/system/database/backup` basato su `VACUUM INTO` per generare copie coerenti, deframmentate e verificate a caldo senza rischio di corruzione.

#### 8. 📬 Scheduler Daily Digest & Idempotenza ai Riavvii Container (Issue #70 - @stevehoek / @todddube)
- [x] **Guardia di Persistenza su SQLite per Daily Digest (`app_settings`):**
  - Risolto il problema per cui i riavvii del container eero dashboard nella finestra oraria prestabilita re-inviavano ripetutamente il digest giornaliero su Telegram/Discord/Webhook/Pushover (un utente ha riscontrato fino a 13 invii in un'ora).
  - La data dell'ultimo invio (`last_daily_digest_date`) viene ora memorizzata in modo permanente su SQLite e verificata prima di ogni dispatch, garantendo un solo invio al giorno indipendentemente da quanti riavvii subisca il container.
- [x] **Configurazione Orario Flessibile & Timezone (`DAILY_DIGEST_HOUR` e `TZ`):**
  - Aggiunti parametri `daily_digest_hour` (default `21`) e `tz` nei `Settings` dell'applicazione, collegati alle variabili d'ambiente documentate `DAILY_DIGEST_HOUR` e `TZ`.
  - Risoluzione intelligente del fuso orario tramite `_get_local_now()` con supporto `zoneinfo` nativo, Linux `/usr/share/zoneinfo` e fallback sicuro a timezone di sistema o UTC.
- [x] **Esposizione API & Controlli UI per l'Orario del Digest:**
  - Endpoint `GET /api/automations/digest` e `POST /api/automations/digest` estesi con supporto al campo `hour` (0-23 con validazione Pydantic) e `last_sent_date`.
  - Nuova interfaccia nella card Daily Digest con selettore orario a tendina (00:00 - 23:00), badge orario dinamico e indicatore visuale con data dell'ultimo invio riuscito.
#### 9. 🛡️ Prioritizzazione IPv4 LAN, Pruning Record Obsoleti Pi-hole v6 ed Esclusione Dispositivi (Issue #72 - @onefish2)
- [x] **Prioritizzazione IPv4 Subnet LAN per Host Multi-Indirizzo:**
  - Risolto il problema per cui host Linux con runtime container (Docker/Podman) e interfacce bridge virtuali (`172.17.x.x`, `172.24.x.x`, `10.88.x.x`) venivano associati erroneamente a IP non instradabili sulla LAN eero.
  - Introdotto algoritmo a 5 livelli di priorità in `_sort_ipv4_candidates`: preferenza assoluta all'indirizzo appartenente alla subnet LAN fisica eero (desunta da gateway e netmask) e a IP privati non terminanti in `.1`, deprioritizzando sistematicamente i bridge virtuali container.
  - Precedenza per prenotazioni DHCP o IP statici esplicitamente configurati e popolamento coerente della lista ordinata `ipv4_candidates`.
- [x] **Pruning Intelligente Record Obsoleti Pi-hole v6 (REST API PATCH & DELETE):**
  - Risolto l'accumulo indefinito di vecchi lease DHCP e IP obsoleti su Pi-hole v6 quando gli host cambiano indirizzo: se `prune_stale_ips` è abilitato (default `True`), la sincronizzazione atomica via PATCH `/api/config` rimuove automaticamente i vecchi record appartenenti ai dispositivi gestiti dalla dashboard.
  - **Preservazione assoluta dei record unmanaged:** I record DNS personalizzati aggiunti manualmente dall'utente in Pi-hole (es. stampanti di rete, domini interni personalizzati) vengono preservati intatti e mai cancellati.
  - Supporto per fallback PUT/DELETE su Pi-hole v6 e rimozione di lease obsoleti su Pi-hole v5 legacy (`customdns&action=delete`).
- [x] **Toggle "Escludi da sincronizzazione DNS" per Singolo Dispositivo:**
  - Aggiunta colonna persistente `dns_sync_excluded` nella tabella SQLite `device_metadata` con migrazione automatica schema.
  - Supporto completo nei modelli Pydantic `DeviceMetadataRequest` e negli endpoint API `/api/devices/{mac}/metadata`.
  - Checkbox dedicata con switch rapido nel modale dettaglio dispositivo (`#deviceDetailModal`) in `index.html` e `app.js` con traduzioni complete in italiano e inglese.
  - Esclusione trasparente dei dispositivi contrassegnati dai payload di sincronizzazione `_prepare_clients_payload`, `/api/devices/export/hosts` e `/api/devices/export/adguard`.
  - 22 nuovi test di regressione in Modulo 9 (totale suite a 1.426/1.426 superati al 100%).

#### 10. 🌐 Rilevamento Reti Robusto, Fallback EERO_NETWORK_ID e Guida Zero-Reti (Issue #69 - @tekzer0)
- [x] **Parsing Flessibile & Universale dei Payload eero API:**
  - Parsing esteso per risposte singolari o non convenzionali (`networks`, `network`, `shared_networks`, `guest_networks`, `admin_networks`), array nativi e dizionari indicizzati per ID rete.
  - Gestione sicura del fallback `/2.2/networks` per array raw o dict senza generare `AttributeError`.
- [x] **Fallback Diretto su Configurazione d'Ambiente (`EERO_NETWORK_ID`):**
  - Integrazione automatica di `settings.eero_network_id` in `available_networks` e `current_network_id` qualora l'account non restituisca alcuna rete dall'endpoint, sbloccando gli account con permessi delegati o limitati.
- [x] **Prevenzione Fallback Demo su Sessioni Reali:**
  - Salvaguardia dell'integrità del database e della sincronizzazione DNS: una sessione live con 0 reti scoperte non carica mai dispositivi di test demo fittizi.
- [x] **Banner Guida "Nessuna Rete Rilevata" & Inizializzazione Difensiva Alpine:**
  - Banner responsive con localizzazione bilingue IT/EN (`resilience.no_networks_title`, `resilience.no_networks_desc`) e azioni rapide "Riprova Sincronizzazione" e "Cambia Account".
  - Risoluzione dell'errore Alpine `availableCategories is not defined` con array di categorie predefinite difensive quando l'inventario dispositivi è inizialmente vuoto.
  - Aggiornamento della cache del Service Worker PWA (`eero-dashboard-v1.6.1`) per invalidare immediatamente vecchie copie di `app.js`.
  - 22 nuovi test di regressione in Modulo 10 (totale suite a 1.448/1.448 superati al 100%).

#### 11. ⚡ Risoluzione Bug Bufferbloat WAN & Localizzazione Abbreviazioni Durata (Issue #71 - @XprofQ / @todddube)
- [x] **Riconoscimento Diretto Metriche Bufferbloat nel Client Frontend (`app.js`):**
  - Risolto il bug per cui il badge Bufferbloat nella pagina Speed Test restituiva sistematicamente `"n/a Non Disponibile"`, anche quando il grado e il delta di latenza erano memorizzati correttamente nel database SQLite e registrati nella Live Console.
  - `getBufferbloatGrade()` in `app.js` riconosce ora prioritariamente il grado persistito `st.bufferbloat_grade` (o `st.grade`), la latenza sotto carico `st.ping_under_load` e il delta `st.bufferbloat_delta_ms`.
  - Algoritmo di fallback da delta/latenza sotto carico allineato con precisione alla funzione standard `compute_bufferbloat()`.
- [x] **Localizzazione Completa e Bilingue dei Giudizi Bufferbloat (IT/EN):**
  - Eliminate le etichette testuali hardcoded in italiano (`Eccellente`, `Ottimo`, `Non Disponibile`) dal calcolatore client.
  - Aggiunte chiavi dedicate nel blocco `bufferbloat` di `it.json` ed `en.json` (`label_a_plus` .. `label_f`, `not_available`).
  - Rendering coerente e localizzato in inglese (`Optimal`, `Very Good`, `Good`, `Fair`, `High Latency`, `Critical`, `Not Available`) o in italiano (`Ottimale`, `Molto Buono`, `Buono`, `Sufficiente`, `Latenza Elevata`, `Critico`, `Non Disponibile`) in base alla lingua dell'interfaccia.
- [x] **Caricamento Istantaneo Dati Speed Test in `refreshAllData()`:**
  - Integrata la chiamata asincrona `this.loadSpeedtestData()` in `refreshAllData()`, assicurando la disponibilità immediata del grafico, dello storico e del rating Bufferbloat fin dal primo caricamento della dashboard senza richiedere il click preventivo sulla scheda Speed Test.
- [x] **Arricchimento Dati Speed Test in Cache Poller (`poller.py`):**
  - Sincronizzazione automatica in `_poll_and_cache()`: qualora l'oggetto `speedtest` inviato dalle API eero cloud non contenga i parametri di Bufferbloat, la cache RAM `cached_network["speedtest"]` viene arricchita con `bufferbloat_grade`, `bufferbloat_delta_ms` e `ping_under_load` dall'ultimo record valido presente su SQLite.
- [x] **Localizzazione Abbreviazioni Durata nei Pulsanti Retention Policy:**
  - Sostituite le abbreviazioni hardcoded in italiano (`7gg`, `15gg`, `1m`) nei pulsanti di retention dei log in `index.html` con rendering dinamico `x-text="currentLanguage === 'it' ? ... : ..."`: `7d`, `15d`, `1mo` in inglese e `7gg`, `15gg`, `1m` in italiano.
  - Aggiornata la descrizione `retention_30d` in `en.json` in `"1 Month (1mo)"`.
- [x] **Suite di Test Automatizzata Modulo 11:**
  - 20 nuovi test di regressione in Modulo 11 (totale suite a 1.468/1.468 superati al 100%).

---

### 📦 Release v1.6.2 — i18n Parity, Pi-hole v6 RFC 1123, MQTT Fix, Firefox Fix, Webhooks & UI Polish

> **Obiettivo:** Completare la piena parità bilingue dei cataloghi, sanificare gli hostname per Pi-hole v6, garantire la compatibilità con browser non-Chromium (Firefox), ripristinare le notifiche webhook real-time verso Home Assistant e rifinire l'esperienza utente su 11 aspetti segnalati dalla community.

#### 1. 🌐 Parità Completa Traduzioni Frontend & Backend (PR #79 - @todddube)
- [x] **100% Parità Cataloghi Linguistici:** 457 chiavi backend e 1051 chiavi frontend sincronizzate senza discrepanze tra `en.json` e `it.json`.
- [x] **Script di Verifica Continua:** Controllo automatico di parità integrato nella pipeline.

#### 2. 🛡️ Sanificazione Hostname RFC 1123 per Pi-hole v6 & Rimozione 404 (Issue #83 - @richlilly2004)
- [x] **Sanificazione RFC 1123 (`_sanitize_dns_hostname`):** Conversione di parentesi e simboli speciali in trattini `-`, eliminando il blocco HTTP 400 del payload atomico `PATCH /api/config`.
- [x] **Rimozione Chiamata Ridondante `/port_forwards`:** Eliminazione dello spam continuo di errori 404 nei log di polling.

#### 3. ⚙️ Persistenza Configurazione MQTT (Issue #81 - @jpatchMC)
- [x] **Schema REST Duale:** Esposizione simultanea di `config` e parametri root in `/api/automations/mqtt/config`.
- [x] **Supporto Bi-direzionale Alias:** Riconoscimento trasparente di `discovery_prefix` e `homeassistant_prefix`.
- [x] **Destrutturazione Difensiva:** Caricamento e persistenza sicura delle credenziali broker in `app.js`.

#### 4. 🦊 Correzione Rendering Tabella su Firefox (Issue #80 - @jpatchMC)
- [x] **Eliminazione `<colgroup>` Dinamico:** Rimosse le direttive `<col x-show>` da `index.html`, affidando il layout alle celle native `th`/`td` per prevenire sfarfallii e collassi su motore Gecko.

#### 5. 🔔 Notifiche Webhook Real-Time & Isolamento Canali (Issue #85 - @Hatton920)
- [x] **Serializzatore Ricorsivo `_json_safe()`:** Conversione sicura di tipi complessi prima dell'invio HTTP, ripristinando gli allarmi di nodo offline e nuovi apparati su Home Assistant.
- [x] **Isolamento Canali Notifica:** Blocchi `try/except` indipendenti per Webhook, Discord, Telegram e Pushover.
- [x] **Pre-caricamento MAC all'Avvio:** Popolamento di `_known_macs` da SQLite per azzerare falsi allarmi al reboot.

#### 6. 🎨 11 Rifiniture UI/UX, Localizzazione & Nomi Troncati (Issue #84 - @XprofQ)
- [x] Setup modal bilingue, icone Fluent dinamiche di categoria, spinner log localizzato, Throughput WAN senza wrapping di "Mbps", note di rilascio GitHub originali, badge `(Estimated)` / `(Stimata)`, filtri Top Bandwidth Hogs estesi a 30 con logica cablati corretta, range Wi-Fi formattati, colonna `.device-col-name` allargata a `16.5rem` con 2-line clamp e tooltip `:title`.

#### 7. 🧹 Refactoring Architetturale i18n & Isolamento Test Suite (Issue #82 - @todddube)
- [x] **Rimozione Dead Code:** Eliminata `translatePillarSummaryEn` e i selettori regex legacy in `app.js`.
- [x] **Penalità Salute Dinamiche:** Aggiunto `affected_items_i18n` e `suggested_eero_name_i18n` per rendering nella lingua del visualizzatore.
- [x] **Isolamento Sicuro Test:** Fallback automatico a cartella temporanea (`tempfile.mkdtemp()`) in `run_pre_release_tests.py`.

#### 8. 🛡️ Vulnerability Assessment & Security Hardening
- [x] **Protezione Access Control (RBAC):** Protezione delle route operative sensibili `/api/system/update/trigger`, `/api/automations/digest`, `/api/automations/notifications/test`, `/api/automations/alerts/read`, `/api/network/leds` e `/api/system/eero-news/refresh`.
- [x] **Sliding Window Rate Limiter:** Modulo in-memory anti brute-force per login locale e cloud (5 tentativi/min con blocco temporaneo di 5 minuti, HTTP 429 e header `Retry-After`).
- [x] **Mitigazione SSRF su DNS Manager:** Blocco verso range cloud metadata (`169.254.0.0/16`, `fe80::/10`) e host riservati (`is_safe_dns_url`).
- [x] **Sanitizzazione XSS Client-Side:** Blocco di schemi `javascript:` nei link markdown (`renderSimpleMarkdown`) ed escape HTML della narrativa dell'AI Summary in `index.html`.
- [x] **Security Headers & Cookie Dinamico:** Iniezione automatica degli header difensivi OWASP (`X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`) e rilevamento dinamico del flag `Secure` su HTTPS.

#### 9. 🚀 Sistema di Proposta Aggiornamento con Changelog Ridotto & Decisione Utente
- [x] **Estrazione Changelog Ridotto (`extract_condensed_changelog`):** Sintesi automatica delle note di rilascio locali o remote in 4–8 punti salienti puliti ed esaustivi, rimozione di tag Issue/PR e markdown rumoroso.
- [x] **Endpoint Dedicato (`GET /api/system/update/changelog`):** Endpoint pubblico per l'interrogazione mirata di changelog ridotto e note complete per qualsiasi versione.
- [x] **Banner Reattivo di Proposta & Decisione Utente:** Banner Fluent in rilievo con badge di transizione versione (`v1.6.2 → vX.Y.Z`), sintesi delle novità e 3 azioni: "Procedi con l'aggiornamento" (1-click trigger / copia CLI), "Note Complete & Dettagli" e "Ricordamelo più tardi" (deferral in `sessionStorage`).
- [x] **Integrazione Modale e Impostazioni:** Changelog ridotto con toggle fluido per espandere/comprimere le note dettagliate in `#updateModal` e nella scheda Aggiornamenti.
- [x] **Estensione Suite di Test Pre-Rilascio (Modulo 37):** 41 nuove asserzioni per la validazione di regex, endpoint API, parità chiavi i18n e binding Alpine.js (1536 test totali superati al 100%).

#### 10. 🔒 Logging Dettagliato Errori Certificato TLS nel DNS Manager (Issue #89 - @todddube)
- [x] **Ispezione Esplicita `SSLCertVerificationError`:** Intercettazione specifica dell'errore di verifica certificato SSL/TLS (`CERTIFICATE_VERIFY_FAILED`, host mismatch, self-signed privo di CA locale) nei metodi di test e sincronizzazione di AdGuard Home, Pi-hole e Technitium DNS.
- [x] **Log di Sistema Chiari & Azionabili:** Emissione di warning strutturato con URL, motore e messaggio d'errore nativo, guidando l'utente alla risoluzione (import CA o toggle "Verifica SSL" disabilitato).

#### 11. 🕒 Fuso Orario Locale del Browser nei Log di Sistema (Issue #91 - @Hatton920)
- [x] **Rendering Reattivo Locale Browser:** I timestamp ISO dei log di sistema (`l.timestamp`) vengono formattati nel fuso orario locale del browser dell'utente rispettando la locale selezionata (`en-US` / `it-IT`).
- [x] **Toggle Rapido UTC / Orario Locale:** Pulsante Fluent compatto nell'header del log viewer (`app.js`, `index.html`) con tooltip esplicativo per alternare istantaneamente tra orario locale del client e UTC assoluto, preservando la preferenza in `localStorage`.

#### 12. 🧹 Gestione & Pulizia Retention Indirizzi IPv6 ULA (Issue #88 - @EnricoFlammini)
- [x] **Retention Periodica a 7 Giorni:** Ridotta la finestra temporale di conservazione per gli IP scoperti via NDP / AdGuard in `cleanup_stale_discovered_ips()` da 30 a 7 giorni, prevenendo l'accumulo infinito di prefissi privacy effimeri.
- [x] **Cap a 5 Indirizzi Più Recenti per Dispositivo:** Limitazione a un massimo di 5 record ULA più recenti per singolo MAC sia in fase di caricamento in memoria (`poller.py`) che nell'arricchimento visuale (`enrichment_service.py`).
- [x] **Pulsante & Endpoint di Pulizia Manuale:** Nuovo endpoint protetto `POST /api/devices/{mac}/clear-ula` (`action_edit_devices`) e pulsante *"Pulisci ULA"* con conferma e toast di esito all'interno della modale dettaglio dispositivo (`#deviceModal`).

#### 13. 🏠 Home Assistant MQTT Device Tracker Presenza & Deduplicazione Discovery (Issue #92 - @jpatchMC)
- [x] **Stato Presenza Dispositivi Sconnessi (`not_home`):** Pubblicazione automatica dello stato `not_home` sul topic `state_topic` per i client passati offline o non più connessi alla mesh, garantendo il corretto funzionamento delle automazioni di presenza in Home Assistant.
- [x] **Rimozione Hard Limit 50 Dispositivi & Pacing Asincrono:** Esteso il limite di apparati tracciati a 250 con pacing non bloccante (`asyncio.sleep(0.005)` ogni 10 dispositivi) per scongiurare picchi di carico e congestione del broker MQTT.
- [x] **Deduplicazione Config Topic Retained:** Pubblicazione del topic MQTT Discovery (`homeassistant/device_tracker/.../config`) con flag `retain=True` eseguita esclusivamente alla prima rilevazione o al riavvio del worker, evitando riscritture inutili e spam ad ogni intervallo di telemetria.

#### 14. 🌐 Layout Tabella Dispositivi, Manuale Markdown per Lingua & Parità Traduzioni (PR #94, PR #95 & PR #97 - @todddube)
- [x] **Frequenza e Canale Wi-Fi Sovrapposti:** Layout compatto con frequenza Wi-Fi (2.4 GHz, 5 GHz, 6 GHz) posizionata direttamente sopra il canale per ottimizzare lo spazio orizzontale su schermi medi.
- [x] **Auto-Fit Colonne Nome & Profilo (`fitDeviceNameColumn`):** Dimensionamento dinamico delle colonne `Device / Host` e `Profile / User` con compressione progressiva (fino all'85%) delle colonne flessibili e ripristino dei default URL `/devices`.
- [x] **Manuale In-App & Changelog su File Markdown per Lingua:** Estrazione dei 16 capitoli del manuale e del sommario changelog in `app/i18n_locales/<lang>/manual/*.md` e completamento al 100% della revisione terminologica EN/IT (603 chiavi backend, 1368 chiavi frontend).

---

### 📦 Release v1.7.0 — Amazon OAuth (#93), Echo "eero Built-in" Nodes (#96), Bridge Gateway Fix (#105), Pi-hole & DNS Enhancements (#98, #99), MQTT & Pushover/Discord UI (#100, #101, #103, #104), AI Band Steering Check (#102), IPv6 Firewall & Ntfy (#90), Follow System Theme (#86), AI Chatbot & European i18n

> **Obiettivo:** Estendere la suite colmando il divario funzionale con l'app mobile ufficiale eero e risolvendo tutte le segnalazioni architetturali della community: abilitare il login nativo con account Amazon (OAuth2/PKCE - Issue #93), rilevare ed esporre nella topologia mesh gli speaker Amazon Echo "eero Built-in" (Issue #96), correggere l'elezione del Gateway Primario in Bridge Mode tramite `is_primary_node` e neighbor LLDP (Issue #105), eliminare i record Pi-hole duplicati al cambio IP e supportare DNS locali/FQDN (Issues #98, #99), esporre nella UI i canali Pushover e Discord (Issue #100), perfezionare l'integrazione MQTT Home Assistant (`Mbit/s`, `last_seen_connected`, aggiornamento dinamico nomi discovery - Issues #101, #103, #104), rendere consapevole di `band_steering` il motore AI Diagnostics (Issue #102), integrare regole firewall IPv6 e ntfy (Issue #90), tema OS automatico a 3 stati (Issue #86), assistente AI streaming, placement test ed espansione a 7 nuove lingue europee (FR, ES, DE, NL, PT, PL, EL).
#### 1. 🔑 Autenticazione Nativa Amazon (OAuth2 + PKCE) (Issue #93 - @davidpshaw)
- [x] **Supporto Flusso OpenID / OAuth2 con PKCE (RFC 7636):**
  - Integrazione dell'endpoint token Amazon (`https://api.amazon.com/auth/token`) e generazione client-side di `code_verifier` crittografico e `code_challenge` S256.
  - Client ID e device profile conformi all'identità mobile eero (`amzn_eero_mobile_android_us` / `device:client_id`).
  - Risoluzione dei blocchi 401 Unauthorized / `error.login.unknown` che colpiscono gli utenti con account migrati su login Amazon (Issue #93).
- [x] **Interfaccia Web per Amazon Sign-In:**
  - Pulsante dedicato *"Accedi con Amazon"* nella pagina di login.
  - Flusso redirect/popup gestito dal backend FastAPI (`/api/auth/amazon/login-url`, `/api/auth/amazon/exchange`) per catturare l'authorization code ed effettuare l'exchange sicuro con il cookie/token di sessione eero senza esporre credenziali Amazon all'utente.
  - Supporto per fallback seamless tra login SMS/Email e login Amazon.
  - Persistenza garantita del cookie/token sul volume `/app/data` per prevenire de-autenticazioni cicliche al riavvio del container.

#### 2. 🤖 Assistente AI eero Streaming (Troubleshooting & Chatbot)
- [x] **Client Streaming eero Cloud (`JsonObjectStream`):**
  - Integrazione delle API cloud di conversazione eero per il supporto di rete (`/2.2/conversations` / `/api/network/assistant`).
  - Parser streaming in grado di elaborare chunk JSON/SSE concatenati in tempo reale (gestione profondità e buffer senza blocchi).
- [x] **Interfaccia Chat Interattiva nella Dashboard:**
  - Nuovo pannello "eero AI Assistant" con supporto streaming reattivo (SSE - Server-Sent Events via FastAPI in Alpine.js).
  - Diagnostica interattiva dei problemi di rete guidata dal modello di troubleshooting eero con cronologia della sessione e messaggi suggeriti.

#### 3. 📶 Placement Test dei Nodi Mesh & 🛡️ Guardian VPN Entitlements
- [x] **Mesh Node Placement Diagnostics:**
  - Endpoint `POST /api/network/placement-test` per avviare il test di posizionamento cloud ufficiale eero tra i satelliti mesh (`run_placement_test`).
  - Visualizzazione visiva dei rating di segnale (ottimale, accettabile, scarso) con consigli dinamici per il riposizionamento dei nodi fisici.
- [x] **Monitoraggio Stato & Slot Guardian VPN (eero Plus):**
  - Verifica della disponibilità e titolarità del servizio VPN Guardian (`/api/network/guardian-vpn`).
  - Visualizzazione e controllo dello stato del servizio VPN Guardian direttamente dalla dashboard.

#### 4. 📱 Flussi di Configurazione & Onboarding Mobile 1:1
- [x] **Aggiunta o Sostituzione Nodo Mesh via Seriale:**
  - Pannello dedicato (`/api/network/eeros/register`) per associare un nuovo eero alla rete esistente tramite codice seriale fisico senza dover ricorrere all'app mobile.

#### 5. 🌍 Espansione Multilingua Europea (7 Nuove Lingue - i18n Estesa)
- [x] **Integrazione Nuove Lingue nei Cataloghi Frontend & Backend:**
  - 🇫🇷 Francese (`fr` / `fr.json`)
  - 🇪🇸 Spagnolo (`es` / `es.json`)
  - 🇩🇪 Tedesco (`de` / `de.json`)
  - 🇳🇱 Olandese (`nl` / `nl.json`)
  - 🇵🇹 Portoghese (`pt` / `pt.json`)
  - 🇵🇱 Polacco (`pl` / `pl.json` — supporto completo ai caratteri diacritici dell'Europa dell'Est)
  - 🇬🇷 Greco (`el` / `el.json` — supporto all'alfabeto ellenico nativo)
- [x] **Estensione Selettore Lingua & Fallback Intelligente:**
  - Aggiornamento della lingua di sistema in `app/i18n.py`, `app/config.py` e nel selettore a tendina UI in `index.html`.
  - Fallback automatico a `en` qualora una chiave regionale non sia definita.
- [x] **Parità Traduzioni 100% Automatizzata:**
  - Estensione dello script di pre-release test `scripts/run_pre_release_tests.py` per validare la presenza e corrispondenza del 100% delle chiavi (611 backend, 1462 frontend) su tutti i 9 cataloghi linguistici.

#### 6. 🎨 Segui Tema di Sistema OS (Light/Dark Auto Mode - Issue #86 - @Hatton920)
- [x] **Selettore a 3 Stati Completo nella UI:**
  - Introduzione del terzo pulsante *"💻 Sistema / Auto"* (oltre a *"Chiaro"* e *"Scuro"*) nel selettore temi della sidebar espansa e nel drawer compatto mobile/bottom bar.
  - Supporto al toggle a tre stati a rotazione (`Light → Dark → System → Light`) sul pulsante iconico della sidebar collassata.
- [x] **Reattività Dinamica al Tema del Sistema Operativo:**
  - Sincronizzazione in tempo reale con i cambiamenti del tema dell'OS tramite listener `matchMedia('(prefers-color-scheme: dark)')` quando impostato su `system`.
  - Adattamento automatico dei grafici Chart.js e del contrasto del codice QR ospiti al cambio di preferenza di sistema.

#### 7. 💎 Usabilità & Ricerca Rapida Universale (`Ctrl + K`)
- [x] **Ricerca Universale (`Ctrl + K`):**
  - Scorciatoia da tastiera globale `Ctrl + K` (o `Cmd + K`) per focalizzare istantaneamente la ricerca rapida di dispositivi, hostname, IP o MAC da qualsiasi vista della dashboard.

#### 8. 🛡️ Mobile Parity: Regole Firewall IPv6 & Dispatcher Notifiche Ntfy (Issue #90 - @le0-o0o)
- [x] **Gestione Regole Firewall IPv6 per Singolo Apparato / Prefisso:**
  - Esposizione endpoint REST dedicati (`GET/POST/DELETE /api/network/ipv6-firewall`) per consultare, aggiungere e rimuovere regole firewall IPv6 tramite API eero cloud (`/2.2/networks/{id}/firewall_rules` / `/ipv6/firewall_rules`), colmando la feature parity con l'app mobile eero.
  - Interfaccia visuale dedicata nella scheda Impostazioni di Rete per abilitare porte e protocolli (TCP/UDP) verso i client IPv6.
- [x] **Canale Notifiche Push Nativo Ntfy:**
  - Integrazione del protocollo ntfy (endpoint server self-hosted o topic protetto su `ntfy.sh`) all'interno di `notifications.py`.
  - Supporto ad alert istantanei e Daily Digest con priorità configurabile, titolo e autenticazione Bearer Token.


#### 9. 🔊 Supporto Nodi Mesh Extender "eero Built-in" (Amazon Echo / Echo Dot / Echo Spot - Issue #96 - @markharrison)
- [x] **Rilevamento Automatico Nodi Extender "eero Built-in" (`proxied_nodes` & Inferenza da Sorgente Client):**
  - Intercettazione dei dispositivi Amazon Echo configurati con funzionalità **eero Built-in** (che estendono la copertura Wi-Fi a 5 GHz fino a 100 Mbps ma non compaiono nell'endpoint standard `/2.2/networks/{id}/eeros` dedicato ai soli router fisici eero).
  - Riconoscimento combinato tramite il blocco API `proxied_nodes` (quando esposto dal cloud eero) e tramite correlazione automatica dei client in `/devices` il cui campo `source.location` / `connected_eero_name` (es. `Bedroom Echo Spot`) o `is_proxied_node` fa riferimento a un dispositivo Amazon Echo presente nella LAN.
  - **Persistenza & Rilevamento Echo su LAN (`_known_echo_specs`):** Mantenimento dello stato dei nodi Echo extender attraverso i cicli di polling anche quando i client mobili si disconnettono o effettuano roaming su altri nodi, evitando che l'extender scompaia dalla dashboard o figuri erroneamente offline. Riconoscimento automatico di tutti gli speaker Echo attivi in rete LAN e allineamento dello stato di presenza su Home Assistant MQTT a `'home'`.
- [x] **Visualizzazione nella Sezione "Mesh Topology & eero Nodes":**
  - Inclusione dei nodi Amazon Echo "eero Built-in" nella griglia della topologia mesh della Dashboard accanto ai nodi fisici eero, con badge distintivo **`eero Built-in`**, indirizzo IP locale, banda di estensione Wi-Fi, stato Online/Offline e conteggio in tempo reale dei client agganciati (`connected_clients_count`).
  - Gestione intelligente delle azioni non supportate: nascondimento del pulsante *"Restart Node"* per i nodi virtuali/proxied Echo privi di endpoint hardware `/eeros/{id}/reboot`.
- [x] **Integrazione nei Filtri Nodi e Statistiche di Carico:**
  - Allineamento automatico dei selettori di filtro per nodo nella vista Dispositivi e dei grafici di distribuzione carico nodi in Statistiche/Analytics affinché includano anche gli extender Amazon Echo attivi.

#### 10. 🌉 Elezione Corretta Primary Gateway in Bridge Mode (`is_primary_node` & LLDP - Issues #105, #129 - @ncolon, @tef67)
- [x] **Riconoscimento Flag Nativo `is_primary_node` in `get_eeros()`:**
  - In modalità Bridge (`gateway: false` su tutti i nodi e `gateway_ip: null`), consultazione prioritaria del flag booleano `"is_primary_node": True` (e variante `isPrimaryNode`) esposto dal cloud eero esclusivamente sul nodo radice collegato al router ISP a monte, risolvendo le anomalie di elezione in configurazioni a nodi multipli tutti cablati (#129).
- [x] **Ispezione Neighbor LLDP sulla Porta WAN (`lldpInfo`):**
  - Prima del fallback generico su `isWanPort && hasCarrier` (che in Bridge Mode è attivo su tutti i nodi cablati e premiava erroneamente il primo nodo in ordine alfabetico), verifica che tra i neighbor LLDP della porta WAN compaia un apparato non-eero (`systemName.lower() != "eero"`).

#### 11. 🛡️ Pi-hole & DNS Sync: Unicità Proprietario IP, Pruning Conflitti & Risoluzione FQDN Locali (Issues #98, #99 - @Hatton920, @jpatchMC)
- [x] **Unico Proprietario per Indirizzo IPv4 (`ip_owner` in `_prepare_clients_payload` - Issue #99):**
  - Quando un IP viene riassegnato via DHCP a un nuovo dispositivo mentre il vecchio client resta in cache come offline, assegnazione dell'IP unicamente al dispositivo attualmente **connesso** (o a quello con `last_active` più recente se entrambi offline), evitando l'emissione di record DNS multipli per lo stesso IP.
- [x] **Pruning Automatico Conflitti IP su Pi-hole v6 e AdGuard Home (Issue #99):**
  - Rimozione automatica dei record `dns.hosts` preesistenti il cui indirizzo IP è ora rivendicato da un diverso hostname attivo gestito dalla dashboard, garantendo reverse lookup PTR univoci e corretti nei log di Pi-hole.
- [x] **Supporto Risoluzione FQDN Locali, Custom/Split DNS & Preservazione Password DNS (Issue #98):**
  - Ordinamento IPv4-first (`AF_INET` prima di `AF_INET6`) in `_cached_getaddrinfo` per evitare `ConnectTimeout` nei container Docker IPv4-only quando l'FQDN locale espone record `AAAA`.
  - Supporto nativo **Custom & Split DNS** (`CUSTOM_DNS_SERVERS`, `CUSTOM_DNS_DOMAINS`) in `dns_cache.py` con query UDP dirette verso server DNS locali (BIND / AdGuard / Pi-hole) per domini specifici e fallback automatico al DNS di sistema.
  - Preservazione automatica della password/token salvati in SQLite quando l'utente modifica un'istanza DNS senza cambiare URL, e richiesta esplicita di reinserimento credenziali se l'URL viene modificato (`saved_url`).

#### 12. 🏠 Perfezionamenti Home Assistant MQTT: Unità `Mbit/s`, Telemetria Live Rapida, `last_seen_connected`, Aggiornamento Dinamico Nome & Purge Dispositivi Rimossi (Issues #101, #103, #104, #128 - @markharrison, @jpatchMC)
- [x] **Conformità Unità `data_rate` (`Mbit/s`) & Intervallo Telemetria Live Separato (Issue #104):**
  - Sostituzione di `"unit_of_measurement": "Mbps"` con lo standard ufficiale Home Assistant **`"Mbit/s"`** nei payload di discovery `wan_download` e `wan_upload`, eliminando l'errore di validazione `SensorDeviceClass.DATA_RATE` nei log di Home Assistant.
  - Introduzione di `MQTT_LIVE_INTERVAL` / `live_interval` (configurabile anche nella modale UI MQTT) e `publish_live_telemetry()` per pubblicare ad alta frequenza i soli sensori WAN live (`wan_download`, `wan_upload`, `clients_count`, `/live`) senza appesantire il broker con i `device_tracker`.
- [x] **Attributo `last_seen_connected` sui Device Tracker MQTT (Issue #101):**
  - Inclusione del campo `"last_seen_connected"` (valorizzato con il timestamp ISO `last_active` del dispositivo) nel payload JSON degli attributi pubblicato su `{base_topic}/device_tracker/{mac}/attributes`.
- [x] **Aggiornamento Automatico Discovery al Cambio Nome Dispositivo (Issue #103):**
  - Evoluzione di `_published_tracker_configs` da `Set[str]` a `Dict[str, str]` (`mac_clean -> d_name`) in `mqtt_client.py`: mantiene la deduplicazione nei cicli ordinari ma ripubblica istantaneamente il topic `config` se il dispositivo viene rinominato (evitando che i nuovi client restino bloccati sul nome OUI iniziale come `"Intel Corporate"`).
- [x] **Pulizia Automatica Dispositivi Dimenticati / Rimossi da eero ("gone-away" - Issue #128):**
  - Tracciamento dei cicli di assenza in `_stale_device_counter`: se un client precedentemente registrato su Home Assistant scompare permanentemente dalla rete eero per 2 cicli consecutivi, invio di un payload vuoto (`""`) con `retain=True` sul topic di discovery `config` conforme alla specifica MQTT Home Assistant per rimuovere pulitamente l'entità dal registro HA ed eliminare lo stato `"Unknown"`.

#### 13. 🔔 Interfaccia Completa per Notifiche Pushover & Discord nella Dashboard (Issue #100 - @rvs007)
- [x] **Pannelli UI per Pushover, Discord, Webhook e Ntfy nella Scheda Notifiche (`index.html` & `app.js`):**
  - Esposizione nella card *"Notifiche & Webhook"* dei campi di configurazione per Pushover (`pushover_alerts_enabled`, `User Key`, `API Token`), Discord (`discord_alerts_enabled`, `Discord Webhook URL`), Generic Webhook (`webhook_enabled`, `webhook_url`) e Ntfy (`ntfy_enabled`, `ntfy_url`, `ntfy_topic`, `ntfy_token`).
  - Allineamento del caricamento, salvataggio e pulsante *"Invia Notifica di Test"* con feedback dettagliato per tutti i canali attivi.

#### 14. 🤖 AI Network Diagnostics: Verifica Reale Stato Band Steering (Issue #102 - @Hatton920)
- [x] **Controllo Flag `band_steering` di Rete Prima della Raccomandazione:**
  - In `diagnostics_service.py`, ispezione dello stato effettivo di `band_steering` (da `network_details`) prima di generare la raccomandazione `enable_band_steering` in presenza di sticky clients.
  - Se il Band Steering / Client Steering risulta già attivo sulla rete eero, sostituzione del suggerimento con indicazioni mirate (`verify_client_roaming_or_node_placement`).

#### 15. 🗂️ Vista a Schede Dispositivi, Card Dashboard Cliccabili & Immagini Prodotti eero (PR #107 - @todddube)
- [x] **Vista Lista / Schede Dispositivi & Dettagli Modificabili:**
  - Toggle Elenco/Schede con animazioni live durante il traffico, cambio profilo inline (`action_edit_devices`), selettore categoria con icone e Auto-detect reset, aggiornamento immediato della cache RAM al salvataggio metadata e limite tracker MQTT alzato a 1000.
- [x] **Card Dashboard Cliccabili & Immagini Ufficiali Hardware eero:**
  - Card Home cliccabili (WAN, Gateway, Client Connessi per banda, Speed Test con sparkline) e immagini ufficiali dei 20 modelli eero (`app/static/img/products/`, `getEeroProductImage`) visualizzate accanto ai nodi mesh.

#### 16. 🔒 Security Hardening & Enforcement Globale `REQUIRE_LOCAL_AUTH` (Advisory GHSA-r5vj-jfjp-m88q)
- [x] **Middleware Globale `enforce_local_auth` & Copertura RBAC Completa:**
  - Richiesta obbligatoria di sessione valida su tutte le rotte `/api/*` e `/metrics` quando `REQUIRE_LOCAL_AUTH=true` (salvo allowlist pubblica `_LOCAL_AUTH_PUBLIC_ROUTES`), flag `require_local_auth` in `/api/auth/local/status` e protezione `require_permission(...)` / `"__admin__"` su tutte le rotte precedentemente scoperte.
- [x] **Mascheramento Segreti Notifiche, Anti-Link Injection & Trusted Proxy Rate Limiter:**
  - Mascheramento con `"••••••••"` (e preservazione al salvataggio) dei token/webhook in `/api/automations/notifications`, blocco link protocol-relative `//host` in `renderSimpleMarkdown()` e verifica reti proxy fidate (`_TRUSTED_PROXY_NETWORKS`) in `get_client_ip()`. Validato con **1753/1753 test** superati in `scripts/run_pre_release_tests.py`.

#### 17. 📶 Stabilizzazione Signal Quality & RSSI Historian, Discovery Iniziale e Selettori UI (Issues #86, #110, #112, #113 - @Hatton920, @todddube)
- [x] **Normalizzazione RSSI dBm & Fallback Live in Signal Quality (Issue #110):**
  - Parser dedicato `_parse_rssi_dbm` / `parse_rssi_int` per stringhe con unità (`"-78 dBm"`), float, dizionari annidati (`signal.rx_rssi`) e `signal_avg` nel range `[-120, -1] dBm`.
  - Unione trasparente dei client wireless live della cache del poller in `/api/metrics/signal/overview` e `/api/metrics/signal/history`, popolando istantaneamente KPI, distribuzione, Weak Signal Watchlist (`< -75 dBm`) e grafico RSSI.
- [x] **Isolamento Demo Mode & Lock Poller al Primo Login (Issue #112):**
  - Serializzazione di `_poll_and_cache()` tramite `asyncio.Lock()` (`_poll_lock`), esclusione dei cicli Demo/non autenticati da `_known_macs` e `known_devices` e bonifica automatica in `init_db()` dei MAC demo, garantendo `is_initial_discovery = True` al primo poll reale senza falsi alert *"New Device"*.
- [x] **Sincronizzazione `<select>` Alpine.js (`x-for` + `x-model`) & `color-scheme` Nativo OS (Issues #86, #113):**
  - Binding esplicito `:selected="(h - 1) === Number(digestSettings.hour)"` sul selettore orario del Daily Digest e sul selettore dispositivo RSSI.
  - Meta tag `<meta name="color-scheme" content="light dark">` e sincronizzazione `document.documentElement.style.colorScheme` in `applyTheme()`.

#### 18. 🌟 Dashboard Semplificata per Utenti Base & Vista Alternativa Reattiva
- [x] **Selettore Vista Base vs Avanzata:** Toggle reattivo integrato nella testata della vista Overview per passare istantaneamente dalla modalità tecnica avanzata a una visualizzazione semplificata per utenti base, con persistenza in `localStorage`.
- [x] **Top Cards Essenziali & Esclusione Info Tecniche:**
  - *Stato Internet WAN:* Stato Online/Offline, ISP, Barra Salute Rete e orario relativo (esclusi IP WAN e badge IPv6).
  - *Stato Rete & Nodi:* Nodi online/totali e indicatori visivi di stato dei singoli nodi mesh (esclusi IP LAN, DNS, Subnet e Firmware OS).
  - *Client Connessi:* Conteggio immediato con badge differenziati online e offline.
  - *Ultimo Speed Test:* Download, upload, ping, bufferbloat, trend sparkline e medie storiche.
- [x] **Topologia Nodi eero Pulita:** Icona ufficiale dispositivo, nome nodo, badge Gateway/Echo, client connessi e stato operativo, con rimozione di IP, backhaul radio, firmware OS e pulsanti di riavvio.
- [x] **Sezione Minimale Dispositivi:** Griglia responsive con filtri rapidi (Tutti, Connessi, Non Connessi), ricerca per nome, icona di categoria e indicazione del nodo mesh collegato, senza grafici o tabelle complesse.

---

### 🧹 Release v1.8.0 — Clean Architecture, Code Modularization & Technical Debt Elimination

> **Obiettivo:** Snellire, pulire e modularizzare l'intera architettura del codice sorgente (backend, frontend e template) prima dell'introduzione di nuove funzionalità complesse, eliminando debiti tecnici e garantendo al 100% l'assoluta parità funzionale e zero regressioni.

#### 1. 🐍 Scomposizione & Modularizzazione Backend (`app/services/eero/` & Services)
- [x] **Estrazione Dati Mock & Demo State (`app/services/eero/fixtures.py`):**
  - Spostamento di oltre 1.500 righe di dizionari statici, stati simulati (`_demo_state`) e fixture demo fuori dal client monolitico in un modulo dedicato (`fixtures.py`), rendendo il client cloud snello e focalizzato solo sulle chiamate reali.
- [x] **Modularizzazione per Domini Funzionali (Domain Services / Mixin):**
  - Riorganizzazione dei metodi del client eero in sottomoduli logici a responsabilità singola nel package `app/services/eero/`: `devices.py`, `mesh.py`, `network.py`, `diagnostics.py` coordinati da `base.py` e ri-esportati trasparentemente in `app/services/eero_client.py` per garantire il 100% di retrocompatibilità.
- [x] **Helper di Chiamata Resiliente Unificato (DRY HTTP Dispatcher):**
  - Centralizzazione della logica di fallback degli endpoint e gestione errori (`_dispatch_network_call`, `_request_with_retry`, sanificazione slash, normalizzazione ID) nel core `base.py`, eliminando decine di blocchi `try/except` ridondanti.

#### 2. ⚡ Modularizzazione Frontend Alpine.js (`app/static/js/`)
- [x] **Scomposizione del Monolite di 7.394 Righe in Moduli Alpine.js Specializzati:**
  - Suddivisione del file monolitico `app.js` in moduli puliti e specializzati caricati in sequenza ordinata:
    - `modules/auth.js` (Login locale, RBAC `can()`, modale utenti, session timeout watchdog, Amazon OAuth2 PKCE).
    - `modules/devices.js` (Tabella e card dispositivi, filtri frequenza/nodo/connessione, sorting, personalizzazione colonne, edit profili/metadati, sync parametri URL).
    - `modules/mesh.js` (Topologia nodi, hardware eero images, indicatori radio, placement test, reboot nodi e Double-NAT detection).
    - `modules/dns.js` (Integrazione e sync AdGuard Home, Pi-hole v5/v6 con controllo app_sudo, Technitium).
    - `modules/automations.js` (Notifiche Telegram/Pushover/Discord/Ntfy, Daily Digest, MQTT Home Assistant, orari genitoriali, rete Guest, backup).
    - `modules/diagnostics.js` (Health score a 4 pilastri, roaming advisor, speedtest, grafici banda Chart.js, logging viewer con fusi orari, manuale utente).
    - `app.js` (Core Orchestrator snello con fetch interceptor, switch tema Dark/Light/System, polling loop, router per tab e gestione notifiche toast).
- [x] **Pulizia Variabili Globali e Funzioni Utility Pure (`app/static/js/utils.js`):**
  - Creazione di `app/static/js/utils.js` con funzioni matematiche, formattazione byte/velocità (`formatBytes`, `formatTrafficRate`, `formatSpeed`), calcolo bufferbloat, manipolazione stringhe/URL e `mergeModules` (con preservazione dei getter reattivi di Alpine.js).

#### 3. 🎨 Scomposizione Template Jinja2 (`app/templates/`)
- [x] **Componentizzazione dei Template Parziali (Partials):**
  - Divisione del monolite `index.html` da oltre 4.000 righe in componenti Jinja2 riutilizzabili inclusi tramite `{% include %}`:
    - `templates/components/sidebar.html` (Menu di navigazione laterale con hover descriptions e badge).
    - `templates/components/overview_tab.html` (Panoramica con supporto vista tecnica e vista semplificata).
    - `templates/components/devices_section.html` (Tabella e griglia schede dispositivi responsive con toolbar ottimizzata).
    - `templates/components/analytics_tab.html`, `diagnostics_tab.html`, `settings_tab.html`.
    - `templates/components/maintenance_overlay.html` (Overlay di manutenzione per avvio e riparazione DB SQLite).
    - `templates/modals/*.html` (Modali dedicate per ciascuna funzionalità: salute, speedtest, DNS, MQTT, utenti, ecc.).

#### 4. 🧪 Blindatura Test Suite & Garanzia di Parità Funzionale (Zero Regressioni)
- [x] **Garanzia di Parità Funzionale Totale:**
  - 100% di invarianza delle API REST, risposte JSON, contratti frontend e permessi RBAC.
  - Verifica automatica superata al 100%: 132/132 test `unittest` passati, 1.773/1.773 test pre-release passati.

---

### 📦 Release v1.8.1 — Core Multi-Platform Foundations, Notifiche Universali Apprise, Public WAN IP, Homelab Kiosk, Maintenance Mode UI, Guide In-App & Controllo Nativo Impostazioni eero (Discussion #109, Issues #110, #111, #115-#118, #131, #135, #152, #159)

> **Obiettivo:** Consolidare le fondamenta multi-piattaforma del core, arricchire il monitoraggio con il vero IP pubblico WAN anche dietro router/doppio NAT, abilitare l'incorporamento in dashboard Homelab (Homarr/Dashy/tablet), introdurre il canale notifiche universale Apprise (100+ destinazioni), la schermata di manutenzione/housekeeping per SQLite e guide integrate passo-passo a misura di utenti non tecnici per ogni funzionalità della dashboard. Completa inoltre il controllo nativo della rete eero direttamente dalla dashboard (SQM, IPv6, UPnP, Band Steering, WPA3, Thread, Local DNS Caching), regolazione luminosità LED (0–100%) e hub unificato per Port Forwarding e prenotazioni DHCP (#152).

#### 1. ⚙️ Adeguamenti Core Multi-Piattaforma (`app/paths.py`, `app/config.py`, `app/main.py`, Update UI) (Issue #118)
- [x] **Risoluzione Dinamica Path & Bundle (`sys._MEIPASS`):** Modulo centralizzato `app/paths.py` con supporto trasparente a percorsi statici, template, cataloghi i18n e file risorsa (`BUILD_NUMBER`, `changelog.md`) quando l'app gira da bundle congelato (`sys.frozen` / `sys._MEIPASS`) (Issue #118).
- [x] **Directory Dati Standard per OS (`DATA_DIR` fallback):** Utilizzo automatico di `DATA_DIR` esplicito → container (`/data` HA Add-on, `/app/data` Docker) → `./data` locale esistente → `~/.local/share/eero-dashboard` / `/var/lib/eero-dashboard` (Linux/`systemd`), `%APPDATA%\eero-dashboard` (Windows) e `~/Library/Application Support/eero-dashboard` (macOS) (Issue #118).
- [x] **Rilevamento Ambiente nella Pagina Aggiornamenti:** Distinzione tra runtime `docker`, `kubernetes`, `systemd`, `desktop`, `synology`, `unraid`, `ha_addon`, `pypi` e `local` in `runtime_info.py`, `updater.py` e nella scheda *Verifica aggiornamenti* (con percorso `data_dir`, icona, suggerimenti e comando CLI specifico in 9 lingue) (Issue #118).

#### 2. 🌐 Rilevamento Public WAN IP & Doppio NAT (Issue #115 — @BaRaD5, PR #140 — @todddube) *(Anticipata in v1.7.0)*
- [x] **Rilevamento Deterministico True Public IP:** Meccanismo leggero di lookup IP pubblico HTTPS multi-provider (`ipify` / `icanhazip` / AWS `checkip` in `public_ip.py`, `PUBLIC_IP_LOOKUP=true`) quando l'eero si trova in bridge o in cascata dietro router operatore con IP WAN privato RFC 1918 o CGNAT (`100.64.0.0/10`) (Issue #115).
- [x] **Endpoint Dedicato & Card Overview:** Esposizione su `GET /api/network/public-ip` con cache a basso rate-limit (30m) e visualizzazione affiancata dell'IP WAN locale ed esterno nella panoramica di rete (Issue #115).

#### 3. 🖥️ Supporto Embed Dashboard Homelab & Vista Kiosk (Issue #116 — @stevehoek, PR #147, PR #155 — @todddube)
- [x] **Configurazione Flessibile iFrame (`X-Frame-Options` / CSP `frame-ancestors`):** Introduzione della variabile d'ambiente `FRAME_ANCESTORS` per consentire l'embed sicuro in dashboard esterne come Homarr, Dashy, Flame o Glance mantenendo `SameSite=Lax` e protezione anti-injection CSP (Issue #116, PR #147).
- [x] **Vista Kiosk / Widget Compatta (`/kiosk` / `/widget`):** Interfaccia SPA ultra-leggera (`app/templates/kiosk.html`) priva di sidebar ed elementi superflui, ottimizzata per vecchi iPad a parete, display touch e iframe (`?compact=1`, `?refresh=`, `?theme=`, `?lang=`, 9 lingue), con token opzionale read-only **`WIDGET_TOKEN`** (header `Authorization: Bearer`, `X-Widget-Token` o `?token=`) condiviso tra `/api/widget/summary`, `/metrics`, `/api/metrics/prometheus` e `/api/metrics/export` quando `REQUIRE_LOCAL_AUTH=true` (Issue #116).
- [x] **Endpoint Summary per Widget:** `GET /api/widget/summary` con metriche essenziali (stato WAN, velocità download/upload, clienti/ospiti, nodi online, health score e ultimo speed test) servito dalla cache RAM del poller senza chiamate cloud e documentato in README e manuale (Issue #116, PR #155).

#### 4. 🔔 Gateway Notifiche Universale Apprise: Teams, Slack, Google Chat, Gotify & 100+ Servizi (Issue #111 — @richlilly2004) *(Anticipata in v1.8.0)*
- [x] **Canale `send_apprise_message()` Non-Bloccante in `notifications.py`:**
  - Integrazione della libreria `apprise` (inclusa di default nell'immagine Docker ed extra `[apprise]`) eseguita in thread separato (`asyncio.to_thread`) con pre-caricamento asincrono all'avvio per latenza zero al primo alert (Issue #111).
  - Supporto diretto ad URL **Microsoft Teams Workflows**, **Slack**, **Google Chat**, **Gotify**, **Matrix** ed **Email**, con mappatura automatica delle severità e conversione HTML localizzato in tutte le lingue supportate (Issue #111).
- [x] **Pannello UI, Mascheramento Segreti & Pulsante di Test:**
  - Campi `apprise_enabled` e `apprise_urls` (mascherato con `••••••••` nelle API) nella scheda *Notifiche & Webhook* con test immediato e documentazione (Issue #111).

#### 5. 🛠️ Schermata & Banner di Manutenzione Web UI per Operazioni di Background (Issue #117 — @stevehoek, PR #139 — @todddube) *(Anticipata in v1.7.0)*
- [x] **Maintenance / Housekeeping State Interceptor (`/api/health` & Middleware):**
  - Esposizione di uno stato `maintenance` (con dettagli `stage` e tempo trascorso) durante operazioni intensive all'avvio e auto-riparazione indici SQLite (`repair_if_malformed`) (Issue #117).
- [x] **Splash Screen & Banner Informatico UI Non-Bloccante (stile Emby/Plex):**
  - Overlay visivo animato con messaggio descrittivo localizzato, prevenendo l'impressione di crash o stato offline (Issue #117).
  - Auto-reconnect polling ad alta frequenza su `/api/health` con ripristino istantaneo della dashboard alla conclusione della manutenzione (Issue #117).

#### 6. 📖 Manuali Puntuali & Guide Guidate Step-by-Step per Utenti Non Esperti (Issue #159)
- [x] **Guide Step-by-Step Integrate nei Pannelli di Configurazione:**
  - Riquadri richiudibili *"💡 Guida passo-passo"* integrati direttamente nelle schede tecniche di *Impostazioni > Controlli & Ospiti* (Impostazioni rete eero, DNS Sync Pi-hole/AdGuard/Technitium, Notifiche Pushover/Telegram/Discord/Ntfy/Apprise, Home Assistant/MQTT, Regole orarie automatiche e Firewall IPv6), con spiegazioni non tecniche in 3 passaggi tradotte in tutte le 9 lingue.
- [x] **Tooltip Esplicativi & Pulsanti Help (?) per Ogni Funzione:**
  - Pulsanti di aiuto contestuale `?` già presenti sulle viste principali affiancati dai nuovi riquadri guida passo-passo direttamente nei moduli di configurazione più tecnici.
- [x] **Arricchimento del Manuale Utente Multilingua in-app:**
  - Aggiunto il **Capitolo 17** (`17_kiosk-profiles-settings.md`: Impostazioni native eero, Hub regole, Profili `/profiles`, Luminosità LED 0–100%, `/kiosk` + `WIDGET_TOKEN` e aggiornamenti multi-piattaforma) e checklist rapide passo-passo nei capitoli operativi (`03`, `04`, `07`, `12`) in tutte le 9 lingue (`tests/test_inapp_guides_and_manual.py`).

#### 7. 👥 Riconoscimento & Separazione Dispositivi Rete Ospiti (Guest Network) (Issue #131 — @SecurityJon, PR #155 — @todddube) *(Anticipata in v1.8.0)*
- [x] **Estrazione & Normalizzazione `is_guest` nei Dispositivi (`eero_client.py`):**
  - Mappatura sistematica del flag booleano `is_guest: true/false` fornito dagli endpoint `/devices` e `/networks/{id}/devices` di eero Cloud all'interno di `_normalize_device()`.
- [x] **Badge Visivo, Card Guest Wi-Fi & Filtro Rete (`overview_tab.html`, `devices_section.html`, `modules/devices.js`):**
  - Distintivo visivo dedicato (*Ospite* / *Guest*) in tabella e card, pillola cliccabile `"Guests: N"` nella card Client Connessi, card dedicata **Guest Wi-Fi** in Panoramica (stato on/off, SSID senza password, lista ospiti online e QR code), conteggio ospiti per nodo e filtro `?category=guest` (PR #155).
- [x] **Attributo `is_guest`, Sensore `eero Guest Clients` & Automazioni Home Assistant via MQTT (`mqtt_client.py`):**
  - Esposizione di `"is_guest"` e `"network_type": "guest" | "home"` negli attributi dei device tracker MQTT e del nuovo sensore **`eero Guest Clients`** (`guest_clients` in telemetria full + live), consentendo automazioni immediate in Home Assistant all'accesso di ospiti (Issue #131, PR #155).

#### 8. 🎛️ Controllo Nativo Impostazioni eero, Luminosità LED & Hub Port Forwarding Centralizzato (Issue #152 — @lnlyssg, PR #157 — @todddube) *(Completata tra v1.8.0 e v1.8.1)*
- [x] **Impostazioni Native Rete & eero Labs (`GET/PUT /api/network/settings` -> `PUT /2.2/networks/{id}/settings`):**
  - Collegamento reale dell'endpoint `POST /api/network/advanced` in `app/routers/network.py` a `eero_client.update_network_settings()` in `app/services/eero/network.py` (con guard `is_demo_mode`, invalidazione cache poller e alias legacy).
  - Pannello interattivo **Impostazioni rete eero** in *Impostazioni > Controlli & Ospiti* con toggle persistenti per **SQM**, **IPv6 upstream**, **UPnP**, **Band Steering**, **WPA3** e **Thread** (protetti da RBAC `action_manage_rules`), più campi read-only (`mlo_mode`, `power_saving`, `nat_port_randomization`, `is_bridge_mode`, `dns_mode`, `premium_status`, DDNS, flag temporanei, Internet di backup). Nota: **Local DNS Caching** non è esposto come toggle perché `/networks/{id}/dns` restituisce 404 su rete reale (`PR #157`).
- [x] **Regolazione Luminosità LED per Nodo & Globale (0–100%):**
  - Estensione di `app/services/eero/mesh.py` e `demo_fixtures.py` con `set_eero_led_brightness()` / `set_all_leds_brightness()` e normalizzazione `led_brightness` `0..100` (`PUT /api/network/eeros/{eero_id}/led-brightness` e `PUT /api/network/leds/brightness`), con slider 0–100% (step 5%) per singolo nodo e controllo globale nella vista Topologia Mesh (escludendo nodi Echo).
- [x] **Hub Centralizzato Port Forwarding & Prenotazioni DHCP (Vista Unificata):**
  - Nuova card unificata in *Impostazioni > Controlli & Ospiti* (ricercabile e con conteggi) alimentata dall'endpoint `GET /api/devices/rules/forwards` già esistente, con apertura rapida del dispositivo ed eliminazione inline protetta da conferma e RBAC `action_manage_rules` (`PR #157`). L'aggiunta di nuove regole resta nel modale del singolo dispositivo.
- [x] **Vista Dedicata & Gestione Completa Profili eero:**
  - Nuova vista dedicata **`/profiles`** (`app/templates/components/profiles_section.html`, voce in sidebar e mobile drawer) con ricerca, creazione inline, rinomina, pausa/riattivazione internet (`POST /api/profiles/{id}/pause` + `paused` su `PUT /api/profiles/{id}`), assegnazione dispositivi in blocco (`POST /api/profiles/{id}/assign`) e disassociazione rapida (su feedback di `@lnlyssg` in Issue #152).
- [x] **Parità Demo Mode, Localizzazione (9 Lingue) & Test di Regressione (LED & Profili):**
  - Fixture demo, chiavi i18n complete in 9 lingue e test `unittest` dedicati (`tests/test_issue_152_led_and_profiles.py`) aggiunti per luminosità LED e vista Profili.

#### 9. Immagini Prodotto Amazon & Filtro Compatibilità `eero Built-in` (Issue #135)
- [x] **12 Asset PNG Trasparenti RGBA per Dispositivi Amazon (`app/static/img/products/`):** Render trasparenti offline-first per `echo-dot` (4ª/5ª gen), `echo-dot-gen3`, `echo-4th-gen`, `echo-pop`, `echo-spot`, `echo-show`, `echo-studio`, `fire-tv-stick`, `fire-tv-cube`, `kindle`, `fire-tablet` e `ring-camera` (inclusi alias Blink/Ring), collegati a Topologia Mesh (Basic/Advanced), tabella/card Dispositivi e modale dispositivo.
- [x] **Propagazione `model_name` Reale & Guardia Compatibilità `eero Built-in`:** I nodi virtuali Echo mostrano il modello reale (es. `Echo Dot (5th Gen)`), con deduplicazione per ID/MAC su rinomina `custom_name` e validazione backend/UI `is_echo_builtin_eligible()` (`HTTP 400` su attivazione per dispositivi non compatibili, 9 lingue).

---

### 🗄️ Release v1.8.2 — Ecosistema NAS & Proxmox Community, Timer Ospiti, Pause Temporizzate & Quiet Hours (Discussion #109, Issues #119-#122, #160-#162)

> **Obiettivo:** Portare Dashboard_EERO nei principali app store e cataloghi homelab dedicati a NAS e virtualizzazione domestica con installazione 1-clic e aggiornamenti trasparenti, affiancati da automazioni rapide ad alto impatto eseguite 24/7 dal `background_poller`.

#### 1. 🐧 Script Ufficiale Proxmox VE Community (Issue #119 — @BaRaD5)
- [x] **Integrazione con `community-scripts/ProxmoxVE`:** Pull Request ufficiale con script `ct/eero-dashboard.sh` e `install/eero-dashboard-install.sh` per installazione automatizzata 1-clic di un LXC container Debian 12 minimale con Python 3 e unit `systemd`, con footprint di soli ~60-80 MB di RAM (Issue #119).

#### 2. 🗄️ Template Ufficiale Unraid Community Applications (Issue #120 — @rvs007)
- [x] **Manifesto XML Unraid CA (`unraid/eero-dashboard.xml`):** Template conforme allo schema ufficiale Unraid CA con pre-configurazione WebUI port (`8085`), volume dati persistente `/mnt/user/appdata/eero-dashboard -> /app/data`, icone ufficiali e variabili predefinite per installazione con 1 clic dall'app store *Apps* (Issue #120).

#### 3. 📦 Synology NAS DSM 7.2+ Container Manager (Issue #121 — @jonmacdonald)
- [x] **Deploy & Auto-Update Seamless per Synology NAS:** Template e automazione aggiornamenti one-click per Container Manager di Synology DSM tramite socket Docker `/var/run/docker.sock` o webhook, prevenendo la ricreazione manuale del container (Issue #121).

#### 4. 🐧 Linux Nativo (`systemd` / Raspberry Pi / .deb / .rpm) (Issue #122 — @jpatchMC)
- [x] **Script Installer One-Liner (`install.sh`) & Pacchetti `.deb` / `.rpm`:** Installazione automatizzata in `/opt/eero-dashboard` con `.venv` isolato, utente di servizio `eero`, `DATA_DIR=/var/lib/eero-dashboard`, unit `systemd` (`eero-dashboard.service`) con auto-start e log su `journalctl` e workflow di pacchettizzazione nativa Debian/Ubuntu (`.deb`) e Fedora/RHEL/Rocky (`.rpm`) (Issue #122).

#### 5. Timer Rete Ospiti (Guest Wi-Fi Timer) (Issue #160)
- [x] **Spegnimento Automatico Persistito su SQLite:** Attivazione rapida della rete ospiti per `1h`, `2h`, `4h`, `8h`, fino alle `10:00` del giorno seguente o durata personalizzata editabile fino a 7 giorni (Issue #160), con countdown visibile nella card Guest Wi-Fi e spegnimento automatico eseguito dal `background_poller` anche a browser chiuso.

#### 6. Pausa Temporizzata con Countdown per Dispositivi e Profili (Issue #161)
- [x] **Pause Rapide con Ripristino Automatico:** Opzioni di pausa per `30m`, `1h`, `2h`, `4h`, `8h`, fino alle `07:00` o durata personalizzata editabile fino a 7 giorni su singoli dispositivi e profili (Issue #161), con timer persistito su SQLite, badge countdown cliccabile in UI e riattivazione automatica gestita dal poller server-side.

#### 7. Quiet Hours, Soppressione Falsi Allarmi Update eeroOS & Cronologia Notifiche In-App (Issue #162)
- [x] **Fascia Silenziosa Notturna (Quiet Hours):** Configurazione finestra oraria in cui gli avvisi non critici vengono silenziati (con toggle opzionale per lasciare passare solo `WAN down`).
- [x] **Soppressione Automatica durante Update eeroOS:** Sospensione temporanea degli alert `node_offline` e `WAN down` mentre la mesh sta installando un aggiornamento firmware eeroOS, evitando falsi allarmi notturni.
- [x] **Campanella Cronologia Notifiche (30 Giorni):** Raccolta persistita in SQLite degli ultimi 30 giorni di notifiche (incluse quelle trattenute in Quiet Hours) consultabile da un pannello rapido nell'header.

---

### 🏠 Release v1.8.3 — Home Assistant OS Add-on (Ingress), NextDNS Cloud Sync, PyPI, Outage Log, `Ctrl+K` & Blink/Reboot (Discussion #109, Issues #123-#125, #163-#165)

> **Obiettivo:** Integrazione nativa in Home Assistant OS con visualizzazione nella barra laterale, sincronizzazione DNS estesa a NextDNS, distribuzione Python standalone e nuovi strumenti operativi per diagnostica ISP e controllo rapido della mesh.

#### 1. 🏠 Home Assistant OS Add-on con Supporto Ingress (Issue #123 — @tekzer0)
- [ ] **Repository Add-on Dedicata (`Dashboard_EERO-ha-addon`):** Creazione repository ufficiale con `repository.yaml`, `config.yaml`, `build.yaml` e Dockerfile multi-arch (amd64, aarch64) (Issue #123).
- [ ] **Supporto Nativo HA Ingress:** Configurazione `ingress: true` e gestione dinamica del reverse-proxy path (`root_path` FastAPI) per visualizzare la dashboard direttamente nella sidebar dell'app Home Assistant (Issue #123).
- [ ] **Auto-Connessione Broker MQTT Mosquitto:** Riconoscimento automatico del broker MQTT locale di Home Assistant se presente sulla rete interna (Issue #123).

#### 2. 🛡️ Sincronizzazione Nomi Dispositivi con NextDNS (Issue #124 — @XprofQ)
- [ ] **Worker `nextdns_sync.py` via REST API:** Integrazione con l'API Cloud di NextDNS (`https://api.nextdns.io/profiles/{profile_id}/rewrites`) per sincronizzare automaticamente i nomi personalizzati e gli indirizzi IP dei client eero nelle DNS Rewrites del profilo NextDNS (Issue #124).
- [ ] **Pannello di Configurazione NextDNS:** Campi dedicati per `NextDNS API Key`, `Profile ID` e toggle di sincronizzazione automatica nella scheda *Impostazioni DNS* (Issue #124).

#### 3. 📦 Pacchetto Standalone PyPI / `pipx` (Issue #125)
- [ ] **Pubblicazione su PyPI (`pyproject.toml`):** Definizione console script `eero-dashboard` per esecuzione diretta via `pipx install eero-dashboard` con extra opzionale `[apprise]` (Issue #125).

#### 4. Registro Cadute Internet (Outage Log) & Report ISP Unificato (Issue #163)
- [ ] **Storico Interruzioni WAN in SQLite:** Registrazione automatica di data/ora inizio, fine e durata di ogni disconnessione Internet rilevata dal `background_poller` 24/7.
- [ ] **Report Unificato per il Provider:** Unione di Outage Log e storico Speedtest / ISP SLA in una vista consultabile ed esportabile (CSV) per eventuali segnalazioni al provider.

#### 5. Command Palette Globale (`Ctrl+K`) (Issue #164)
- [ ] **Ricerca e Azioni Rapide Unificate:** Estensione dell'attuale scorciatoia `Ctrl+K` in una command palette modale per cercare dispositivi, nodi mesh, profili, pagine e impostazioni, ed eseguire azioni rapide (es. avvio speedtest, cambio tema, pausa rapida dispositivo/profilo).

#### 6. Blink LED ("Trova il mio eero") & Riavvio Programmato Mesh (Issue #165)
- [ ] **Identificazione Visiva Nodo ("Trova il mio eero"):** Azione per far lampeggiare il LED di un singolo nodo eero per identificarlo fisicamente in casa.
- [ ] **Riavvio Programmato della Mesh:** Pianificazione giornaliera o settimanale del riavvio dei nodi mesh con controllo di sicurezza automatico che salta il riavvio se è in corso un aggiornamento firmware eeroOS.

---

### 🖥️ Release v1.8.4 — Applicazioni Desktop Native Windows & macOS, Tray Quick View & Backup Selettivo (Discussion #109, Issues #126, #127, #166, #167)

> **Obiettivo:** Offrire un'esperienza applicativa desktop standalone con icone nella barra delle applicazioni / menu bar, finestra integrata, verifica integrità SHA-256 e backup/ripristino selettivo della configurazione senza necessità di Docker.

#### 1. 🪟 App Desktop Windows (.exe con System Tray & WebView2) (Issue #126)
- [ ] **Launcher Tray + WebView2 (`PyInstaller` + `pystray` + `pywebview`):** Server Uvicorn in background su `127.0.0.1`, icona System Tray con menu (*Apri Dashboard*, *Avvio all'accesso*, *Esci*) e finestra nativa Edge WebView2 (Issue #126).
- [ ] **CI/CD Build Windows:** Workflow GitHub Actions dedicato con output installer `.msi` / `.exe` portabile (Issue #126).

#### 2. 🍏 App Desktop macOS (.dmg Universal Binary con Menu Bar) (Issue #127 — @stevehoek)
- [ ] **Menu Bar App + WebKit WebView:** Icona nella barra dei menu superiore di macOS, avvio automatico all'accesso e finestra nativa WebKit con bundle `.app` e pacchetto `.dmg` (Issue #127).
- [ ] **Universal Binary Apple Silicon & Intel:** Compilazione automatizzata via GitHub Actions (`macos-latest`) per architetture `arm64` e `x86_64` (Issue #127).

#### 3. Tray Quick View & Verifica Integrità SHA-256 in CI (Issue #166)
- [ ] **Finestra Compatta dalla Tray / Menu Bar:** Mini pannello rapido con stato connessione WAN, numero client/nodi online, timer Guest Wi-Fi, pause profili attive e pulsante speedtest rapido senza aprire la finestra principale.
- [ ] **Checksum SHA-256 Pubblicati Automaticamente:** Generazione e allegato automatico dei file `.sha256` nelle GitHub Releases per tutti i pacchetti desktop, con note chiare per Windows SmartScreen e macOS Gatekeeper.

#### 4. Backup & Restore Selettivo (JSON) (Issue #167)
- [ ] **Export & Ripristino Selettivo con Anteprima:** Esportazione JSON e ripristino tramite anteprima con caselle di spunta per note dispositivi, profili, prenotazioni DHCP, regole di port forwarding, pianificazioni orarie e preferenze dashboard.

---

### 🤖 Release v1.8.5 — AI In-App Copilot, Log Doctor, Assistenza alla Configurazione & Statistiche Radio Wi-Fi per Nodo (Issues #145, #168-#172)

> **Obiettivo:** Dotare la dashboard di un assistente AI integrato e leggero per supportare proattivamente gli utenti nell'interpretazione degli errori di log e nella validazione delle configurazioni, affiancato da un sistema avanzato di telemetria e grafici storici a 24 ore per le radio Wi-Fi di ciascun nodo eero per diagnosticare saturazione e disconnessioni IoT senza richiedere abbonamenti aggiuntivi.

#### 1. 🩺 Log Doctor: Diagnosi Proattiva Errori & Warning con 1 Clic (Issue #168)
- [ ] **Rilevamento Intelligente nel Live Log Viewer (`index.html` & `app.js`):**
  - Integrazione di un pulsante contestuale `💡 Come Risolvere` o `🩺 Diagnosi Assistita` accanto a ogni riga di livello `WARNING` o `ERROR` nella console dei log live.
  - Apertura di una modale o cassetto laterale esplicativo che traduce il messaggio tecnico in spiegazioni chiare e comprensibili nella lingua attiva dell'utente.
- [ ] **Knowledge Base Deterministica Locale (Offline, Istantanea & Senza Costi):**
  - Motore di matching ad alta precisione in `app/services/ai_assistant.py` basato sui pattern consolidati di `EERO_DASHBOARD_KNOWLEDGE_BASE.md` (es. permessi read-only Pi-hole v6 / `app_sudo`, certificati SSL non verificati, eero Bridge mode 404, rate-limit cloud eero, lock SQLite, token notifiche invalidi, sticky client roaming).
  - Tempo di risposta immediato (< 10 ms), zero allucinazioni e conformità totale alla privacy (nessun dato, IP o credenziale inviato all'esterno).

#### 2. 🛡️ Assistente alla Configurazione Preventivo (Setup Copilot) (Issue #169)
- [ ] **Validazione Guidata nei Moduli Operativi:**
  - Pulsante *"Verifica Configurazione"* nei form complessi (DNS Multi-Engine, Notifiche Telegram/Pushover/Discord/Ntfy, MQTT Home Assistant, Amazon OAuth2 PKCE).
  - Analisi preventiva delle incongruenze (es. App Password Pi-hole vs Web Password, porte occupate, formati webhook errati, token troncati) prima del salvataggio, prevenendo errori a runtime.
- [ ] **Badge Notifica di Sistema per Errori Silenti:**
  - Segnalatore visivo non invasivo nell'header della dashboard in caso di errori critici in background, con riepilogo in linguaggio naturale e suggerimento della contromisura.

#### 3. 💬 Agente Conversazionale Opzionale (LLM Provider / Ollama Locale) (Issue #170)
- [ ] **Integrazione Opzionale LLM (Gemini API, OpenAI o Ollama):**
  - Modulo opzionale configurabile dall'utente con inserimento facoltativo di API Key (es. Google Gemini Free Tier, OpenAI) o endpoint Ollama homelab locale (`http://localhost:11434`).
  - Chatbot contestuale per domande libere di networking e supporto (es. *"Perché il mio laptop si collega a 2.4 GHz invece che a 5 GHz?"*, *"Come posso ottimizzare il posizionamento dei miei nodi eero?"*).
  - Sanitizzazione rigorosa e automatica di tutti i prompt (mascheramento preventivo di password, token, MAC address reali e IP pubblici prima dell'eventuale inoltro all'LLM esterno).

#### 4. 📡 Statistiche Radio Wi-Fi per Nodo & Grafico Storico Rolling 24h (Issue #145 — @rvs007)
- [ ] **Storicizzazione Telemetria Radio per Nodo & Banda (`node_radio_history` Multi-Network Ready):**
  - Campionamento periodico nel `background_poller` per ciascun nodo eero e singola banda di frequenza (`2.4 GHz`, `5 GHz`, `6 GHz`) su nuova tabella SQLite già predisposta con `network_id` (compatibilità nativa con `v1.9.0`) e retention automatica rolling.
- [ ] **Approccio Trasparente a Doppio Livello (100% Telemetria Autentica, Zero Metriche Fittizie):**
  - *Livello 1 — Metriche RF Native Cloud (se esposte):* estrazione automatica di `busyness` / `channel_utilization`, `noise_floor` (dBm) e indicatori di interferenza qualora presenti nei payload `/eeros` o disponibili sull'account (es. **eero Plus**).
  - *Livello 2 — Metriche Radio Calcolate per Tutti gli Utenti (senza eero Plus):* calcolo deterministico dai parametri reali dei client attestati su ciascuna radio del nodo: **RSSI medio / minimo / P10 (dBm)**, qualità backhaul wireless, conteggio client attivi, throughput aggregato per radio e **stima del carico Airtime locale (%)** ($\sum \text{Throughput}_i / \text{PHY Bitrate}_i$), etichettata in modo trasparente come carico radio locale stimato (distinto dal rumore RF ambientale esterno).
- [ ] **Grafico Interattivo Rolling 24h & Correlazione Diagnostica IoT:**
  - Vista grafica interattiva (Chart.js) a 24 ore per ciascun nodo eero con filtro per banda (`2.4 / 5 / 6 GHz`) per individuare picchi di congestione prolungati e degrado del segnale sui dispositivi IoT, integrata con gli avvisi proattivi di *AI Network Diagnostics* e *Log Doctor* (Issue #145).

#### 5. Avanzamento Live Aggiornamenti eeroOS & Storico Firmware per Nodo (Issue #171)
- [ ] **Monitoraggio Update in Tempo Reale (inclusi Update Notturni):** Tracciamento tramite `background_poller` dello stato di download, riavvio e completamento per ciascun nodo eero, con barra di avanzamento e avviso finale anche su aggiornamenti eseguiti automaticamente di notte.
- [ ] **Storico Versioni Firmware per Nodo:** Salvataggio su SQLite di data, versione e durata di ogni aggiornamento firmware installato su ciascun nodo mesh.

#### 6. Timeline Presenze 7 Giorni & Mini-Card "Chi è in casa" (Issue #172)
- [ ] **Barra Presenze Ultimi 7 Giorni nel Modale Dispositivo:** Visualizzazione cronologica online/offline degli ultimi 7 giorni basata sullo storico già raccolto dal poller nel database SQLite.
- [ ] **Mini-Card "Chi è in casa" in Panoramica:** Selettore rapido per monitorare lo stato di presenza in rete di 3–5 smartphone scelti dall'utente direttamente dalla schermata Panoramica.

---

### 🌐 Release v1.9.0 — Architettura Multi-Rete & Polling Simultaneo (Issue #114 — @stevehoek)

> **Obiettivo:** Consentire la gestione e visualizzazione contemporanea di più reti eero (es. "Home" e "Cottage") da una singola istanza della dashboard.

#### 1. 🌐 Refactoring Multi-Tenant del Background Poller & Cache
- [ ] **Polling a Rotazione per Tutte le Reti dell'Account:** Aggiornamento del `background_poller` per iterare ed estrarre la telemetria di tutte le reti mesh autorizzate (`available_networks`), mantenendo cache RAM distinte per `network_id` (Issue #114).
- [ ] **Isolamento Metriche & Storico SQLite:** Partizionamento deterministico delle serie storiche, notifiche e snapshot per `network_id` (Issue #114).

#### 2. 🖥️ Navigazione Client-Side Indipendente Multi-Scheda
- [ ] **Selezione Rete Guidata da URL o Parametro di Sessione Client:** Passaggio da stato server-side a parametro client-side (es. `/network/{network_id}` o header di richiesta), permettendo a due o più schede del browser collegate alla stessa istanza di monitorare reti differenti contemporaneamente senza interferenze (Issue #114).

---

### Release v1.9.1 — Mappa Interattiva della Rete (Graph View) (Issue #173)

> **Obiettivo:** Offrire una vista topologica grafica interattiva dell'intera mesh eero e dei dispositivi collegati, complementare alle card della Topologia Mesh esistente.

#### 1. Grafo Interattivo `WAN -> Gateway -> Nodi Mesh -> Client`
- [ ] **Canvas / SVG Interattivo con Zoom, Pan & Fullscreen:** Disposizione automatica della gerarchia di rete con controlli rapidi di zoom, centramento e schermo intero.
- [ ] **Collegamenti Colorati per Qualità Segnale & Filtri:** Linee solide per collegamenti cablati Ethernet e tratteggiate per link Wi-Fi colorate in base alla qualità RSSI, con filtri per banda (`2.4 / 5 / 6 GHz` / cablato) e toggle mostra/nascondi dispositivi offline.
- [ ] **Azioni Rapide al Clic:** Clic su nodo o client per aprire il pannello dettagli, mettere in pausa Internet o inviare un pacchetto Wake-on-LAN.

---

### Release v1.10.0 — Supporto Opzionale eero Plus & Gestione Avanzata Wi-Fi/Admin (Issues #174, #175)

> **Obiettivo:** Integrare in modo trasparente le funzionalità cloud aggiuntive per chi dispone di abbonamento eero Plus e completare i controlli avanzati di rete Wi-Fi e amministrazione sugli endpoint cloud verificati.

#### 1. Supporto Opzionale Funzioni eero Plus (Issue #174)
- [ ] **Rilevamento Automatico Abbonamento:** Attivazione dinamica dei moduli eero Plus solo sugli account con piano attivo (restano nascosti in modo pulito per tutti gli altri utenti).
- [ ] **Filtri Contenuti, Ad/Threat Blocking & Consumi Cloud:** Controllo filtri contenuti per profilo, blocco pubblicità/minacce, visualizzazione storico consumi cloud e soglie di avviso dati giornaliere/mensili.

#### 2. Gestione Avanzata Wi-Fi, Preset DNS WAN & Admin di Rete (Issue #175)
- [ ] **Editor SSID / Password Wi-Fi con Indicatore Robustezza:** Modifica guidata di nome rete e password con verifica robustezza (solo sugli endpoint cloud verificati).
- [ ] **Preset DNS Rapidi Lato WAN:** Pulsanti rapidi per Cloudflare, Google e Quad9 durante la configurazione DNS WAN.
- [ ] **Gestione Amministratori di Rete:** Consultazione e gestione degli amministratori abilitati sulla rete eero in modo sicuro e limitato agli endpoint cloud supportati.

---

## 🛠️ Note Operative per il Futuro

- **Convenzione Versionamento SemVer (da v1.4.0 in avanti):**
  - Formato privo di zeri non significativi: `MAJOR.MINOR.PATCH` (es. `1.4.0`).
  - Correzioni bug & patch (minor updates): `1.4.1`, `1.4.2`, `1.4.12`, ecc.
  - Rilasci con nuove feature (major/feature updates): `1.5.0`, `1.6.0`, ecc.
  - Le release storiche pregresse già rilasciate in produzione (`1.03.03`, `1.03.02`, ecc.) sono mantenute inalterate per conformità documentale e tag Git.
- Ogni release sarà accompagnata da:
  1. Aggiornamento del file `changelog.md`.
  2. Creazione del relativo Git Tag (es. `git tag -a v1.4.0 -m "Release v1.4.0"`).
  3. Verifica manuale e automatica prima del rilascio (`scripts/run_pre_release_tests.py`).
