---
id: statistics-usage
title: 10. Estadísticas, Consumo de Datos y Centro de Exportación
icon: chart-bar
summary: Análisis de tráfico por dispositivo, widget Top Bandwidth Hogs, gráficos de distribución y exportación CSV/JSON.
---
### Estadísticas Avanzadas, Consumo de Datos y Centro de Exportación

* **Análisis de Consumo de Datos por Dispositivo:**
  - En la pestaña **"Consumo de Datos"** de la ficha de cualquier equipo puede consultar el tráfico de bajada y subida en 3 rangos: **Últimas 24 horas**, **Últimos 7 días** y **Últimos 30 días**.
  - Gráficos interactivos Chart.js con indicadores KPI de descarga, subida y tráfico acumulado.
  - Algoritmo resistente a suspensiones de dispositivos y reinicios de contadores de hardware.
* **Widget "Top Bandwidth Hogs":**
  - Tarjeta en la pantalla principal que destaca a los mayores consumidores de ancho de banda con acceso directo a sus detalles.
* **Estadísticas y Distribución de Red:**
  - Distribución de frecuencias Wi-Fi (2.4 GHz, 5 GHz, 6 GHz, Cableado).
  - Equilibrio de carga entre los distintos nodos eero de la malla.
  - Clasificación por categorías de dispositivo y fabricantes de hardware (OUI).
  - Información contextual detallada al situar el cursor sobre cada segmento de los gráficos.
  - **Registro de cortes de Internet:** Cada 30 segundos el panel abre una conexión con tres direcciones públicas (1.1.1.1, 8.8.8.8, 9.9.9.9), sin usar los servidores de eero. Si ninguna responde dos veces seguidas, registra un corte con inicio, fin y causa (*Proveedor de Internet* o *Red doméstica*). Los problemas de la red doméstica no reducen la disponibilidad. El registro solo cubre el tiempo en que el panel está encendido, y los cortes de pocos segundos pueden no detectarse. Cambie las direcciones con `OUTAGE_CHECK_TARGETS`, o use `off` para desactivar las comprobaciones. La lista se descarga en CSV o JSON.
* **Centro de Exportación de Datos (CSV Estándar y JSON):**
  - Exportación con un solo clic del inventario de dispositivos, histórico de speedtest, muestras de señal y registros de consumo de datos.
