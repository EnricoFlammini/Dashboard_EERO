# Unraid Community Applications

This directory contains the official Unraid Community Applications (CA) template for **eero Custom Dashboard & Management Suite** (Issue #120).

## Install from Community Applications

1. Open the **Apps** tab in the Unraid WebUI.
2. Search for `eero-dashboard`.
3. Click **Install**, verify your timezone (`TZ`) and WebUI port (default `8085`), and click **Apply**.
4. Open `http://<UNRAID-IP>:8085` to complete the initial setup wizard.

Persistent data (SQLite database, session, logs) is stored at `/mnt/user/appdata/eero-dashboard`.

## Manual Template Install (before CA listing)

1. Copy [`eero-dashboard.xml`](eero-dashboard.xml) into `/boot/config/plugins/dockerMan/templates-user/`.
2. Open **Docker -> Add Container** and select **eero-dashboard** from the *Template* dropdown.
3. Click **Apply**.

## Updating

Use **Docker -> Check for Updates -> Apply Update** inside the Unraid WebUI. Your `/mnt/user/appdata/eero-dashboard` folder is preserved across updates.
