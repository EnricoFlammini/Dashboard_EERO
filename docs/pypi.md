# eero Dashboard

A self-hosted dashboard for eero mesh networks: connected devices, signal history, speed tests, Internet outages, notifications, DNS sync and Home Assistant through MQTT. Nine languages.

Unofficial project, not affiliated with or endorsed by eero or Amazon. It needs an eero account and the eero cloud.

## Install

You need Python 3.11 or later and [pipx](https://pipx.pypa.io).

```bash
pipx install eero-dashboard
eero-dashboard
```

Then open <http://localhost:8085>.

| Option | Meaning |
| :--- | :--- |
| `--host 0.0.0.0` | Open the dashboard from other devices at home. Create a local user first, under **Settings > Users**. |
| `--port 9000` | Use another port (default `8085`). |
| `--data-dir FOLDER` | Choose where the database and the eero session are saved. |

The other settings are environment variables, the same as in the Docker version.

Without `--data-dir`, data is saved in `~/.local/share/eero-dashboard` (Linux), `~/Library/Application Support/eero-dashboard` (macOS) or `%APPDATA%\eero-dashboard` (Windows).

## Update

```bash
pipx upgrade eero-dashboard
```

To run it all the time, use the [Docker, Linux service, NAS or Proxmox versions](https://github.com/EnricoFlammini/Dashboard_EERO).
