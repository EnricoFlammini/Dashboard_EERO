import asyncio
import json
import logging
import os
import re
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import i18n
from app.i18n import log_event
from app.config import settings
from app.services.updater import updater_service
from app.services.demo_i18n import is_demo_source_language, localize_demo_payload
from app.routers.dependencies import (
    get_current_user_optional,
    is_valid_widget_token_request,
    require_permission,
    require_widget_or_permission,
)
from app.routers import (
    analytics, auth, automations, devices, local_auth, logs, manual,
    metrics, network, profiles, schedules, speedtest, system, users, widget
)
from app.services.db import db_service
from app.services.desktop_token import enforce_desktop_token
from app.services.maintenance import STAGE_STARTING, STAGE_STARTUP_FAILED, maintenance_state
from app.services.eero_client import eero_client
from app.services.poller import background_poller
from app.services.dns_cache import enable_dns_cache, disable_dns_cache

# Configurazione Logging
logging.basicConfig(
    level=logging.INFO if not settings.debug else logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("eero_dashboard")


async def _start_services():
    """Database, logging, eero session and background workers, in dependency order."""
    # 1. Inizializzazione Database SQLite
    await db_service.init_db()

    # 1.0 System/alert language for messages produced outside of HTTP requests.
    # DASHBOARD_LANG is the default; a language saved from the UI takes precedence.
    from app.services.notifications import notification_service
    saved_lang = await db_service.get_setting("system_language", None)
    i18n.set_system_language(await notification_service.get_language())
    log_event(
        logger, logging.INFO, "log_system.language_resolved",
        language=i18n.get_system_language(), env_lang=settings.dashboard_lang, saved=saved_lang or "none",
    )

    # 1.1 Inizializzazione Log Service & SQLite Logger (v1.6.0 Module 4)
    from app.services.log_service import log_service
    await log_service.start()

    # 2. Caricamento Sessione eero
    eero_client.load_session()

    # 3. Avvio Poller Asincrono in Background
    await background_poller.start()

    # 4. Avvio Retention Worker di Compattazione & Tiering (v1.6.0 Module 2)
    from app.services.retention_worker import retention_worker
    await retention_worker.start()

    # 5. Avvio Servizio MQTT & Home Assistant Discovery (v1.6.0 Module 4)
    from app.services.mqtt_client import mqtt_service
    await mqtt_service.start()

    # 6. Pre-import Apprise in background when the channel is configured (first alert without import latency)
    notification_service.schedule_apprise_warm_up()

    # 7. Internet outage log, based on local checks (Issue #163)
    from app.services.outage_monitor import outage_monitor
    await outage_monitor.start()

    # 8. Statistics of the calls to the eero cloud
    from app.services.api_health import api_health
    await api_health.start()

    # 9. Close an in-app update requested before this restart (Issue #121)
    try:
        await updater_service.finalize_pending_update()
    except Exception:
        logger.warning("Could not finalize pending update status", exc_info=True)


# A normal startup finishes inside this window, exactly as before. A slower one (SQLite auto-repair,
# long migrations) keeps running in the background while the API reports maintenance (Issue #117).
STARTUP_GRACE_SECONDS = 3.0


async def _run_startup():
    with maintenance_state.stage_scope(STAGE_STARTING):
        await _start_services()


def _on_background_startup_done(task: asyncio.Task) -> None:
    if task.cancelled() or task.exception() is None:
        return
    logger.error("Application startup failed", exc_info=task.exception())
    # Keep the API gated: the UI shows the failure instead of a half-initialised dashboard.
    maintenance_state.begin(STAGE_STARTUP_FAILED)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestione ciclo di vita dell'applicazione: avvio database e poller in background."""
    logger.info("=" * 60)
    log_event(logger, logging.INFO, "log_system.app_starting", app_name=settings.app_name, version=settings.app_version)
    log_event(logger, logging.INFO, "log_system.data_directory", path=settings.data_path.resolve())
    logger.info("=" * 60)

    # 0. Attivazione In-Memory DNS Caching & Custom/Split DNS (Issue #24, Issue #98)
    enable_dns_cache(
        ttl_seconds=300,
        custom_servers=settings.custom_dns_servers,
        custom_domains=settings.custom_dns_domains,
    )

    startup = asyncio.create_task(_run_startup())
    await asyncio.wait({startup}, timeout=STARTUP_GRACE_SECONDS)
    if startup.done():
        startup.result()  # a fast failure still aborts the app, as before
    else:
        logger.warning("Startup is still running (database housekeeping); serving the maintenance page until it completes.")
        startup.add_done_callback(_on_background_startup_done)

    yield

    if not startup.done():
        startup.cancel()
        try:
            await startup
        except asyncio.CancelledError:
            pass

    # Chiusura pulita dei processi in background
    from app.services.log_service import log_service
    from app.services.api_health import api_health
    from app.services.mqtt_client import mqtt_service
    from app.services.outage_monitor import outage_monitor
    from app.services.retention_worker import retention_worker
    log_event(logger, logging.INFO, "log_system.shutdown_started")
    await outage_monitor.stop()
    await mqtt_service.stop()
    await retention_worker.stop()
    await background_poller.stop()
    await eero_client.close()
    await api_health.stop()
    disable_dns_cache()
    await log_service.stop()
    log_event(logger, logging.INFO, "log_system.shutdown_completed")


# Inizializzazione FastAPI
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Self-Hosted Management Suite, Bandwidth Historian & Built-in User Manual for Amazon eero",
    lifespan=lifespan,
    # Swagger UI / ReDoc / schema OpenAPI solo con API_DOCS=true: le API non hanno autenticazione
    docs_url="/docs" if settings.api_docs else None,
    redoc_url="/redoc" if settings.api_docs else None,
    openapi_url="/openapi.json" if settings.api_docs else None,
)

# Configurazione Middleware CORS
# La SPA è servita dalla stessa origine delle API: il CORS serve solo per origini esterne elencate in
# CORS_ORIGINS (es. "http://homeassistant.local:8123"). Con allow_origins=["*"] qualsiasi sito aperto
# nel browser poteva leggere e modificare le API della dashboard. "*" resta possibile ma sconsigliato.
cors_origins = [origin.strip().rstrip("/").lower() for origin in settings.cors_origins.split(",") if origin.strip()]
if cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


def _is_cross_origin_write(request: Request) -> bool:
    """True se una richiesta di modifica arriva da una pagina di un'altra origine (CSRF).

    Stessa logica di CrossOriginProtection di Go: Sec-Fetch-Site quando il browser lo invia (solo HTTPS e
    localhost), altrimenti confronto tra Origin e Host. Le richieste senza Origin (curl, Home Assistant REST,
    script) non provengono da una pagina web e restano consentite.
    """
    origin = request.headers.get("origin")
    if origin and ("*" in cors_origins or origin.rstrip("/").lower() in cors_origins):
        return False
    sec_fetch_site = request.headers.get("sec-fetch-site")
    if sec_fetch_site is not None:
        return sec_fetch_site not in ("same-origin", "none")
    if origin is None:
        return False
    if origin == "null":
        return True
    host = request.headers.get("x-forwarded-host") or request.headers.get("host") or ""
    return urlsplit(origin).netloc.lower() != host.split(",")[0].strip().lower()


_BASE_PATH_RE = re.compile(r"(?:/[A-Za-z0-9_-][A-Za-z0-9._~-]*)+")


def get_base_path(request: Request) -> str:
    """
    Sub-path added by Home Assistant Ingress or another reverse proxy (Issue #123), "" when served at the root.

    The value ends up in the page's script and stylesheet URLs, so only plain path segments are accepted:
    "//host" or a path with quotes would load code from elsewhere.
    """
    # Home Assistant replaces X-Ingress-Path with X-Forwarded-Prefix: same value, never to be combined
    headers = request.headers
    path = (headers.get("x-forwarded-prefix") or headers.get("x-ingress-path") or "").rstrip("/")
    return path if _BASE_PATH_RE.fullmatch(path) else ""


# Address from which Home Assistant forwards Ingress requests, after checking the user's login
_HA_INGRESS_IP = "172.30.32.2"


@app.middleware("http")
async def restrict_to_ha_ingress(request: Request, call_next):
    """In the Home Assistant app (EERO_INGRESS_ONLY=true) other apps on the internal network are refused (Issue #123)."""
    if os.getenv("EERO_INGRESS_ONLY", "").lower() == "true":
        host = request.client.host if request.client else ""
        if host not in (_HA_INGRESS_IP, "127.0.0.1"):  # 127.0.0.1: the container's own healthcheck
            return JSONResponse(status_code=403, content={"detail": "Open the dashboard from Home Assistant"})
    return await call_next(request)


# A CSP frame-ancestors source: *, a scheme (https:), or a host with optional scheme, *. wildcard and port.
# Paths, quotes other than 'self', and separators are rejected so a value can never inject other directives.
_FRAME_SOURCE_RE = re.compile(
    r"^(?:\*|'self'|https?:|(?:https?://)?(?:\*\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*(?::(?:\d{1,5}|\*))?)$",
    re.IGNORECASE,
)


def build_frame_ancestors_policy(raw: str) -> tuple[str | None, list[str]]:
    """
    Builds the CSP frame-ancestors directive from FRAME_ANCESTORS (Issue #116).

    Returns (policy, rejected): policy is None when no extra origin is configured, meaning the
    default same-origin-only framing applies; rejected lists the entries that are not valid sources.
    """
    sources: list[str] = ["'self'"]
    rejected: list[str] = []
    for token in re.split(r"[,\s]+", raw or ""):
        token = token.strip().rstrip("/")
        if not token:
            continue
        if not _FRAME_SOURCE_RE.match(token):
            rejected.append(token)
            continue
        if token.lower() not in (s.lower() for s in sources):
            sources.append(token)
    if len(sources) == 1:
        return None, rejected
    return "frame-ancestors " + " ".join(sources), rejected


FRAME_ANCESTORS_POLICY, _rejected_frame_ancestors = build_frame_ancestors_policy(settings.frame_ancestors)
if _rejected_frame_ancestors:
    logger.warning(
        "FRAME_ANCESTORS: ignoring invalid entries %s (expected origins such as https://homarr.home.lan "
        "or http://192.168.1.10:7575).",
        ", ".join(_rejected_frame_ancestors),
    )


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Aggiunge header HTTP di sicurezza difensivi raccomandati da OWASP."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    if FRAME_ANCESTORS_POLICY:
        # X-Frame-Options cannot list other origins, so embedding (Homarr, Dashy, Glance...) uses
        # CSP frame-ancestors instead; framing stays limited to this origin plus FRAME_ANCESTORS.
        response.headers["Content-Security-Policy"] = FRAME_ANCESTORS_POLICY
    else:
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
    return response


@app.middleware("http")
async def block_cross_origin_writes(request: Request, call_next):
    """Rifiuta POST/PUT/PATCH/DELETE inviati da pagine di altri siti: le POST senza body non passano dal preflight CORS."""
    if request.method in ("POST", "PUT", "PATCH", "DELETE") and _is_cross_origin_write(request):
        return JSONResponse(status_code=403, content={"detail": i18n.tr("common.cross_origin_blocked")})
    return await call_next(request)


@app.middleware("http")
async def localize_demo_payloads(request: Request, call_next):
    """
    Demo Mode only: translates the simulator's sample names (nodes, devices, profiles) in JSON API
    responses for readers of any language other than the simulator's own (DEMO_SOURCE_LANGUAGE in
    demo_i18n); those readers receive the English names. Live-network responses pass through untouched.
    """
    response = await call_next(request)
    if not request.url.path.startswith("/api/") or not eero_client.is_demo_mode:
        return response
    lang = i18n.normalize_language(request.headers.get("x-dashboard-lang") or request.headers.get("accept-language")) or i18n.get_system_language()
    if is_demo_source_language(lang) or not response.headers.get("content-type", "").startswith("application/json"):
        return response
    body = b"".join([chunk async for chunk in response.body_iterator])
    try:
        payload = json.loads(body)
    except ValueError:
        return Response(content=body, status_code=response.status_code, headers=dict(response.headers), media_type=response.media_type)
    localized = json.dumps(localize_demo_payload(payload, lang), ensure_ascii=False).encode("utf-8")
    headers = {k: v for k, v in response.headers.items() if k.lower() != "content-length"}
    return Response(content=localized, status_code=response.status_code, headers=headers, media_type="application/json")


@app.middleware("http")
async def bind_request_language(request: Request, call_next):
    """Binds the caller's UI language so API messages come back in that language."""
    lang = request.headers.get("x-dashboard-lang") or request.headers.get("accept-language")
    token = i18n.set_request_language(lang)
    try:
        return await call_next(request)
    finally:
        i18n.reset_request_language(token)


_LOCAL_AUTH_PUBLIC_ROUTES = {
    ("GET", "/api/health"),
    ("GET", "/api/auth/local/status"),
    ("POST", "/api/auth/local/setup"),
    ("POST", "/api/auth/local/login"),
    ("POST", "/api/auth/local/logout"),
    ("GET", "/api/system/language"),
}


@app.middleware("http")
async def enforce_local_auth(request: Request, call_next):
    """
    When REQUIRE_LOCAL_AUTH=true, enforces a valid authenticated user session
    for every /api/* route and /metrics except the explicit public allowlist.
    """
    if getattr(settings, "require_local_auth", False):
        path = request.url.path
        if (path.startswith("/api/") or path == "/metrics") and (request.method, path) not in _LOCAL_AUTH_PUBLIC_ROUTES:
            if is_valid_widget_token_request(request):
                return await call_next(request)
            user = await get_current_user_optional(request)
            if not user:
                return JSONResponse(
                    status_code=401,
                    content={"detail": i18n.tr("common.auth_required_operation")},
                    headers={"WWW-Authenticate": "Bearer"},
                )
    return await call_next(request)


@app.middleware("http")
async def refresh_session_cookie(request: Request, call_next):
    """Sends the session cookie again when the session behind it was extended (Issue #198)."""
    response = await call_next(request)
    renewed = getattr(request.state, "renewed_session", None)
    # Login and logout set or clear the cookie themselves
    if renewed and "session_token=" not in response.headers.get("set-cookie", ""):
        token, seconds_left = renewed
        # Sessions without "remember me" last a day at most: their cookie must still end with the browser
        if seconds_left > 24 * 3600:
            is_https = request.url.scheme == "https" or request.headers.get("x-forwarded-proto", "").lower() == "https"
            response.set_cookie(
                key="session_token", value=token, max_age=seconds_left,
                httponly=True, samesite="lax", secure=is_https,
            )
    return response


@app.middleware("http")
async def gate_api_during_maintenance(request: Request, call_next):
    """While startup or a database repair is running, answers API calls with 503 so the UI can show its maintenance overlay (Issue #117)."""
    path = request.url.path
    if maintenance_state.active and (path.startswith("/api/") or path == "/metrics") and path != "/api/health":
        return JSONResponse(
            status_code=503,
            content={
                "status": "maintenance",
                # This middleware runs before bind_request_language, so the language is read here.
                "detail": i18n.tr(
                    "common.maintenance_in_progress",
                    request.headers.get("x-dashboard-lang") or request.headers.get("accept-language"),
                ),
                "maintenance": maintenance_state.snapshot(),
            },
            headers={"Retry-After": "2", "X-Dashboard-Maintenance": maintenance_state.stage or ""},
        )
    return await call_next(request)


# Registered last so it runs first: with EERO_DESKTOP_TOKEN set (desktop shells) nothing else
# is reachable on the loopback port without the per-launch token. No-op everywhere else.
app.middleware("http")(enforce_desktop_token)


# Definizione Percorsi Static e Template (supporta bundle PyInstaller sys._MEIPASS)
from app.paths import get_app_dir, get_static_dir, get_templates_dir, is_frozen_bundle

BASE_DIR = get_app_dir()
STATIC_DIR = get_static_dir()
TEMPLATES_DIR = get_templates_dir()

if not is_frozen_bundle():
    STATIC_DIR.mkdir(parents=True, exist_ok=True)
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# Registrazione Router API
app.include_router(auth.router)
app.include_router(local_auth.router)
app.include_router(users.router)
app.include_router(network.router)
app.include_router(devices.router)
app.include_router(profiles.router)
app.include_router(metrics.router)
app.include_router(speedtest.router)
app.include_router(automations.router)
app.include_router(schedules.router)
app.include_router(manual.router)
app.include_router(system.router)
app.include_router(logs.router)
app.include_router(analytics.router)
app.include_router(widget.router)


@app.get("/api/health")
async def healthcheck():
    """Endpoint di controllo salute per Docker Healthcheck."""
    payload = {
        "status": "healthy",
        "version": settings.app_version,
        "build_number": settings.build_number,
        "full_version": settings.full_version,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "is_authenticated": eero_client.is_authenticated,
        "demo_mode": settings.demo_mode or (bool(eero_client.user_token) and eero_client.user_token.startswith("demo_")),
    }
    if maintenance_state.active:
        # Still HTTP 200 during housekeeping, so the Docker healthcheck does not restart a container mid-repair;
        # a failed startup answers 503 and the container turns unhealthy.
        payload["status"] = "error" if maintenance_state.failed else "maintenance"
        payload["maintenance"] = maintenance_state.snapshot()
        if maintenance_state.failed:
            return JSONResponse(status_code=503, content=payload)
    return payload


@app.get("/api/diagnostics/iot-anomalies", dependencies=[Depends(require_permission("view_topology"))])
async def get_iot_night_anomalies_root_alias(limit: int = 50, days: int = 7):
    """Alias diretto per l'interrogazione delle anomalie IoT notturne."""
    from app.routers.network import get_iot_night_anomalies
    return await get_iot_night_anomalies(limit=limit, days=days)


@app.get("/metrics", dependencies=[Depends(require_widget_or_permission("view_topology"))])
async def prometheus_metrics_root():
    """Endpoint standard Prometheus / OpenMetrics per lo scraping dei dati di telemetria."""
    from app.routers.metrics import generate_prometheus_metrics
    content = await generate_prometheus_metrics()
    return Response(content=content, media_type="text/plain; version=0.0.4; charset=utf-8")


@app.get("/kiosk", response_class=HTMLResponse)
@app.get("/widget", response_class=HTMLResponse)
async def kiosk_page(request: Request):
    """Serve the ultra-lightweight Kiosk / Wall-Display / iFrame widget view (Issue #116)."""
    return templates.TemplateResponse(
        request=request,
        name="kiosk.html",
        context={
            "base_path": get_base_path(request),
            "app_name": settings.app_name,
            "app_version": settings.app_version,
            "build_number": settings.build_number,
            "full_version": settings.full_version,
            "default_language": i18n.get_system_language(),
            "supported_languages": list(i18n.SUPPORTED_LANGUAGES),
        },
    )


@app.get("/settings/updates", response_class=HTMLResponse)
@app.get("/settings/export", response_class=HTMLResponse)
@app.get("/settings/backup", response_class=HTMLResponse)
@app.get("/settings/users", response_class=HTMLResponse)
@app.get("/settings/controls", response_class=HTMLResponse)
@app.get("/settings", response_class=HTMLResponse)
@app.get("/export", response_class=HTMLResponse)
@app.get("/quality-analytics", response_class=HTMLResponse)
@app.get("/guests", response_class=HTMLResponse)
@app.get("/eero-news", response_class=HTMLResponse)
@app.get("/news", response_class=HTMLResponse)
@app.get("/manual", response_class=HTMLResponse)
@app.get("/automations", response_class=HTMLResponse)
@app.get("/analytics", response_class=HTMLResponse)
@app.get("/speedtest", response_class=HTMLResponse)
@app.get("/profiles", response_class=HTMLResponse)
@app.get("/devices", response_class=HTMLResponse)
@app.get("/dashboard", response_class=HTMLResponse)
@app.get("/", response_class=HTMLResponse)
async def index_page(request: Request):
    """Serve la Single Page Application (SPA) della Dashboard."""
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "base_path": get_base_path(request),
            "app_name": settings.app_name,
            "app_version": settings.app_version,
            "build_number": settings.build_number,
            "full_version": settings.full_version,
            "default_language": i18n.get_system_language(),
            "supported_languages": list(i18n.SUPPORTED_LANGUAGES),
            # Stato iniziale locale (nessuna chiamata cloud): evita il flash del modale di login al refresh
            "initial_authenticated": eero_client.is_authenticated,
        }
    )
