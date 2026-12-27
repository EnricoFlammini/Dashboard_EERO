"""
Per-node Ethernet port and LLDP wiring view (eero UI parity #1).

eero already returns everything in ``ethernet_status.statuses`` on each node (link state, negotiated
speed, WAN flag, eero neighbour, LLDP neighbour, PoE, per-port traffic, flap history), so this is a pure
normalizer: no extra cloud call is needed.
"""
from typing import Any, Dict, List, Optional

from app.services.eero.const import parse_speed_mbps


def _speed_label(mbps: int) -> str:
    if mbps <= 0:
        return ""
    return f"{mbps / 1000:g} Gbps" if mbps >= 1000 else f"{mbps} Mbps"


def _int_or_none(v: Any) -> Optional[int]:
    try:
        return int(v) if v is not None else None
    except (TypeError, ValueError):
        return None


def _normalize_neighbor(raw: Any) -> Optional[Dict[str, Any]]:
    if not isinstance(raw, dict):
        return None
    meta = raw.get("metadata") if isinstance(raw.get("metadata"), dict) else {}
    url = str(meta.get("url") or "")
    return {
        "type": raw.get("type"),
        "name": meta.get("location") or meta.get("name"),
        "port": meta.get("port_name") if meta.get("port_name") is not None else meta.get("port"),
        "node_id": url.rstrip("/").split("/")[-1] if url else None,
    }


def _normalize_lldp(raw: Any) -> List[Dict[str, Any]]:
    items = [raw] if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
    out = []
    for li in items:
        if not isinstance(li, dict):
            continue
        out.append({
            "name": li.get("systemName") or li.get("system_name"),
            "description": li.get("systemDescription") or li.get("system_description"),
            "ip": li.get("managementIpv4Address") or li.get("management_ipv4_address"),
            "mac": li.get("macAddress") or li.get("mac_address"),
            "chassis_id": li.get("chassisId") or li.get("chassis_id"),
            "port_id": li.get("portId") or li.get("port_id"),
            "port_description": li.get("portDescription") or li.get("port_description"),
        })
    return out


def normalize_node_ports(node: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Return one normalized dict per physical port of an eero node (empty if eero reports none)."""
    es = node.get("ethernet_status")
    statuses = es.get("statuses") if isinstance(es, dict) else None
    if not isinstance(statuses, list):
        return []

    ports: List[Dict[str, Any]] = []
    for idx, st in enumerate(statuses):
        if not isinstance(st, dict):
            continue
        link = st.get("hasCarrier")
        link = bool(link if link is not None else st.get("has_carrier"))
        mbps = parse_speed_mbps(st.get("speed")) if link else 0
        usage = st.get("bandwidth_usage") if isinstance(st.get("bandwidth_usage"), dict) else {}
        is_wan = bool(st.get("isWanPort") or st.get("is_wan_port"))
        uplink = bool(st.get("isLeafWiredToUpstream") or st.get("is_leaf_wired_to_upstream"))
        name = st.get("port_name")
        if name is None:
            num = _int_or_none(st.get("interfaceNumber", st.get("interface_number")))
            name = str(num + 1) if num is not None else str(idx + 1)
        neighbor = _normalize_neighbor(st.get("neighbor"))
        # A WAN-facing port cabled to another eero is the node's wired uplink, not an ISP link.
        if is_wan and neighbor and str(neighbor.get("type") or "").upper() == "EERO":
            is_wan, uplink = False, True
        ports.append({
            "port": str(name),
            "link": link,
            "speed_mbps": mbps,
            "speed_label": _speed_label(mbps),
            "role": "wan" if is_wan else ("uplink" if uplink else "lan"),
            "is_lte": bool(st.get("isLte") or st.get("is_lte")),
            "neighbor": neighbor,
            "lldp": _normalize_lldp(st.get("lldpInfo", st.get("lldp_info"))),
            "poe": st.get("poe") or None,
            "tx_bytes": _int_or_none(usage.get("tx_bytes")) or 0,
            "rx_bytes": _int_or_none(usage.get("rx_bytes")) or 0,
            "power_saving": bool(st.get("power_saving")),
            "derated_reason": st.get("derated_reason") or None,
            "original_speed_label": _speed_label(parse_speed_mbps(st.get("original_speed"))) or None,
            "flaps": st.get("port_flap_info") or None,
        })
    return ports


def _node_keys(node: Dict[str, Any]) -> List[str]:
    keys = [str(node.get("id") or ""), str(node.get("url") or "").rstrip("/").split("/")[-1], str(node.get("serial") or "")]
    return [k for k in keys if k]


def link_downstream_neighbors(nodes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Fill ``downstream`` on each port with the eero nodes that report it as their wired uplink.

    eero reports the neighbour only from the leaf side: a gateway port that feeds a switch with
    two wired nodes behind it shows no neighbour, while each node names that gateway port as its
    uplink (issue #182). This reverses those links so the upstream port lists every node it feeds.
    Only eero's own data is used; nothing is inferred when the port cannot be matched exactly.
    """
    by_key: Dict[str, Dict[str, Any]] = {}
    for n in nodes:
        for k in _node_keys(n):
            by_key.setdefault(k, n)
        for p in n.get("ports") or []:
            p["downstream"] = []

    for child in nodes:
        for p in child.get("ports") or []:
            nb = p.get("neighbor") or {}
            if not p.get("link") or p.get("role") != "uplink" or str(nb.get("type") or "").upper() != "EERO":
                continue
            parent = by_key.get(str(nb.get("node_id") or ""))
            if parent is None or parent is child or nb.get("port") is None:
                continue
            target = next((pp for pp in parent.get("ports") or [] if str(pp.get("port")) == str(nb.get("port"))), None)
            if target is None:
                continue
            target["downstream"].append({
                "name": child.get("location") or child.get("name") or (_node_keys(child) or [""])[0],
                "node_id": (_node_keys(child) or [None])[0],
                "port": p.get("port"),
            })
    return nodes
