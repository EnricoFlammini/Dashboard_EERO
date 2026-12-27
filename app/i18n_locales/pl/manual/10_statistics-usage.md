---
id: statistics-usage
title: 10. Statystyki, Zużycie Danych i Centrum Eksportu
icon: chart-bar
summary: Analiza ruchu dla poszczególnych urządzeń, widżet Top Bandwidth Hogs, wykresy podziału i eksport CSV/JSON.
---
### Zaawansowane Statystyki, Zużycie Danych i Centrum Eksportu

* **Szczegółowa Kontrola Zużycia Danych:**
  - W zakładce **"Zużycie Danych"** w karcie urządzenia można sprawdzić wolumen pobierania i wysyłania w 3 zakresach czasowych: **Ostatnie 24 godziny**, **Ostatnie 7 dni** i **Ostatnie 30 dni**.
  - Interaktywne wykresy Chart.js ze wskaźnikami KPI dla danych pobranych, wysłanych i łącznego ruchu.
  - Trwały algorytm odporny na usypianie urządzeń i resetowanie liczników sprzętowych.
* **Widżet "Top Bandwidth Hogs":**
  - Karta na głównym pulpicie wyróżniająca urządzenia generujące największy ruch sieciowy z szybkim przejściem do szczegółów.
* **Statystyki i Dystrybucja Ruchu:**
  - Podział według pasm Wi-Fi (2.4 GHz, 5 GHz, 6 GHz, Przewodowe).
  - Równoważenie obciążenia pomiędzy poszczególnymi węzłami mesh.
  - Kategorie urządzeń i identyfikacja producentów sprzętu (OUI).
  - Interaktywne dymki z podglądem listy urządzeń po najechaniu kursorem na wykres.
  - **Dziennik przerw w dostępie do Internetu:** Co 30 sekund dashboard otwiera połączenie z trzema publicznymi adresami (1.1.1.1, 8.8.8.8, 9.9.9.9), bez użycia serwerów eero. Gdy dwa razy z rzędu żaden nie odpowie, zapisuje przerwę z początkiem, końcem i przyczyną (*Dostawca Internetu* lub *Sieć domowa*). Problemy sieci domowej nie obniżają dostępności. Dziennik obejmuje tylko czas działania dashboardu, a kilkusekundowe przerwy mogą zostać pominięte. Adresy zmienisz w `OUTAGE_CHECK_TARGETS`, a wartość `off` wyłącza sprawdzanie. Listę można pobrać jako CSV lub JSON.
* **Centrum Eksportu Danych (Standardowy CSV i JSON):**
  - Eksport 1-kliknięciem spisu urządzeń, historii pomiarów prędkości, próbek sygnału oraz zużycia danych.
