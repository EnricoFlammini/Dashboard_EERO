#!/bin/sh
# Regenerates every icon in desktop/assets/icons from make-icons.swift. Needs macOS (Swift + iconutil).
# Outputs are committed, so a Windows contributor never needs to run this: use icons/app-icon.ico and the tray PNGs.
set -eu
cd "$(dirname "$0")"
OUT=icons
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

swift make-icons.swift "$WORK"

# macOS: AppIcon.icns from an iconset (1x and 2x of 16, 32, 128, 256, 512)
SET="$WORK/AppIcon.iconset"
mkdir -p "$SET"
cp "$WORK/app-icon-16.png"   "$SET/icon_16x16.png"
cp "$WORK/app-icon-32.png"   "$SET/icon_16x16@2x.png"
cp "$WORK/app-icon-32.png"   "$SET/icon_32x32.png"
cp "$WORK/app-icon-64.png"   "$SET/icon_32x32@2x.png"
cp "$WORK/app-icon-128.png"  "$SET/icon_128x128.png"
cp "$WORK/app-icon-256.png"  "$SET/icon_128x128@2x.png"
cp "$WORK/app-icon-256.png"  "$SET/icon_256x256.png"
cp "$WORK/app-icon-512.png"  "$SET/icon_256x256@2x.png"
cp "$WORK/app-icon-512.png"  "$SET/icon_512x512.png"
cp "$WORK/app-icon-1024.png" "$SET/icon_512x512@2x.png"

mkdir -p "$OUT"
iconutil -c icns "$SET" -o "$OUT/AppIcon.icns"

# Windows: app-icon.ico (16 to 256) and the system tray status icons
python3 pack_ico.py "$OUT/app-icon.ico" "$WORK"/app-icon-16.png "$WORK"/app-icon-24.png "$WORK"/app-icon-32.png \
  "$WORK"/app-icon-48.png "$WORK"/app-icon-64.png "$WORK"/app-icon-128.png "$WORK"/app-icon-256.png
cp "$WORK/app-icon-1024.png" "$OUT/app-icon-1024.png"
cp "$WORK"/tray-*.png "$OUT/"
echo "Icons written to $(pwd)/$OUT"
