---
id: kiosk-profiles-settings
title: 17. Vue Kiosk, Profils, Luminosité LED & Paramètres Natifs
icon: sliders
summary: Guide pas à pas pour /kiosk, WIDGET_TOKEN, la vue dédiée /profiles, les curseurs LED 0-100%, les réglages eero natifs et les mises à jour multiplateformes.
---
### 1. Paramètres natifs eero & Centre de règles
Ouvrez **Paramètres > Contrôles & Invités** pour modifier **SQM**, **UPnP**, **Band Steering**, **WPA3**, **Thread** et **IPv6 upstream**, et consultez toutes vos redirections de ports et réservations DHCP au même endroit.

### 2. Gestion dédiée des profils (`/profiles`)
Créez des profils, renommez-les, mettez Internet en pause/reprise en un clic et assignez des appareils en masse depuis `/profiles`.

### 3. Luminosité LED (0–100%)
Ajustez tous les nœuds non-Echo via le curseur **Toutes les LED** dans la vue Topologie Mesh, ou individuellement sur chaque carte nœud.

### 4. Vue Kiosk (`/kiosk`) & `WIDGET_TOKEN`
Utilisez `/kiosk?compact=1&refresh=15&theme=dark` pour un affichage mural ou un iframe. Avec `REQUIRE_LOCAL_AUTH=true`, configurez `WIDGET_TOKEN` (accès lecture seule limité à `/api/widget/summary` et `/metrics`).

### 5. Mises à jour multiplateformes
La page **Mises à jour** affiche l'environnement détecté (`Docker`, `Synology`, `Unraid`, `HA Add-on`, `systemd`, `Desktop`, `PyPI`, `Local`), le dossier `DATA_DIR` et la commande adaptée.
