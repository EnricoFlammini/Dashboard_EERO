#!/bin/sh
# Builds a test copy of the Home Assistant app from this checkout (Issue #123).
# Copy the resulting eero_dashboard folder into Home Assistant's folder for local apps. See README.md.
# Usage: deploy/home-assistant/build-local.sh [output folder, default ./dist]
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
OUT="${1:-$ROOT/dist}/eero_dashboard"
rm -rf "$OUT"
mkdir -p "$OUT"
cp -R "$ROOT/deploy/home-assistant/eero_dashboard/." "$OUT/"
# Tracked files only: no caches, no local data
(cd "$ROOT" && git archive HEAD app changelog.md BUILD_NUMBER entrypoint.sh) | tar -x -C "$OUT"
echo "$OUT"
