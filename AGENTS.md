# AGENTS.md

Short rules for AI coding agents (and humans) working on this repo. Keep it short: add a
rule only when something went wrong or was repeated. Skills can follow once we see what we repeat.

## Desktop shells: the backend contract

The native shells (`desktop/macos`, `desktop/windows`) are thin: window, menu bar/tray, login item,
backend lifecycle. **No product features in a shell**; features live in the backend and web UI.
Both shells start the backend through `desktop/backend/launcher.py` and rely on:

1. Backend binds `127.0.0.1` only.
2. The shell passes a random per-launch token in `EERO_DESKTOP_TOKEN`. Without it nothing but
   `GET /api/health` is served (`app/services/desktop_token.py`). The shell opens the UI with
   `/?desktop_token=<token>`; the backend moves it into an HttpOnly cookie and redirects.
3. The launcher prints `EERO_DESKTOP_PORT=<port>` on stdout. The port is chosen on first launch
   and **reused** (`<DATA_DIR>/desktop.json`), because the UI keeps its preferences in `localStorage`,
   which is scoped to the origin including the port. `EERO_DESKTOP_PORT_CHANGED=1` is printed **before** the port line if the saved port was taken (shells stop reading at the port line).
4. The shell waits for `GET /api/health` before showing the UI, and stops the backend on quit
   (SIGTERM). `--exit-on-stdin-close` makes the launcher exit if the shell dies.
5. The token is a defence against other websites and other local *users*, not against other processes of the same user (they can read the child's environment). `EERO_RUNTIME=desktop`; data lives in the OS data directory, never the checkout's `./data`.
6. One copy per user: all copies share the data directory and the port. When a second copy opens, the higher version stays,
   then the higher build, then the one opened last; the other quits normally. The rule is written twice, in
   `InstancePolicy.swift` (macOS) and `instance.py` (Windows): change both. Parity is tracked in `desktop/windows/SPEC.md`.

Changing any of the above means changing **all** of: `launcher.py`, `desktop_token.py`,
`desktop/backend/smoke_test.py`, every shell, and this file, in the same PR.

## Releases

- Desktop builds use the same `v1.8.x` / `BUILD_NUMBER` and tag as the Docker image, built by
  their own workflow, so a desktop failure never blocks the image.
- macOS/Windows builds are unsigned previews until an Apple Developer ID / code-signing
  certificate exists. Signing and notarization stay an **optional** CI step.
- The app is called **eero Dashboard** on both systems (the owner's decision, discussion #223); files use `eeroDashboard`.
  The macOS names and bundle identifier live in `desktop/macos/App.xcconfig`; the identifier is still a placeholder.

## Shared graphics and assets (macOS and Windows)

All desktop artwork lives in `desktop/assets/` and is produced by **one** generator, so the two apps never drift:

- `make-icons.swift` draws the app icon and the tray status icons; `build-icons.sh` turns them into
  `icons/AppIcon.icns` (macOS), `icons/app-icon.ico` (Windows), `icons/app-icon-1024.png` (the master) and
  `icons/tray-<connected|issues|disconnected|unknown>-<dark|light>-<16|32|64>.png` (Windows tray; `dark` = for a dark tray).
- The outputs are **committed**. A Windows contributor uses them as they are and never needs a Mac. Only changing the
  artwork needs `desktop/assets/build-icons.sh` (macOS: Swift and `iconutil`); commit the regenerated files with the change.
- **Status vocabulary** (both apps, all styles): green circle = connected, yellow triangle = issues, red square =
  disconnected, grey ring = unknown. Colour and shape always go together. The shapes are defined twice, in
  `make-icons.swift` (tray PNGs) and `StatusIcon.swift` (macOS menu bar): change both in the same PR.
- The macOS menu bar icon is drawn in code (it must follow light/dark mode); the Windows tray uses the PNGs.
- **IP and trademarks:** the app icon is the dashboard's own logo (`app/static/icons/logo.svg`: a blue tile, a white
  mesh, an amber hub) and the tray status icons are original and generic. Do not use
  the eero logo, wordmark or brand colours, product photos, or an exact copy of Amazon's hardware design. About says the
  app is independent and not affiliated with Amazon or eero, and that eero is a trademark of Amazon.
- Never hand-edit a generated icon file; edit the generator and regenerate.

## Languages

- The web UI supports nine languages (`app/i18n_locales`). The desktop shells' own text (menus, status lines, alerts, About)
  ships in **English and Italian**, the owner's languages. More can be added the way the web UI does.
- macOS: strings are in `desktop/macos/Resources/<lang>.lproj/Localizable.strings`; the English sentence is the key.
  Add a string by adding it to **both** files; `LocalizationTests` fails if a string used in code is missing, if the files
  differ, or if placeholders do not match. Status wording is data (`StatusMessage` in `DesktopCore`), translated in the app
  target, so `DesktopCore` has no resources and tests do not depend on wording.
- The shell sets `DASHBOARD_LANG` from the Mac's language list (any of the nine) unless it is already set; a language the user
  picks in the web UI still wins. Windows does the same, with the same wording, in `desktop/windows/eero_shell/strings.py`:
  a status sentence or rule changed in one shell must change in the other (`StatusEvaluator` and `status.py`).

## Testing

- `python desktop/backend/smoke_test.py` checks startup, health, token, port reuse and shutdown.
  CI runs it on every desktop change.
- Windows shell: `python -m unittest tests.test_issue_126_windows_shell` runs anywhere; the built app checks itself on
  Windows with `eeroDashboard.exe --self-test report.json`.
- Backend unit tests touch `./data`: run them with `DATA_DIR=$(mktemp -d)`.
- Swift changes: `desktop/macos/scripts/dev.sh test` (or `check` for the full run). Run the `swift-code-reviewer` agent before committing.
