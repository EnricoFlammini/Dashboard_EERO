---
id: automations
title: 7. Automations, Guest QR, AdGuard Home, Telegram & Notifications
icon: zap
summary: Smart Guest Wi-Fi with QR, native AdGuard Home sync, Telegram/Webhook alerts with toggle, and Daily Digest.
---
### Advanced Features & Automations Hub

The **Controls & Guest QR** tab groups your network tools into cards. The main ones are described here; Gaming Mode sits in the top header:

1. **Smart Guest Wi-Fi with Dual-Theme Dynamic QR Code:**
   - Instantly renders a printable, scannable QR Code with pure white background for Light Mode and dark slate for Dark Mode, automatically synchronized with the active theme.
   - One-click toggle to enable or disable the guest network at any time.
   - Built-in secure password generator and credentials updater.
2. **Multi-Engine DNS Synchronizer:**
   - **Heterogeneous Multi-Engine Support:** Simultaneous management of multiple instances across AdGuard Home, Pi-hole (v5 & v6 REST API), and Technitium DNS (direct A and Reverse PTR records).
   - **NextDNS:** Enter the **Profile ID** (the short code on the NextDNS Setup page) and the **API key** (at the bottom of your NextDNS account page). Names and local IPv4 addresses are saved as Rewrites in your profile; the dashboard changes only the ones it created.
   - **Continuous Background Auto-Sync:** Automatically registers newly discovered devices into all active DNS servers.
   - **Intelligent Address Pruning, Single IP Owner & Custom DNS:** Resolves reassigned DHCP lease conflicts (`ip_owner`), sanitizes hostnames for RFC 1123 compliance, and natively supports **Custom & Split DNS** (`CUSTOM_DNS_SERVERS`, `CUSTOM_DNS_DOMAINS`) for querying local DNS resolvers (BIND/AdGuard/Pi-hole) with IPv4-first (`AF_INET`) ordering. Includes per-device *"Exclude from DNS Sync"* toggle (`dns_sync_excluded`) in the device modal.
   - **What pruning removes:** Old addresses of known devices and, on Pi-hole, records the dashboard created for devices that no longer exist (after 24 hours, or at once if another device took the address). Records you created by hand are never removed, and neither are those created before v1.8.3: delete old ones in Pi-hole once.
   - **Individual & Global Test and Sync:** Quickly test individual or all instances, with instant 1-click manual synchronization.
   - **Standard Export Endpoints:** `/api/devices/export/hosts` (/etc/hosts text) and `/api/devices/export/adguard` (JSON provisioning).
3. **Telegram Bot & Webhook Notifications:**
   - **Persistent Registry & Initial Discovery Guard:** SQLite `known_devices` table and async `_poll_lock` that isolates demo MACs and ensures the first authenticated poll after login does not trigger duplicate alert storms for existing devices.
   - **Dedicated Activation Toggle:** Enable or disable Telegram notifications with one click while safely preserving your Bot Token and Chat ID.
   - **New Device Alert:** Receive an instant alert when an unknown MAC address connects to your mesh.
   - **Mesh Node Offline:** Immediate notification if any eero node loses connectivity.
   - **"Send Test" Button:** Instantly tests message delivery to your Telegram bot and Webhook URL.
4. **Daily Digest Report:**
   - **Scheduled Dispatch Toggle & Configurable Hour:** Enable or suspend the automatic summary and customize dispatch hour (00:00 - 23:00, default 21:00) with `DAILY_DIGEST_HOUR` and `TZ` support and reactive dropdown option binding.
   - **Restart Idempotency Protection:** Persistent SQLite tracking of `last_daily_digest_date` ensuring exactly one dispatch per calendar day across container restarts.
   - Automated report containing: Network Health Score, ISP, online mesh nodes, active clients breakdown by frequency band (**6 GHz, 5 GHz, 2.4 GHz, Ethernet**), Gateway Speed Test and Ping latency.
   - **"Generate & Send Digest Now"** button for immediate on-demand dispatch.
5. **One-Click Gaming / Focus Mode (Low Latency):**
   - Located in the top header: pauses tagged background streaming/downloading devices with a single click to eliminate latency and jitter for competitive gaming setups.
6. **IPv6 Pinhole Firewall Rules:**
   - Visual controls in Network Settings to create and revoke IPv6 firewall pinhole rules for TCP/UDP ports on specific local devices directly to the internet.

#### Quick Step-by-Step Checklist
1. Verify connectivity status and refresh data.
2. Adjust only the option you need and save changes.
3. Confirm the live status badge updates cleanly.
