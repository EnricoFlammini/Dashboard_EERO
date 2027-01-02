---
id: kiosk-profiles-settings
title: 17. Vista Kiosk, Perfiles, Brillo LED y Ajustes Nativos
icon: sliders
summary: Guía paso a paso para /kiosk, WIDGET_TOKEN, la vista dedicada /profiles, brillo LED 0-100%, ajustes nativos eero y actualizaciones multiplataforma.
---
### 1. Ajustes nativos eero y centro de reglas
Abre **Ajustes > Controles e Invitados** para cambiar **SQM**, **UPnP**, **Band Steering**, **WPA3**, **Thread** e **IPv6 upstream**, y gestiona todos tus reenvíos de puertos y reservas DHCP desde una sola tarjeta. Ambas listas aparecen plegadas e indican cuántas entradas contienen; se abren con un clic o al buscar.

### 2. Gestión dedicada de perfiles (`/profiles`)
Crea perfiles, renómbralos, pausa o reanuda Internet con un clic y asigna dispositivos en lote desde `/profiles`. Solo se muestran los dispositivos sin perfil: para mover uno, quítalo antes de su perfil actual.

### 3. Brillo LED (0–100%)
Ajusta todos los nodos no-Echo con el deslizador **Todos los LED** o individualmente en cada tarjeta de nodo.
Para localizar un eero, pulsa **Encontrar** en su tarjeta: la luz parpadea unos 15 segundos y luego vuelve a su estado anterior.

### 4. Vista Kiosk (`/kiosk`) y `WIDGET_TOKEN`
Abre `/kiosk?compact=1&refresh=15&theme=dark` en una tablet o iframe. Con `REQUIRE_LOCAL_AUTH=true`, define `WIDGET_TOKEN` (acceso solo lectura para `/api/widget/summary` y `/metrics`).

### 5. Actualizaciones multiplataforma
La sección **Actualizaciones** muestra el entorno detectado, la carpeta `DATA_DIR` y el comando específico de actualización.

### 6. Temporizador Wi-Fi Invitados, Pausas Temporizadas, Silencio e Historial (v1.8.2)
1. **Temporizador Wi-Fi Invitados:** En **Ajustes > Controles e Invitados**, activa la red de invitados durante `1h`, `2h`, `4h`, `8h` o **Hasta las 10:00**. Se guarda en SQLite y se desactiva automáticamente en el servidor.
2. **Pausas Temporizadas (Dispositivos y Perfiles):** Pausa un dispositivo o perfil (`/profiles`) durante `30m`, `1h`, `2h` o **Hasta las 07:00** con reactivación automática al finalizar. **Personalizado...** permite cualquier otra duración de hasta 7 días, también para el Wi-Fi de invitados.
3. **Horas de Silencio y Protección eeroOS:** En **Ajustes > Controles e Invitados > Notificaciones**, configura las horas de silencio (con excepción opcional para caídas WAN/cloud) y la retención de alertas durante actualizaciones eeroOS.
4. **Campana de Notificaciones (30 días):** Pulsa la campana en la cabecera para revisar los últimos 30 días, ver el estado de entrega, marcar como leídas o borrar el historial (Admin).
