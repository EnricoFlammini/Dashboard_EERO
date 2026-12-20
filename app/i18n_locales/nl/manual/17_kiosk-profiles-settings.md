---
id: kiosk-profiles-settings
title: 17. Kiosk-weergave, Profielen, LED-helderheid & Native Instellingen
icon: sliders
summary: Stapsgewijze gids voor /kiosk, WIDGET_TOKEN, /profiles, LED-schuifregelaars 0-100%, native eero-instellingen en multiplatform-updates.
---
### 1. Native eero-instellingen & Regelhub
Open **Instellingen > Bediening & Gasten** om **SQM**, **UPnP**, **Band Steering**, **WPA3**, **Thread** en **IPv6 upstream** te beheren en alle port forwards en DHCP-reserveringen samen te zien.

### 2. Profielenbeheer (`/profiles`)
Maak profielen aan, hernoem ze, pauzeer/hervat internet met één klik en wijs apparaten in bulk toe.

### 3. LED-helderheid (0–100%)
Stel alle niet-Echo-knooppunten samen in via **Alle LED's** of per knooppuntkaart.

### 4. Kiosk-weergave (`/kiosk`) & `WIDGET_TOKEN`
Gebruik `/kiosk?compact=1&refresh=15&theme=dark` voor wandtablets of iframes. Met `REQUIRE_LOCAL_AUTH=true` geeft `WIDGET_TOKEN` alleen-lezen toegang tot `/api/widget/summary` en `/metrics`.

### 5. Multiplatform-updates
De pagina **Updates** toont de gedetecteerde runtime, `DATA_DIR` en het bijbehorende updatecommando.
