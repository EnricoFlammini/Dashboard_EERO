---
id: multi-channel-alerts
title: 14. Alertas Multicanal y Notificaciones de Emergencia
icon: bell
summary: Despachador multicanal (Telegram, Discord, Webhook, Pushover, Ntfy, Apprise para Microsoft Teams, Slack, Google Chat y Gotify) y alertas especializadas.
---
### Alertas Multicanal y Notificaciones de Emergencia

El gestor de notificaciones admite el envío multicanal de eventos críticos de red:

* **Canales Compatibles:**
  - **Bot de Telegram:** Avisos inmediatos en formato HTML con información detallada de nodos y dispositivos.
  - **Webhook de Discord:** Notificaciones ricas con tarjetas visuales y colores según la gravedad.
  - **Pushover:** Avisos push prioritarios para dispositivos móviles.
  - **Ntfy (sh) Nativo:** Soporte para servidores `ntfy.sh` o instancias autoalojadas con prioridades y autenticación por token.
  - **Webhook Genérico:** Envío de cargas JSON para integraciones personalizadas (Node-RED, n8n, Home Assistant).
  - **Apprise:** Una única configuración para llegar a Microsoft Teams, Slack, Google Chat, Gotify y más de 100 servicios (ver abajo).
* **Controles Visuales y Ocultación de Claves:**
  - Paneles de configuración en *Ajustes -> Controles* con botón de **Prueba Inmediata**.
  - Ocultación de tokens y URLs como `••••••••` para evitar exposición involuntaria de contraseñas.
* **Alertas Especializadas:**
  - **Degradación de Bufferbloat:** Notificación si la latencia bajo carga empeora de forma acusada.
  - **Anomalías en Nodos Mesh:** Avisos por interferencias radar DFS o deterioro del enlace inalámbrico.
  - **Dispositivo Desconocido Conectado:** Aviso inmediato cuando un nuevo equipo accede a la red.
  - **Nodo Desconectado:** Alerta urgente si un punto de acceso eero pierde la conexión.

### Apprise: Microsoft Teams, Slack, Google Chat, Gotify y más

[Apprise](https://github.com/caronc/apprise) es una librería de notificaciones integrada en el panel que envía alertas directamente a cada servicio sin necesidad de servidores adicionales. Actívala en **Notificaciones** e introduce una o más URLs de Apprise separadas por comas o espacios (o mediante la variable de entorno `APPRISE_URLS`). Las URLs guardadas se enmascaran (`••••••••`) y **Probar** envía un mensaje de prueba a todos los servicios configurados.

Las alertas conservan su gravedad (iconos, colores y formato adaptado a cada plataforma):

* **Microsoft Teams:** pega tal cual la URL del webhook de Workflows (`powerplatform.com` o `logic.azure.com`).
  - Crea el webhook **desde Teams** (**⋯ → Workflows** → **Send webhook alerts to a channel/chat**) para obtener una URL firmada terminada en `&sig=…`.
  - Los flujos creados en Power Automate con *Cualquier usuario de mi inquilino* requieren OAuth y devuelven HTTP 401.
  - Para alertas personales, publica en **Chat with Flow bot** contigo mismo como destinatario.
* **Slack:** `slack://TokenA/TokenB/TokenC/#canal` o la URL completa `https://hooks.slack.com/services/…`.
* **Google Chat:** URL del webhook del espacio (`https://chat.googleapis.com/v1/spaces/…`).
* **Gotify:** `gotify://tu-servidor/AppToken` (o `gotifys://` para HTTPS).
* **Otros servicios:** consulta la [wiki de Apprise](https://github.com/caronc/apprise/wiki) para ver todos los formatos compatibles.
