# Credits & community

Acknowledgements, AI assistance and the community hall of fame.

[← README](../README.md)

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
* **[@carbones73](https://github.com/carbones73):** Security hardening (6 GHSA Advisories: CORS/CSRF middleware, Wi-Fi password masking, API docs access toggle, `0600` permissions on `session.json`, Multi-DNS endpoint authorization & credential exfiltration [GHSA-4qpq-c8xj-jr4r], TLS certificate verification on DNS connections [GHSA-h2mh-hfmh-rgg9]), strict hardware telemetry without synthetic fallbacks, 5 GHz UNII-3 vs 6 GHz radio spectrum accuracy, and deterministic primary gateway election (#47–#53).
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
