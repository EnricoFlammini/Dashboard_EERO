---
id: multi-channel-alerts
title: 14. Alerty Wielokanałowe i Powiadomienia Awaryjne
icon: bell
summary: Dyspozytor wielokanałowy (Telegram, Discord, Webhook, Pushover, Ntfy, Apprise dla Microsoft Teams, Slack, Google Chat i Gotify) i specjalistyczne alerty sieciowe.
---
### Alerty Wielokanałowe i Powiadomienia Awaryjne

Moduł powiadomień umożliwia równoległe przesyłanie krytycznych alertów wieloma kanałami:

* **Obsługiwane Kanały:**
  - **Telegram Bot:** Błyskawiczne komunikaty w formacie HTML ze szczegółami urządzeń i węzłów.
  - **Discord Webhook:** Rozbudowane powiadomienia w formie kart z oznaczeniem kolorystycznym.
  - **Pushover:** Priorytetowe powiadomienia push na urządzenia mobilne.
  - **Natywny Ntfy (sh):** Obsługa serwerów publicznych `ntfy.sh` oraz instancji prywatnych z obsługą tokenów.
  - **Generic Webhook:** Surowe ładunki JSON do integracji z zewnętrznymi systemami (Node-RED, n8n, Home Assistant).
  - **Apprise:** Jedno ustawienie obsługujące Microsoft Teams, Slack, Google Chat, Gotify i ponad 100 innych usług (zobacz poniżej).
* **Karty Konfiguracji i Maskowanie Haseł:**
  - Przejrzyste panele w menu *Ustawienia -> Sterowanie* z przyciskiem **Testuj natychmiast**.
  - Zabezpieczenie tokenów i adresów URL w postaci `••••••••` przed przypadkowym ujawnieniem.
* **Wbudowane Alerty Specjalistyczne:**
  - **Pogorszenie Bufferbloat:** Ostrzeżenie przy gwałtownym wzroście opóźnień pod obciążeniem.
  - **Niestabilność Węzła Mesh:** Informacja o wykryciu radaru DFS lub degradacji połączenia bezprzewodowego.
  - **Podłączenie Nieznanego Urządzenia:** Natychmiastowy alert po wykryciu nowego sprzętu w sieci.
  - **Odłączenie Węzła:** Komunikat awaryjny w przypadku utraty łączności przez punkt eero.

### Apprise: Microsoft Teams, Slack, Google Chat, Gotify i inne

[Apprise](https://github.com/caronc/apprise) to wbudowana biblioteka powiadomień działająca bezpośrednio wewnątrz aplikacji bez dodatkowych kont lub kontenerów. Włącz ją w sekcji **Powiadomienia** i wpisz jeden lub więcej adresów URL Apprise rozdzielonych przecinkami lub spacjami (można też użyć zmiennej `APPRISE_URLS`). Po zapisaniu adresy są maskowane (`••••••••`), a przycisk **Test** wysyła wiadomość próbną do wszystkich usług.

Alerty zachowują poziom ważności (ikony, kolory oraz formatowanie dopasowane do danej platformy):

* **Microsoft Teams:** wklej adres webhooka Workflows bez zmian (`powerplatform.com` lub `logic.azure.com`).
  - Utwórz webhook **bezpośrednio w Teams** (**⋯ → Workflows** → **Send webhook alerts to a channel/chat**), aby uzyskać podpisany URL zakończony `&sig=…`.
  - Przepływy z Power Automate ustawione na *Każdy użytkownik w dzierżawie* wymagają OAuth i zwracają błąd HTTP 401.
  - Dla powiadomień osobistych wysyłaj do **Chat with Flow bot** ze sobą jako odbiorcą.
* **Slack:** `slack://TokenA/TokenB/TokenC/#kanał` lub pełny URL `https://hooks.slack.com/services/…`.
* **Google Chat:** wklej URL webhooka pokoju (`https://chat.googleapis.com/v1/spaces/…`).
* **Gotify:** `gotify://twój-serwer/AppToken` (lub `gotifys://` dla HTTPS).
* **Pozostałe usługi:** zobacz [wiki Apprise](https://github.com/caronc/apprise/wiki), aby poznać pełną listę obsługiwanych formatów URL.
