---
id: kiosk-profiles-settings
title: 17. Widok Kiosk, Profile, Jasność LED i Natywne Ustawienia
icon: sliders
summary: Przewodnik krok po kroku dla /kiosk, WIDGET_TOKEN, /profiles, suwaków LED 0-100%, natywnych ustawień eero i aktualizacji wieloplatformowych.
---
### 1. Natywne ustawienia eero i centrum reguł
Otwórz **Ustawienia > Sterowanie i Goście**, aby przełączać **SQM**, **UPnP**, **Band Steering**, **WPA3**, **Thread** i **IPv6 upstream** oraz zarządzać przekierowaniami portów i rezerwacjami DHCP. Obie listy są początkowo zwinięte i pokazują liczbę pozycji; otwiera je kliknięcie lub wyszukiwanie.

### 2. Dedykowany widok profili (`/profiles`)
Twórz profile, zmieniaj ich nazwy, wstrzymuj/wznawiaj internet jednym kliknięciem i przypisuj urządzenia zbiorczo. Wyświetlane są tylko urządzenia bez profilu: aby przenieść urządzenie, najpierw usuń je z obecnego profilu.

### 3. Jasność LED (0–100%)
Reguluj jasność wszystkich węzłów innych niż Echo za pomocą suwaka **Wszystkie LED** lub osobno na każdej karcie węzła.
Aby odnaleźć eero, kliknij **Znajdź** na jego karcie: dioda miga przez około 15 sekund, a potem wraca do poprzedniego stanu.

### 4. Widok Kiosk (`/kiosk`) i `WIDGET_TOKEN`
Otwórz `/kiosk?compact=1&refresh=15&theme=dark` na tablecie ściennym lub w iframe. Przy `REQUIRE_LOCAL_AUTH=true` ustaw `WIDGET_TOKEN` (tylko odczyt dla `/api/widget/summary` i `/metrics`).

### 5. Aktualizacje wieloplatformowe
Strona **Aktualizacje** pokazuje wykryte środowisko uruchomieniowe, katalog `DATA_DIR` oraz właściwe polecenie aktualizacji.

### 6. Timer Wi-Fi dla Gości, Pauzy Czasowe, Cisza Nocna i Historia (v1.8.2)
1. **Timer Wi-Fi dla Gości:** W **Ustawienia > Sterowanie i goście** włącz sieć dla gości na `1h`, `2h`, `4h`, `8h` lub **Do 10:00**. Timer zapisuje się w SQLite i wyłącza automatycznie po stronie serwera.
2. **Pauzy Czasowe (Urządzenia i Profile):** Wstrzymaj urządzenie lub profil (`/profiles`) na `30m`, `1h`, `2h` lub **Do 07:00** z automatycznym wznowieniem. Opcja **Własny...** pozwala ustawić dowolny inny czas do 7 dni, także dla Wi-Fi dla gości.
3. **Cisza Nocna i Ochrona eeroOS:** W **Ustawienia > Sterowanie i goście > Powiadomienia** ustaw ciszę nocną (z opcjonalnym wyjątkiem dla awarii WAN/chmury) oraz wstrzymywanie alertów podczas aktualizacji eeroOS.
4. **Dzwonek Powiadomień (30 dni):** Kliknij ikonę dzwonka w nagłówku, aby przeglądać historię z ostatnich 30 dni, status dostarczenia, oznaczyć jako przeczytane lub wyczyścić (Admin).
