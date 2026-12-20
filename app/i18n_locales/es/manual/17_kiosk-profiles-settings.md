---
id: kiosk-profiles-settings
title: 17. Vista Kiosk, Perfiles, Brillo LED y Ajustes Nativos
icon: sliders
summary: Guía paso a paso para /kiosk, WIDGET_TOKEN, la vista dedicada /profiles, brillo LED 0-100%, ajustes nativos eero y actualizaciones multiplataforma.
---
### 1. Ajustes nativos eero y centro de reglas
Abre **Ajustes > Controles e Invitados** para cambiar **SQM**, **UPnP**, **Band Steering**, **WPA3**, **Thread** e **IPv6 upstream**, y gestiona todos tus reenvíos de puertos y reservas DHCP desde una sola tarjeta.

### 2. Gestión dedicada de perfiles (`/profiles`)
Crea perfiles, renómbralos, pausa o reanuda Internet con un clic y asigna dispositivos en lote desde `/profiles`.

### 3. Brillo LED (0–100%)
Ajusta todos los nodos no-Echo con el deslizador **Todos los LED** o individualmente en cada tarjeta de nodo.

### 4. Vista Kiosk (`/kiosk`) y `WIDGET_TOKEN`
Abre `/kiosk?compact=1&refresh=15&theme=dark` en una tablet o iframe. Con `REQUIRE_LOCAL_AUTH=true`, define `WIDGET_TOKEN` (acceso solo lectura para `/api/widget/summary` y `/metrics`).

### 5. Actualizaciones multiplataforma
La sección **Actualizaciones** muestra el entorno detectado, la carpeta `DATA_DIR` y el comando específico de actualización.
