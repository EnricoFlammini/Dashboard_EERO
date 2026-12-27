---
id: troubleshooting
title: 8. Risoluzione Problemi, Aggiornamenti & FAQ
icon: wrench
summary: FAQ su telemetria, motore di auto-aggiornamento Docker, sicurezza, backup e manutenzione.
---
### Domande Frequenti & Troubleshooting

* **Come si aggiorna la dashboard?**
  - La dashboard controlla le nuove versioni su Docker Hub e GitHub Releases e mostra un badge di aggiornamento quando ne esce una.
  - Per aggiornare, esegui `docker compose pull && docker compose up -d` nella cartella che contiene il tuo `docker-compose.yml`. La cartella `./data` viene conservata.
  - Su un NAS Synology usa **Container Manager → Progetto → Azione → Compila**, oppure lascia che l'Utilità di pianificazione di DSM aggiorni in automatico. Consulta la [guida Synology](https://github.com/EnricoFlammini/Dashboard_EERO/blob/main/deploy/synology/README.md).
  - Il pulsante **Aggiorna Container Ora (1 clic)** compare solo se Watchtower è configurato (`WATCHTOWER_URL` e `WATCHTOWER_TOKEN`). In tutti gli altri casi, anche con il socket Docker montato, usa il comando qui sopra.
* **Quali dati sui dispositivi provengono direttamente dall'infrastruttura eero?**
  - La dashboard interroga l'infrastruttura eero leggendo: lo stato di connessione (Online/Offline), l'indirizzo IP locale, il MAC Address, il nodo mesh a cui sono associati (Gateway o Beacon), la banda radio Wi-Fi (**2.4 GHz, 5 GHz, 6 GHz o Cablato (Ethernet)**), il canale wireless (**CH**), il livello del segnale in **dBm** e la velocità di link fisico negoziata (**PHY Link Rate**).
* **Hardening di Sicurezza & Protezione Dati:**
  - **CORS & Protezione CSRF:** Accesso cross-origin disattivato di default (configurabile con `CORS_ORIGINS`) e blocco delle richieste cross-site mutanti con intestazioni `Sec-Fetch-Site`.
  - **Sanitizzazione Password Wi-Fi:** Le credenziali Wi-Fi sono rimosse ricorsivamente prima dell'esposizione nella cache pubblica `/api/network/overview`.
  - **Documentazione Interattiva FastAPI Disattivata di Default:** `/docs`, `/redoc` e `/openapi.json` sono montati solo con `API_DOCS=true` per proteggere gli endpoint operativi.
  - **Permessi Restrittivi 0600 su session.json:** Il token cloud eero viene creato e salvato con permessi `0600` (lettura/scrittura esclusiva del proprietario del file).
  - **Credenziali dei Servizi:** Password e token di DNS, MQTT e notifiche sono salvati non cifrati in `./data/metrics.db`. Proteggi la cartella `./data` e i suoi backup.
* **Come configurare l'integrazione con AdGuard Home?**
  - Nella scheda *Controlli & QR Ospiti*, inserisci l'URL della tua istanza (es. `http://192.168.4.100:8085` o semplicemente `192.168.4.100:8085`), il tuo username e la password. Clicca su **Test Connessione** per verificare il collegamento e poi su **Salva Impostazioni AdGuard**.
* **Cosa fare se la sessione scade?**
  - Se ricevi un errore di autorizzazione, clicca sul pulsante **Disconnetti** nella barra laterale o nella schermata di login e riesegui la procedura di ricezione del codice OTP a 6 cifre.
* **Come effettuare il backup delle configurazioni e metadati locali?**
  - Tutti i dati personalizzati (nomi personalizzati, categorie, note, impostazioni notifiche, storico segnale e AdGuard) sono contenuti nel file `./data/metrics.db`. Per fare un backup completo, è sufficiente copiare la cartella `./data` sul tuo computer o archivio cloud.
* **Perché il login email/SMS non mostra reti o fallisce con errore 401?**
  - Se il tuo account eero è stato collegato o migrato ad Amazon, l'accesso tradizionale via email/SMS viene disabilitato dai server eero. Utilizza la sezione **"Accedi con Amazon (OAuth2 / PKCE)"** nella modale di login per autenticarti tramite il flusso federato sicuro.
* **Come risolvere FQDN interni e domini locali con Custom & Split DNS?**
  - Se il container non riesce a risolvere host interni della tua LAN (es. `adguard.casa.lan`), puoi impostare le variabili d'ambiente `CUSTOM_DNS_SERVERS` (es. `192.168.4.13`) e `CUSTOM_DNS_DOMAINS` (es. `*.casa.lan=192.168.4.13`). Il resolver integrato eseguirà query UDP dirette con priorità IPv4-first, senza bisogno di modificare i file di sistema.
* **Come interviene l'auto-riparazione automatica SQLite se il database si danneggia?**
  - In caso di arresto brusco del server durante un checkpoint WAL, la suite attiva un motore di self-healing a 3 stadi (`repair_if_malformed`): tenta prima una reindicizzazione con `REINDEX`, poi ricrea la tabella compromessa, e se il file è corrotto esegue un salvataggio integrale delle impostazioni e ricrea un database pulito, conservando una copia `.corrupt.bak`.
* **Protezione da Rate Limiting:**
  - L'applicazione interroga il cloud eero a intervalli definiti dal poller (`POLL_INTERVAL`, 30 secondi nei file di installazione forniti) e risponde alle richieste dell'interfaccia dalla memoria RAM: aprire più browser non aggiunge chiamate a eero.
* **Non compaiono nodi eero né dispositivi, ma le altre app eero funzionano?**
  - Probabilmente il container non riesce a raggiungere il cloud eero tramite DNS. I file compose forniti non forzano più resolver pubblici (`1.1.1.1`, `8.8.8.8`, `9.9.9.9`), quindi il container usa il DNS dell'host / della LAN. Se il tuo compose ha ancora un blocco `dns:` e la tua rete blocca o reindirizza il DNS in uscita (Pi-hole, AdGuard Home, regole firewall), rimuovilo ed esegui `docker compose up -d`. Reinserisci `dns:` solo se il DNS della LAN non risolve il cloud eero.
* **Quanto dura l'accesso alla dashboard?**
  - Si tratta dell'account locale della dashboard, non della sessione eero. L'accesso si rinnova da solo mentre usi la dashboard. “Mai” disattiva solo l'uscita per inattività. Il login va comunque rifatto dopo 7 giorni senza aprire la dashboard (1 giorno senza “Resta connesso”) e in ogni caso ogni 90 giorni. Un amministratore può scegliere 30, 90 o 365 giorni al posto di 7 in **Impostazioni > Controlli & Ospiti**.
