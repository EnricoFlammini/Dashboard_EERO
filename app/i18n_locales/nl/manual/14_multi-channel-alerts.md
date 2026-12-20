---
id: multi-channel-alerts
title: 14. Meerkanaals-meldingen & Noodwaarschuwingen
icon: bell
summary: Meerkanaals-dispatcher (Telegram, Discord, Webhook, Pushover, Ntfy, Apprise voor Microsoft Teams, Slack, Google Chat en Gotify) en gespecialiseerde netwerkwaarschuwingen.
---
### Meerkanaals-meldingen & Noodwaarschuwingen

Het notificatiesysteem ondersteunt parallelle distributie van kritieke netwerkgebeurtenissen over meerdere kanalen:

* **Ondersteunde kanalen:**
  - **Telegram Bot:** Directe HTML-meldingen met gedetailleerde gegevens over knooppunten en apparaten.
  - **Discord Webhook:** Rijke embed-kaarten met kleurgecodeerde urgentieniveaus.
  - **Pushover:** Prioritaire pushmeldingen voor mobiele apparaten.
  - **Native Ntfy (sh):** Ondersteuning voor openbare `ntfy.sh`-servers of zelf-gehoste instanties met prioriteiten en token-authenticatie.
  - **Generieke Webhook:** JSON-payloads voor aangepaste integraties (Node-RED, n8n, Home Assistant).
  - **Apprise:** Eén instelling voor Microsoft Teams, Slack, Google Chat, Gotify en meer dan 100 andere diensten (zie hieronder).
* **Bedieningspanelen & Veiligheid:**
  - Instelbare configuratiekaarten onder *Instellingen -> Bediening* met **Direct testen**-knop.
  - Maskering van tokens en URL's als `••••••••` om onbedoelde openbaarmaking te voorkomen.
* **Geïntegreerde gespecialiseerde waarschuwingen:**
  - **Bufferbloat-verslechtering:** Waarschuwing bij een aanzienlijke toename van latentie onder belasting.
  - **Mesh-knooppunt kwaliteitsafwijking:** Melding bij DFS-radardetectie of storingen op de draadloze verbinding.
  - **Onbekend apparaat verbonden:** Inbraakdetectiemelding bij eerste verbinding van niet-geregistreerde apparaten.
  - **Knooppunt offline:** Dringende melding als een eero-toegangspunt uitvalt.

### Apprise: Microsoft Teams, Slack, Google Chat, Gotify en meer

[Apprise](https://github.com/caronc/apprise) is een ingebouwde meldingsbibliotheek die rechtstreeks vanuit het dashboard werkt zonder extra server of account. Schakel Apprise in bij **Meldingen** en voer een of meer Apprise-URL's in, gescheiden door komma's of spaties (ook instelbaar via `APPRISE_URLS`). Opgeslagen URL's worden gemaskeerd (`••••••••`) en **Test** stuurt een testbericht naar elke geconfigureerde dienst.

Meldingen behouden hun ernstniveau (pictogrammen, kleuren en opmaak per platform):

* **Microsoft Teams:** plak de Workflows-webhook-URL ongewijzigd (`powerplatform.com` of `logic.azure.com`).
  - Maak de webhook **vanuit Teams** (**⋯ → Workflows** → **Send webhook alerts to a channel/chat**) voor een ondertekende URL die eindigt op `&sig=…`.
  - Power Automate-flows met *Elke gebruiker in mijn tenant* vereisen OAuth en mislukken met HTTP 401.
  - Stuur voor persoonlijke meldingen naar **Chat with Flow bot** met jezelf als ontvanger.
* **Slack:** `slack://TokenA/TokenB/TokenC/#kanaal` of een volledige `https://hooks.slack.com/services/…`-URL.
* **Google Chat:** plak de webhook-URL van de ruimte (`https://chat.googleapis.com/v1/spaces/…`).
* **Gotify:** `gotify://jouw-server/AppToken` (of `gotifys://` voor HTTPS).
* **Overige diensten:** bekijk de [Apprise-wiki](https://github.com/caronc/apprise/wiki) voor alle ondersteunde URL-formaten.
