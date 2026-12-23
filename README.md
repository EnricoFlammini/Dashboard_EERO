# eero Custom Dashboard & Mesh Management Suite 🚀

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-Enrico%20Flammini-ffdd00?style=flat&logo=buy-me-a-coffee&logoColor=black)](https://buymeacoffee.com/EnricoFlammini)
[![Docker Image](https://img.shields.io/docker/v/enricoflammini/eero-dashboard?label=Docker%20Hub&logo=docker)](https://hub.docker.com/r/enricoflammini/eero-dashboard)
[![Multi-Arch](https://img.shields.io/badge/arch-amd64%20%7C%20arm64-blue?logo=docker)](#)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com)
[![i18n](https://img.shields.io/badge/i18n-9%20Languages%20(IT%2C%20EN%2C%20FR%2C%20ES%2C%20DE%2C%20NL%2C%20PT%2C%20PL%2C%20EL)-purple.svg)](#)
[![AI-Assisted](https://img.shields.io/badge/AI--Assisted-Open%20Source-8A2BE2.svg)](#-acknowledgements--ai-assistance)

> **Language / Lingua:** [🇬🇧 English](#english) | [🇮🇹 Italiano](#italiano)

<p align="center">
  <img src="docs/screenshots/dashboard_overview.png" alt="eero Dashboard Overview" width="100%" style="border-radius: 12px; box-shadow: 0 10px 30px rgba(0,0,0,0.5);" />
</p>

---

<a name="english"></a>
# 🇬🇧 English Documentation

Self-hosted, containerized web dashboard and management suite for **Amazon eero** mesh Wi-Fi networks. Features authentic certified hardware telemetry, real-time traffic monitoring, DHCP static IP reservation with collision detection, port forwarding rules, speed testing history, dynamic guest Wi-Fi QR generator, one-click gaming focus mode, native in-app AdGuard Home DNS sync, and interactive documentation.

---

**Highlights:** live mesh topology and per-device traffic · pause devices and profiles (with timers) · guest Wi-Fi with QR code and auto-off · DHCP reservations and port forwarding · speed-test history · alerts to many services · AdGuard Home / Pi-hole sync · 9 languages · runs in Docker, on a NAS, on Linux, or as a native Mac app (preview). [Full feature list →](docs/reference.md#features)


---

## 📸 Screenshots Showcase (v1.8.0)

<div align="center">

| 🌐 Dashboard & Mesh Topology (Client Constellation) | 💻 Devices Table, Guest Badges & Signal Metrics |
| :---: | :---: |
| <img src="docs/screenshots/dashboard_overview.png" width="480" /> | <img src="docs/screenshots/devices_management.png" width="480" /> |

| 🔌 Wiring, Ethernet Port Speeds & LLDP | 📊 Data Transfer, Thread/Matter & Guest Wi-Fi |
| :---: | :---: |
| <img src="docs/screenshots/wiring_ports_overview.png" width="480" /> | <img src="docs/screenshots/data_transfer_thread_guest.png" width="480" /> |

| ⚙️ Native eero Settings & Capabilities | 🔔 Multi-Channel Alerts & Apprise (100+ Services) |
| :---: | :---: |
| <img src="docs/screenshots/eero_network_settings.png" width="480" /> | <img src="docs/screenshots/automations_dns_docker.png" width="480" /> |

| ⚡ Speed Test, History & Bufferbloat | 📶 Wi-Fi Signal Quality & Spectrum Analytics |
| :---: | :---: |
| <img src="docs/screenshots/speedtest_analytics.png" width="480" /> | <img src="docs/screenshots/speedtest_signal_quality.png" width="480" /> |

| 📖 Built-in 2-Column Technical Manual | 🔧 Device Details, Metadata, IPv6 & Rules |
| :---: | :---: |
| <img src="docs/screenshots/manual_reader.png" width="480" /> | <img src="docs/screenshots/device_dhcp_modal.png" width="480" /> |

</div>

---

## 🚀 Quick Start

> **📦 Beyond Docker (v1.8.x):** Native **Linux** (`systemd` / `.deb` / `.rpm`), **Proxmox VE LXC**, **Unraid CA**, and **Synology DSM 7.2+** packages are included in **`v1.8.2`** (see Options C–F below). **Home Assistant Add-on & PyPI (`pipx`)** (`v1.8.3`) and **Windows** (`.exe`) & **macOS** (`.dmg`) Desktop apps (`v1.8.4`) are scheduled on the [Roadmap](ROADMAP.md).

### Option A: 1-Line `docker run` (Recommended)

Run instantly from **Docker Hub** without needing to clone or compile locally:

```bash
docker run -d \
  --name eero-dashboard \
  -p 8085:8000 \
  -v $(pwd)/data:/app/data \
  -e TZ=Europe/Rome \
  --restart unless-stopped \
  enricoflammini/eero-dashboard:latest
```

### Option B: Docker Compose

```bash
# 1. Clone repository
git clone https://github.com/EnricoFlammini/Dashboard_EERO.git
cd Dashboard_EERO

# 2. Start container
docker compose up -d
```

Access the dashboard in your browser:
👉 **`http://localhost:8085`** (or your server's IP, e.g. `http://192.168.1.100:8085`).

### Option C: Synology NAS (Container Manager DSM 7.2+)

A ready-to-paste Compose template and setup guide tailored for Synology DSM 7.2+ Container Manager (no git clone required, Hyper Backup friendly, `EERO_RUNTIME=synology`, optional isolated Watchtower HTTP API sidecar):  
👉 Follow the [Synology Deployment Guide](deploy/synology/README.md) and use [`deploy/synology/docker-compose.yml`](deploy/synology/docker-compose.yml).

### Option D: Unraid Community Applications

Official Unraid CA template (`<Container version="2">`) pre-configured with WebUI port `8085`, persistent `/mnt/user/appdata/eero-dashboard` path, and `EERO_RUNTIME=unraid`:  
👉 See [`unraid/README.md`](unraid/README.md) and [`unraid/eero-dashboard.xml`](unraid/eero-dashboard.xml).

### Option E: Proxmox VE LXC (Community Scripts Layout)

Run inside a lightweight unprivileged Debian 12 LXC container without Docker (~60–90 MB RAM):  
👉 Follow [`deploy/proxmox/README.md`](deploy/proxmox/README.md) (`ct/eero-dashboard.sh` and `install/eero-dashboard-install.sh`).

### Option F: Native Linux (`systemd`, Raspberry Pi OS, `.deb`, `.rpm`)

One-liner installer for Debian/Ubuntu/Raspberry Pi OS/Fedora/RHEL/Rocky/Alma with hardened `systemd` unit, plus `.deb` and `.rpm` build scripts:  
👉 Follow [`deploy/linux/README.md`](deploy/linux/README.md) (`install.sh`, `build-deb.sh`, `build-rpm.sh`).

> [!TIP]
> **🔄 Container Update & Browser Cache Notice:**
> When updating your container to a newer image version, static assets include cache-busting version strings (`?v=...`). If your browser has cached older JavaScript or CSS files, perform a hard reload (`Ctrl + F5` on Windows/Linux or `Cmd + Shift + R` on macOS) or clear your browser cache to ensure all new interface features load properly.

### Option G: Native macOS app (menu bar, preview)

Run the dashboard on your Mac with no Docker: a small menu-bar app with a status icon (green / yellow / red, three icon styles to choose from), its own window that fits your screen, zoom, *Launch at Login*, and an English / Italian interface that follows your Mac. Once you are signed in it starts quietly in the menu bar, with no window. Preview build, unsigned: build it with `desktop/macos/scripts/dev.sh install` and open `~/Applications/EeroDashboard.app`. **Full guide:** [docs/desktop-macos.md](docs/desktop-macos.md).

---

## 🔑 Authentication & Login Methods

1. **Local Administrator & RBAC Setup (v1.6.0):**
   - On first launch, an interactive **Setup Wizard** prompts you to configure your administrator username and secure password (zero default credentials!).
   - Alternatively, supply `ADMIN_USER` and `ADMIN_PASSWORD` in your Docker environment variables for unattended / headless automated deployment.
   - Built-in multi-user Role-Based Access Control (`Admin`, `Operator`, `Viewer`) with granular permission matrices.
2. **2FA OTP Login with eero Cloud (Recommended):**
   - Open the web interface at `http://localhost:8085`.
   - Enter your email address or phone number associated with your eero account (e.g. `+1234567890` or `user@example.com`).
   - Click **"Send OTP Code"** and type the 6-digit verification code received via SMS/Email.
   - The session token is securely saved to `./data/session.json` (mode `0600`) and automatically restored across container restarts.
3. **Demo Mode:**
   - Click **"✨ Try Demo Mode"** on the login screen or set `DEMO_MODE=true` in `.env` to explore with simulated realistic mesh data.

---

## 🧭 Using the dashboard

1. **Log in.** Open the dashboard, sign in with the email or phone number of your eero account and enter the 6-digit code. No account handy? Choose **Try Demo Mode** to explore with simulated data.
2. **Dashboard:** the health of your network at a glance, your eero units and the devices connected to them.
3. **Devices:** search and filter every device; click one to rename it, pause it (for a set time), reserve its IP address or add a port forward.
4. **Profiles:** pause a whole family profile, or set schedules.
5. **Guests:** turn guest Wi-Fi on or off, show its QR code, or set it to switch off by itself after a few hours.
6. **Speed test and quality analytics:** run a test, see the history, and spot weak Wi-Fi signal.
7. **Settings:** alerts and automations (including quiet hours), users and roles, backup and export, updates, and the language.

On a Mac you can use the [native menu bar app](docs/desktop-macos.md) instead of a browser: a green, yellow or red badge on its icon tells you at a glance whether everything is fine.

---

## 📚 More documentation

| I want to… | Go to |
|---|---|
| see **every feature** | [Key features](docs/reference.md#features) |
| configure it (**environment variables**) | [Environment variables](docs/reference.md#environment-variables) |
| back up or move my data | [Data persistence & backup](docs/reference.md#data-backup) |
| use the **REST API** or **webhooks** | [Webhooks & REST API](docs/reference.md#api-webhooks) |
| connect **AdGuard Home / Pi-hole** | [DNS integration](docs/reference.md#dns-integration) |
| run it from source or contribute | [Local development](docs/reference.md#local-development) |
| use the **Mac app** | [Native macOS app](docs/desktop-macos.md) |

---

## 🤖 Acknowledgements & AI Assistance

This project stands on the shoulders of the open-source networking community and modern development tools:
* **AI-Assisted Development:** Designed and built with the assistance of advanced AI coding tools (Google DeepMind / Antigravity Agentic AI) for rapid prototyping, architecture refinement, UI design, and bilingual localization, curated and maintained by **Enrico Flammini**.
* **[`343max/eero-client`](https://github.com/343max/eero-client):** The foundational pioneer library for reverse-engineering and exploring the private eero cloud REST API.
* **[Home Assistant Community](https://github.com/home-assistant/core):** For valuable historical insights into eero authentication flows, device tracker models, and API stability.
* **[AdGuard Home](https://github.com/AdguardTeam/AdGuardHome) & [Pi-hole](https://github.com/pi-hole/pi-hole):** For inspiring clean local DNS resolution and client discovery patterns.

### 🏆 Community Hall of Fame & Special Thanks
A heartfelt thank you to the open-source contributors and community members whose testing, issue reports, and technical insights shaped this suite:
* **[@jpatchMC](https://github.com/jpatchMC):** Multi-DNS Sync, Intelligent Address Pruning, dual-stack IPv6 discovery & instant search (#43), Reverse Client Enrichment IPv6 ULA (#57, #65), 100% Offline-First Local Asset Bundling (#58), and native Linux `systemd` / `.deb` / `.rpm` packaging request (#122).
* **[@carbones73](https://github.com/carbones73):** Security hardening (4 GHSA Advisories: CORS/CSRF middleware, Wi-Fi password masking, API docs access toggle & `0600` permissions on `session.json`), strict hardware telemetry without synthetic fallbacks, 5 GHz UNII-3 vs 6 GHz radio spectrum accuracy, and deterministic primary gateway election (#47–#53).
* **[@Hatton920](https://github.com/Hatton920):** Interactive Network Health Score breakdown & penalty engine, PHY link speed metrics, rebooting vs offline node detection, speedtest sanitization, and mobile Settings drawer bug report (#14, #15, #34, #35, #41, #158).
* **[@DannyFeliz](https://github.com/DannyFeliz):** Responsive UI layouts, frequency filters, "Recently Joined" device sorting, emerald pulsing "NEW" badges (#60), and 1Password-safe local login modal fix (#142).
* **[@WillFulmer](https://github.com/WillFulmer):** Universal Wi-Fi Alliance QR codes for open guest networks (`T:nopass`) (#63) and multi-channel Daily Digest delivery transparency (#64).
* **[@jonmacdonald](https://github.com/jonmacdonald):** SQLite concurrency & lock contention resolution via write locks and 60s busy timeout (#62), and primary gateway switch reconciliation (#26).
* **[@jimcampbell100](https://github.com/jimcampbell100):** Inspiration for Multi-Network Fleet Management (#22).
* **[@stevehoek](https://github.com/stevehoek):** Multi-network switching, English localization of Telegram Daily Digest (#37, #38), daily digest restart idempotency verification (#70), homelab iframe embedding & maintenance overlay requests (#116, #117), and root-cause diagnosis of forced Compose DNS resolvers (#153).
* **[@todddube](https://github.com/todddube):** Devices Card View, editable details & official eero product images (#107), responsive Devices toolbar & sidebar enhancements (#138), startup/SQLite maintenance overlay (#139), public WAN IP & Double-NAT/CGNAT detection (#140, #146), homelab `FRAME_ANCESTORS` iframe embedding (#147), stale session cookie & Bearer auth consistency fix (#148), Echo Built-in save refresh & static frontend method check (#149, #150), Guest Wi-Fi separation & MQTT sensor / widget summary API / Compose DNS opt-in fix / Esc dialog & demo node fixes (#155), native eero settings, rules hub, wiring & ports, transfer, Thread, mesh client constellation & sidebar usability (#157), Synology DSM 7.2+ Container Manager deployment & Task Scheduler auto-update guide (#66, #141), full translation parity (#78, #79, #94, #95), and configurable daily digest hour (#70).
* **[@onefish2](https://github.com/onefish2):** LAN IPv4 subnet prioritization for multi-address container hosts and intelligent Pi-hole v6 stale record pruning (#72).
* **[@tekzer0](https://github.com/tekzer0):** Robust account network discovery, `EERO_NETWORK_ID` env fallback, and zero-network resilience (#69).
* **[@mrtekkid](https://github.com/mrtekkid):** Multi-tier selective data compaction, timestamp expression indexes, and universal bitrate parsing (#73).
* **[@XprofQ](https://github.com/XprofQ):** Identification of WAN bufferbloat reporting bug and duration unit localization suggestions (#71).
* **[@SecurityJon](https://github.com/SecurityJon):** Pi-hole v6 App Password session permission verification & read-only detection (#132), unmanaged custom local DNS record preservation during sync (#134), custom device nickname resolution in Top Bandwidth Hogs (#133), client download/upload direction verification (#144), and Guest / Home network separation feature request & testing (#131).
* **[@lnlyssg](https://github.com/lnlyssg):** Feature request and design feedback for native eero settings (SQM, UPnP, WPA3, IPv6, Thread), centralized port forwarding hub, and dedicated Profiles management (#152).
* **[@markharrison](https://github.com/markharrison):** Amazon Echo "eero Built-in" extender node discovery, standby resolution & manual persistence toggle (#96, #135), and Home Assistant MQTT offline tracker & live telemetry enhancements (#92, #104).
* **[@rvs007](https://github.com/rvs007):** Pushover & Discord notification UI controls (#100), Unraid Community Applications template request (#120), traffic direction anomaly reporting (#144), and Wi-Fi radio telemetry proposal (#145).
* **[@Huyvux12](https://github.com/Huyvux12):** Resilient `counter_delta()` bandwidth counter calculation preventing telemetry jitter from triggering false counter resets (#136, #137).
* **[@RowdyAtl](https://github.com/RowdyAtl):** Telemetry counter jitter/reset discovery (#136), 24h Top Bandwidth Hogs `counter_delta()` & period-delta ranking analysis, `< 1 KB` filter feedback, and empirical client-perspective DL/UL direction verification (#151).
* **[@mcaptur](https://github.com/mcaptur):** Root-cause analysis & regression matrix for multi-gigabit (> 2 Gbps) WAN speed test persistence and explicit `is_demo` data provenance (#154).
* **Bug Hunters & Testers:** Shoutout to **@BaRaD5** (local DNS caching, Public WAN IP & Bridge Mode stale DNS #115, Proxmox VE Community LXC script #119), **@davidpshaw** (Amazon OAuth2 PKCE #93), **@le0-o0o** (IPv6 firewall & Ntfy #90), **@ncolon** & **@tef67** (Bridge Mode gateway election #105, #129), **@richlilly2004** (Pi-hole RFC 1123 #83 & Apprise PR #111), **@phutmacher** (gateway election), **@txrangersxx** (network ID resolver), **@nextlevel2023** (Amazon login UX), and **u/djbills** on Reddit (Docker Hub tag isolation).

---

<a name="italiano"></a>
# 🇮🇹 Documentazione in Italiano

Dashboard web e suite di gestione containerizzata per reti mesh Wi-Fi **Amazon eero**. Offre telemetria autentica hardware, monitoraggio in tempo reale, prenotazioni IP statici DHCP con risoluzione automatica dei conflitti, gestione regole di port forwarding, storico misurazioni speed test, generazione dinamica di QR Code per rete ospiti, modalità gaming low-latency e manuale integrato.

<p align="center">
  <img src="docs/screenshots/dashboard_overview.png" alt="Panoramica eero Dashboard" width="100%" style="border-radius: 12px; box-shadow: 0 10px 30px rgba(0,0,0,0.5);" />
</p>

---

**In breve:** topologia mesh in tempo reale e traffico per dispositivo · pausa di dispositivi e profili (con timer) · Wi-Fi ospiti con QR e spegnimento automatico · prenotazioni DHCP e port forwarding · storico speed test · avvisi verso molti servizi · sincronizzazione AdGuard Home / Pi-hole · 9 lingue · gira in Docker, su NAS, su Linux o come app nativa per Mac (anteprima). [Elenco completo →](docs/reference.md#riferimento-italiano)


---

## 📸 Galleria Screenshot (v1.8.0)

<div align="center">

| 🌐 Panoramica Dashboard & Topologia Mesh (Client Constellation) | 💻 Tabella Dispositivi, Badge Guest & Segnale |
| :---: | :---: |
| <img src="docs/screenshots/dashboard_overview.png" width="480" /> | <img src="docs/screenshots/devices_management.png" width="480" /> |

| 🔌 Cablaggio, Velocità Porte Ethernet & LLDP | 📊 Trasferimento Dati, Thread/Matter & Guest Wi-Fi |
| :---: | :---: |
| <img src="docs/screenshots/wiring_ports_overview.png" width="480" /> | <img src="docs/screenshots/data_transfer_thread_guest.png" width="480" /> |

| ⚙️ Impostazioni Native eero & Funzionalità | 🔔 Notifiche Multicanale & Apprise (100+ Servizi) |
| :---: | :---: |
| <img src="docs/screenshots/eero_network_settings.png" width="480" /> | <img src="docs/screenshots/automations_dns_docker.png" width="480" /> |

| ⚡ Speed Test, Storico & Valutazione Bufferbloat | 📶 Qualità Segnale Wi-Fi & Analisi Spettro |
| :---: | :---: |
| <img src="docs/screenshots/speedtest_analytics.png" width="480" /> | <img src="docs/screenshots/speedtest_signal_quality.png" width="480" /> |

| 📖 Manuale Tecnico Integrato a 2 Colonne | 🔧 Dettaglio Dispositivo, Metadati, IPv6 & Regole |
| :---: | :---: |
| <img src="docs/screenshots/manual_reader.png" width="480" /> | <img src="docs/screenshots/device_dhcp_modal.png" width="480" /> |

</div>

---

## 🚀 Avvio Rapido

> **📦 Oltre Docker (v1.8.x):** I pacchetti e template per **Linux nativo** (`systemd` / `.deb` / `.rpm`), **Proxmox VE LXC**, **Unraid CA** e **Synology DSM 7.2+** sono inclusi nella **`v1.8.2`** (Opzioni C–F qui sotto). L'**Add-on Home Assistant & PyPI (`pipx`)** (`v1.8.3`) e le app Desktop **Windows** (`.exe`) e **macOS** (`.dmg`) (`v1.8.4`) restano pianificati nella [Roadmap](ROADMAP.md).

### Opzione A: Comando Diretto `docker run` (Consigliato)

Esegui immediatamente l'immagine ufficiale da **Docker Hub** senza dover clonare o compilare il codice:

```bash
docker run -d \
  --name eero-dashboard \
  -p 8085:8000 \
  -v $(pwd)/data:/app/data \
  -e TZ=Europe/Rome \
  --restart unless-stopped \
  enricoflammini/eero-dashboard:latest
```

### Opzione B: Docker Compose

```bash
# 1. Clona il repository
git clone https://github.com/EnricoFlammini/Dashboard_EERO.git
cd Dashboard_EERO

# 2. Avvia il container
docker compose up -d
```

Accedi alla dashboard dal browser:
👉 **`http://localhost:8085`** (o l'IP del tuo server Linux/NAS, es. `http://192.168.1.100:8085`).

### Opzione C: NAS Synology (Container Manager DSM 7.2+)

Template Docker Compose preconfigurato e guida passo-passo per Synology DSM 7.2+ Container Manager (nessuna clonazione Git necessaria, compatibile con Hyper Backup, `EERO_RUNTIME=synology` e sidecar opzionale Watchtower HTTP API):  
👉 Consulta la [Guida di Installazione Synology](deploy/synology/README.md) e il template [`deploy/synology/docker-compose.yml`](deploy/synology/docker-compose.yml).

### Opzione D: Unraid Community Applications

Template ufficiale Unraid CA (`<Container version="2">`) preconfigurato con porta WebUI `8085`, percorso dati `/mnt/user/appdata/eero-dashboard` e `EERO_RUNTIME=unraid`:  
👉 Consulta [`unraid/README.md`](unraid/README.md) e [`unraid/eero-dashboard.xml`](unraid/eero-dashboard.xml).

### Opzione E: Proxmox VE LXC (Schema Community Scripts)

Esecuzione in un container LXC Debian 12 unprivileged senza Docker (~60–90 MB RAM):  
👉 Consulta [`deploy/proxmox/README.md`](deploy/proxmox/README.md) (`ct/eero-dashboard.sh` e `install/eero-dashboard-install.sh`).

### Opzione F: Linux Nativo (`systemd`, Raspberry Pi OS, `.deb`, `.rpm`)

Installer one-liner per Debian/Ubuntu/Raspberry Pi OS/Fedora/RHEL/Rocky/Alma con unit `systemd` hardened e script di build `.deb` / `.rpm`:  
👉 Consulta [`deploy/linux/README.md`](deploy/linux/README.md) (`install.sh`, `build-deb.sh`, `build-rpm.sh`).

> [!TIP]
> **🔄 Nota sull'Aggiornamento del Container & Cache Browser:**
> Quando aggiorni il container a una nuova versione dell'immagine, i file statici includono automaticamente query string di versione (`?v=...`) per il cache-busting. Tuttavia, se il tuo browser mantiene file JavaScript o CSS memorizzati nella cache locale precedente, esegui un ricaricamento forzato (`Ctrl + F5` su Windows/Linux o `Cmd + Shift + R` su macOS) oppure svuota la cache del browser per assicurarti che tutte le nuove funzionalità grafiche vengano caricate correttamente.

### Opzione G: App nativa macOS (barra dei menu, anteprima)

Esegui la dashboard sul tuo Mac senza Docker: una piccola app nella barra dei menu con icona di stato (verde / gialla / rossa), finestra propria che si adatta allo schermo, zoom, *Avvio al login*, tre stili di icona a scelta e interfaccia in inglese / italiano che segue la lingua del Mac. Dopo l'accesso parte in silenzio nella barra dei menu, senza finestra. Versione di anteprima, non firmata: compilala con `desktop/macos/scripts/dev.sh install` e apri `~/Applications/EeroDashboard.app`. **Guida completa (in inglese):** [docs/desktop-macos.md](docs/desktop-macos.md).

---

## 🔑 Modalità di Accesso & Autenticazione
 
1. **Configurazione Amministratore Locale & Ruoli RBAC (v1.6.0):**
   - Al primo accesso, un **Setup Wizard** interattivo guida l'utente nella configurazione sicura dell'account amministratore (zero credenziali preimpostate di default!).
   - In alternativa, è possibile impostare `ADMIN_USER` e `ADMIN_PASSWORD` come variabili d'ambiente Docker per deployment automatizzati o headless.
   - Gestione multi-utente con ruoli differenziati (`Admin`, `Operator`, `Viewer`) e permessi granulari.
2. **Accesso Guidato 2FA OTP Cloud eero (Consigliato):**
   - Apri la schermata iniziale all'indirizzo `http://localhost:8085`.
   - Inserisci l'email o il numero di telefono associato al tuo account eero (es. `+393401234567` o `mario.rossi@email.com`).
   - Clicca su **"Invia Codice OTP"** ed inserisci il codice a 6 cifre ricevuto via SMS o Email.
   - Il token verificato viene salvato in `./data/session.json` (permessi `0600`) e ripristinato automaticamente ad ogni riavvio del container.
3. **Modalità Demo:**
   - Clicca su **"✨ Prova Subito con la Modalità Demo"** nella schermata di login o imposta `DEMO_MODE=true` nel file `.env`.

---

## 🧭 Come si usa la dashboard

1. **Accedi.** Apri la dashboard, entra con l'email o il numero di telefono del tuo account eero e inserisci il codice a 6 cifre. Non hai l'account sotto mano? Scegli **Prova la Modalità Demo** per esplorare con dati simulati.
2. **Dashboard:** lo stato di salute della rete a colpo d'occhio, le tue unità eero e i dispositivi collegati.
3. **Dispositivi:** cerca e filtra ogni dispositivo; cliccane uno per rinominarlo, metterlo in pausa (per un tempo stabilito), riservare il suo indirizzo IP o aggiungere un port forward.
4. **Profili:** metti in pausa un intero profilo familiare, oppure imposta degli orari.
5. **Ospiti:** attiva o disattiva il Wi-Fi ospiti, mostra il suo codice QR, oppure fallo spegnere da solo dopo qualche ora.
6. **Speed test e analisi della qualità:** esegui un test, guarda lo storico e individua i segnali Wi-Fi deboli.
7. **Impostazioni:** avvisi e automazioni (incluse le ore di silenzio), utenti e ruoli, backup ed esportazione, aggiornamenti e lingua.

Su Mac puoi usare l'[app nativa nella barra dei menu](docs/desktop-macos.md) al posto del browser: un badge verde, giallo o rosso sull'icona indica a colpo d'occhio se tutto va bene.

---

## 📚 Altra documentazione

Funzionalità complete, variabili d'ambiente, backup, API REST, webhook, integrazione DNS e sviluppo: consulta il **[riferimento completo](docs/reference.md#riferimento-italiano)**. App per Mac: [guida](docs/desktop-macos.md).

---

## 🤖 Fonti, Riconoscimenti & Sviluppo Assistito da AI

Questo progetto si basa e si ispira al lavoro pionieristico della community open-source e dell'home automation:
* **Sviluppo Assistito da AI:** Progettato e realizzato con l'ausilio di strumenti avanzati di intelligenza artificiale (Google DeepMind / Antigravity) per l'ingegneria del software, il design dell'interfaccia e la localizzazione bilingue, curato e mantenuto da **Enrico Flammini**.
* **[`343max/eero-client`](https://github.com/343max/eero-client):** La libreria di riferimento originaria per il reverse-engineering e l'esplorazione delle REST API private del cloud eero.
* **[Home Assistant Community](https://github.com/home-assistant/core):** Per gli studi approfonditi sui flussi di autenticazione 2FA e la stabilità delle chiamate di telemetria.
* **[AdGuard Home](https://github.com/AdguardTeam/AdGuardHome) & [Pi-hole](https://github.com/pi-hole/pi-hole):** Per gli standard e l'ispirazione nella gestione della risoluzione DNS locale e mappatura host.

### 🏆 Ringraziamenti Speciali & Community Hall of Fame
Un ringraziamento sincero a tutti gli utenti e contributori open-source che con issue, test e proposte hanno reso possibile l'evoluzione della suite:
* **[@jpatchMC](https://github.com/jpatchMC):** Multi-DNS Sync, Intelligent Address Pruning, visibilità e ricerca indirizzi IPv6 (#43), Reverse Client Enrichment IPv6 ULA (#57, #65), Architettura 100% Offline-First con Asset Locali (#58) e richiesta installer nativo Linux `systemd` / `.deb` / `.rpm` (#122).
* **[@carbones73](https://github.com/carbones73):** Hardening di sicurezza (6 Security Advisories GHSA: protezione CORS/CSRF, sanitizzazione credenziali Wi-Fi, controllo API docs, permessi `0600` su `session.json`, autorizzazione endpoint Multi-DNS ed esfiltrazione credenziali [GHSA-4qpq-c8xj-jr4r], verifica sicura certificati TLS su connessioni DNS [GHSA-h2mh-hfmh-rgg9]), telemetria rigorosa senza fallback sintetici, accuratezza radio 5 GHz UNII-3 vs 6 GHz ed elezione deterministica Primary Gateway (#47–#53).
* **[@Hatton920](https://github.com/Hatton920):** Diagnostica interattiva a 4 pilastri dell'Health Score, velocità link PHY, rilevamento nodi in reboot vs offline, sanitizzazione speedtest e segnalazione bug menu Impostazioni mobile (#14, #15, #34, #35, #41, #158).
* **[@DannyFeliz](https://github.com/DannyFeliz):** Ottimizzazioni layout responsive mobile/tablet, filtri frequenze radio, ordinamento "Recently Joined", badge "NEW" (#60) e fix chiusura modale login con 1Password (#142).
* **[@WillFulmer](https://github.com/WillFulmer):** Generazione QR Code standard Wi-Fi per reti ospiti aperte senza password (`T:nopass`) (#63) e trasparenza canali di recapito Daily Digest (#64).
* **[@jonmacdonald](https://github.com/jonmacdonald):** Risoluzione lock contention SQLite e concorrenza con busy timeout a 60s (#62) e riconciliazione switch gateway in topologie complesse (#26).
* **[@jimcampbell100](https://github.com/jimcampbell100):** Ispiratore del Multi-Network Fleet Management (#22).
* **[@stevehoek](https://github.com/stevehoek):** Switch multi-rete (#37), localizzazione inglese del Telegram Daily Digest (#38), verifica dell'idempotenza del digest ai riavvii (#70), richieste embed iframe homelab e overlay manutenzione (#116, #117) e diagnosi della causa radice dei DNS forzati nei file compose (#153).
* **[@todddube](https://github.com/todddube):** Vista a Schede Dispositivi, dettagli modificabili & immagini ufficiali hardware eero (#107), toolbar Dispositivi responsive & miglioramenti sidebar (#138), overlay di manutenzione avvio/SQLite (#139), IP pubblico WAN & rilevamento Double-NAT/CGNAT (#140, #146), embed iframe homelab `FRAME_ANCESTORS` (#147), gestione cookie di sessione scaduti e consistenza Bearer auth (#148), fix salvataggio toggle Echo Built-in & controllo statico metodi frontend (#149, #150), separazione rete Ospiti, sensore MQTT, API widget homelab, DNS compose opt-in, chiusura `Esc` e fix mapping nodi demo (#155), impostazioni native eero, hub regole, cablaggio e porte, trasferimento dati, Thread, client constellation e usabilità sidebar (#157), guida ufficiale e aggiornamenti automatici via Task Scheduler per Synology DSM 7.2+ (#66, #141), parità completa delle traduzioni (#78, #79, #94, #95) e orario personalizzato Daily Digest (#70).
* **[@onefish2](https://github.com/onefish2):** Prioritizzazione IPv4 Subnet LAN per host container multi-indirizzo e pruning intelligente dei record DNS obsoleti per Pi-hole v6 (#72).
* **[@tekzer0](https://github.com/tekzer0):** Rilevamento account multi-rete eero resiliente, fallback su variabile d'ambiente `EERO_NETWORK_ID` e guida visiva a zero-reti (#69).
* **[@mrtekkid](https://github.com/mrtekkid):** Compattazione selettiva multi-tier per abbattimento del consumo CPU del Retention Worker, indici B-tree su espressioni temporali e parsing universale dei bitrate con unità di misura (#73).
* **[@XprofQ](https://github.com/XprofQ):** Segnalazione bug di visualizzazione Bufferbloat WAN e proposta di standardizzazione delle abbreviazioni di durata temporale (#71).
* **[@SecurityJon](https://github.com/SecurityJon):** Rilevamento permessi di sessione e gestione modalità read-only con App Password su Pi-hole v6 (#132), preservazione integrale dei record DNS locali personalizzati durante il sync (#134), risoluzione accurata dei nickname/nomi personalizzati nella panoramica Top Bandwidth Hogs (#133), verifica direzione download/upload client (#144) e proposta/test separazione rete Home vs Guest (#131).
* **[@lnlyssg](https://github.com/lnlyssg):** Proposta funzionale e feedback per impostazioni native eero (SQM, UPnP, WPA3, IPv6, Thread), hub centralizzato port forwarding e vista dedicata Profili (#152).
* **[@markharrison](https://github.com/markharrison):** Rilevamento nodi extender Amazon Echo "eero Built-in", risoluzione stato standby e toggle manuale di persistenza (#96, #135), più miglioramenti tracker offline e telemetria live MQTT Home Assistant (#92, #104).
* **[@rvs007](https://github.com/rvs007):** Controlli UI notifiche Pushover & Discord (#100), richiesta template Unraid Community Applications (#120), segnalazione anomalie direzionali traffico (#144) e proposta telemetria radio Wi-Fi per nodo (#145).
* **[@Huyvux12](https://github.com/Huyvux12):** Calcolo delta resiliente `counter_delta()` dei contatori di traffico per impedire che il jitter di telemetria causi falsi reset dei consumi (#136, #137).
* **[@RowdyAtl](https://github.com/RowdyAtl):** Scoperta del jitter/falsi reset nei contatori di traffico (#136), analisi del calcolo `counter_delta()` su 24h, ranking per delta di periodo, filtro `< 1 KB` e verifica empirica della direzione Download/Upload lato client (#151).
* **[@mcaptur](https://github.com/mcaptur):** Analisi causa radice e matrice di regressione per la persistenza degli speed test WAN multi-gigabit (> 2 Gbps) con provenienza esplicita `is_demo` (#154).
* **Bug Hunter & Tester:** Un ringraziamento speciale a **@BaRaD5** (caching query DNS, IP pubblico WAN & DNS stantii in Bridge Mode #115, script LXC Proxmox VE Community #119), **@davidpshaw** (login Amazon OAuth2 PKCE #93), **@le0-o0o** (firewall IPv6 e Ntfy #90), **@ncolon** e **@tef67** (elezione gateway Bridge Mode #105, #129), **@richlilly2004** (Pi-hole RFC 1123 #83 & PR Apprise #111), **@phutmacher** (elezione primary gateway), **@txrangersxx** (network ID resolver), **@nextlevel2023** (feedback login Amazon) e **u/djbills** su Reddit (isolamento tag Docker Hub).

---

## 📄 Licenza / License

Distribuito sotto licenza **MIT**. Consulta il file [LICENSE](LICENSE) per i dettagli completi.  
Copyright (c) 2026 Enrico Flammini.
