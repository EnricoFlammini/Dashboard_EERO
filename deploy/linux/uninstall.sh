#!/usr/bin/env bash
set -euo pipefail

# Uninstaller for native Linux systemd installation of eero Custom Dashboard

INSTALL_DIR="/opt/eero-dashboard"
DATA_DIR="/var/lib/eero-dashboard"
ENV_DIR="/etc/eero-dashboard"
SERVICE_FILE="/etc/systemd/system/eero-dashboard.service"
SERVICE_USER="eero"
PURGE=0

if [[ "${1:-}" == "--purge" ]]; then
  PURGE=1
fi

if [[ "${EUID}" -ne 0 ]]; then
  echo "ERROR: Please run as root (sudo bash uninstall.sh [--purge])." >&2
  exit 1
fi

if systemctl list-unit-files | grep -q '^eero-dashboard\.service'; then
  systemctl disable --now eero-dashboard.service || true
fi

rm -f "$SERVICE_FILE"
systemctl daemon-reload || true
rm -rf "$INSTALL_DIR"

if [[ "$PURGE" -eq 1 ]]; then
  rm -rf "$DATA_DIR" "$ENV_DIR"
  if id -u "$SERVICE_USER" >/dev/null 2>&1; then
    userdel "$SERVICE_USER" || true
  fi
  echo "Removed eero-dashboard, configuration, data directory, and service user."
else
  echo "Removed eero-dashboard application and systemd unit."
  echo "Preserved data (${DATA_DIR}) and config (${ENV_DIR}). Use --purge to delete them."
fi
