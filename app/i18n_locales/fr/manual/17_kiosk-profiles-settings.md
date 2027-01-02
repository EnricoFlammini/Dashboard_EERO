---
id: kiosk-profiles-settings
title: 17. Vue Kiosk, Profils, Luminosité LED & Paramètres Natifs
icon: sliders
summary: Guide pas à pas pour /kiosk, WIDGET_TOKEN, la vue dédiée /profiles, les curseurs LED 0-100%, les réglages eero natifs et les mises à jour multiplateformes.
---
### 1. Paramètres natifs eero & Centre de règles
Ouvrez **Paramètres > Contrôles & Invités** pour modifier **SQM**, **UPnP**, **Band Steering**, **WPA3**, **Thread** et **IPv6 upstream**, et consultez toutes vos redirections de ports et réservations DHCP au même endroit. Les deux listes sont repliées au départ et indiquent leur nombre d'entrées ; un clic ou une recherche les ouvre.

### 2. Gestion dédiée des profils (`/profiles`)
Créez des profils, renommez-les, mettez Internet en pause/reprise en un clic et assignez des appareils en masse depuis `/profiles`. Seuls les appareils sans profil sont proposés : pour en déplacer un, retirez-le d'abord de son profil actuel.

### 3. Luminosité LED (0–100%)
Ajustez tous les nœuds non-Echo via le curseur **Toutes les LED** dans la vue Topologie Mesh, ou individuellement sur chaque carte nœud.
Pour repérer un eero, cliquez sur **Trouver** sur sa carte : son voyant clignote pendant environ 15 secondes, puis revient à son état initial.

### 4. Vue Kiosk (`/kiosk`) & `WIDGET_TOKEN`
Utilisez `/kiosk?compact=1&refresh=15&theme=dark` pour un affichage mural ou un iframe. Avec `REQUIRE_LOCAL_AUTH=true`, configurez `WIDGET_TOKEN` (accès lecture seule limité à `/api/widget/summary` et `/metrics`).

### 5. Mises à jour multiplateformes
La page **Mises à jour** affiche l'environnement détecté (`Docker`, `Synology`, `Unraid`, `HA Add-on`, `systemd`, `Desktop`, `PyPI`, `Local`), le dossier `DATA_DIR` et la commande adaptée.

### 6. Minuteur Wi-Fi Invité, Pauses Temporisées, Heures Calmes et Historique (v1.8.2)
1. **Minuteur Wi-Fi Invité :** Dans **Paramètres > Contrôles & Invités**, activez le Wi-Fi invité pour `1h`, `2h`, `4h`, `8h` ou **Jusqu'à 10:00**. Le minuteur est enregistré dans SQLite et s'arrête automatiquement côté serveur.
2. **Pauses Temporisées (Appareils et Profils) :** Mettez en pause un appareil ou un profil (`/profiles`) pour `30m`, `1h`, `2h` ou **Jusqu'à 07:00** avec reprise automatique à l'expiration. **Personnalisé...** permet toute autre durée jusqu'à 7 jours, y compris pour le Wi-Fi invité.
3. **Heures Calmes et Protection MAJ eeroOS :** Dans **Paramètres > Contrôles & Invités > Notifications**, configurez les heures calmes (avec exception coupure WAN/cloud optionnelle) et la retenue des alertes pendant les mises à jour eeroOS.
4. **Cloche de Notifications (30 jours) :** Cliquez sur l'icône cloche dans l'en-tête pour consulter l'historique des 30 derniers jours, voir le statut d'envoi, tout marquer comme lu ou vider l'historique (Admin).
