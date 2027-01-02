---
id: kiosk-profiles-settings
title: 17. Vista Kiosk, Profili, Luminosità LED & Impostazioni Native
icon: sliders
summary: Guida passo-passo per /kiosk, WIDGET_TOKEN, gestione dedicata /profiles, slider LED 0-100%, impostazioni native eero e aggiornamenti multi-piattaforma.
---
### 1. Impostazioni Native eero & Hub Regole (Impostazioni > Controlli & Ospiti)
1. Apri **Impostazioni > Controlli & Ospiti** per attivare/disattivare **SQM**, **UPnP**, **Band Steering**, **WPA3**, **Thread** e **IPv6 upstream** direttamente sulla rete eero.
2. Scorri a **Port forwarding e prenotazioni DHCP** per cercare regole, aprire il dispositivo collegato o eliminare regole da un'unica vista. Le due liste partono chiuse e mostrano quante voci contengono: si aprono con un clic, o da sole quando fai una ricerca.
3. I campi in sola lettura (`MLO`, risparmio energetico, modalità bridge, `DDNS`, `eero Plus`) offrono piena visibilità senza chiamate cloud non supportate.

### 2. Gestione Dedicata Profili (`/profiles`)
1. Apri **Profili** dal menu laterale (oppure `/profiles`).
2. Clicca **+ Nuovo Profilo**, assegna un nome (es. *Bambini* o *Lavoro*), seleziona i dispositivi e premi **Crea**.
3. Usa **Pausa / Riprendi** per bloccare o ripristinare internet su tutti i dispositivi del profilo con 1 clic.
4. Usa **Rinomina**, **Assegna dispositivi** (in blocco) o la `×` sul singolo chip per aggiornare le associazioni. Vengono elencati solo i dispositivi senza profilo: per spostarne uno, toglilo prima dal profilo attuale.

### 3. Luminosità LED per Nodo e Globale (0–100%)
1. Nella **Dashboard**, usa lo slider **Tutti i LED** accanto al riavvio rete per attenuare o spegnere insieme tutti i nodi eero non-Echo.
2. All'interno di ogni scheda nodo, clicca **LED** per accendere/spegnere oppure trascina lo slider da `0%` a `100%`.
3. Non sai quale eero è quale? Clicca **Trova** sulla sua scheda: la luce lampeggia per circa 15 secondi, poi torna come prima.

### 4. Vista Kiosk Compatta (`/kiosk`) & `WIDGET_TOKEN`
1. Apri `/kiosk` (o `/widget`) su un tablet a parete, iPad o in un iframe Homarr/Dashy/Glance.
2. Parametri URL utili: `?compact=1` (layout compatto), `?refresh=15` (5–300s), `?theme=dark|light` e `?lang=it`.
3. Con `REQUIRE_LOCAL_AUTH=true`, imposta `WIDGET_TOKEN=<segreto>` e passa `?token=<segreto>` (oppure `Authorization: Bearer <segreto>` / `X-Widget-Token: <segreto>`). Il token è strettamente read-only e limitato a `/api/widget/summary` e `/metrics`.

### 5. Percorsi Dati Multi-Piattaforma & Aggiornamenti Contestuali
1. Apri **Impostazioni > Aggiornamenti > In Esecuzione Su** per verificare il runtime rilevato (`Docker`, `Kubernetes`, `Synology`, `Unraid`, `Add-on Home Assistant`, `systemd`, `Desktop`, `PyPI` o `Locale`), la cartella `DATA_DIR` e il comando di aggiornamento specifico.

### 6. Timer Rete Ospiti, Pause Temporizzate, Quiet Hours e Cronologia Notifiche (v1.8.2)
1. **Timer Rete Ospiti:** In **Impostazioni > Controlli & Ospiti**, attiva la rete ospiti per `1h`, `2h`, `4h`, `8h` oppure **Fino alle 10:00**. Il timer è salvato in SQLite e lo spegnimento avviene automaticamente lato server anche a browser chiuso.
2. **Pause Temporizzate (Dispositivi e Profili):** Metti in pausa un dispositivo dalla sua scheda o un profilo da `/profiles` per `30m`, `1h`, `2h` oppure **Fino alle 07:00**. Viene mostrato il countdown e la riattivazione avviene automaticamente alla scadenza. Con **Personalizzato...** scegli qualsiasi altra durata fino a 7 giorni, anche per la rete ospiti.
3. **Quiet Hours e Protezione Update eeroOS:** In **Impostazioni > Controlli & Ospiti > Notifiche**, configura la fascia silenziosa notturna (con bypass opzionale per cadute WAN/cloud) e lascia attiva la sospensione degli alert durante gli aggiornamenti firmware eeroOS.
4. **Campanella Notifiche (30 giorni):** Clicca sull'icona campanella nell'header per consultare gli avvisi degli ultimi 30 giorni, vedere lo stato di consegna (`Inviata`, `Quiet hours`, `Update hold`), segnare come letti o svuotare la cronologia (Admin).
