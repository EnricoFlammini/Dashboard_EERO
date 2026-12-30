---
id: homelab-mqtt
title: 12. HomeLab-Integratie via MQTT & Home Assistant
icon: home
summary: Asynchrone MQTT-client, Home Assistant Auto-Discovery, realtime telemetrie en device_tracker-entiteiten.
---
### HomeLab-Integratie via MQTT & Home Assistant-detectie

De applicatie integreert naadloos met domoticasystemen via het MQTT-protocol:

* **Automatische detectie in Home Assistant (MQTT Auto-Discovery):**
  - Publicatie conform officiële Home Assistant-specificaties onder het ingestelde voorvoegsel (standaard `homeassistant/`).
  - **Netwerksensoren:**
    - `eero WAN Download` & `eero WAN Upload` (gestandaardiseerd in `Mbit/s` met apparaatklasse `data_rate`).
    - `eero WAN Ping` (latentie in milliseconden).
    - `eero Network Health` (gezondheidsscore van 0 tot 100).
    - `eero Connected Clients` (totaalaantal verbonden apparaten).
    - `eero Guest Clients` (apparaten verbonden met de gast-wifi; stijgt boven 0 zodra er een gast arriveert, handig voor "gast is aangekomen"-automatiseringen).
    - `eero Mesh Nodes Online` (aantal actieve eero-punten).
  - **Aanwezigheidsdetectie (`device_tracker`):**
    - Automatische aanmaak van entiteiten per client met status `home` / `not_home`.
    - Volledige attributen: Lokaal IP, MAC-adres, verbonden knooppunt, Wi-Fi-band en tijdstempel `last_seen_connected`.
    - Attributen `is_guest` (`true` / `false`) en `network_type` (`guest` / `main`), zodat automatiseringen gast-wifi-clients van het hoofdnetwerk kunnen onderscheiden.
    - Automatische herpublicatie van de configuratie zodra een apparaat zijn echte computernaam verkrijgt.
* **Homelab-dashboardwidget (`GET /api/widget/summary`):**
  - Eén compact JSON-document voor tegels in Homarr, Dashy, Glance, Homepage en vergelijkbare: `internet`, `cloud_status`, `health_score`, actuele `download_mbps` / `upload_mbps`, `clients` (`connected`, `guests`, `known`), `mesh` (`nodes_online`, `nodes_total`), `last_speedtest` en `updated_at`.
  - Komt uit de geheugencache van het dashboard, dus opvragen roept nooit de eero-cloud aan. Toegang volgt de rest van de API: standaard open; met `REQUIRE_LOCAL_AUTH=true` is een ingelogde lokale gebruiker of het alleen-lezen `WIDGET_TOKEN` nodig (zoals voor `/metrics`).
* **Hoogfrequente live-telemetrie (`MQTT_LIVE_INTERVAL`):**
  - Mogelijkheid voor een apart snel publicatie-interval (bijv. 5 seconden) voor WAN-doorvoer en clientaantallen zonder de broker te belasten.
* **Betrouwbaarheid & Herverbinding:**
  - Ondersteuning voor lokale en externe brokers (Mosquitto, EMQX, HiveMQ) met automatische herverbinding via exponentiële back-off.

#### Snelle stapsgewijze checklist
1. Controleer de verbindingsstatus en vernieuw gegevens.
2. Pas alleen de gewenste optie aan en sla op.
3. Controleer of de statusbadge correct wordt bijgewerkt.
