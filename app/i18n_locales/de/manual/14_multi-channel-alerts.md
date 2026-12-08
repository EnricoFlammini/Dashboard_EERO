---
id: multi-channel-alerts
title: 14. Multi-Kanal-Alarme & Notfall-Benachrichtigungen
icon: bell
summary: Mehrkanal-Dispatcher (Telegram, Discord, Webhook, Pushover, Ntfy, Apprise für Microsoft Teams, Slack, Google Chat und Gotify) und spezialisierte Netzwerkalarme.
---
### Multi-Kanal-Alarme & Notfall-Benachrichtigungen

Das Benachrichtigungssystem unterstützt die parallele Weiterleitung kritischer Netzwerkereignisse über verschiedene Kanäle:

* **Unterstützte Kanäle:**
  - **Telegram Bot:** Sofortige HTML-formatierte Alarmmeldungen mit Knoten- und Gerätedetails.
  - **Discord Webhook:** Formatierte Einbettungskarten mit farblicher Schweregradabstufung.
  - **Pushover:** Priorisierte Push-Nachrichten für mobile Endgeräte.
  - **Natives Ntfy (sh):** Unterstützung für öffentliche `ntfy.sh`-Server oder selbstgehostete Instanzen mit Prioritäten und Token-Authentifizierung.
  - **Generischer Webhook:** Übertragung von JSON-Nutzdaten für eigene Automationssysteme (Node-RED, n8n, Home Assistant).
  - **Apprise:** Eine einzige Einstellung für Microsoft Teams, Slack, Google Chat, Gotify und über 100 weitere Dienste (siehe unten).
* **Einstellungskarten & Passwortmaskierung:**
  - Dedizierte Konfigurationsmasken unter *Einstellungen -> Steuerungen* mit Schaltfläche für **Sofortigen Testversand**.
  - Maskierung von Schlüsseln und URLs als `••••••••` zur Vermeidung unbeabsichtigter Offenlegung.
* **Integrierte Spezialalarme:**
  - **Bufferbloat-Verschlechterung:** Warnung bei spürbarem Anstieg der Latenz unter Netzwerklast.
  - **Mesh-Knoten-Qualitätsabweichung:** Meldung bei DFS-Radarereignissen oder Störungen der Funkbrücken.
  - **Unbekanntes Gerät verbunden:** Einbruchsschutz-Warnung bei Erstkontakt nicht registrierter Geräte.
  - **Knoten getrennt:** Sofortmeldung bei Ausfall eines eero-Zugangspunkts.

### Apprise: Microsoft Teams, Slack, Google Chat, Gotify und mehr

[Apprise](https://github.com/caronc/apprise) ist eine im Dashboard integrierte Benachrichtigungsbibliothek. Sie läuft direkt in der Anwendung und sendet ohne zusätzlichen Server oder Account an jeden Dienst. Aktiviere Apprise unter **Benachrichtigungen** und gib eine oder mehrere Apprise-URLs (getrennt durch Kommas oder Leerzeichen) ein – alternativ über die Umgebungsvariable `APPRISE_URLS`. Gespeicherte URLs werden als `••••••••` maskiert und **Test** sendet eine Testnachricht an alle konfigurierten Dienste.

Der Schweregrad bleibt erhalten: Warnungen, Fehler und Wiederherstellungen zeigen passende Symbole und Farben, und Formatierungen werden automatisch angepasst.

* **Microsoft Teams:** Workflows-Webhook-URL unverändert einfügen (`powerplatform.com` oder `logic.azure.com`).
  - Webhook **direkt in Teams** erstellen (**⋯ → Workflows** → **Webhook-Benachrichtigungen an einen Kanal/Chat senden**), um eine signierte `&sig=…`-URL zu erhalten.
  - In Power Automate erstellte Flows mit *Jeder Benutzer in meinem Mandanten* erfordern OAuth und werden mit HTTP 401 abgelehnt.
  - Für persönliche Alarme an **Chat mit Flow-Bot** mit dir selbst als Empfänger senden (nicht an den „(Du)“-Selbstchat).
* **Slack:** `slack://TokenA/TokenB/TokenC/#channel` oder die vollständige `https://hooks.slack.com/services/…`-URL.
* **Google Chat:** Webhook-URL des Bereichs (`https://chat.googleapis.com/v1/spaces/…`).
* **Gotify:** `gotify://dein-server/AppToken` (bzw. `gotifys://` für HTTPS).
* **Weitere Dienste:** Alle anderen Apprise-URL-Formate werden nach bestem Bemühen unterstützt (siehe [Apprise-Wiki](https://github.com/caronc/apprise/wiki)).
