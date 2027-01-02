# Native macOS app (menu bar) 🍎

A small native app that runs the dashboard on your Mac, with no Docker. It starts the same backend locally,
shows the web UI in its own window, and puts a status icon in the menu bar.

> **Status: preview (v1.8.4, Issue #127).** Builds are unsigned. CI builds a self-contained `.dmg` for
> Apple Silicon and, as best effort, for Intel (see below); they are not published as a release yet. The Windows app works the same way: see [desktop-windows.md](desktop-windows.md).

![The dashboard as shown in the app window (demo data; captured in a browser at the app's default window size)](screenshots/macos-window.png)

## Where this stands

| Checked | Result |
|---|---|
| Automatic tests (backend 322, Mac shell 88) | pass |
| CI builds for Apple Silicon and Intel, and the backend contract smoke test | pass on the latest commit |
| Built and installed by hand on an Apple Silicon Mac (Mac mini), real data, two displays, scaling | works; the window opens on the main display (the one with the Dock and the menu bar) |
| Downloading the `.dmg` from GitHub in a browser, copying it to Applications and allowing it in *Privacy & Security* | works on an Apple Silicon Mac (Mac mini) |
| Notifications (Send test) and MQTT (connection test) | work on an Apple Silicon Mac (Mac mini) |
| Restoring a backup over existing data | works on an Apple Silicon Mac (Mac mini) |
| A real Intel Mac | not tried |
| Signing and notarization (Apple Developer ID), automatic updates | not done; waiting for the owner's decision |

## Option 1: the .dmg (no developer tools needed)

**In short:** download the `.zip`, unzip it, drag the app into *Applications*, then allow it once in *System Settings → Privacy & Security*.

1. On GitHub, open a run of the **Desktop** workflow (the *Actions* tab, or the run linked from the pull request). You need to be signed in to GitHub to download.
2. Scroll to **Artifacts** at the bottom of the run page and download the one for your Mac (*Apple menu → About This Mac*):

| Your Mac | Artifact |
|---|---|
| Apple Silicon (M1 or later) | `eeroDashboard-macOS-arm64` |
| Intel | `eeroDashboard-macOS-x86_64` (best effort, not yet tried on a real Intel Mac) |

3. Unzip it (your browser usually does this when you open it), open the `.dmg` and drag **eero Dashboard** to **Applications**. It needs no code or Python. If an older copy is there, choose **Replace** (quit the old one first).
4. Allow it once, as described next. This is normal for apps that are not signed yet.

The app is not signed with an Apple Developer ID yet, so macOS blocks it the first time. This is the one-time
**Open Anyway** step:

1. Open **eero Dashboard** from *Applications*. macOS says it cannot check the app for malicious software. Choose **Done** (not *Move to Trash*).
2. Open **System Settings → Privacy & Security** and scroll down to **Security**.
3. Next to *"eero Dashboard" was blocked to protect your Mac*, choose **Open Anyway**, then enter your Mac password or use Touch ID.
4. Choose **Open Anyway** once more in the dialog that follows. The app opens, and macOS remembers your choice.

On macOS 15 and later, Control-click → **Open** no longer works around this: use *Privacy & Security* as above. The
button only appears for about an hour after the blocked attempt, so if it is missing, try to open the app again first.

**About the Intel build:** it is built in CI on an Intel runner, but nobody has run it on a real Intel Mac yet, so it is
*not tried* and *best effort*. A failed or missing Intel job does not fail the run. If you have an Intel Mac, please try
it and tell us on the pull request whether it opens and shows the dashboard. The Intel build is also temporary: GitHub
ends its Intel Mac runners in August 2027. If a run has no Intel artifact, make the
`.dmg` on your own Mac: do step 1 below, then
`.venv/bin/pip install -r desktop/macos/requirements.txt && desktop/macos/scripts/dev.sh dmg` (it lands in `desktop/macos/build`).

The app's **build number** depends on the kind of build (shown in *About* and *Copy Diagnostics*):

- A **test build** (yours, or one from a pull request) shows the number of commits in the checkout and says *test build*, so every new change is a higher build. Set `DESKTOP_BUILD=<number>` to choose it yourself.
- A **release build** shows the same version and `BUILD_NUMBER` as the Docker image of that release. Make one with `DESKTOP_RELEASE=1 desktop/macos/scripts/dev.sh dmg`, or in CI with *Run workflow* on the **Desktop** workflow and **Release build** ticked.

Which copy stays open when two are started always follows the commit count, so a release never counts as older than a test build.

## Option 2: build it yourself (3 steps)

A build made on your own Mac is not downloaded, so macOS does not show the **Open Anyway** warning. You need a Mac with macOS 13 or later, the Xcode command line tools (`xcode-select --install`) and Python 3.12+.

```bash
# 1. One-time: get the code and install the backend's dependencies
git clone https://github.com/EnricoFlammini/Dashboard_EERO.git && cd Dashboard_EERO
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

# 2. Build and install the app into ~/Applications
desktop/macos/scripts/dev.sh install

# 3. Open it
open "$HOME/Applications/eero Dashboard.app"
```

The first time, the window opens so you can log in with your eero account, exactly as in the web version.
**After that the app starts quietly:** when you are already signed in, no window opens and you just get the status
icon in the menu bar. Choose **Open Dashboard** (or click the app in the Dock) whenever you want the window. If no
eero account is saved yet, your saved eero login has expired, the dashboard asks for a local login, or it cannot start, the window opens by itself so you can see why. The app stays in the
menu bar when you close the window; use **Quit** from its menu to stop it.

> A build made this way remembers where the code and Python live, so keep the folder in place, or run the `install`
> command again after moving it. If you installed an earlier preview, quit and delete the old `EeroDashboard.app`.

## The menu bar icon

The icon is a small Wi-Fi device with a status badge at its corner. The badge has a colour **and** a shape, so it
reads even if you cannot tell the colours apart. Pick the look you like under **Icon Style** (see below).

| Badge | Meaning | When |
|---|---|---|
| 🟢 circle | Connected | everything works |
| 🟡 triangle | Connected, with issues | not signed in to eero, some eero nodes offline, network health below 80, eero cloud unreachable or data out of date, or the dashboard is repairing its database |
| 🔴 square | Not connected | the dashboard backend is down, or the internet is offline |
| ⚪ ring | Unknown | still starting, or waiting for the first network data |

![The four status badges, from the shared icon set (the menu bar draws the same shapes and colours)](screenshots/status-icons.png)

Click the icon to see the status in words, with the reason for any yellow or red.

## The menu

- **Open Dashboard**: shows the window (it does not open by itself when you are already signed in).
- **Restart Backend**: use this if the icon stays red. You rarely need it: if the backend stops on its own the app starts it again by itself (up to three times, after 1, 5 and 15 seconds). If it keeps stopping, the window opens with a message and this item is the way to try again.
- **Launch at Login**: starts the app when you log in to your Mac. Because a signed-in app starts without a window, it simply appears in the menu bar.
- **Show in Dock**: on by default. Turn it off to keep only the menu bar icon (no Dock icon, no Cmd+Tab entry); **Open Dashboard** still brings the window up. Your choice is remembered.
- **Icon Style**: choose how the menu bar icon looks: **Router** (the standard Wi-Fi router symbol), **Eero** (a wide, low device with a light on its face) or **Eero (square)** (a squarer version of it). Each shows a live preview and your choice is remembered. The status badge is the same in all three.
- **Check for Updates…**: opens the dashboard's update page in the app window (the same as the Windows app).
- **Notify on Status Changes**: off until you turn it on. macOS asks for permission the first time; if you say no, it stays off (allow it later in *System Settings → Notifications*). The app then shows a banner when the connection gets worse (yellow or red) and when it is back to normal. The rules are simple and the same in the Windows app: a level must be seen in two checks in a row, so a one-off blip is not announced; opening the app never notifies; "back to normal" is only sent after a problem banner; going from red to yellow (better, not fixed) is quiet. Nothing leaves your Mac.
- **Global Shortcut ⌃⌥⌘E**: off until you turn it on. It shows or hides the window from any app. If another app already uses the keys, it stays off and says so.
- **Checked <time>**: under the status, when the app last asked the dashboard how things are.
- **Recent Changes**: the last status changes with their times and the reason at that moment, for example a node going offline overnight. It starts empty each time the app opens and is not saved.
- **Dock badge**: with *Show in Dock* on, the Dock icon shows a `!` while the status is yellow or red.
- **Copy Diagnostics**: copies a short report for a bug report: app version and build, macOS version, the backend's port, the data folder and the status lines. It never contains the login token or passwords, leaves out your network name, and shortens your home folder to `~`. Nothing is sent anywhere.
- **Restart Backend** asks first, because the dashboard is unavailable for a few seconds. If a speed test is running, it says that the test will be cancelled. If the backend is not running, it restarts without asking.
- **About**: version and build, copyright, the MIT licence, the project link, and a notice that the app is independent and not affiliated with Amazon or eero.
- **Quit**: the only way to stop the app (and its backend). `⌘Q` does **not** quit: it just closes the dashboard window, like `⌘W`, so the app keeps running in the menu bar.

## One copy at a time

Only one copy of the app runs. If you open a second one, for example a new version while the old one is still running, the
newest stays and the other quits by itself. An older version hands over to the newer one that is already open. (Previews
from before this change do not check: if you open one of those last, quit it yourself.)

The first time the app opens it explains that it lives in the menu bar and offers **Launch at Login**. It asks once.

## The window

- It opens sized to your screen (about 80% of the width) and remembers any size you set.
- **Zoom:** `⌘+` zoom in, `⌘-` zoom out, `⌘0` actual size, in the View menu. The zoom level is remembered.
- `⌘R` reloads the page; `⌘W` and `⌘Q` hide the window (the app keeps running in the menu bar).
- Links to other websites open in your browser. Backups export and restore work as in the web version.

## Languages

The app speaks **English and Italian** and follows your Mac's language (*System Settings → General → Language & Region*):
menus, the status text under the icon, alerts and **About** are translated. Any other language shows English.

The dashboard inside the window starts in your Mac's language too, when the web app supports it (it has nine languages).
If you pick a language in the dashboard's own settings, that choice always wins.

## The app icon

The Dock and Finder icon is the dashboard's own logo (the same one as in the web app): a blue tile with a white mesh
and an amber hub. It is not the eero logo and not a copy of any Amazon hardware. The app is an independent
community project (**About** says it is not affiliated with Amazon or eero).

## Where your data lives

In `~/Library/Application Support/eero-dashboard`. The window's settings (filters, view options) are saved per port,
so the app keeps using the same port every time. If another program takes that port, the app tells you, picks a new one,
and those display preferences start fresh. Your eero data is not affected.

## Troubleshooting

- **It asks for the dashboard login again:** the app ticks **Stay signed in / Remember me** for you. The login then lasts as long as the sign-in length in *Settings* (7, 30, 90 or 365 days) and is renewed while you use the dashboard. If you untick the box (for example on a shared Mac), the login ends when the app quits. Your eero sign-in is always kept.
- **After waking the Mac:** the app looks at the status straight away and every 5 seconds for the next 45 seconds, so the icon catches up once Wi-Fi is back. The data itself still comes from the dashboard's own refresh, so it can take a moment longer.
- **Red icon:** open the menu and choose **Restart Backend**. The reason is shown under the status line.
- **"Could not find the dashboard backend":** the folder you built from moved. Run `desktop/macos/scripts/dev.sh install` again.
- **Logs:** `log stream --predicate 'subsystem == "app.eero-dashboard.desktop"'` in Terminal.
- **Uninstall:** `desktop/macos/scripts/dev.sh uninstall` (your data is kept).
- **Later, with downloaded builds:** until the app is signed, macOS will block it the first time. Open
  *System Settings → Privacy & Security* and choose **Open Anyway**.

## For contributors

The app is a thin shell: window, menu bar, login item and backend lifecycle. All features stay in the backend and the web UI.
The contract between the shell and the backend is in [`AGENTS.md`](../AGENTS.md). Everything is driven by
`desktop/macos/scripts/dev.sh`:

| Command | What it does |
|---|---|
| `test` | format check and unit tests (no Python needed) |
| `check` | `test` plus the real-backend integration test and the backend contract smoke test |
| `build` | assemble `desktop/macos/build/eero Dashboard.app` |
| `run` | build and run against a throwaway data folder (never your real data) |
| `smoke` | build, start it headless, check health, the token and a clean quit |
| `install` / `uninstall` | copy to / remove from `~/Applications` |
| `dmg` | package the backend inside the app and make the `.dmg` (needs `desktop/macos/requirements.txt`) |

Layout: `desktop/backend` (shared launcher), `desktop/macos` (Swift package), `desktop/windows` (Python).
