# eero Custom Dashboard & Mesh Management Suite 🚀

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-Enrico%20Flammini-ffdd00?style=flat&logo=buy-me-a-coffee&logoColor=black)](https://buymeacoffee.com/EnricoFlammini)
[![Docker Image](https://img.shields.io/docker/v/enricoflammini/eero-dashboard?label=Docker%20Hub&logo=docker)](https://hub.docker.com/r/enricoflammini/eero-dashboard)
[![Multi-Arch](https://img.shields.io/badge/arch-amd64%20%7C%20arm64-blue?logo=docker)](#)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com)
[![i18n](https://img.shields.io/badge/i18n-9%20Languages%20(IT%2C%20EN%2C%20FR%2C%20ES%2C%20DE%2C%20NL%2C%20PT%2C%20PL%2C%20EL)-purple.svg)](#)
[![AI-Assisted](https://img.shields.io/badge/AI--Assisted-Open%20Source-8A2BE2.svg)](#-acknowledgements--ai-assistance)

> **Language / Lingua:** [🇬🇧 English](#english) | [🇮🇹 Italiano](#italiano)

<p align="center">
  <img src="docs/screenshots/dashboard_overview.png" alt="eero Dashboard Overview" width="100%" style="border-radius: 12px; box-shadow: 0 10px 30px rgba(0,0,0,0.5);" />
</p>

---

---

<a name="english"></a>
# 🇬🇧 English

Self-hosted, containerized web dashboard and management suite for **Amazon eero** mesh Wi-Fi networks.

**Highlights:** live mesh topology and per-device traffic · pause devices and profiles · guest Wi-Fi with QR code · DHCP reservations and port forwarding · speed-test history · alerts · AdGuard Home / Pi-hole sync · 9 languages · Docker, NAS, Linux, or a native Mac app (preview).

## 🚀 Run it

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

Open **http://localhost:8085** and sign in with your eero account (email or phone, then the 6-digit code), or try **Demo Mode** first.

**Other ways:** [Docker Compose · Synology · Unraid · Proxmox · Linux · **Mac app**](docs/install.md)

## 🧭 Use it

**Dashboard** (network health, eero units) · **Devices** (rename, pause, reserve IP, port forward) · **Profiles** (pause a family profile) · **Guests** (Wi-Fi QR code, auto-off) · **Speed test & analytics** · **Settings** (alerts, automations, users, backup, language).

## 📚 Read more

| | |
|---|---|
| 🚀 [Install & sign in](docs/install.md) | every way to run it |
| 🍎 [Native Mac app](docs/desktop-macos.md) | menu-bar status light, own window |
| 🌟 [Features](docs/reference.md#features) · ⚙️ [Configuration](docs/reference.md#environment-variables) · 💾 [Backup](docs/reference.md#data-backup) | |
| 🔔 [REST API & webhooks](docs/reference.md#api-webhooks) · 🛡️ [AdGuard / Pi-hole](docs/reference.md#dns-integration) | |
| 🧑‍💻 [Run from source](docs/reference.md#local-development) | contributing |
| 📸 [Screenshots](docs/screenshots.md) · 🤖 [Credits & community](docs/credits.md) | |

---

<a name="italiano"></a>
# 🇮🇹 Italiano

Dashboard web e suite di gestione containerizzata per reti mesh Wi-Fi **Amazon eero**.

**In breve:** topologia mesh e traffico per dispositivo · pausa di dispositivi e profili · Wi-Fi ospiti con QR · prenotazioni DHCP e port forwarding · storico speed test · avvisi · sincronizzazione AdGuard Home / Pi-hole · 9 lingue · Docker, NAS, Linux o app nativa per Mac (anteprima).

## 🚀 Avvio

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

Apri **http://localhost:8085** ed entra con il tuo account eero (email o telefono, poi il codice a 6 cifre), oppure prova prima la **Modalità Demo**.

**Altri modi:** [Docker Compose · Synology · Unraid · Proxmox · Linux · **app Mac**](docs/install.md#italiano)

## 🧭 Uso

**Dashboard** (salute della rete, unità eero) · **Dispositivi** (rinomina, pausa, IP riservato, port forward) · **Profili** · **Ospiti** (QR Wi-Fi, spegnimento automatico) · **Speed test e analisi** · **Impostazioni** (avvisi, automazioni, utenti, backup, lingua).

## 📚 Approfondimenti

[Installazione e accesso](docs/install.md#italiano) · [App per Mac](docs/desktop-macos.md) · [Funzionalità, configurazione, API, webhook, DNS, sviluppo](docs/reference.md#riferimento-italiano) · [Screenshot](docs/screenshots.md#italiano) · [Riconoscimenti](docs/credits.md#italiano)

---

## 📄 Licenza / License

Distribuito sotto licenza **MIT**. Consulta il file [LICENSE](LICENSE) per i dettagli completi.  
Copyright (c) 2026 Enrico Flammini.
