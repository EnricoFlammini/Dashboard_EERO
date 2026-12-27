---
id: statistics-usage
title: 10. Statistiken, Datenverbrauch & Export-Zentrum
icon: chart-bar
summary: Datenverkehrsanalyse pro Gerät, Top-Bandwidth-Hogs-Widget, Verteilungsdiagramme und CSV/JSON-Export.
---
### Erweiterte Statistiken, Datenverbrauch & Export-Zentrum

* **Gerätespezifische Datenverbrauchsanalyse:**
  - Öffnen Sie den Reiter **"Datenverbrauch"** im Gerätedialog, um Download- und Upload-Volumina für drei Zeiträume einzusehen: **Letzte 24 Stunden**, **Letzte 7 Tage** und **Letzte 30 Tage**.
  - Interaktive Chart.js-Diagramme mit Kennzahlen für Download, Upload und Gesamtverkehr.
  - Robuster Algorithmus, unempfindlich gegenüber Standby-Phasen oder Neustarts von Netzwerkgeräten.
* **"Top Bandwidth Hogs"-Widget:**
  - Übersichtskarte auf dem Haupt-Dashboard zur schnellen Identifikation der größten Bandbreitenverbraucher mit Direktzugriff auf Details.
* **Netzwerkstatistiken & Verteilungen:**
  - WLAN-Frequenzverteilung (2.4 GHz, 5 GHz, 6 GHz, LAN).
  - Lastverteilung der Clients über die verschiedenen Mesh-Knoten.
  - Gerätekategorien und Hardware-Hersteller-Erkennung (OUI).
  - Interaktive Tooltips mit Vorschau verbundener Geräte beim Überfahren von Diagrammen.
  - **Protokoll der Internetausfälle:** Alle 30 Sekunden öffnet das Dashboard eine Verbindung zu drei öffentlichen Adressen (1.1.1.1, 8.8.8.8, 9.9.9.9), ohne eero-Server zu nutzen. Antwortet zweimal hintereinander keine davon, wird ein Ausfall mit Beginn, Ende und Ursache (*Internetanbieter* oder *Heimnetzwerk*) erfasst. Probleme im Heimnetzwerk senken die Verfügbarkeit nicht. Das Protokoll deckt nur die Zeit ab, in der das Dashboard läuft; Ausfälle von wenigen Sekunden können fehlen. Die Adressen lassen sich mit `OUTAGE_CHECK_TARGETS` ändern, `off` schaltet die Prüfungen ab. Die Liste ist als CSV oder JSON verfügbar.
* **Daten-Export-Zentrum (Standard-CSV & JSON):**
  - 1-Klick-Export für Geräteinventar, Geschwindigkeitstests, Signalstärkemessungen und Verbrauchsdaten.
