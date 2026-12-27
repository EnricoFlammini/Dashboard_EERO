"""Internet outage log based on local checks only (Issue #163).

The dashboard opens a TCP connection to a few well-known public addresses. When none answers, the outage is
written to SQLite with its start, end and cause. No eero API is involved, so the log keeps working when the
eero cloud is down, and an eero cloud problem is never recorded as an Internet outage.
"""
import asyncio
import logging
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

from app.config import settings
from app.i18n import log_event
from app.services.db import db_service

logger = logging.getLogger(__name__)

DEFAULT_TARGETS = "1.1.1.1:443,8.8.8.8:443,9.9.9.9:443"
CONNECT_TIMEOUT = 4.0
CHECK_INTERVAL = 30.0        # while the Internet works
DOWN_CHECK_INTERVAL = 10.0   # during an outage, for a precise end time
CONFIRM_INTERVAL = 5.0       # between the first failed check and the confirmation
CONFIRMATIONS = 2            # failed checks in a row that make an outage
FLUSH_SECONDS = 300.0        # monitored time is written this often, to spare SD cards
MAX_COUNTED_GAP = 120.0      # a longer pause (suspended host) is not monitored time
GATEWAY_PORTS = (53, 80, 443)

CAUSE_INTERNET = "internet"
CAUSE_LOCAL = "local_network"


def parse_targets(value: str) -> List[Tuple[str, int]]:
    """Reads "ip:port, ip" into pairs (port 443 when missing). Empty means the defaults, "off" disables the log."""
    value = (value or "").strip()
    if value.lower() in ("off", "false", "none", "0"):
        return []
    targets: List[Tuple[str, int]] = []
    for item in (value or DEFAULT_TARGETS).split(","):
        item = item.strip()
        if not item:
            continue
        host, port = item, "443"
        if item.startswith("["):                      # [ipv6]:port
            host, _, rest = item[1:].partition("]")
            port = rest.lstrip(":") or "443"
        elif item.count(":") == 1:
            host, port = item.split(":")
        if host and port.isdigit() and 0 < int(port) < 65536:
            targets.append((host, int(port)))
        else:
            logger.warning("OUTAGE_CHECK_TARGETS: ignoring invalid entry %r", item)
    return targets


async def _connects(host: str, port: int, refused_is_ok: bool = False) -> bool:
    try:
        _, writer = await asyncio.wait_for(asyncio.open_connection(host, port), CONNECT_TIMEOUT)
    except ConnectionRefusedError:
        return refused_is_ok
    except (OSError, asyncio.TimeoutError):
        return False
    writer.close()
    return True


async def _any_connects(targets: List[Tuple[str, int]], refused_is_ok: bool = False) -> bool:
    """True as soon as one target answers; the other attempts are dropped."""
    pending = {asyncio.create_task(_connects(host, port, refused_is_ok)) for host, port in targets}
    try:
        while pending:
            done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
            if any(task.result() for task in done):
                return True
        return False
    finally:
        for task in pending:
            task.cancel()


class OutageMonitor:
    def __init__(self) -> None:
        self._task: Optional[asyncio.Task] = None
        self._reset()

    def _reset(self) -> None:
        self.targets: List[Tuple[str, int]] = []
        self._ever_online = False            # checks have worked at least once on this installation
        self._first_failure: Optional[datetime] = None
        self._failures = 0
        self._outage_id: Optional[int] = None
        self._outage_cause: Optional[str] = None
        self._gateway_answers = False        # the gateway replied while the Internet was working
        self._monitored = 0.0
        self._last_check: Optional[float] = None
        self._last_flush = time.monotonic()

    # ------------------------------------------------------------------ life cycle

    async def start(self) -> None:
        if self._task:
            return
        self._reset()
        self.targets = parse_targets(settings.outage_check_targets)
        if not self.targets:
            return
        await self._close_interrupted_outages()
        self._ever_online = await db_service.get_setting("outage_checks_worked", "false") == "true"
        self._task = asyncio.create_task(self._loop())

    async def stop(self) -> None:
        if not self._task:
            return
        self._task.cancel()
        try:
            await self._task
        except asyncio.CancelledError:
            pass
        self._task = None
        try:
            await self._flush_monitored()
        except Exception as e:
            logger.warning("Could not save the monitored time: %s", e)

    async def _loop(self) -> None:
        while True:
            try:
                delay = await self.check_once()
            except asyncio.CancelledError:
                raise
            except Exception as e:
                logger.warning("Internet check failed: %s", e)
                delay = CHECK_INTERVAL
            await asyncio.sleep(delay)

    # ------------------------------------------------------------------ checks

    async def check_once(self) -> float:
        """Runs one check, records what changed and returns the seconds to wait before the next one."""
        from app.services.eero_client import eero_client
        if eero_client.is_demo_mode:
            self._last_check = None
            return CHECK_INTERVAL

        started = datetime.now(timezone.utc)
        online = await _any_connects(self.targets)
        if not online and self._cloud_answered_since(self._first_failure or started):
            # Only these addresses are blocked: eero's cloud was reached after the checks began to fail
            online = True

        clock = time.monotonic()
        if self._ever_online or online:
            if self._last_check is not None and clock - self._last_check <= MAX_COUNTED_GAP:
                self._monitored += clock - self._last_check
            self._last_check = clock

        if online:
            await self._on_online(started)
            delay = CHECK_INTERVAL
        elif not self._ever_online:
            # The checks have never worked here (blocked by a firewall): not evidence of an outage
            return CHECK_INTERVAL
        else:
            delay = await self._on_offline(started)

        if clock - self._last_flush >= FLUSH_SECONDS:
            await self._flush_monitored()
        return delay

    async def _on_online(self, now: datetime) -> None:
        if self._outage_id is not None:
            async with db_service.get_connection() as db:
                await db.execute(
                    "UPDATE internet_outages SET ended_at = ?, last_down_at = ? WHERE id = ?;",
                    (now.isoformat(), now.isoformat(), self._outage_id))
                await db.commit()
            seconds = int((now - self._first_failure).total_seconds()) if self._first_failure else 0
            log_event(logger, logging.INFO, "log_ops.outage_ended", seconds=seconds)
            self._outage_id = None
            self._outage_cause = None
        self._first_failure = None
        self._failures = 0
        if not self._ever_online:
            self._ever_online = True
            await db_service.set_setting("outage_checks_worked", "true")
        self._gateway_answers = bool(await self._gateway_reachable())

    async def _on_offline(self, now: datetime) -> float:
        if self._first_failure is None:
            self._first_failure = now
        self._failures += 1
        if self._failures < CONFIRMATIONS:
            return CONFIRM_INTERVAL

        # Only a gateway known to answer can tell a home network problem from an ISP one
        cause = CAUSE_INTERNET
        if self._gateway_answers and await self._gateway_reachable() is False:
            cause = CAUSE_LOCAL
        async with db_service.get_connection() as db:
            if self._outage_id is None:
                cursor = await db.execute(
                    "INSERT INTO internet_outages (started_at, last_down_at, cause) VALUES (?, ?, ?);",
                    (self._first_failure.isoformat(), now.isoformat(), cause))
                self._outage_id = cursor.lastrowid
                self._outage_cause = cause
                log_event(logger, logging.WARNING, "log_ops.outage_started")
            else:
                # One check with the gateway answering is enough: the home network was not the (only) problem
                if cause == CAUSE_INTERNET:
                    self._outage_cause = CAUSE_INTERNET
                await db.execute(
                    "UPDATE internet_outages SET last_down_at = ?, cause = ? WHERE id = ?;",
                    (now.isoformat(), self._outage_cause, self._outage_id))
            await db.commit()
        return DOWN_CHECK_INTERVAL

    @staticmethod
    def _cloud_answered_since(moment: datetime) -> bool:
        from app.services.eero_client import eero_client
        from app.services.poller import background_poller
        # Without a signed-in network the poller succeeds on example data and proves nothing
        if not (eero_client.is_authenticated and eero_client.current_network_id):
            return False
        last = background_poller._last_successful_poll
        return bool(last and last > moment)

    @staticmethod
    async def _gateway_reachable() -> Optional[bool]:
        """None when the gateway address is not known."""
        from app.services.eero_client import eero_client
        gateway = eero_client.current_gateway_ip
        if not gateway:
            return None
        return await _any_connects([(str(gateway), port) for port in GATEWAY_PORTS], refused_is_ok=True)

    # ------------------------------------------------------------------ storage

    async def _close_interrupted_outages(self) -> None:
        """Closes outages left open by a restart at the last moment they were confirmed."""
        async with db_service.get_connection() as db:
            await db.execute(
                "UPDATE internet_outages SET ended_at = last_down_at, end_estimated = 1 WHERE ended_at IS NULL;")
            await db.commit()

    async def _flush_monitored(self) -> None:
        self._last_flush = time.monotonic()
        seconds, self._monitored = self._monitored, 0.0
        if seconds <= 0:
            return
        async with db_service.get_connection() as db:
            await db.execute(
                """
                INSERT INTO internet_monitor_daily (day, monitored_seconds) VALUES (?, ?)
                ON CONFLICT(day) DO UPDATE SET monitored_seconds = monitored_seconds + excluded.monitored_seconds;
                """,
                (datetime.now(timezone.utc).date().isoformat(), seconds))
            await db.commit()

    async def list_outages(self, days: int, limit: int = 5000) -> List[Dict[str, Any]]:
        """Outages that touch the last `days` days, newest first."""
        from app.services.eero_client import eero_client
        now = datetime.now(timezone.utc)
        if eero_client.is_demo_mode:
            rows = _demo_rows(now)
        else:
            async with db_service.get_connection() as db:
                cursor = await db.execute(
                    "SELECT started_at, ended_at, cause, end_estimated FROM internet_outages ORDER BY started_at DESC LIMIT ?;",
                    (limit,))
                rows = [dict(row) for row in await cursor.fetchall()]
        since = now - timedelta(days=days)
        result = []
        for row in rows:
            start = datetime.fromisoformat(row["started_at"])
            end = datetime.fromisoformat(row["ended_at"]) if row["ended_at"] else now
            if end >= since:
                result.append({
                    "started_at": row["started_at"],
                    "ended_at": row["ended_at"],
                    "duration_seconds": max(0, int((end - start).total_seconds())),
                    "cause": row["cause"],
                    "end_estimated": bool(row["end_estimated"]),
                })
        return result

    async def get_report(self, days: int) -> Dict[str, Any]:
        """Outages of the last `days` days with the availability of the Internet line."""
        from app.services.eero_client import eero_client
        now = datetime.now(timezone.utc)
        since = now - timedelta(days=days)
        outages = await self.list_outages(days)
        if eero_client.is_demo_mode:
            status, monitored = "active", days * 86400.0
        else:
            status = "disabled" if not self.targets else ("active" if self._ever_online else "waiting")
            async with db_service.get_connection() as db:
                cursor = await db.execute(
                    "SELECT COALESCE(SUM(monitored_seconds), 0) FROM internet_monitor_daily WHERE day >= ?;",
                    (since.date().isoformat(),))
                monitored = float((await cursor.fetchone())[0]) + self._monitored
        # Home network problems are listed, but they say nothing about the provider
        line = [o for o in outages if o["cause"] == CAUSE_INTERNET]
        down = 0.0
        for outage in line:
            start = max(since, datetime.fromisoformat(outage["started_at"]))
            down += max(0.0, outage["duration_seconds"] - (start - datetime.fromisoformat(outage["started_at"])).total_seconds())
        return {
            "status": status,
            "period_days": days,
            "monitored_hours": round(monitored / 3600, 1),
            "availability_percent": round(100 * max(0.0, 1 - down / monitored), 3) if monitored > 0 else None,
            "outage_count": len(line),
            "downtime_seconds": int(down),
            "longest_seconds": max((o["duration_seconds"] for o in line), default=0),
            "online_now": not any(o["ended_at"] is None for o in outages),
            "outages": outages,
        }


def _demo_rows(now: datetime) -> List[Dict[str, Any]]:
    rows = []
    for days_ago, hour, seconds, cause in ((2, 3, 744, CAUSE_INTERNET), (9, 18, 95, CAUSE_LOCAL), (16, 11, 5130, CAUSE_INTERNET)):
        start = (now - timedelta(days=days_ago)).replace(hour=hour, minute=12, second=0, microsecond=0)
        rows.append({
            "started_at": start.isoformat(),
            "ended_at": (start + timedelta(seconds=seconds)).isoformat(),
            "cause": cause,
            "end_estimated": 0,
        })
    return rows


outage_monitor = OutageMonitor()
