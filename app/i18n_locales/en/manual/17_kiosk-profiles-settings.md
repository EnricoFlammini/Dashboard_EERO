---
id: kiosk-profiles-settings
title: 17. Kiosk View, Profiles, LED Brightness & Native Settings
icon: sliders
summary: Step-by-step walkthrough for /kiosk, WIDGET_TOKEN, dedicated /profiles management, 0-100% LED sliders, native eero settings, and multi-platform runtime updates.
---
### 1. Native eero Settings & Rules Hub (Settings > Controls & Guests)
1. Open **Settings > Controls & Guests** to toggle **SQM**, **UPnP**, **Band Steering**, **WPA3**, **Thread**, and **IPv6 upstream** directly on your eero network.
2. Scroll to **Port forwards & DHCP reservations** to search, jump to the device sheet, or delete existing rules from one place. Both lists start closed and show how many entries they hold; click to open them, or search and they open on their own.
3. Read-only fields (`MLO`, `power saving`, `bridge mode`, `DDNS`, `eero Plus`) are shown for visibility without risking invalid API writes.

### 2. Dedicated Profiles Management (`/profiles`)
1. Open **Profiles** from the left menu (or `/profiles`).
2. Click **+ New Profile**, enter a name (e.g., *Kids* or *Work*), pick devices, and click **Create**.
3. Use **Pause / Resume** to block or restore internet access for every device in the profile with one click.
4. Use **Rename**, **Assign devices** (bulk), or **×** on any device chip to keep assignments tidy. Only devices without a profile are listed: to move a device, remove it from its current profile first.

### 3. Per-Node & Global LED Brightness (0–100%)
1. On the **Dashboard**, use the **All LEDs** slider next to Restart Network to dim or turn off all non-Echo eero LEDs at once.
2. Inside any individual eero node card, click the **LED** button to toggle on/off or drag its slider from `0%` to `100%`.
3. Not sure which eero is which? Click **Find** on its card: its light blinks for about 15 seconds, then goes back to how it was.

### 4. Compact Kiosk View (`/kiosk`) & `WIDGET_TOKEN`
1. Visit `/kiosk` (or `/widget`) on a wall tablet, iPad, or inside a Homarr/Dashy/Glance iframe.
2. Useful URL options: `?compact=1` (ultra-tight iframe layout), `?refresh=15` (5–300s), `?theme=dark|light`, and `?lang=en`.
3. When `REQUIRE_LOCAL_AUTH=true`, set `WIDGET_TOKEN=<secret>` in your environment and pass `?token=<secret>` (or `Authorization: Bearer <secret>` / `X-Widget-Token: <secret>`). This token only grants read-only access to `/api/widget/summary` and `/metrics`.

### 5. Multi-Platform Data Paths & Runtime-Aware Updates
1. Check **Settings > Updates > Running On** to see your detected runtime (`Docker`, `Kubernetes`, `Synology`, `Unraid`, `Home Assistant Add-on`, `systemd`, `Desktop`, `PyPI`, or `Local`), active `DATA_DIR`, and tailored update command.

### 6. Guest Wi-Fi Timer, Timed Pauses, Quiet Hours & Notification History (v1.8.2)
1. **Guest Wi-Fi Auto-Off Timer:** In **Settings > Controls & Guests**, enable Guest Wi-Fi for `1h`, `2h`, `4h`, `8h`, or **Until 10:00**. The timer is stored in SQLite and turned off automatically by the server even when your browser is closed.
2. **Timed Pauses (Devices & Profiles):** Pause a device from its details modal or a profile from `/profiles` for `30m`, `1h`, `2h`, or **Until 07:00**. A live countdown pill is shown and access resumes automatically at expiration. **Custom...** sets any other duration up to 7 days, for guest Wi-Fi too.
3. **Quiet Hours & eeroOS Update Protection:** In **Settings > Controls & Guests > Notifications**, configure overnight quiet hours (optionally letting WAN/cloud outages through) and keep **Hold node offline / outage alerts during eeroOS firmware updates** enabled to prevent false alarms.
4. **30-Day Notification Bell:** Click the bell icon in the top header to review alerts from the last 30 days, inspect delivery status (`Sent`, `Quiet hours`, `Update hold`), mark all as read, or clear history (Admin).
