import asyncio
import logging
import os
import re
import zoneinfo
from datetime import datetime, timezone, time as dt_time
from typing import Any, Dict, List, Optional, Set, Tuple

from app.config import settings
from app.i18n import SUPPORTED_LANGUAGES, current_language, log_event, tr, tr_all
from app.services.adguard import adguard_service
from app.services.db import db_service
from app.services.eero.devices import is_echo_builtin_eligible
from app.services.eero_client import eero_client
from app.services.notifications import notification_service
from app.services.speedtest_service import speedtest_service

logger = logging.getLogger(__name__)


# Chiavi con credenziali Wi-Fi nel payload eero (/2.2/networks/{id}): mai esposte dalla cache pubblica
_WIFI_SECRET_KEYS = {"password", "passphrase", "psk", "network_key", "wpa_key", "pppoe_password"}


def _without_wifi_passwords(value: Any) -> Any:
    """Copia dei dettagli rete senza password Wi-Fi, a qualsiasi livello (rete principale, ospiti, ...).

    Il cloud eero restituisce la password della rete principale ("password") e quella della rete ospiti
    in /2.2/networks/{id}: la cache RAM è servita da GET pubblici (/api/network/overview), quindi non deve
    contenerle. La rete ospiti resta consultabile dall'endpoint dedicato /api/network/guest (QR Code).
    """
    if isinstance(value, dict):
        return {k: _without_wifi_passwords(v) for k, v in value.items() if str(k).lower() not in _WIFI_SECRET_KEYS}
    if isinstance(value, list):
        return [_without_wifi_passwords(v) for v in value]
    return value


def _tr_each(key: str, **params: Any) -> Dict[str, str]:
    """Like tr_all, but a param given as {"en": ..., "it": ...} is resolved per language."""
    return {
        lang: tr(key, lang=lang, **{k: (v.get(lang, "") if isinstance(v, dict) else v) for k, v in params.items()})
        for lang in SUPPORTED_LANGUAGES
    }


def _join_issues(issues: List[Dict[str, str]]) -> Dict[str, str]:
    """Joins bilingual issue texts into one bilingual pillar summary."""
    return {lang: "; ".join(issue[lang] for issue in issues) for lang in SUPPORTED_LANGUAGES}


class BackgroundPoller:
    """
    Background worker that periodically polls eero cloud/local state,
    maintains an in-memory RAM cache for instant 0ms UI delivery,
    records historical metrics into SQLite, and triggers alerts/automations.
    """

    def __init__(self):
        self._running: bool = False
        self._task: Optional[asyncio.Task] = None
        self._last_poll_time: Optional[datetime] = None
        
        # In-Memory Cache
        self.cached_network: Dict[str, Any] = {}
        self.cached_eeros: List[Dict[str, Any]] = []
        self.cached_devices: List[Dict[str, Any]] = []
        self.cached_profiles: List[Dict[str, Any]] = []
        self.cached_health_score: int = 100
        self.cached_health_details: Dict[str, Any] = {}
        self.cached_iot_anomalies: List[Dict[str, Any]] = []
        
        # Tracking eero Built-in Echo extender nodes across polling cycles (Issue #96)
        self._known_echo_specs: Dict[str, Dict[str, Any]] = {}

        # Tracking states for alert detection
        self._poll_lock: asyncio.Lock = asyncio.Lock()
        self._known_macs: Set[str] = set()
        self._initial_macs_loaded: bool = False
        self._known_eeros_status: Dict[str, str] = {}
        self._last_night_mode_state: Optional[bool] = None
        self._last_retention_run: Optional[datetime] = None
        self._last_scheduled_speedtest: Optional[datetime] = None
        self._last_digest_date: Optional[str] = None
        self._last_adguard_sync: Optional[datetime] = None
        self._last_eero_news_run: Optional[datetime] = None
        self._prev_device_metrics: Dict[str, Dict[str, Any]] = {}
        self._prev_poll_time: Optional[datetime] = None
        self._prev_connected_wireless_macs: Set[str] = set()

        # Cloud Resilience & Graceful Disconnection (Issue #55)
        self._consecutive_failed_polls: int = 0
        self._last_successful_poll: Optional[datetime] = None
        self.data_stale: bool = False
        self.cloud_status: str = "connected"
        self._cloud_alert_sent: bool = False

    async def start(self):
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._poll_loop())
        log_event(logger, logging.INFO, "log_ops.poller_started", interval=settings.poll_interval)

    async def stop(self):
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        log_event(logger, logging.INFO, "log_ops.poller_stopped")

    def mark_cached_devices_seen(self, macs: Set[str], seen: bool = True):
        """Aggiorna subito il badge NUOVO nella cache RAM, senza attendere il prossimo ciclo di polling."""
        for d in self.cached_devices:
            mac = (d.get("mac") or d.get("mac_address") or "").lower()
            if mac not in macs:
                continue
            if seen and d.get("is_new"):
                d.update(is_new=False, is_new_24h=False, new_dismissed=True)
            elif not seen and d.get("new_dismissed"):
                d.update(is_new=True, new_dismissed=False)

    @staticmethod
    def _apply_device_metadata(dev_copy: Dict[str, Any], dev: Dict[str, Any], meta: Dict[str, Any]):
        """Applica i metadati locali (nome, categoria, icona, note, flag) a una copia del dispositivo."""
        dev_copy["custom_name"] = meta.get("custom_name") or dev.get("nickname") or dev.get("hostname")

        # Categoria & Icona (Issue #13): priorità personalizzazione utente > categoria nativa eero > fallback
        meta_cat = meta.get("category")
        if meta_cat and str(meta_cat).strip() and str(meta_cat).strip() != "Altro":
            dev_copy["category"] = str(meta_cat).strip()
        else:
            dev_copy["category"] = dev.get("default_category") or dev.get("category") or "Altro"

        meta_icon = meta.get("custom_icon")
        if meta_icon and str(meta_icon).strip() and str(meta_icon).strip() != "device":
            dev_copy["custom_icon"] = str(meta_icon).strip()
        else:
            dev_copy["custom_icon"] = dev.get("default_icon") or dev.get("custom_icon") or "device"

        dev_copy["custom_notes"] = meta.get("custom_notes", "")
        dev_copy["is_favorite"] = bool(meta.get("is_favorite", False))
        dev_copy["is_low_latency_target"] = bool(meta.get("is_low_latency_target", False))
        dev_copy["dns_sync_excluded"] = bool(meta.get("dns_sync_excluded", False))
        dev_copy["is_echo_builtin"] = bool(meta.get("is_echo_builtin", False))
        dev_copy["echo_builtin_eligible"] = is_echo_builtin_eligible(dev_copy)

    def update_cached_device_metadata(self, mac: str, meta: Dict[str, Any]):
        """Aggiorna subito i metadati del dispositivo nella cache RAM, senza attendere il prossimo ciclo di polling."""
        mac = (mac or "").lower()
        mac_clean = mac.replace(":", "").replace("-", "").strip()
        updated_ids: Set[str] = set()
        for d in self.cached_devices:
            if (d.get("mac") or d.get("mac_address") or "").lower() == mac:
                # Il dict in cache contiene già default_category/default_icon di eero, quindi fa da sorgente
                self._apply_device_metadata(d, dict(d), meta)
                for id_key in ("id", "serial"):
                    raw_id = str(d.get(id_key) or "").strip().lower()
                    if raw_id:
                        updated_ids.add(raw_id)

        # Riconcilia immediatamente i nodi Echo se un dispositivo è stato rinominato o abilitato/disabilitato come eero Built-in (Issue #135)
        if ("is_echo_builtin" in meta or "custom_name" in meta) and self.cached_eeros:
            if isinstance(self._known_echo_specs, dict) and (mac_clean or updated_ids):
                stale_keys = []
                for k, spec in self._known_echo_specs.items():
                    if not isinstance(spec, dict):
                        continue
                    s_mac = str(spec.get("mac") or "").replace(":", "").replace("-", "").strip().lower()
                    s_id = str(spec.get("id") or "").strip().lower()
                    if (mac_clean and s_mac == mac_clean) or (s_id and s_id in updated_ids):
                        stale_keys.append(k)
                for k in stale_keys:
                    self._known_echo_specs.pop(k, None)
            base_physical = [n for n in self.cached_eeros if not n.get("is_echo_node")]
            self.cached_eeros = self.reconcile_echo_extender_nodes(
                base_physical, self.cached_devices, self.cached_network, self._known_echo_specs
            )

    def invalidate_cache(self):
        """Invalida completamente la cache in RAM per consentire l'hot-swap immediato tra reti."""
        self.cached_network = {}
        self.cached_eeros = []
        self.cached_devices = []
        self.cached_profiles = []
        self.cached_health_score = 100
        self.cached_health_details = {}
        self.cached_iot_anomalies = []
        self._prev_device_metrics = {}
        log_event(logger, logging.INFO, "log_ops.poller_cache_invalidated")

    def patch_cached_eero_led(self, eero_id: Optional[str], led_on: bool, led_brightness: Optional[int] = None):
        """Aggiorna in-place stato/luminosità LED nei nodi in cache senza svuotare la topologia."""
        clean_target = str(eero_id).split("/")[-1] if eero_id else None
        for node in self.cached_eeros or []:
            if not isinstance(node, dict):
                continue
            if clean_target is None:
                if node.get("is_echo_node"):
                    continue
            else:
                node_ids = {
                    str(node.get("id") or "").split("/")[-1],
                    str(node.get("serial") or ""),
                    str(node.get("url") or "").split("/")[-1],
                }
                if clean_target not in node_ids:
                    continue
            node["led_on"] = bool(led_on)
            if led_brightness is not None:
                node["led_brightness"] = max(0, min(100, int(led_brightness)))

    def get_cached_state(self) -> Dict[str, Any]:
        """Restituisce istantaneamente lo stato in RAM con latenza zero."""
        return {
            "network": self.cached_network,
            "eeros": self.cached_eeros,
            "devices": self.cached_devices,
            "profiles": self.cached_profiles,
            "health_score": self.cached_health_score,
            "health_details": self.cached_health_details,
            "iot_anomalies": self.cached_iot_anomalies,
            "last_poll_time": self._last_successful_poll.isoformat() if self._last_successful_poll else (self._last_poll_time.isoformat() if self._last_poll_time else None),
            "last_successful_poll": self._last_successful_poll.isoformat() if self._last_successful_poll else None,
            "data_stale": self.data_stale,
            "cloud_status": self.cloud_status,
            "consecutive_failed_polls": self._consecutive_failed_polls,
            "is_authenticated": eero_client.is_authenticated,
            "demo_mode": settings.demo_mode or (eero_client.user_token and eero_client.user_token.startswith("demo_")),
            "active_network_id": eero_client.current_network_id,
            "available_networks": eero_client.get_available_networks(),
        }

    async def poll_once(self):
        """Esegue un ciclo di polling immediato e aggiorna la cache."""
        await self._poll_and_cache()

    def calculate_health_details(
        self,
        network_details: Dict[str, Any],
        eeros: List[Dict[str, Any]],
        enriched_devices: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Calcola la diagnostica a 4 pilastri, penalità attive e raccomandazioni (Issue #15)."""
        penalties = []
        recommendations = []
        recommendations_i18n = []
        lang_now = current_language()

        def add_recommendation(text_i18n: Dict[str, str]) -> None:
            recommendations.append(text_i18n[lang_now])
            recommendations_i18n.append(text_i18n)

        # 1. Mesh Topology & Nodes (Max 40 pt)
        mesh_max = 40
        mesh_score = mesh_max
        mesh_issues: List[Dict[str, str]] = []

        offline_nodes = [e for e in eeros if e.get("status") not in ("online", "green", "rebooting")]
        if offline_nodes:
            deduction = len(offline_nodes) * 20
            mesh_score = max(0, mesh_score - deduction)
            names_i18n = {
                lang: [e.get("name") or e.get("location") or tr("health.fallback_node_name", lang=lang) for e in offline_nodes]
                for lang in SUPPORTED_LANGUAGES
            }
            names_str_i18n = {lang: ", ".join(names) for lang, names in names_i18n.items()}
            mesh_issues.append(_tr_each("health.issue_offline_nodes", count=len(offline_nodes), names=names_str_i18n))
            title_i18n = tr_all("health.penalty_offline_nodes_title")
            description_i18n = tr_all("health.penalty_offline_nodes_desc", count=len(offline_nodes))
            penalties.append({
                "id": "offline_nodes",
                "pillar": "mesh_topology",
                "title": title_i18n[lang_now],
                "title_i18n": title_i18n,
                "impact": -min(deduction, mesh_max),
                "severity": "critical",
                "description": description_i18n[lang_now],
                "description_i18n": description_i18n,
                "affected_items": names_i18n[lang_now],
                "affected_items_i18n": names_i18n
            })
            add_recommendation(_tr_each("health.rec_offline_nodes", names=names_str_i18n))

        # Verifica degradamento backhaul su nodi wireless o cablati
        degraded_backhaul_nodes: List[Dict[str, str]] = []
        for e in eeros:
            if e.get("status") in ("online", "green") and not e.get("is_gateway"):
                rssi = e.get("signal_rssi")
                if isinstance(rssi, (int, float)) and rssi < -75:
                    degraded_backhaul_nodes.append(tr_all("health.item_weak_backhaul", name=e.get("name"), rssi=rssi))
                backhaul_str = str(e.get("backhaul_type") or "").lower()
                if "100 mbps" in backhaul_str or "100m" in backhaul_str:
                    degraded_backhaul_nodes.append(tr_all("health.item_cable_100", name=e.get("name")))

        if degraded_backhaul_nodes and mesh_score > 5:
            backhaul_deduction = min(len(degraded_backhaul_nodes) * 5, 10)
            mesh_score = max(0, mesh_score - backhaul_deduction)
            mesh_issues.append(tr_all("health.issue_degraded_backhaul", count=len(degraded_backhaul_nodes)))
            title_i18n = tr_all("health.penalty_degraded_backhaul_title")
            description_i18n = tr_all("health.penalty_degraded_backhaul_desc")
            penalties.append({
                "id": "degraded_backhaul",
                "pillar": "mesh_topology",
                "title": title_i18n[lang_now],
                "title_i18n": title_i18n,
                "impact": -backhaul_deduction,
                "severity": "warning",
                "description": description_i18n[lang_now],
                "description_i18n": description_i18n,
                "affected_items": [item[lang_now] for item in degraded_backhaul_nodes],
                "affected_items_i18n": {lang: [item[lang] for item in degraded_backhaul_nodes] for lang in SUPPORTED_LANGUAGES}
            })
            add_recommendation(tr_all("health.rec_degraded_backhaul"))

        mesh_status = "optimal" if mesh_score >= 35 else ("warning" if mesh_score >= 20 else "critical")
        mesh_summary_i18n = _join_issues(mesh_issues) if mesh_issues else tr_all(
            "health.mesh_summary_ok", online=len(eeros) - len(offline_nodes), total=len(eeros)
        )

        # 2. WAN & Gateway Connectivity (Max 30 pt)
        wan_max = 30
        wan_score = wan_max
        wan_issues: List[Dict[str, str]] = []

        is_wan_online = network_details.get("status") in ("online", "green")
        if not is_wan_online:
            wan_score = 0
            wan_issues.append(tr_all("health.issue_wan_offline"))
            title_i18n = tr_all("health.penalty_wan_offline_title")
            description_i18n = tr_all("health.penalty_wan_offline_desc")
            penalties.append({
                "id": "wan_offline",
                "pillar": "wan_gateway",
                "title": title_i18n[lang_now],
                "title_i18n": title_i18n,
                "impact": -wan_max,
                "severity": "critical",
                "description": description_i18n[lang_now],
                "description_i18n": description_i18n,
                "affected_items": [tr("health.item_wan_gateway")],
                "affected_items_i18n": {lang: [tr("health.item_wan_gateway", lang=lang)] for lang in SUPPORTED_LANGUAGES}
            })
            add_recommendation(tr_all("health.rec_wan_offline"))
        else:
            sp = network_details.get("speedtest") or {}
            ping_val = float(sp.get("ping_ms") or 0.0)
            ping_str = f"{ping_val:.1f}"
            if ping_val > 80.0:
                wan_score = max(10, wan_score - 10)
                wan_issues.append(tr_all("health.issue_high_latency", ping=ping_str))
                title_i18n = tr_all("health.penalty_high_latency_title")
                description_i18n = tr_all("health.penalty_high_latency_desc", ping=ping_str)
                penalties.append({
                    "id": "high_wan_latency",
                    "pillar": "wan_gateway",
                    "title": title_i18n[lang_now],
                    "title_i18n": title_i18n,
                    "impact": -10,
                    "severity": "warning",
                    "description": description_i18n[lang_now],
                    "description_i18n": description_i18n,
                    "affected_items": [tr("health.item_ping_gateway", ping=ping_str)],
                    "affected_items_i18n": {lang: [tr("health.item_ping_gateway", ping=ping_str, lang=lang)] for lang in SUPPORTED_LANGUAGES}
                })
                add_recommendation(tr_all("health.rec_high_latency"))
            elif ping_val > 45.0:
                wan_score = max(20, wan_score - 5)
                wan_issues.append(tr_all("health.issue_moderate_latency", ping=ping_str))
                title_i18n = tr_all("health.penalty_moderate_latency_title")
                description_i18n = tr_all("health.penalty_moderate_latency_desc", ping=ping_str)
                penalties.append({
                    "id": "moderate_wan_latency",
                    "pillar": "wan_gateway",
                    "title": title_i18n[lang_now],
                    "title_i18n": title_i18n,
                    "impact": -5,
                    "severity": "info",
                    "description": description_i18n[lang_now],
                    "description_i18n": description_i18n,
                    "affected_items": [tr("health.item_ping", ping=ping_str)],
                    "affected_items_i18n": {lang: [tr("health.item_ping", ping=ping_str, lang=lang)] for lang in SUPPORTED_LANGUAGES}
                })

        wan_status = "optimal" if wan_score >= 25 else ("warning" if wan_score >= 15 else "critical")
        if wan_issues:
            wan_summary_i18n = _join_issues(wan_issues)
        else:
            public_ip = network_details.get("public_ip")
            wan_summary_i18n = _tr_each(
                "health.wan_summary_ok",
                ip=public_ip if public_ip is not None else tr_all("health.not_available"),
            )

        # 3. Client Wi-Fi Signal Quality (Max 20 pt)
        client_max = 20
        client_score = client_max
        client_issues: List[Dict[str, str]] = []

        connected_clients = [d for d in enriched_devices if d.get("connected")]
        wireless_connected = [d for d in connected_clients if d.get("wireless")]

        weak_devices: List[Dict[str, str]] = []
        critical_devices: List[Dict[str, str]] = []
        for d in wireless_connected:
            rssi = d.get("signal_rssi")
            if isinstance(rssi, (int, float)):
                d_name = d.get("custom_name") or d.get("nickname") or d.get("hostname") or d.get("mac") or tr_all("health.fallback_device_name")
                eero_name = d.get("connected_eero_name") or "eero"
                item_label = _tr_each("health.item_weak_client", device=d_name, rssi=rssi, node=eero_name)
                if rssi < -82:
                    critical_devices.append(item_label)
                elif rssi < -75:
                    weak_devices.append(item_label)

        total_degraded = len(weak_devices) + len(critical_devices)
        if total_degraded > 0:
            deduction = (len(weak_devices) * 2) + (len(critical_devices) * 3)
            deduction = min(deduction, 18)
            client_score = max(2, client_score - deduction)
            all_affected = critical_devices + weak_devices
            client_issues.append(tr_all("health.issue_weak_clients", count=total_degraded))
            title_i18n = tr_all("health.penalty_weak_clients_title")
            description_i18n = tr_all("health.penalty_weak_clients_desc", count=total_degraded)
            penalties.append({
                "id": "weak_client_signal",
                "pillar": "client_signal",
                "title": title_i18n[lang_now],
                "title_i18n": title_i18n,
                "impact": -deduction,
                "severity": "warning" if len(critical_devices) == 0 else "critical",
                "description": description_i18n[lang_now],
                "description_i18n": description_i18n,
                "affected_items": [item[lang_now] for item in all_affected[:6]],
                "affected_items_i18n": {lang: [item[lang] for item in all_affected[:6]] for lang in SUPPORTED_LANGUAGES}
            })
            devices_i18n = {lang: ", ".join(item[lang] for item in all_affected[:3]) for lang in SUPPORTED_LANGUAGES}
            add_recommendation(_tr_each("health.rec_weak_clients", devices=devices_i18n))

        client_status = "optimal" if client_score >= 18 else ("warning" if client_score >= 10 else "critical")
        client_summary_i18n = _join_issues(client_issues) if client_issues else tr_all(
            "health.client_summary_ok", count=len(wireless_connected)
        )

        # 4. Channel Distribution & Density (Max 10 pt)
        channel_max = 10
        channel_score = channel_max
        channel_issues: List[Dict[str, str]] = []

        c_6g = sum(1 for d in wireless_connected if "6" in str(d.get("wireless_band", "")))
        c_5g = sum(1 for d in wireless_connected if "5" in str(d.get("wireless_band", "")))
        c_24g = sum(1 for d in wireless_connected if "2.4" in str(d.get("wireless_band", "")))
        total_w = len(wireless_connected)

        if total_w >= 6 and (c_24g / total_w) > 0.70 and (c_5g + c_6g) > 0:
            channel_score = max(5, channel_score - 3)
            channel_issues.append(tr_all("health.issue_band_24"))
            title_i18n = tr_all("health.penalty_band_24_title")
            description_i18n = tr_all("health.penalty_band_24_desc", count=c_24g, total=total_w)
            penalties.append({
                "id": "band_24_crowding",
                "pillar": "channel_density",
                "title": title_i18n[lang_now],
                "title_i18n": title_i18n,
                "impact": -3,
                "severity": "info",
                "description": description_i18n[lang_now],
                "description_i18n": description_i18n,
                "affected_items": [
                    tr("health.item_band_clients", band="2.4 GHz", count=c_24g),
                    tr("health.item_band_clients", band="5 GHz", count=c_5g),
                    tr("health.item_band_clients", band="6 GHz", count=c_6g),
                ],
                "affected_items_i18n": {
                    lang: [
                        tr("health.item_band_clients", band="2.4 GHz", count=c_24g, lang=lang),
                        tr("health.item_band_clients", band="5 GHz", count=c_5g, lang=lang),
                        tr("health.item_band_clients", band="6 GHz", count=c_6g, lang=lang),
                    ]
                    for lang in SUPPORTED_LANGUAGES
                }
            })
            band_steering_active = bool(
                (network_details or {}).get("band_steering")
                or ((network_details or {}).get("features") or {}).get("band_steering")
            )
            add_recommendation(
                tr_all("health.rec_band_24_bs_active") if band_steering_active else tr_all("health.rec_band_24")
            )

        if len(eeros) > 1 and total_w >= 8:
            for node in eeros:
                cnt = node.get("connected_clients_count", 0)
                if cnt / len(connected_clients) > 0.80 and cnt >= 15:
                    node_name = node.get("name") or tr_all("health.fallback_node_short")
                    channel_score = max(4, channel_score - 3)
                    channel_issues.append(_tr_each("health.issue_node_overload", node=node_name, count=cnt))
                    title_i18n = tr_all("health.penalty_node_overload_title")
                    description_i18n = _tr_each("health.penalty_node_overload_desc", node=node_name)
                    penalties.append({
                        "id": "node_overload",
                        "pillar": "channel_density",
                        "title": title_i18n[lang_now],
                        "title_i18n": title_i18n,
                        "impact": -3,
                        "severity": "info",
                        "description": description_i18n[lang_now],
                        "description_i18n": description_i18n,
                        "affected_items": [_tr_each("health.item_node_clients", node=node_name, count=cnt)[lang_now]],
                        "affected_items_i18n": {
                            lang: [_tr_each("health.item_node_clients", node=node_name, count=cnt)[lang]]
                            for lang in SUPPORTED_LANGUAGES
                        }
                    })
                    break

        channel_status = "optimal" if channel_score >= 8 else ("warning" if channel_score >= 5 else "critical")
        channel_summary_i18n = _join_issues(channel_issues) if channel_issues else tr_all(
            "health.channel_summary_ok", c6=c_6g, c5=c_5g, c24=c_24g
        )

        # Calcolo Score Finale (1 - 100)
        total_score = mesh_score + wan_score + client_score + channel_score
        final_score = max(5, min(100, total_score))

        overall_status = "optimal" if final_score >= 90 else ("good" if final_score >= 70 else ("warning" if final_score >= 50 else "critical"))

        if not recommendations:
            add_recommendation(tr_all("health.rec_all_optimal"))

        # Diagnostica Intelligente AI & Roaming Advisor (v1.6.0 Modulo 1)
        from app.services.diagnostics_service import diagnostics_service

        roaming_info = diagnostics_service.analyze_roaming_advisor(enriched_devices, eeros)
        recent_anomalies = getattr(self, "cached_iot_anomalies", [])
        ai_summary = diagnostics_service.generate_health_summary(
            health_details={
                "score": final_score,
                "status": overall_status,
                "penalties": penalties,
            },
            network_details=network_details,
            eeros=eeros,
            devices=enriched_devices,
            roaming_info=roaming_info,
            recent_anomalies=recent_anomalies,
        )

        return {
            "score": final_score,
            "status": overall_status,
            "penalties": penalties,
            "pillars": {
                "mesh_topology": {
                    "key": "mesh_topology",
                    "score": mesh_score,
                    "max_score": mesh_max,
                    "status": mesh_status,
                    "summary": mesh_summary_i18n[lang_now],
                    "summary_i18n": mesh_summary_i18n
                },
                "wan_gateway": {
                    "key": "wan_gateway",
                    "score": wan_score,
                    "max_score": wan_max,
                    "status": wan_status,
                    "summary": wan_summary_i18n[lang_now],
                    "summary_i18n": wan_summary_i18n
                },
                "client_signal": {
                    "key": "client_signal",
                    "score": client_score,
                    "max_score": client_max,
                    "status": client_status,
                    "summary": client_summary_i18n[lang_now],
                    "summary_i18n": client_summary_i18n,
                    "weak_count": total_degraded,
                },
                "channel_density": {
                    "key": "channel_density",
                    "score": channel_score,
                    "max_score": channel_max,
                    "status": channel_status,
                    "summary": channel_summary_i18n[lang_now],
                    "summary_i18n": channel_summary_i18n,
                    "counts": {
                        "band_6ghz": c_6g,
                        "band_5ghz": c_5g,
                        "band_24ghz": c_24g,
                        "wired": sum(1 for d in connected_clients if not d.get("wireless"))
                    }
                }
            },
            "recommendations": recommendations,
            "recommendations_i18n": recommendations_i18n,
            "ai_summary": ai_summary,
            "roaming_advisor": roaming_info,
            "iot_anomalies": recent_anomalies,
            "action_checklist": ai_summary.get("checklist", []),
            "metrics": {
                "total_nodes": len(eeros),
                "online_nodes": len(eeros) - len(offline_nodes),
                "offline_nodes": len(offline_nodes),
                "connected_clients": len(connected_clients),
                "wireless_clients": len(wireless_connected),
                "weak_signal_clients": total_degraded,
                "ping_ms": float(network_details.get("speedtest", {}).get("ping_ms") or 0.0),
                "sticky_roaming_clients": roaming_info.get("sticky_count", 0),
                "iot_anomalies_count": len(recent_anomalies),
            }
        }

    async def _poll_loop(self):
        # Primo popolamento immediato
        await self._poll_and_cache()
        
        while self._running:
            try:
                base_interval = int(await db_service.get_setting("poll_interval", str(settings.poll_interval)))
                if self._consecutive_failed_polls > 0:
                    # Progressive backoff durante disconnessione o indisponibilità cloud (max 120s)
                    poll_interval = min(120, base_interval * min(self._consecutive_failed_polls + 1, 4))
                else:
                    poll_interval = base_interval
                await asyncio.sleep(poll_interval)
                await self._poll_and_cache()
                await self._run_periodic_jobs()
            except asyncio.CancelledError:
                break
            except Exception as e:
                log_event(logger, logging.ERROR, "log_ops.poll_loop_failed", exc_info=True, error=str(e))
                await asyncio.sleep(10)

    @staticmethod
    def _is_demo_mac_or_device(dev_or_mac: Any) -> bool:
        """Restituisce True se il dispositivo o MAC appartiene al dataset simulato di Demo Mode (Issue #112)."""
        if isinstance(dev_or_mac, dict):
            mac = str(dev_or_mac.get("mac") or dev_or_mac.get("mac_address") or "").lower().strip()
            dev_id = str(dev_or_mac.get("id") or "").lower().strip()
            return mac.startswith(("00:1a:2b:3c:4d:", "aa:bb:cc:dd:ee:")) or dev_id.startswith(("dev_demo_", "dev_b2_"))
        if isinstance(dev_or_mac, str):
            m = dev_or_mac.lower().strip()
            return m.startswith(("00:1a:2b:3c:4d:", "aa:bb:cc:dd:ee:"))
        return False

    async def _poll_and_cache(self):
        async with self._poll_lock:
            await self._poll_and_cache_locked()

    async def _poll_and_cache_locked(self):
        try:
            # Caricamento iniziale MAC noti dal database SQLite (escludendo eventuali MAC demo residui)
            if not self._initial_macs_loaded:
                try:
                    db_macs = {
                        m for m in await db_service.get_known_device_macs()
                        if not self._is_demo_mac_or_device(m)
                    }
                    self._known_macs.update(db_macs)
                    if db_macs:
                        self._initial_macs_loaded = True
                except Exception as e:
                    log_event(logger, logging.WARNING, "log_ops.known_macs_load_failed", error=str(e))

            # 1. Recupero dati da eero client con resilienza ad outage/timeout cloud (Issue #55)
            try:
                network_details = await eero_client.get_network_details()
                eeros = await eero_client.get_eeros()
                devices = await eero_client.get_devices()
            except Exception as e:
                self._consecutive_failed_polls += 1
                self.data_stale = True
                err_str = str(e).lower()
                status_code = getattr(getattr(e, "response", None), "status_code", None)
                if status_code == 401 or "401" in err_str or "unauthorized" in err_str or "expired" in err_str:
                    self.cloud_status = "unauthorized"
                else:
                    self.cloud_status = "unreachable"

                log_event(logger, logging.WARNING, "log_ops.cloud_poll_failed",
                    count=self._consecutive_failed_polls, status=self.cloud_status, error=str(e),
                )

                if self._consecutive_failed_polls >= 3 and not self._cloud_alert_sent:
                    self._cloud_alert_sent = True
                    asyncio.create_task(notification_service.notify_cloud_unreachable(
                        reason=self.cloud_status,
                        consecutive_failures=self._consecutive_failed_polls
                    ))
                # Interrompi il ciclo senza aggiornare il timestamp di poll né i nodi/allarmi falsi
                return

            # Se la chiamata ha avuto successo e l'allarme era attivo, notifica il ripristino
            if self._cloud_alert_sent:
                asyncio.create_task(notification_service.notify_cloud_recovered())
                self._cloud_alert_sent = False

            self._consecutive_failed_polls = 0
            self.data_stale = False
            self.cloud_status = "connected"

            try:
                profiles = await eero_client.get_profiles()
            except Exception as ep:
                log_event(logger, logging.WARNING, "log_ops.profiles_fetch_failed", error=str(ep))
                profiles = []

            try:
                forwards_res = await eero_client.get_forwards_and_reservations()
                cloud_reservations = {}
                # Mappa di supporto per correlare MAC se la reservation contiene solo device URL o ID
                dev_lookup = {}
                for d in devices:
                    if isinstance(d, dict):
                        d_mac = (d.get("mac") or d.get("mac_address") or "").lower().strip()
                        if d_mac:
                            if d.get("id"):
                                dev_lookup[str(d["id"])] = d_mac
                            if d.get("url"):
                                dev_lookup[str(d["url"])] = d_mac
                            if d.get("ip"):
                                dev_lookup[str(d["ip"])] = d_mac

                for r in forwards_res.get("reservations", []):
                    if not isinstance(r, dict):
                        continue
                    r_mac = (r.get("mac") or r.get("mac_address") or "").lower().strip()
                    r_ip = (r.get("ip") or r.get("ip_address") or "").strip()
                    r_dev = str(r.get("device") or r.get("device_id") or "")
                    if not r_mac and r_dev:
                        r_mac = dev_lookup.get(r_dev) or dev_lookup.get(r_dev.split("/")[-1]) or ""
                    if not r_mac and r_ip:
                        r_mac = dev_lookup.get(r_ip) or ""
                    if r_mac and r_ip:
                        cloud_reservations[r_mac] = r_ip
            except Exception as e:
                log_event(logger, logging.WARNING, "log_ops.reservations_fetch_failed", error=str(e))
                cloud_reservations = {}

            # Costruzione mappa dispositivi -> profili per arricchimento immediato
            device_to_profile: Dict[str, Dict[str, Any]] = {}
            for prof in profiles:
                p_id = str(prof.get("id") or "")
                p_name = prof.get("name")
                for p_dev in prof.get("devices", []):
                    if isinstance(p_dev, dict):
                        p_mac = (p_dev.get("mac") or p_dev.get("mac_address") or "").lower()
                        p_dev_id = str(p_dev.get("id") or "")
                        p_dev_url = str(p_dev.get("url") or "")
                        if p_mac:
                            device_to_profile[p_mac] = {"profile_id": p_id, "profile_name": p_name}
                        if p_dev_id:
                            device_to_profile[p_dev_id] = {"profile_id": p_id, "profile_name": p_name}
                        if p_dev_url:
                            device_to_profile[p_dev_url] = {"profile_id": p_id, "profile_name": p_name}
                    elif isinstance(p_dev, str):
                        device_to_profile[p_dev] = {"profile_id": p_id, "profile_name": p_name}
                        device_to_profile[p_dev.split("/")[-1]] = {"profile_id": p_id, "profile_name": p_name}

            # 2. Arricchimento dispositivi con metadati locali, profilo utente cloud, Reverse NDP IPs (Issue #57) e First Seen (Issue #60)
            metadata_map = await db_service.get_all_device_metadata()
            discovered_ips_map = await db_service.get_all_discovered_ips_map()
            raw_known_devices_map = await db_service.get_all_known_devices_map()
            known_devices_map = {
                m: v for m, v in raw_known_devices_map.items()
                if not self._is_demo_mac_or_device(m)
            }
            self._known_macs = {m for m in self._known_macs if not self._is_demo_mac_or_device(m)}

            # Rileva se il ciclo corrente sta leggendo il dataset simulato Demo Mode (es. prima del primo login - Issue #112)
            has_non_demo_data = bool(
                (network_details and network_details.get("id") and not str(network_details.get("id") or "").startswith("network_demo_"))
                or (devices and any(not self._is_demo_mac_or_device(d) for d in devices if isinstance(d, dict)))
            )
            is_demo_poll = bool(
                str((network_details or {}).get("id") or "").startswith("network_demo_")
                or (devices and all(self._is_demo_mac_or_device(d) for d in devices if isinstance(d, dict)))
                or (not has_non_demo_data and (getattr(eero_client, "is_demo_mode", False) or settings.demo_mode or not getattr(eero_client, "is_authenticated", True)))
            )

            enriched_devices = []
            device_metrics_batch = []
            
            total_dl_rate = 0.0
            total_ul_rate = 0.0
            total_rx = 0.0
            total_tx = 0.0

            now_utc = datetime.now(timezone.utc)
            dt_poll = (now_utc - self._prev_poll_time).total_seconds() if self._prev_poll_time else float(settings.poll_interval)
            dt_poll = max(1.0, min(120.0, dt_poll))

            if not self._initial_macs_loaded and known_devices_map and not is_demo_poll:
                self._known_macs.update(m.lower() for m in known_devices_map.keys())
                self._initial_macs_loaded = True

            is_initial_discovery = len(self._known_macs) == 0 and len(known_devices_map) == 0

            for dev in devices:
                mac = (dev.get("mac") or dev.get("mac_address") or "").lower()
                dev_id_str = str(dev.get("id") or "")
                dev_url_str = str(dev.get("url") or "")
                meta = metadata_map.get(mac, {})
                cloud_res_ip = cloud_reservations.get(mac)
                static_ip_val = cloud_res_ip or meta.get("static_ip", "")
                is_static = bool(cloud_res_ip or meta.get("static_ip") or dev.get("is_static"))
                
                # Profilo utente associato (da mappa profiles o dal campo diretto del dispositivo)
                prof_info = device_to_profile.get(mac) or device_to_profile.get(dev_id_str) or device_to_profile.get(dev_url_str) or {}
                if not prof_info and isinstance(dev.get("profile"), dict):
                    d_prof = dev["profile"]
                    prof_info = {
                        "profile_id": str(d_prof.get("id") or (d_prof.get("url", "").split("/")[-1] if d_prof.get("url") else "")),
                        "profile_name": d_prof.get("name")
                    }
                
                final_prof_id, final_prof_name = self._resolve_device_profile(
                    meta.get("profile_id"), prof_info, profiles, is_demo_poll
                )
                
                dev_copy = dict(dev)
                dev_copy["mac"] = mac
                dev_copy["profile_id"] = final_prof_id
                dev_copy["profile_name"] = final_prof_name
                self._apply_device_metadata(dev_copy, dev, meta)
                dev_copy["static_ip"] = static_ip_val
                dev_copy["is_static"] = is_static
                is_prof_paused = False
                if final_prof_id:
                    target_p = next((p for p in profiles if str(p.get("id")) == str(final_prof_id) or p.get("url", "").endswith(str(final_prof_id))), None)
                    if target_p and (target_p.get("paused") is True or target_p.get("is_paused") is True):
                        is_prof_paused = True

                is_cloud_paused = bool(dev.get("paused") is True or dev.get("is_paused") is True or is_prof_paused)
                dev_copy["paused"] = is_cloud_paused
                dev_copy["is_paused"] = is_cloud_paused
                dev_copy["is_local_paused"] = False

                # Contatori hardware e calcolo volumi da pacchetti fisici reali (Stima Hardware in Tempo Reale)
                rx_b = float(dev_copy.get("rx_bytes") or 0.0)
                tx_b = float(dev_copy.get("tx_bytes") or 0.0)
                rx_pkts = int(dev_copy.get("rx_packets") or 0)
                tx_pkts = int(dev_copy.get("tx_packets") or 0)
                if rx_b == 0.0 and rx_pkts > 0:
                    rx_b = float(rx_pkts * 1420.0)
                    dev_copy["rx_bytes"] = rx_b
                if tx_b == 0.0 and tx_pkts > 0:
                    tx_b = float(tx_pkts * 280.0)
                    dev_copy["tx_bytes"] = tx_b

                # Arricchimento Reverse NDP / Discovered IPs (Issue #57, #88)
                disc_for_dev = discovered_ips_map.get(mac, [])
                if disc_for_dev:
                    ula_disc = [d for d in disc_for_dev if str(d.get("ip_type") or "").upper() == "ULA"][:5]
                    non_ula_disc = [d for d in disc_for_dev if str(d.get("ip_type") or "").upper() != "ULA"]
                    capped_disc = ula_disc + non_ula_disc

                    existing_ula = list(dev_copy.get("ipv6_ula") or [])
                    existing_all_v6 = list(dev_copy.get("ipv6_addresses") or [])
                    existing_details = list(dev_copy.get("ipv6_details") or [])

                    for disc in capped_disc:
                        d_ip = disc.get("ip_address")
                        d_type = (disc.get("ip_type") or "ULA").upper()
                        d_src = disc.get("source") or "ndp_enrichment"
                        if not d_ip:
                            continue

                        if d_ip not in existing_ula and d_type == "ULA":
                            existing_ula.append(d_ip)
                        if d_ip not in existing_all_v6:
                            existing_all_v6.append(d_ip)

                        if not any(entry.get("address") == d_ip for entry in existing_details):
                            existing_details.append({
                                "address": d_ip,
                                "type": d_type,
                                "scope": "local" if d_type == "ULA" else "global",
                                "origin": "ndp_discovered",
                                "source": d_src
                            })

                    dev_copy["ipv6_ula"] = existing_ula
                    dev_copy["ipv6_addresses"] = existing_all_v6
                    dev_copy["ipv6_all"] = existing_all_v6
                    dev_copy["ipv6_details"] = existing_details
                    dev_copy["has_discovered_ips"] = True
                    dev_copy["discovered_ips"] = capped_disc

                    # Promuovi a primario se il dispositivo non aveva IPv6 o aveva solo link-local
                    if not dev_copy.get("ipv6") or str(dev_copy.get("ipv6")).lower().startswith("fe80:"):
                        if existing_ula:
                            dev_copy["ipv6"] = existing_ula[0]

                # First Seen & New Device Detection (Issue #60 - @DannyFeliz)
                known_dev_entry = known_devices_map.get(mac, {})
                first_seen_str = known_dev_entry.get("first_seen")
                if not first_seen_str:
                    first_seen_str = now_utc.strftime("%Y-%m-%d %H:%M:%S")

                dev_copy["first_seen"] = first_seen_str
                is_new_24h = False
                is_new_7d = False
                try:
                    fs_clean = str(first_seen_str).replace("Z", "+00:00")
                    if "T" in fs_clean:
                        fs_dt = datetime.fromisoformat(fs_clean)
                    else:
                        fs_dt = datetime.strptime(fs_clean[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
                    if fs_dt.tzinfo is None:
                        fs_dt = fs_dt.replace(tzinfo=timezone.utc)
                    age_sec = (now_utc - fs_dt).total_seconds()
                    is_new_24h = 0 <= age_sec <= 86400
                    is_new_7d = 0 <= age_sec <= (86400 * 7)
                except Exception:
                    pass

                # Normalizza signal_rssi a intero se presente come stringa con unità o in campi annidati (Issue #110)
                if dev_copy.get("wireless"):
                    raw_sig = dev_copy.get("signal_rssi")
                    if raw_sig is None:
                        raw_sig = dev_copy.get("rssi") if dev_copy.get("rssi") is not None else dev_copy.get("signal")
                    if raw_sig is None and isinstance(dev_copy.get("connectivity"), dict):
                        raw_sig = (
                            dev_copy["connectivity"].get("signal")
                            or dev_copy["connectivity"].get("signal_avg")
                            or dev_copy["connectivity"].get("rx_rssi")
                            or dev_copy["connectivity"].get("rssi")
                        )
                    parsed_sig = db_service.parse_rssi_int(raw_sig)
                    if parsed_sig is not None:
                        dev_copy["signal_rssi"] = parsed_sig

                # Badge NUOVO soppresso per i dispositivi della prima scansione (già in rete) o segnati come visti
                is_baseline = bool(known_dev_entry.get("baseline")) or ((is_initial_discovery or is_demo_poll) and not known_dev_entry)
                is_acknowledged = bool(known_dev_entry.get("acknowledged_at"))
                dev_copy["is_new"] = is_new_7d and not (is_baseline or is_acknowledged)
                dev_copy["is_new_24h"] = is_new_24h and not (is_baseline or is_acknowledged)
                dev_copy["is_baseline"] = is_baseline
                dev_copy["new_dismissed"] = is_new_7d and is_acknowledged and not is_baseline

                enriched_devices.append(dev_copy)

                # Gestione Rilevamento Nuovo Dispositivo & Persistenza DB (solo in sessione reale, mai su Demo Mode - Issue #112)
                if mac and not is_demo_poll and not self._is_demo_mac_or_device(dev_copy):
                    if not is_initial_discovery and mac not in self._known_macs:
                        # Nuovo dispositivo autentico rilevato durante l'operatività
                        self._known_macs.add(mac)
                        asyncio.create_task(db_service.register_known_device(
                            mac=mac,
                            hostname=dev_copy.get("custom_name") or dev_copy.get("hostname", ""),
                            ip=dev_copy.get("ip", ""),
                            notified=True
                        ))
                        asyncio.create_task(notification_service.notify_new_device(dev_copy))
                        asyncio.create_task(adguard_service.auto_sync_if_enabled(enriched_devices))
                    else:
                        self._known_macs.add(mac)

            # Se era la primissima discovery assoluta (db vuoto su rete reale), registriamo tutto su SQLite senza inviare notifiche
            if is_initial_discovery and not is_demo_poll and enriched_devices:
                await db_service.register_known_devices_batch(enriched_devices, notified=True, baseline=True)
                self._initial_macs_loaded = True

            # 2.45 Riconciliazione nodi Amazon Echo "eero Built-in" / proxied_nodes (Issue #96)
            eeros = self.reconcile_echo_extender_nodes(eeros, enriched_devices, network_details, self._known_echo_specs)

            # Allineamento stato dispositivi Echo online (Issue #96, #135):
            # Se il dispositivo corrisponde a un nodo Echo Built-in online o con telemetria attiva,
            # impostalo come connesso, contrassegnalo come nodo Echo e sincronizza l'IP se mancante.
            echo_nodes_by_name = {
                str(n.get("name") or n.get("location") or "").strip().lower(): n
                for n in eeros
                if n.get("is_echo_node")
            }
            echo_nodes_by_mac = {
                str(n.get("mac_address") or n.get("mac") or "").replace(":", "").replace("-", "").strip().lower(): n
                for n in eeros
                if n.get("is_echo_node") and (n.get("mac_address") or n.get("mac"))
            }
            if echo_nodes_by_name or echo_nodes_by_mac:
                for dev_copy in enriched_devices:
                    d_name = str(dev_copy.get("hostname") or dev_copy.get("nickname") or dev_copy.get("name") or "").strip().lower()
                    d_mac = str(dev_copy.get("mac") or "").replace(":", "").replace("-", "").strip().lower()
                    matched_node = echo_nodes_by_mac.get(d_mac) or echo_nodes_by_name.get(d_name)
                    if matched_node:
                        dev_copy["is_echo_node"] = True
                        dev_copy["echo_builtin_eligible"] = True
                        if not dev_copy.get("is_echo_builtin"):
                            dev_copy["is_echo_builtin"] = True
                            if d_mac and not is_demo_poll:
                                try:
                                    await db_service.upsert_device_metadata(d_mac, is_echo_builtin=True)
                                except Exception:
                                    pass
                        if matched_node.get("status") in ("online", "active") or dev_copy.get("signal_rssi") is not None:
                            dev_copy["connected"] = True
                        if not dev_copy.get("ip") and matched_node.get("ip"):
                            dev_copy["ip"] = matched_node["ip"]

            # 2.5 Risoluzione robusta dei nodi eero per ciascun dispositivo
            eero_by_key: Dict[str, Dict[str, Any]] = {}
            gateway_node = None
            for node in eeros:
                if node.get("is_gateway") and not gateway_node:
                    gateway_node = node

                n_id = str(node.get("id") or "").strip()
                n_serial = str(node.get("serial") or "").strip()
                n_url = str(node.get("url") or "").strip()
                n_url_tail = n_url.split("/")[-1] if n_url else ""
                n_name = str(node.get("name") or node.get("location") or "").strip()
                n_ip = str(node.get("ip") or "").strip()

                for key in [n_id, n_serial, n_url, n_url_tail, n_name.lower(), n_ip]:
                    if key:
                        eero_by_key[key] = node

            if not gateway_node and eeros:
                gateway_node = eeros[0]

            for dev_copy in enriched_devices:
                cand_keys = [
                    str(dev_copy.get("connected_eero_id") or "").strip(),
                    str(dev_copy.get("connected_eero_url") or "").strip(),
                    str(dev_copy.get("connected_eero_name") or "").strip().lower(),
                ]
                cand_keys = [k for k in cand_keys if k]

                matched_node = None
                for k in cand_keys:
                    if k in eero_by_key:
                        matched_node = eero_by_key[k]
                        break
                    if "/" in k and k.split("/")[-1] in eero_by_key:
                        matched_node = eero_by_key[k.split("/")[-1]]
                        break

                if matched_node:
                    dev_copy["connected_eero_id"] = str(matched_node.get("id") or "")
                    dev_copy["connected_eero_name"] = str(matched_node.get("name") or matched_node.get("location") or "eero")
                elif dev_copy.get("connected"):
                    # Dispositivi cablati o reti a singolo nodo (senza nome nodo già noto): attribuzione automatica al gateway
                    if (
                        not dev_copy.get("wireless")
                        or dev_copy.get("connection_type") == "wired"
                        or (len(eeros) == 1 and not dev_copy.get("connected_eero_name"))
                    ):
                        if gateway_node:
                            dev_copy["connected_eero_id"] = str(gateway_node.get("id") or "")
                            dev_copy["connected_eero_name"] = str(gateway_node.get("name") or gateway_node.get("location") or "Gateway")

            # 3. Distribuzione conteggio client connessi per singolo nodo eero
            for node in eeros:
                n_id = str(node.get("id") or "").strip()
                n_serial = str(node.get("serial") or "").strip()
                n_name = str(node.get("name") or node.get("location") or "").strip().lower()
                n_url = str(node.get("url") or "").strip()
                n_url_tail = n_url.split("/")[-1] if n_url else ""

                node_ident_keys = {k for k in [n_id, n_serial, n_name, n_url, n_url_tail] if k}

                matched_clients = [
                    d for d in enriched_devices
                    if d.get("connected") and (
                        str(d.get("connected_eero_id", "")).strip() in node_ident_keys or
                        str(d.get("connected_eero_name", "")).strip().lower() == n_name or
                        (node.get("is_gateway") and not d.get("connected_eero_id") and not d.get("wireless"))
                    )
                ]
                node["connected_clients_count"] = len(matched_clients)

            # 3.5.1 Calcolo Throughput Real-Time effettivo basato sui delta dei contatori hardware (rx_bytes / tx_bytes)
            now_dt = datetime.now(timezone.utc)
            dt_sec = (now_dt - self._prev_poll_time).total_seconds() if self._prev_poll_time else dt_poll
            dt_sec = max(0.5, min(120.0, dt_sec))

            for dev_copy in enriched_devices:
                mac_key = (dev_copy.get("mac") or "").lower().strip()
                if not mac_key:
                    continue
                rx_now = float(dev_copy.get("rx_bytes") or 0.0)
                tx_now = float(dev_copy.get("tx_bytes") or 0.0)

                calc_down = float(dev_copy.get("download_rate_mbps") or 0.0)
                calc_up = float(dev_copy.get("upload_rate_mbps") or 0.0)

                # eero reports rx_bytes/tx_bytes from the client device's perspective:
                # rx_bytes = client Download, tx_bytes = client Upload (see #151).
                if mac_key in self._prev_device_metrics and dt_sec > 0.5:
                    prev_data = self._prev_device_metrics[mac_key]
                    rx_prev = float(prev_data.get("rx_bytes") or 0.0)
                    tx_prev = float(prev_data.get("tx_bytes") or 0.0)

                    if rx_now >= rx_prev:
                        delta_rx = rx_now - rx_prev
                        rate_down = round((delta_rx * 8.0) / (dt_sec * 1_000_000.0), 2)
                        calc_down = max(calc_down, rate_down)

                    if tx_now >= tx_prev:
                        delta_tx = tx_now - tx_prev
                        rate_up = round((delta_tx * 8.0) / (dt_sec * 1_000_000.0), 2)
                        calc_up = max(calc_up, rate_up)

                dev_copy["download_rate_mbps"] = round(calc_down, 2)
                dev_copy["upload_rate_mbps"] = round(calc_up, 2)
                dev_copy["rx_rate"] = dev_copy["download_rate_mbps"]
                dev_copy["tx_rate"] = dev_copy["upload_rate_mbps"]
                dev_copy["download_bytes"] = rx_now
                dev_copy["upload_bytes"] = tx_now
                self._prev_device_metrics[mac_key] = {"rx_bytes": rx_now, "tx_bytes": tx_now, "timestamp": now_dt}

            self._prev_poll_time = now_dt

            # 3.5 Campionamento continuo Segnale RSSI dispositivi wireless & Rilevamento Uscita/Departure
            if not is_demo_poll:
                wireless_samples = [
                    d for d in enriched_devices
                    if d.get("connected") and d.get("wireless") and d.get("signal_rssi") is not None
                ]
                if wireless_samples:
                    try:
                        await db_service.record_device_signal_samples(wireless_samples, is_demo=0)
                    except Exception as sig_err:
                        log_event(logger, logging.WARNING, "log_ops.signal_sampling_failed", error=str(sig_err))

                # Rilevamento disconnessione / uscita da casa per dispositivi wireless: bonifica campioni transitori
                current_connected_wireless_macs = {
                    str(d.get("mac") or d.get("mac_address") or "").lower().strip()
                    for d in enriched_devices
                    if d.get("connected") and d.get("wireless") and (d.get("mac") or d.get("mac_address"))
                }
                if self._prev_connected_wireless_macs:
                    disconnected_macs = self._prev_connected_wireless_macs - current_connected_wireless_macs
                    for d_mac in disconnected_macs:
                        if d_mac:
                            try:
                                await db_service.prune_device_exit_transient_samples(d_mac, window_minutes=5, threshold_rssi=-75, is_demo=0)
                            except Exception as prune_err:
                                logger.debug(f"Device prune error for {d_mac}: {prune_err}")
                self._prev_connected_wireless_macs = current_connected_wireless_macs

            # 3.6 Campionamento continuo Utilizzo Dati Dispositivi (v1.5.0 Insights Suite)
            try:
                curr_net = str(eero_client.current_network_id or "default")
                is_demo_flag = 1 if is_demo_poll else 0
                usage_samples = [
                    d for d in enriched_devices
                    if d.get("mac") and (d.get("rx_bytes") is not None or d.get("download_rate_mbps") is not None)
                ]
                if usage_samples:
                    await db_service.record_device_usage_samples(usage_samples, network_id=curr_net, is_demo=is_demo_flag)
            except Exception as usage_err:
                logger.debug(f"Device usage sampling error: {usage_err}")

            # Rilevamento nodi eero offline (Issue #34) - Soppressione falsi allarmi durante interruzioni cloud (Issue #55)
            if self._consecutive_failed_polls == 0 and not self.data_stale:
                for node in eeros:
                    node_id = str(node.get("id") or node.get("serial"))
                    node_status = str(node.get("status") or "").lower()
                    status = "online" if node_status in ("online", "green") else ("rebooting" if node_status == "rebooting" else "offline")
                    if node_id in self._known_eeros_status:
                        prev_status = self._known_eeros_status[node_id]
                        # Allarme disconnessione solo per cadute impreviste (non per riavvii intenzionali)
                        if prev_status == "online" and status == "offline":
                            asyncio.create_task(notification_service.notify_node_offline(node))
                    self._known_eeros_status[node_id] = status

            # 3.7 Rilevamento / Aggiornamento Anomalie Traffico Notturno IoT (v1.6.0 Modulo 1)
            try:
                from app.services.diagnostics_service import diagnostics_service
                if getattr(eero_client, "is_demo_mode", False) or settings.demo_mode:
                    self.cached_iot_anomalies = diagnostics_service.detect_iot_night_anomalies(enriched_devices, [], is_demo=True)
                else:
                    self.cached_iot_anomalies = await db_service.get_iot_anomalies(limit=20)
            except Exception as anom_err:
                logger.debug(f"IoT anomalies loading error: {anom_err}")

            # 4. Calcolo Network Health Score & Breakdown Dettagliato (Issue #15)
            health_details = self.calculate_health_details(network_details, eeros, enriched_devices)
            self.cached_health_score = health_details["score"]
            self.cached_health_details = health_details

            # 5. Aggiornamento Cache RAM
            if network_details:
                net_clean = _without_wifi_passwords(network_details)
                physical_nodes = [n for n in (eeros or []) if isinstance(n, dict) and not n.get("is_echo_node")]
                if (
                    not net_clean.get("is_bridge_mode")
                    and physical_nodes
                    and any("gateway" in n for n in physical_nodes)
                    and all(n.get("gateway") is False for n in physical_nodes if "gateway" in n)
                    and not net_clean.get("gateway_ip")
                ):
                    net_clean["is_bridge_mode"] = True
                    net_clean["dns_servers"] = []
                self.cached_network = net_clean
            self.cached_eeros = eeros
            self.cached_devices = enriched_devices
            self.cached_profiles = profiles
            self._last_successful_poll = datetime.now(timezone.utc)
            self._last_poll_time = self._last_successful_poll

            # 6. Sincronizzazione automatica Speed Test reale da eero Gateway
            sp = network_details.get("speedtest") if isinstance(network_details, dict) else None
            if sp and isinstance(sp, dict) and sp.get("download_mbps"):
                down_val = round(float(sp["download_mbps"]), 2)
                up_val = round(float(sp.get("upload_mbps", 0)), 2)
                ping_val = round(float(sp.get("ping_ms", 0)), 1)
                
                is_mock_test = (
                    bool(is_demo_poll)
                    or bool(getattr(eero_client, "is_demo_mode", False))
                    or bool(settings.demo_mode)
                    or not bool(getattr(eero_client, "is_authenticated", False))
                    or (getattr(eero_client, "user_token", "") or "").startswith("demo_")
                    or str(network_details.get("id", "")).startswith("network_demo_")
                )
                if is_mock_test:
                    # Discard mock/demo speedtest telemetry leaking into SQLite database
                    should_save = False
                else:
                    history_sp = await db_service.get_speedtests(limit=1)
                    should_save = False
                    if not history_sp:
                        should_save = True
                    else:
                        latest = history_sp[0]
                        # Se l'ultimo test registrato ha valori diversi
                        if abs(float(latest.get("download_mbps", 0)) - down_val) > 2.0 or abs(float(latest.get("upload_mbps", 0)) - up_val) > 2.0:
                            should_save = True
                    
                    if should_save:
                        await db_service.save_speedtest(
                            download_mbps=down_val,
                            upload_mbps=up_val,
                            ping_ms=ping_val,
                            server_name=f"{network_details.get('isp', 'eero Gateway')} (WAN SpeedTest)",
                            source="eero_gateway",
                            is_demo=0,
                        )

            # 7. Arricchimento speedtest in cached_network con metriche Bufferbloat da SQLite
            if self.cached_network:
                sp_cached = self.cached_network.get("speedtest")
                if not isinstance(sp_cached, dict) or not sp_cached.get("bufferbloat_grade"):
                    try:
                        latest_db_tests = await db_service.get_speedtests(limit=1)
                        if latest_db_tests and len(latest_db_tests) > 0:
                            l_st = latest_db_tests[0]
                            if not isinstance(sp_cached, dict):
                                self.cached_network["speedtest"] = {}
                                sp_cached = self.cached_network["speedtest"]
                            if l_st.get("bufferbloat_grade"):
                                sp_cached["bufferbloat_grade"] = l_st["bufferbloat_grade"]
                            if l_st.get("bufferbloat_delta_ms") is not None:
                                sp_cached["bufferbloat_delta_ms"] = l_st["bufferbloat_delta_ms"]
                            if l_st.get("ping_under_load") is not None:
                                sp_cached["ping_under_load"] = l_st["ping_under_load"]
                            if not sp_cached.get("ping_ms") and l_st.get("ping_ms"):
                                sp_cached["ping_ms"] = l_st["ping_ms"]
                            if not sp_cached.get("download_mbps") and l_st.get("download_mbps"):
                                sp_cached["download_mbps"] = l_st["download_mbps"]
                            if not sp_cached.get("upload_mbps") and l_st.get("upload_mbps"):
                                sp_cached["upload_mbps"] = l_st["upload_mbps"]
                    except Exception as e:
                        logger.debug(f"Bufferbloat enrichment of network cache failed: {e}")

        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.metrics_save_failed", error=str(e))

    @staticmethod
    def _get_local_now(tz_name: Optional[str] = None) -> datetime:
        """Restituisce il datetime corrente nel fuso orario configurato (default da settings.tz o env TZ),
        con fallback sicuro al fuso locale di sistema o UTC.
        """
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
            return datetime.now()

    async def _run_periodic_jobs(self):
        """Esecuzione scheduler notturno LED, pulizia retention, speedtest e daily digest."""
        now = datetime.now()
        local_now = self._get_local_now()
        
        # A. Scheduler Modalità Notte LED (rispetta il fuso locale)
        night_mode_enabled = (await db_service.get_setting("night_mode_enabled", "false")).lower() == "true"
        if night_mode_enabled:
            start_str = await db_service.get_setting("night_mode_start", "23:00")
            end_str = await db_service.get_setting("night_mode_end", "07:00")
            try:
                sh, sm = map(int, start_str.split(":"))
                eh, em = map(int, end_str.split(":"))
                start_time = dt_time(sh, sm)
                end_time = dt_time(eh, em)
                curr_time = local_now.time()

                if start_time < end_time:
                    is_night = start_time <= curr_time <= end_time
                else:
                    is_night = curr_time >= start_time or curr_time <= end_time

                if is_night != self._last_night_mode_state:
                    self._last_night_mode_state = is_night
                    target_led_on = not is_night
                    log_event(logger, logging.INFO, "log_ops.night_mode_leds_on" if target_led_on else "log_ops.night_mode_leds_off")
                    await eero_client.set_all_leds(target_led_on)
            except Exception as ex:
                log_event(logger, logging.ERROR, "log_ops.night_mode_failed", error=str(ex))

        # B. Retention Cleanup (una volta ogni 24 ore)
        if not self._last_retention_run or (now - self._last_retention_run).total_seconds() > 86400:
            retention_days = int(await db_service.get_setting("history_retention_days", str(settings.history_retention_days)))
            await db_service.cleanup_old_data(retention_days)
            self._last_retention_run = now

        # C. Speedtest Pianificato
        speedtest_hours = int(await db_service.get_setting("speedtest_schedule_hours", str(settings.speedtest_interval_hours)))
        if speedtest_hours > 0:
            if not self._last_scheduled_speedtest or (now - self._last_scheduled_speedtest).total_seconds() > (speedtest_hours * 3600):
                self._last_scheduled_speedtest = now
                async def _safe_scheduled_speedtest():
                    try:
                        await speedtest_service.run_speedtest()
                    except Exception as err:
                        log_event(logger, logging.WARNING, "log_ops.scheduled_speedtest_failed", error=str(err))
                asyncio.create_task(_safe_scheduled_speedtest())

        # D. Daily Digest (persistenza su DB SQLite per evitare re-invii continui e spam dopo riavvii del container - Issue #70)
        configured_hour = int(await db_service.get_setting("daily_digest_hour", str(getattr(settings, "daily_digest_hour", 21))))
        today_str = local_now.strftime("%Y-%m-%d")
        if local_now.hour == configured_hour:
            last_digest_date = await db_service.get_setting("last_daily_digest_date", "")
            if last_digest_date != today_str and self._last_digest_date != today_str:
                self._last_digest_date = today_str
                await db_service.set_setting("last_daily_digest_date", today_str)
                digest_enabled = (await db_service.get_setting("daily_digest_enabled", "true")).lower() == "true"
                if digest_enabled:
                    asyncio.create_task(self._send_daily_digest())
                else:
                    logger.debug("Daily digest automatic dispatch is disabled in settings.")
            else:
                logger.debug(f"Daily digest for {today_str} already recorded as sent. Skipping.")

        # E. Sincronizzazione periodica AdGuard Home (ogni 30 minuti)
        if self.cached_devices and (not self._last_adguard_sync or (now - self._last_adguard_sync).total_seconds() > 1800):
            self._last_adguard_sync = now
            asyncio.create_task(adguard_service.auto_sync_if_enabled(self.cached_devices))

        # F. Sincronizzazione periodica Note di Rilascio eeroOS (ogni 6 ore)
        if not self._last_eero_news_run or (now - self._last_eero_news_run).total_seconds() > 21600:
            self._last_eero_news_run = now
            async def _safe_news_refresh():
                try:
                    from app.services.eero_news_service import eero_news_service
                    await eero_news_service.fetch_official_release_notes()
                except Exception as err:
                    logger.debug(f"Periodic eero release notes refresh skipped/failed: {err}")
            asyncio.create_task(_safe_news_refresh())

        # G. Parental Scheduling & Regole Temporali (v1.6.0 Modulo 1)
        try:
            from app.services.scheduler import schedule_engine
            asyncio.create_task(schedule_engine.evaluate_schedules(local_now))
        except Exception as sch_err:
            logger.debug(f"Periodic schedule evaluation error: {sch_err}")

        # H. Manutenzione Notturna Mesh & Compattazione SQLite (v1.6.0 Modulo 1)
        try:
            from app.services.scheduler import maintenance_engine
            asyncio.create_task(maintenance_engine.check_and_run_nightly_maintenance(local_now))
        except Exception as maint_err:
            logger.debug(f"Periodic maintenance check error: {maint_err}")

        # I. Timer persistenti Guest Wi-Fi & Pause Temporizzate (v1.8.2 Build 2)
        try:
            from app.services.timers import timed_action_service
            await timed_action_service.process_due_timers()
        except Exception as timer_err:
            logger.debug(f"Periodic timed actions error: {timer_err}")

    async def _send_daily_digest(self, lang: Optional[str] = None) -> Dict[str, Any]:
        try:
            stats = await db_service.get_speedtest_stats()
            
            # Calcolo dispositivi connessi e suddivisione per banda fisica
            connected_devices = [d for d in self.cached_devices if d.get("connected")]
            total_active = len(connected_devices)
            
            count_6ghz = sum(1 for d in connected_devices if "6" in str(d.get("wireless_band", "")))
            count_5ghz = sum(1 for d in connected_devices if "5" in str(d.get("wireless_band", "")))
            count_24ghz = sum(1 for d in connected_devices if "2.4" in str(d.get("wireless_band", "")))
            # wireless_band is "Ethernet" for wired clients (eero_client); "wired"/"cablato" cover older cached payloads.
            count_wired = sum(
                1 for d in connected_devices
                if d.get("wired")
                or "wired" in str(d.get("connection_type", "")).lower()
                or any(w in str(d.get("wireless_band", "")).lower() for w in ("ethernet", "wired", "cablato"))
            )

            # Informazioni sui nodi mesh
            total_nodes = len(self.cached_eeros)
            online_nodes = sum(1 for e in self.cached_eeros if e.get("status") in ("online", "green"))
            
            # Informazioni WAN e Speedtest Gateway
            net = self.cached_network or {}
            wan_down = net.get("speed_down_mbps") or stats.get("avg_download") or 0.0
            wan_up = net.get("speed_up_mbps") or stats.get("avg_upload") or 0.0
            wan_ping = net.get("ping_ms") or stats.get("avg_ping") or 0.0
            isp_name = net.get("isp") or tr("notifications.not_available", lang=lang)
            network_name = net.get("name") or tr("notifications.default_network_name", lang=lang)
            health_score = self.cached_health_score or 100

            digest_payload = {
                "network_name": network_name,
                "health_score": health_score,
                "line_stability": health_score,
                "isp": isp_name,
                "active_devices_count": total_active,
                "count_6ghz": count_6ghz,
                "count_5ghz": count_5ghz,
                "count_24ghz": count_24ghz,
                "count_wired": count_wired,
                "online_nodes": online_nodes,
                "total_nodes": total_nodes,
                "wan_down": wan_down,
                "wan_up": wan_up,
                "wan_ping": wan_ping,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            await notification_service.notify_digest(digest_payload, lang=lang)
            return digest_payload
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.digest_send_failed", exc_info=True, error=str(e))
            raise e

    @staticmethod
    def _resolve_device_profile(
        meta_pid: Optional[str],
        prof_info: Dict[str, Any],
        profiles: List[Dict[str, Any]],
        is_demo_poll: bool,
    ) -> Tuple[Optional[str], Optional[str]]:
        """Profilo (id, nome) da mostrare per un dispositivo.

        Con eero collegato vale solo quello che dice eero: il profilo salvato nel database locale
        (rimasto dalle versioni precedenti alla Build 9) si usa soltanto in Demo Mode.
        """
        if is_demo_poll and meta_pid == "NONE":
            return None, None
        if is_demo_poll and meta_pid:
            target = next((p for p in profiles if p.get("id") == meta_pid or p.get("url", "").endswith(meta_pid)), None)
            return meta_pid, (target.get("name") if target else None)
        return prof_info.get("profile_id") or None, prof_info.get("profile_name")

    def update_cached_profiles(self, profiles: List[Dict[str, Any]]):
        """Aggiorna atomicamente i profili in RAM e re-indicizza le associazioni di tutti i dispositivi in cache."""
        self.cached_profiles = profiles
        device_to_profile: Dict[str, Dict[str, Any]] = {}
        for prof in profiles:
            p_id = prof.get("id")
            p_name = prof.get("name")
            p_paused = bool(prof.get("paused", False))
            for p_dev in prof.get("devices", []):
                p_mac = (p_dev.get("mac") or "").lower()
                p_dev_id = str(p_dev.get("id") or "")
                p_url = p_dev.get("url") or ""
                if p_mac:
                    device_to_profile[p_mac] = {"profile_id": p_id, "profile_name": p_name, "paused": p_paused}
                if p_dev_id:
                    device_to_profile[p_dev_id] = {"profile_id": p_id, "profile_name": p_name, "paused": p_paused}
                if p_url:
                    device_to_profile[p_url] = {"profile_id": p_id, "profile_name": p_name, "paused": p_paused}

        for d in self.cached_devices:
            d_mac = (d.get("mac") or "").lower()
            d_id = str(d.get("id") or "")
            d_url = d.get("url") or ""
            info = device_to_profile.get(d_mac) or device_to_profile.get(d_id) or device_to_profile.get(d_url)
            if info:
                d["profile_id"] = info["profile_id"]
                d["profile_name"] = info["profile_name"]
                if info["paused"]:
                    d["paused"] = True
                    d["is_paused"] = True
                elif d.get("paused") and not d.get("pause_timer"):
                    d["paused"] = False
                    d["is_paused"] = False
            else:
                d["profile_id"] = None
                d["profile_name"] = None

    @staticmethod
    def reconcile_echo_extender_nodes(
        eeros: List[Dict[str, Any]],
        enriched_devices: List[Dict[str, Any]],
        network_details: Optional[Dict[str, Any]] = None,
        known_specs: Optional[Dict[str, Dict[str, Any]]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Rileva e sintetizza i nodi Amazon Echo con "eero Built-in" (Issue #96).
        L'API eero non include i dispositivi Amazon Echo in /2.2/networks/{id}/eeros, ma
        i client connessi a un Echo riportano `source.location` = nome dell'Echo (o `is_proxied_node: true`),
        oppure la rete espone `proxied_nodes` o dispositivi Echo configurati come extender.
        """
        result_eeros = list(eeros or [])
        existing_names = set()
        existing_ids = set()
        existing_macs = set()
        for node in result_eeros:
            n_name = str(node.get("name") or node.get("location") or "").strip().lower()
            n_id = str(node.get("id") or "").strip().lower()
            n_serial = str(node.get("serial") or "").strip().lower()
            n_mac = str(node.get("mac_address") or node.get("mac") or "").replace(":", "").replace("-", "").strip().lower()
            if n_name:
                existing_names.add(n_name)
            if n_id:
                existing_ids.add(n_id)
            if n_serial:
                existing_ids.add(n_serial)
            if n_mac:
                existing_macs.add(n_mac)

        def _dev_label(dev: Dict[str, Any]) -> str:
            return str(
                dev.get("custom_name")
                or dev.get("nickname")
                or dev.get("hostname")
                or dev.get("display_name")
                or dev.get("name")
                or ""
            ).strip()

        def _norm_mac(raw: Any) -> str:
            return str(raw or "").replace(":", "").replace("-", "").strip().lower()

        # Mappe di lookup indicizzate per risoluzione multi-criterio dispositivo Echo (Issue #96, #135)
        dev_by_name: Dict[str, Dict[str, Any]] = {}
        dev_by_mac: Dict[str, Dict[str, Any]] = {}
        dev_by_id: Dict[str, Dict[str, Any]] = {}
        dev_by_clean_name: Dict[str, Dict[str, Any]] = {}
        echo_client_devices: List[Dict[str, Any]] = []

        for dev in enriched_devices or []:
            mac_clean = _norm_mac(dev.get("mac"))
            if mac_clean:
                dev_by_mac[mac_clean] = dev
            d_id = str(dev.get("id") or "").strip().lower()
            if d_id:
                dev_by_id[d_id] = dev
            d_serial = str(dev.get("serial") or "").strip().lower()
            if d_serial:
                dev_by_id[d_serial] = dev

            for field in ("custom_name", "hostname", "nickname", "display_name", "name"):
                val = str(dev.get(field) or "").strip()
                if val and val.lower() not in ("dispositivo sconosciuto", "unknown device"):
                    dev_by_name[val.lower()] = dev
                    clean_val = "".join(ch for ch in val.lower() if ch.isalnum())
                    if clean_val:
                        dev_by_clean_name[clean_val] = dev

            d_name_low = _dev_label(dev).lower()
            d_model_low = str(dev.get("model") or "").lower()
            d_mfg_low = str(dev.get("manufacturer") or "").lower()
            if "echo" in d_name_low or "echo" in d_model_low or "amazon" in d_mfg_low:
                echo_client_devices.append(dev)

        def _match_echo_device(spec_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
            """Associa una specifica di nodo Built-in al rispettivo record dispositivo in LAN (Issue #135)."""
            # 1. Match per MAC address
            s_mac = str(spec_data.get("mac") or "").replace(":", "").replace("-", "").strip().lower()
            if s_mac and s_mac in dev_by_mac:
                return dev_by_mac[s_mac]

            # 2. Match per ID o Seriale
            s_id = str(spec_data.get("id") or "").strip().lower()
            if s_id and s_id in dev_by_id:
                return dev_by_id[s_id]

            # 3. Match per nome esatto
            s_name = str(spec_data.get("name") or "").strip().lower()
            if s_name and s_name in dev_by_name:
                return dev_by_name[s_name]

            # 4. Match per nome normalizzato alfanumerico
            s_clean = "".join(ch for ch in s_name if ch.isalnum())
            if s_clean and s_clean in dev_by_clean_name:
                return dev_by_clean_name[s_clean]

            # 5. Match per token / parole chiave comuni nei dispositivi Echo
            if s_name and echo_client_devices:
                noise_words = {"echo", "dot", "spot", "show", "plus", "studio", "pop", "amazon", "gen", "4th", "5th", "builtin"}
                s_tokens = set(re.findall(r"\w+", s_name)) - noise_words
                for edev in echo_client_devices:
                    edev_name = str(edev.get("nickname") or edev.get("hostname") or edev.get("name") or "").lower()
                    edev_tokens = set(re.findall(r"\w+", edev_name)) - noise_words
                    if s_tokens and edev_tokens and (s_tokens == edev_tokens or s_tokens.issubset(edev_tokens) or edev_tokens.issubset(s_tokens)):
                        return edev
                    if edev_name and (edev_name in s_name or s_name in edev_name):
                        return edev

            return None

        # Mantieni persistenza deduplicata dei nodi Echo precedentemente registrati (Issue #96, #135)
        virtual_echo_specs: Dict[str, Dict[str, Any]] = {}

        def _upsert_echo_spec(spec_key: str, spec_val: Dict[str, Any]) -> None:
            s_mac = _norm_mac(spec_val.get("mac"))
            s_id = str(spec_val.get("id") or "").strip().lower()
            merged = dict(spec_val)
            stale_keys = []
            for ek, ev in virtual_echo_specs.items():
                if ek == spec_key:
                    if ev.get("from_proxied_nodes") and not merged.get("from_proxied_nodes"):
                        merged["from_proxied_nodes"] = True
                    continue
                e_mac = _norm_mac(ev.get("mac"))
                e_id = str(ev.get("id") or "").strip().lower()
                if (s_mac and e_mac == s_mac) or (s_id and e_id == s_id):
                    if ev.get("from_proxied_nodes") and not merged.get("from_proxied_nodes"):
                        merged["from_proxied_nodes"] = True
                    stale_keys.append(ek)
            for ek in stale_keys:
                virtual_echo_specs.pop(ek, None)
            virtual_echo_specs[spec_key] = merged

        if isinstance(known_specs, dict):
            for k, v in known_specs.items():
                if not isinstance(v, dict):
                    continue
                matched_dev = _match_echo_device(v)
                if matched_dev is not None and not v.get("from_proxied_nodes"):
                    if matched_dev.get("is_echo_builtin") is False and not matched_dev.get("is_proxied_node"):
                        continue
                    cur_label = _dev_label(matched_dev)
                    if cur_label and cur_label.lower() != k:
                        continue
                _upsert_echo_spec(k, dict(v))

        # 1. Controlla `proxied_nodes` o metadati extender nei dettagli della rete (se esposti dall'API eero)
        if isinstance(network_details, dict):
            raw_sources = [
                network_details.get("proxied_nodes"),
                network_details.get("amazon"),
                network_details.get("for_amazon"),
                network_details.get("extenders"),
                network_details.get("built_in"),
                network_details.get("eero_builtin"),
                network_details.get("amazon_echo"),
            ]
            proxied_list = []
            for src in raw_sources:
                if not src:
                    continue
                if isinstance(src, list):
                    proxied_list.extend(src)
                elif isinstance(src, dict):
                    if src.get("name") or src.get("nickname") or src.get("mac") or src.get("id"):
                        proxied_list.append(src)
                    for subkey in ("devices", "nodes", "extenders", "proxied_nodes", "echo_devices", "list"):
                        subval = src.get(subkey)
                        if isinstance(subval, list):
                            proxied_list.extend(subval)
                        elif isinstance(subval, dict):
                            proxied_list.append(subval)

            for p_node in proxied_list:
                if not isinstance(p_node, dict):
                    continue
                p_name = str(
                    p_node.get("nickname")
                    or p_node.get("name")
                    or p_node.get("location")
                    or p_node.get("display_name")
                    or p_node.get("device_name")
                    or p_node.get("hostname")
                    or p_node.get("custom_name")
                    or p_node.get("amazon_name")
                    or p_node.get("label")
                    or p_node.get("title")
                    or ""
                ).strip()
                p_mac = str(p_node.get("mac") or p_node.get("mac_address") or p_node.get("wifi_mac") or "").replace(":", "").replace("-", "").strip().lower()
                p_id = str(p_node.get("id") or p_node.get("serial") or "").strip().lower()

                # Se il nome manca nel record del nodo proxy, prova a risolverlo dal dispositivo LAN corrispondente (Issue #135)
                if not p_name:
                    dev_match = None
                    if p_mac and p_mac in dev_by_mac:
                        dev_match = dev_by_mac[p_mac]
                    elif p_id and p_id in dev_by_id:
                        dev_match = dev_by_id[p_id]
                    if dev_match:
                        p_name = str(dev_match.get("nickname") or dev_match.get("hostname") or dev_match.get("name") or "").strip()

                if not p_name or p_name.lower() in existing_names:
                    continue

                p_status_raw = str(p_node.get("status") or p_node.get("state") or "").lower()
                is_p_offline = p_status_raw in ("offline", "disconnected", "unreachable", "red")
                is_p_online = not is_p_offline

                _upsert_echo_spec(p_name.lower(), {
                    "name": p_name,
                    "id": str(p_node.get("id") or p_node.get("serial") or ""),
                    "ip": str(p_node.get("ip") or p_node.get("ipv4") or ""),
                    "mac": str(p_node.get("mac") or p_node.get("mac_address") or p_node.get("wifi_mac") or ""),
                    "model": str(p_node.get("model") or "Amazon Echo (eero Built-in)"),
                    "status": "online" if is_p_online else "offline",
                    "from_proxied_nodes": True,
                })

        # 2. Controlla i client che puntano a un `connected_eero_name` non presente tra i nodi fisici eero
        for dev in enriched_devices or []:
            c_name = str(dev.get("connected_eero_name") or "").strip()
            c_id = str(dev.get("connected_eero_id") or "").strip()
            if not c_name:
                continue
            c_name_low = c_name.lower()
            if c_name_low in existing_names or (c_id and c_id.lower() in existing_ids):
                continue

            is_echo_candidate = (
                bool(dev.get("connected_to_proxied_node"))
                or "echo" in c_name_low
                or c_name_low in dev_by_name
            )
            if not is_echo_candidate:
                continue

            if c_name_low not in virtual_echo_specs:
                _upsert_echo_spec(c_name_low, {
                    "name": c_name,
                    "id": c_id,
                    "ip": "",
                    "mac": "",
                    "model": "Amazon Echo (eero Built-in)",
                    "status": "online" if dev.get("connected") else "offline",
                })
            elif dev.get("connected"):
                virtual_echo_specs[c_name_low]["status"] = "online"

        # 2b. Controlla dispositivi registrati direttamente come nodi proxy / eero Built-in (Issue #96, #135)
        for dev in enriched_devices or []:
            if dev.get("is_proxied_node") or dev.get("is_echo_builtin"):
                d_name = _dev_label(dev)
                if not d_name:
                    continue
                d_name_low = d_name.lower()
                if d_name_low in existing_names:
                    continue
                d_mac_clean = _norm_mac(dev.get("mac"))
                d_id_clean = str(dev.get("id") or dev.get("serial") or dev.get("mac") or "").strip().lower()
                has_proxied_match = any(
                    ev.get("from_proxied_nodes") and (
                        (d_mac_clean and _norm_mac(ev.get("mac")) == d_mac_clean)
                        or (d_id_clean and str(ev.get("id") or "").strip().lower() == d_id_clean)
                    )
                    for ev in virtual_echo_specs.values()
                )
                if has_proxied_match and not dev.get("custom_name"):
                    continue
                if d_name_low not in virtual_echo_specs:
                    real_model = str(dev.get("model_name") or dev.get("model") or "").strip()
                    _upsert_echo_spec(d_name_low, {
                        "name": d_name,
                        "id": str(dev.get("id") or dev.get("serial") or dev.get("mac") or ""),
                        "ip": str(dev.get("ip") or ""),
                        "mac": str(dev.get("mac") or ""),
                        "model": real_model or "Amazon Echo (eero Built-in)",
                        "model_name": real_model,
                        "manufacturer": str(dev.get("manufacturer") or ""),
                        "status": "online" if dev.get("connected") else "offline",
                    })
                elif dev.get("connected"):
                    virtual_echo_specs[d_name_low]["status"] = "online"

        # 3. Costruisci i nodi virtuali arricchiti con i metadati del dispositivo Echo presente in LAN (Issue #96, #135)
        emitted_specs: Dict[str, Dict[str, Any]] = {}
        for key_low, spec in virtual_echo_specs.items():
            echo_dev = _match_echo_device(spec)
            slug = "".join(ch if ch.isalnum() else "_" for ch in key_low).strip("_") or "node"
            node_id = spec.get("id") or (str(echo_dev.get("id") or echo_dev.get("serial") or "") if echo_dev else "") or f"echo_{slug}"
            node_ip = spec.get("ip") or (str(echo_dev.get("ip") or "") if echo_dev else "")
            node_mac = spec.get("mac") or (str(echo_dev.get("mac") or "") if echo_dev else "")
            node_mac_clean = _norm_mac(node_mac)
            dev_model = str((echo_dev.get("model_name") or echo_dev.get("model") or "") if echo_dev else "").strip()
            spec_model = str(spec.get("model") or "").strip()
            if spec_model and spec_model.lower() != "amazon echo (eero built-in)":
                node_model = spec_model
            else:
                node_model = dev_model or spec_model or "Amazon Echo (eero Built-in)"
            node_model_name = dev_model or str(spec.get("model_name") or "").strip()
            node_manufacturer = str((echo_dev.get("manufacturer") if echo_dev else "") or spec.get("manufacturer") or "").strip()

            # Hard deduplication guard: evita chiavi duplicate in x-for (Alpine.js)
            if (
                node_id.lower() in existing_ids
                or (node_mac_clean and node_mac_clean in existing_macs)
                or key_low in existing_names
            ):
                continue

            # Determinazione robusta dello stato Online del nodo Echo (Issue #96, #135):
            # Un nodo extender Built-in è online se:
            # - ha almeno un client attualmente connesso ad esso; OPPURE
            # - il dispositivo fisico Echo ha connettività/telemetria Wi-Fi attiva verso la rete; OPPURE
            # - proviene da proxied_nodes ed è registrato/abilitato senza stato esplicito offline
            has_connected_clients = any(
                d.get("connected") and (
                    str(d.get("connected_eero_name") or "").strip().lower() == key_low
                    or (node_id and str(d.get("connected_eero_id") or "").strip().lower() == node_id.lower())
                )
                for d in enriched_devices or []
            )

            # Controllo se il dispositivo fisico Echo ha telemetria o connettività Wi-Fi attiva
            dev_has_active_wifi = bool(
                echo_dev and (
                    echo_dev.get("connected") is True
                    or echo_dev.get("signal_rssi") is not None
                    or echo_dev.get("connected_eero_name")
                    or echo_dev.get("channel")
                    or float(echo_dev.get("rx_bytes") or 0.0) > 0.0
                    or (node_ip and str(echo_dev.get("status") or "").lower() not in ("offline", "disconnected", "unreachable"))
                )
            )

            is_echo_node_online = bool(
                has_connected_clients
                or dev_has_active_wifi
                or (spec.get("from_proxied_nodes") and spec.get("status") != "offline")
            )

            spec["status"] = "online" if is_echo_node_online else "offline"

            virtual_node = {
                "id": node_id,
                "serial": node_id,
                "url": f"/2.2/eeros/{node_id}",
                "name": spec["name"],
                "location": spec["name"],
                "model": node_model,
                "model_name": node_model_name,
                "manufacturer": node_manufacturer,
                "ip": node_ip,
                "mac_address": node_mac,
                "status": spec["status"],
                "is_gateway": False,
                "is_echo_node": True,
                "is_proxied_node": True,
                "wired": False,
                "backhaul_type": "eero Built-in (Wi-Fi)",
                "mesh_quality_bars": 4 if spec["status"] == "online" else 0,
                "os_version": "eero Built-in",
                "connected_clients_count": sum(
                    1 for d in enriched_devices or []
                    if d.get("connected") and (
                        str(d.get("connected_eero_name") or "").strip().lower() == key_low
                        or (node_id and str(d.get("connected_eero_id") or "").strip().lower() == node_id.lower())
                    )
                ),
                "ethernet_ports": [],
            }
            result_eeros.append(virtual_node)
            emitted_specs[key_low] = spec
            existing_names.add(key_low)
            existing_ids.add(node_id.lower())
            if node_mac_clean:
                existing_macs.add(node_mac_clean)

        # Salva la cache dei nodi noti se il dizionario è passato per riferimento
        if isinstance(known_specs, dict):
            known_specs.clear()
            known_specs.update(emitted_specs)

        return result_eeros


# Istanza singleton background poller
background_poller = BackgroundPoller()
poller = background_poller
