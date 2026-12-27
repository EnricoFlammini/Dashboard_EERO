# eero Dashboard

Open **eero Dashboard** from the sidebar and sign in with your eero account (email or phone, then the 6-digit code).

## Options

- **mqtt**: publishes your eero network to Home Assistant as devices and sensors. It needs the Mosquitto app and the MQTT
  integration. Off by default. MQTT settings saved in the dashboard itself win over this option.

## Good to know

- Home Assistant already checks who opens the page. The dashboard's own administrator is a second, separate account.
- Your data is in the app's private folder and is part of Home Assistant backups. The backup also holds your eero session: keep it private.
- Unofficial project, not affiliated with or endorsed by Amazon eero.
