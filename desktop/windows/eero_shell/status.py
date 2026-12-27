"""Turns the backend's answers into the tray status. Same rules as ``StatusEvaluator`` in the macOS app."""

import json
import urllib.error
import urllib.request
from dataclasses import dataclass, field

UNKNOWN = "unknown"
CONNECTED = "connected"
ISSUES = "issues"
DISCONNECTED = "disconnected"

# Below this the dashboard's own health score counts as a problem worth a yellow light
HEALTH_SCORE_THRESHOLD = 80

NEEDS_LOGIN = "needs_login"
UNAVAILABLE = "unavailable"

# A sentence to translate: the English text and its values
Message = tuple[str, dict]


def msg(text: str, **values) -> Message:
    return text, values


@dataclass
class Status:
    level: str
    headline: Message
    details: list[Message] = field(default_factory=list)


STARTING = Status(UNKNOWN, msg("Starting…"))


def evaluate(health: dict | None, summary: dict | str) -> Status:
    """
    ``health``: answer of /api/health, None when there was none.
    ``summary``: answer of /api/widget/summary, or NEEDS_LOGIN / UNAVAILABLE.
    """
    if health is None:
        return Status(DISCONNECTED, msg("Not connected"), [msg("The dashboard backend is not responding.")])
    if health.get("status") == "error":
        return Status(DISCONNECTED, msg("Not connected"), [msg("The dashboard backend failed to start.")])
    if health.get("status") == "maintenance":
        return Status(ISSUES, msg("Connected, with issues"), [msg("The dashboard is repairing its database.")])
    if not health.get("is_authenticated"):
        return Status(ISSUES, msg("Sign in to eero"), [msg("Open the dashboard and log in to your eero account.")])
    if summary == NEEDS_LOGIN:
        return Status(UNKNOWN, msg("Connected"), [msg("Log in to the dashboard to see network status here.")])
    if not isinstance(summary, dict):
        return Status(UNKNOWN, msg("Waiting for network data…"))
    return _evaluate_network(summary)


def _evaluate_network(network: dict) -> Status:
    name = network.get("network_name") or ""
    cloud = network.get("cloud_status") or "unknown"
    mesh = network.get("mesh") or {}
    total, online = int(mesh.get("nodes_total") or 0), int(mesh.get("nodes_online") or 0)
    score = network.get("health_score")

    # Before the first poll the backend reports "offline" with no name and no nodes: no data, not "no internet"
    if not name and not total:
        if cloud == "unauthorized":
            return Status(ISSUES, msg("Sign in to eero"), [msg("eero login expired: sign in again.")])
        if cloud == "unreachable":
            return Status(ISSUES, msg("Connected, with issues"), [msg("The eero cloud is unreachable.")])
        return Status(UNKNOWN, msg("Waiting for network data…"))
    if network.get("internet") != "online":
        detail = (msg("{name} has no internet connection.", name=name) if name
                  else msg("The network has no internet connection."))
        return Status(DISCONNECTED, msg("Not connected"), [detail])

    problems: list[Message] = []
    if cloud == "unauthorized":
        problems.append(msg("eero login expired: sign in again."))
    elif cloud == "unreachable":
        problems.append(msg("The eero cloud is unreachable."))
    elif cloud not in ("connected", "unknown"):
        problems.append(msg("eero cloud: {status}.", status=cloud))
    if network.get("data_stale"):
        problems.append(msg("Network data is out of date."))
    if total > online:
        problems.append(msg("{offline} of {total} eero nodes offline.", offline=total - online, total=total))
    if score is not None and score < HEALTH_SCORE_THRESHOLD:
        problems.append(msg("Network health is {score}/100.", score=score))
    if problems:
        return Status(ISSUES, msg("Connected, with issues"), problems)

    facts = [msg("{online} of {total} eero nodes online.", online=online, total=total)]
    if score is not None:
        facts.append(msg("Network health {score}/100.", score=score))
    return Status(CONNECTED, msg("{name}: connected", name=name) if name else msg("Connected"), facts)


def is_settled(health: dict | None, summary: dict | str) -> bool:
    """False while a signed-in backend has not finished its first poll, so nothing can be decided yet."""
    if not health or health.get("status") != "healthy" or not health.get("is_authenticated"):
        return True
    if not isinstance(summary, dict):
        return summary == NEEDS_LOGIN
    has_data = bool(summary.get("network_name") or (summary.get("mesh") or {}).get("nodes_total"))
    return has_data or summary.get("cloud_status") in ("unauthorized", "unreachable")


def window_needed(health: dict | None, summary: dict | str) -> bool:
    """Whether the window should open by itself: something to log in to, or a problem to explain."""
    if not health or health.get("status") != "healthy" or not health.get("is_authenticated"):
        return True
    if isinstance(summary, dict):
        return summary.get("cloud_status") == "unauthorized"
    return summary == NEEDS_LOGIN


class StatusClient:
    """Reads the backend over loopback, never through a configured proxy."""

    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self._token = token
        self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def _get(self, path: str) -> dict:
        request = urllib.request.Request(self.base_url + path, headers={"X-Desktop-Token": self._token})
        with self._opener.open(request, timeout=5) as response:
            return json.loads(response.read())

    def health(self) -> dict | None:
        try:
            return self._get("/api/health")
        except (OSError, ValueError):
            return None

    def summary(self) -> dict | str:
        try:
            return self._get("/api/widget/summary")
        except urllib.error.HTTPError as error:
            return NEEDS_LOGIN if error.code in (401, 403) else UNAVAILABLE
        except (OSError, ValueError):
            return UNAVAILABLE

    def read(self) -> tuple[dict | None, dict | str]:
        health = self.health()
        ready = bool(health and health.get("status") == "healthy" and health.get("is_authenticated"))
        return health, self.summary() if ready else UNAVAILABLE
