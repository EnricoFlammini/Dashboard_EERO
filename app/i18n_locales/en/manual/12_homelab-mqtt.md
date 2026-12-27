---
id: homelab-mqtt
title: 12. Homelab Integration via MQTT & Home Assistant Discovery
icon: share
summary: MQTT broker connectivity, Home Assistant MQTT Auto-Discovery, telemetry sensors and client device tracking.
---
### Homelab Integration via MQTT & Home Assistant Discovery

The dashboard natively integrates into your HomeLab ecosystem via **MQTT**:

* **Home Assistant MQTT Auto-Discovery:**
  - Zero-configuration discovery: all entities are automatically declared under the standard `homeassistant/` discovery prefix.
  - **Telemetry Sensors:**
    - `eero WAN Download` & `eero WAN Upload` (Standardized `Mbit/s` units with `device_class: data_rate` for Home Assistant compliance).
    - `eero Network Health` (Health score from 0 to 100%).
    - `eero Connected Clients` (Active client count with `mdi:devices`).
    - `eero Guest Clients` (Devices connected to the guest Wi-Fi; goes above 0 when a guest arrives, handy for "guest has arrived" automations).
    - `eero Mesh Nodes Online` (Operational mesh nodes count).
    - `eero Bufferbloat Grade` (Line responsiveness grade from A+ to F).
  - **Connectivity Binary Sensors:**
    - `eero Internet Status` (`ONLINE` / `OFFLINE`).
    - `eero Cloud Status` (`CONNECTED` / `DISCONNECTED`).
  - **Client Device Trackers:**
    - Automatic `device_tracker` creation for client devices on the network.
    - Reports `home` / `not_home` state, local IP, MAC address, connected mesh node, connection medium (2.4 GHz / 5 GHz / 6 GHz / Ethernet), and `last_seen_connected` timestamp attribute.
    - `is_guest` (`true` / `false`) and `network_type` (`guest` / `main`) attributes, so automations can tell guest Wi-Fi clients from the main network.
    - Instant discovery config republishing as soon as a device resolves its genuine hostname.
    - Up to 1000 devices are published per cycle; if a network has more, the extras are skipped and a warning is logged once.
* **Homelab Dashboard Widget (`GET /api/widget/summary`):**
  - One small JSON document for Homarr, Dashy, Glance, Homepage and similar tiles: `internet`, `cloud_status`, `health_score`, current `download_mbps` / `upload_mbps`, `clients` (`connected`, `guests`, `known`), `mesh` (`nodes_online`, `nodes_total`), `last_speedtest` and `updated_at`.
  - Served from the dashboard's in-memory cache, so polling it never calls the eero cloud. Access follows the rest of the API: open by default; with `REQUIRE_LOCAL_AUTH=true` the caller needs a signed-in local user or the read-only `WIDGET_TOKEN` (as for `/metrics`).
* **High-Frequency Live Telemetry (`MQTT_LIVE_INTERVAL`):**
  - Optional fast interval (e.g. 5 seconds) publishing solely WAN speed metrics and client counts to `{base_topic}/live`, preventing broker saturation from full tracker catalog cycles.
* **Broker Configuration & Reliability:**
  - Compatible with standard brokers (Eclipse Mosquitto, EMQX, HiveMQ) with username/password authentication and in-app connection testing.
  - Asynchronous background reconnection with exponential backoff and seamless Demo mode simulation.

#### Quick Step-by-Step Checklist
1. Verify connectivity status and refresh data.
2. Adjust only the option you need and save changes.
3. Confirm the live status badge updates cleanly.
