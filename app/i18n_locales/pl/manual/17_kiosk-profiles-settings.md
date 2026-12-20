---
id: kiosk-profiles-settings
title: 17. Widok Kiosk, Profile, Jasność LED i Natywne Ustawienia
icon: sliders
summary: Przewodnik krok po kroku dla /kiosk, WIDGET_TOKEN, /profiles, suwaków LED 0-100%, natywnych ustawień eero i aktualizacji wieloplatformowych.
---
### 1. Natywne ustawienia eero i centrum reguł
Otwórz **Ustawienia > Sterowanie i Goście**, aby przełączać **SQM**, **UPnP**, **Band Steering**, **WPA3**, **Thread** i **IPv6 upstream** oraz zarządzać przekierowaniami portów i rezerwacjami DHCP.

### 2. Dedykowany widok profili (`/profiles`)
Twórz profile, zmieniaj ich nazwy, wstrzymuj/wznawiaj internet jednym kliknięciem i przypisuj urządzenia zbiorczo.

### 3. Jasność LED (0–100%)
Reguluj jasność wszystkich węzłów innych niż Echo za pomocą suwaka **Wszystkie LED** lub osobno na każdej karcie węzła.

### 4. Widok Kiosk (`/kiosk`) i `WIDGET_TOKEN`
Otwórz `/kiosk?compact=1&refresh=15&theme=dark` na tablecie ściennym lub w iframe. Przy `REQUIRE_LOCAL_AUTH=true` ustaw `WIDGET_TOKEN` (tylko odczyt dla `/api/widget/summary` i `/metrics`).

### 5. Aktualizacje wieloplatformowe
Strona **Aktualizacje** pokazuje wykryte środowisko uruchomieniowe, katalog `DATA_DIR` oraz właściwe polecenie aktualizacji.
