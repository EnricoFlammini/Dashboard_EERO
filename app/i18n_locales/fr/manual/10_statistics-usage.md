---
id: statistics-usage
title: 10. Statistiques, Consommation de données & Centre d'exportation
icon: chart-bar
summary: Analyse du trafic par appareil, widget Top Bandwidth Hogs, graphiques de répartition et export CSV/JSON.
---
### Statistiques avancées, Consommation de données & Centre d'exportation

* **Analyse de la consommation de données par appareil :**
  - Ouvrez l'onglet **"Consommation de données"** dans la fiche d'un appareil pour visualiser les volumes téléchargés et envoyés sur 3 périodes : **Dernières 24 heures**, **7 derniers jours** et **30 derniers jours**.
  - Graphiques interactifs Chart.js avec indicateurs KPI pour le volume descendant, montant et cumulé.
  - Algorithme résilient face aux veilles d'appareils et réinitialisations de compteurs matériels.
* **Widget "Top Bandwidth Hogs" :**
  - Carte dédiée sur la page d'accueil mettant en évidence les plus gros consommateurs de bande passante avec accès direct à leur fiche détaillée.
* **Statistiques & Répartition du réseau :**
  - Répartition des fréquences Wi-Fi (2.4 GHz, 5 GHz, 6 GHz, Câblé).
  - Équilibrage de charge entre les différents nœuds eero du maillage.
  - Catégories d'appareils et identification des fabricants hardware (OUI).
  - Infobulles interactives listant les appareils correspondants au survol des graphiques.
  - **Journal des coupures Internet :** Toutes les 30 secondes, le tableau de bord ouvre une connexion vers trois adresses publiques (1.1.1.1, 8.8.8.8, 9.9.9.9), sans utiliser les serveurs eero. Si aucune ne répond deux fois de suite, il enregistre une coupure avec son début, sa fin et sa cause (*Fournisseur d'accès* ou *Réseau domestique*). Les problèmes du réseau domestique ne réduisent pas la disponibilité. Le journal ne couvre que le temps où le tableau de bord fonctionne, et les coupures de quelques secondes peuvent passer inaperçues. Modifiez les adresses avec `OUTAGE_CHECK_TARGETS`, ou indiquez `off` pour désactiver les vérifications. La liste se télécharge en CSV ou JSON.
* **Centre d'exportation de données (CSV standard & JSON) :**
  - Export standardisé en 1 clic de l'inventaire des appareils, de l'historique des tests de vitesse, des mesures de signal et des consommations de données.
