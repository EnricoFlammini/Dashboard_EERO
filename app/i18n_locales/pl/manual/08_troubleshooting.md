---
id: troubleshooting
title: 8. Rozwiązywanie Problemów, Aktualizacje i FAQ
icon: wrench
summary: Często zadawane pytania dotyczące telemetrii, aktualizacji Docker, bezpieczeństwa, kopii zapasowych i napraw.
---
### Często Zadawane Pytania i Diagnostyka

* **Jak zaktualizować panel?**
  - Panel sprawdza nowe wersje na Docker Hub i GitHub Releases i pokazuje plakietkę aktualizacji, gdy pojawi się nowe wydanie.
  - Aby zaktualizować, uruchom `docker compose pull && docker compose up -d` w folderze z plikiem `docker-compose.yml`. Folder `./data` zostaje zachowany.
  - Na serwerze NAS Synology użyj **Container Manager → Projekt → Akcja → Kompiluj** albo pozwól, by Harmonogram zadań DSM aktualizował go automatycznie. Zobacz [przewodnik Synology](https://github.com/EnricoFlammini/Dashboard_EERO/blob/main/deploy/synology/README.md).
  - Przycisk **Zaktualizuj kontener teraz (1 kliknięcie)** pojawia się tylko wtedy, gdy skonfigurowano Watchtower (`WATCHTOWER_URL` i `WATCHTOWER_TOKEN`). W pozostałych przypadkach, także z podłączonym gniazdem Docker, użyj powyższego polecenia.
* **Jakie dane urządzeń pochodzą bezpośrednio z infrastruktury eero?**
  - Stan połączenia, lokalny IP, adres MAC, węzeł nadrzędny, pasmo częstotliwości (**2.4 GHz, 5 GHz, 6 GHz lub Przewodowe**), kanał, moc sygnału w **dBm** oraz fizyczna prędkość połączenia (**PHY Link Rate**).
* **Zabezpieczenia i Ochrona Danych:**
  - **Ochrona CORS i CSRF:** Domyślnie zablokowane zapytania cross-origin i weryfikacja nagłówków żądań modyfikujących.
  - **Filtrowanie Haseł Wi-Fi:** Hasła sieciowe są usuwane przed prezentacją w publicznych punktach API.
  - **Ścisłe Uprawnienia:** Plik `session.json` zapisywany jest z restrykcyjnymi uprawnieniami `0600`.
  - **Dane logowania do usług:** Hasła i tokeny DNS, MQTT oraz powiadomień są zapisywane bez szyfrowania w `./data/metrics.db`. Chroń folder `./data` i jego kopie zapasowe.
* **Co zrobić, gdy sesja eero wygaśnie?**
  - Kliknij **Wyloguj** w menu bocznym i przejdź ponownie procedurę logowania (SMS, e-mail lub Amazon OAuth2).
* **Jak utworzyć kopię zapasową konfiguracji lokalnej?**
  - Wszystkie własne ustawienia (nazwy, kategorie, notatki, historia pomiarów) znajdują się w pliku `./data/metrics.db`. Wystarczy skopiować folder `./data`.
* **Dlaczego logowanie SMS/e-mail zwraca błąd 401?**
  - Jeśli konto eero zostało powiązane z profilem Amazon, skorzystaj z opcji **"Zaloguj się przez Amazon (OAuth2 / PKCE)"** w oknie logowania.
* **Jak skonfigurować Custom & Split DNS?**
  - Ustaw zmienne środowiskowe `CUSTOM_DNS_SERVERS` oraz `CUSTOM_DNS_DOMAINS`, aby lokalne zapytania były kierowane bezpośrednio do wewnętrznych serwerów DNS.
* **Jak działa automatyczna naprawa bazy SQLite?**
  - W razie uszkodzenia pliku w wyniku nagłego braku zasilania procedura naprawcza (`REINDEX`, odtworzenie tabel, odbudowa) przywraca spójność danych i zachowuje kopię `.corrupt.bak`.
* **Nie widać węzłów eero ani urządzeń, choć inne aplikacje eero działają?**
  - Kontener prawdopodobnie nie może połączyć się z chmurą eero przez DNS. Dołączone pliki compose nie wymuszają już publicznych resolverów (`1.1.1.1`, `8.8.8.8`, `9.9.9.9`), więc kontener korzysta z DNS hosta / sieci LAN. Jeśli Twój plik compose nadal zawiera blok `dns:`, a sieć blokuje lub przekierowuje wychodzący ruch DNS (Pi-hole, AdGuard Home, reguły zapory), usuń go i uruchom `docker compose up -d`. Dodaj `dns:` z powrotem tylko wtedy, gdy DNS w sieci LAN nie rozwiązuje chmury eero.
* **Jak długo ważne jest logowanie do panelu?**
  - Chodzi o lokalne konto panelu, a nie o sesję eero. Logowanie odnawia się, dopóki korzystasz z panelu. „Nigdy” wyłącza tylko wylogowanie z powodu braku aktywności. Ponowne logowanie jest nadal wymagane po 7 dniach bez otwierania dashboardu (1 dzień bez „Pozostań zalogowany”) i najpóźniej co 90 dni. Administrator może wybrać 30, 90 lub 365 dni zamiast 7 w **Ustawienia > Sterowanie i Goście**.
