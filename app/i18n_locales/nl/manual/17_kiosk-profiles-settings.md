---
id: kiosk-profiles-settings
title: 17. Kiosk-weergave, Profielen, LED-helderheid & Native Instellingen
icon: sliders
summary: Stapsgewijze gids voor /kiosk, WIDGET_TOKEN, /profiles, LED-schuifregelaars 0-100%, native eero-instellingen en multiplatform-updates.
---
### 1. Native eero-instellingen & Regelhub
Open **Instellingen > Bediening & Gasten** om **SQM**, **UPnP**, **Band Steering**, **WPA3**, **Thread** en **IPv6 upstream** te beheren en alle port forwards en DHCP-reserveringen samen te zien. Beide lijsten zijn eerst ingeklapt en tonen het aantal items; een klik of zoekopdracht opent ze.

### 2. Profielenbeheer (`/profiles`)
Maak profielen aan, hernoem ze, pauzeer/hervat internet met één klik en wijs apparaten in bulk toe. Alleen apparaten zonder profiel worden getoond: verwijder een apparaat eerst uit het huidige profiel om het te verplaatsen.

### 3. LED-helderheid (0–100%)
Stel alle niet-Echo-knooppunten samen in via **Alle LED's** of per knooppuntkaart.
Wil je een eero terugvinden, klik dan op **Zoeken** op de kaart: het lampje knippert ongeveer 15 seconden en keert dan terug naar de vorige stand.

### 4. Kiosk-weergave (`/kiosk`) & `WIDGET_TOKEN`
Gebruik `/kiosk?compact=1&refresh=15&theme=dark` voor wandtablets of iframes. Met `REQUIRE_LOCAL_AUTH=true` geeft `WIDGET_TOKEN` alleen-lezen toegang tot `/api/widget/summary` en `/metrics`.

### 5. Multiplatform-updates
De pagina **Updates** toont de gedetecteerde runtime, `DATA_DIR` en het bijbehorende updatecommando.

### 6. Gast-wifi-timer, Tijdelijke Pauzes, Stille Uren & Geschiedenis (v1.8.2)
1. **Gast-wifi-timer:** Schakel onder **Instellingen > Beheer & Gasten** gast-wifi in voor `1h`, `2h`, `4h`, `8h` of **Tot 10:00**. De timer wordt opgeslagen in SQLite en automatisch door de server uitgeschakeld.
2. **Tijdelijke Pauzes (Apparaten & Profielen):** Pauzeer een apparaat of profiel (`/profiles`) voor `30m`, `1h`, `2h` of **Tot 07:00** met automatisch hervatten. Met **Aangepast...** kies je elke andere duur tot 7 dagen, ook voor gast-wifi.
3. **Stille Uren & eeroOS-updatebeveiliging:** Stel onder **Instellingen > Beheer & Gasten > Meldingen** stille uren in (optioneel WAN-/cloudstoringen doorlaten) en het vasthouden van meldingen tijdens eeroOS-updates.
4. **Meldingsbel (30 dagen):** Klik op het belicoon in de balk om meldingen van de laatste 30 dagen en hun status te bekijken, als gelezen te markeren of te wissen (Admin).
