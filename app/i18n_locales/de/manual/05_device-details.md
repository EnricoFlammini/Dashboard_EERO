---
id: device-details
title: 5. Gerätemetadaten, Statische IPs & Portweiterleitung
icon: adjustments
summary: Benutzerdefinierte Namen, Kategorie-Icons, lokale Notizen, feste DHCP-Leases, IPv6 und Portfreigaben.
---
### Verwaltung und Konfiguration einzelner Geräte

* **Gerätedetail-Dialog:**
  - **Benutzerdefinierter Name & Kategorie:** Vergabe von Kategorien (Computer, Mobilgerät, Smart Home, Unterhaltung, Gaming, Server/NAS, Sonstiges) mit lokaler SQLite-Speicherung.
  - **Lokale Notizen & Dokumentation:** Freies Textfeld für Gerätestandorte, Dienstports oder Wartungshinweise. Notizen sind nicht verschlüsselt: Speichern Sie dort keine Passwörter.
  - **Dual-Stack IPv6-Adressen mit 1-Klick-Kopieren:** Eigener Bereich für globale SLAAC- und Link-Local-Adressen mit Schnellkopier-Schaltfläche.
  - **Feste IP-Reservierung (Statische DHCP-Lease):** Zuweisung einer dauerhaften IP-Adresse mit automatischer Adresskonfliktprüfung.
  - **Portweiterleitung & IPv6-Firewall:** Konfiguration von IPv4-Portfreigaben (WAN-Port -> LAN-Port) und IPv6-Firewall-Pinhole-Regeln für TCP/UDP-Ports.
  - **Profilwechsel:** Zuweisung des Geräts zu einem anderen eero-Profil direkt in der Übersicht.
  - **Visuelle Kategorie-Auswahl:** Schnellauswahl über intuitive Icons mit automatischer Rücksetzmöglichkeit auf die eero-Daten.
  - **Sofortige RAM-Cache-Synchronisation:** Beim Speichern von Gerätedaten wird der Arbeitsspeicher-Cache sofort aktualisiert, ohne den nächsten Abfragezyklus abzuwarten.
