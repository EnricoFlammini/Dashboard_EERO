#!/usr/bin/env bash
set -euo pipefail

# Build a Debian/Ubuntu/Raspberry Pi OS .deb package for eero Custom Dashboard
# Requires: dpkg-deb

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VERSION="${VERSION:-$(sed -n 's/^__version__ *= *"\([^"]*\)"/\1/p' "${REPO_ROOT}/app/__init__.py" | head -n 1)}"
BUILD_NUM="${BUILD_NUM:-$(tr -d '[:space:]' < "${REPO_ROOT}/BUILD_NUMBER")}"
PKG_VERSION="${VERSION}-${BUILD_NUM}"
PKG_NAME="eero-dashboard"
OUT_DIR="${OUT_DIR:-${REPO_ROOT}/dist}"
WORK_DIR="$(mktemp -d)"
PKG_ROOT="${WORK_DIR}/${PKG_NAME}_${PKG_VERSION}_all"

cleanup() {
  rm -rf "$WORK_DIR"
}
trap cleanup EXIT

mkdir -p \
  "${PKG_ROOT}/DEBIAN" \
  "${PKG_ROOT}/opt/eero-dashboard" \
  "${PKG_ROOT}/etc/eero-dashboard" \
  "${PKG_ROOT}/lib/systemd/system" \
  "${PKG_ROOT}/var/lib/eero-dashboard" \
  "$OUT_DIR"

cp -r "${REPO_ROOT}/app" "${PKG_ROOT}/opt/eero-dashboard/app"
cp "${REPO_ROOT}/requirements.txt" "${REPO_ROOT}/BUILD_NUMBER" "${REPO_ROOT}/changelog.md" "${REPO_ROOT}/README.md" "${PKG_ROOT}/opt/eero-dashboard/"
cp "${REPO_ROOT}/deploy/linux/eero-dashboard.env.example" "${PKG_ROOT}/etc/eero-dashboard/eero-dashboard.env"
cp "${REPO_ROOT}/deploy/linux/eero-dashboard.service" "${PKG_ROOT}/lib/systemd/system/eero-dashboard.service"

cat >"${PKG_ROOT}/DEBIAN/control" <<EOF
Package: ${PKG_NAME}
Version: ${PKG_VERSION}
Section: net
Priority: optional
Architecture: all
Maintainer: Enrico Flammini <https://github.com/EnricoFlammini/Dashboard_EERO>
Depends: python3 (>= 3.11), python3-venv, python3-pip, curl, ca-certificates, libjpeg62-turbo | libjpeg-turbo8, zlib1g
Description: eero Custom Dashboard & Management Suite
 Self-hosted web dashboard and monitoring suite for Amazon eero mesh Wi-Fi
 networks with Home Assistant MQTT discovery, DNS sync, speed test analytics,
 guest Wi-Fi controls, and Apprise alerts.
EOF

cat >"${PKG_ROOT}/DEBIAN/conffiles" <<EOF
/etc/eero-dashboard/eero-dashboard.env
EOF

cat >"${PKG_ROOT}/DEBIAN/postinst" <<'EOF'
#!/usr/bin/env bash
set -e
if ! id -u eero >/dev/null 2>&1; then
  useradd --system --home-dir /var/lib/eero-dashboard --shell /usr/sbin/nologin eero
fi
mkdir -p /var/lib/eero-dashboard
chown root:eero /etc/eero-dashboard/eero-dashboard.env
chmod 0640 /etc/eero-dashboard/eero-dashboard.env
if [ ! -d /opt/eero-dashboard/.venv ]; then
  python3 -m venv /opt/eero-dashboard/.venv
fi
/opt/eero-dashboard/.venv/bin/pip install --upgrade pip wheel >/dev/null
/opt/eero-dashboard/.venv/bin/pip install --no-cache-dir -r /opt/eero-dashboard/requirements.txt >/dev/null
chown -R eero:eero /opt/eero-dashboard /var/lib/eero-dashboard
systemctl daemon-reload || true
systemctl enable eero-dashboard.service || true
systemctl restart eero-dashboard.service || true
EOF

cat >"${PKG_ROOT}/DEBIAN/prerm" <<'EOF'
#!/usr/bin/env bash
set -e
if [ "$1" = "remove" ]; then
  systemctl stop eero-dashboard.service || true
  systemctl disable eero-dashboard.service || true
fi
EOF

cat >"${PKG_ROOT}/DEBIAN/postrm" <<'EOF'
#!/usr/bin/env bash
set -e
systemctl daemon-reload || true
if [ "$1" = "purge" ]; then
  rm -rf /var/lib/eero-dashboard /etc/eero-dashboard
fi
EOF

chmod 0755 "${PKG_ROOT}/DEBIAN/postinst" "${PKG_ROOT}/DEBIAN/prerm" "${PKG_ROOT}/DEBIAN/postrm"

DEB_PATH="${OUT_DIR}/${PKG_NAME}_${PKG_VERSION}_all.deb"
dpkg-deb --build --root-owner-group "$PKG_ROOT" "$DEB_PATH"
echo "Built Debian package: ${DEB_PATH}"
