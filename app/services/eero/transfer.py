"""
Network / per-node data transfer summary (eero UI parity #2).

Two sources, both tolerant of eero changing field names:
* ``local_transfer_by_node``: groups the poller's cached client counters by the eero node each client is on
  (client perspective: ``rx_bytes`` = download, ``tx_bytes`` = upload), zero extra cloud calls.
* ``summarize_transfer``: best-effort reduction of the ``GET networks/{id}/transfer`` payload into
  download/upload byte totals. The cloud payload shape is not documented, so unknown shapes yield ``None``.
"""
from typing import Any, Dict, List, Optional

_DOWN_KEYS = ("download_bytes", "bytes_down", "down_bytes", "rx_bytes", "download", "down")
_UP_KEYS = ("upload_bytes", "bytes_up", "up_bytes", "tx_bytes", "upload", "up")


def _num(v: Any) -> Optional[float]:
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, dict):  # eero often wraps as {"value": n, "units": "..."}
        return _num(v.get("value"))
    return None


def _pick(d: Dict[str, Any], keys) -> Optional[float]:
    for k in keys:
        if k in d:
            n = _num(d[k])
            if n is not None:
                return n
    return None


def summarize_transfer(data: Any) -> Optional[Dict[str, float]]:
    """Return {"download_bytes", "upload_bytes"} from a transfer payload, or None when no totals are found."""
    if isinstance(data, list):
        downs = ups = 0.0
        found = False
        for item in data:
            s = summarize_transfer(item)
            if s:
                downs += s["download_bytes"]
                ups += s["upload_bytes"]
                found = True
        return {"download_bytes": downs, "upload_bytes": ups} if found else None
    if not isinstance(data, dict):
        return None
    down, up = _pick(data, _DOWN_KEYS), _pick(data, _UP_KEYS)
    if down is not None or up is not None:
        return {"download_bytes": down or 0.0, "upload_bytes": up or 0.0}
    for key in ("transfer", "data", "total", "totals", "summary"):
        if key in data:
            s = summarize_transfer(data[key])
            if s:
                return s
    return None


def local_transfer_by_node(devices: List[Dict[str, Any]], eeros: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Totals and per-node breakdown from cached client counters. Nodes with no clients are included at zero."""
    nodes: Dict[str, Dict[str, Any]] = {}
    for n in eeros or []:
        nid = str(n.get("id") or "")
        if nid:
            nodes[nid] = {"id": nid, "name": n.get("name") or n.get("location") or nid,
                          "download_bytes": 0, "upload_bytes": 0, "clients": 0}
    total_down = total_up = 0
    for d in devices or []:
        rx = int(d.get("rx_bytes") or 0)
        tx = int(d.get("tx_bytes") or 0)
        total_down += rx
        total_up += tx
        nid = str(d.get("connected_eero_id") or "")
        if nid and nid not in nodes:
            nodes[nid] = {"id": nid, "name": d.get("connected_eero_name") or nid,
                          "download_bytes": 0, "upload_bytes": 0, "clients": 0}
        if nid:
            nodes[nid]["download_bytes"] += rx
            nodes[nid]["upload_bytes"] += tx
            nodes[nid]["clients"] += 1
    ordered = sorted(nodes.values(), key=lambda x: x["download_bytes"] + x["upload_bytes"], reverse=True)
    return {"download_bytes": total_down, "upload_bytes": total_up, "clients": len(devices or []), "nodes": ordered}
