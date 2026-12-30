---
id: homelab-mqtt
title: 12. Integrazione Homelab via MQTT & Home Assistant Discovery
icon: share
summary: Connessione a broker MQTT, Home Assistant MQTT Auto-Discovery, sensori telemetrici e device tracking dei client.
---
### Integrazione Homelab via MQTT & Home Assistant Discovery

La dashboard si integra nativamente nel tuo ambiente HomeLab tramite il protocollo **MQTT**:

* **Home Assistant MQTT Auto-Discovery:**
  - Rilevamento istantaneo senza configurazioni YAML manuali: tutte le entità vengono create automaticamente sotto il prefisso standard `homeassistant/`.
  - **Sensori Telemetrici:**
    - `eero WAN Download` & `eero WAN Upload` (Velocità standardizzata in `Mbit/s` con `device_class: data_rate` per conformità nativa Home Assistant).
    - `eero Network Health` (Punteggio di salute 0-100%).
    - `eero Connected Clients` (Conteggio client attivi con icona `mdi:devices`).
    - `eero Guest Clients` (Dispositivi connessi alla rete Wi-Fi ospiti; sale sopra 0 quando arriva un ospite, utile per le automazioni "ospite arrivato").
    - `eero Mesh Nodes Online` (Nodi mesh operativi).
    - `eero Bufferbloat Grade` (Voto di reattività linea da A+ a F).
  - **Sensori Binari di Connettività:**
    - `eero Internet Status` (`ONLINE` / `OFFLINE`).
    - `eero Cloud Status` (`CONNECTED` / `DISCONNECTED`).
  - **Device Tracker dei Client di Rete:**
    - Generazione automatica di entità `device_tracker` per ciascun dispositivo della rete.
    - Riporta lo stato `home` / `not_home`, IP locale, indirizzo MAC, nodo eero di collegamento, interfaccia radio (2.4 GHz / 5 GHz / 6 GHz / Ethernet) e attributo temporale `last_seen_connected`.
    - Attributi `is_guest` (`true` / `false`) e `network_type` (`guest` / `main`), per distinguere nelle automazioni i client della rete ospiti da quelli della rete principale.
    - Ri-pubblicazione automatica e istantanea della configurazione discovery non appena un dispositivo acquisisce il suo hostname reale.
    - Vengono pubblicati fino a 1000 dispositivi per ciclo; oltre tale soglia i restanti vengono ignorati e viene registrato un avviso una sola volta.
* **Widget per Dashboard Homelab (`GET /api/widget/summary`):**
  - Un unico JSON compatto per i riquadri di Homarr, Dashy, Glance, Homepage e simili: `internet`, `cloud_status`, `health_score`, `download_mbps` / `upload_mbps` correnti, `clients` (`connected`, `guests`, `known`), `mesh` (`nodes_online`, `nodes_total`), `last_speedtest` e `updated_at`.
  - Servito dalla cache in memoria della dashboard: interrogarlo non chiama mai il cloud eero. L'accesso segue il resto delle API: aperto di default; con `REQUIRE_LOCAL_AUTH=true` serve un utente locale autenticato o il token in sola lettura `WIDGET_TOKEN` (come per `/metrics`).
* **Telemetria Live ad Alta Frequenza (`MQTT_LIVE_INTERVAL`):**
  - Consente di impostare un intervallo separato rapido (es. 5 secondi) per pubblicare solo le velocità WAN e i client attivi sul topic `{base_topic}/live` senza sovraccaricare il broker con l'intero catalogo dei device tracker.
* **Configurazione Broker & Affidabilità:**
  - Supporta broker locali e remoti (Mosquitto, EMQX, HiveMQ) con autenticazione via username e password e test di connessione in tempo reale dalla modale UI.
  - Riconnessione asincrona automatica con backoff esponenziale e gestione trasparente in modalità Demo.

#### Checklist Rapida Passo-Passo
1. Verifica lo stato di connessione e aggiorna i dati.
2. Modifica solo l'opzione desiderata e salva.
3. Controlla che il badge di stato si aggiorni correttamente.
