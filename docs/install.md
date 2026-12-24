# Install & sign in

Every way to run the dashboard (Docker, Compose, Synology, Unraid, Proxmox, Linux, macOS app) and how to log in.

> **Lingua:** [🇬🇧 English](#english) | [🇮🇹 Italiano](#italiano)  ·  [← README](../README.md)

---

<a name="english"></a>
# 🇬🇧 Install & sign in

## 🚀 Quick Start

> **📦 Beyond Docker (v1.8.x):** Native **Linux** (`systemd` / `.deb` / `.rpm`), **Proxmox VE LXC**, **Unraid CA**, and **Synology DSM 7.2+** packages are included in **`v1.8.2`** (see Options C–F below). **Home Assistant Add-on & PyPI (`pipx`)** (`v1.8.3`) and **Windows** (`.exe`) & **macOS** (`.dmg`) Desktop apps (`v1.8.4`) are scheduled on the [Roadmap](../ROADMAP.md).

### Option A: 1-Line `docker run` (Recommended)

Run instantly from **Docker Hub** without needing to clone or compile locally:

```bash
docker run -d \
  --name eero-dashboard \
  -p 8085:8000 \
  -v $(pwd)/data:/app/data \
  -e TZ=Europe/Rome \
  --restart unless-stopped \
  enricoflammini/eero-dashboard:latest
```

### Option B: Docker Compose

```bash
# 1. Clone repository
git clone https://github.com/EnricoFlammini/Dashboard_EERO.git
cd Dashboard_EERO

# 2. Start container
docker compose up -d
```

Access the dashboard in your browser:
👉 **`http://localhost:8085`** (or your server's IP, e.g. `http://192.168.1.100:8085`).

### Option C: Synology NAS (Container Manager DSM 7.2+)

A ready-to-paste Compose template and setup guide tailored for Synology DSM 7.2+ Container Manager (no git clone required, Hyper Backup friendly, `EERO_RUNTIME=synology`, optional isolated Watchtower HTTP API sidecar):  
👉 Follow the [Synology Deployment Guide](../deploy/synology/README.md) and use [`deploy/synology/docker-compose.yml`](../deploy/synology/docker-compose.yml).

### Option D: Unraid Community Applications

Official Unraid CA template (`<Container version="2">`) pre-configured with WebUI port `8085`, persistent `/mnt/user/appdata/eero-dashboard` path, and `EERO_RUNTIME=unraid`:  
👉 See [`unraid/README.md`](../unraid/README.md) and [`unraid/eero-dashboard.xml`](../unraid/eero-dashboard.xml).

### Option E: Proxmox VE LXC (Community Scripts Layout)

Run inside a lightweight unprivileged Debian 12 LXC container without Docker (~60–90 MB RAM):  
👉 Follow [`deploy/proxmox/README.md`](../deploy/proxmox/README.md) (`ct/eero-dashboard.sh` and `install/eero-dashboard-install.sh`).

### Option F: Native Linux (`systemd`, Raspberry Pi OS, `.deb`, `.rpm`)

One-liner installer for Debian/Ubuntu/Raspberry Pi OS/Fedora/RHEL/Rocky/Alma with hardened `systemd` unit, plus `.deb` and `.rpm` build scripts:  
👉 Follow [`deploy/linux/README.md`](../deploy/linux/README.md) (`install.sh`, `build-deb.sh`, `build-rpm.sh`).

> [!TIP]
> **🔄 Container Update & Browser Cache Notice:**
> When updating your container to a newer image version, static assets include cache-busting version strings (`?v=...`). If your browser has cached older JavaScript or CSS files, perform a hard reload (`Ctrl + F5` on Windows/Linux or `Cmd + Shift + R` on macOS) or clear your browser cache to ensure all new interface features load properly.

### Option G: Native macOS app (menu bar, preview)

Run the dashboard on your Mac with no Docker: a small menu-bar app with a status icon (green / yellow / red, three icon styles to choose from), its own window that fits your screen, zoom, *Launch at Login*, and an English / Italian interface that follows your Mac. Once you are signed in it starts quietly in the menu bar, with no window. Preview build, unsigned: build it with `desktop/macos/scripts/dev.sh install` and open `~/Applications/EeroDashboard.app`. **Full guide:** [docs/desktop-macos.md](desktop-macos.md).

---

## 🔑 Authentication & Login Methods

1. **Local Administrator & RBAC Setup (v1.6.0):**
   - On first launch, an interactive **Setup Wizard** prompts you to configure your administrator username and secure password (zero default credentials!).
   - Alternatively, supply `ADMIN_USER` and `ADMIN_PASSWORD` in your Docker environment variables for unattended / headless automated deployment.
   - Built-in multi-user Role-Based Access Control (`Admin`, `Operator`, `Viewer`) with granular permission matrices.
2. **2FA OTP Login with eero Cloud (Recommended):**
   - Open the web interface at `http://localhost:8085`.
   - Enter your email address or phone number associated with your eero account (e.g. `+1234567890` or `user@example.com`).
   - Click **"Send OTP Code"** and type the 6-digit verification code received via SMS/Email.
   - The session token is securely saved to `./data/session.json` (mode `0600`) and automatically restored across container restarts.
3. **Demo Mode:**
   - Click **"✨ Try Demo Mode"** on the login screen or set `DEMO_MODE=true` in `.env` to explore with simulated realistic mesh data.

---

<a name="italiano"></a>
# 🇮🇹 Installazione e accesso

## 🚀 Avvio Rapido

> **📦 Oltre Docker (v1.8.x):** I pacchetti e template per **Linux nativo** (`systemd` / `.deb` / `.rpm`), **Proxmox VE LXC**, **Unraid CA** e **Synology DSM 7.2+** sono inclusi nella **`v1.8.2`** (Opzioni C–F qui sotto). L'**Add-on Home Assistant & PyPI (`pipx`)** (`v1.8.3`) e le app Desktop **Windows** (`.exe`) e **macOS** (`.dmg`) (`v1.8.4`) restano pianificati nella [Roadmap](../ROADMAP.md).

### Opzione A: Comando Diretto `docker run` (Consigliato)

Esegui immediatamente l'immagine ufficiale da **Docker Hub** senza dover clonare o compilare il codice:

```bash
docker run -d \
  --name eero-dashboard \
  -p 8085:8000 \
  -v $(pwd)/data:/app/data \
  -e TZ=Europe/Rome \
  --restart unless-stopped \
  enricoflammini/eero-dashboard:latest
```

### Opzione B: Docker Compose

```bash
# 1. Clona il repository
git clone https://github.com/EnricoFlammini/Dashboard_EERO.git
cd Dashboard_EERO

# 2. Avvia il container
docker compose up -d
```

Accedi alla dashboard dal browser:
👉 **`http://localhost:8085`** (o l'IP del tuo server Linux/NAS, es. `http://192.168.1.100:8085`).

### Opzione C: NAS Synology (Container Manager DSM 7.2+)

Template Docker Compose preconfigurato e guida passo-passo per Synology DSM 7.2+ Container Manager (nessuna clonazione Git necessaria, compatibile con Hyper Backup, `EERO_RUNTIME=synology` e sidecar opzionale Watchtower HTTP API):  
👉 Consulta la [Guida di Installazione Synology](../deploy/synology/README.md) e il template [`deploy/synology/docker-compose.yml`](../deploy/synology/docker-compose.yml).

### Opzione D: Unraid Community Applications

Template ufficiale Unraid CA (`<Container version="2">`) preconfigurato con porta WebUI `8085`, percorso dati `/mnt/user/appdata/eero-dashboard` e `EERO_RUNTIME=unraid`:  
👉 Consulta [`unraid/README.md`](../unraid/README.md) e [`unraid/eero-dashboard.xml`](../unraid/eero-dashboard.xml).

### Opzione E: Proxmox VE LXC (Schema Community Scripts)

Esecuzione in un container LXC Debian 12 unprivileged senza Docker (~60–90 MB RAM):  
👉 Consulta [`deploy/proxmox/README.md`](../deploy/proxmox/README.md) (`ct/eero-dashboard.sh` e `install/eero-dashboard-install.sh`).

### Opzione F: Linux Nativo (`systemd`, Raspberry Pi OS, `.deb`, `.rpm`)

Installer one-liner per Debian/Ubuntu/Raspberry Pi OS/Fedora/RHEL/Rocky/Alma con unit `systemd` hardened e script di build `.deb` / `.rpm`:  
👉 Consulta [`deploy/linux/README.md`](../deploy/linux/README.md) (`install.sh`, `build-deb.sh`, `build-rpm.sh`).

> [!TIP]
> **🔄 Nota sull'Aggiornamento del Container & Cache Browser:**
> Quando aggiorni il container a una nuova versione dell'immagine, i file statici includono automaticamente query string di versione (`?v=...`) per il cache-busting. Tuttavia, se il tuo browser mantiene file JavaScript o CSS memorizzati nella cache locale precedente, esegui un ricaricamento forzato (`Ctrl + F5` su Windows/Linux o `Cmd + Shift + R` su macOS) oppure svuota la cache del browser per assicurarti che tutte le nuove funzionalità grafiche vengano caricate correttamente.

### Opzione G: App nativa macOS (barra dei menu, anteprima)

Esegui la dashboard sul tuo Mac senza Docker: una piccola app nella barra dei menu con icona di stato (verde / gialla / rossa), finestra propria che si adatta allo schermo, zoom, *Avvio al login*, tre stili di icona a scelta e interfaccia in inglese / italiano che segue la lingua del Mac. Dopo l'accesso parte in silenzio nella barra dei menu, senza finestra. Versione di anteprima, non firmata: compilala con `desktop/macos/scripts/dev.sh install` e apri `~/Applications/EeroDashboard.app`. **Guida completa (in inglese):** [docs/desktop-macos.md](desktop-macos.md).

---

## 🔑 Modalità di Accesso & Autenticazione
 
1. **Configurazione Amministratore Locale & Ruoli RBAC (v1.6.0):**
   - Al primo accesso, un **Setup Wizard** interattivo guida l'utente nella configurazione sicura dell'account amministratore (zero credenziali preimpostate di default!).
   - In alternativa, è possibile impostare `ADMIN_USER` e `ADMIN_PASSWORD` come variabili d'ambiente Docker per deployment automatizzati o headless.
   - Gestione multi-utente con ruoli differenziati (`Admin`, `Operator`, `Viewer`) e permessi granulari.
2. **Accesso Guidato 2FA OTP Cloud eero (Consigliato):**
   - Apri la schermata iniziale all'indirizzo `http://localhost:8085`.
   - Inserisci l'email o il numero di telefono associato al tuo account eero (es. `+393401234567` o `mario.rossi@email.com`).
   - Clicca su **"Invia Codice OTP"** ed inserisci il codice a 6 cifre ricevuto via SMS o Email.
   - Il token verificato viene salvato in `./data/session.json` (permessi `0600`) e ripristinato automaticamente ad ogni riavvio del container.
3. **Modalità Demo:**
   - Clicca su **"✨ Prova Subito con la Modalità Demo"** nella schermata di login o imposta `DEMO_MODE=true` nel file `.env`.
