---
id: statistics-usage
title: 10. Statistieken, Dataverbruik & Exportcentrum
icon: chart-bar
summary: Analyse van dataverkeer per apparaat, Top Bandwidth Hogs-widget, verdelingsgrafieken en CSV/JSON-export.
---
### Geavanceerde Statistieken, Dataverbruik & Exportcentrum

* **Dataverbruikscontrole per apparaat:**
  - Open het tabblad **"Dataverbruik"** in het apparaatvenster voor inzicht in download- en uploadvolumes over 3 perioden: **Laatste 24 uur**, **Laatste 7 dagen** en **Laatste 30 dagen**.
  - Interactieve Chart.js-grafieken met indicatoren voor download, upload en gecombineerd verkeer.
  - Robuust algoritme dat rekening houdt met slaapstanden en resets van apparaattellers.
* **"Top Bandwidth Hogs"-widget:**
  - Dashboardkaart die direct de grootste dataverbruikers toont met 1-klik toegang tot details.
* **Netwerkstatistieken & Verdelingen:**
  - Frequentieverdeling (2.4 GHz, 5 GHz, 6 GHz, Bekabeld).
  - Belastingverdeling over de verschillende mesh-knooppunten.
  - Apparaatcategorieën en herkenning van hardwarefabrikanten (OUI).
  - Interactieve tooltips met apparaatvoorbeelden bij het aanwijzen van grafieken.
  - **Logboek van internetstoringen:** Elke 30 seconden opent het dashboard een verbinding met drie openbare adressen (1.1.1.1, 8.8.8.8, 9.9.9.9), zonder eero-servers te gebruiken. Als er twee keer achter elkaar geen enkel adres antwoordt, wordt een storing vastgelegd met begin, einde en oorzaak (*Internetprovider* of *Thuisnetwerk*). Problemen in het thuisnetwerk verlagen de beschikbaarheid niet. Het logboek dekt alleen de tijd dat het dashboard draait, en storingen van enkele seconden kunnen ontbreken. Wijzig de adressen met `OUTAGE_CHECK_TARGETS`, of gebruik `off` om de controles uit te schakelen. De lijst is te downloaden als CSV of JSON.
* **Data-exportcentrum (Standaard CSV & JSON):**
  - 1-Klik export van apparatenoverzicht, snelheidstests, signaalmetingen en dataverbruik.
