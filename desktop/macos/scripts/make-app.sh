#!/bin/sh
# Assembles build/<APP_NAME>.app from the SwiftPM build. Name and bundle id come from App.xcconfig.
# Usage: scripts/make-app.sh [path-to-bundled-backend-dir]   (optional: PyInstaller output copied into Resources/backend)
# Dev build: set DEV_REPO_ROOT and DEV_PYTHON to record where the backend lives (no bundled backend yet).
# Signing is optional: set CODESIGN_IDENTITY to sign with the hardened runtime. Unsigned by default (see AGENTS.md).
set -eu
cd "$(dirname "$0")/.."

APP_NAME=$(sed -n 's/^APP_NAME *= *//p' App.xcconfig)
BUNDLE_ID=$(sed -n 's/^BUNDLE_ID *= *//p' App.xcconfig)
VERSION=$(cat ../../BUILD_NUMBER 2>/dev/null || echo 0)

swift build -c release
BIN=$(swift build -c release --show-bin-path)/EeroDesktop

APP="build/$APP_NAME.app"
rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
cp "$BIN" "$APP/Contents/MacOS/$APP_NAME"
[ -n "${1:-}" ] && cp -R "$1" "$APP/Contents/Resources/backend"

if [ -n "${DEV_REPO_ROOT:-}" ] && [ -n "${DEV_PYTHON:-}" ]; then
  printf '%s\n%s\n' "$DEV_REPO_ROOT" "$DEV_PYTHON" > "$APP/Contents/Resources/dev-backend.txt"
  echo "Dev build: backend from $DEV_REPO_ROOT (not self-contained)."
fi

cat > "$APP/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>$APP_NAME</string>
  <key>CFBundleExecutable</key><string>$APP_NAME</string>
  <key>CFBundleIdentifier</key><string>$BUNDLE_ID</string>
  <key>CFBundleVersion</key><string>$VERSION</string>
  <key>CFBundleShortVersionString</key><string>1.8.4</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>LSMinimumSystemVersion</key><string>13.0</string>
  <key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST

if [ -n "${CODESIGN_IDENTITY:-}" ]; then
  codesign --force --options runtime --deep --sign "$CODESIGN_IDENTITY" "$APP"
  echo "Signed with $CODESIGN_IDENTITY (notarization is a separate step)."
else
  echo "Unsigned preview build: testers must use System Settings > Privacy & Security > Open Anyway."
fi
echo "Built $APP"
