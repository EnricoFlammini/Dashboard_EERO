"""Per-launch token gate for the native desktop shells (Issue #127).

A desktop shell starts the backend on 127.0.0.1 and generates a random token for
that launch, passed in the ``EERO_DESKTOP_TOKEN`` environment variable. Any other
process on the machine can reach the loopback port, so while the variable is set
every request must prove it came from the shell:

- ``X-Desktop-Token`` header (API clients, the shell's own calls), or
- ``eero_desktop_token`` cookie (the webview after its first page load), or
- ``?desktop_token=`` on a GET: the token is moved into the cookie and the browser
  is redirected to the same URL without it, so it never stays in the address bar.

``GET /api/health`` stays public so the shell can wait for readiness and Docker-style
probes keep working. With the variable unset (containers, source runs) the gate does nothing.
"""

import hmac
import os
from urllib.parse import parse_qsl, urlencode

from fastapi import Request
from fastapi.responses import JSONResponse, RedirectResponse

TOKEN_ENV = "EERO_DESKTOP_TOKEN"
TOKEN_HEADER = "x-desktop-token"
TOKEN_COOKIE = "eero_desktop_token"
TOKEN_QUERY = "desktop_token"

_PUBLIC_ROUTES = {("GET", "/api/health")}


def expected_token() -> str:
    """Returns the active launch token, or an empty string when the gate is off."""
    return os.environ.get(TOKEN_ENV, "").strip()


def _matches(candidate: str | None, expected: str) -> bool:
    """Constant-time comparison, so a local attacker cannot guess the token byte by byte."""
    return bool(candidate) and hmac.compare_digest(candidate.encode(), expected.encode())


async def enforce_desktop_token(request: Request, call_next):
    """Rejects requests that do not carry the per-launch token while the gate is on."""
    expected = expected_token()
    if not expected or (request.method, request.url.path) in _PUBLIC_ROUTES:
        return await call_next(request)

    if _matches(request.headers.get(TOKEN_HEADER), expected) or _matches(request.cookies.get(TOKEN_COOKIE), expected):
        return await call_next(request)

    if request.method == "GET":
        pairs = parse_qsl(request.url.query, keep_blank_values=True)
        supplied = next((value for key, value in pairs if key == TOKEN_QUERY), None)
        if _matches(supplied, expected):
            remaining = urlencode([(key, value) for key, value in pairs if key != TOKEN_QUERY])
            target = request.url.path + (f"?{remaining}" if remaining else "")
            response = RedirectResponse(target, status_code=303)
            # Strict + HttpOnly: page scripts cannot read it and other sites cannot ride it.
            response.set_cookie(TOKEN_COOKIE, expected, httponly=True, samesite="strict", path="/")
            return response

    return JSONResponse(status_code=403, content={"detail": "Desktop token required"})
