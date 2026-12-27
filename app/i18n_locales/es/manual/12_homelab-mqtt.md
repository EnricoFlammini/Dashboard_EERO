---
id: homelab-mqtt
title: 12. Integración HomeLab vía MQTT y Home Assistant
icon: home
summary: Cliente MQTT asíncrono, Auto-Discovery de Home Assistant, telemetría en tiempo real y entidades device_tracker.
---
### Integración HomeLab vía MQTT y Detección en Home Assistant

La suite se integra de forma nativa con entornos domóticos a través del protocolo MQTT:

* **Descubrimiento Automático en Home Assistant (MQTT Auto-Discovery):**
  - Publicación conforme a las especificaciones oficiales bajo el prefijo configurado (por defecto `homeassistant/`).
  - **Sensores de Red:**
    - `eero WAN Download` y `eero WAN Upload` (velocidad estandarizada en `Mbit/s` con clase `data_rate`).
    - `eero WAN Ping` (latencia en milisegundos).
    - `eero Network Health` (puntuación de salud de 0 a 100).
    - `eero Connected Clients` (recuento total de dispositivos conectados).
    - `eero Guest Clients` (dispositivos conectados al Wi-Fi de invitados; supera 0 cuando llega un invitado, útil para automatizaciones de "ha llegado un invitado").
    - `eero Mesh Nodes Online` (número de nodos eero activos).
  - **Seguimiento de Dispositivos (`device_tracker`):**
    - Creación automática de entidades para cada cliente con estados `home` / `not_home`.
    - Atributos completos: IP local, dirección MAC, nodo conectado, banda Wi-Fi y marca temporal `last_seen_connected`.
    - Atributos `is_guest` (`true` / `false`) y `network_type` (`guest` / `main`), para que las automatizaciones distingan los clientes del Wi-Fi de invitados de la red principal.
    - Republicación automática de la configuración en cuanto el equipo adquiere su nombre de host real.
* **Widget para dashboards Homelab (`GET /api/widget/summary`):**
  - Un único JSON compacto para mosaicos de Homarr, Dashy, Glance, Homepage y similares: `internet`, `cloud_status`, `health_score`, `download_mbps` / `upload_mbps` actuales, `clients` (`connected`, `guests`, `known`), `mesh` (`nodes_online`, `nodes_total`), `last_speedtest` y `updated_at`.
  - Se sirve desde la caché en memoria del dashboard, así que consultarlo nunca llama a la nube de eero. El acceso sigue al resto de la API: abierto por defecto; con `REQUIRE_LOCAL_AUTH=true` hace falta un usuario local con sesión iniciada o el token de solo lectura `WIDGET_TOKEN` (como en `/metrics`).
* **Telemetría en Vivo de Alta Frecuencia (`MQTT_LIVE_INTERVAL`):**
  - Permite configurar un intervalo rápido (ej. 5 segundos) para publicar el ancho de banda WAN y clientes activos sin sobrecargar el broker.
* **Fiabilidad y Conectividad:**
  - Compatible con brokers locales y remotos (Mosquitto, EMQX, HiveMQ) con reconexión automática mediante retroceso exponencial.

#### Lista rápida paso a paso
1. Verifica el estado de conexión y actualiza los datos.
2. Ajusta solo la opción necesaria y guarda.
3. Confirma que la insignia de estado se actualice.
