"""
Dependency Injection per autenticazione locale e controllo accessi RBAC (v1.6.0 Modulo 1).
Fornisce get_current_user, require_admin e require_permission(perm_key).
"""

import hmac
import logging
from typing import Any, Callable, Dict, Optional
from fastapi import Depends, HTTPException, Request, Response, status
from app.config import settings
from app.services.db import db_service
from app.i18n import log_event, tr

logger = logging.getLogger(__name__)


def _extract_token_from_request(request: Request) -> Optional[str]:
    """Estrae il token di sessione dall'header Authorization (Bearer), dai cookie o dai query params."""
    # 1. Header Authorization: Bearer <token>
    auth_header = request.headers.get("Authorization") or request.headers.get("authorization")
    if auth_header and auth_header.strip():
        parts = auth_header.strip().split()
        if len(parts) == 2 and parts[0].lower() == "bearer":
            return parts[1].strip()
        elif len(parts) == 1:
            return parts[0].strip()

    # 2. Cookie session_token
    cookie_token = request.cookies.get("session_token")
    if cookie_token and cookie_token.strip():
        return cookie_token.strip()

    # 3. Query param opzionale token
    query_token = request.query_params.get("token")
    if query_token and query_token.strip():
        return query_token.strip()

    return None


# Read-only endpoints accessible via WIDGET_TOKEN when REQUIRE_LOCAL_AUTH=true (Issue #116)
_WIDGET_TOKEN_ALLOWED_ROUTES = {
    ("GET", "/api/widget/summary"),
    ("GET", "/metrics"),
    ("GET", "/api/metrics/prometheus"),
    ("GET", "/api/metrics/export"),
}


def is_valid_widget_token_request(request: Request) -> bool:
    """Returns True iff WIDGET_TOKEN is configured, route is allowlisted, and the supplied token matches."""
    configured = str(getattr(settings, "widget_token", "") or "").strip()
    if not configured:
        return False
    if (request.method, request.url.path) not in _WIDGET_TOKEN_ALLOWED_ROUTES:
        return False
    candidate = (request.headers.get("X-Widget-Token") or "").strip() or _extract_token_from_request(request)
    if not candidate:
        return False
    return hmac.compare_digest(candidate.encode("utf-8"), configured.encode("utf-8"))


def _token_is_cookie_only(request: Request) -> bool:
    """True when the session token came from the session_token cookie alone (no Authorization header, no ?token=)."""
    auth_header = request.headers.get("Authorization") or ""
    query_token = request.query_params.get("token") or ""
    return not auth_header.strip() and not query_token.strip() and bool((request.cookies.get("session_token") or "").strip())


async def get_current_user_optional(request: Request) -> Optional[Dict[str, Any]]:
    """Restituisce l'utente autenticato se è presente una sessione valida, altrimenti None."""
    token = _extract_token_from_request(request)
    if not token:
        return None
    
    user = await db_service.get_user_by_session_token(token)
    if not user:
        return None
    await _renew_session_in_use(request, token)
    return user


async def _renew_session_in_use(request: Request, token: str) -> None:
    """Keeps a session alive while the dashboard is used (Issue #198); never makes the request fail."""
    try:
        seconds_left = await db_service.renew_user_session(token)
    except Exception as e:
        logger.warning("Could not renew the local session: %s", e)
        return
    # The browser drops the "remember me" cookie on its own date, so it has to be sent again as well
    if seconds_left and request.cookies.get("session_token") == token:
        request.state.renewed_session = (token, seconds_left)


async def get_current_user(
    request: Request,
    user: Optional[Dict[str, Any]] = Depends(get_current_user_optional)
) -> Dict[str, Any]:
    """Richiede obbligatoriamente un utente autenticato con sessione valida (HTTP 401 se assente)."""
    if not user:
        token = _extract_token_from_request(request)
        detail = tr("common.session_invalid") if token else tr("common.auth_required")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


async def require_admin(
    user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:
    """Richiede privilegi di superamministratore (is_admin=True), bloccando con HTTP 403 Forbidden."""
    if not user.get("is_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=tr("common.admin_only")
        )
    return user


def require_permission(perm_key: str) -> Callable:
    """
    Dependency injection factory per la protezione granulare delle rotte operative.
    - Se l'utente è un amministratore (is_admin=True), l'operazione è sempre consentita.
    - Se l'utente possiede il permesso perm_key, l'operazione è consentita.
    - Se l'utente non possiede il permesso richiesto, blocca tassativamente con HTTP 403 Forbidden.
    - Se è stato fornito un token non valido/scaduto, solleva HTTP 401, tranne quando
      arriva solo dal cookie session_token e require_local_auth è disattivato: il cookie
      scaduto viene rimosso e la richiesta prosegue come se non ci fosse alcun token.
    - Se la richiesta non include un token:
        - Se require_local_auth è abilitato da env, solleva HTTP 401.
        - Altrimenti consente l'operazione in modalità legacy/unauthenticated.
    """
    async def _dependency(
        request: Request,
        response: Response,
        user: Optional[Dict[str, Any]] = Depends(get_current_user_optional)
    ) -> Optional[Dict[str, Any]]:
        raw_token = _extract_token_from_request(request)

        # A stale session_token cookie (expired session, or one left behind by an
        # earlier login) must not lock a browser out of a dashboard that does not
        # require login: plain fetch() calls carry only the cookie, so every data
        # call would get 401 while the header-authenticated /me still says
        # "logged in", and the pages render empty. Drop the cookie and carry on
        # as an anonymous request, exactly as if it had not been sent.
        if (
            raw_token
            and not user
            and _token_is_cookie_only(request)
            and not getattr(settings, "require_local_auth", False)
        ):
            response.delete_cookie(key="session_token")
            raw_token = None

        # Token fornito ma non valido o scaduto
        if raw_token and not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=tr("common.session_invalid"),
                headers={"WWW-Authenticate": "Bearer"},
            )

        if user:
            # Superadmin bypass
            if user.get("is_admin"):
                return user
            if perm_key == "__admin__":
                log_event(
                    logger, logging.WARNING, "log_system.permission_denied",
                    username=user.get('username'), permission=perm_key,
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=tr("common.admin_only")
                )
            
            perms = set(user.get("permissions") or [])
            alias_map = {
                "action_pause_devices": {"action_pause_devices", "action_manage_schedules"},
                "action_manage_schedules": {"action_manage_schedules", "action_pause_devices"},
                "view_clients": {"view_clients", "view_devices"},
                "view_devices": {"view_devices", "view_clients"},
                "view_analytics": {"view_analytics", "view_speedtest"},
                "view_speedtest": {"view_speedtest", "view_analytics"},
                "view_dns_sync": {"view_dns_sync", "action_sync_dns"},
                "view_profiles": {"view_profiles", "action_manage_profiles"},
                "view_rules": {"view_rules", "action_manage_rules"},
                "view_guest_wifi": {"view_guest_wifi", "action_toggle_guest"},
            }
            allowed_keys = alias_map.get(perm_key, {perm_key})
            if perms.intersection(allowed_keys) or "*" in perms:
                return user
            
            log_event(
                logger, logging.WARNING, "log_system.permission_denied",
                username=user.get('username'), permission=perm_key,
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=tr("common.permission_denied", permission=perm_key)
            )

        # Nessun token fornito
        if getattr(settings, "require_local_auth", False):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=tr("common.auth_required_operation"),
                headers={"WWW-Authenticate": "Bearer"},
            )

        return None

    return _dependency


def require_widget_or_permission(perm_key: str) -> Callable:
    """Allows read-only access via valid WIDGET_TOKEN on allowlisted routes, else delegates to require_permission."""
    perm_dep = require_permission(perm_key)

    async def _dependency(request: Request, response: Response) -> Optional[Dict[str, Any]]:
        if is_valid_widget_token_request(request):
            return {"username": "widget_token", "is_admin": False, "permissions": [perm_key], "is_widget_token": True}
        user = await get_current_user_optional(request)
        return await perm_dep(request, response, user)

    return _dependency
