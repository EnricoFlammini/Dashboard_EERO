---
id: kiosk-profiles-settings
title: 17. Kiosk-Ansicht, Profile, LED-Helligkeit & Native Einstellungen
icon: sliders
summary: Schritt-für-Schritt-Anleitung für /kiosk, WIDGET_TOKEN, /profiles, LED-Regler 0-100%, native eero-Einstellungen und Multiplattform-Updates.
---
### 1. Native eero-Einstellungen & Regel-Hub
Öffne **Einstellungen > Steuerung & Gäste**, um **SQM**, **UPnP**, **Band Steering**, **WPA3**, **Thread** und **IPv6 upstream** direkt umzuschalten und Portweiterleitungen/DHCP-Reservierungen zentral zu verwalten. Beide Listen sind anfangs eingeklappt und zeigen die Anzahl der Einträge; ein Klick oder eine Suche öffnet sie.

### 2. Eigene Profilverwaltung (`/profiles`)
Erstelle Profile, benenne sie um, pausiere oder aktiviere Internet mit einem Klick und weise Geräte gebündelt zu. Es werden nur Geräte ohne Profil angeboten: Entferne ein Gerät zuerst aus seinem aktuellen Profil, um es zu verschieben.

### 3. LED-Helligkeit (0–100%)
Regle alle Nicht-Echo-Knoten gemeinsam über **Alle LEDs** oder individuell in jeder Knotenkarte.
Um einen eero zu finden, klicke auf seiner Karte auf **Finden**: Das Licht blinkt etwa 15 Sekunden und kehrt dann zum vorherigen Zustand zurück.

### 4. Kiosk-Ansicht (`/kiosk`) & `WIDGET_TOKEN`
Nutze `/kiosk?compact=1&refresh=15&theme=dark` für Wandtablets oder iFrames. Bei `REQUIRE_LOCAL_AUTH=true` erlaubt `WIDGET_TOKEN` reinen Lesezugriff auf `/api/widget/summary` und `/metrics`.

### 5. Multiplattform-Updates
Die Seite **Updates** zeigt die erkannte Laufzeitumgebung, `DATA_DIR` und den passenden Update-Befehl.

### 6. Gäste-WLAN-Timer, Zeitgesteuerte Pausen, Ruhezeiten & Verlauf (v1.8.2)
1. **Gäste-WLAN-Timer:** Aktiviere unter **Einstellungen > Steuerung & Gäste** das Gäste-WLAN für `1h`, `2h`, `4h`, `8h` oder **Bis 10:00**. Der Timer wird in SQLite gespeichert und serverseitig automatisch beendet.
2. **Zeitgesteuerte Pausen (Geräte & Profile):** Pausiere ein Gerät oder Profil (`/profiles`) für `30m`, `1h`, `2h` oder **Bis 07:00** mit automatischer Wiederaufnahme. Mit **Benutzerdefiniert...** ist jede andere Dauer bis 7 Tage möglich, auch für das Gäste-WLAN.
3. **Ruhezeiten & eeroOS-Update-Schutz:** Konfiguriere unter **Einstellungen > Steuerung & Gäste > Benachrichtigungen** die Ruhezeiten (optional mit Ausnahme für WAN-/Cloud-Ausfälle) sowie die Unterdrückung von Fehlalarmen während eeroOS-Updates.
4. **Benachrichtigungsglocke (30 Tage):** Klicke oben auf das Glockensymbol, um den 30-Tage-Verlauf samt Zustellstatus zu prüfen, als gelesen zu markieren oder zu leeren (Admin).
