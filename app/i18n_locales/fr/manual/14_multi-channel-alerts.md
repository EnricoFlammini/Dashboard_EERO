---
id: multi-channel-alerts
title: 14. Alertes multicanaux & Notifications d'urgence
icon: bell
summary: Dispatcher multicanal (Telegram, Discord, Webhook, Pushover, Ntfy, Apprise pour Microsoft Teams, Slack, Google Chat et Gotify) et alertes spécialisées.
---
### Alertes multicanaux & Notifications d'urgence

Le moteur de notifications prend en charge une diffusion multicanal des événements réseau critiques :

* **Canaux pris en charge :**
  - **Bot Telegram :** Alertes instantanées formatées en HTML avec détails du nœud et de l'appareil.
  - **Webhook Discord :** Notifications riches avec cartes intégrées et codes couleur de gravité.
  - **Pushover :** Notifications push prioritaires pour appareils mobiles.
  - **Ntfy (sh) natif :** Support des serveurs publics `ntfy.sh` ou instances auto-hébergées avec priorités et authentification par jeton.
  - **Webhook générique :** Envoi de charges utiles JSON pour intégrations personnalisées (Node-RED, n8n, Home Assistant).
  - **Apprise :** Un seul paramètre pour atteindre Microsoft Teams, Slack, Google Chat, Gotify et plus de 100 autres services (voir ci-dessous).
* **Panneaux de contrôle & Masquage des secrets :**
  - Interface dédiée dans *Paramètres -> Contrôles* avec bouton de **Test immédiat**.
  - Masquage des jetons et URL de webhooks sous forme de `••••••••` pour prévenir les fuites accidentelles.
* **Alertes spécialisées intégrées :**
  - **Dégradation du Bufferbloat :** Avertissement lorsque la latence sous charge se dégrade fortement.
  - **Anomalie de qualité du nœud Mesh :** Alerte en cas de détection radar DFS ou d'affaiblissement de la liaison inter-nœuds.
  - **Appareil inconnu connecté (Alerte intrusion) :** Notification dès qu'un équipement non répertorié rejoint le réseau.
  - **Nœud déconnecté :** Notification d'urgence en cas de coupure d'un point d'accès eero.

### Apprise : Microsoft Teams, Slack, Google Chat, Gotify et plus

[Apprise](https://github.com/caronc/apprise) est une bibliothèque de notification intégrée qui s'exécute directement dans l'application sans serveur supplémentaire. Activez-la dans **Notifications** et saisissez une ou plusieurs URL Apprise séparées par des virgules ou des espaces (ou via `APPRISE_URLS`). Les URL enregistrées sont masquées (`••••••••`) et **Tester** envoie un message de test à tous les services configurés.

Les alertes conservent leur niveau de gravité (icônes, couleurs et mise en forme adaptées à chaque service) :

* **Microsoft Teams :** collez l'URL du webhook Workflows telle quelle (`powerplatform.com` ou `logic.azure.com`).
  - Créez le webhook **depuis Teams** (**⋯ → Workflows** → **Send webhook alerts to a channel/chat**) pour obtenir une URL signée se terminant par `&sig=…`.
  - Les flux Power Automate limités à *Tout utilisateur de mon locataire* nécessitent OAuth et renvoient HTTP 401.
  - Pour des alertes personnelles, publiez vers **Chat with Flow bot** en vous désignant comme destinataire.
* **Slack :** `slack://TokenA/TokenB/TokenC/#canal` ou l'URL complète `https://hooks.slack.com/services/…`.
* **Google Chat :** URL du webhook de l'espace (`https://chat.googleapis.com/v1/spaces/…`).
* **Gotify :** `gotify://votre-serveur/AppToken` (ou `gotifys://` en HTTPS).
* **Autres services :** consultez le [wiki Apprise](https://github.com/caronc/apprise/wiki) pour la liste complète des formats pris en charge.
