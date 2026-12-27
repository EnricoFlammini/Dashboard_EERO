#!/usr/bin/env bash
source <(curl -fsSL https://raw.githubusercontent.com/community-scripts/ProxmoxVE/main/misc/build.func)
# Copyright (c) 2026 Enrico Flammini / Dashboard_EERO Contributors
# License: MIT
# Source: https://github.com/EnricoFlammini/Dashboard_EERO

APP="eero-dashboard"
var_tags="${var_tags:-network;wifi;monitoring}"
var_cpu="${var_cpu:-1}"
var_ram="${var_ram:-512}"
var_disk="${var_disk:-4}"
var_os="${var_os:-debian}"
var_version="${var_version:-12}"
var_unprivileged="${var_unprivileged:-1}"

header_info "$APP"
variables
color
catch_errors

INSTALL_DIR="/opt/eero-dashboard"
DATA_DIR="/var/lib/eero-dashboard"
ENV_FILE="/etc/eero-dashboard/eero-dashboard.env"
SERVICE_NAME="eero-dashboard.service"
REPO_URL="https://github.com/EnricoFlammini/Dashboard_EERO.git"
REPO_BRANCH="${REPO_BRANCH:-main}"

function update_script() {
  header_info
  check_container_storage
  check_container_resources
  if [[ ! -d "$INSTALL_DIR" ]]; then
    msg_error "No ${APP} installation found in ${INSTALL_DIR}!"
    exit 1
  fi

  msg_info "Stopping ${APP}"
  systemctl stop "$SERVICE_NAME"
  msg_ok "Stopped ${APP}"

  msg_info "Updating ${APP} source (${REPO_BRANCH})"
  git -C "$INSTALL_DIR" fetch --depth 1 origin "$REPO_BRANCH"
  git -C "$INSTALL_DIR" checkout -B "$REPO_BRANCH" FETCH_HEAD
  msg_ok "Updated ${APP} source"

  msg_info "Updating Python virtualenv dependencies"
  "$INSTALL_DIR/.venv/bin/pip" install --upgrade pip wheel >/dev/null
  "$INSTALL_DIR/.venv/bin/pip" install --no-cache-dir -r "$INSTALL_DIR/requirements.txt" >/dev/null
  chown -R eero:eero "$INSTALL_DIR" "$DATA_DIR"
  msg_ok "Updated Python dependencies (preserved ${DATA_DIR} and ${ENV_FILE})"

  msg_info "Starting ${APP}"
  systemctl start "$SERVICE_NAME"
  msg_ok "Started ${APP}"

  msg_ok "Updated ${APP} successfully!"
  exit
}

start
build_container
description

msg_ok "Completed Successfully!\n"
echo -e "${CREATING}${GN}${APP} setup has been successfully initialized!${CL}"
echo -e "${INFO}${YW} Access it using the following URL:${CL}"
PORT="$(pct exec "$CTID" -- sh -c "grep -E '^PORT=' /etc/eero-dashboard/eero-dashboard.env | tail -n 1 | cut -d= -f2" 2>/dev/null || true)"
echo -e "${TAB}${GATEWAY}${BGN}http://${IP}:${PORT:-8085}${CL}"
echo -e "${INFO}${YW} Persistent data directory:${CL} ${DATA_DIR}"
echo -e "${INFO}${YW} Environment configuration:${CL} ${ENV_FILE}"
