#!/bin/sh
set -e

# ==============================================================================
# eero Dashboard - Container Entrypoint
# Gestione trasparente e retrocompatibile dei permessi della directory dati.
# Se il container è avviato come root (default di Docker), adegua la proprietà
# della directory dati (DATA_DIR, /app/data se non impostata) a appuser (UID 10001) e cede i privilegi tramite su-exec.
# ==============================================================================

DATA="${DATA_DIR:-/app/data}"

if [ "$(id -u)" = "0" ]; then
    mkdir -p "$DATA"
    chown -R appuser:appgroup "$DATA" 2>/dev/null || true
    chmod -R 775 "$DATA" 2>/dev/null || true
    exec su-exec appuser "$@"
fi

# Se avviato già con utente non-root (es. docker run --user 10001)
exec "$@"
