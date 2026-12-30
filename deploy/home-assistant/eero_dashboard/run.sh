#!/bin/sh
# Start script of the Home Assistant app (Issue #123): sets the environment, then runs the normal entrypoint.
set -e

export DATA_DIR=/data
export EERO_INGRESS_ONLY=true
export POLL_INTERVAL=30

option() {
    python -c 'import json, sys; print(str(json.load(open("/data/options.json")).get(sys.argv[1], "")).lower())' "$1"
}

if [ "$(option mqtt)" = "true" ]; then
    # Address and login of the broker (Mosquitto), handed out by the Supervisor
    if settings=$(curl -fsS -m 10 -H "Authorization: Bearer ${SUPERVISOR_TOKEN}" http://supervisor/services/mqtt); then
        eval "$(printf '%s' "$settings" | python -c '
import json, shlex, sys
mqtt = json.load(sys.stdin)["data"]
for name, key in (("HOST", "host"), ("PORT", "port")):
    print(f"export MQTT_BROKER_{name}={shlex.quote(str(mqtt[key]))}")
for name in ("username", "password"):
    print(f"export MQTT_{name.upper()}={shlex.quote(str(mqtt.get(name) or str()))}")
')"
        export MQTT_ENABLED=true
        echo "MQTT: using the broker of Home Assistant."
    else
        echo "MQTT: no broker found. Install and start the Mosquitto app, then restart this one."
    fi
fi

exec /app/entrypoint.sh uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1 --log-level info
