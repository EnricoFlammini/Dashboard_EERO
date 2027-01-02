#!/bin/bash
# Assembles build/<APP_NAME>.app from the SwiftPM build. Name and bundle id come from App.xcconfig.
# Usage: scripts/make-app.sh [path-to-bundled-backend-dir]   (optional: PyInstaller output copied into Resources/backend)
# Dev build: set DEV_REPO_ROOT and DEV_PYTHON to record where the backend lives (no bundled backend yet).
# BUNDLE_ID_SUFFIX: a separate identity for throwaway builds, so they and the installed app never close each other.
# Signing is optional: set CODESIGN_IDENTITY to sign with the hardened runtime. Unsigned by default (see AGENTS.md).
set -eu
cd "$(dirname "$0")/.."

APP_NAME=$(sed -n 's/^APP_NAME *= *//p' App.xcconfig)
FILE_NAME=$(sed -n 's/^FILE_NAME *= *//p' App.xcconfig)
BUNDLE_ID=$(sed -n 's/^BUNDLE_ID *= *//p' App.xcconfig)${BUNDLE_ID_SUFFIX:-}
MARKETING_VERSION=$(sed -n 's/^MARKETING_VERSION *= *//p' App.xcconfig)
COPYRIGHT=$(sed -n 's/^COPYRIGHT *= *//p' App.xcconfig)
# The app's own build number rises with every commit, so each new feature is a higher build (the one-copy rule
# and Copy Diagnostics rely on it). The project's BUILD_NUMBER file belongs to the image release and is not touched.
# DESKTOP_BUILD overrides it. The commit count is also what the one-copy rule compares.
BUILD=${DESKTOP_BUILD:-$(git rev-list --count HEAD 2>/dev/null || cat ../../BUILD_NUMBER 2>/dev/null || echo 0)}
# A release build (DESKTOP_RELEASE=1) also carries the image's BUILD_NUMBER, so the app and the Docker image of the same
# release show the same version and build. Any other build says it is a test build.
RELEASE_BUILD=""
if [ "${DESKTOP_RELEASE:-}" = "1" ]; then
  [ -f ../../BUILD_NUMBER ] || { echo "DESKTOP_RELEASE=1 needs the BUILD_NUMBER file in the repository root" >&2; exit 1; }
  RELEASE_BUILD=$(tr -d '[:space:]' < ../../BUILD_NUMBER)
  [ -n "$RELEASE_BUILD" ] || { echo "DESKTOP_RELEASE=1 needs a BUILD_NUMBER file with a number" >&2; exit 1; }
fi
ICON=../assets/icons/AppIcon.icns

swift build -c release
BIN=$(swift build -c release --show-bin-path)/EeroDesktop

APP="build/$APP_NAME.app"
rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
cp "$BIN" "$APP/Contents/MacOS/$FILE_NAME"
[ -n "${1:-}" ] && cp -R "$1" "$APP/Contents/Resources/backend"
[ -f "$ICON" ] || { echo "Missing $ICON: run desktop/assets/build-icons.sh" >&2; exit 1; }
cp "$ICON" "$APP/Contents/Resources/AppIcon.icns"
cp -R Resources/*.lproj "$APP/Contents/Resources/"  # en, it: macOS picks one from the Mac's language list

if [ -n "${DEV_REPO_ROOT:-}" ] && [ -n "${DEV_PYTHON:-}" ]; then
  printf '%s\n%s\n' "$DEV_REPO_ROOT" "$DEV_PYTHON" > "$APP/Contents/Resources/dev-backend.txt"
  echo "Dev build: backend from $DEV_REPO_ROOT (not self-contained)."
fi

cat > "$APP/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleDevelopmentRegion</key><string>en</string>
  <key>CFBundleInfoDictionaryVersion</key><string>6.0</string>
  <key>CFBundleName</key><string>$APP_NAME</string>
  <key>CFBundleDisplayName</key><string>$APP_NAME</string>
  <key>CFBundleExecutable</key><string>$FILE_NAME</string>
  <key>CFBundleIdentifier</key><string>$BUNDLE_ID</string>
  <key>CFBundleIconFile</key><string>AppIcon</string>
  <key>CFBundleLocalizations</key><array><string>en</string><string>it</string></array>
  <key>CFBundleVersion</key><string>$BUILD</string>
  <key>EeroReleaseBuild</key><string>$RELEASE_BUILD</string>
  <key>CFBundleShortVersionString</key><string>$MARKETING_VERSION</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>LSMinimumSystemVersion</key><string>13.0</string>
  <key>LSApplicationCategoryType</key><string>public.app-category.utilities</string>
  <key>NSHumanReadableCopyright</key><string>$COPYRIGHT</string>
  <key>NSPrincipalClass</key><string>NSApplication</string>
  <key>NSHighResolutionCapable</key><true/>
  <!-- The window talks to its own backend over http://127.0.0.1 -->
  <key>NSAppTransportSecurity</key><dict><key>NSAllowsLocalNetworking</key><true/></dict>
</dict></plist>
PLIST
plutil -lint "$APP/Contents/Info.plist" >/dev/null

if [ -n "${CODESIGN_IDENTITY:-}" ]; then
  # Inside out: every nested Mach-O first (a bundled Python has many), then the app. Scripts with the x bit are skipped
  # (codesign would only write extended attributes on them), and any signing failure stops the build.
  while IFS= read -r -d '' file; do
    if file -b "$file" | grep -q 'Mach-O'; then
      codesign --force --options runtime --sign "$CODESIGN_IDENTITY" "$file"
    fi
  done < <(find "$APP/Contents/Resources" -type f -print0)
  codesign --force --options runtime --entitlements App.entitlements --sign "$CODESIGN_IDENTITY" "$APP"
  codesign --verify --deep --strict --verbose=1 "$APP"
  echo "Signed with $CODESIGN_IDENTITY (notarization is a separate step)."
else
  # A bundled backend needs a seal over the whole app (ad-hoc, no identity), or a downloaded copy can be
  # reported as damaged instead of offering "Open Anyway".
  [ -n "${1:-}" ] && codesign --force --sign - "$APP"
  echo "Unsigned preview build: testers must use System Settings > Privacy & Security > Open Anyway."
fi
echo "Built $APP"
