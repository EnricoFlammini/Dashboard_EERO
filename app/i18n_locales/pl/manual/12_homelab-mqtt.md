---
id: homelab-mqtt
title: 12. Integracja HomeLab przez MQTT i Home Assistant
icon: home
summary: Asynchroniczny klient MQTT, automatyczne wykrywanie w Home Assistant, telemetria na żywo i encje device_tracker.
---
### Integracja HomeLab przez MQTT i Wykrywanie w Home Assistant

Aplikacja integruje się bezpośrednio z systemami automatyki domowej za pośrednictwem protokołu MQTT:

* **Automatyczne Wykrywanie Home Assistant (MQTT Auto-Discovery):**
  - Zgodna z oficjalnymi standardami publikacja encji pod skonfigurowanym prefiksem (domyślnie `homeassistant/`).
  - **Sensory Sieciowe:**
    - `eero WAN Download` i `eero WAN Upload` (standardowa jednostka `Mbit/s` z klasą `data_rate`).
    - `eero WAN Ping` (opóźnienie w milisekundach).
    - `eero Network Health` (ogólna ocena kondycji 0-100).
    - `eero Connected Clients` (liczba połączonych klientów).
    - `eero Guest Clients` (urządzenia połączone z Wi-Fi dla gości; rośnie powyżej 0, gdy przychodzi gość – przydatne w automatyzacjach „gość przyjechał”).
    - `eero Mesh Nodes Online` (liczba sprawnych węzłów eero).
  - **Śledzenie Obecności Urządzeń (`device_tracker`):**
    - Tworzenie encji dla każdego urządzenia ze stanem `home` / `not_home`.
    - Szczegółowe atrybuty: lokalny IP, MAC, powiązany węzeł, pasmo Wi-Fi oraz znacznik czasu `last_seen_connected`.
    - Atrybuty `is_guest` (`true` / `false`) i `network_type` (`guest` / `main`), dzięki którym automatyzacje odróżniają klientów Wi-Fi dla gości od sieci głównej.
    - Automatyczna ponowna publikacja konfiguracji w momencie ustalenia właściwej nazwy hosta.
* **Widget dla dashboardów Homelab (`GET /api/widget/summary`):**
  - Jeden kompaktowy JSON dla kafelków w Homarr, Dashy, Glance, Homepage i podobnych: `internet`, `cloud_status`, `health_score`, bieżące `download_mbps` / `upload_mbps`, `clients` (`connected`, `guests`, `known`), `mesh` (`nodes_online`, `nodes_total`), `last_speedtest` i `updated_at`.
  - Dane pochodzą z pamięci podręcznej dashboardu, więc odpytywanie nigdy nie wywołuje chmury eero. Dostęp jak w reszcie API: domyślnie otwarty; przy `REQUIRE_LOCAL_AUTH=true` wymagany jest zalogowany użytkownik lokalny albo token tylko do odczytu `WIDGET_TOKEN` (jak dla `/metrics`).
* **Telemetria na Żywo o Wysokiej Częstotliwości (`MQTT_LIVE_INTERVAL`):**
  - Osobny, krótki interwał (np. 5 sekund) do publikacji przepustowości WAN i liczby klientów bez obciążania brokera.
* **Niezawodność i Ponowne Łączenie:**
  - Obsługa lokalnych i zdalnych brokerów (Mosquitto, EMQX, HiveMQ) z automatycznym wznawianiem połączenia.

#### Szybka lista kontrolna krok po kroku
1. Sprawdź stan połączenia i odśwież dane.
2. Zmień tylko wybraną opcję i zapisz.
3. Sprawdź, czy wskaźnik stanu zaktualizował się poprawnie.
