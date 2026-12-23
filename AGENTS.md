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

Changing any of the above means changing **all** of: `launcher.py`, `desktop_token.py`,
`desktop/backend/smoke_test.py`, every shell, and this file, in the same PR.

## Releases

- Desktop builds use the same `v1.8.x` / `BUILD_NUMBER` and tag as the Docker image, built by
  their own workflow, so a desktop failure never blocks the image.
- macOS/Windows builds are unsigned previews until an Apple Developer ID / code-signing
  certificate exists. Signing and notarization stay an **optional** CI step.
- The app name and bundle identifier are placeholders (`desktop/macos/App.xcconfig`): keep them in one place.

## Testing

- `python desktop/backend/smoke_test.py` checks startup, health, token, port reuse and shutdown.
  CI runs it on every desktop change.
- Backend unit tests touch `./data`: run them with `DATA_DIR=$(mktemp -d)`.
- Swift changes: `swift build` and `swift test` in `desktop/macos`.
