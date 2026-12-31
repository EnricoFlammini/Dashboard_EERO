# Native Linux Installation (`systemd`, Raspberry Pi, `.deb`, `.rpm`)

Run **eero Custom Dashboard & Management Suite** natively on Linux without Docker (Issue #122).

## One-Liner Installer (Debian, Ubuntu, Raspberry Pi OS, Fedora, RHEL, Rocky, Alma)

If `curl` is missing, install it first (Debian and Ubuntu: `sudo apt-get install -y curl`).

```bash
curl -fsSL https://raw.githubusercontent.com/EnricoFlammini/Dashboard_EERO/main/deploy/linux/install.sh | sudo bash
```

Optional flags:

- `--branch <name>` — Install a specific branch or tag (default: `main`)
- `--port <port>` — Listening port (default: `8085`). Without it, a first install asks for the port and proposes the first free one from `8085`; when nobody can answer (no terminal, or `EERO_NONINTERACTIVE=1`) it takes that free port. With `--update`, `--port` moves an existing installation to a new port.
- `--data-dir <path>` — Persistent SQLite & session directory (default: `/var/lib/eero-dashboard`)
- `--update` — Update an existing install while preserving `/var/lib/eero-dashboard` and `/etc/eero-dashboard/eero-dashboard.env`
- `--no-apprise` — Skip installing the optional `apprise` dependency for ultra-minimal setups

## Layout & Service Management

| Path | Purpose |
| --- | --- |
| `/opt/eero-dashboard` | Application source and isolated Python virtualenv (`.venv`) |
| `/var/lib/eero-dashboard` | Persistent SQLite database, session, and logs (`DATA_DIR`) |
| `/etc/eero-dashboard/eero-dashboard.env` | Environment configuration (`PORT`, `TZ`, `MQTT_*`, `WIDGET_TOKEN`, ...) |
| `/etc/systemd/system/eero-dashboard.service` | Hardened `systemd` unit running as unprivileged user `eero` |

Common commands:

```bash
sudo systemctl status eero-dashboard
sudo journalctl -u eero-dashboard -f
sudo /opt/eero-dashboard/deploy/linux/install.sh --update
sudo /opt/eero-dashboard/deploy/linux/uninstall.sh          # keeps data/config
sudo /opt/eero-dashboard/deploy/linux/uninstall.sh --purge  # deletes data/config
```

## Changing the Port

If another service or container already uses the port, move the dashboard with:

```bash
sudo /opt/eero-dashboard/deploy/linux/install.sh --update --port 8090
```

For the `.deb` / `.rpm` packages, which always start on `8085`, edit the port and restart:

```bash
sudo sed -i 's/^PORT=.*/PORT=8090/' /etc/eero-dashboard/eero-dashboard.env
sudo systemctl restart eero-dashboard
```

## Building Native Packages

- **Debian / Ubuntu / Raspberry Pi OS (`.deb`):**
  ```bash
  ./deploy/linux/build-deb.sh
  sudo apt install ./dist/eero-dashboard_*.deb
  ```
- **Fedora / RHEL / Rocky / AlmaLinux (`.rpm`):**
  ```bash
  ./deploy/linux/build-rpm.sh
  sudo dnf install ./dist/eero-dashboard-*.noarch.rpm
  ```
