# Native Windows app (tray icon) 🪟

A small app that runs the dashboard on your Windows PC, with no Docker. It starts the same backend locally, shows the
web UI in its own window, and puts a status icon in the notification area, next to the clock.

> **Status: preview (v1.8.4, Issue #126).** The installer is not signed yet, so Windows SmartScreen warns the first
> time: choose **More info**, then **Run anyway**. The Mac app works the same way: see [desktop-macos.md](desktop-macos.md).

## Install

You need 64-bit Windows 10 or 11. Run `eeroDashboard-Setup-<version>.exe`: it installs for your user only and needs no
administrator password.

The first time, the window opens so you can log in with your eero account, exactly as in the web version. After that the
app starts quietly, with only the tray icon. The window opens by itself when you have to log in again or when the
dashboard cannot start.

The window uses Microsoft Edge WebView2, which Windows 11 and up-to-date Windows 10 already have. Without it, the
dashboard opens in your browser instead.

## The tray icon

| Badge | Meaning | When |
|---|---|---|
| 🟢 circle | Connected | everything works |
| 🟡 triangle | Connected, with issues | not signed in to eero, some eero nodes offline, network health below 80, eero cloud unreachable or data out of date, or the dashboard is repairing its database |
| 🔴 square | Not connected | the dashboard backend is down, or the internet is offline |
| ⚪ ring | Unknown | still starting, or waiting for the first network data |

Windows may hide new icons under the **^** arrow: drag the icon next to the clock to keep it visible.
Click the icon to open the dashboard. Right-click it for the menu:

- **Status**: the first lines say how the network is doing, with the reason for any yellow or red.
- **Open Dashboard**: shows the window.
- **Restart Backend**: use this if the icon stays red. If the backend stops on its own, the app restarts it up to three times (after 1, 5 and 15 seconds).
- **Check for Updates**: opens the Updates page of the dashboard.
- **Launch at Login**: starts the app when you sign in to Windows.
- **Notify on Status Changes**: off until you turn it on. Windows then shows a notification next to the tray icon when the connection gets worse (yellow or red) and when it is back to normal. The rules are the same as in the Mac app: a level must be seen in two checks in a row, opening the app never notifies, "back to normal" is only sent after a problem notice, and a problem right after the PC wakes from sleep is held back for a moment. If you see nothing, check *Focus assist* / *Do not disturb*. Nothing leaves your PC.
- **About**: version and build, copyright, the MIT licence, the project link, and a notice that the app is independent and not affiliated with Amazon or eero.
- **Quit**: stops the app and its backend. Closing the window only hides it.

The menu speaks **English and Italian** and follows the Windows display language; any other language shows English. The
dashboard itself starts in your Windows language when it is one of its nine.

## The window

- It opens sized to your screen and remembers the size and position you set.
- **Zoom:** `Ctrl +` zoom in, `Ctrl -` zoom out, `Ctrl 0` actual size. The zoom level is remembered. `Ctrl R` reloads the page.

## One copy at a time

Only one copy of the app runs. Opening it again shows the window. If you open a copy from another folder, the newest version
stays and the other quits by itself.

## Where your data lives

In `%APPDATA%\eero-dashboard`. Uninstalling the app keeps this folder: delete it yourself to remove your data.

The dashboard only answers on your own PC (`127.0.0.1`), and only to the app. To open it from a phone or another
computer, use one of the [other ways to run it](install.md).

## Build it yourself, and sign it with your own certificate

You can build the app and the installer on your own PC with one script. You need Windows 10 or 11, Python 3.12 (the
`py` launcher), [Inno Setup 6](https://jrsoftware.org/isdl.php) and, only for signing, the Windows SDK (`signtool.exe`).

```powershell
git clone https://github.com/EnricoFlammini/Dashboard_EERO.git; cd Dashboard_EERO
.\desktop\windows\build.ps1
```

It sets up Python, builds the app, lets the app check itself, and builds `dist\eeroDashboard-Setup-<version>.exe`.
An app you built yourself has no download warning (SmartScreen), because Windows only warns about downloaded files.

**Signing.** To sign with a code-signing certificate you own, give its thumbprint (from your certificate store) or a
`.pfx` file:

```powershell
.\desktop\windows\build.ps1 -CertificateThumbprint 0123456789ABCDEF0123456789ABCDEF01234567
.\desktop\windows\build.ps1 -PfxPath C:\keys\mycert.pfx -PfxPassword (Read-Host -AsSecureString 'Password')
```

It signs every program of the app (`.exe`, `.dll`, `.pyd`) and then the installer, with a time stamp. The password is
never printed or saved.

> **Smart App Control** only accepts certificates from trusted providers (a certificate authority that Microsoft
> trusts). A **self-signed certificate is not enough** on those PCs, and an unsigned app, even one you built yourself,
> does not start there. Without a trusted certificate, Smart App Control has to be off to run the app.

## For contributors

What matches the Mac app, and what is still missing: [`desktop/windows/SPEC.md`](../desktop/windows/SPEC.md).

The app is a thin shell in Python (`pywebview` and `pystray`): window, tray icon, autostart and backend lifecycle. All
features stay in the backend and the web UI. The contract between the shell and the backend is in [`AGENTS.md`](../AGENTS.md).

From a checkout, on Windows with Python 3.12:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\pip install -r requirements.txt -r desktop\windows\requirements.txt

# Run from source, with throwaway demo data
$env:DATA_DIR = "$env:TEMP\eero-dashboard-dev"; $env:DEMO_MODE = "true"
.venv\Scripts\python desktop\windows\app.py

# Build dist\eeroDashboard, then the installer (needs Inno Setup 6)
.venv\Scripts\pyinstaller --noconfirm desktop\windows\eero-dashboard.spec
& "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe" /DAppVersion=1.8.4 desktop\windows\installer.iss
```

`desktop.yml` does the same on GitHub for every desktop change: it builds the app, runs it with `--self-test` (backend,
page in WebView2, tray icon, zoom), opens several copies to check that one stays, and installs and uninstalls the installer.
