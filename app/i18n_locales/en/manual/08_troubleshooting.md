---
id: troubleshooting
title: 8. Troubleshooting, Docker Updates & FAQ
icon: wrench
summary: Frequently asked questions regarding telemetry, in-app Docker auto-updates, security hardening, backups, and maintenance.
---
### Troubleshooting, Docker Updates & FAQ

* **How do I update the dashboard?**
  - The dashboard checks Docker Hub and GitHub Releases for new versions and shows an update badge when one is out.
  - To update, run `docker compose pull && docker compose up -d` in the folder that holds your `docker-compose.yml`. Your `./data` folder is kept.
  - On a Synology NAS, use **Container Manager → Project → Action → Build**, or let DSM Task Scheduler update it automatically. See the [Synology guide](https://github.com/EnricoFlammini/Dashboard_EERO/blob/main/deploy/synology/README.md).
  - The **Update Container Now (1-Click)** button appears only when Watchtower is configured (`WATCHTOWER_URL` and `WATCHTOWER_TOKEN`). In every other case, including with the Docker socket mounted, use the command above.
* **Which client metrics come directly from eero hardware?**
  - The dashboard reads client connection state (Online/Offline), local IP address, MAC Address, connected mesh node (Gateway or Beacon), Wi-Fi frequency band (**2.4 GHz, 5 GHz, 6 GHz, or Wired Ethernet**), wireless channel (**CH**), RSSI signal strength in **dBm**, and negotiated physical rate (**PHY Link Rate**).
* **Security Hardening & Data Protection:**
  - **CORS & Anti-CSRF Middleware:** Cross-origin access disabled by default (configured via `CORS_ORIGINS`) and cross-site mutating requests blocked via `Sec-Fetch-Site` inspection.
  - **Wi-Fi Credential Sanitization:** Sensitive Wi-Fi passwords and keys are recursively stripped prior to caching in `/api/network/overview`.
  - **Interactive OpenAPI/Swagger Disabled by Default:** `/docs`, `/redoc`, and `/openapi.json` are only mounted when `API_DOCS=true` to protect operational endpoints.
  - **0600 File Permissions on session.json:** The eero session token file is created with atomic `0600` permissions (owner read/write only).
  - **Service Credentials:** Passwords and tokens for DNS, MQTT and notifications are saved unencrypted in `./data/metrics.db`. Keep the `./data` folder and its backups private.
* **How do I configure the AdGuard Home integration?**
  - Under the *Controls & Guest QR* tab, enter your instance URL (e.g., `http://192.168.4.100:8085` or `192.168.4.100:8085`), username, and password. Click **Test Connection** and then **Save AdGuard Settings**.
* **What should I do if my session expires?**
  - If you encounter authorization errors, click the **Logout** button or re-authenticate from the login modal with a fresh 6-digit OTP code.
* **How do I back up local configurations and custom metadata?**
  - All custom device names, categories, notes, notification settings, signal history, and AdGuard settings are stored in `./data/metrics.db`. To create a complete backup, copy the `./data` directory to your computer or backup storage.
* **Why does email/SMS login return no networks or fail with 401?**
  - If your eero account was linked or migrated to an Amazon profile, legacy email/SMS login is rejected by eero cloud. Use the **"Login with Amazon (OAuth2 / PKCE)"** section in the login modal to authenticate via the official federated flow.
* **How do I resolve local LAN FQDNs using Custom & Split DNS?**
  - If your container cannot resolve internal LAN domains (e.g. `adguard.home.lan`), set the environment variables `CUSTOM_DNS_SERVERS` (e.g. `192.168.4.13`) and `CUSTOM_DNS_DOMAINS` (e.g. `*.home.lan=192.168.4.13`). The built-in resolver performs direct UDP lookups with IPv4-first ordering without altering container host files.
* **What happens if the SQLite database corrupts during an unclean shutdown?**
  - The suite includes an automatic 3-stage self-healing engine (`repair_if_malformed`): it first attempts `REINDEX`, then rebuilds damaged tables, and if the file header itself is corrupt, transparently salvages all configuration/devices and reconstructs a clean database while preserving a `.corrupt.bak` backup.
* **Rate Limiting Protection:**
  - The system polls eero cloud at controlled intervals (`POLL_INTERVAL`, 30 seconds in the provided setup files) and serves web client queries from RAM, so opening more browsers adds no calls to eero.
* **No eero nodes or devices show up, but other eero apps work?**
  - The container probably can't reach the eero cloud over DNS. The shipped compose files no longer force public resolvers (`1.1.1.1`, `8.8.8.8`, `9.9.9.9`), so the container uses your host / LAN DNS. If your own compose file still has a `dns:` block and your network blocks or redirects outbound DNS (Pi-hole, AdGuard Home, firewall rules), remove it, then `docker compose up -d`. Only add `dns:` back if your LAN DNS can't resolve the eero cloud.
* **How long does the dashboard sign-in last?**
  - This is the local dashboard account, not the eero session. The sign-in renews itself while you use the dashboard. “Never” only turns off sign-out for inactivity. You still have to sign in again after 7 days without opening the dashboard (1 day without “Stay signed in”), and every 90 days at the latest. An administrator can choose 30, 90 or 365 days instead of 7 under **Settings > Controls & Guests**.
