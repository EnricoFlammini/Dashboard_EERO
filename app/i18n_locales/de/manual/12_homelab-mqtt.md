---
id: homelab-mqtt
title: 12. HomeLab-Integration via MQTT & Home Assistant
icon: home
summary: Asynchroner MQTT-Client, Home Assistant Auto-Discovery, Echtzeit-Telemetrie und device_tracker-Entitäten.
---
### HomeLab-Integration via MQTT & Home Assistant-Erkennung

Die Suite bindet sich über das MQTT-Protokoll nahtlos in Heimautomationssysteme ein:

* **Home Assistant Automatische Erkennung (MQTT Auto-Discovery):**
  - Standardkonforme Veröffentlichung von Entitäten unter dem konfigurierten Präfix (Standard `homeassistant/`).
  - **Netzwerksensoren:**
    - `eero WAN Download` & `eero WAN Upload` (standardisierte Einheit `Mbit/s` mit Geräteklasse `data_rate`).
    - `eero WAN Ping` (Latenz in Millisekunden).
    - `eero Network Health` (Gesundheitswert von 0 bis 100).
    - `eero Connected Clients` (Gesamtzahl angemeldeter Geräte).
    - `eero Guest Clients` (mit dem Gast-WLAN verbundene Geräte; steigt über 0, sobald ein Gast ankommt – ideal für „Gast ist da“-Automationen).
    - `eero Mesh Nodes Online` (Anzahl betriebsbereiter Knoten).
  - **Präsenzerkennung (`device_tracker`):**
    - Automatische Generierung von Entitäten für jedes Endgerät mit Status `home` / `not_home`.
    - Zusätzliche Attribute: Lokale IP, MAC-Adresse, verbundener Knoten, Funkband und Zeitstempel `last_seen_connected`.
    - Attribute `is_guest` (`true` / `false`) und `network_type` (`guest` / `main`), damit Automationen Gast-WLAN-Clients vom Hauptnetz unterscheiden können.
    - Automatische Neukonfiguration, sobald ein Gerät seinen echten Netzwerknamen auflöst.
* **Homelab-Dashboard-Widget (`GET /api/widget/summary`):**
  - Ein kompaktes JSON für Kacheln in Homarr, Dashy, Glance, Homepage & Co.: `internet`, `cloud_status`, `health_score`, aktuelle `download_mbps` / `upload_mbps`, `clients` (`connected`, `guests`, `known`), `mesh` (`nodes_online`, `nodes_total`), `last_speedtest` und `updated_at`.
  - Wird aus dem Arbeitsspeicher-Cache der Dashboard geliefert; Abfragen lösen nie einen eero-Cloud-Aufruf aus. Zugriff wie beim Rest der API: standardmäßig offen; mit `REQUIRE_LOCAL_AUTH=true` ist ein angemeldeter lokaler Benutzer oder das schreibgeschützte `WIDGET_TOKEN` nötig (wie bei `/metrics`).
* **Hochfrequente Live-Telemetrie (`MQTT_LIVE_INTERVAL`):**
  - Ermöglicht ein separates, schnelles Abfrageintervall (z. B. 5 Sekunden) für Durchsatz- und Clientdaten, ohne den Broker zu überlasten.
* **Verbindungszuverlässigkeit:**
  - Unterstützt lokale und entfernte Broker (Mosquitto, EMQX, HiveMQ) mit automatischer Wiederverbindung via exponentiellem Backoff.

#### Schnelle Schritt-für-Schritt-Checkliste
1. Verbindungsstatus prüfen und Daten aktualisieren.
2. Nur die gewünschte Option ändern und speichern.
3. Prüfen, ob sich das Status-Badge korrekt aktualisiert.
