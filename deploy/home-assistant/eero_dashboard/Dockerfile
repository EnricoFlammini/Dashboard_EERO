# The dashboard's own image plus the start script for Home Assistant.
# Pinned to 1.8.2 build 15: only its Python environment is used, the code comes from the app/ folder (see build-local.sh).
FROM enricoflammini/eero-dashboard:test@sha256:a86961175c615355798a90fb50366919b34859c2fa888a75522fed4df2f89659

COPY app/ /app/app/
COPY changelog.md BUILD_NUMBER /app/
COPY entrypoint.sh run.sh /app/
RUN chmod +x /app/entrypoint.sh /app/run.sh && chown -R appuser:appgroup /app

ENTRYPOINT ["/app/run.sh"]
