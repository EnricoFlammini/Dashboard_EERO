# Install & sign in

Every way to run the dashboard (Docker, Compose, Synology, Unraid, Proxmox, Linux, macOS app, Windows app) and how to log in.

[← README](../README.md)

---

## 🚀 Quick Start

> **📦 Beyond Docker (v1.8.x):** Native **Linux** (`systemd` / `.deb` / `.rpm`), **Proxmox VE LXC**, **Unraid**, and **Synology DSM 7.2+** packages are included in **`v1.8.2`** (see Options C–F below). Proxmox, Unraid and Synology are in **beta**: reports are welcome on issues [#119](https://github.com/EnricoFlammini/Dashboard_EERO/issues/119), [#120](https://github.com/EnricoFlammini/Dashboard_EERO/issues/120) and [#121](https://github.com/EnricoFlammini/Dashboard_EERO/issues/121). The **macOS** and **Windows** desktop apps (`v1.8.4`) are in **preview** (Options G and H). **Home Assistant Add-on & PyPI (`pipx`)** (`v1.8.3`) are planned in the [milestones](https://github.com/EnricoFlammini/Dashboard_EERO/milestones).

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

### Option C: Synology NAS (Container Manager DSM 7.2+, Beta)

A ready-to-paste Compose template and setup guide tailored for Synology DSM 7.2+ Container Manager (no git clone required, Hyper Backup friendly, `EERO_RUNTIME=synology`, optional isolated Watchtower HTTP API sidecar):  
👉 Follow the [Synology Deployment Guide](../deploy/synology/README.md) and use [`deploy/synology/docker-compose.yml`](../deploy/synology/docker-compose.yml).

### Option D: Unraid (Beta)

Unraid template pre-configured with WebUI port `8085`, persistent `/mnt/user/appdata/eero-dashboard` path, and `EERO_RUNTIME=unraid`. Install it by hand until it is listed in Community Applications:  
👉 See [`unraid/README.md`](../unraid/README.md) and [`unraid/eero-dashboard.xml`](../unraid/eero-dashboard.xml).

### Option E: Proxmox VE LXC (Beta)

Run inside a lightweight unprivileged Debian 12 LXC container without Docker (~60–90 MB RAM):  
👉 Follow [`deploy/proxmox/README.md`](../deploy/proxmox/README.md) (`ct/eero-dashboard.sh` and `install/eero-dashboard-install.sh`).

### Option F: Native Linux (`systemd`, Raspberry Pi OS, `.deb`, `.rpm`)

One-liner installer for Debian/Ubuntu/Raspberry Pi OS/Fedora/RHEL/Rocky/Alma with hardened `systemd` unit, plus `.deb` and `.rpm` build scripts:  
👉 Follow [`deploy/linux/README.md`](../deploy/linux/README.md) (`install.sh`, `build-deb.sh`, `build-rpm.sh`).

> [!TIP]
> **🔄 Container Update & Browser Cache Notice:**
> When updating your container to a newer image version, static assets include cache-busting version strings (`?v=...`). If your browser has cached older JavaScript or CSS files, perform a hard reload (`Ctrl + F5` on Windows/Linux or `Cmd + Shift + R` on macOS) or clear your browser cache to ensure all new interface features load properly.

### Option G: Native macOS app (menu bar, preview)

Run the dashboard on your Mac with no Docker: a small menu-bar app with a status icon (green / yellow / red, three icon styles to choose from), its own window that fits your screen, zoom, *Launch at Login*, and an English / Italian interface that follows your Mac. Once you are signed in it starts quietly in the menu bar, with no window. Preview build, unsigned: download the `.dmg` that GitHub builds (Apple Silicon, or Intel as best effort), or build it yourself. **Full guide:** [docs/desktop-macos.md](desktop-macos.md).

### Option H: Native Windows app (tray icon, preview)

Run the dashboard on Windows 10 or 11 with no Docker: an installer that needs no administrator password, a status icon next to the clock, its own window and *Launch at Login*. Preview build, unsigned. **Full guide:** [docs/desktop-windows.md](desktop-windows.md).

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
