# Credits & community

Acknowledgements, AI assistance and the community hall of fame.

> **Lingua:** [🇬🇧 English](#english) | [🇮🇹 Italiano](#italiano)  ·  [← README](../README.md)

---

<a name="english"></a>
# 🇬🇧 Credits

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
# 🇮🇹 Riconoscimenti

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
