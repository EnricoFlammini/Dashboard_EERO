---
id: device-details
title: 5. Apparaatmetagegevens, Statische IP's & Poortdoorschakeling
icon: adjustments
summary: Profiel, aangepaste namen, categorie-iconen, lokale notities, DHCP-reserveringen, IPv6 en port forwarding.
---
### Beheer en Configuratie van Individuele Apparaten

* **Apparaatdetails-venster:**
  - **Aangepaste naam & categorie:** Wijs categorieën toe (Computer, Mobiel, Smart Home, Entertainment, Gaming, Server/NAS, Overig) opgeslagen in de lokale SQLite-database.
  - **Lokale notities & documentatie:** Vrij tekstveld voor fysieke locaties, servicepoorten of onderhoudsnotities. Notities zijn niet versleuteld: sla er geen wachtwoorden in op.
  - **Dual-Stack IPv6-adressen met 1-klik kopiëren:** Speciaal overzicht voor SLAAC- en Link-Local-adressen met snelle kopieerknop.
  - **DHCP-reservering (Statisch IP):** Wijs een vast IP-adres toe met automatische conflictcontrole.
  - **Poortdoorschakeling & IPv6-firewall:** Configureer IPv4-doorschakelingen (WAN-poort -> LAN-poort) en IPv6-pinhole-regels voor TCP/UDP-poorten.
  - **Profielwissel:** Wijs het apparaat direct toe aan een ander eero-profiel.
  - **Visuele categoriekeuze:** Selecteer intuïtieve pictogrammen met herstelmogelijkheid naar de eero-standaard.
  - **Directe RAM-cachesynchronisatie:** Bij het opslaan van gegevens wordt de werkgeheugencache meteen bijgewerkt zonder te wachten op de volgende peilcyclus.
