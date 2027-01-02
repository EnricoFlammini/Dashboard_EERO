# Windows app: spec and parity with the Mac app

What the Windows app should do so that it matches the Mac app, and where it stands. User guides:
[Windows](../../docs/desktop-windows.md), [Mac](../../docs/desktop-macos.md). Shared rules: [`AGENTS.md`](../../AGENTS.md).
Update this table when either app gains a feature.

**CI** = checked by `desktop.yml` on a GitHub Windows machine. **By hand** = still needs a look on a real PC.

## Names

The app is called **eero Dashboard** wherever people read it (Start menu, window title, tray, About, installer): the
owner's decision in discussion #223. Everything technical is spelled **`eeroDashboard`**, with a lowercase `e`, on both
systems: `eeroDashboard.exe`, `eeroDashboard-Setup-<version>.exe`, the install folder, the `dist\eeroDashboard` build
folder, the artifact `eeroDashboard-Windows`, and the Windows identifiers `eeroDashboardDesktop` (mutex, events, the
*Launch at Login* entry). Windows compares those identifiers with their case: change them everywhere or nowhere.
The backend keeps its own name, `eero-dashboard-backend`.

## Status

| Feature | Mac | Windows |
|---|---|---|
| Self-contained app, no Python or checkout | ✅ `.dmg` (Apple Silicon; Intel best effort) | ✅ installer, x64 (CI) |
| Signed | ❌ Open Anyway | ❌ SmartScreen |
| Build it yourself, optionally signed with your own certificate | ✅ `dev.sh dmg` / `install` | ✅ `build.ps1` (CI) |
| Status icon: four states, colour and shape, light and dark | ✅ | ✅ |
| Status in words, with reasons | ✅ | ✅ |
| Opens quietly when signed in, shows the window when needed | ✅ | ✅ |
| Closing the window keeps the app running | ✅ | ✅ (CI) |
| Restart Backend; automatic restarts after 1, 5 and 15 s | ✅ | ✅ |
| Launch at Login | ✅ | ✅ |
| English and Italian; passes the system language to the dashboard | ✅ | ✅ |
| Alert when the port had to change | ✅ | ✅ |
| One copy at a time, the newest stays | ✅ | ✅ (CI) |
| Quick status check after sleep: every 5 s for 45 s | ✅ | ✅ by hand |
| Window sized to the screen; size and position remembered | ✅ | ✅ by hand, also at 150% scaling and with two screens |
| Zoom (remembered) and reload keys | ✅ | ✅ `Ctrl +`, `Ctrl -`, `Ctrl 0`, `Ctrl R`; the keys by hand |
| About shows the version, copyright, MIT licence and the non-affiliation and trademark notice | ✅ | ✅ |
| Backup download, replacing an existing file | ✅ | by hand |
| Icon Style (three looks) | ✅ | ❌ optional: needs new tray images from `desktop/assets` |
| Show in Dock | ✅ | not needed: the tray icon is always there |
| Check for Updates in the menu | ✅ | ✅ |
| Notify on Status Changes (menu switch, off by default). Same rules in both apps (`StatusNotifier`): two readings in a row, never at launch, worse-only, "back to normal" only after a delivered problem notice, a problem right after wake-up is held back, a backend that keeps stopping is announced | ✅ macOS notification (asks permission) | ✅ tray notification; by hand |
| Update card: no Docker rows, a "Download the new version from GitHub" link (web UI, `is_desktop_runtime()`) | ✅ | ✅ |
| Build number: a release build shows the image `BUILD_NUMBER`, a test build the commit count and says so | ✅ | not shown anywhere yet; the installer carries the version only |
| Opens in the browser if the web view is missing | not needed | ✅ |

## One copy at a time

All copies share one data folder and one port, so only one may run per user. When a second one opens, the higher version
stays, then the higher build, then the one opened last. The other quits normally, so its backend stops first.

On Windows (`eero_shell/instance.py` for the decision, `claim_single_instance` in `eero_shell/system.py`):

1. The running copy writes `instance.json` in the data folder: process id, program path, version, build, start time.
2. A second launch reads it. If it is the *same* program, or the running copy ranks higher, the running window is shown
   and the second launch exits. That is the usual Windows behaviour.
3. Otherwise it sets the event `Local\eeroDashboardDesktop.Quit`, on which the running copy quits. It first checks that
   the process id still belongs to the recorded program.
4. It waits up to 20 seconds (the backend gets 15), then ends the old copy by force and waits for the port.
5. If the file is missing or the running copy is too old to know the event, the running window is shown.

The installer asks to close a running app before it replaces files (`AppMutex`). `--self-test` is exempt.
