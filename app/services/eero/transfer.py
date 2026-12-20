"""
Network / per-node data transfer summary (eero UI parity #2).

Groups the poller's cached client counters by the eero node each client is on (client perspective:
``rx_bytes`` = download, ``tx_bytes`` = upload), with zero extra cloud calls. eero's ``networks/{id}/transfer``
endpoint returns nothing useful, so it is not used.
"""
from typing import Any, Dict, List, Optional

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
