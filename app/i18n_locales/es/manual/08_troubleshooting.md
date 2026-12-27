---
id: troubleshooting
title: 8. Resolución de Problemas, Actualizaciones y FAQ
icon: wrench
summary: Preguntas frecuentes sobre telemetría, actualización automática Docker, seguridad, copias y mantenimiento.
---
### Preguntas Frecuentes y Resolución de Incidencias

* **¿Cómo actualizo el panel?**
  - El panel comprueba si hay nuevas versiones en Docker Hub y GitHub Releases y muestra un aviso de actualización cuando sale una.
  - Para actualizar, ejecuta `docker compose pull && docker compose up -d` en la carpeta que contiene tu `docker-compose.yml`. La carpeta `./data` se conserva.
  - En un NAS Synology, usa **Container Manager → Proyecto → Acción → Compilar**, o deja que el Programador de tareas de DSM lo actualice automáticamente. Consulta la [guía de Synology](https://github.com/EnricoFlammini/Dashboard_EERO/blob/main/deploy/synology/README.md).
  - El botón **Actualizar contenedor ahora (1 clic)** solo aparece si Watchtower está configurado (`WATCHTOWER_URL` y `WATCHTOWER_TOKEN`). En los demás casos, incluso con el socket de Docker montado, usa el comando anterior.
* **¿Qué información procede directamente de la infraestructura eero?**
  - Estado de conexión, dirección IP local, dirección MAC, nodo de conexión, banda Wi-Fi (**2.4 GHz, 5 GHz, 6 GHz o Cableado**), canal, nivel de señal en **dBm** y velocidad de enlace físico (**PHY Link Rate**).
* **Seguridad y Protección de Datos:**
  - **Protección CORS y CSRF:** Restricción de accesos cruzados por defecto y validación de peticiones mutantes.
  - **Saneamiento de Contraseñas Wi-Fi:** Las credenciales de red se excluyen automáticamente de los datos de vista pública.
  - **Permisos estrictos en session.json:** Creado con permisos `0600` accesibles exclusivamente por el proceso del contenedor.
  - **Credenciales de servicios:** Las contraseñas y tokens de DNS, MQTT y notificaciones se guardan sin cifrar en `./data/metrics.db`. Proteja la carpeta `./data` y sus copias de seguridad.
* **¿Qué hacer si la sesión con eero caduca?**
  - Pulse en **Cerrar Sesión** en la barra lateral y repita el proceso de autenticación (SMS, correo o Amazon OAuth2).
* **¿Cómo realizar una copia de seguridad de la configuración local?**
  - Toda la información personalizada (nombres, categorías, notas, historial, reglas) reside en `./data/metrics.db`. Basta con respaldar la carpeta `./data`.
* **¿Por qué el inicio por SMS/correo falla con error 401?**
  - Si su cuenta de eero está vinculada a Amazon, utilice la opción **"Iniciar sesión con Amazon (OAuth2 / PKCE)"** en el diálogo de acceso.
* **¿Cómo configurar Custom y Split DNS?**
  - Configure las variables `CUSTOM_DNS_SERVERS` y `CUSTOM_DNS_DOMAINS` para resolver dominios locales mediante sus servidores DNS internos.
* **¿Cómo actúa la autorreparación de SQLite?**
  - En caso de corrupción por apagado imprevisto, el motor ejecuta una recuperación en 3 fases (`REINDEX`, recreación de tablas, volcado y reconstrucción) generando un archivo `.corrupt.bak`.
* **¿No aparecen nodos eero ni dispositivos, pero otras apps de eero funcionan?**
  - Probablemente el contenedor no puede llegar a la nube de eero por DNS. Los archivos compose incluidos ya no fuerzan resolutores públicos (`1.1.1.1`, `8.8.8.8`, `9.9.9.9`), así que el contenedor usa el DNS del host / de la LAN. Si tu propio compose aún tiene un bloque `dns:` y tu red bloquea o redirige el DNS saliente (Pi-hole, AdGuard Home, reglas de firewall), elimínalo y ejecuta `docker compose up -d`. Vuelve a añadir `dns:` solo si el DNS de tu LAN no resuelve la nube de eero.
* **¿Cuánto dura el inicio de sesión en el panel?**
  - Se trata de la cuenta local del panel, no de la sesión de eero. El acceso se renueva solo mientras usa el panel. “Nunca” solo desactiva el cierre de sesión por inactividad. Aun así, tendrá que volver a iniciar sesión tras 7 días sin abrir el panel (1 día sin “Mantener la sesión iniciada”) y, como máximo, cada 90 días. Un administrador puede elegir 30, 90 o 365 días en lugar de 7 en **Ajustes > Controles e Invitados**.
