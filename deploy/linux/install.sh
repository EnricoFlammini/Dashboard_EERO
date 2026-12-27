#!/usr/bin/env bash
set -euo pipefail

# Native Linux installer (systemd) for eero Custom Dashboard & Management Suite
# Supports Debian / Ubuntu / Raspberry Pi OS (apt-get) and Fedora / RHEL / Rocky / Alma (dnf/yum)

INSTALL_DIR="/opt/eero-dashboard"
DATA_DIR="/var/lib/eero-dashboard"
ENV_DIR="/etc/eero-dashboard"
ENV_FILE="${ENV_DIR}/eero-dashboard.env"
SERVICE_FILE="/etc/systemd/system/eero-dashboard.service"
SERVICE_USER="eero"
REPO_URL="${REPO_URL:-https://github.com/EnricoFlammini/Dashboard_EERO.git}"
REPO_BRANCH="main"
PORT="8085"
PORT_GIVEN=0
UPDATE_ONLY=0
NO_APPRISE=0

usage() {
  cat <<EOF
Usage: sudo bash install.sh [options]

Options:
  --branch <name>    Git branch or tag to install (default: main)
  --port <port>      TCP port for the dashboard (default: 8085). On a first install
                     without --port the installer asks for it, proposing the first
                     free port from 8085. With --update it changes the port of an
                     existing installation.
  --data-dir <path>  Persistent data directory (default: /var/lib/eero-dashboard)
  --update           Update an existing installation without overwriting config/data
  --no-apprise       Skip installing the optional apprise dependency
  -h, --help         Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --branch)
      REPO_BRANCH="${2:?missing value for --branch}"
      shift 2
      ;;
    --port)
      PORT="${2:?missing value for --port}"
      PORT_GIVEN=1
      shift 2
      ;;
    --data-dir)
      DATA_DIR="${2:?missing value for --data-dir}"
      shift 2
      ;;
    --update)
      UPDATE_ONLY=1
      shift
      ;;
    --no-apprise)
      NO_APPRISE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage
      exit 1
      ;;
  esac
done

if [[ "${EUID}" -ne 0 ]]; then
  echo "ERROR: Please run this installer as root (sudo bash install.sh)." >&2
  exit 1
fi

valid_port() {
  [[ "$1" =~ ^[0-9]+$ ]] && (( 10#$1 >= 1 && 10#$1 <= 65535 ))
}

# True when something already listens on the TCP port (another container, another service...).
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

# Picks the dashboard port on a first install: asks on a terminal (also under curl | bash),
# otherwise takes the first free port from the default.
choose_port() {
  local candidate="$PORT" answer
  while port_in_use "$candidate" && (( candidate < 65535 )); do
    candidate=$((candidate + 1))
  done
  if [[ "$candidate" != "$PORT" ]]; then
    echo "NOTE: port ${PORT} is already in use on this machine; proposing ${candidate}."
  fi
  if ! have_tty; then
    PORT="$candidate"
    return
  fi
  while true; do
    read -r -p "Port for the dashboard web interface [${candidate}]: " answer </dev/tty || answer=""
    answer="${answer:-$candidate}"
    if ! valid_port "$answer"; then
      echo "  '${answer}' is not a valid port (1-65535)."
    elif port_in_use "$answer"; then
      echo "  Port ${answer} is already in use; choose another one."
    else
      PORT="$answer"
      return
    fi
  done
}

if [[ "$PORT_GIVEN" -eq 1 ]] && ! valid_port "$PORT"; then
  echo "ERROR: --port must be a number between 1 and 65535 (got '${PORT}')." >&2
  exit 1
fi
CURRENT_PORT=""
if [[ -f "$ENV_FILE" ]]; then
  CURRENT_PORT="$(grep -E '^PORT=' "$ENV_FILE" | tail -n 1 | cut -d= -f2 || true)"
fi
if [[ ! -f "$ENV_FILE" ]]; then
  if [[ "$PORT_GIVEN" -eq 1 ]]; then
    if port_in_use "$PORT"; then
      echo "ERROR: port ${PORT} is already in use on this machine. Choose another one with --port." >&2
      exit 1
    fi
  else
    choose_port
  fi
elif [[ "$PORT_GIVEN" -eq 1 && "$PORT" != "$CURRENT_PORT" ]] && port_in_use "$PORT"; then
  echo "ERROR: port ${PORT} is already in use on this machine. Choose another one with --port." >&2
  exit 1
fi

install_packages() {
  if command -v apt-get >/dev/null 2>&1; then
    export DEBIAN_FRONTEND=noninteractive
    apt-get update -qq
    local jpeg_pkg="libjpeg62-turbo"
    if ! apt-cache show libjpeg62-turbo >/dev/null 2>&1; then
      jpeg_pkg="libjpeg-turbo8"
    fi
    apt-get install -y -qq --no-install-recommends \
      python3 python3-venv python3-pip git curl ca-certificates "$jpeg_pkg" zlib1g
  elif command -v dnf >/dev/null 2>&1; then
    dnf install -y -q python3 python3-pip git curl ca-certificates libjpeg-turbo zlib
  elif command -v yum >/dev/null 2>&1; then
    yum install -y -q python3 python3-pip git curl ca-certificates libjpeg-turbo zlib
  else
    echo "WARNING: Unsupported package manager; ensure python3, venv, pip, git, and curl are installed." >&2
  fi
}

if [[ "$UPDATE_ONLY" -eq 0 ]]; then
  echo "[1/6] Installing system prerequisites..."
  install_packages
else
  echo "[1/6] Update mode: skipping OS package installation."
fi

echo "[2/6] Ensuring system user '${SERVICE_USER}' exists..."
if ! id -u "$SERVICE_USER" >/dev/null 2>&1; then
  useradd --system --home-dir "$DATA_DIR" --shell /usr/sbin/nologin "$SERVICE_USER"
fi

if [[ -d "${INSTALL_DIR}/.git" ]]; then
  echo "[3/6] Updating source code (${REPO_BRANCH}) in ${INSTALL_DIR}..."
  if systemctl is-active --quiet eero-dashboard.service 2>/dev/null; then
    systemctl stop eero-dashboard.service
  fi
  git -c safe.directory="$INSTALL_DIR" -C "$INSTALL_DIR" fetch --depth 1 origin "$REPO_BRANCH"
  git -c safe.directory="$INSTALL_DIR" -c core.fileMode=false -C "$INSTALL_DIR" checkout -B "$REPO_BRANCH" FETCH_HEAD
else
  echo "[3/6] Cloning ${REPO_URL} (${REPO_BRANCH}) into ${INSTALL_DIR}..."
  git clone --depth 1 --branch "$REPO_BRANCH" "$REPO_URL" "$INSTALL_DIR"
fi
# Keep the helper scripts runnable directly (sudo .../install.sh --update), whatever mode git checked out.
chmod +x "${INSTALL_DIR}"/deploy/linux/*.sh 2>/dev/null || true

echo "[4/6] Preparing Python virtualenv in ${INSTALL_DIR}/.venv..."
if [[ ! -d "${INSTALL_DIR}/.venv" ]]; then
  python3 -m venv "${INSTALL_DIR}/.venv"
fi
"${INSTALL_DIR}/.venv/bin/pip" install --upgrade pip wheel >/dev/null
if [[ "$NO_APPRISE" -eq 1 ]]; then
  grep -v -i '^apprise' "${INSTALL_DIR}/requirements.txt" > /tmp/eero-reqs-no-apprise.txt
  "${INSTALL_DIR}/.venv/bin/pip" install --no-cache-dir -r /tmp/eero-reqs-no-apprise.txt >/dev/null
  rm -f /tmp/eero-reqs-no-apprise.txt
else
  "${INSTALL_DIR}/.venv/bin/pip" install --no-cache-dir -r "${INSTALL_DIR}/requirements.txt" >/dev/null
fi

echo "[5/6] Configuring ${DATA_DIR} and ${ENV_FILE}..."
mkdir -p "$DATA_DIR" "$ENV_DIR"
if [[ ! -f "$ENV_FILE" ]]; then
  if [[ -f "${INSTALL_DIR}/deploy/linux/eero-dashboard.env.example" ]]; then
    cp "${INSTALL_DIR}/deploy/linux/eero-dashboard.env.example" "$ENV_FILE"
    sed -i "s|^DATA_DIR=.*|DATA_DIR=${DATA_DIR}|" "$ENV_FILE"
    sed -i "s|^PORT=.*|PORT=${PORT}|" "$ENV_FILE"
  else
    cat >"$ENV_FILE" <<EOF
DATA_DIR=${DATA_DIR}
EERO_RUNTIME=systemd
PORT=${PORT}
TZ=UTC
EOF
  fi
  chmod 0640 "$ENV_FILE"
  chown root:"$SERVICE_USER" "$ENV_FILE"
elif [[ "$PORT_GIVEN" -eq 1 && "$PORT" != "$CURRENT_PORT" ]]; then
  echo "      Changing the dashboard port from ${CURRENT_PORT:-8085} to ${PORT}..."
  if grep -qE '^PORT=' "$ENV_FILE"; then
    sed -i "s|^PORT=.*|PORT=${PORT}|" "$ENV_FILE"
  else
    echo "PORT=${PORT}" >>"$ENV_FILE"
  fi
fi
chown -R "$SERVICE_USER":"$SERVICE_USER" "$INSTALL_DIR" "$DATA_DIR"

echo "[6/6] Installing and starting eero-dashboard.service..."
cp "${INSTALL_DIR}/deploy/linux/eero-dashboard.service" "$SERVICE_FILE"
if [[ "$DATA_DIR" != "/var/lib/eero-dashboard" ]]; then
  sed -i "s|^ReadWritePaths=.*|ReadWritePaths=${DATA_DIR}|" "$SERVICE_FILE"
fi
systemctl daemon-reload
systemctl enable eero-dashboard.service
systemctl restart eero-dashboard.service

# Read effective port from env file
EFFECTIVE_PORT="$(grep -E '^PORT=' "$ENV_FILE" | tail -n 1 | cut -d= -f2 || true)"
EFFECTIVE_PORT="${EFFECTIVE_PORT:-$PORT}"

echo "Waiting for health check on http://127.0.0.1:${EFFECTIVE_PORT}/api/health ..."
for _ in $(seq 1 15); do
  if curl -fsS "http://127.0.0.1:${EFFECTIVE_PORT}/api/health" >/dev/null 2>&1; then
    echo "SUCCESS: eero Custom Dashboard is healthy at http://$(hostname -I | awk '{print $1}'):${EFFECTIVE_PORT}"
    exit 0
  fi
  sleep 1
done

echo "WARNING: Service started, but /api/health did not respond within 15s."
echo "Inspect logs with: journalctl -u eero-dashboard.service -n 50 --no-pager"
