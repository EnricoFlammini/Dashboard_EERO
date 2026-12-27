# Unraid

Unraid template for **eero Custom Dashboard & Management Suite** (Issue #120).

> **Beta:** the template is not listed in Community Applications yet, so searching the **Apps** tab won't find it. Install it by hand as below, and please report how it went on [issue #120](https://github.com/EnricoFlammini/Dashboard_EERO/issues/120).

## Install

1. Copy [`eero-dashboard.xml`](eero-dashboard.xml) into `/boot/config/plugins/dockerMan/templates-user/`. From the Unraid terminal:

   ```bash
   curl -fsSL -o /boot/config/plugins/dockerMan/templates-user/eero-dashboard.xml https://raw.githubusercontent.com/EnricoFlammini/Dashboard_EERO/main/unraid/eero-dashboard.xml
   ```

2. Open **Docker -> Add Container** and select **eero-dashboard** from the *Template* dropdown.
3. Check your timezone (`TZ`) and WebUI port (default `8085`), then click **Apply**.
4. Open `http://<UNRAID-IP>:8085` to complete the initial setup wizard.

Persistent data (SQLite database, session, logs) is stored at `/mnt/user/appdata/eero-dashboard`.

## Updating

Use **Docker -> Check for Updates -> Apply Update** inside the Unraid WebUI. Your `/mnt/user/appdata/eero-dashboard` folder is preserved across updates.
