"""
Nightly read-only check of the eero cloud API.

Reads once the endpoints the dashboard depends on and reports when one stops answering, or when a field the
dashboard uses disappears or changes type. After the login it only sends GET requests: it can't change a network.
It runs on its own, without the dashboard, and keeps its login and its last result in its own private folder.

    python eero_api_check.py login    # once: email or phone, code, where to send the alerts
    python eero_api_check.py          # every night, from cron

Only httpx is needed, plus apprise for the alerts: both are in the dashboard's Docker image.
Alerts hold endpoint and field names only, never the network's data.
Exit code: 0 all good, 1 problems found, 2 not set up.
"""
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import httpx

API = "https://api-user.e2ro.com/2.2"
HEADERS = {"Accept": "application/json", "Content-Type": "application/json", "User-Agent": "eero-ios/3.47.0"}
PAUSE_SECONDS = 2
RETRY_SECONDS = 30
# A single bad night (eero or the home line down) is not reported
UNREACHABLE_NIGHTS = 2

# Endpoint -> fields read by the dashboard. A field is only watched once eero has sent it at least once.
ENDPOINTS: Dict[str, Tuple[str, ...]] = {
    "/account": ("name", "email", "phone", "networks"),
    "/networks/{id}": (
        "url", "name", "status", "speed", "wan_ip", "gateway_ip", "dns", "lease", "geo_ip", "ip_settings",
        "guest_network", "upnp", "band_steering", "wpa3", "sqm", "thread", "ipv6_upstream"),
    "/networks/{id}/eeros": (
        "url", "serial", "location", "model", "model_number", "status", "gateway", "wired", "ip_address",
        "mac_address", "os_version", "led_on", "mesh_quality_bars", "ethernet_status"),
    "/networks/{id}/devices": (
        "url", "mac", "ip", "ips", "hostname", "nickname", "manufacturer", "connected", "wireless", "connection_type",
        "connectivity", "interface", "source", "profile", "paused", "blacklisted", "device_type"),
    "/networks/{id}/profiles": ("url", "name", "paused", "devices"),
    "/networks/{id}/forwards": ("url", "ip", "description", "gateway_port", "client_port", "protocol", "enabled"),
    "/networks/{id}/reservations": ("url", "ip", "mac", "description"),
    "/networks/{id}/updates": ("has_update", "can_update_now", "target_firmware"),
    "/networks/{id}/thread": ("enabled", "name", "channel"),
}


def folder() -> Path:
    return Path(os.getenv("EERO_CHECK_DIR") or Path(__file__).resolve().parent)


def load(name: str) -> Dict[str, Any]:
    try:
        return json.loads((folder() / name).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def save(name: str, data: Dict[str, Any]) -> None:
    """Written to a private temporary file first: an interrupted run never leaves half a file."""
    path = folder() / name
    temporary = path.with_suffix(".tmp")
    temporary.unlink(missing_ok=True)
    with os.fdopen(os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(temporary, path)


def kind(value: Any) -> str:
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, (int, float)):
        return "number"
    return {str: "text", list: "list", dict: "object"}.get(type(value), "null")


def field_types(payload: Any, watched: Tuple[str, ...]) -> Optional[Dict[str, List[str]]]:
    """Types of the watched fields over all the items; None when there is nothing to look at (empty list)."""
    data = payload.get("data", payload) if isinstance(payload, dict) else payload
    if isinstance(data, dict) and isinstance(data.get("data"), list):
        data = data["data"]
    items = [i for i in (data if isinstance(data, list) else [data]) if isinstance(i, dict)]
    if not items:
        return None
    found: Dict[str, Set[str]] = {}
    for item in items:
        for name in watched:
            if name in item:
                found.setdefault(name, set()).add(kind(item[name]))
    return {name: sorted(types) for name, types in found.items()}


def compare(known: Dict[str, List[str]], now: Dict[str, List[str]]) -> List[str]:
    problems = []
    for name, types in known.items():
        if name not in now:
            problems.append(f"field '{name}' is gone")
            continue
        before, after = set(types) - {"null"}, set(now[name]) - {"null"}
        if before and after - before:
            problems.append(f"field '{name}' changed from {'/'.join(sorted(before))} to {'/'.join(sorted(after))}")
    return problems


def read(client: httpx.Client, path: str, sleep: Callable[[float], None]) -> Tuple[Optional[int], Any]:
    """One GET, repeated once if eero does not answer. Status None: no usable answer."""
    status: Optional[int] = None
    for attempt in range(2):
        if attempt:
            sleep(RETRY_SECONDS)
        try:
            response = client.get(API + path)
            status = response.status_code
            if status == 200:
                return status, response.json()
        except (httpx.TransportError, ValueError):
            status = None
        if status is not None and status < 500:
            break
    return status, None


def check(client: httpx.Client, network_id: str, state: Dict[str, Any],
          sleep: Callable[[float], None] = time.sleep) -> List[str]:
    """Reads every endpoint once, updates the state and returns the problems."""
    problems: List[str] = []
    silent: List[str] = []
    endpoints = state.setdefault("endpoints", {})
    for endpoint, watched in ENDPOINTS.items():
        sleep(PAUSE_SECONDS)
        entry = endpoints.setdefault(endpoint, {"worked": False, "fields": {}, "unreachable": 0})
        status, payload = read(client, endpoint.replace("{id}", network_id), sleep)
        if status == 401:
            problems.append("the login has expired: run the login again")
            break
        if status == 429:
            problems.append("eero is limiting the requests (HTTP 429): the check stopped")
            break
        if status is None or status >= 500:
            entry["unreachable"] += 1
            print(f"  --  {endpoint}: no answer (HTTP {status})" if status else f"  --  {endpoint}: no answer")
            if entry["unreachable"] >= UNREACHABLE_NIGHTS:
                silent.append(endpoint)
            continue
        entry["unreachable"] = 0
        if status != 200:
            print(f"  --  {endpoint}: HTTP {status}")
            # One that never worked is not supported by this network
            if entry["worked"]:
                problems.append(f"{endpoint}: it used to work, now eero answers HTTP {status}")
            continue
        entry["worked"] = True
        now = field_types(payload, watched)
        if now is None:
            print(f"  ok  {endpoint} (empty)")
            continue
        changes = compare(entry["fields"], now)
        problems += [f"{endpoint}: {change}" for change in changes]
        print(f"  {'--' if changes else 'ok'}  {endpoint} ({len(now)} fields)")
        for name, types in now.items():
            known = entry["fields"].setdefault(name, types)
            # Types already reported as wrong are not learned: the problem stays open until eero goes back
            if set(known) <= {"null"}:
                entry["fields"][name] = types
    if len(silent) == len(ENDPOINTS):
        silent = ["the whole eero cloud"]
    return problems + [f"{name}: no answer for {UNREACHABLE_NIGHTS} checks or more" for name in silent]


def notify(url: str, title: str, body: str) -> bool:
    if not url:
        return True
    try:
        import apprise
        sender = apprise.Apprise()
        return bool(sender.add(url) and sender.notify(title=title, body=body))
    except Exception as e:
        print(f"Alert not sent: {type(e).__name__}")
        return False


def run() -> int:
    session = load("session.json")
    if not session.get("user_token") or not session.get("network_id"):
        print("Not set up yet: run this script with 'login' first.")
        return 2
    state = load("state.json")
    print(f"eero API check, {datetime.now().astimezone():%Y-%m-%d %H:%M}")
    with httpx.Client(headers=HEADERS, cookies={"s": session["user_token"]}, timeout=20) as client:
        problems = check(client, session["network_id"], state)

    for problem in problems:
        print(f"PROBLEM: {problem}")
    if not problems:
        print("Nothing to report.")
    # The same problems are sent once, not every night
    if problems != state.get("notified", []):
        title = "eero API: problems found" if problems else "eero API: everything works again"
        if notify(session.get("notify_url", ""), title, "\n".join(problems) or "All the reads answer as before."):
            state["notified"] = problems
    state["last_run"] = datetime.now(timezone.utc).isoformat()
    save("state.json", state)
    return 1 if problems else 0


def network_ids(account: Dict[str, Any]) -> List[Tuple[str, str]]:
    networks = account.get("networks") or []
    if isinstance(networks, dict):
        networks = networks.get("data") or []
    return [(str(n.get("url") or "").rstrip("/").split("/")[-1], str(n.get("name") or "eero"))
            for n in networks if isinstance(n, dict) and n.get("url")]


def login() -> int:
    def answer(response: httpx.Response) -> Dict[str, Any]:
        if response.status_code != 200:
            raise SystemExit(f"eero refused the request (HTTP {response.status_code}). Nothing was saved.")
        return response.json().get("data") or {}

    with httpx.Client(headers=HEADERS, timeout=20) as client:
        user = input("eero email or phone number: ").strip()
        token = answer(client.post(f"{API}/login", json={"login": user}))["user_token"]
        cookie = {"Cookie": f"s={token}"}
        code = input("Code received from eero: ").strip()
        token = answer(client.post(f"{API}/login/verify", json={"code": code}, headers=cookie)).get("user_token", token)
        networks = network_ids(answer(client.get(f"{API}/account", headers={"Cookie": f"s={token}"})))
    if not networks:
        raise SystemExit("This account has no network: invite it as an admin from the eero app, then try again.")
    choice = 1
    if len(networks) > 1:
        for number, (_, name) in enumerate(networks, 1):
            print(f"  {number}. {name}")
        choice = int(input("Number of the network to check: "))
        if not 1 <= choice <= len(networks):
            raise SystemExit("No such network. Nothing was saved.")
    url = input("Where to send the alerts (Apprise address, empty for none): ").strip()
    save("session.json", {"user_token": token, "network_id": networks[choice - 1][0], "notify_url": url})
    print(f"Saved. Network: {networks[choice - 1][1]}")
    if url:
        print("Test alert sent." if notify(url, "eero API check", "Alerts will arrive here.") else "Test alert NOT sent.")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["login"]):
        raise SystemExit("Usage: eero_api_check.py [login]")
    sys.exit(login() if sys.argv[1:] else run())
