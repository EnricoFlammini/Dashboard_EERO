# Home Assistant app (Issue #123, in testing)

Runs the dashboard inside Home Assistant, in the sidebar. It needs Home Assistant OS: the Container (Docker) version has
no apps. There is no public repository to add yet, so for now it is installed as a local app.

1. From a checkout: `deploy/home-assistant/build-local.sh`. It creates `dist/eero_dashboard`.
2. In Home Assistant install the **Samba share** app, set a password in its configuration and start it.
3. Copy the `eero_dashboard` folder into the `local_apps` share.
4. In **Settings > Apps > Install app**, open the menu and choose **Check for updates**. Install **eero Dashboard** from
   **Local apps**. Home Assistant builds the image on the device, so the first time takes a few minutes.

After a change: copy the folder again, then **Rebuild** on the app's page.

Only Home Assistant's Ingress can reach the app (`EERO_INGRESS_ONLY=true`): no port is opened on the network.
