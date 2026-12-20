"""
Compact status summary for homelab dashboards (Issue #116, part 2).

Homarr, Dashy, Glance, Homepage and similar dashboards poll one small JSON document to draw a
status tile. Everything here comes from the background poller's RAM cache and the last saved speed
test, so a poll never triggers an eero Cloud call and is cheap to run every few seconds.

Access follows the rest of the API: open when REQUIRE_LOCAL_AUTH is off, otherwise the caller needs a
local session (same rule as /metrics) and the view_topology permission.
"""
import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends

from app.routers.dependencies import require_widget_or_permission
from app.services.db import db_service
from app.services.poller import background_poller

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/widget", tags=["Homelab Widget"])

_ONLINE_STATES = ("online", "green", "active", "connected")


def _speedtest_block(test: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not test or not test.get("download_mbps"):
        return None
    return {
        "download_mbps": round(float(test.get("download_mbps") or 0), 2),
        "upload_mbps": round(float(test.get("upload_mbps") or 0), 2),
        "ping_ms": round(float(test.get("ping_ms") or 0), 1),
        "timestamp": test.get("timestamp"),
    }


def build_widget_summary(cached: Dict[str, Any], speedtests: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """Flattens the poller cache into the widget payload (pure, so it is unit-testable)."""
    network = cached.get("network") or {}
    devices = cached.get("devices") or []
    nodes = cached.get("eeros") or []

    connected = [d for d in devices if d.get("connected")]
    nodes_online = sum(1 for n in nodes if str(n.get("status") or "").lower() in _ONLINE_STATES)
    last_test = (speedtests or [None])[0] or network.get("speedtest")

    return {
        "status": "success",
        "network_name": network.get("name") or "",
        "internet": "online" if str(network.get("status") or "").lower() in _ONLINE_STATES else "offline",
        "cloud_status": cached.get("cloud_status") or "unknown",
        "data_stale": bool(cached.get("data_stale")),
        "health_score": cached.get("health_score", network.get("health_score")),
        "download_mbps": round(sum(float(d.get("download_rate_mbps") or 0) for d in connected), 2),
        "upload_mbps": round(sum(float(d.get("upload_rate_mbps") or 0) for d in connected), 2),
        "clients": {
            "connected": len(connected),
            "guests": sum(1 for d in connected if d.get("is_guest")),
            "known": len(devices),
        },
        "mesh": {
            "nodes_online": nodes_online,
            "nodes_total": len(nodes),
        },
        "last_speedtest": _speedtest_block(last_test),
        "updated_at": cached.get("last_successful_poll") or cached.get("last_poll_time"),
    }


@router.get("/summary", dependencies=[Depends(require_widget_or_permission("view_topology"))])
async def get_widget_summary():
    """Network status at a glance for Homarr / Dashy / Glance / Homepage widgets (Issue #116)."""
    try:
        speedtests = await db_service.get_speedtests(limit=1)
    except Exception as e:  # a missing/locked DB must not break the widget
        logger.debug("Widget summary: speedtest lookup failed: %s", e)
        speedtests = []
    return build_widget_summary(background_poller.get_cached_state(), speedtests)
