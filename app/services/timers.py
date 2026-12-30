"""Persistent timed actions engine (v1.8.2 Build 2).

Manages Guest Wi-Fi auto-off timers and timed pauses with countdown for
individual devices and eero profiles, persisted in SQLite so timers survive
browser closes and container restarts.
"""

from datetime import datetime, timedelta, timezone
import logging
import os
from typing import Any, Dict, List, Optional
import zoneinfo

from app.config import settings
from app.services.db import db_service

logger = logging.getLogger(__name__)

GUEST_TIMER_KEY = "guest_wifi_off"
GUEST_TIMER_PRESETS = ("1h", "2h", "4h", "8h", "until_10am")
PAUSE_TIMER_PRESETS = ("30m", "1h", "2h", "4h", "8h", "until_7am")
MAX_TIMER_MINUTES = 10080  # 7 days

_PRESET_MINUTES: Dict[str, int] = {
    "30m": 30,
    "1h": 60,
    "2h": 120,
    "4h": 240,
    "8h": 480,
}


def _get_local_now(tz_name: Optional[str] = None) -> datetime:
    tz_str = (tz_name or getattr(settings, "tz", "") or os.getenv("TZ", "") or "").strip()
    if tz_str:
        if tz_str.upper() == "UTC":
            return datetime.now(timezone.utc)
        try:
            return datetime.now(zoneinfo.ZoneInfo(tz_str))
        except Exception:
            pass
    try:
        return datetime.now().astimezone()
    except Exception:
        return datetime.now(timezone.utc)


def compute_timer_expiry(
    preset: Optional[str] = None,
    duration_minutes: Optional[int] = None,
    local_now: Optional[datetime] = None,
) -> datetime:
    """Computes a UTC-aware expiration datetime from a preset or duration in minutes."""
    now_local = local_now or _get_local_now()
    if now_local.tzinfo is None:
        now_local = now_local.replace(tzinfo=timezone.utc)

    if preset is not None and str(preset).strip() != "":
        key = str(preset).strip().lower()
        if key in _PRESET_MINUTES:
            return (now_local + timedelta(minutes=_PRESET_MINUTES[key])).astimezone(timezone.utc)
        if key in ("until_7am", "until_10am"):
            target_hour = 7 if key == "until_7am" else 10
            candidate = now_local.replace(hour=target_hour, minute=0, second=0, microsecond=0)
            if candidate <= now_local:
                candidate = candidate + timedelta(days=1)
            return candidate.astimezone(timezone.utc)
        raise ValueError(f"Unsupported timer preset: {preset}")

    if duration_minutes is not None:
        mins = int(duration_minutes)
        if mins < 1 or mins > MAX_TIMER_MINUTES:
            raise ValueError(f"duration_minutes must be between 1 and {MAX_TIMER_MINUTES}")
        return (now_local + timedelta(minutes=mins)).astimezone(timezone.utc)

    raise ValueError("Either preset or duration_minutes is required")


def _parse_utc_iso(raw: str) -> Optional[datetime]:
    if not raw:
        return None
    text = str(raw).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        return None


def _to_utc_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def format_timer_payload(
    row: Optional[Dict[str, Any]],
    now_utc: Optional[datetime] = None,
) -> Optional[Dict[str, Any]]:
    if not row:
        return None
    cur_utc = now_utc or datetime.now(timezone.utc)
    if cur_utc.tzinfo is None:
        cur_utc = cur_utc.replace(tzinfo=timezone.utc)
    exp_dt = _parse_utc_iso(row.get("expires_at", ""))
    remaining = max(0, int((exp_dt - cur_utc).total_seconds())) if exp_dt else 0
    meta = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}
    return {
        "action_key": row.get("action_key"),
        "action_type": row.get("action_type"),
        "target_id": row.get("target_id"),
        "target_label": row.get("target_label") or "",
        "expires_at": row.get("expires_at"),
        "remaining_seconds": remaining,
        "preset": meta.get("preset"),
    }


def device_timer_key(identifier: str) -> str:
    return f"device_unpause:{str(identifier).strip().lower()}"


def profile_timer_key(profile_id: str) -> str:
    return f"profile_unpause:{str(profile_id).strip()}"


class TimedActionService:
    """Schedules, queries, cancels, and executes persistent timed actions."""

    async def set_guest_timer(
        self,
        preset: Optional[str] = None,
        duration_minutes: Optional[int] = None,
        guest_name: str = "",
        local_now: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        exp_utc = compute_timer_expiry(preset=preset, duration_minutes=duration_minutes, local_now=local_now)
        row = await db_service.upsert_timed_action(
            action_key=GUEST_TIMER_KEY,
            action_type="guest_wifi_off",
            target_id="guest_wifi",
            target_label=guest_name or "Guest Wi-Fi",
            expires_at=_to_utc_iso(exp_utc),
            metadata={"preset": preset, "duration_minutes": duration_minutes},
        )
        return format_timer_payload(row) or row

    async def cancel_guest_timer(self) -> bool:
        return await db_service.delete_timed_action(GUEST_TIMER_KEY)

    async def get_guest_timer(self) -> Optional[Dict[str, Any]]:
        row = await db_service.get_timed_action(GUEST_TIMER_KEY)
        return format_timer_payload(row)

    async def set_device_pause_timer(
        self,
        device_id: str,
        mac: str,
        label: str,
        preset: Optional[str] = None,
        duration_minutes: Optional[int] = None,
        local_now: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        key_id = (mac or device_id).strip().lower()
        exp_utc = compute_timer_expiry(preset=preset, duration_minutes=duration_minutes, local_now=local_now)
        row = await db_service.upsert_timed_action(
            action_key=device_timer_key(key_id),
            action_type="device_unpause",
            target_id=str(device_id or key_id),
            target_label=label or key_id,
            expires_at=_to_utc_iso(exp_utc),
            metadata={
                "preset": preset,
                "duration_minutes": duration_minutes,
                "mac": (mac or "").strip().lower(),
                "device_id": str(device_id or ""),
            },
        )
        return format_timer_payload(row) or row

    async def cancel_device_pause_timer(self, device_id_or_mac: str) -> bool:
        clean = str(device_id_or_mac or "").strip().lower()
        deleted = await db_service.delete_timed_action(device_timer_key(clean))
        if not deleted:
            for row in await db_service.get_active_timed_actions("device_unpause"):
                meta = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}
                if clean in (
                    str(row.get("target_id") or "").strip().lower(),
                    str(meta.get("mac") or "").strip().lower(),
                    str(meta.get("device_id") or "").strip().lower(),
                ):
                    await db_service.delete_timed_action(row["action_key"])
                    deleted = True
        return deleted

    async def set_profile_pause_timer(
        self,
        profile_id: str,
        label: str,
        preset: Optional[str] = None,
        duration_minutes: Optional[int] = None,
        local_now: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        exp_utc = compute_timer_expiry(preset=preset, duration_minutes=duration_minutes, local_now=local_now)
        row = await db_service.upsert_timed_action(
            action_key=profile_timer_key(profile_id),
            action_type="profile_unpause",
            target_id=str(profile_id),
            target_label=label or str(profile_id),
            expires_at=_to_utc_iso(exp_utc),
            metadata={"preset": preset, "duration_minutes": duration_minutes},
        )
        return format_timer_payload(row) or row

    async def cancel_profile_pause_timer(self, profile_id: str) -> bool:
        return await db_service.delete_timed_action(profile_timer_key(profile_id))

    async def list_active_timers(self, now_utc: Optional[datetime] = None) -> Dict[str, Any]:
        rows = await db_service.get_active_timed_actions()
        guest_timer = None
        devices: Dict[str, Dict[str, Any]] = {}
        profiles: Dict[str, Dict[str, Any]] = {}
        for row in rows:
            payload = format_timer_payload(row, now_utc=now_utc)
            if not payload:
                continue
            atype = row.get("action_type")
            if atype == "guest_wifi_off":
                guest_timer = payload
            elif atype == "device_unpause":
                meta = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}
                mac = str(meta.get("mac") or "").strip().lower()
                dev_id = str(row.get("target_id") or "").strip().lower()
                if mac:
                    devices[mac] = payload
                if dev_id:
                    devices[dev_id] = payload
            elif atype == "profile_unpause":
                profiles[str(row.get("target_id"))] = payload
        return {
            "guest_wifi": guest_timer,
            "devices": devices,
            "profiles": profiles,
        }

    async def process_due_timers(self, now_utc: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Executes all expired timed actions and records in-app alerts."""
        cur_utc = now_utc or datetime.now(timezone.utc)
        if cur_utc.tzinfo is None:
            cur_utc = cur_utc.replace(tzinfo=timezone.utc)
        due = await db_service.get_due_timed_actions(_to_utc_iso(cur_utc))
        if not due:
            return []

        from app.services.eero_client import eero_client
        from app.services.poller import background_poller

        executed: List[Dict[str, Any]] = []
        for row in due:
            action_key = row["action_key"]
            action_type = row["action_type"]
            target_id = row["target_id"]
            label = row.get("target_label") or target_id
            meta = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}

            try:
                if action_type == "guest_wifi_off":
                    net = await eero_client.get_network_details()
                    guest = (net or {}).get("guest_network", {}) if isinstance(net, dict) else {}
                    await eero_client.set_guest_network(
                        enabled=False,
                        name=guest.get("name"),
                        password=guest.get("password"),
                    )
                    await db_service.delete_timed_action(action_key)
                    background_poller.invalidate_cache()
                    await db_service.save_alert(
                        alert_type="guest_timer_expired",
                        title="Guest Wi-Fi timer expired",
                        message=f"Guest Wi-Fi ({label}) was automatically disabled.",
                        delivery_status="sent",
                    )
                    executed.append({"action_key": action_key, "action_type": action_type, "status": "ok"})

                elif action_type == "device_unpause":
                    dev_id = str(meta.get("device_id") or target_id)
                    res = await eero_client.update_device(device_id=dev_id, paused=False)
                    if isinstance(res, dict) and res.get("pause_confirmed") is False:
                        # Il timer resta in coda e viene riprovato al prossimo ciclo.
                        raise RuntimeError(res.get("last_error") or "eero did not confirm the resume")
                    await db_service.delete_timed_action(action_key)
                    # Patch cached device immediately
                    target_mac = str(meta.get("mac") or "").strip().lower()
                    for dev in background_poller.cached_devices:
                        d_mac = str(dev.get("mac") or dev.get("mac_address") or "").strip().lower()
                        d_id = str(dev.get("id") or "").strip()
                        if (target_mac and d_mac == target_mac) or d_id == dev_id:
                            dev["paused"] = False
                            dev["is_paused"] = False
                    await db_service.save_alert(
                        alert_type="device_pause_expired",
                        title="Device pause timer expired",
                        message=f"Internet access was automatically resumed for {label}.",
                        delivery_status="sent",
                    )
                    executed.append({"action_key": action_key, "action_type": action_type, "status": "ok"})

                elif action_type == "profile_unpause":
                    await eero_client.set_profile_paused(profile_id=str(target_id), paused=False)
                    await db_service.delete_timed_action(action_key)
                    try:
                        refreshed_profiles = await eero_client.get_profiles()
                        background_poller.update_cached_profiles(refreshed_profiles)
                    except Exception:
                        background_poller.invalidate_cache()
                    await db_service.save_alert(
                        alert_type="profile_pause_expired",
                        title="Profile pause timer expired",
                        message=f"Internet access was automatically resumed for profile {label}.",
                        delivery_status="sent",
                    )
                    executed.append({"action_key": action_key, "action_type": action_type, "status": "ok"})

                else:
                    await db_service.delete_timed_action(action_key)
            except Exception as err:
                logger.warning("Timed action %s (%s) failed: %s", action_key, action_type, err)
                executed.append({
                    "action_key": action_key,
                    "action_type": action_type,
                    "status": "error",
                    "error": str(err),
                })

        return executed


timed_action_service = TimedActionService()
