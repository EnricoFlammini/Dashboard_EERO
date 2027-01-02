#!/bin/bash
# One entry point for building, testing, running and installing the macOS shell.
# Humans and the macos-builder agent use the same commands.
#
#   dev.sh test       format check + unit tests (no Python needed)
#   dev.sh check      test + the real-backend integration test + the Python contract smoke test
#   dev.sh build      assemble build/<APP_NAME>.app (dev build: records this checkout's backend)
#   dev.sh run        build, then start the app against a THROWAWAY data dir (never your real data)
#   dev.sh smoke      build, start it headless, verify health/token/quit leaves no orphan (the "test build")
#   dev.sh install    build, then copy to ~/Applications (INSTALL_DIR to override); refuses if it is running
#   dev.sh uninstall  remove the installed copy
#   dev.sh dmg        self-contained app (backend packaged inside) in a .dmg for this Mac's processor
#                     (needs: pip install -r requirements.txt -r desktop/macos/requirements.txt)
#
# Env: EERO_PYTHON (interpreter with the app requirements; default: the checkout's .venv, else the main checkout's).
set -eu
cd "$(dirname "$0")/.."
MACOS_DIR=$(pwd)
REPO_ROOT=$(cd ../.. && pwd)
APP_NAME=$(sed -n 's/^APP_NAME *= *//p' App.xcconfig)
FILE_NAME=$(sed -n 's/^FILE_NAME *= *//p' App.xcconfig)
APP="$MACOS_DIR/build/$APP_NAME.app"
INSTALL_DIR="${INSTALL_DIR:-$HOME/Applications}"
SCRATCH="${DEV_SCRATCH:-${TMPDIR:-/tmp}/eero-desktop-dev}"

find_python() {
  if [ -n "${EERO_PYTHON:-}" ]; then echo "$EERO_PYTHON"; return; fi
  if [ -x "$REPO_ROOT/.venv/bin/python" ]; then echo "$REPO_ROOT/.venv/bin/python"; return; fi
  # A git worktree has no .venv of its own: use the main checkout's.
  main=$(git -C "$REPO_ROOT" worktree list --porcelain | sed -n '1s/^worktree //p')
  if [ -n "$main" ] && [ -x "$main/.venv/bin/python" ]; then echo "$main/.venv/bin/python"; return; fi
  echo "No Python with the app requirements found. Set EERO_PYTHON." >&2; exit 1
}

build() {
  PY=$(find_python)
  DEV_REPO_ROOT="$REPO_ROOT" DEV_PYTHON="$PY" bash scripts/make-app.sh >/dev/null
  echo "Built $APP"
}

# Ignores case: a copy installed before the executable was renamed (EeroDashboard) must still count as running.
is_running() { pgrep -if "$1/Contents/MacOS/$FILE_NAME" >/dev/null 2>&1; }

case "${1:-}" in
  test)
    swift format lint --strict -r Sources Tests Package.swift
    swift test
    ;;
  check)
    PY=$(find_python)
    swift format lint --strict -r Sources Tests Package.swift
    swift test
    EERO_INTEGRATION=1 EERO_PYTHON="$PY" swift test --filter BackendIntegration
    "$PY" "$REPO_ROOT/desktop/backend/smoke_test.py"
    ;;
  build)
    build
    ;;
  run)
    export BUNDLE_ID_SUFFIX=.dev  # own login cookie and settings; the installed app is left alone
    build
    mkdir -p "$SCRATCH/data"
    echo "Running with throwaway data in $SCRATCH/data (log: $SCRATCH/app.log). Quit from the menu bar."
    echo "Do not open that build by hand: without this script it uses your real data."
    DATA_DIR="$SCRATCH/data" nohup "$APP/Contents/MacOS/$FILE_NAME" >"$SCRATCH/app.log" 2>&1 &
    ;;
  smoke)
    export BUNDLE_ID_SUFFIX=.smoke
    build
    rm -rf "$SCRATCH/smoke" && mkdir -p "$SCRATCH/smoke"
    DATA_DIR="$SCRATCH/smoke" "$APP/Contents/MacOS/$FILE_NAME" >"$SCRATCH/smoke/app.log" 2>&1 &
    PID=$!
    PORT=""
    for _ in $(seq 1 60); do
      PORT=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['port'])" "$SCRATCH/smoke/desktop.json" 2>/dev/null || true)
      [ -n "$PORT" ] && [ "$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$PORT/api/health")" = 200 ] && break
      PORT=""; sleep 1
    done
    [ -n "$PORT" ] || { echo "FAIL: backend never became healthy"; kill $PID 2>/dev/null; exit 1; }
    echo "ok: healthy on port $PORT"
    [ "$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$PORT/api/devices")" = 403 ] || { echo "FAIL: API open without token"; kill $PID; exit 1; }
    echo "ok: API refused without token"
    kill -TERM $PID; sleep 8
    # Judged by this run's own port, so another running copy of the app cannot cause a false failure.
    if curl -s -o /dev/null --max-time 2 "http://127.0.0.1:$PORT/api/health"; then echo "FAIL: backend still answering after quit"; exit 1; fi
    echo "ok: backend stopped after quit"
    rm -rf "$APP"  # opened by hand it would use the real data, unseen by the installed app
    ;;
  install)
    is_running "$INSTALL_DIR/$APP_NAME.app" && { echo "$APP_NAME is running from $INSTALL_DIR: quit it first."; exit 1; }
    # Earlier previews were installed as EeroDashboard.app: two copies would share one bundle id and data folder.
    OLD="$INSTALL_DIR/EeroDashboard.app"
    [ -e "$OLD" ] && { echo "An earlier preview is installed: quit it, delete $OLD, then run this again."; exit 1; }
    build
    mkdir -p "$INSTALL_DIR"
    rm -rf "$INSTALL_DIR/$APP_NAME.app"
    cp -R "$APP" "$INSTALL_DIR/$APP_NAME.app"
    echo "Installed $INSTALL_DIR/$APP_NAME.app (dev build, uses $REPO_ROOT; data in ~/Library/Application Support/eero-dashboard)."
    echo "Open it with: open '$INSTALL_DIR/$APP_NAME.app'"
    ;;
  uninstall)
    is_running "$INSTALL_DIR/$APP_NAME.app" && { echo "$APP_NAME is running: quit it first."; exit 1; }
    rm -rf "$INSTALL_DIR/$APP_NAME.app"
    echo "Removed $INSTALL_DIR/$APP_NAME.app (your data was not touched)."
    ;;
  dmg)
    PY=$(find_python)
    OUT="$MACOS_DIR/build/pyinstaller"
    "$PY" -m PyInstaller --noconfirm --log-level WARN --distpath "$OUT/dist" --workpath "$OUT/work" \
      "$REPO_ROOT/desktop/backend/eero-dashboard.spec"
    bash scripts/make-app.sh "$OUT/dist/eero-dashboard"
    # Check what ships: the backend inside the app, and the seal of the signature.
    EERO_BACKEND_EXECUTABLE="$APP/Contents/Resources/backend/eero-dashboard" "$PY" "$REPO_ROOT/desktop/backend/smoke_test.py"
    codesign --verify --deep --strict "$APP"
    VERSION=$(sed -n 's/^MARKETING_VERSION *= *//p' App.xcconfig)
    DMG="$MACOS_DIR/build/$FILE_NAME-$VERSION-$(uname -m).dmg"
    rm -rf "$OUT/dmg" && mkdir -p "$OUT/dmg"
    cp -R "$APP" "$OUT/dmg/"
    ln -s /Applications "$OUT/dmg/Applications"
    hdiutil create -volname "$APP_NAME" -srcfolder "$OUT/dmg" -ov -format UDZO "$DMG" >/dev/null
    echo "Built $DMG"
    ;;
  *)
    sed -n '2,15p' "$MACOS_DIR/scripts/dev.sh" | sed 's/^# \{0,1\}//'
    exit 2
    ;;
esac
