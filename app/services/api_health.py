"""
eero API call statistics: counts the outcome of every call to the eero cloud, per endpoint and day.

Shows which endpoint stopped working after a change on eero's side. IDs and MAC addresses are never
stored: "/2.2/networks/123/devices/aabb" is counted as "/networks/{id}/devices/{id}".
"""
import asyncio
import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional, Tuple
from urllib.parse import urlsplit

import httpx

from app.i18n import log_event
from app.services.db import db_service

logger = logging.getLogger(__name__)

FLUSH_SECONDS = 60
KEEP_DAYS = 90
# Consecutive refusals after which an endpoint that used to work is reported as failing
FAILING_AFTER = 3
OUTCOMES = ("ok", "rejected", "auth", "rate_limited", "server", "network")

_WORD = re.compile(r"[a-z]+(?:_[a-z]+)*|ipv6")
_HEX_ID = re.compile(r"[0-9a-f]{12,}")

EndpointKey = Tuple[str, str]


def normalize_endpoint(url: str) -> str:
    """Path without API version, query and IDs."""
    parts = [p for p in urlsplit(url).path.split("/") if p]
    if parts and re.fullmatch(r"\d+(\.\d+)?", parts[0]):
        parts = parts[1:]
    return "/" + "/".join(
        p if _WORD.fullmatch(p) and not _HEX_ID.fullmatch(p) else "{id}" for p in parts)


def classify(status: Optional[int]) -> str:
    """Outcome of a call; None means that no answer was received."""
    if status is None:
        return "network"
    if status < 400:
        return "ok"
    if status == 401:
        return "auth"
    if status == 429:
        return "rate_limited"
    return "server" if status >= 500 else "rejected"


class ApiHealth:
    def __init__(self):
        self._task: Optional[asyncio.Task] = None
        self._lock = asyncio.Lock()
        self._loaded = False
        self._pending: Dict[Tuple[str, str, str], Dict[str, int]] = {}
        self._endpoints: Dict[EndpointKey, Dict[str, Any]] = {}
        self._changed: set = set()

    async def start(self) -> None:
        if self._task:
            return
        await self._load()
        self._task = asyncio.create_task(self._loop())

    async def stop(self) -> None:
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None
        await self._safe_flush()

    async def _loop(self) -> None:
        while True:
            await asyncio.sleep(FLUSH_SECONDS)
            await self._safe_flush()

    async def _safe_flush(self) -> None:
        try:
            await self.flush()
        except Exception as e:
            logger.debug("eero API statistics not saved: %s", e)

    def record(self, method: str, url: str, status: Optional[int], error: str = "") -> None:
        """Counts one call. Synchronous and in memory: it must never slow down or break the call itself."""
        now = datetime.now(timezone.utc)
        key = (method.upper(), normalize_endpoint(url))
        outcome = classify(status)
        counts = self._pending.setdefault((now.date().isoformat(), *key), dict.fromkeys(OUTCOMES, 0))
        counts[outcome] += 1

        state = self._endpoints.setdefault(
            key, {"last_ok_at": None, "last_error_at": None, "last_error": None, "failures": 0})
        self._changed.add(key)
        if outcome == "ok":
            state.update(last_ok_at=now.isoformat(), failures=0)
            return
        state.update(last_error_at=now.isoformat(), last_error=f"HTTP {status}" if status else error)
        # An expired session, a rate limit or an outage say nothing about the endpoint itself
        if outcome == "rejected":
            state["failures"] += 1
            if state["failures"] == FAILING_AFTER and state["last_ok_at"]:
                log_event(logger, logging.WARNING, "log_ops.eero_endpoint_failing",
                          method=key[0], endpoint=key[1], error=state["last_error"])

    async def _load(self) -> None:
        if self._loaded:
            return
        async with db_service.get_connection() as db:
            cursor = await db.execute(
                "SELECT method, endpoint, last_ok_at, last_error_at, last_error, failures FROM eero_api_endpoints;")
            rows = await cursor.fetchall()
        for method, endpoint, ok_at, error_at, error, failures in rows:
            state = self._endpoints.setdefault(
                (method, endpoint), {"last_ok_at": None, "last_error_at": None, "last_error": None, "failures": 0})
            if state["last_ok_at"]:
                continue  # already answered since the start: the stored state is older
            state["last_ok_at"] = ok_at
            state["last_error_at"] = state["last_error_at"] or error_at
            state["last_error"] = state["last_error"] or error
            state["failures"] += failures
        self._loaded = True

    async def flush(self) -> None:
        async with self._lock:
            await self._load()
            pending, self._pending = self._pending, {}
            changed, self._changed = self._changed, set()
            if not pending:
                return
            columns = ", ".join(OUTCOMES)
            updates = ", ".join(f"{c} = {c} + excluded.{c}" for c in OUTCOMES)
            cutoff = (datetime.now(timezone.utc) - timedelta(days=KEEP_DAYS)).date().isoformat()
            try:
                async with db_service.get_connection() as db:
                    await db.executemany(
                        f"INSERT INTO eero_api_daily (day, method, endpoint, {columns}) "
                        f"VALUES (?, ?, ?, {', '.join('?' * len(OUTCOMES))}) "
                        f"ON CONFLICT(day, method, endpoint) DO UPDATE SET {updates};",
                        [(*key, *(counts[c] for c in OUTCOMES)) for key, counts in pending.items()])
                    await db.executemany(
                        "INSERT OR REPLACE INTO eero_api_endpoints "
                        "(method, endpoint, last_ok_at, last_error_at, last_error, failures) VALUES (?, ?, ?, ?, ?, ?);",
                        [(*key, s["last_ok_at"], s["last_error_at"], s["last_error"], s["failures"])
                         for key, s in ((k, self._endpoints[k]) for k in changed)])
                    await db.execute("DELETE FROM eero_api_daily WHERE day < ?;", (cutoff,))
                    await db.commit()
            except BaseException:
                # Not written: put the counts back so the next flush saves them
                for key, counts in pending.items():
                    current = self._pending.setdefault(key, dict.fromkeys(OUTCOMES, 0))
                    for c in OUTCOMES:
                        current[c] += counts[c]
                self._changed |= changed
                raise

    async def get_report(self, days: int = 7) -> Dict[str, Any]:
        await self.flush()
        since = (datetime.now(timezone.utc) - timedelta(days=days - 1)).date().isoformat()
        async with db_service.get_connection() as db:
            cursor = await db.execute(
                f"SELECT method, endpoint, {', '.join(f'SUM({c})' for c in OUTCOMES)} "
                "FROM eero_api_daily WHERE day >= ? GROUP BY method, endpoint;", (since,))
            rows = await cursor.fetchall()

        endpoints = []
        totals = dict.fromkeys(OUTCOMES, 0)
        for row in rows:
            counts = dict(zip(OUTCOMES, row[2:]))
            for c in OUTCOMES:
                totals[c] += counts[c]
            state = self._endpoints.get((row[0], row[1]), {})
            calls = sum(counts.values())
            endpoints.append({
                "method": row[0], "endpoint": row[1], "calls": calls, "errors": calls - counts["ok"], **counts,
                "last_ok_at": state.get("last_ok_at"), "last_error_at": state.get("last_error_at"),
                "last_error": state.get("last_error"), "status": self._status(state, counts),
            })
        order = {"failing": 0, "errors": 1, "unsupported": 2, "ok": 3}
        endpoints.sort(key=lambda e: (order[e["status"]], -e["errors"], e["endpoint"], e["method"]))
        calls = sum(totals.values())
        return {
            "period_days": days, "calls": calls, "errors": calls - totals["ok"], **totals,
            "failing_count": sum(e["status"] == "failing" for e in endpoints), "endpoints": endpoints,
        }

    @staticmethod
    def _status(state: Dict[str, Any], counts: Dict[str, int]) -> str:
        if state.get("last_ok_at") and state.get("failures", 0) >= FAILING_AFTER:
            return "failing"
        # The dashboard tries alternative paths: one that never worked is not a fault
        if not state.get("last_ok_at") and counts["rejected"]:
            return "unsupported"
        return "errors" if sum(counts.values()) > counts["ok"] else "ok"


api_health = ApiHealth()


class CountingClient(httpx.AsyncClient):
    """HTTP client for the eero cloud that reports the outcome of each call to api_health."""

    async def send(self, request: httpx.Request, **kwargs) -> httpx.Response:
        try:
            response = await super().send(request, **kwargs)
        except httpx.TransportError as e:
            api_health.record(request.method, str(request.url), None, type(e).__name__)
            raise
        api_health.record(request.method, str(request.url), response.status_code)
        return response
