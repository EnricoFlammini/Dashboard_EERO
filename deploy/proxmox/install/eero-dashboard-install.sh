#!/usr/bin/env bash
set -euo pipefail

# In-container installer for Proxmox VE LXC (Debian 12 or 13)
# Intended to be run inside a fresh unprivileged Debian 12 or 13 LXC container.

INSTALL_DIR="${INSTALL_DIR:-/opt/eero-dashboard}"
DATA_DIR="${DATA_DIR:-/var/lib/eero-dashboard}"
ENV_DIR="/etc/eero-dashboard"
ENV_FILE="${ENV_DIR}/eero-dashboard.env"
SERVICE_FILE="/etc/systemd/system/eero-dashboard.service"
SERVICE_USER="eero"
REPO_URL="${REPO_URL:-https://github.com/EnricoFlammini/Dashboard_EERO.git}"
REPO_BRANCH="${REPO_BRANCH:-main}"
PORT_GIVEN=0
[[ -n "${PORT:-}" ]] && PORT_GIVEN=1
PORT="${PORT:-8085}"

if [[ "${EUID}" -ne 0 ]]; then
  echo "ERROR: Run this script as root inside the LXC container." >&2
  exit 1
fi

valid_port() {
  [[ "$1" =~ ^[0-9]+$ ]] && (( 10#$1 >= 1 && 10#$1 <= 65535 ))
}

port_in_use() {
  if command -v ss >/dev/null 2>&1; then
    ss -Hltn "sport = :$1" 2>/dev/null | grep -q .
  else
    (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null
  fi
}

have_tty() {
  [[ -z "${EERO_NONINTERACTIVE:-}" ]] && { : </dev/tty; } 2>/dev/null
}

# First install only: PORT=<n> in the environment wins; otherwise ask on a terminal,
# proposing the first free port from 8085, or take that port when nobody can answer.
if [[ ! -f "$ENV_FILE" ]]; then
  if [[ "$PORT_GIVEN" -eq 1 ]]; then
    if ! valid_port "$PORT"; then
      echo "ERROR: PORT must be a number between 1 and 65535 (got '${PORT}')." >&2
      exit 1
    fi
    if port_in_use "$PORT"; then
      echo "ERROR: port ${PORT} is already in use in this container. Run again with another PORT=<n>." >&2
      exit 1
    fi
  else
    candidate="$PORT"
    while port_in_use "$candidate" && (( candidate < 65535 )); do
      candidate=$((candidate + 1))
    done
    [[ "$candidate" != "$PORT" ]] && echo "NOTE: port ${PORT} is already in use; proposing ${candidate}."
    PORT="$candidate"
    if have_tty; then
      while true; do
        read -r -p "Port for the dashboard web interface [${candidate}]: " answer </dev/tty || answer=""
        answer="${answer:-$candidate}"
        if ! valid_port "$answer"; then
          echo "  '${answer}' is not a valid port (1-65535)."
        elif port_in_use "$answer"; then
          echo "  Port ${answer} is already in use; choose another one."
        else
          PORT="$answer"
          break
        fi
      done
    fi
  fi
else
  PORT="$(grep -E '^PORT=' "$ENV_FILE" | tail -n 1 | cut -d= -f2 || true)"
  PORT="${PORT:-8085}"
fi

echo "[1/6] Installing minimal Debian runtime packages..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq --no-install-recommends \
  python3 \
  python3-venv \
  python3-pip \
  git \
  curl \
  ca-certificates \
  libjpeg62-turbo \
  zlib1g

echo "[2/6] Creating dedicated service user (${SERVICE_USER})..."
if ! id -u "$SERVICE_USER" >/dev/null 2>&1; then
  useradd --system --home-dir "$DATA_DIR" --shell /usr/sbin/nologin "$SERVICE_USER"
fi

echo "[3/6] Cloning Dashboard_EERO (${REPO_BRANCH}) into ${INSTALL_DIR}..."
if [[ -d "${INSTALL_DIR}/.git" ]]; then
  git -c safe.directory="$INSTALL_DIR" -C "$INSTALL_DIR" fetch --depth 1 origin "$REPO_BRANCH"
  git -c safe.directory="$INSTALL_DIR" -c core.fileMode=false -C "$INSTALL_DIR" checkout -B "$REPO_BRANCH" FETCH_HEAD
else
  git clone --depth 1 --branch "$REPO_BRANCH" "$REPO_URL" "$INSTALL_DIR"
fi

echo "[4/6] Building isolated Python virtualenv..."
if [[ ! -d "${INSTALL_DIR}/.venv" ]]; then
  python3 -m venv "${INSTALL_DIR}/.venv"
fi
"${INSTALL_DIR}/.venv/bin/pip" install --upgrade pip wheel >/dev/null
"${INSTALL_DIR}/.venv/bin/pip" install --no-cache-dir -r "${INSTALL_DIR}/requirements.txt" >/dev/null

echo "[5/6] Configuring persistent data and environment..."
mkdir -p "$DATA_DIR" "$ENV_DIR"
if [[ ! -f "$ENV_FILE" ]]; then
  cat >"$ENV_FILE" <<EOF
# eero Custom Dashboard LXC configuration
DATA_DIR=${DATA_DIR}
EERO_RUNTIME=systemd
PORT=${PORT}
TZ=UTC
POLL_INTERVAL=30
HISTORY_RETENTION_DAYS=30
SPEEDTEST_INTERVAL_HOURS=12
REQUIRE_LOCAL_AUTH=false
EOF
  chmod 0640 "$ENV_FILE"
  chown root:"$SERVICE_USER" "$ENV_FILE"
fi
chown -R "$SERVICE_USER":"$SERVICE_USER" "$INSTALL_DIR" "$DATA_DIR"

echo "[6/6] Installing and enabling systemd unit..."
if [[ -f "${INSTALL_DIR}/deploy/linux/eero-dashboard.service" ]]; then
  cp "${INSTALL_DIR}/deploy/linux/eero-dashboard.service" "$SERVICE_FILE"
else
  cat >"$SERVICE_FILE" <<EOF
[Unit]
Description=eero Custom Dashboard & Management Suite
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=${SERVICE_USER}
Group=${SERVICE_USER}
WorkingDirectory=${INSTALL_DIR}
EnvironmentFile=-${ENV_FILE}
ExecStart=/bin/sh -c 'exec ${INSTALL_DIR}/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port \${PORT:-8085} --workers 1 --log-level info'
Restart=on-failure
RestartSec=5
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
PrivateTmp=true
ReadWritePaths=${DATA_DIR}

[Install]
WantedBy=multi-user.target
EOF
fi

systemctl daemon-reload
systemctl enable --now eero-dashboard.service

echo "Done! eero Custom Dashboard is running at http://$(hostname -I | awk '{print $1}'):${PORT}"
echo "Data directory: ${DATA_DIR}"
echo "Config file:    ${ENV_FILE}"
echo "Logs:           journalctl -u eero-dashboard.service -f"
