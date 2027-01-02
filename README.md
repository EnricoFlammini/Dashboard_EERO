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

## 🌟 Key Features

* **⌨️ Ctrl+K Search, Find My eero, NextDNS & pipx (v1.8.3 - Issues #124, #125, #164, #165):** Search and quick actions from anywhere with Ctrl+K / Cmd+K, a **Find** button that blinks a node's light, scheduled reboots skipped during eeroOS updates, device names synced to NextDNS Rewrites, and installation as a Python package with `pipx`.
* **🌐 Internet Outage Log, Pi-hole Clean-up, Sign-in Length & Home Assistant App (v1.8.3 - Issues #99, #123, #163, #198, #220):** Local outage checks with history and export (`OUTAGE_CHECK_TARGETS`), automatic removal of the obsolete Pi-hole records the dashboard created, "Stay signed in" for 7, 30, 90 or 365 days, reverse proxy subpaths (`X-Forwarded-Prefix`) and an experimental Home Assistant app ([`deploy/home-assistant`](deploy/home-assistant/README.md)), eero cloud call counters in Logs, and notifications that fit phone screens.
* **🗄️ NAS, Proxmox VE, Native Linux, Guest Timer, Timed Pauses & Quiet Hours (v1.8.2 - Issues #119, #120, #121, #122, #182, #198, #203):**
  - **Multi-Platform Deployment Ecosystem (#119–#122):** Ready-to-use `community-scripts/ProxmoxVE` LXC scripts (`deploy/proxmox/`), Unraid template (`unraid/eero-dashboard.xml`), `EERO_RUNTIME=synology` with optional isolated Watchtower HTTP API sidecar (`deploy/synology/`), and native Linux `systemd` installer + `.deb`/`.rpm` packaging (`deploy/linux/`).
  - **Guest Wi-Fi Timer & Timed Pauses (SQLite-Persisted):** Server-side auto-off timer for Guest Wi-Fi (`1h`, `2h`, `4h`, `8h`, `Until 10:00`) via `POST /api/network/guest/timer`, and timed pause with countdown (`30m`, `1h`, `2h`, `Until 07:00`, or custom up to 7 days) for individual devices (`POST /api/devices/{id}/pause`) and profiles (`POST /api/profiles/{id}/pause`), executed by the background poller even with the browser closed.
  - **Quiet Hours, eeroOS Update Alert Hold & 30-Day Notification Bell:** Configurable overnight quiet hours (with optional WAN-down bypass), automatic hold of `node_offline`/`cloud_unreachable`/`wan_down`/`mesh_warning` alerts during eeroOS firmware updates (`delivery_status`: `sent` | `held_quiet_hours` | `suppressed_update`), 30-day minimum retention on `alert_history`, `DELETE /api/automations/alerts`, `GET /api/automations/timers`, and a header notification bell dropdown across all 9 languages.
  - **Pauses & Profiles Confirmed by eero:** Pausing a device, creating a profile and assigning devices are now written to the eero cloud and checked against its answer; if eero does not confirm, the dashboard says so instead of showing a change that never happened.
  - **Also New:** Local sign-in that renews while in use (#198), collapsible port forward and DHCP reservation lists (#203), gateway ports that show every node behind a switch (#182), installer port choice, and 1-click updates fixed for Watchtower (`WATCHTOWER_TOKEN`, #121 - @todddube).
* **🖥️ Multi-Platform Core, `/kiosk` Mode, LED Brightness, `/profiles`, Guides & Amazon Device Icons (v1.8.1 - Issues #116, #118, #135, #152):**
  - **Core Multi-Platform Foundations (#118):** Centralized `app/paths.py` supporting PyInstaller frozen bundles (`sys._MEIPASS`) and OS-standard `DATA_DIR` defaults, plus runtime detection (`docker`, `kubernetes`, `synology`, `unraid`, `ha_addon`, `systemd`, `desktop`, `pypi`, `local`) on the Updates page.
  - **Compact `/kiosk` View & `WIDGET_TOKEN` (#116):** Lightweight `/kiosk` and `/widget` views (no sidebar, `?compact=1`, `?refresh=`, `?theme=`, `?lang=`, `?token=`) and optional read-only `WIDGET_TOKEN` scoped strictly to `/api/widget/summary` and `/metrics` when `REQUIRE_LOCAL_AUTH=true`.
  - **LED Brightness (0–100%), Dedicated `/profiles` & Amazon Product Icons (#135, #152):** Per-node and global LED brightness sliders via `resources.led_action` with in-place cache updates, dedicated `/profiles` management page, 12 transparent RGBA product images for recognizable Amazon Echo/Fire TV/Kindle/Ring devices, real `model_name` propagation, eero Built-in compatibility guard (`HTTP 400` on unsupported devices), step-by-step in-app guides, and a 17-chapter manual in 9 languages.
* **🧱 Clean Modular Architecture, Native eero Settings, Guest Network, Apprise & Homelab Widget (v1.8.0 Build 6 - PR #111, #147, #155, #157; Issues #116, #131, #152, #153, #154, #156, #158):**
  - **Modular Codebase:** Extracted demo fixtures into `app/services/demo_fixtures.py`, decomposed `eero_client` into domain mixins under `app/services/eero/`, split `index.html` into Jinja2 components/modals (`app/templates/`), and modularized `app/static/js/app.js` into domain modules under `app/static/js/modules/` with zero regressions.
  - **Native eero Settings, Rules Hub & UI Parity (PR #157 - #152):** Real `GET`/`PUT /api/network/settings` toggles (UPnP, Band Steering, WPA3, SQM, Thread, IPv6 upstream + read-only MLO, power saving, DNS mode, DDNS, temporary flags, backup internet, eero Plus), fixed `POST /api/network/advanced`, unified **Port forwards & DHCP reservations** hub, **Wiring & ports**, **Data transfer** (`GET /api/network/transfer`), sanitized read-only **Thread** (`GET /api/network/thread`), mesh **client constellation** dots, and collapsed/expanded sidebar improvements.
  - **Guest Network Separation & HA MQTT (PR #155 - #131):** Guest Wi-Fi dashboard card, Guest badges, `?category=guest` filter, mesh node guest counts, `eero Guest Clients` Home Assistant MQTT sensor, and `is_guest`/`network_type` device tracker attributes.
  - **Apprise Notifications, Multi-Gig Speed Tests, Homelab Widget & Polish (#111, #116, #153, #154, #156):** Universal `apprise` channel (`APPRISE_URLS`) for Teams/Slack/Google Chat/Gotify/100+ services, explicit `is_demo` speedtest provenance removing the 2 Gbps ceiling, `FRAME_ANCESTORS` CSP iframe embedding + zero-cloud-call `GET /api/widget/summary`, opt-in commented `dns:` blocks in all shipped compose files + 9-language FAQ, `Escape`-to-close dialogs, startup session guard, demo node mapping fix, and Prometheus `/metrics` alignment.
* **🌐 Public WAN IP, Double-NAT / CGNAT Detection, Bridge DNS Cleanup, Maintenance Overlay & Stale Cookie Resilience (v1.7.0 - Issues #115, #117, PR #139, PR #140, PR #146, PR #148):**
  - **True External WAN IP & Bridge DNS Suppression (#115, #146):** Automatic multi-provider HTTPS lookup (`GET /api/network/public-ip`, `PUBLIC_IP_LOOKUP=true`, cached 30 min) with per-network `eero_cloud` resolution and `lookup_error` diagnostics displaying the real public IPv4 address whenever it differs from eero's reported WAN IP (Double NAT RFC 1918, CGNAT `100.64.0.0/10`, or `null` WAN IP in Bridge Mode without fake `0.0.0.0` placeholders), while suppressing stale `dns.custom` servers in Bridge Mode and Automatic DNS mode.
  - **Startup & SQLite Repair Overlay + Stale Session Guard (#117, #148):** Reactive maintenance screen (`maintenance` state in `/api/health`) with auto-reload once ready, plus automatic Bearer token propagation on all same-origin `/api/` requests and stale `session_token` cookie cleanup so expired browser cookies never cause blank device views.
* **📊 Client-Side Traffic Direction, 24h `counter_delta()` Top Hogs & Counter Jitter Guard (v1.7.0 - Issues #133, #136, #144, #151, PR #137):**
  - **Client-Perspective Download / Upload & 24h Delta Ranking (#144, #151):** Maps eero client counters consistently (`rx_bytes` to client **Download** `download_bytes`, `tx_bytes` to client **Upload** `upload_bytes`) across real-time poller throughput, Top Bandwidth Hogs, Devices table/cards/sorting, and usage history summaries; walks 24h (`daily`) raw samples chronologically with `counter_delta()` using normalized ISO/SQLite timestamps, ranks and limits by period delta instead of lifetime counters, and filters `< 1 KB` idle devices on `/api/network/top-hogs`.
  - **Counter Jitter Resilience & Friendly Names (#133, #136):** Enriches Top Bandwidth Hogs with custom nicknames and treats only genuine large counter drops as hardware resets, preventing telemetry jitter spikes.
* **🌟 Simplified Basic Dashboard & Granular RBAC Permissions (v1.7.0):**
  - **Instant View Switcher:** Reactive toggle in the Overview header between the comprehensive **Advanced View** and a clean **Basic View** tailored for non-technical users, persisted in `localStorage` (defaulting to Basic View for Viewer roles).
  - **De-cluttered Essential Cards:** Streamlined WAN Status, Mesh Nodes count with visual health dots, Connected Clients, and Last Speed Test without technical distractions (hidden WAN/LAN IPs, subnets, DNS servers, and firmware OS).
  - **Large High-Definition Mesh Node Cards:** Enlarged 80×80 px official hardware images (`w-20 h-20`), dedicated Gateway / Echo Built-in badges, and hidden reboot controls.
  - **Interactive Quick Links:** Clickable WAN tile (opens Network Health modal) and Connected Clients tile / node client counters (opens Devices filtered by active status or node).
  - **Granular RBAC Permissions:** Added `action_toggle_demo` and `action_change_language` to the local user authorization catalog.
* **🗂️ Devices Card View, Responsive Toolbar, Editable Details & Clickable Home Cards (v1.7.0 - PR #107, PR #138, Issue #142):**
  - **List / Cards Toggle & Tablet Toolbar:** Compact 3–4 column live-animated device cards alongside the default table, responsive portrait/tablet toolbar keeping every control accessible, sidebar hover descriptions, 1Password-safe local login modal (`@mousedown.self`), clickable name/IP, inline profile assignment (`action_edit_devices`), icon-based category picker with Auto-detect reset, and immediate RAM cache refresh on save.
  - **Richer Dashboard Cards & eero Product Images:** Clickable WAN Status (health bar + IPv6 badge), Primary Gateway (subnet, firmware, mesh node dots), Connected Clients (6/5/2.4 GHz + wired split), Last Speed Test (ping, bufferbloat grade, sparkline), and official eero product images next to each mesh node on Home.
* **🔑 Native Amazon OAuth2 / PKCE Login (v1.7.0 - Issue #93):** Native OpenID/PKCE (`S256`) login flow via `device_auth_access` (`GET /api/auth/amazon/login-url`, `POST /api/auth/amazon/exchange`) with immediate localized 3-step instructions inside the login modal, alongside classic Email/SMS OTP.
* **🔊 Amazon Echo "eero Built-in" Nodes & Bridge Mode Gateway Election (v1.7.0 - Issues #96, #105, #129, #135, PR #149, PR #150):**
  - **Echo Built-in Extenders (#96, #135, #149, #150):** Automatic synthesis of virtual Amazon Echo extender nodes (`reconcile_echo_extender_nodes`) with `eero Built-in` badge, accurate standby/station resolution, persistent manual toggle (`🔊` `is_echo_builtin`) in Device Details with immediate Mesh Topology refresh on save (`fetchOverview`), Home Assistant presence tracker support (`home`), and hidden reboot button.
  - **Bridge Mode Primary Gateway (#105, #129):** Prioritizes `is_primary_node=True` and `isPrimaryNode=True` alongside non-eero upstream WAN LLDP neighbors (`has_upstream_wan_lldp=True`) when `gateway=False` in Bridge Mode, resolving primary node election across all-wired setups.
* **🛡️ Pi-hole v6 Read-Only Check, Custom Record Preservation, Custom/Split DNS & IPv4-First Resolver (v1.7.0 - Issues #98, #99, #132, #134):** Proactive Pi-hole v6 write-permission verification (`app_sudo` check for App Passwords), strict allowlist pruning preserving all manually created local DNS records and CNAMEs, single active IPv4 owner (`ip_owner`), IPv4-first (`AF_INET`) DNS cache ordering, native **Custom & Split DNS** resolver (`CUSTOM_DNS_SERVERS`, `CUSTOM_DNS_DOMAINS`), and preserved credentials unless a server URL changes.
* **🏠 Home Assistant MQTT, Live Telemetry Interval & Multi-Notifier Controls (v1.7.0 - Issues #90, #100, #101, #103, #104, #128):** Standardized `Mbit/s` WAN discovery unit, optional high-frequency **Live WAN Telemetry Interval** (`MQTT_LIVE_INTERVAL` / `live_interval`), `last_seen_connected` tracker attribute, 1000-device tracker cap, instant MQTT discovery republish on rename, automatic cleanup of forgotten/removed devices ("gone-away") via retained empty discovery payloads, and complete UI panels for Telegram, Webhook, Discord, Pushover, and native Ntfy.
* **🔒 Global `REQUIRE_LOCAL_AUTH` Enforcement & Security Hardening (v1.7.0 - GHSA-r5vj-jfjp-m88q):** Global `enforce_local_auth` middleware across all `/api/*` and `/metrics` routes when `REQUIRE_LOCAL_AUTH=true`, complete RBAC permission coverage across all endpoints, masked notification secrets (`••••••••`) on `GET /api/automations/notifications`, protocol-relative `//host` link blocking in Markdown, and trusted-proxy validation for `X-Forwarded-For`.
* **🚀 Multi-Gigabit (> 2 Gbps) WAN Speed Test Persistence & Explicit `is_demo` Provenance (v1.7.0 - Issue #154):** Removed the hardcoded 2,000 Mbps ceiling and broad ISP string filters from `speedtest_service.py`, `poller.py`, and `db.py` (`purge_all_mock_data()`, history, stats, ISP SLA analytics, and CSV/JSON exports), introducing an explicit `is_demo` provenance column on `speedtests` with idempotent migration.
* **🤖 AI Diagnostics, IPv6 Firewall, Placement Test, Guardian VPN & 9 Languages (v1.7.0 - Issues #86, #90, #102):** Streaming eero AI Diagnostic Assistant, Band Steering pre-check, IPv6 Firewall management, RF Placement Test, Guardian VPN toggle, serial node registration, 3-state theme selector (**Light / Dark / System** with native `<meta name="color-scheme" content="light dark">` + `colorScheme` sync), global `Ctrl+K` search, and 100% parity across 9 European languages (`en`, `it`, `fr`, `es`, `de`, `nl`, `pt`, `pl`, `el`).
* **📶 Signal Quality Live Fallback, Initial Discovery Guard & Alpine Select Binding (v1.7.0 - Issues #110, #112, #113):** Robust dBm parser (`_parse_rssi_dbm` / `parse_rssi_int`) for string/float/nested RSSI values (`"-78 dBm"`), live wireless cache fallback in `/api/metrics/signal/overview` and `/api/metrics/signal/history`, `asyncio.Lock()` + Demo Mode isolation in the poller so the first authenticated login never triggers false *"New Device"* alert storms, and explicit `:selected` binding on dynamic `x-for` `<select>` options (Daily Digest schedule hour & Signal Historian device selector).
* **🚀 Condensed Changelog & Interactive Update Decision Prompt (v1.6.2):**
  - **Dynamic Highlight Extraction:** Automated synthesis of local `changelog.md` or remote Docker Hub / GitHub Release notes into 4–8 clean, noise-free highlights via `extract_condensed_changelog` and dedicated REST endpoint `GET /api/system/update/changelog`.
  - **Actionable Update Proposal Banner:** An interactive Fluent card appears when a new version is detected (`v1.6.2 → vX.Y.Z`), showing key highlights with 3 direct options: *⚡ Proceed with Update* (1-click auto-install or copyable CLI command), *Full Release Notes & Details*, and *Remind me later* (session-based deferral via `sessionStorage`).
  - **Enhanced Update Modal & Settings:** Prominent condensed changelog display with smooth expandable full release notes toggle across both the update modal and the Settings > Updates tab.
* **🌐 Complete Frontend & Backend Localization Parity & i18n Architecture (v1.6.2 - PR #79, Issue #82):**
  - **100% Translation Parity:** Full catalog parity across the backend catalogs and the frontend `en.json` / `it.json` files, enforced by automated parity audit tests.
  - **Architectural Cleanup:** Pruned ~90 lines of dead regex-based health translators, dynamic viewer-language rendering for Network Health penalties (`affected_items_i18n`), and automatic test suite isolation via `tempfile.mkdtemp()`.
* **🛡️ RFC 1123 Hostname Sanitization & Clean Endpoint Polling (v1.6.2 - Issue #83):**
  - **Pi-hole v6 RFC 1123 Compliance:** Automatic sanitization of device hostnames containing parentheses or special characters (e.g. `Amazon Echo (G4)` -> `amazon-echo-g4.lan`), preventing bulk batch rejection on Pi-hole v6 `PATCH /api/config`.
  - **Silenced Redundant Probes:** Eliminated 404 error log spam by removing the deprecated `/port_forwards` polling request.
* **🦊 Firefox Compatibility & Resilient MQTT Configuration (v1.6.2 - Issues #80, #81):**
  - **Gecko Engine Rendering:** Removed problematic `<colgroup>` declarations, eliminating scroll flickering, blank rows, and collapsed columns on non-Chromium browsers like Firefox.
  - **MQTT Configuration Persistence:** Dual-payload REST schema and bidirectional parameter aliases (`discovery_prefix` / `homeassistant_prefix`) for rock-solid Home Assistant integration.
* **🔔 Resilient Webhook Alerts & Notification Isolation (v1.6.2 - Issue #85):**
  - **Safe Payload Serialization:** Recursive `_json_safe()` serialization preventing silent JSON encoding failures on complex event payloads, restoring instant `node_offline` and `new_device` alerts to Home Assistant webhooks.
  - **Channel Isolation & MAC Warmup:** Independent error boundaries per notification channel and SQLite-backed MAC address cache warmup on container startup.
* **🎨 UI/UX Polish, Compact Band/Channel & Truncated Device Names (v1.6.2 - Issue #84, PR #95):**
  - 11 targeted improvements including dynamic Fluent device category icons, 2-line clamp with hover tooltip `:title` on device names (`.device-col-name`), vertical stacking of Wi-Fi frequency bands directly over the channel number for space efficiency, `whitespace-nowrap` on WAN throughput, expanded Top Bandwidth Hogs filters (up to 30 nodes), and preserved original GitHub release notes.
* **🔒 TLS Certificate Error Diagnostics & Logging (v1.6.2 - Issue #89):**
  - Specific inspection and descriptive warning logging for `SSLCertVerificationError` (`CERTIFICATE_VERIFY_FAILED`, host mismatch, self-signed CA) across AdGuard Home, Pi-hole, and Technitium DNS sync, immediately guiding users toward certificate remediation.
* **🕒 Local Browser Timezone in System Logs & UTC Toggle (v1.6.2 - Issue #91):**
  - Automatic conversion and rendering of system log timestamps in the client browser's local timezone and active locale formatting (`it-IT` / `en-US`), with a one-click toggle in the log header to switch to UTC.
* **🧹 IPv6 ULA 7-Day Retention & Manual Pruning (v1.6.2 - Issue #88):**
  - Automated 7-day retention cleanup for discovered NDP / AdGuard ULA addresses, memory and UI capping to 5 most recent entries, and dedicated in-app *"Clear ULA"* button with confirmation toast in the device modal.
* **🏠 Home Assistant MQTT Device Tracker Offline State & Scalability (v1.6.2 - Issue #92):**
  - Automatic `not_home` presence state dispatched for disconnected or departed devices, tracking ceiling raised to 250 devices with non-blocking async pacing, and retained discovery config deduplication.
* **🛡️ Subnet-Aware IPv4 Prioritization & Pi-hole v6 Stale Record Pruning (v1.6.1 - Issue #72):**
  - **LAN Subnet Prioritization:** Multi-level scoring algorithm resolving multi-IP Linux and Docker host issues by prioritizing addresses belonging to the physical eero LAN subnet (e.g. `192.168.0.37`) while automatically deprioritizing virtual container bridge gateways (`172.17.0.1`, `172.24.0.1`, `10.88.0.1` ending in `.1`).
  - **Pi-hole v6 Intelligent Pruning:** Automatic removal of expired DHCP leases and obsolete IP mappings for managed hosts via atomic `PATCH /api/config` and Pi-hole v5 `customdns&action=delete`, while strictly preserving custom unmanaged DNS records.
  - **Per-Device Sync Toggle:** Dedicated `"Exclude from DNS Sync"` switch inside the device detail modal to omit specific hosts managed elsewhere.
* **🌐 Robust Network Discovery, EERO_NETWORK_ID Fallback & Zero-Network Guidance (v1.6.1 - Issue #69):** Universal parsing of eero API responses (arrays, dicts, single `network` keys or URLs), transparent fallback to configured `EERO_NETWORK_ID` for delegated or multi-network accounts, zero-network guidance banner with quick retry, and complete prevention of demo device leakage into live production databases.
* **📬 Daily Digest Restart Idempotency & Custom Dispatch Hour (v1.6.1 - Issue #70):** Persistent SQLite tracking of `last_daily_digest_date` in `app_settings` preventing duplicate notification spam on container restarts, paired with configurable `DAILY_DIGEST_HOUR` (0–23) and `TZ` support with a responsive time-picker UI.
* **⚡ Speed Test Bufferbloat Accuracy & Localized Duration Units (v1.6.1 - Issue #71):**
  - Direct client recognition of stored `bufferbloat_grade`, `ping_under_load`, and `bufferbloat_delta_ms` from SQLite and poller RAM cache, resolving `"n/a Non Disponibile"` reporting.
  - Fully bilingual localized bufferbloat grades (*Optimal*, *Very Good*, *Good*, *Fair*, *High Latency*, *Critical*, *Not Available* / *Ottimale*, *Molto Buono*, *Buono*, *Sufficiente*, *Latenza Elevata*, *Critico*, *Non Disponibile*).
  - Dynamic duration abbreviations in system log retention buttons (`7d`/`7gg`, `15d`/`15gg`, `1mo`/`1m`).
* **🚀 Multi-Tier Selective Compaction & Resilient Bitrate Parsing (v1.6.1 - Issue #73, #74):**
  - Selective retention engine processing only uncompacted hours, eliminating 99.4% recurring CPU overhead on large installations.
  - High-performance SQLite expression indexes on cleaned timestamps and universal `parse_bitrate_float()` handling units (`Mbps`, `MBit/s`, `Gbps`).
  - Database health integrity check endpoints (`/api/system/database/integrity`) and defragmented online hot backups via `VACUUM INTO` (`/api/system/database/backup`).
* **📦 100% Offline-First & Local Asset Bundling (v1.6.0 - Issue #58):** Completely independent from external CDNs. Vendor libraries (Tailwind, Alpine.js, Chart.js, Lucide Icons) and local WOFF2 typography fonts (*Inter* and *JetBrains Mono*) are self-hosted inside the container, ensuring seamless operation during ISP outages or in isolated air-gapped homelabs.
* **🔐 Local RBAC & Administrator Setup Wizard (v1.6.0):** Zero-default password policy with an interactive first-run administrator onboarding wizard. Features granular permission matrices (`Admin`, `Operator`, `Viewer`), session invalidation, and optional headless container provisioning via `ADMIN_USER` and `ADMIN_PASSWORD` environment variables.
* **🔍 Reverse Client Enrichment & IPv6 ULA Discovery (v1.6.0 - Issue #57, #65):** Bypasses eero L2 routing limits by discovering local IPv6 ULA addresses (`fd00::/8`) via active NDP resolution and AdGuard Home sync. Features dedicated `POST /api/network/enrichment/neighbors` ingestion API, **`ULA Enriched`** UI badges, and automated 30-day stale IP pruning.
* **🆕 "Recently Joined" Devices & "NEW" Badge (v1.6.0 - Issue #60):** Tracks network join history with persistent `first_seen` timestamps, 7-day/24h new device detection, dedicated "NEW" badges, and instant sorting/filtering for newly discovered mesh clients.
* **🛠️ SQLite Concurrency & Robustness (v1.6.0 - Issue #62):** Serialization write lock (`_write_lock`), 60s busy timeout, and sequential telemetry polling to eliminate SQLite concurrency errors and ensure 100% stable uptime.
* **📱 Open Guest Wi-Fi QR Codes (v1.6.0 - Issue #63):** Universal Wi-Fi Alliance `T:nopass` QR code generation for passwordless guest networks with contextual copy toasts.
* **🖥️ System Monitoring & Live Log Viewer Console (v1.6.0):** Zero-I/O in-memory ring buffer (1,000–10,000 records) paired with SQLite persistence, dynamic on-the-fly log level switching (`DEBUG` to `CRITICAL`), real-time auto-refreshing terminal console with color coding and instant text search, RFC-5424 raw log export, and safe two-step log purging.
* **🏠 Homelab & Home Automation Hub: MQTT & Home Assistant Discovery (v1.6.0):** Resilient async MQTT client (`aiomqtt`) with automatic exponential backoff reconnection, publishing real-time mesh node health, WAN throughput/latency, client statistics, and Home Assistant MQTT Auto-Discovery entities for effortless dashboard integration.
* **📈 Native Prometheus Metrics & Official Grafana Dashboard (v1.6.0):** Standard OpenMetrics endpoint (`/metrics` and `/api/metrics/prometheus`) exposing 15+ counters and gauges (health score, bandwidth, nodes, speedtest, clients by band) plus a pre-configured 13-panel Grafana dashboard (`deploy/grafana/eero_dashboard.json`).
* **🧩 Homelab Dashboard Widget & Kiosk View (#116):** `GET /api/widget/summary` returns one compact JSON (internet & cloud status, health score, current throughput, connected / guest / known clients, mesh nodes online, last speed test) for Homarr, Dashy, Glance or Homepage tiles, and `/kiosk` (alias `/widget`) renders an ultra-lightweight wall-display view (`?compact=1`, `?refresh=`, `?theme=`, `?lang=`, 9 languages). Served from RAM with zero cloud calls; when `REQUIRE_LOCAL_AUTH=true`, set optional read-only **`WIDGET_TOKEN`** (via `Authorization: Bearer`, `X-Widget-Token`, or `?token=`) to authenticate `/api/widget/summary` and `/metrics` without a user session.
* **⚙️ Native eero Settings, Rules Hub & UI Parity (PR #157, Issue #152 - @todddube):** `GET`/`PUT /api/network/settings` read and update UPnP, Band Steering, WPA3, SQM, Thread, and IPv6 upstream (plus read-only MLO, power saving, DNS mode, DDNS, temporary flags, backup internet, and eero Plus status; `POST /api/network/advanced` now applies real changes). Also adds a unified **Port forwards & DHCP reservations** hub under Settings > Controls & Guests, **Wiring & ports** (per-node link, speed, eero/LLDP neighbours), **Data transfer** (`GET /api/network/transfer`), read-only **Thread** status (`GET /api/network/thread`), mesh node **client constellation** dots, and collapsed/expanded sidebar improvements; see [docs/eero-ui-parity.md](docs/eero-ui-parity.md).
* **🗄️ Synology DSM 7.2+ Container Manager Template (PR #66):** Ready-to-paste [`docker-compose.yml`](deploy/synology/docker-compose.yml) designed for Synology Container Manager projects. Uses persistent `/volume1/docker/eero-dashboard/data` bind mount (Hyper Backup friendly) and safe update workflow via *Action → Build*. See the [Synology deployment guide](deploy/synology/README.md).
* **🔔 Multi-Channel Notification Dispatcher & Specialized Alerts (v1.6.0 - Issue #64):** Unified alerting dispatcher extended to **Discord Webhooks** (rich embeds with color severity) and **Pushover** (priority push alerts), featuring 4 intelligent specialized alarms: Low Wi-Fi Signal Threshold, ISP Speedtest Degradation, IP Conflict/Duplicate Lease, and Mesh Node Offline, with transparent delivery channels in the Daily Digest report.
* **📰 eeroOS Official Firmware Hub & AI Diagnostics (v1.6.0 - Issue #55, #56):** Firmware tracking via Zendesk & Reddit RSS, local fleet version comparison, bilingual natural-language network diagnostics, and Roaming Advisor for sticky clients.
* **🌐 Multi-Network Fleet Management & Dynamic Hot-Swap (v1.5.0 - Issue #22):** Multi-network eero account management with instant switching between different mesh networks/locations under the same user credentials. Features persistent network election across polling cycles (preventing automatic resets to default networks), instant in-memory cache invalidation, and an interactive Windows 11 Fluent header dropdown selector with real-time node and client counts. Includes dual simulated mesh networks in Demo Mode.
* **🧹 Intelligent Address Pruning & IPv6 Exclusions (v1.5.0 - Issue #31 & #30):** Automated reconciliation for AdGuard Home and multi-DNS synchronizers, safely pruning obsolete IP addresses and expired SLAAC IPv6 privacy leases while preserving hardware MACs, user CIDR subnet blocks, and custom domain aliases (`custom-alias.lan`). Includes per-instance toggles to prune stale IPs or drop IPv6 addresses completely.
* **📈 Device Data Usage Insights Suite & Top Bandwidth Hogs (v1.5.0):** Comprehensive activity monitoring per client device with time-range filtering (Last 24h, 7 Days, 30 Days) backed by optimized SQLite time-series storage (`device_usage_history`), dynamic Chart.js download/upload throughput graphs, sleep/roaming-resilient incremental delta calculation, contextual `?` help buttons, dedicated transparent estimation guidance modal, and a real-time "Top Bandwidth Hogs" dashboard card with 1-click drill-down into device analytics.
* **📊 Network Statistics, Mesh Load & ISP SLA Analytics (v1.5.0):** Dedicated analytics view featuring live frequency distribution (2.4/5/6 GHz & Wired), mesh node load balancing, client device categories, OUI hardware vendor recognition, 7d/30d ISP SLA line quality trends with dual-axis throughput/ping charts, dark distribution chart tooltips with device name previews, and an RFC 4180 CSV / structured JSON Data Export Center for client devices, speedtests, signal samples, and data usage.
* **🔒 Security Hardening & Vulnerability Remediation (v1.5.0 - 4 GHSA Advisories):** Comprehensive security protection including CORS/CSRF middleware with `CORS_ORIGINS`, automatic removal of Wi-Fi credentials from the public network overview, interactive Swagger/OpenAPI documentation toggle (`API_DOCS`), and `0600` owner-only file permissions on `session.json`.
* **🌐 Dual-Stack IPv6 Visibility & Instant Search (v1.5.0 - Issue #43):** Full visibility and instant search for both Global Unicast / SLAAC and Link-Local (`fe80::`) IPv6 addresses with 1-click clipboard copy, and unobtrusive device table badge.
* **🎨 Windows 11 Fluent Design & Dual Theme Engine (v1.4.0):** Native Windows 11 Mica & Acrylic materials, Segoe UI Variable font stack, refined layered borders and shadows, plus a 3-state header toggle (☀️ Light / 🌙 Dark / 💻 System Auto) with zero-flicker loading and real-time adaptive Chart.js themes.
* **📐 Collapsible Left Sidebar Navigation & Relocated Controls (v1.4.0):** Fluent-style vertical navigation sidebar replacing top horizontal tabs with smooth expanding (`256px` / `w-64`) and collapsing (`68px` / `w-[68px]`) animations, perfect 44x44px icon centering in collapsed mode, top-right device badge placement, `localStorage` state persistence, dedicated footer toggle buttons (`<<` / `>>`) plus header hamburger button, relocated quick controls (**Gaming Focus Mode** & **Demo Mode**), and a vibrant emerald green high-visibility indicator when Demo Mode is active.
* **❤️ Interactive Network Health Score Breakdown & Diagnostics (v1.4.0 - Issue #15):** Clickable radial health badge opening a comprehensive diagnostics modal based on 4 health pillars (**Mesh Topology & Nodes, WAN Gateway & Internet, Client Wi-Fi Signal Quality, Channel Distribution & Density**), tracking active point deductions/penalties with affected devices/nodes and actionable recommendations.
* **🛡️ Multi-Engine DNS Synchronizer Suite (v1.4.0):** Unified synchronizer supporting simultaneous heterogeneous instances (e.g. 2 AdGuard Home + 1 Pi-hole / Technitium) with per-instance testing and 1-click global sync.
* **🔄 1-Click Docker In-App Auto-Update & Version Checker (v1.4.0):** Continuous background and manual version checking against Docker Hub and GitHub Releases, animated update alert badge in the header, and 1-click in-app container update via Watchtower (`WATCHTOWER_URL` and `WATCHTOWER_TOKEN`), or assisted terminal commands.
* **📶 Wi-Fi Signal Quality & Mesh Coverage Analytics (v1.4.0):** Continuous SQLite recording (`device_signal_history`) of client RSSI levels (dBm), frequencies and PHY rates, household average signal score, interactive Chart.js time-series analysis (24h/7d), and a Weak Signal Watchlist with mesh repositioning suggestions.
* **🖥️ Certified Hardware Telemetry & Interactive Sorting:** Full client table with explicit frequency band badges (**2.4 GHz, 5 GHz, 6 GHz, Wired Ethernet**), wireless channels (`CH 11`, `CH 36`, etc.), eero Cloud User Profiles integration (`👤 [Profile Name]`), connected mesh node, RSSI signal strength (dBm), negotiated physical PHY rate, **Static IP vs Dynamic DHCP indicators**, **interactive column sorting (Name, IPv4, Node, Band, Signal, Status)**, and a **locked sticky header bar**.
* **🛡️ Native In-App Multi-Instance AdGuard Home Sync:** Dedicated visual configuration panel to seamlessly sync eero device nicknames, MAC addresses, official tags (`device_laptop`, `device_phone`, `device_pc`, `device_tv`, etc.), and static/dynamic IP leases directly to **one or multiple AdGuard Home DNS servers** (e.g. Primary and Secondary DNS) with automatic background synchronization.
* **⚙️ DHCP Reservations & Port Forwarding:** Dedicated device modals with custom nicknames (synced to eero cloud), categories, local documentation notes, favorite flags (⭐), **DHCP static IP reservations with reassignment support**, and integrated **Port Forwarding rule management** (WAN port -> LAN port, TCP/UDP).
* **🌍 Real-Time Multi-Language (i18n):** Interface in 9 languages (**English default, Italian, French, Spanish, German, Dutch, Portuguese, Polish, Greek**) with instant live switcher and permanent preference persistence.
* **⚡ Speed Test & Performance Analytics:** Manual and scheduled automated speed tests (e.g. every 12 hours) with historical charts (Download, Upload, Ping/Latency) and aggregate statistics.
* **📱 Dynamic Dual-Theme Guest Wi-Fi QR Code:** Scannable Wi-Fi QR Code generator (`WIFI:S:...;T:WPA;P:...;;`) with pure white background for Light Mode and dark slate for Dark Mode, instant theme synchronization, one-click enable/disable, and secure password generation.
* **🎮 One-Click Gaming Focus Mode:** Low-latency automation that temporarily pauses non-essential streaming/IoT devices to eliminate jitter during competitive gaming or video calls.
* **🔔 Telegram Bot, Webhook Alerts & Daily Digest:** Instant notifications on new unknown device connections (Intruder Alert) and offline mesh nodes, backed by a **persistent SQLite registry (`known_devices`)** ensuring zero duplicate alerts on container restarts, plus dedicated activation toggles and rich live daily digests.
* **📖 Interactive In-App User Manual & Changelog:** Fully searchable embedded documentation, release notes summary with GitHub link, and dedicated About & Open Source modal.
* **🛡️ Zero-Latency RAM Cache:** Asynchronous in-memory background poller eliminating eero API rate-limiting.
* **✨ Demo Mode Simulator:** Test and explore all dashboard features without real credentials.

---

## 🛠️ Tech Stack

* **Backend:** Python 3.12 (`python:3.12-alpine` Multi-Stage Build & Non-Root User), FastAPI >= 0.115, Uvicorn >= 0.32, Pydantic v2, `asyncio`.
* **HTTP Client:** `httpx` (async client for the eero REST API 2.2 and 2.3).
* **Storage:** Async SQLite with `aiosqlite` (WAL mode).
* **Frontend:** Semantic HTML5, Vanilla CSS / Tailwind CSS, Alpine.js (v3.14+), Chart.js (v4.4+).
* **Containerization:** Docker & Docker Compose (Multi-Arch `linux/amd64` & `linux/arm64`).

---

## 🚀 Quick Start

> **📦 Beyond Docker (v1.8.x):** Native **Linux** (`systemd` / `.deb` / `.rpm`), **Proxmox VE LXC**, **Unraid**, and **Synology DSM 7.2+** packages are included in **`v1.8.2`** (see Options C–F below). Unraid and Synology are in **beta**: reports are welcome on issues [#120](https://github.com/EnricoFlammini/Dashboard_EERO/issues/120) and [#121](https://github.com/EnricoFlammini/Dashboard_EERO/issues/121). The **Python package (`pipx`)** arrives with **`v1.8.3`** (Option G). **Home Assistant Add-on** (`v1.8.3`) and **Windows** (`.exe`) & **macOS** (`.dmg`) Desktop apps (`v1.8.4`) are planned in the [milestones](https://github.com/EnricoFlammini/Dashboard_EERO/milestones).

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

### Option C: Synology NAS (Container Manager DSM 7.2+, Beta)

A ready-to-paste Compose template and setup guide tailored for Synology DSM 7.2+ Container Manager (no git clone required, Hyper Backup friendly, `EERO_RUNTIME=synology`, optional isolated Watchtower HTTP API sidecar):  
👉 Follow the [Synology Deployment Guide](deploy/synology/README.md) and use [`deploy/synology/docker-compose.yml`](deploy/synology/docker-compose.yml).

### Option D: Unraid (Beta)

Unraid template pre-configured with WebUI port `8085`, persistent `/mnt/user/appdata/eero-dashboard` path, and `EERO_RUNTIME=unraid`. Install it by hand until it is listed in Community Applications:  
👉 See [`unraid/README.md`](unraid/README.md) and [`unraid/eero-dashboard.xml`](unraid/eero-dashboard.xml).

### Option E: Proxmox VE LXC

Run inside a lightweight unprivileged Debian 12 or 13 LXC container without Docker (~60–90 MB RAM):  
👉 Follow [`deploy/proxmox/README.md`](deploy/proxmox/README.md) (`ct/eero-dashboard.sh` and `install/eero-dashboard-install.sh`).

### Option F: Native Linux (`systemd`, Raspberry Pi OS, `.deb`, `.rpm`)

One-liner installer for Debian/Ubuntu/Raspberry Pi OS/Fedora/RHEL/Rocky/Alma with hardened `systemd` unit, plus `.deb` and `.rpm` build scripts:  
👉 Follow [`deploy/linux/README.md`](deploy/linux/README.md) (`install.sh`, `build-deb.sh`, `build-rpm.sh`).

### Option G: Python Package (`pipx`, v1.8.3+)

For Linux, macOS or Windows with Python 3.11+ and [pipx](https://pipx.pypa.io), without Docker:

```bash
pipx install eero-dashboard
eero-dashboard
```

Open `http://localhost:8085`. Use `--host 0.0.0.0` to reach it from other devices, `--port` to change port, `--data-dir` to choose the data folder. Update with `pipx upgrade eero-dashboard`.

> [!TIP]
> **🔄 Container Update & Browser Cache Notice:**
> When updating your container to a newer image version, static assets include cache-busting version strings (`?v=...`). If your browser has cached older JavaScript or CSS files, perform a hard reload (`Ctrl + F5` on Windows/Linux or `Cmd + Shift + R` on macOS) or clear your browser cache to ensure all new interface features load properly.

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

## ⚙️ Environment Variables

| Variable | Default | Description |
|---|---|---|
| `HOST_PORT` | `8085` | Port exposed on the host machine (the container listens on 8000 internally) |
| `TZ` | `Europe/Rome` | Timezone for timestamps and daily digests (default in the provided compose files; the bare image defaults to `UTC`) |
| `DATA_DIR` | `/app/data` | Path to persistent storage volume (SQLite DB & session) |
| `POLL_INTERVAL` | `30` | Seconds between samples from the eero APIs (default in the provided compose files and installers; `10` if the variable is not set) |
| `HISTORY_RETENTION_DAYS` | `30` | Days of history kept before automatic cleanup |
| `SPEEDTEST_INTERVAL_HOURS` | `12` | Interval of the automatic Speed Test (hours, `0` to disable) |
| `DEMO_MODE` | `false` | Enable/Disable simulated demo environment on startup |
| `API_DOCS` | `false` | Serve the interactive API docs at `/docs`, `/redoc` and `/openapi.json` (keep it off unless you need it: without `REQUIRE_LOCAL_AUTH=true` anyone on your network can call the API) |
| `ADMIN_USER` | `admin` | Initial administrator username for headless Docker setup |
| `ADMIN_PASSWORD` | *(empty)* | Initial administrator password for headless setup (if empty, web setup wizard prompts on first run) |
| `REQUIRE_LOCAL_AUTH` | `false` | Require local authentication for API endpoints |
| `MQTT_ENABLED` | `false` | Enable background MQTT client & Home Assistant Auto-Discovery |
| `DISCORD_WEBHOOK_URL` | *(empty)* | Discord webhook URL for rich embed notifications |
| `PUSHOVER_USER_KEY` | *(empty)* | Pushover user key for push notifications |
| `PUSHOVER_API_TOKEN` | *(empty)* | Pushover application token for push notifications |
| `TELEGRAM_BOT_TOKEN` | *(optional)* | Telegram bot token for alerts and daily digests |
| `TELEGRAM_CHAT_ID` | *(optional)* | Telegram recipient chat ID |
| `WEBHOOK_URL` | *(optional)* | HTTP POST endpoint that receives events as JSON |
| `APPRISE_URLS` | *(empty)* | Comma- or space-separated Apprise notification URLs (Microsoft Teams Workflows, Slack, Google Chat, Gotify, Matrix, Email, 100+ services) |
| `DAILY_DIGEST_HOUR` | `21` | Hour (0-23 in local timezone) for automated daily summary dispatch |
| `EERO_NETWORK_ID` | *(empty)* | Specific eero network ID to monitor (useful for accounts with multiple networks or delegated access) |
| `PUBLIC_IP_LOOKUP` | `true` | Look up the real external public IPv4 over HTTPS (cached 30 min) when eero reports a private/CGNAT WAN IP (`false` disables outbound lookup) |
| `OUTAGE_CHECK_TARGETS` | *(empty)* | Addresses (`ip:port, ...`) contacted every 30 seconds by the Internet outage log. Empty = `1.1.1.1:443, 8.8.8.8:443, 9.9.9.9:443`; `off` disables the checks |
| `MQTT_LIVE_INTERVAL` | `0` | Optional high-frequency interval in seconds (`0` = disabled) to publish live WAN throughput & client count sensors on MQTT |
| `CUSTOM_DNS_SERVERS` | *(empty)* | Comma-separated local DNS server IPs for resolving internal FQDNs inside the container |
| `CUSTOM_DNS_DOMAINS` | *(empty)* | Domain-specific split-DNS rules (e.g. `*.casa.lan=192.168.4.13`) |
| `CORS_ORIGINS` | *(empty)* | Comma-separated list of extra browser origins allowed to call the API (e.g. `http://homeassistant.local:8123`). Leave empty unless another web app must call the dashboard API from the browser. Write requests (POST/PUT/PATCH/DELETE) from any other web origin are rejected with 403; clients without an `Origin` header (curl, Home Assistant REST, scripts) are not affected. If a reverse proxy rewrites the `Host` header without setting `X-Forwarded-Host`, add the public dashboard URL here. `*` restores the old allow-all behaviour (not recommended). |
| `FRAME_ANCESTORS` | *(empty)* | Comma-separated origins allowed to embed the dashboard in an iframe, e.g. Homarr, Dashy or Glance (`https://homarr.home.lan,http://192.168.1.10:7575`). Sent as CSP `frame-ancestors` in place of `X-Frame-Options: SAMEORIGIN`. Empty keeps embedding limited to the dashboard itself. Logging in inside the frame requires the embedding page to be on the same site (same domain, or the same IP on another port), because the session cookie is `SameSite=Lax`. `*` allows any site to frame the dashboard (not recommended). |
| `WIDGET_TOKEN` | *(empty)* | Optional read-only token allowing `/kiosk`, `/api/widget/summary`, and `/metrics` (`/api/metrics/prometheus`, `/api/metrics/export`) when `REQUIRE_LOCAL_AUTH=true` (via `Authorization: Bearer`, `X-Widget-Token`, or `?token=`). |
| `WATCHTOWER_URL` | *(empty)* | Address of the Watchtower HTTP API (e.g. `http://watchtower:8080`): enables the 1-click update button |
| `WATCHTOWER_TOKEN` | *(empty)* | Watchtower token, same value as `WATCHTOWER_HTTP_API_TOKEN` |
| `DASHBOARD_LANG` | `en` | Default language for the interface, API messages and alerts |
| `EERO_USER_TOKEN` | *(empty)* | Fixed eero session token: if set, the code login is never requested |

---

## 📡 Webhook Payload & Event Schema

When notifications are enabled, the dashboard sends structured HTTP POST JSON payloads to your configured webhook URL:

The full set of events and their JSON payloads is listed below.

---

## 💾 Data Persistence & Backup

All stateful data is isolated in the `./data` volume:
* **`metrics.db`**: SQLite database containing device metadata, speed tests, and alerts.
* **`session.json`**: Official eero cloud 2FA session token. Written with `0600` permissions (owner only). On Linux the container runs as its own user (UID 10001), so reading it from the host (e.g. to copy `user_token` into `EERO_USER_TOKEN`, or to back it up) needs `sudo cat ./data/session.json` or `docker exec eero_custom_dashboard cat /app/data/session.json`.

```bash
# Backup command
tar -czvf eero_dashboard_backup_$(date +%F).tar.gz ./data
```

---

## 🔔 Webhooks & REST API Reference

When `WEBHOOK_URL` is set in `.env` (or configured via the in-app settings UI), the dashboard issues an asynchronous `HTTP POST` request with a JSON payload whenever critical network events occur.

### Webhook Event Types & JSON Payloads

#### 1. `new_device` (Intruder Alert / New Device Connected)
Triggered immediately when a device connects to the mesh network for the first time:
```json
{
  "event": "new_device",
  "timestamp": "2026-08-28T08:25:00Z",
  "source": "eero_custom_dashboard",
  "data": {
    "hostname": "Living-Room-AppleTV",
    "ip": "192.168.4.52",
    "mac": "AA:BB:CC:DD:EE:FF",
    "wireless": true,
    "wireless_band": "5GHz",
    "connected_eero_name": "Living Room Gateway"
  }
}
```

#### 2. `node_offline` (Mesh Node Disconnected)
Triggered when an eero Beacon or Gateway drops offline:
```json
{
  "event": "node_offline",
  "timestamp": "2026-08-28T08:26:00Z",
  "source": "eero_custom_dashboard",
  "data": {
    "location": "Kitchen Beacon",
    "model": "eero Pro 6E",
    "status": "offline",
    "ip": "192.168.4.2"
  }
}
```

#### 3. `daily_digest` (Daily Network Health Summary)
Sent daily at 21:00 (or triggered on-demand) with network health score, line stability, active client breakdown by frequency band, mesh node status, and gateway WAN performance:
```json
{
  "event": "daily_digest",
  "timestamp": "2026-09-17T21:00:00Z",
  "source": "eero_custom_dashboard",
  "data": {
    "network_name": "Home Mesh",
    "health_score": 100,
    "line_stability": 100,
    "isp": "Fastweb",
    "active_devices_count": 28,
    "count_6ghz": 2,
    "count_5ghz": 14,
    "count_24ghz": 8,
    "count_wired": 4,
    "online_nodes": 3,
    "total_nodes": 3,
    "wan_down": 842.5,
    "wan_up": 110.2,
    "wan_ping": 11.4,
    "timestamp": "2026-09-17T19:00:00.000000+00:00"
  }
}
```

---

## 🛡️ AdGuard Home & Pi-hole DNS Integration

You can easily synchronize your eero mesh client names, IP assignments, and MAC addresses into **AdGuard Home** or **Pi-hole** so your DNS query logs display readable hostnames instead of raw IP addresses.

### 1. `/etc/hosts` / `dnsmasq` Plain-Text Export
* **Endpoint:** `GET http://<dashboard-ip>:8085/api/devices/export/hosts`
* **Query Parameters:**
  * `connected_only=true` *(default: true)* — Only export active devices.
  * `domain_suffix=lan` *(optional)* — Appends a local domain suffix (e.g. `.lan` or `.home`).

```bash
# Pull hosts file from dashboard
curl -s "http://localhost:8085/api/devices/export/hosts?domain_suffix=lan"
```
**Output Example:**
```text
# ========================================================================
# eero Mesh Network - Hosts Export for AdGuard Home / Pi-hole / dnsmasq
# ========================================================================
192.168.4.20    eagle.lan                        # eagle (AA:BB:CC:11:22:33)
192.168.4.31    mantra-kitchen.lan               # Mantra (AA:BB:CC:44:55:66)
192.168.4.52    living-room-appletv.lan          # Apple TV (AA:BB:CC:77:88:99)
```

### 2. AdGuard Home REST API Format (`/control/clients`)
* **Endpoint:** `GET http://<dashboard-ip>:8085/api/devices/export/adguard`
* Returns a structured JSON list ready for AdGuard Home client provisioning.
* **Exclude IPv6 addresses:** Append `?include_ipv6=false` to omit IPv6 addresses from exported client IDs.

### 3. Automated AdGuard Home Sync Script
A ready-to-use Python sync script is provided in [`scripts/adguard_sync.py`](scripts/adguard_sync.py).

```bash
# Run once or add to crontab (e.g. every 10 minutes)
python scripts/adguard_sync.py \
  --eero http://localhost:8085 \
  --adguard http://192.168.4.2:80 \
  --user admin \
  --pass MySecretPassword

# If you experience issues with rotating/temporary IPv6 privacy addresses, drop them:
python scripts/adguard_sync.py --drop-ipv6
# (or set environment variable EERO_DROP_IPV6=true)
```

### 4. Reverse Client Enrichment & IPv6 ULA Neighbor Ingestion (v1.6.0 - Issue #57)
In dual-stack networks, local devices query DNS servers using local IPv6 **ULA** addresses (`fd00::/8`). Because this local Layer 2 traffic is not routed over the WAN, eero's cloud API never sees these ULA addresses. The dashboard overcomes this with **Reverse Client Enrichment**:
* **Automated Pull & Probe Mode:** Polls AdGuard Home (`/control/clients`) for unassigned bare IP clients (`auto_clients`), probes them via ICMPv6 and resolves their hardware MAC using the kernel neighbour table (`ip -6 neigh`).
* **Universal Ingestion REST API:** Run a simple one-liner or cron job on your AdGuard host to push neighbour findings into the dashboard:
  ```bash
  # Push NDP table findings from AdGuard host to eero Dashboard
  curl -X POST http://<dashboard-ip>:8085/api/network/enrichment/neighbors \
    -H "Content-Type: application/json" \
    -d '{
      "source": "adguard-host",
      "mappings": [
        {"ip": "fd4c:b590:10fa:1:xxxx:xxxx:9390", "mac": "AA:BB:CC:DD:EE:FF", "type": "ULA"}
      ]
    }'
  ```
* **Full-Circle Sync:** During the next DNS sync cycle, the dashboard registers the discovered ULA under the friendly client name in AdGuard Home, automatically grouping and cleaning up bare IP clients!

> 🛡️ **Native In-App AdGuard Home Integration:** You can also configure AdGuard Home directly from the **Automations & Controls** tab with one-click connection tests, continuous background synchronization, and instant "Sync Now" trigger!

---

## 🧑‍💻 Local Development (run from source)

Use this to try a branch or a fix in a browser without building a Docker image.

```bash
# 1. One-time setup: virtualenv + dependencies (Python 3.12+)
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. Start an isolated Demo Mode instance on http://localhost:8099
#    (simulated mesh data, scratch data dir, no eero login needed)
mkdir -p /tmp/eero-demo-data
DEMO_MODE=true DATA_DIR=/tmp/eero-demo-data ADMIN_USER=qa ADMIN_PASSWORD='change-me' \
  .venv/bin/uvicorn app.main:app --port 8099 --reload
```

Open **http://localhost:8099**, sign in with the `ADMIN_USER` / `ADMIN_PASSWORD` you set, and use the 🇮🇹/🇬🇧 selector in the sidebar to switch language. `--reload` restarts the server when a `.py` file changes; for `index.html`, `app.js` or the locale JSON files a browser refresh is enough. Static assets are versioned by build number, so use a hard refresh (Ctrl/Cmd+Shift+R) if an old `app.js` seems cached.

* **Against your real eero account:** drop `DEMO_MODE` and point `DATA_DIR` at a private directory, e.g. `DATA_DIR=./data`. The OTP login flow runs exactly as in Docker. Keep that directory out of git: it holds `session.json` and the SQLite database.
* **Container build of your working tree:** `docker compose -f docker-compose.dev.yml up -d --build` builds the current checkout and serves it on port **8084** with `./data` mounted.
* **Before opening a PR:** run the pre-release suite. It defaults to a temporary `DATA_DIR`, so it never touches a live install.
  ```bash
  .venv/bin/python scripts/run_pre_release_tests.py
  ```
* **Translations:** every user-visible string lives in `app/static/locales/<lang>.json` (frontend) and `app/i18n_locales/<lang>/*.json` (backend). Add a key to every language in `SUPPORTED_LANGUAGES`; the test suite checks key parity.
* **Manual & changelog:** the in-app manual sections live in `app/i18n_locales/<lang>/manual/<NN>_<slug>.md` (front matter `id`/`title`/`icon`/`summary` + Markdown body) and the release summary in `app/i18n_locales/<lang>/changelog_summary.md`; a missing file falls back to the English one.
* **`DASHBOARD_LANG`** accepts any code in `SUPPORTED_LANGUAGES` (`app/i18n.py`: `en`, `it`, `fr`, `es`, `de`, `nl`, `pt`, `pl`, `el`).

### Adding a language

Nothing in the code assumes a fixed set of languages: every localized payload field is a `<field>_i18n` map built from `SUPPORTED_LANGUAGES`. To add, say, German (`de`):

1. Add `"de"` to `SUPPORTED_LANGUAGES` in `app/i18n.py`.
2. Create `app/static/locales/de.json` (frontend strings; copy `en.json` and translate, same keys and `{param}` placeholders).
3. Create `app/i18n_locales/de/*.json` (backend catalogs: the 26 namespaces of `app/i18n_locales/en/`, same keys and placeholders).
4. Optionally add a `languageFlags` entry and a `dateLocales` BCP 47 region for `de` in `app/static/js/app.js` (the header toggle falls back to the upper-cased code).
5. Add the manual and changelog files for the new language (the in-app manual and changelog are per-language files).

The pre-release suite verifies key and placeholder parity against `en` for every language in `SUPPORTED_LANGUAGES`. Legacy `<field>_it` / `<field>_en` fields stay in the API for older clients and are derived from the maps.

---

## 🤖 Acknowledgements & AI Assistance

This project stands on the shoulders of the open-source networking community and modern development tools:
* **AI-Assisted Development:** Designed and built with the assistance of advanced AI coding tools (Google DeepMind / Antigravity Agentic AI) for rapid prototyping, architecture refinement, UI design, and bilingual localization, curated and maintained by **Enrico Flammini**.
* **[`343max/eero-client`](https://github.com/343max/eero-client):** The foundational pioneer library for reverse-engineering and exploring the private eero cloud REST API.
* **[Home Assistant Community](https://github.com/home-assistant/core):** For valuable historical insights into eero authentication flows, device tracker models, and API stability.
* **[AdGuard Home](https://github.com/AdguardTeam/AdGuardHome) & [Pi-hole](https://github.com/pi-hole/pi-hole):** For inspiring clean local DNS resolution and client discovery patterns.

### 🏆 Community Hall of Fame & Special Thanks
A heartfelt thank you to the open-source contributors and community members whose testing, issue reports, and technical insights shaped this suite:
* **[@jpatchMC](https://github.com/jpatchMC):** Sync with several DNS servers and address cleanup (#17, #31), IPv6 addresses (#43, #57, #65), fully offline assets (#58), in-app logs (#59), custom DNS (#98), and gateway ports with several nodes (#182).
* **[@todddube](https://github.com/todddube):** Device cards and eero images (#107), maintenance screen (#139), public IP and double NAT (#140, #146), guest devices and widget (#155), eero settings, wiring and Thread (#157), Synology guide (#66, #141), Watchtower updates (#197), and full translations (#78, #79, #94, #97); also the Devices toolbar (#138), embedding with `FRAME_ANCESTORS` (#147), sign-in fixes (#75, #148), "NEW" badge clean-up (#76), and Echo toggle fixes (#149, #150).
* **[@Hatton920](https://github.com/Hatton920):** Network Health Score (#15), wired link speed (#14), offline node alerts (#34, #85), cleaner speed test history (#35), system theme (#86), settings on phones (#158), sign-in renewal (#198), and collapsible lists (#203).
* **[@carbones73](https://github.com/carbones73):** Security (6 advisories: cross-site requests, Wi-Fi passwords, API docs, session file permissions, DNS credentials, TLS checks), only real data with no invented values (#47, #48, #52, #56), 5 and 6 GHz bands told apart correctly (#50), main gateway (#49), and warnings when the eero cloud does not answer (#55).
* **[@markharrison](https://github.com/markharrison):** Amazon Echo devices that extend the network (#96, #135) and Home Assistant tracking through MQTT: offline state, last seen, new and removed devices (#92, #101, #103, #128).
* **[@stevehoek](https://github.com/stevehoek):** Switching between networks (#37), Daily Digest in English and without repeats (#38, #70), live signal quality (#110), embedding in other dashboards and maintenance screen (#116, #117), and the cause of the forced DNS problem (#153).
* **[@DannyFeliz](https://github.com/DannyFeliz):** Layout on phones and tablets (#46), frequency filters (#44), pages and filters kept in the address (#45), recently joined devices and NEW badge (#60), and sign-in window that works with 1Password (#142).
* **[@SecurityJon](https://github.com/SecurityJon):** Guest and home devices kept separate (#131), Pi-hole read-only passwords detected (#132), custom names in Top Bandwidth Hogs (#133), and hand-made Pi-hole records preserved (#134).
* **[@richlilly2004](https://github.com/richlilly2004):** Apprise notifications for Teams, Slack and 100+ services (#111), Pi-hole sync with special characters in names (#83), no alert flood at the first sign-in (#112), and Daily Digest time shown correctly (#113).
* **[@rvs007](https://github.com/rvs007):** Pushover notifications (#100), Unraid template (#120), swapped download and upload totals (#144), and Wi-Fi radio statistics proposal (#145).
* **[@WillFulmer](https://github.com/WillFulmer):** QR code for guest networks without a password (#63), clear delivery channels in the Daily Digest (#64), and database integrity checks (#74).
* **[@jonmacdonald](https://github.com/jonmacdonald):** Database lock errors (#62), main gateway behind a switch (#26), and easier updates on Synology (#121).
* **[@RowdyAtl](https://github.com/RowdyAtl):** Discovery of the inflated usage totals (#136) and correct 24-hour ranking in Top Bandwidth Hogs (#151).
* **[@Huyvux12](https://github.com/Huyvux12):** Traffic counters that no longer jump because of small eero corrections (#137).
* **[@mcaptur](https://github.com/mcaptur):** Speed tests above 2 Gbps no longer discarded (#154).
* **[@lnlyssg](https://github.com/lnlyssg):** eero settings, LED brightness and port forwards in one place (#152).
* **[@XprofQ](https://github.com/XprofQ):** Bufferbloat shown correctly (#71) and many language and layout fixes (#71, #84).
* **[@onefish2](https://github.com/onefish2):** Right address for hosts with several IPs and removal of old Pi-hole records (#72).
* **[@tekzer0](https://github.com/tekzer0):** Finding the network on every type of account (#69) and Home Assistant app request (#123).
* **[@mrtekkid](https://github.com/mrtekkid):** Much lower CPU use when old history is compacted (#73).
* **[@jimcampbell100](https://github.com/jimcampbell100):** Idea of managing several eero networks from one account (#22).
* **Bug Hunters & Testers:** Thanks to **@BaRaD5** (DNS queries #24, public IP #115, Proxmox #119), **@nextlevel2023** and **@davidpshaw** (Amazon sign-in #18, #93), **@le0-o0o** (IPv6 firewall and ntfy #90), **@phutmacher**, **@ncolon** and **@tef67** (main gateway in bridge mode #19, #105, #129), **@txrangersxx** (network not found #33), and u/djbills on Reddit (Docker tags).

---

<a name="italiano"></a>
# 🇮🇹 Documentazione in Italiano

Dashboard web e suite di gestione containerizzata per reti mesh Wi-Fi **Amazon eero**. Offre telemetria autentica hardware, monitoraggio in tempo reale, prenotazioni IP statici DHCP con risoluzione automatica dei conflitti, gestione regole di port forwarding, storico misurazioni speed test, generazione dinamica di QR Code per rete ospiti, modalità gaming low-latency e manuale integrato.

<p align="center">
  <img src="docs/screenshots/dashboard_overview.png" alt="Panoramica eero Dashboard" width="100%" style="border-radius: 12px; box-shadow: 0 10px 30px rgba(0,0,0,0.5);" />
</p>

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

## 🌟 Caratteristiche Principali

* **⌨️ Ricerca Ctrl+K, Trova il Mio eero, NextDNS & pipx (v1.8.3 - Issues #124, #125, #164, #165):** Ricerca e azioni rapide ovunque con Ctrl+K / Cmd+K, pulsante **Trova** che fa lampeggiare la luce di un nodo, riavvii programmati saltati durante gli aggiornamenti di eeroOS, nomi dei dispositivi sincronizzati con i Rewrites di NextDNS e installazione come pacchetto Python con `pipx`.
* **🌐 Registro Interruzioni Internet, Pulizia Pi-hole, Durata dell'Accesso & App Home Assistant (v1.8.3 - Issues #99, #123, #163, #198, #220):** Controlli locali delle interruzioni con storico ed esportazione (`OUTAGE_CHECK_TARGETS`), rimozione automatica dei record Pi-hole obsoleti creati dalla dashboard, "Resta connesso" per 7, 30, 90 o 365 giorni, sottopercorsi dietro reverse proxy (`X-Forwarded-Prefix`) e app sperimentale per Home Assistant ([`deploy/home-assistant`](deploy/home-assistant/README.md)), contatori delle chiamate al cloud eero nei Log e notifiche adatte allo schermo del telefono.
* **🗄️ Ecosistema NAS, Proxmox VE, Linux Nativo, Timer Ospiti, Pause Temporizzate & Quiet Hours (v1.8.2 - Issues #119, #120, #121, #122, #182, #198, #203):**
  - **Packaging Multi-Piattaforma (#119–#122):** Script `community-scripts/ProxmoxVE` LXC (`deploy/proxmox/`), template Unraid (`unraid/eero-dashboard.xml`), `EERO_RUNTIME=synology` con esempio opzionale sidecar Watchtower HTTP API (`deploy/synology/`), installer nativo Linux `systemd` e script di build `.deb`/`.rpm` (`deploy/linux/`).
  - **Timer Rete Ospiti & Pause Temporizzate (SQLite):** Spegnimento automatico persistito per la rete ospiti (`1h`, `2h`, `4h`, `8h`, `Fino alle 10:00`) tramite `POST /api/network/guest/timer` e pause con countdown (`30m`, `1h`, `2h`, `Fino alle 07:00` o durata personalizzata fino a 7 giorni) su singoli dispositivi (`POST /api/devices/{id}/pause`) e profili (`POST /api/profiles/{id}/pause`), gestite dal `background_poller` anche a browser chiuso.
  - **Quiet Hours, Protezione Update eeroOS & Campanella Notifiche (30 Giorni):** Fascia silenziosa notturna configurabile (con bypass opzionale per cadute WAN/cloud), sospensione automatica degli alert `node_offline`/`cloud_unreachable`/`wan_down`/`mesh_warning` durante gli aggiornamenti firmware eeroOS (`delivery_status`: `sent` | `held_quiet_hours` | `suppressed_update`), retention minima 30 giorni su `alert_history`, endpoint `DELETE /api/automations/alerts` e `GET /api/automations/timers`, e dropdown campanella nell'header in tutte e 9 le lingue.
  - **Pause e Profili Confermati da eero:** La pausa di un dispositivo, la creazione di un profilo e l'assegnazione dei dispositivi vengono scritte sul cloud eero e verificate con la sua risposta; se eero non conferma, la dashboard lo segnala invece di mostrare una modifica mai avvenuta.
  - **Altre Novità:** Accesso locale che si rinnova durante l'uso (#198), liste di port forwarding e prenotazioni DHCP richiudibili (#203), porte del gateway che mostrano tutti i nodi dietro uno switch (#182), scelta della porta negli installer e aggiornamento a 1 clic corretto per Watchtower (`WATCHTOWER_TOKEN`, #121 - @todddube).
* **🖥️ Fondamenta Multi-Piattaforma, Vista `/kiosk`, Luminosità LED, `/profiles`, Guide & Icone Amazon (v1.8.1 - Issues #116, #118, #135, #152):**
  - **Core Multi-Piattaforma (#118):** Modulo `app/paths.py` con supporto bundle PyInstaller (`sys._MEIPASS`) e fallback `DATA_DIR` standard per OS, più rilevamento runtime (`docker`, `kubernetes`, `synology`, `unraid`, `ha_addon`, `systemd`, `desktop`, `pypi`, `local`) nella pagina Aggiornamenti.
  - **Vista Compatta `/kiosk` & `WIDGET_TOKEN` (#116):** Nuove viste leggere `/kiosk` e `/widget` (senza sidebar, `?compact=1`, `?refresh=`, `?theme=`, `?lang=`, `?token=`) e token opzionale read-only `WIDGET_TOKEN` limitato a `/api/widget/summary` e `/metrics` quando `REQUIRE_LOCAL_AUTH=true`.
  - **Luminosità LED (0–100%), Vista `/profiles` & Icone Prodotti Amazon (#135, #152):** Slider luminosità LED per nodo e globali tramite `resources.led_action` con aggiornamento cache in-place, pagina dedicata `/profiles`, 12 immagini prodotto PNG trasparenti per dispositivi Amazon Echo/Fire TV/Kindle/Ring, propagazione `model_name` reale, filtro di compatibilità `eero Built-in` (`HTTP 400` su dispositivi non supportati), guide contestuali passo-passo e manuale a 17 capitoli in 9 lingue.
* **🧱 Architettura Modulare Pulita, Impostazioni Native eero, Rete Ospiti, Apprise & Widget Homelab (v1.8.0 Build 6 - PR #111, #147, #155, #157; Issues #116, #131, #152, #153, #154, #156, #158):**
  - **Architettura Modulare:** Fixture demo estratte in `app/services/demo_fixtures.py`, `eero_client` scomposto in mixin sotto `app/services/eero/`, `index.html` suddiviso in componenti e modali Jinja2 (`app/templates/`) e `app/static/js/app.js` modularizzato sotto `app/static/js/modules/` senza regressioni.
  - **Impostazioni Native eero, Hub Regole & Parità UI (PR #157 - #152):** Toggle reali `GET`/`PUT /api/network/settings` (UPnP, Band Steering, WPA3, SQM, Thread, IPv6 upstream più MLO, risparmio energetico, modalità DNS, DDNS, flag temporanei, Internet di backup e stato eero Plus in sola lettura), fix di `POST /api/network/advanced`, hub unificato **Port forwarding e prenotazioni DHCP**, card **Cablaggio e porte**, **Trasferimento dati** (`GET /api/network/transfer`), stato **Thread** sanitizzato (`GET /api/network/thread`), **client constellation** sui nodi mesh e sidebar espansa/compressa migliorata.
  - **Separazione Rete Ospiti & MQTT Home Assistant (PR #155 - #131):** Card Guest Wi-Fi in Panoramica, badge Guest, filtro `?category=guest`, conteggio ospiti sui nodi mesh, sensore MQTT `eero Guest Clients` e attributi `is_guest`/`network_type` nei tracker.
  - **Notifiche Apprise, Speed Test Multi-Gig, Widget Homelab & Rifiniture (#111, #116, #153, #154, #156):** Canale universale `apprise` (`APPRISE_URLS`) per Teams/Slack/Google Chat/Gotify/100+ servizi, provenienza esplicita `is_demo` sugli speed test (rimosso il tetto dei 2 Gbps), embed iframe `FRAME_ANCESTORS` + `GET /api/widget/summary` dalla cache RAM, blocco `dns:` opt-in nei file compose + FAQ in 9 lingue, chiusura modali con `Esc`, fix redirect precoce `/guests`, mapping nodi demo e allineamento Prometheus `/metrics`.
* **🌐 IP Pubblico WAN, Doppio NAT / CGNAT, Pulizia DNS Bridge, Overlay di Manutenzione & Protezione Cookie Scaduti (v1.7.0 - Issues #115, #117, PR #139, PR #140, PR #146, PR #148):**
  - **Vero IP Pubblico Esterno & Pulizia DNS Bridge (#115, #146):** Lookup HTTPS multi-provider (`GET /api/network/public-ip`, `PUBLIC_IP_LOOKUP=true`, cache 30 min) con risoluzione `eero_cloud` per-rete e diagnostica `lookup_error` che espone il vero indirizzo IPv4 pubblico ogni volta che differisce dall'IP WAN di eero (Double NAT RFC 1918, CGNAT `100.64.0.0/10` o IP WAN assente in Bridge Mode senza placeholder `0.0.0.0`), sopprimendo i server `dns.custom` stantii in Bridge Mode e in Router Mode automatico.
  - **Overlay di Avvio/SQLite & Consistenza Sessione (#117, #148):** Schermata informativa non bloccante (`maintenance` in `/api/health`) con ricaricamento automatico, più propagazione automatica del token Bearer su tutte le chiamate `/api/` e rimozione automatica dei cookie `session_token` scaduti per prevenire schermate vuote.
* **📊 Direzione Client DL/UL, Top Hogs 24h con `counter_delta()` & Protezione Jitter Contatori (v1.7.0 - Issues #133, #136, #144, #151, PR #137):**
  - **Direzione Download / Upload Client & Ranking 24h (#144, #151):** Mappatura coerente dei contatori lato client (`rx_bytes` come **Download** `download_bytes`, `tx_bytes` come **Upload** `upload_bytes`) su throughput live, Top Bandwidth Hogs, tabella/schede dispositivi, ordinamento e storico consumi; calcolo `counter_delta()` anche su 24h (`daily`) con normalizzazione timestamp misti ISO/SQLite, ranking e `LIMIT` su delta effettivo di periodo anziché contatore lifetime e filtro `< 1 KB` su `/api/network/top-hogs`.
  - **Resilienza Contatori & Nickname (#133, #136):** Risoluzione prioritaria dei nomi personalizzati nei Top Bandwidth Hogs e distinzione tra jitter fisiologico e reali reset hardware dei contatori.
* **🌟 Dashboard Semplificata per Utenti Base & Permessi RBAC Granulari (v1.7.0):**
  - **Interruttore Vista Istantaneo:** Toggle reattivo nella testata della Panoramica per passare tra la vista **Avanzata** completa e la vista **Base** pensata per utenti non tecnici, con preferenza persistita in `localStorage` (e predefinita per il ruolo Viewer).
  - **Top Card Essenziali:** Schede WAN, Nodi e Client prive di elementi tecnici (esclusi IP WAN/LAN, IPv6, subnet, DNS e firmware OS), con punteggio Salute Rete, ISP, conteggio nodi operativi e speed test completo di grafico sparkline.
  - **Card Nodi Mesh con Immagini Ingrandite a 80×80 px:** Dispositivi eero con riquadri visivi in alta definizione (`w-20 h-20`), badge dedicati (Gateway / Echo Built-in) e rimozione dei pulsanti di riavvio non necessari agli utenti base.
  - **Navigazione Rapida:** Click sul tile WAN per aprire i dettagli Salute Rete e click sul tile Client Connessi o sul conteggio di un singolo nodo per aprire la scheda Dispositivi già filtrata.
  - **Permessi Granulari:** Nuovi controlli `action_toggle_demo` e `action_change_language` nel catalogo utenti locali e RBAC.
* **🗂️ Vista a Schede Dispositivi, Toolbar Responsive, Dettagli Modificabili & Card Home Cliccabili (v1.7.0 - PR #107, PR #138, Issue #142):**
  - **Interruttore Elenco / Schede & Toolbar Tablet:** Schede compatte a 3–4 colonne animate durante il traffico, toolbar Dispositivi ottimizzata per tablet e portrait, descrizioni hover sulla sidebar, modale login locale compatibile con 1Password (`@mousedown.self`), cambio profilo inline (`action_edit_devices`), selettore categoria con icone e aggiornamento immediato della cache RAM al salvataggio.
  - **Card Dashboard Arricchite & Immagini Prodotti eero:** Card cliccabili per Stato WAN (barra salute + badge IPv6), Gateway Primario (subnet, firmware, pallini nodi mesh), Client Connessi (ripartizione 6/5/2.4 GHz e cablati), Ultimo Speed Test (ping, voto bufferbloat, sparkline) e immagini ufficiali dei dispositivi eero accanto ai nodi mesh nella Home.
* **🔑 Autenticazione Nativa Amazon OAuth2 / PKCE (v1.7.0 - Issue #93):** Flusso OpenID/PKCE (`S256`) nativo via `device_auth_access` (`GET /api/auth/amazon/login-url`, `POST /api/auth/amazon/exchange`) con istruzioni guidate in 3 passaggi visibili subito nella modale di accesso in tutte e 9 le lingue, oltre al classico OTP Email/SMS.
* **🔊 Nodi Amazon Echo "eero Built-in" & Elezione Gateway in Bridge Mode (v1.7.0 - Issues #96, #105, #129, #135, PR #149, PR #150):**
  - **Estensori Echo Built-in (#96, #135, #149, #150):** Sintesi automatica dei nodi virtuali Amazon Echo (`reconcile_echo_extender_nodes`) con badge `eero Built-in`, risoluzione accurata stato standby/online, toggle manuale persistente (`🔊` `is_echo_builtin`) nel modale dispositivo con refresh immediato della topologia mesh al salvataggio (`fetchOverview`), stato presenza Home Assistant (`home`) e protezione dai riavvii non applicabili.
  - **Gateway Primario in Bridge Mode (#105, #129):** Priorità a `is_primary_node=True` e `isPrimaryNode=True` e rilevamento neighbor LLDP non-eero sulla porta WAN (`has_upstream_wan_lldp=True`), risolvendo l'elezione primaria su configurazioni a nodi multipli tutti cablati.
* **🛡️ Pi-hole v6 Read-Only Check, Preservazione Record DNS, Custom/Split DNS & Resolver IPv4-First (v1.7.0 - Issues #98, #99, #132, #134):** Sonda proattiva sui permessi di scrittura Pi-hole v6 (`app_sudo` per App Password), potatura con allowlist rigorosa che preserva intatti tutti i record DNS locali e CNAME non gestiti, unico proprietario IPv4 attivo (`ip_owner`), ordinamento DNS `AF_INET` IPv4-first, **Custom & Split DNS** nativo (`CUSTOM_DNS_SERVERS`, `CUSTOM_DNS_DOMAINS`) e preservazione delle credenziali salvate finché non cambia l'URL del server.
* **🏠 Home Assistant MQTT, Telemetria Live Rapida & Pannelli Notifiche Completi (v1.7.0 - Issues #90, #100, #101, #103, #104, #128):** Unità WAN standardizzata a `Mbit/s`, intervallo opzionale ad alta frequenza per i sensori WAN live (`MQTT_LIVE_INTERVAL` / `live_interval`), attributo `last_seen_connected` sui device tracker, limite alzato a 1000 apparati, ri-pubblicazione discovery istantanea alla rinomina, rimozione automatica ("gone-away") delle entità dimenticate con payload di discovery vuoto retained e controlli UI completi per Telegram, Webhook, Discord, Pushover e Ntfy nativo.
* **🔒 Enforcement Globale `REQUIRE_LOCAL_AUTH` & Security Hardening (v1.7.0 - GHSA-r5vj-jfjp-m88q):** Middleware globale `enforce_local_auth` su tutte le rotte `/api/*` e `/metrics` quando `REQUIRE_LOCAL_AUTH=true`, copertura RBAC completa su tutti gli endpoint, mascheramento segreti (`••••••••`) in `GET /api/automations/notifications`, blocco link `//host` nel parser Markdown e validazione proxy fidati per `X-Forwarded-For`.
* **🤖 Assistente AI, Firewall IPv6, Placement Test, Guardian VPN & 9 Lingue Europee (v1.7.0 - Issues #86, #90, #102):** Assistente AI diagnostico in streaming SSE, verifica stato `band_steering`, regole Firewall IPv6, Placement Test RF, toggle Guardian VPN, registrazione nodo via seriale, selettore tema a 3 stati (**Chiaro / Scuro / Sistema** con sincronizzazione nativa `<meta name="color-scheme" content="light dark">` + `colorScheme`), scorciatoia `Ctrl+K` e parità al 100% su 9 lingue europee (`en`, `it`, `fr`, `es`, `de`, `nl`, `pt`, `pl`, `el`).
* **🚀 Persistenza Speed Test Multi-Gigabit (> 2 Gbps) & Provenienza Esplicita `is_demo` (v1.7.0 - Issue #154):** Rimossa la soglia hardcoded dei 2.000 Mbps e i filtri generici per ISP da `speedtest_service.py`, `poller.py` e `db.py` (`purge_all_mock_data()`, storico, statistiche, analisi SLA ISP ed export CSV/JSON), introducendo la colonna esplicita `is_demo` su `speedtests` con migrazione automatica dello schema.
* **📶 Signal Quality Live Fallback, Protezione Discovery Iniziale & Binding Selettori UI (v1.7.0 - Issues #110, #112, #113):** Parser dBm resiliente (`_parse_rssi_dbm` / `parse_rssi_int`) per stringhe con unità (`"-78 dBm"`), dizionari annidati e float, unione dei client wireless live in `/api/metrics/signal/overview` e `/api/metrics/signal/history`, `asyncio.Lock()` e isolamento dei cicli Demo Mode nel poller per azzerare i falsi alert *"Nuovo Dispositivo"* al primo login e binding `:selected` esplicito sui `<select>` dinamici Alpine.js (orario Daily Digest e dispositivo Signal Historian).
* **🚀 Changelog Ridotto Dinamico & Banner di Proposta Aggiornamento (v1.6.2):**
  - **Estrazione Punti Salienti Intelligente:** Sintesi automatica delle note di rilascio locali (`changelog.md`) o remote (Docker Hub / GitHub Releases) in 4–8 punti salienti immediati tramite `extract_condensed_changelog` ed endpoint REST dedicato `GET /api/system/update/changelog`.
  - **Banner Decisionale Interattivo:** Comparsa automatica all'avvio/refresh quando viene rilevato un aggiornamento (`v1.6.2 → vX.Y.Z`), con anteprima delle novità e 3 azioni rapide: *⚡ Procedi con l'aggiornamento* (1-click auto-install o comando CLI), *Note Complete & Dettagli* e *Ricordamelo più tardi* (posticipo sessione via `sessionStorage`).
  - **Modale e Impostazioni Arricchiti:** Visualizzazione prioritaria delle novità principali con toggle fluido per espandere le note integrali sia nel modale che nella scheda Impostazioni > Aggiornamenti.
* **🌐 Parità Completa Traduzioni Frontend & Backend e Pulizia Architetturale (v1.6.2 - PR #79, Issue #82):**
  - **Parità Linguistica al 100%:** Allineamento totale dei cataloghi backend e dei file frontend `en.json` / `it.json`, garantito da test automatici di parità.
  - **Refactoring Architetturale i18n:** Eliminazione di ~90 righe di traduttori legacy e regex, rendering dinamico delle penalità di salute nella lingua del visualizzatore (`affected_items_i18n`) e isolamento sicuro della suite di test con cartella temporanea (`tempfile.mkdtemp()`).
* **🛡️ Sanificazione Hostname RFC 1123 per Pi-hole v6 & Rimozione 404 Endpoint (v1.6.2 - Issue #83):**
  - **Conformità RFC 1123:** Sanificazione automatica degli hostname contenenti parentesi o caratteri speciali (es. `Amazon Echo (G4)` -> `amazon-echo-g4.lan`), prevenendo il rigetto a cascata dell'intero payload atomico `PATCH /api/config` su Pi-hole v6.
  - **Log Poller Puliti:** Rimossa la chiamata ridondante a `/port_forwards`, azzerando i falsi errori 404 nei log.
* **🦊 Compatibilità Firefox & Persistenza Configurazione MQTT (v1.6.2 - Issues #80, #81):**
  - **Rendering Gecko Nativo:** Rimosso il tag `<colgroup>` dinamico, risolvendo definitivamente lo sfarfallio e il mancato render della tabella apparati su browser non-Chromium (Firefox).
  - **Salvataggio MQTT Resiliente:** Supporto a schema REST duale e alias bi-direzionali (`discovery_prefix` / `homeassistant_prefix`) per la perfetta persistenza dei parametri broker.
* **🔔 Notifiche Webhook Resilienti & Isolamento Canali (v1.6.2 - Issue #85):**
  - **Serializzazione Difensiva (`_json_safe`):** Risolto l'errore di serializzazione silente su payload complessi, ripristinando gli allarmi istantanei di nodo offline e nuovo dispositivo verso webhook Home Assistant.
  - **Isolamento Invio & Cache MAC all'Avvio:** Gestione indipendente degli errori per ciascun canale di notifica e pre-caricamento dei MAC storici da SQLite al boot del container.
* **🎨 Rifiniture UI/UX, Layout Compatto Banda/Canale & Nomi Troncati (v1.6.2 - Issue #84, PR #95):**
  - 11 miglioramenti di interfaccia tra cui icone Fluent dinamiche in tabella, line-clamp a 2 righe con tooltip `:title` per nomi lunghi, frequenza Wi-Fi incolonnata sopra il canale per ottimizzare lo spazio, Throughput WAN senza wrapping di "Mbps", filtri Top Bandwidth Hogs estesi a 30 elementi con conteggio cablati corretto e note di rilascio GitHub originali bilingue.
* **🔒 Diagnostica & Logging Errori Certificato TLS nel DNS Manager (v1.6.2 - Issue #89):**
  - Intercettazione ed emissione di warning esplicativi nei log di sistema per `SSLCertVerificationError` (`CERTIFICATE_VERIFY_FAILED`, mismatch di hostname, certificati autofirmati privi di CA di root) durante i test e la sincronizzazione con AdGuard Home, Pi-hole e Technitium DNS.
* **🕒 Fuso Orario Locale del Browser nei Log di Sistema & Toggle UTC (v1.6.2 - Issue #91):**
  - Conversione e visualizzazione automatica dei timestamp del log viewer nell'orario locale del browser del client nel formato della lingua attiva (`it-IT` / `en-US`), con toggle a clic singolo per alternare con UTC.
* **🧹 Retention IPv6 ULA a 7 Giorni & Reset Manuale (v1.6.2 - Issue #88):**
  - Pulizia automatica periodica a 7 giorni per gli indirizzi scoperti via NDP / AdGuard, limite in memoria e a schermo a 5 indirizzi più recenti per singolo apparato e pulsante dedicato *"Pulisci ULA"* con conferma e toast nella modale dispositivo.
* **🏠 Home Assistant MQTT Device Tracker: Stato Presenza Sconnessi & Scalabilità (v1.6.2 - Issue #92):**
  - Pubblicazione automatica dello stato di presenza `not_home` per dispositivi offline o disconnessi dalla mesh, estensione del limite a 250 apparati tracciati con pacing asincrono non bloccante e deduplicazione delle configurazioni di discovery `retain=True`.
* **🛡️ Prioritizzazione IPv4 Subnet LAN, Pruning Intelligente Pi-hole v6 ed Esclusione Dispositivi (v1.6.1 - Issue #72):**
  - **Prioritizzazione Subnet LAN:** Algoritmo a punteggio a 5 livelli per host multi-IP (es. Linux con Docker/Podman): priorità assoluta agli IP appartenenti alla subnet LAN fisica eero (`192.168.0.37`) e sistematica deprioritizzazione dei bridge container virtuali terminanti in `.1` (`172.17.0.1`, `172.24.0.1`, `10.88.0.1`).
  - **Pruning Intelligente Pi-hole v6:** Eliminazione automatica di vecchi lease e record obsoleti per i dispositivi gestiti tramite `PATCH /api/config` (e Pi-hole v5), con preservazione assoluta dei record DNS manuali e unmanaged.
  - **Toggle Esclusione Singolo Dispositivo:** Switch dedicato *"Escludi da sincronizzazione DNS"* nella scheda dettaglio per escludere apparati la cui risoluzione è gestita altrove.
* **🌐 Rilevamento Reti Robusto, Fallback EERO_NETWORK_ID e Guida Zero-Reti (v1.6.1 - Issue #69):** Parsing universale dei payload eero (oggetti singoli `network`, URL, array o dizionari), fallback trasparente sulla variabile `EERO_NETWORK_ID` per account con permessi delegati o condivisi, banner guida responsive con azioni rapide e isolamento assoluto tra sessioni reali e dati demo fittizi.
* **📬 Scheduler Daily Digest Idempotente ai Riavvii & Orario Configurabile (v1.6.1 - Issue #70):** Tracciamento persistente su SQLite di `last_daily_digest_date` per eliminare lo spam di notifiche duplicate ai riavvii del container, supporto alle variabili `DAILY_DIGEST_HOUR` e `TZ` con selettore orario (00:00 - 23:00) nell'interfaccia.
* **⚡ Accuratezza Bufferbloat WAN & Localizzazione Abbreviazioni Durata (v1.6.1 - Issue #71):**
  - Riconoscimento diretto su frontend di `bufferbloat_grade`, `ping_under_load` e `bufferbloat_delta_ms` da SQLite e dalla cache RAM del poller, risolvendo il falso positivo `"n/a Non Disponibile"`.
  - Localizzazione bilingue completa dei rating Bufferbloat (*Ottimale*, *Molto Buono*, *Buono*, *Sufficiente*, *Latenza Elevata*, *Critico*, *Non Disponibile* / *Optimal*, *Very Good*, *Good*, *Fair*, *High Latency*, *Critical*, *Not Available*).
  - Abbreviazioni temporali dinamiche per i pulsanti di retention (`7gg`/`7d`, `15gg`/`15d`, `1m`/`1mo`).
* **🚀 Compattazione Selettiva Multi-Tier, Indici Timestamp & Parsing Bitrate (v1.6.1 - Issue #73, #74):**
  - Motore di compattazione incrementale che elabora esclusivamente le ore non ancora aggregate, riducendo l'impatto di CPU del 99.4% su reti con centinaia di dispositivi.
  - Nuovi indici SQLite ad albero B su espressioni temporali e sanitizzazione universale dei bitrate con unità di misura (`Mbps`, `MBit/s`, `Gbps`).
  - Endpoint di controllo integrità (`/api/system/database/integrity`) e backup deframmentato a caldo non bloccante via `VACUUM INTO` (`/api/system/database/backup`).
* **📦 Architettura 100% Offline-First & Asset Locali (v1.6.0 - Issue #58):** Indipendenza totale da CDN esterne. Tutte le librerie frontend (Tailwind, Alpine.js, Chart.js, Lucide Icons) e i font WOFF2 (*Inter* e *JetBrains Mono*) sono auto-ospitati nel container, consentendo il pieno funzionamento della dashboard anche durante blackout dell'operatore o in LAN isolate.
* **🔐 Controllo Accessi Locale (RBAC) & Setup Wizard Iniziale (v1.6.0):** Politica di sicurezza a credenziali zero-default con wizard guidato al primo avvio per la configurazione dell'account amministratore. Matrice granulare dei permessi (`Admin`, `Operator`, `Viewer`), invalidazione sessioni e supporto al deployment headless tramite variabili d'ambiente `ADMIN_USER` e `ADMIN_PASSWORD`.
* **🔍 Reverse Client Enrichment & Scoperta IPv6 ULA (v1.6.0 - Issue #57, #65):** Superamento dei limiti di routing L2 di eero scoprendo gli indirizzi IPv6 ULA locali (`fd00::/8`) via NDP e sincronizzazione AdGuard Home. Include API di ingestion `POST /api/network/enrichment/neighbors`, badge grafici dedicati **`ULA Enriched`** e potatura automatica di indirizzi obsoleti a 30 giorni.
* **🆕 Ordinamento "Recently Joined" & Badge "NEW" (v1.6.0 - Issue #60):** Tracciamento dello storico di primo accesso con timestamp persistente `first_seen`, rilevamento dispositivi nuovi (ultimi 7 giorni / 24 ore), badge visivo smeraldo "NEW" e ordinamento/filtro immediato dei client recenti.
* **🛠️ Stabilità e Concorrenza SQLite (v1.6.0 - Issue #62):** Semaforo di scrittura `_write_lock`, timeout 60s, `PRAGMA busy_timeout = 60000;` e campionamenti telemetrici sequenziali tracciati per azzerare conflitti di blocco e garantire continuità operativa al 100%.
* **📱 QR Code Wi-Fi per Reti Ospiti Aperte (v1.6.0 - Issue #63):** Generazione di QR Code conformi allo standard Wi-Fi Alliance `T:nopass` per reti ospiti prive di password con etichette contestuali aggiornate.
* **🖥️ System Monitoring & Live Log Viewer Console (v1.6.0):** Buffer circolare RAM a zero I/O su disco (1.000–10.000 voci) e persistenza SQLite, cambio dinamico a caldo del livello di logging (`DEBUG` ... `CRITICAL`), console interattiva in stile terminale con aggiornamento automatico, ricerca testuale istantanea, export log grezzo RFC-5424 e svuotamento sicuro con modale di conferma a due passaggi.
* **🏠 Homelab & Home Automation: MQTT & Home Assistant Auto-Discovery (v1.6.0):** Client MQTT asincrono resiliente (`aiomqtt`) con riconnessione a backoff esponenziale, pubblicazione della telemetria dei nodi mesh, stato WAN, traffico di rete e supporto completo a Home Assistant MQTT Auto-Discovery.
* **📈 Metriche Native Prometheus & Dashboard Grafana Ufficiale (v1.6.0):** Endpoint OpenMetrics standard (`/metrics` e `/api/metrics/prometheus`) con oltre 15 metriche hardware e di rete, corredato dalla dashboard Grafana ufficiale a 13 pannelli pronti all'uso (`deploy/grafana/eero_dashboard.json`).
* **🧩 Widget & Vista Kiosk per Dashboard Homelab (#116):** `GET /api/widget/summary` restituisce un unico JSON compatto (stato internet e cloud, punteggio di salute, throughput corrente, client connessi / ospiti / noti, nodi mesh online, ultimo speed test) per i riquadri di Homarr, Dashy, Glance o Homepage, e `/kiosk` (alias `/widget`) offre una vista ultra-leggera senza sidebar (`?compact=1`, `?refresh=`, `?theme=`, `?lang=`, 9 lingue). Servito dalla RAM senza chiamate cloud; con `REQUIRE_LOCAL_AUTH=true` è disponibile il token opzionale read-only **`WIDGET_TOKEN`** (`Authorization: Bearer`, `X-Widget-Token` o `?token=`) condiviso tra `/api/widget/summary` e `/metrics`.
* **⚙️ Impostazioni Native eero, Hub Regole & Parità UI (PR #157, Issue #152 - @todddube):** `GET`/`PUT /api/network/settings` leggono e modificano UPnP, Band Steering, WPA3, SQM, Thread e IPv6 upstream (più MLO, risparmio energetico, modalità DNS, DNS dinamico, flag temporanei, Internet di backup e stato eero Plus in sola lettura; `POST /api/network/advanced` ora applica davvero le modifiche). Aggiunge anche l'hub unificato **Port forwarding e prenotazioni DHCP** in Impostazioni > Controlli & Ospiti, le card **Cablaggio e porte** (link, velocità, vicini eero/LLDP per nodo), **Trasferimento dati** (`GET /api/network/transfer`), **Rete Thread** (`GET /api/network/thread`), la **client constellation** sui nodi mesh e miglioramenti alla sidebar espansa/compressa; vedi [docs/eero-ui-parity.md](docs/eero-ui-parity.md).
* **🗄️ Template Ufficiale Synology DSM 7.2+ Container Manager (PR #66):** Configurazione [`docker-compose.yml`](deploy/synology/docker-compose.yml) pronta all'uso per la gestione tramite *Container Manager → Progetto* su NAS Synology. Persistenza compatibile con Hyper Backup (`/volume1/docker/eero-dashboard/data`) e procedura di aggiornamento sicura via *Azione → Compila*. Consulta la [guida di installazione Synology](deploy/synology/README.md).
* **🔔 Multi-Channel Alerting: Discord Webhooks & Pushover con Allarmi Specializzati (v1.6.0 - Issue #64):** Dispatcher multicanale esteso a webhook Discord (messaggi ricchi Embed) e Pushover (notifiche push su smartphone), con 4 allarmi intelligenti specializzati (Segnale Wi-Fi Debole, Degradazione Speedtest ISP, Conflitto Indirizzi IP e Nodo Mesh Offline) e trasparenza dei canali nel report Daily Digest.
* **📰 Hub Firmware Ufficiale eeroOS & Diagnostica IA (v1.6.0 - Issue #55, #56):** Monitoraggio release eero via Zendesk e Reddit RSS, comparatore versioni flotta mesh, diagnostica in linguaggio naturale e Roaming Advisor per sticky client.
* **🌐 Multi-Network Fleet Management & Hot-Swap Dinamico (v1.5.0 - Issue #22):** Gestione di account eero multi-sede o con più reti configurate sotto lo stesso account (casa, ufficio, parenti). Garantisce la persistenza dell'elezione della rete attiva tra i cicli di polling (azzerando i reset forzati alla prima rete), invalidazione immediata della RAM cache e selettore a tendina Windows 11 Fluent nell'header con conteggio nodi mesh e client attivi. Include simulatore multi-rete duale in Demo Mode.
* **🧹 Intelligent Address Pruning & Esclusione IPv6 DNS (v1.5.0 - Issue #31 & #30):** Riconciliazione intelligente dei client sincronizzati con AdGuard Home e server DNS multipli: potatura automatica di vecchi lease DHCP scaduti e indirizzi IPv6 SLAAC temporanei non più attivi, preservando MAC fisici, subnet CIDR e alias host personalizzati (`custom-alias.lan`). Include opzioni dedicate per istanza DNS per il pruning e l'esclusione di IPv6.
* **📈 Device Data Usage Insights Suite & Widget Top Bandwidth Hogs (v1.5.0):** Suite completa di telemetria e storicizzazione consumi dati per singolo dispositivo (Ultime 24h, 7 Giorni, 30 Giorni) su tabella SQLite ad alte prestazioni (`device_usage_history`), grafici interattivi Chart.js a doppia linea (Download/Upload Mbps) nella scheda "Consumo Dati" del modale dispositivo, algoritmo di calcolo delta resiliente a standby/roaming, pulsanti `?` di aiuto contestuale, modale informativo per la trasparenza del calcolo stimato e widget "Top Bandwidth Hogs" nella dashboard con accesso diretto in un clic.
* **📊 Statistiche di Rete, Carico Mesh & Diagnostica SLA ISP (v1.5.0):** Nuova sezione Analytics con ripartizione frequenze radio (2.4/5/6 GHz e Cablato), bilanciamento carico nodi mesh, categorie apparati, fingerprinting vendor OUI, monitoraggio SLA ISP a 7/30 giorni con grafici throughput/ping a doppio asse Y, tooltip scuri interattivi con anteprima dispositivi e Centro Esportazione Dati aperto in standard RFC 4180 CSV e JSON strutturato.
* **🔒 Hardening di Sicurezza & Vulnerability Remediation (v1.5.0 - 4 Advisory GHSA):** Protezione di sicurezza avanzata con middleware anti-CSRF e controllo `CORS_ORIGINS`, sanitizzazione automatica delle password Wi-Fi dall'overview pubblico, disattivazione di default della documentazione interattiva `/docs` (`API_DOCS`) e permessi restrittivi `0600` per il token cloud in `session.json`.
* **🌐 Visibilità & Ricerca Indirizzi IPv6 Dispositivi (v1.5.0 - Issue #43):** Piena visibilità e ricerca istantanea sia per indirizzi IPv6 Global Unicast / SLAAC che Link-Local (`fe80::`), con pulsante di copia negli appunti con 1 clic nel modale apparato e badge discreto nella tabella dispositivi.
* **🎨 Design Windows 11 Fluent & Dual Theme Engine (v1.4.0):** Restyling estetico con effetti Mica/Acrylic, Segoe UI Variable font stack, bordi stratificati e selettore a 3 stati (☀️ Chiaro / 🌙 Scuro / 💻 Sistema Auto) con zero sfarfallio al caricamento e ricolorazione dinamica dei grafici Chart.js.
* **📐 Navigazione a Barra Laterale Collassabile & Controlli Rapidi (v1.4.0):** Menu di navigazione verticale a sinistra in stile Windows 11 Fluent con modalità espansa (`256px`) e collassata (`68px`), animazioni fluide con margine principale dinamico, perfetta centratura geometrica 44x44px delle icone in modalità compatta con micro-badge d'angolo, salvataggio dello stato in `localStorage`, pulsanti dedicati di espansione/collasso (`<<` / `>>` e hamburger nell'header), controlli rapidi **Gaming Focus Mode** e **Demo Mode** integrati nella barra e indicatore grafico verde smeraldo brillante ad alta visibilità a simulazione attiva.
* **❤️ Diagnostica Avanzata & Breakdown Health Score a 4 Pilastri (v1.4.0 - Issue #15):** Badge circolare dell'Health Score interattivo e cliccabile con finestra modale esplicativa basata su 4 pilastri (**Topologia Mesh, Gateway WAN, Qualità Segnale Client RSSI, Bilanciamento Canali**), analisi puntuale delle penalità attive (nodi offline, client degradati, latenza) e raccomandazioni intelligenti per massimizzare la stabilità di rete.
* **🛡️ Multi-Engine DNS Synchronizer Suite (v1.4.0):** Sincronizzazione automatica e simultanea verso molteplici server DNS eterogenei (es. 2 AdGuard Home + 1 Pi-hole / Technitium) con test individuali e sync globale.
* **🔄 Auto-Update Docker in-App a 1-Clic & Controllo Versioni (v1.4.0):** Verifica automatica e manuale di nuove release su Docker Hub e GitHub, badge di notifica animato nell'header e aggiornamento del container in 1 clic tramite Watchtower (`WATCHTOWER_URL` e `WATCHTOWER_TOKEN`) o comando assistito per terminale.
* **📶 Qualità Segnale Wi-Fi & Copertura Mesh (v1.4.0):** Storicizzazione continua su database SQLite (`device_signal_history`) dei valori RSSI (dBm), bande e bitrate dei dispositivi wireless, KPI del segnale medio di casa, grafico temporale Chart.js interattivo (24h/7g) e Weak Signal Watchlist con suggerimenti di posizionamento nodi mesh.
* **🖥️ Telemetria Hardware & Ordinamento Interattivo:** Tabella completa con badge cromatici per frequenza (**2.4 GHz, 5 GHz, 6 GHz, Cablato Ethernet**), canali Wi-Fi (`CH 11`, `CH 36`, ecc.), integrazione profilo utente eero (`👤 [Nome Profilo]`), nodo di attestazione, potenza segnale RSSI (dBm), velocità di link PHY, **indicatori visivi IP Statico vs DHCP**, **ordinamento interattivo per colonna (Nome, IPv4, Profilo, Nodo, Banda, Segnale, Stato)** e **barra dei titoli bloccata (Sticky Header)**.
* **🛡️ Sincronizzazione Nativa AdGuard Home Multi-Istanza:** Pannello di configurazione visuale dedicato per sincronizzare in automatico e in modo continuo i nomi dei dispositivi, MAC, tag ufficiali AdGuard (`device_laptop`, `device_phone`, `device_pc`, ecc.) e IP verso **uno o molteplici server DNS AdGuard Home** (es. DNS Primario e Secondario) con supporto alla sincronizzazione silenziosa in background.
* **⚙️ Prenotazioni DHCP & Port Forwarding:** Scheda dettaglio dispositivo con sincronizzazione nomi sul cloud eero, categorie, note locali, preferiti (⭐), **prenotazione IP statico con rilevamento intelligente dei conflitti** e **gestione regole di apertura porte (Port Forwarding)**.
* **🌍 Supporto Multilingua (i18n):** Interfaccia in 9 lingue (**inglese predefinito, italiano, francese, spagnolo, tedesco, olandese, portoghese, polacco, greco**) con selettore istantaneo nella barra superiore e salvataggio permanente delle preferenze.
* **⚡ Speed Test & Diagnostica Prestazioni:** Esecuzione test manuali e schedulati (es. ogni 12h) con storico completo di Download, Upload, Ping (Latenza) e calcolo delle medie e dei picchi massimi.
* **📱 Smart Guest Wi-Fi con QR Code Dual-Theme:** Generatore automatico di QR Code standard Wi-Fi (`WIFI:S:...;T:WPA;P:...;;`) con sfondo bianco puro ottimizzato per la modalità chiara (Light Mode) e ardesia per la modalità scura (Dark Mode), sincronizzazione istantanea al cambio tema, attivazione/disattivazione con un clic e generazione sicura di password.
* **🎮 Gaming & Focus Mode (One-Click Low Latency):** Pulsante a un clic che mette automaticamente in pausa il traffico di background di apparati secondari e IoT preconfigurati per azzerare il jitter e la latenza durante sessioni di gaming o videoconferenze.
* **🔔 Notifiche Telegram, Webhook & Daily Digest:** Avvisi in tempo reale per la connessione di nuovi dispositivi sconosciuti (Intruder Alert) e nodi mesh offline, supportati dal **registro persistente SQLite (`known_devices`)** che previene notifiche duplicate al riavvio del container, toggle dedicati di abilitazione e report digest giornaliero dettagliato.
* **📖 Manuale Utente Integrato & Changelog:** Documentazione completa navigabile con ricerca full-text, tooltip contestuali, sommario delle release con link a GitHub e modale dedicato About & Dedica Open Source.
* **🛡️ Zero-Latency In-Memory Poller:** Cache in memoria RAM per rispondere all'interfaccia con latenza zero senza sovraccaricare le API eero (protezione da rate limiting).
* **✨ Modalità Demo:** Simulatore integrato per testare l'applicazione senza inserire credenziali reali.

---

## 🛠️ Stack Tecnologico

* **Backend:** Python 3.12 (`python:3.12-alpine` Multi-Stage Build con Utente Non-Root), FastAPI >= 0.115, Uvicorn >= 0.32, Pydantic v2, `asyncio`.
* **Client HTTP:** `httpx` (client asincrono per le REST API eero 2.2 e 2.3).
* **Database & Storico:** SQLite asincrono con `aiosqlite` (WAL mode).
* **Frontend:** HTML5 semantico, Vanilla CSS / Tailwind CSS, Alpine.js (v3.14+), Chart.js (v4.4+).
* **Containerizzazione:** Docker e Docker Compose (Multi-Arch `linux/amd64` e `linux/arm64`).

---

## 🚀 Avvio Rapido

> **📦 Oltre Docker (v1.8.x):** I pacchetti e template per **Linux nativo** (`systemd` / `.deb` / `.rpm`), **Proxmox VE LXC**, **Unraid** e **Synology DSM 7.2+** sono inclusi nella **`v1.8.2`** (Opzioni C–F qui sotto). Unraid e Synology sono in **beta**: segnalazioni benvenute nelle issue [#120](https://github.com/EnricoFlammini/Dashboard_EERO/issues/120) e [#121](https://github.com/EnricoFlammini/Dashboard_EERO/issues/121). Il **pacchetto Python (`pipx`)** arriva con la **`v1.8.3`** (Opzione G). L'**Add-on Home Assistant** (`v1.8.3`) e le app Desktop **Windows** (`.exe`) e **macOS** (`.dmg`) (`v1.8.4`) sono pianificati nelle [milestone](https://github.com/EnricoFlammini/Dashboard_EERO/milestones).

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

### Opzione C: NAS Synology (Container Manager DSM 7.2+, Beta)

Template Docker Compose preconfigurato e guida passo-passo per Synology DSM 7.2+ Container Manager (nessuna clonazione Git necessaria, compatibile con Hyper Backup, `EERO_RUNTIME=synology` e sidecar opzionale Watchtower HTTP API):  
👉 Consulta la [Guida di Installazione Synology](deploy/synology/README.md) e il template [`deploy/synology/docker-compose.yml`](deploy/synology/docker-compose.yml).

### Opzione D: Unraid (Beta)

Template Unraid preconfigurato con porta WebUI `8085`, percorso dati `/mnt/user/appdata/eero-dashboard` e `EERO_RUNTIME=unraid`. Va installato a mano finché non sarà in Community Applications:  
👉 Consulta [`unraid/README.md`](unraid/README.md) e [`unraid/eero-dashboard.xml`](unraid/eero-dashboard.xml).

### Opzione E: Proxmox VE LXC

Esecuzione in un container LXC Debian 12 o 13 unprivileged senza Docker (~60–90 MB RAM):  
👉 Consulta [`deploy/proxmox/README.md`](deploy/proxmox/README.md) (`ct/eero-dashboard.sh` e `install/eero-dashboard-install.sh`).

### Opzione F: Linux Nativo (`systemd`, Raspberry Pi OS, `.deb`, `.rpm`)

Installer one-liner per Debian/Ubuntu/Raspberry Pi OS/Fedora/RHEL/Rocky/Alma con unit `systemd` hardened e script di build `.deb` / `.rpm`:  
👉 Consulta [`deploy/linux/README.md`](deploy/linux/README.md) (`install.sh`, `build-deb.sh`, `build-rpm.sh`).

### Opzione G: Pacchetto Python (`pipx`, v1.8.3+)

Per Linux, macOS o Windows con Python 3.11+ e [pipx](https://pipx.pypa.io), senza Docker:

```bash
pipx install eero-dashboard
eero-dashboard
```

Apri `http://localhost:8085`. Usa `--host 0.0.0.0` per raggiungerla da altri dispositivi, `--port` per cambiare porta, `--data-dir` per scegliere la cartella dei dati. Si aggiorna con `pipx upgrade eero-dashboard`.

> [!TIP]
> **🔄 Nota sull'Aggiornamento del Container & Cache Browser:**
> Quando aggiorni il container a una nuova versione dell'immagine, i file statici includono automaticamente query string di versione (`?v=...`) per il cache-busting. Tuttavia, se il tuo browser mantiene file JavaScript o CSS memorizzati nella cache locale precedente, esegui un ricaricamento forzato (`Ctrl + F5` su Windows/Linux o `Cmd + Shift + R` su macOS) oppure svuota la cache del browser per assicurarti che tutte le nuove funzionalità grafiche vengano caricate correttamente.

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

## ⚙️ Variabili d'Ambiente

| Variabile | Default | Descrizione |
|---|---|---|
| `HOST_PORT` | `8085` | Porta esposta sulla macchina host |
| `DATA_DIR` | `/app/data` | Directory interna per i file SQLite e sessione |
| `POLL_INTERVAL` | `30` | Intervallo di campionamento dalle API eero in secondi (predefinito nei file compose e negli installer forniti; `10` se la variabile non è impostata) |
| `HISTORY_RETENTION_DAYS` | `30` | Giorni di conservazione dello storico prima della pulizia automatica |
| `SPEEDTEST_INTERVAL_HOURS` | `12` | Intervallo di esecuzione dello Speed Test automatico (ore, 0 per disattivare) |
| `DEMO_MODE` | `false` | Se impostato su `true`, abilita la simulazione completa di una rete eero |
| `API_DOCS` | `false` | Abilita la documentazione interattiva delle API su `/docs`, `/redoc` e `/openapi.json` (lasciare disattivato se non serve: senza `REQUIRE_LOCAL_AUTH=true` chiunque sulla rete può chiamare le API) |
| `ADMIN_USER` | `admin` | Nome utente iniziale per l'amministratore (setup headless) |
| `ADMIN_PASSWORD` | *(vuoto)* | Password iniziale amministratore per setup headless (se vuoto, viene mostrato il wizard web al primo avvio) |
| `REQUIRE_LOCAL_AUTH` | `false` | Richiede autenticazione locale obbligatoria per le chiamate API |
| `MQTT_ENABLED` | `false` | Abilita il client MQTT e l'auto-discovery per Home Assistant |
| `DISCORD_WEBHOOK_URL` | *(vuoto)* | URL webhook Discord per notifiche grafiche Rich Embed |
| `PUSHOVER_USER_KEY` | *(vuoto)* | User Key dell'account Pushover per notifiche push |
| `PUSHOVER_API_TOKEN` | *(vuoto)* | Token applicativo per notifiche push Pushover |
| `TELEGRAM_BOT_TOKEN` | *(opzionale)* | Token del Bot Telegram per invio allarmi e digest |
| `TELEGRAM_CHAT_ID` | *(opzionale)* | Chat ID Telegram destinatario |
| `DAILY_DIGEST_HOUR` | `21` | Ora di invio del riepilogo giornaliero (0-23 nel fuso locale) |
| `TZ` | `Europe/Rome` | Fuso orario dell'applicazione per timestamp e riepilogo giornaliero (default nei compose forniti; l'immagine senza compose usa `UTC`) |
| `EERO_NETWORK_ID` | *(vuoto)* | ID specifico della rete eero da monitorare (utile per account con reti multiple o permessi delegati) |
| `PUBLIC_IP_LOOKUP` | `true` | Rileva il vero IPv4 pubblico esterno via HTTPS (cache 30 min) quando l'eero riporta un IP WAN privato o CGNAT (`false` disabilita il controllo esterno) |
| `OUTAGE_CHECK_TARGETS` | *(vuoto)* | Indirizzi (`ip:porta, ...`) contattati ogni 30 secondi dal registro delle interruzioni Internet. Vuoto = `1.1.1.1:443, 8.8.8.8:443, 9.9.9.9:443`; `off` disattiva i controlli |
| `MQTT_LIVE_INTERVAL` | `0` | Intervallo rapido opzionale in secondi (`0` = disattivato) per pubblicare i sensori WAN live e numero client su MQTT |
| `CUSTOM_DNS_SERVERS` | *(vuoto)* | Indirizzi IP dei server DNS locali (separati da virgola) per risolvere FQDN interni nel container |
| `CUSTOM_DNS_DOMAINS` | *(vuoto)* | Regole split-DNS per dominio (es. `*.casa.lan=192.168.4.13`) |
| `WEBHOOK_URL` | *(opzionale)* | Endpoint HTTP POST per inoltro eventi in formato JSON |
| `APPRISE_URLS` | *(vuoto)* | URL Apprise separati da virgola o spazio (Microsoft Teams Workflows, Slack, Google Chat, Gotify, Matrix, Email, 100+ servizi) |
| `CORS_ORIGINS` | *(vuoto)* | Origini browser aggiuntive autorizzate a chiamare le API, separate da virgola (es. `http://homeassistant.local:8123`). Lasciare vuoto salvo che un'altra web app debba chiamare le API della dashboard dal browser. Le richieste di modifica (POST/PUT/PATCH/DELETE) da qualsiasi altra origine web ricevono 403; i client senza header `Origin` (curl, Home Assistant REST, script) non sono toccati. Se un reverse proxy riscrive l'header `Host` senza impostare `X-Forwarded-Host`, aggiungere qui l'URL pubblico della dashboard. `*` ripristina il vecchio comportamento aperto a tutti (sconsigliato). |
| `FRAME_ANCESTORS` | *(vuoto)* | Origini autorizzate a incorporare la dashboard in un iframe, separate da virgola, es. Homarr, Dashy o Glance (`https://homarr.home.lan,http://192.168.1.10:7575`). Inviato come CSP `frame-ancestors` al posto di `X-Frame-Options: SAMEORIGIN`. Se vuoto, solo la dashboard stessa può incorporarsi. Il login dentro l'iframe funziona solo se la pagina che lo incorpora è sullo stesso sito (stesso dominio, o stesso IP su un'altra porta), perché il cookie di sessione è `SameSite=Lax`. `*` consente a qualsiasi sito di incorporare la dashboard (sconsigliato). |
| `WIDGET_TOKEN` | *(vuoto)* | Token opzionale read-only che autorizza l'accesso a `/kiosk`, `/api/widget/summary` e `/metrics` (`/api/metrics/prometheus`, `/api/metrics/export`) quando `REQUIRE_LOCAL_AUTH=true` (via `Authorization: Bearer`, `X-Widget-Token` o `?token=`). |
| `WATCHTOWER_URL` | *(vuoto)* | Indirizzo dell'API HTTP di Watchtower (es. `http://watchtower:8080`): attiva il pulsante di aggiornamento con 1 clic |
| `WATCHTOWER_TOKEN` | *(vuoto)* | Token di Watchtower, uguale a `WATCHTOWER_HTTP_API_TOKEN` |
| `DASHBOARD_LANG` | `en` | Lingua predefinita di interfaccia, messaggi API e avvisi |
| `EERO_USER_TOKEN` | *(vuoto)* | Token di sessione eero fisso: se impostato, il login con codice non viene mai richiesto |

---

## 💾 Persistenza dei Dati & Backup

Tutti i dati risiedono nella cartella montata `./data`:
* **`metrics.db`**: Database SQLite con storico prestazioni, metadati e allarmi.
* **`session.json`**: Token di autenticazione eero 2FA. Scritto con permessi `0600` (solo il proprietario). Su Linux il container gira con un proprio utente (UID 10001), quindi per leggerlo dall'host (ad es. per copiare `user_token` in `EERO_USER_TOKEN` o per il backup) serve `sudo cat ./data/session.json` oppure `docker exec eero_custom_dashboard cat /app/data/session.json`.

```bash
# Esempio di backup rapido
tar -czvf eero_dashboard_backup_$(date +%F).tar.gz ./data
```

---

## 🔔 Riferimento Webhook & Integrazione DNS (AdGuard Home / Pi-hole)

Quando viene impostata la variabile `WEBHOOK_URL` in `.env` (o tramite il pannello Impostazioni nell'interfaccia web), la dashboard invia automaticamente una richiesta `HTTP POST` con un payload JSON all'accadere di eventi critici sulla rete.

### Tipologie di Eventi Webhook & Payload JSON

* **`new_device` (Rilevamento Nuovo Dispositivo):** Inviato istantaneamente quando un dispositivo si collega per la prima volta. Contiene `hostname`, `ip`, `mac`, frequenza Wi-Fi e nodo eero di connessione.
* **`node_offline` (Nodo Mesh Disconnesso):** Inviato quando un Beacon o il Gateway perde la connessione.
* **`daily_digest` (Report Giornaliero):** Inviato alle 21:00 (o su richiesta) con salute/stabilità della linea (`health_score`, `line_stability`), ripartizione dispositivi per banda Wi-Fi (6 GHz, 5 GHz, 2.4 GHz, cablati), stato nodi mesh e velocità WAN/ping del gateway.

### Sincronizzazione Nomi Dispositivi con AdGuard Home & Pi-hole

1. **Export Formato File `/etc/hosts` / `dnsmasq`:**  
   `GET http://<dashboard-ip>:8085/api/devices/export/hosts?domain_suffix=lan`  
   Restituisce l'elenco dei dispositivi attivi nel formato compatibile con file hosts e regole DNS personalizzate.
2. **Export Formato JSON AdGuard Home (`/control/clients`):**  
   `GET http://<dashboard-ip>:8085/api/devices/export/adguard`  
   Restituisce un array JSON strutturato per il provisioning diretto dei client in AdGuard.  
   *(Aggiungi `?include_ipv6=false` per escludere gli indirizzi IPv6 dagli identificatori client).*
3. **Script di Sincronizzazione Python Automatico:**  
   È disponibile lo script pronto all'uso [`scripts/adguard_sync.py`](scripts/adguard_sync.py) eseguibile manualmente o via cron:
   ```bash
   python scripts/adguard_sync.py --eero http://localhost:8085 --adguard http://192.168.4.2:80 --user admin --pass MiaPassword

   # Se gli indirizzi temporanei IPv6 creano instabilità o duplicati nei log DNS, puoi escluderli:
   python scripts/adguard_sync.py --drop-ipv6
   # (oppure imposta la variabile d'ambiente EERO_DROP_IPV6=true)
   ```
4. **Reverse Client Enrichment & Scoperta ULA via NDP (v1.6.0 - Issue #57):**  
   Nelle reti dual-stack con resolver DNS locale (AdGuard Home), i client interrogano il DNS usando indirizzi IPv6 ULA (`fd00::/8`). Poiché questo traffico Layer 2 locale non attraversa il router verso la WAN, il cloud eero non ne ha visibilità. La Dashboard risolve il problema tramite:
   * **Pull & Probe Automatico:** Scansione periodica dei client orfani/bare IP da AdGuard Home (`auto_clients`), probe ICMPv6 asincrono e risoluzione del MAC address reale tramite tabella di vicinato (`ip -6 neigh`).
   * **API REST di Ingestion Universale:** Uno script di 1 riga o cron sull'host AdGuard può inviare direttamente le tabelle NDP alla dashboard:
     ```bash
     curl -X POST http://<dashboard-ip>:8085/api/network/enrichment/neighbors \
       -H "Content-Type: application/json" \
       -d '{"source": "adguard-host", "mappings": [{"ip": "fd4c:b590:10fa:1:xxxx:xxxx:9390", "mac": "AA:BB:CC:DD:EE:FF", "type": "ULA"}]}'
     ```
   * **Chiusura del Ciclo ("Full-Circle"):** Alla sincronizzazione successiva, l'indirizzo ULA scoperto viene registrato nel client ufficiale su AdGuard Home, azzerando i client anonimi!

> 🛡️ **Integrazione Nativa AdGuard Home in-App:** Puoi configurare AdGuard Home direttamente dalla scheda **Automazioni & Controlli** con test di connessione in 1 clic, sincronizzazione automatica continua in background e pulsante "Sincronizza Ora Tutti i Client"!

---

## 🧑‍💻 Sviluppo Locale (esecuzione dai sorgenti)

Utile per provare un branch o una fix nel browser senza costruire un'immagine Docker.

```bash
# 1. Setup una tantum: virtualenv + dipendenze (Python 3.12+)
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. Avvia un'istanza isolata in Modalità Demo su http://localhost:8099
#    (rete simulata, directory dati temporanea, nessun login eero richiesto)
mkdir -p /tmp/eero-demo-data
DEMO_MODE=true DATA_DIR=/tmp/eero-demo-data ADMIN_USER=qa ADMIN_PASSWORD='cambiami' \
  .venv/bin/uvicorn app.main:app --port 8099 --reload
```

Apri **http://localhost:8099**, accedi con `ADMIN_USER` / `ADMIN_PASSWORD` impostati sopra e usa il selettore 🇮🇹/🇬🇧 nella sidebar per cambiare lingua. `--reload` riavvia il server quando cambia un file `.py`; per `index.html`, `app.js` o i JSON delle lingue basta ricaricare la pagina. Gli asset statici sono versionati per build number: se `app.js` sembra in cache, usa un hard refresh (Ctrl/Cmd+Shift+R).

* **Con il tuo account eero reale:** togli `DEMO_MODE` e punta `DATA_DIR` a una directory privata, es. `DATA_DIR=./data`. Il login OTP funziona esattamente come in Docker. Tieni quella directory fuori da git: contiene `session.json` e il database SQLite.
* **Build container del tuo working tree:** `docker compose -f docker-compose.dev.yml up -d --build` costruisce il checkout corrente e lo espone sulla porta **8084** con `./data` montato.
* **Prima di aprire una PR:** esegui la suite pre-rilascio. Usa di default una `DATA_DIR` temporanea, quindi non tocca mai un'installazione reale.
  ```bash
  .venv/bin/python scripts/run_pre_release_tests.py
  ```
* **Traduzioni:** ogni stringa visibile all'utente vive in `app/static/locales/<lang>.json` (frontend) e `app/i18n_locales/<lang>/*.json` (backend). Aggiungi la chiave in ogni lingua di `SUPPORTED_LANGUAGES`; la suite di test verifica la parità delle chiavi.
* **Manuale & changelog:** i capitoli del manuale in-app vivono in `app/i18n_locales/<lang>/manual/<NN>_<slug>.md` (front matter `id`/`title`/`icon`/`summary` + corpo Markdown) e il sommario delle release in `app/i18n_locales/<lang>/changelog_summary.md`; un file mancante ricade su quello inglese.
* **`DASHBOARD_LANG`** accetta qualsiasi codice presente in `SUPPORTED_LANGUAGES` (`app/i18n.py`: `en`, `it`, `fr`, `es`, `de`, `nl`, `pt`, `pl`, `el`).

### Aggiungere una lingua

Nessuna parte del codice presuppone un insieme fisso di lingue: ogni campo localizzato dei payload è una mappa `<campo>_i18n` costruita da `SUPPORTED_LANGUAGES`. Per aggiungere ad esempio il tedesco (`de`):

1. Aggiungi `"de"` a `SUPPORTED_LANGUAGES` in `app/i18n.py`.
2. Crea `app/static/locales/de.json` (stringhe frontend; copia `en.json` e traduci, stesse chiavi e stessi segnaposto `{param}`).
3. Crea `app/i18n_locales/de/*.json` (cataloghi backend: i 26 namespace di `app/i18n_locales/en/`, stesse chiavi e segnaposto).
4. Facoltativo: aggiungi una voce `languageFlags` e una regione BCP 47 in `dateLocales` per `de` in `app/static/js/app.js` (il selettore nell'header ripiega sul codice in maiuscolo).
5. Aggiungi i file del manuale e del changelog per la nuova lingua (manuale e changelog integrati sono file per lingua).

La suite pre-rilascio verifica la parità di chiavi e segnaposto rispetto a `en` per ogni lingua di `SUPPORTED_LANGUAGES`. I campi legacy `<campo>_it` / `<campo>_en` restano nelle API per i client più vecchi e sono derivati dalle mappe.

---

## 🤖 Fonti, Riconoscimenti & Sviluppo Assistito da AI

Questo progetto si basa e si ispira al lavoro pionieristico della community open-source e dell'home automation:
* **Sviluppo Assistito da AI:** Progettato e realizzato con l'ausilio di strumenti avanzati di intelligenza artificiale (Google DeepMind / Antigravity) per l'ingegneria del software, il design dell'interfaccia e la localizzazione bilingue, curato e mantenuto da **Enrico Flammini**.
* **[`343max/eero-client`](https://github.com/343max/eero-client):** La libreria di riferimento originaria per il reverse-engineering e l'esplorazione delle REST API private del cloud eero.
* **[Home Assistant Community](https://github.com/home-assistant/core):** Per gli studi approfonditi sui flussi di autenticazione 2FA e la stabilità delle chiamate di telemetria.
* **[AdGuard Home](https://github.com/AdguardTeam/AdGuardHome) & [Pi-hole](https://github.com/pi-hole/pi-hole):** Per gli standard e l'ispirazione nella gestione della risoluzione DNS locale e mappatura host.

### 🏆 Ringraziamenti Speciali & Community Hall of Fame
Un ringraziamento sincero a tutti gli utenti e contributori open-source che con issue, test e proposte hanno reso possibile l'evoluzione della suite:
* **[@jpatchMC](https://github.com/jpatchMC):** Sincronizzazione con più server DNS e pulizia degli indirizzi (#17, #31), indirizzi IPv6 (#43, #57, #65), risorse locali senza Internet (#58), log nell'app (#59), DNS personalizzati (#98) e porte del gateway con più nodi (#182).
* **[@todddube](https://github.com/todddube):** Schede dei dispositivi e immagini eero (#107), schermata di manutenzione (#139), IP pubblico e doppio NAT (#140, #146), dispositivi ospiti e widget (#155), impostazioni eero, cablaggio e Thread (#157), guida Synology (#66, #141), aggiornamenti con Watchtower (#197) e traduzioni complete (#78, #79, #94, #97); inoltre barra dei Dispositivi (#138), inserimento con `FRAME_ANCESTORS` (#147), correzioni dell'accesso (#75, #148), gestione del badge "NEW" (#76) e correzioni del pulsante Echo (#149, #150).
* **[@Hatton920](https://github.com/Hatton920):** Punteggio di salute della rete (#15), velocità dei collegamenti via cavo (#14), avvisi sui nodi offline (#34, #85), storico speed test più pulito (#35), tema di sistema (#86), impostazioni da telefono (#158), rinnovo dell'accesso (#198) ed elenchi richiudibili (#203).
* **[@carbones73](https://github.com/carbones73):** Sicurezza (6 avvisi: richieste da altri siti, password Wi-Fi, documentazione API, permessi del file di sessione, credenziali DNS, verifica TLS), solo dati reali senza valori inventati (#47, #48, #52, #56), bande 5 e 6 GHz distinte correttamente (#50), gateway principale (#49) e avvisi quando il cloud eero non risponde (#55).
* **[@markharrison](https://github.com/markharrison):** Dispositivi Amazon Echo che estendono la rete (#96, #135) e tracciamento in Home Assistant tramite MQTT: stato offline, ultima connessione, dispositivi nuovi e rimossi (#92, #101, #103, #128).
* **[@stevehoek](https://github.com/stevehoek):** Passaggio tra più reti (#37), riepilogo giornaliero in inglese e senza invii ripetuti (#38, #70), qualità del segnale in tempo reale (#110), inserimento in altre dashboard e schermata di manutenzione (#116, #117) e causa del problema dei DNS forzati (#153).
* **[@DannyFeliz](https://github.com/DannyFeliz):** Layout su telefono e tablet (#46), filtri per frequenza (#44), pagine e filtri conservati nell'indirizzo (#45), dispositivi aggiunti di recente e badge NEW (#60) e finestra di accesso compatibile con 1Password (#142).
* **[@SecurityJon](https://github.com/SecurityJon):** Dispositivi ospiti separati da quelli di casa (#131), riconoscimento delle password Pi-hole in sola lettura (#132), nomi personalizzati in Top Bandwidth Hogs (#133) e record Pi-hole creati a mano conservati (#134).
* **[@richlilly2004](https://github.com/richlilly2004):** Notifiche Apprise per Teams, Slack e oltre 100 servizi (#111), sincronizzazione Pi-hole con caratteri speciali nei nomi (#83), niente raffica di avvisi al primo accesso (#112) e orario corretto del riepilogo giornaliero (#113).
* **[@rvs007](https://github.com/rvs007):** Notifiche Pushover (#100), template Unraid (#120), totali di download e upload invertiti (#144) e proposta di statistiche radio Wi-Fi (#145).
* **[@WillFulmer](https://github.com/WillFulmer):** QR Code per reti ospiti senza password (#63), canali di invio chiari nel riepilogo giornaliero (#64) e controllo dell'integrità del database (#74).
* **[@jonmacdonald](https://github.com/jonmacdonald):** Errori di blocco del database (#62), gateway principale dietro uno switch (#26) e aggiornamenti più semplici su Synology (#121).
* **[@RowdyAtl](https://github.com/RowdyAtl):** Scoperta dei consumi gonfiati (#136) e classifica corretta sulle 24 ore in Top Bandwidth Hogs (#151).
* **[@Huyvux12](https://github.com/Huyvux12):** Contatori di traffico che non saltano più per le piccole correzioni di eero (#137).
* **[@mcaptur](https://github.com/mcaptur):** Speed test oltre i 2 Gbps non più scartati (#154).
* **[@lnlyssg](https://github.com/lnlyssg):** Impostazioni eero, luminosità dei LED e port forwarding in un solo posto (#152).
* **[@XprofQ](https://github.com/XprofQ):** Bufferbloat mostrato correttamente (#71) e molte correzioni di lingua e grafica (#71, #84).
* **[@onefish2](https://github.com/onefish2):** Indirizzo giusto per gli host con più IP e rimozione dei vecchi record Pi-hole (#72).
* **[@tekzer0](https://github.com/tekzer0):** Riconoscimento della rete con ogni tipo di account (#69) e richiesta dell'app per Home Assistant (#123).
* **[@mrtekkid](https://github.com/mrtekkid):** Molta meno CPU usata per compattare lo storico (#73).
* **[@jimcampbell100](https://github.com/jimcampbell100):** Idea della gestione di più reti eero con un solo account (#22).
* **Bug Hunter & Tester:** Grazie a **@BaRaD5** (query DNS #24, IP pubblico #115, Proxmox #119), **@nextlevel2023** e **@davidpshaw** (accesso con Amazon #18, #93), **@le0-o0o** (firewall IPv6 e ntfy #90), **@phutmacher**, **@ncolon** e **@tef67** (gateway principale in modalità bridge #19, #105, #129), **@txrangersxx** (rete non trovata #33) e u/djbills su Reddit (tag Docker).

---

## 📄 Licenza / License

Distribuito sotto licenza **MIT**. Consulta il file [LICENSE](LICENSE) per i dettagli completi.  
Copyright (c) 2026 Enrico Flammini.
