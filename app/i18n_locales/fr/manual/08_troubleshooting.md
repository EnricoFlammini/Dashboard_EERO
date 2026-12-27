---
id: troubleshooting
title: 8. Résolution des problèmes, Mises à jour & FAQ
icon: wrench
summary: FAQ sur la télémétrie, mise à jour automatique Docker, sécurité, sauvegardes et dépannage.
---
### Questions fréquentes & Résolution des problèmes

* **Comment mettre à jour le tableau de bord ?**
  - Le tableau de bord vérifie les nouvelles versions sur Docker Hub et GitHub Releases et affiche un badge de mise à jour lorsqu'une version sort.
  - Pour mettre à jour, exécutez `docker compose pull && docker compose up -d` dans le dossier qui contient votre `docker-compose.yml`. Le dossier `./data` est conservé.
  - Sur un NAS Synology, utilisez **Container Manager → Projet → Action → Construire**, ou laissez le Planificateur de tâches de DSM faire la mise à jour automatiquement. Consultez le [guide Synology](https://github.com/EnricoFlammini/Dashboard_EERO/blob/main/deploy/synology/README.md).
  - Le bouton **Mettre à jour le conteneur maintenant (1 clic)** n'apparaît que si Watchtower est configuré (`WATCHTOWER_URL` et `WATCHTOWER_TOKEN`). Dans tous les autres cas, même avec le socket Docker monté, utilisez la commande ci-dessus.
* **Quelles informations proviennent directement de l'infrastructure eero ?**
  - L'état de connexion, l'adresse IP locale, le MAC, le nœud de rattachement, la bande de fréquence (**2.4 GHz, 5 GHz, 6 GHz ou Câblé**), le canal, le niveau RSSI en **dBm** et le débit de liaison physique (**PHY Link Rate**).
* **Sécurité & Protection des données :**
  - **Protection CORS & CSRF :** Accès cross-origin restreint par défaut et validation des requêtes mutantes.
  - **Nettoyage des identifiants Wi-Fi :** Les mots de passe du réseau sont systématiquement expurgés des données publiques d'aperçu.
  - **Permissions strictes sur session.json :** Créé avec des droits restreints `0600` accessibles uniquement au processus du conteneur.
  - **Identifiants des services :** Les mots de passe et jetons DNS, MQTT et notifications sont enregistrés non chiffrés dans `./data/metrics.db`. Protégez le dossier `./data` et ses sauvegardes.
* **Que faire si la connexion eero expire ?**
  - Cliquez sur **Déconnexion** dans le menu latéral puis réitérez la procédure d'authentification (SMS, e-mail ou Amazon OAuth2).
* **Comment sauvegarder la configuration locale ?**
  - L'ensemble des données personnalisées (noms, catégories, notes, historiques, règles) réside dans `./data/metrics.db`. Il suffit de sauvegarder le dossier `./data`.
* **Pourquoi la connexion SMS/e-mail échoue-t-elle avec une erreur 401 ?**
  - Si votre compte eero est associé à un profil Amazon, utilisez l'option **"Connexion avec Amazon (OAuth2 / PKCE)"** dans la modale d'accès.
* **Comment configurer le Custom & Split DNS ?**
  - Définissez les variables d'environnement `CUSTOM_DNS_SERVERS` et `CUSTOM_DNS_DOMAINS` pour résoudre directement les domaines locaux via vos serveurs DNS internes.
* **Comment fonctionne l'autoréparation SQLite ?**
  - En cas de corruption liée à un arrêt brusque, le moteur applique une récupération en 3 phases (`REINDEX`, recréation de table, sauvegarde et reconstruction) en créant une copie `.corrupt.bak`.
* **Aucun nœud eero ni appareil n'apparaît, alors que les autres applis eero fonctionnent ?**
  - Le conteneur n'arrive probablement pas à joindre le cloud eero via DNS. Les fichiers compose fournis n'imposent plus de résolveurs publics (`1.1.1.1`, `8.8.8.8`, `9.9.9.9`) : le conteneur utilise le DNS de l'hôte / du LAN. Si votre propre compose contient encore un bloc `dns:` et que votre réseau bloque ou redirige le DNS sortant (Pi-hole, AdGuard Home, règles de pare-feu), supprimez-le puis lancez `docker compose up -d`. Ne remettez `dns:` que si le DNS de votre LAN ne résout pas le cloud eero.
* **Combien de temps dure la connexion au tableau de bord ?**
  - Il s'agit du compte local du tableau de bord, pas de la session eero. La connexion se renouvelle tant que vous utilisez le tableau de bord. « Jamais » désactive uniquement la déconnexion pour inactivité. Vous devrez tout de même vous reconnecter après 7 jours sans ouvrir le tableau de bord (1 jour sans « Rester connecté »), et au plus tard tous les 90 jours. Un administrateur peut choisir 30, 90 ou 365 jours au lieu de 7 dans **Paramètres > Contrôles & Invités**.
