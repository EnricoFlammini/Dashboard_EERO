# eero Dashboard: reference

Everything that is not needed to get started: the full feature list, configuration, the REST API and webhooks, DNS integrations and development. The [README](../README.md) has the short version: what it is, how to run it and how to use it.

---

- [🌟 Key Features](#features)
- [🛠️ Tech Stack](#tech-stack)
- [⚙️ Environment Variables](#environment-variables)
- [📡 Webhook Payload & Event Schema](#webhook-schema)
- [💾 Data Persistence & Backup](#data-backup)
- [🔔 Webhooks & REST API Reference](#api-webhooks)
- [🛡️ AdGuard Home & Pi-hole DNS Integration](#dns-integration)
- [🧑‍💻 Local Development (run from source)](#local-development)

---

<a name="features"></a>
## 🌟 Key Features

* **🌐 Internet Outage Log, Pi-hole Clean-up, Sign-in Length & Home Assistant App (v1.8.3 - Issues #99, #123, #163, #198, #220):** Local outage checks with history and export (`OUTAGE_CHECK_TARGETS`), automatic removal of the obsolete Pi-hole records the dashboard created, "Stay signed in" for 7, 30, 90 or 365 days, reverse proxy subpaths (`X-Forwarded-Prefix`) and an experimental Home Assistant app ([`deploy/home-assistant`](../deploy/home-assistant/README.md)), eero cloud call counters in Logs, and notifications that fit phone screens.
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
* **⚙️ Native eero Settings, Rules Hub & UI Parity (PR #157, Issue #152 - @todddube):** `GET`/`PUT /api/network/settings` read and update UPnP, Band Steering, WPA3, SQM, Thread, and IPv6 upstream (plus read-only MLO, power saving, DNS mode, DDNS, temporary flags, backup internet, and eero Plus status; `POST /api/network/advanced` now applies real changes). Also adds a unified **Port forwards & DHCP reservations** hub under Settings > Controls & Guests, **Wiring & ports** (per-node link, speed, eero/LLDP neighbours), **Data transfer** (`GET /api/network/transfer`), read-only **Thread** status (`GET /api/network/thread`), mesh node **client constellation** dots, and collapsed/expanded sidebar improvements; see [docs/eero-ui-parity.md](eero-ui-parity.md).
* **🗄️ Synology DSM 7.2+ Container Manager Template (PR #66):** Ready-to-paste [`docker-compose.yml`](../deploy/synology/docker-compose.yml) designed for Synology Container Manager projects. Uses persistent `/volume1/docker/eero-dashboard/data` bind mount (Hyper Backup friendly) and safe update workflow via *Action → Build*. See the [Synology deployment guide](../deploy/synology/README.md).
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
* **🌍 Real-Time Multi-Language (i18n):** Native interface in **nine languages** (English by default, plus Italian, French, Spanish, German, Dutch, Portuguese, Polish and Greek) with instant live switcher and permanent preference persistence.
* **⚡ Speed Test & Performance Analytics:** Manual and scheduled automated speed tests (e.g. every 12 hours) with historical charts (Download, Upload, Ping/Latency) and aggregate statistics.
* **📱 Dynamic Dual-Theme Guest Wi-Fi QR Code:** Scannable Wi-Fi QR Code generator (`WIFI:S:...;T:WPA;P:...;;`) with pure white background for Light Mode and dark slate for Dark Mode, instant theme synchronization, one-click enable/disable, and secure password generation.
* **🎮 One-Click Gaming Focus Mode:** Low-latency automation that temporarily pauses non-essential streaming/IoT devices to eliminate jitter during competitive gaming or video calls.
* **🔔 Telegram Bot, Webhook Alerts & Daily Digest:** Instant notifications on new unknown device connections (Intruder Alert) and offline mesh nodes, backed by a **persistent SQLite registry (`known_devices`)** ensuring zero duplicate alerts on container restarts, plus dedicated activation toggles and rich live daily digests.
* **📖 Interactive In-App User Manual & Changelog:** Fully searchable embedded documentation, release notes summary with GitHub link, and dedicated About & Open Source modal.
* **🛡️ Zero-Latency RAM Cache:** Asynchronous in-memory background poller eliminating eero API rate-limiting.
* **✨ Demo Mode Simulator:** Test and explore all dashboard features without real credentials.

---

<a name="tech-stack"></a>
## 🛠️ Tech Stack

* **Backend:** Python 3.12 (`python:3.12-alpine` Multi-Stage Build & Non-Root User), FastAPI >= 0.115, Uvicorn >= 0.32, Pydantic v2, `asyncio`.
* **HTTP Client:** `httpx` (async client for the eero REST API 2.2 and 2.3).
* **Storage:** Async SQLite with `aiosqlite` (WAL mode).
* **Frontend:** Semantic HTML5, Vanilla CSS / Tailwind CSS, Alpine.js (v3.14+), Chart.js (v4.4+).
* **Containerization:** Docker & Docker Compose (Multi-Arch `linux/amd64` & `linux/arm64`).

---

<a name="environment-variables"></a>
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

<a name="webhook-schema"></a>
## 📡 Webhook Payload & Event Schema

When notifications are enabled, the dashboard sends structured HTTP POST JSON payloads to your configured webhook URL:

The full set of events and their JSON payloads is listed below.

---

<a name="data-backup"></a>
## 💾 Data Persistence & Backup

All stateful data is isolated in the `./data` volume:
* **`metrics.db`**: SQLite database containing device metadata, speed tests, and alerts.
* **`session.json`**: Official eero cloud 2FA session token. Written with `0600` permissions (owner only). On Linux the container runs as its own user (UID 10001), so reading it from the host (e.g. to copy `user_token` into `EERO_USER_TOKEN`, or to back it up) needs `sudo cat ./data/session.json` or `docker exec eero_custom_dashboard cat /app/data/session.json`.

```bash
# Backup command
tar -czvf eero_dashboard_backup_$(date +%F).tar.gz ./data
```

---

<a name="api-webhooks"></a>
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

<a name="dns-integration"></a>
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
A ready-to-use Python sync script is provided in [`scripts/adguard_sync.py`](../scripts/adguard_sync.py).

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

<a name="local-development"></a>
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

Open **http://localhost:8099**, sign in with the `ADMIN_USER` / `ADMIN_PASSWORD` you set, and use the language selector in the sidebar to switch language. `--reload` restarts the server when a `.py` file changes; for `index.html`, `app.js` or the locale JSON files a browser refresh is enough. Static assets are versioned by build number, so use a hard refresh (Ctrl/Cmd+Shift+R) if an old `app.js` seems cached.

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
