---
id: homelab-mqtt
title: 12. Intégration HomeLab via MQTT & Home Assistant
icon: home
summary: Client MQTT asynchrone, Auto-Discovery Home Assistant, télémétrie en temps réel et entités device_tracker.
---
### Intégration HomeLab via MQTT & Découverte Home Assistant

La suite s'intègre nativement à votre environnement domotique via le protocole MQTT :

* **Découverte automatique Home Assistant (MQTT Auto-Discovery) :**
  - Publication automatique conforme aux spécifications officielles de Home Assistant sous le préfixe configuré (par défaut `homeassistant/`).
  - **Capteurs d'état du réseau :**
    - `eero WAN Download` & `eero WAN Upload` (débit standardisé en `Mbit/s` avec classe `data_rate`).
    - `eero WAN Ping` (latence en millisecondes).
    - `eero Network Health` (score synthétique de 0 à 100).
    - `eero Connected Clients` (nombre total de clients connectés).
    - `eero Guest Clients` (appareils connectés au Wi-Fi invités ; dépasse 0 à l'arrivée d'un invité, pratique pour les automatisations « un invité est arrivé »).
    - `eero Mesh Nodes Online` (nombre de nœuds eero opérationnels).
  - **Suivi de présence des appareils (`device_tracker`) :**
    - Création automatique d'une entité pour chaque équipement du réseau avec état `home` / `not_home`.
    - Attributs complets : IP locale, adresse MAC, nœud de connexion, bande Wi-Fi et horodatage `last_seen_connected`.
    - Attributs `is_guest` (`true` / `false`) et `network_type` (`guest` / `main`), pour que les automatisations distinguent les clients du Wi-Fi invités du réseau principal.
    - Réactualisation automatique de la configuration discovery dès qu'un appareil acquiert son nom d'hôte définitif.
* **Widget pour dashboards Homelab (`GET /api/widget/summary`) :**
  - Un seul JSON compact pour les tuiles Homarr, Dashy, Glance, Homepage et similaires : `internet`, `cloud_status`, `health_score`, `download_mbps` / `upload_mbps` actuels, `clients` (`connected`, `guests`, `known`), `mesh` (`nodes_online`, `nodes_total`), `last_speedtest` et `updated_at`.
  - Servi depuis le cache mémoire du dashboard : l'interroger n'appelle jamais le cloud eero. L'accès suit le reste de l'API : ouvert par défaut ; avec `REQUIRE_LOCAL_AUTH=true`, il faut un utilisateur local connecté ou le jeton en lecture seule `WIDGET_TOKEN` (comme pour `/metrics`).
* **Télémétrie en direct à haute fréquence (`MQTT_LIVE_INTERVAL`) :**
  - Permet d'ajuster un intervalle rapide dédié (ex. 5 secondes) pour publier les débits WAN et le nombre de clients sans surcharger le broker.
* **Fiabilité & Reconnexion :**
  - Prise en charge des brokers locaux et distants (Mosquitto, EMQX, HiveMQ) avec reconnexion automatique par backoff exponentiel.

#### Liste rapide étape par étape
1. Vérifiez l'état de connexion et actualisez les données.
2. Modifiez uniquement l'option souhaitée puis enregistrez.
3. Vérifiez que le badge de statut se met à jour.
