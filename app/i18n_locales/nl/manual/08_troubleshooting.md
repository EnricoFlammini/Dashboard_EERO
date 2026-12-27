---
id: troubleshooting
title: 8. Probleemoplossing, Updates & Veelgestelde Vragen
icon: wrench
summary: Veelgestelde vragen over telemetrie, Docker auto-update, beveiliging, back-ups en onderhoud.
---
### Veelgestelde Vragen & Probleemoplossing

* **Hoe werk ik het dashboard bij?**
  - Het dashboard controleert Docker Hub en GitHub Releases op nieuwe versies en toont een update-badge zodra er een uit is.
  - Voer om bij te werken `docker compose pull && docker compose up -d` uit in de map met je `docker-compose.yml`. De map `./data` blijft behouden.
  - Gebruik op een Synology-NAS **Container Manager → Project → Actie → Bouwen**, of laat DSM Taakplanner automatisch bijwerken. Zie de [Synology-handleiding](https://github.com/EnricoFlammini/Dashboard_EERO/blob/main/deploy/synology/README.md).
  - De knop **Update de container nu (1 klik)** verschijnt alleen als Watchtower is geconfigureerd (`WATCHTOWER_URL` en `WATCHTOWER_TOKEN`). Gebruik in alle andere gevallen, ook met gekoppelde Docker-socket, de opdracht hierboven.
* **Welke apparaatgegevens zijn rechtstreeks afkomstig van eero?**
  - Verbindingsstatus, lokaal IP, MAC-adres, verbonden mesh-knooppunt, frequentieband (**2.4 GHz, 5 GHz, 6 GHz of bekabeld**), kanaal, signaalsterkte in **dBm** en fysieke verbindingssnelheid (**PHY Link Rate**).
* **Beveiliging & Gegevensbescherming:**
  - **CORS- & CSRF-bescherming:** Cross-origin-toegang standaard beperkt en verificatie van wijzigingsverzoeken.
  - **Wachtwoordfiltering:** Wi-Fi-wachtwoorden worden automatisch verwijderd uit publieke API-eindpunten.
  - **Strikte rechten:** `session.json` wordt beveiligd met toegangsrechten `0600`.
  - **Inloggegevens van diensten:** Wachtwoorden en tokens voor DNS, MQTT en meldingen staan onversleuteld in `./data/metrics.db`. Bescherm de map `./data` en de back-ups ervan.
* **Wat te doen als de eero-sessie verloopt?**
  - Klik op **Afmelden** in de zijbalk en doorloop de aanmeldprocedure opnieuw (sms, e-mail of Amazon OAuth2).
* **Hoe maak ik een back-up van mijn lokale instellingen?**
  - Alle aanpassingen (namen, categorieën, notities, testhistorie) staan in `./data/metrics.db`. Het volstaat een kopie te maken van de map `./data`.
* **Waarom mislukt inloggen via sms/e-mail met fout 401?**
  - Als uw eero-account gekoppeld is aan Amazon, gebruikt u de optie **"Aanmelden met Amazon (OAuth2 / PKCE)"** in het inlogvenster.
* **Hoe stel ik Custom & Split DNS in?**
  - Configureer de omgevingsvariabelen `CUSTOM_DNS_SERVERS` en `CUSTOM_DNS_DOMAINS` om interne domeinen direct via lokale DNS-servers op te lossen.
* **Hoe werkt automatisch SQLite-herstel?**
  - Bij databasefouten door onverwachte stroomuitval voert het systeem een herstelprocedure in 3 stappen uit (`REINDEX`, tabelherstel, reconstructie) en bewaart een kopie `.corrupt.bak`.
* **Er verschijnen geen eero-nodes of apparaten, terwijl andere eero-apps wel werken?**
  - Waarschijnlijk bereikt de container de eero-cloud niet via DNS. De meegeleverde compose-bestanden forceren geen publieke resolvers meer (`1.1.1.1`, `8.8.8.8`, `9.9.9.9`), dus de container gebruikt de DNS van je host / LAN. Staat er in je eigen compose-bestand nog een `dns:`-blok en blokkeert of omleidt je netwerk uitgaand DNS (Pi-hole, AdGuard Home, firewallregels), verwijder het dan en voer `docker compose up -d` uit. Voeg `dns:` alleen terug toe als je LAN-DNS de eero-cloud niet kan resolven.
* **Hoelang blijft de aanmelding bij het dashboard geldig?**
  - Dit gaat om het lokale dashboardaccount, niet om de eero-sessie. De aanmelding wordt verlengd zolang u het dashboard gebruikt. “Nooit” schakelt alleen het uitloggen bij inactiviteit uit. Na 7 dagen zonder het dashboard te openen (1 dag zonder “Blijf aangemeld”) en uiterlijk elke 90 dagen moet u opnieuw inloggen. Een beheerder kan onder **Instellingen > Bediening & Gasten** 30, 90 of 365 dagen kiezen in plaats van 7.
