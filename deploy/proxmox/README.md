# Proxmox VE LXC

> Install and update confirmed by users on Proxmox VE 9.2, in Debian 12 and Debian 13 containers ([issue #119](https://github.com/EnricoFlammini/Dashboard_EERO/issues/119)). The scripts are not part of `community-scripts/ProxmoxVE` yet.

Ready-to-use scripts compatible with the [`community-scripts/ProxmoxVE`](https://github.com/community-scripts/ProxmoxVE) layout for deploying **eero Custom Dashboard & Management Suite** inside a lightweight unprivileged Debian 12 or 13 LXC container without Docker (typical RAM usage: ~60-90 MB).

## Files

- [`ct/eero-dashboard.sh`](ct/eero-dashboard.sh) — Proxmox host creation & `update_script()` entry point (`1 vCPU`, `512 MB RAM`, `4 GB disk`, `Debian 12`, unprivileged).
- [`install/eero-dashboard-install.sh`](install/eero-dashboard-install.sh) — In-container provisioning script creating the `eero` system user, `/opt/eero-dashboard/.venv`, `/var/lib/eero-dashboard`, `/etc/eero-dashboard/eero-dashboard.env`, and `eero-dashboard.service`.

## Manual LXC Installation

1. Create a standard unprivileged **Debian 12** or **13** LXC container in Proxmox (`1 vCPU`, `512 MB RAM`, `4 GB` root disk, DHCP or static IP).
2. Inside the LXC console, install `curl` (new Debian containers may not have it), then run the installer:

   ```bash
   apt-get update && apt-get install -y curl
   bash -c "$(curl -fsSL https://raw.githubusercontent.com/EnricoFlammini/Dashboard_EERO/main/deploy/proxmox/install/eero-dashboard-install.sh)"
   ```

   The installer asks for the dashboard port and proposes `8085` (or the first free port after it). To skip the question, set it up front: `PORT=8090 bash -c "$(curl -fsSL …)"`.

3. Open `http://<LXC-IP>:<port>` (default `8085`) and finish the setup wizard.

## Updating an Existing LXC

Re-run the installer (it preserves `/var/lib/eero-dashboard` and `/etc/eero-dashboard/eero-dashboard.env`) or use the `update_script()` function inside `ct/eero-dashboard.sh`:

```bash
cd /opt/eero-dashboard && sudo ./deploy/linux/install.sh --update
```

## Contributing to `community-scripts/ProxmoxVE`

`ct/eero-dashboard.sh` and `install/eero-dashboard-install.sh` follow the standard `community-scripts/ProxmoxVE` directory structure (`ct/` and `install/`) so they can be submitted directly as a Pull Request to that repository.
