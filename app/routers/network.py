import asyncio
import json
import logging
import secrets
import string
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.config import settings
from app.i18n import log_event, tr
from app.routers.dependencies import require_admin, require_permission

from app.services.db import db_service
from app.services.eero_client import eero_client, EERO_API_BASE
from app.services.poller import background_poller
from app.services.public_ip import public_ip_service
from app.services.qrcode_gen import generate_wifi_qr_code

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/network", tags=["Network & Mesh"])


class ToggleLEDRequest(BaseModel):
    led_on: bool = Field(..., description="Stato del LED frontale (True = Acceso, False = Spento)")


class LEDBrightnessRequest(BaseModel):
    brightness: int = Field(..., ge=0, le=100, description="Luminosità LED frontale (0-100%)")


class GuestNetworkRequest(BaseModel):
    enabled: bool = Field(..., description="Attiva o disattiva la rete ospiti")
    name: Optional[str] = Field(None, description="Nome SSID della rete ospiti")
    password: Optional[str] = Field(None, description="Password di accesso WPA2/WPA3")
    timer_preset: Optional[str] = Field(None, description="Preset timer opzionale: 1h, 2h, 4h, 8h, until_10am, none")
    duration_minutes: Optional[int] = Field(None, ge=1, le=10080, description="Durata opzionale in minuti (1-10080)")


class GuestTimerRequest(BaseModel):
    preset: Optional[str] = Field(None, description="Preset timer: 1h, 2h, 4h, 8h, until_10am o none per annullare")
    duration_minutes: Optional[int] = Field(None, ge=1, le=10080, description="Durata opzionale in minuti (1-10080)")


class AdvancedSettingsRequest(BaseModel):
    """Toggle nativi eero. Gli alias legacy (ipv6_enabled, *_enabled) restano accettati."""
    ipv6_upstream: Optional[bool] = None
    upnp: Optional[bool] = None
    band_steering: Optional[bool] = None
    wpa3: Optional[bool] = None
    sqm: Optional[bool] = None
    thread: Optional[bool] = None
    ipv6_enabled: Optional[bool] = None
    upnp_enabled: Optional[bool] = None
    band_steering_enabled: Optional[bool] = None

    def changes(self) -> dict:
        data = self.model_dump(exclude_unset=True, exclude_none=True)
        for legacy, key in (("ipv6_enabled", "ipv6_upstream"), ("upnp_enabled", "upnp"), ("band_steering_enabled", "band_steering")):
            if legacy in data:
                data.setdefault(key, data.pop(legacy))
                data.pop(legacy, None)
        return data


@router.get("/overview", dependencies=[Depends(require_permission("view_topology"))])
async def get_network_overview():
    """Restituisce lo stato generale WAN, Health Score e nodi mesh dalla cache RAM (0ms)."""
    cached = background_poller.get_cached_state()
    return {
        "status": "success",
        "data": cached
    }


@router.get("/public-ip", dependencies=[Depends(require_permission("view_topology"))])
async def get_public_ip(refresh: bool = False):
    """IP pubblico reale e rilevamento doppio NAT / CGNAT anche dietro modem/router dell'ISP (Issue #115)."""
    network = background_poller.get_cached_state().get("network") or {}
    data = await public_ip_service.resolve(
        network.get("public_ip"),
        force=refresh,
        cloud_public_ip=network.get("cloud_public_ip"),
    )
    return {"status": "success", "data": data}


@router.get("/health-breakdown", dependencies=[Depends(require_permission("view_topology"))])
async def get_health_breakdown():
    """Restituisce il dettaglio diagnostico completo e i 4 pilastri dello Health Score (Issue #15)."""
    cached = background_poller.get_cached_state()
    return {
        "status": "success",
        "data": {
            "health_score": cached.get("health_score", 100),
            "health_details": cached.get("health_details") or {}
        }
    }


@router.get("/diagnostics/iot-anomalies", dependencies=[Depends(require_permission("view_topology"))])
async def get_iot_night_anomalies(limit: int = 50, days: int = 7):
    """Restituisce le anomalie di traffico notturno registrate per apparati IoT (v1.6.0 Modulo 1)."""
    try:
        from app.services.db import db_service
        cached_anomalies = getattr(background_poller, "cached_iot_anomalies", [])
        db_anomalies = await db_service.get_iot_anomalies(limit=limit, days=days)
        
        # Unifica con priorità a quelle in memoria se in demo mode
        if getattr(eero_client, "is_demo_mode", False) or settings.demo_mode:
            all_anomalies = cached_anomalies or db_anomalies
        else:
            all_anomalies = db_anomalies or cached_anomalies

        return {
            "status": "success",
            "count": len(all_anomalies),
            "data": all_anomalies,
            "anomalies": all_anomalies,
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.iot_anomalies_fetch_failed", error=str(e))
        return {"status": "error", "message": str(e), "data": []}


@router.post("/refresh", dependencies=[Depends(require_permission("action_manage_rules"))])
async def force_network_refresh():
    """Forza il poller a effettuare una lettura immediata e aggiornare la cache RAM."""
    try:
        await background_poller._poll_and_cache()
        cached = background_poller.get_cached_state()
        return {
            "status": "success",
            "message": tr("network.refreshed"),
            "data": cached
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.force_refresh_failed", error=e)
        return {"status": "error", "message": str(e)}


@router.get("/debug-raw", dependencies=[Depends(require_permission("__admin__"))])
async def get_debug_raw():
    """Diagnostica: recupera i campi raw completi restituiti da eero per capire come vengono forniti i dati."""
    import httpx
    if not eero_client.is_authenticated or not eero_client.current_network_id:
        return {"status": "error", "message": tr("network.not_authenticated")}

    try:
        async with eero_client._client_session() as client:
            resp_dev = await client.get(
                f"{EERO_API_BASE}/networks/{eero_client.current_network_id}/devices",
                headers=eero_client._get_headers()
            )
            resp_net = await client.get(
                f"{EERO_API_BASE}/networks/{eero_client.current_network_id}",
                headers=eero_client._get_headers()
            )
            resp_eeros = await client.get(
                f"{EERO_API_BASE}/networks/{eero_client.current_network_id}/eeros",
                headers=eero_client._get_headers()
            )
            raw_devices = resp_dev.json().get("data", [])
            raw_network = resp_net.json().get("data", {})
            raw_eeros = resp_eeros.json().get("data", [])

            # Estrai solo i campi rilevanti per la telemetria di ogni dispositivo
            devices_summary = []
            for d in raw_devices:
                devices_summary.append({
                    "nickname": d.get("nickname") or d.get("hostname") or d.get("mac"),
                    "mac": d.get("mac"),
                    "connected": d.get("connected"),
                    "wireless": d.get("wireless"),
                    "usage": d.get("usage"),
                    "rates": d.get("rates"),
                    "connectivity": d.get("connectivity"),
                    "rx_bytes": d.get("rx_bytes"),
                    "tx_bytes": d.get("tx_bytes"),
                    "channel": d.get("channel"),
                    "all_keys": list(d.keys())
                })

            return {
                "status": "success",
                "network_keys": list(raw_network.keys()),
                "network_ip_fields": {
                    "wan_ip": raw_network.get("wan_ip"),
                    "public_ip": raw_network.get("public_ip"),
                    "ip": raw_network.get("ip"),
                    "external_ip": raw_network.get("external_ip"),
                    "geo_ip": raw_network.get("geo_ip"),
                    "ip_settings": raw_network.get("ip_settings"),
                    "connection": raw_network.get("connection"),
                    "dhcp": raw_network.get("dhcp"),
                    "dns": raw_network.get("dns"),
                },
                "network_speed": raw_network.get("speed"),
                "network_rates": raw_network.get("rates"),
                "network_activity": raw_network.get("activity"),
                "eeros_count": len(raw_eeros),
                "eeros": raw_eeros,
                "devices_count": len(devices_summary),
                "devices": devices_summary
            }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.debug_raw_failed", error=str(e))
        return {"status": "error", "error": str(e)}


@router.get("/thread", dependencies=[Depends(require_permission("view_topology"))])
async def get_network_thread():
    """Stato Thread della rete (sola lettura; master key e credenziali non vengono mai restituite)."""
    try:
        data = await eero_client.get_thread_status()
    except Exception as e:
        log_event(logger, logging.WARNING, "log_eero.advanced_fetch_failed", error=str(e))
        data = {"supported": False, "thread": None}
    return {"status": "success", **data}


@router.get("/transfer", dependencies=[Depends(require_permission("view_topology"))])
async def get_network_transfer():
    """Totali di trasferimento della rete e per nodo mesh (contatori dei client dalla cache RAM)."""
    from app.services.eero.transfer import local_transfer_by_node
    cached = background_poller.get_cached_state()
    local = local_transfer_by_node(cached.get("devices") or [], cached.get("eeros") or [])
    return {"status": "success", "local": local}


@router.get("/eeros", dependencies=[Depends(require_permission("view_topology"))])
async def get_mesh_nodes():
    """Restituisce l'elenco e lo stato dei singoli nodi eero mesh."""
    try:
        eeros = await eero_client.get_eeros()
        return {"status": "success", "count": len(eeros), "eeros": eeros}
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.eeros_list_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reboot", dependencies=[Depends(require_permission("action_reboot_nodes"))])
async def reboot_network():
    """Invia il comando di riavvio all'intera rete mesh."""
    try:
        res = await eero_client.reboot_network()
        return res
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.network_reboot_failed", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/eeros/{eero_id}/reboot", dependencies=[Depends(require_permission("action_reboot_nodes"))])
async def reboot_single_eero(eero_id: str):
    """Riavvia un singolo nodo eero mesh."""
    try:
        res = await eero_client.reboot_eero(eero_id)
        return res
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.node_reboot_failed", eero_id=eero_id, error=e)
        raise HTTPException(status_code=500, detail=str(e))


def _find_cached_eero(eero_id: str) -> Optional[dict]:
    """Recupera il nodo eero dalla cache del poller senza chiamate cloud aggiuntive."""
    target = str(eero_id or "").strip().split("/")[-1]
    if not target:
        return None
    for node in background_poller.cached_eeros or []:
        if not isinstance(node, dict):
            continue
        node_ids = {
            str(node.get("id") or "").strip().split("/")[-1],
            str(node.get("serial") or "").strip(),
            str(node.get("url") or "").strip().split("/")[-1],
        }
        if target in node_ids:
            return node
    return None


@router.post("/eeros/{eero_id}/led", dependencies=[Depends(require_permission("action_edit_devices"))])
async def toggle_eero_led(eero_id: str, payload: ToggleLEDRequest):
    """Accende o spegne il LED di un singolo nodo eero."""
    try:
        res = await eero_client.set_eero_led(eero_id, payload.led_on, node=_find_cached_eero(eero_id))
        background_poller.patch_cached_eero_led(eero_id, payload.led_on)
        return res
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.led_toggle_failed_api", eero_id=eero_id, error=e)
        raise HTTPException(status_code=500, detail=str(e))


# Nodi che stanno lampeggiando: id -> attività in corso (il riferimento evita anche che venga eliminata)
_locating_leds: Dict[str, "asyncio.Task[None]"] = {}


async def _locate_eero(eero_id: str, node: Optional[Dict[str, Any]]) -> None:
    try:
        res = await eero_client.blink_eero_led(eero_id, node=node)
        background_poller.patch_cached_eero_led(eero_id, res["led_on"], res["led_brightness"])
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.led_toggle_failed_api", eero_id=eero_id, error=e)
    finally:
        _locating_leds.pop(eero_id, None)


@router.post("/eeros/{eero_id}/locate", status_code=202, dependencies=[Depends(require_permission("action_edit_devices"))])
async def locate_eero(eero_id: str):
    """Fa lampeggiare per circa 15 secondi il LED di un nodo eero, per trovarlo in casa (Issue #165)."""
    node = _find_cached_eero(eero_id)
    if node is None:
        raise HTTPException(status_code=404, detail=tr("eero.node_not_found"))
    if node.get("is_echo_node"):
        raise HTTPException(status_code=400, detail=tr("eero.led_locate_unsupported"))
    key = str(node.get("id") or node.get("serial") or eero_id).split("/")[-1]
    if key not in _locating_leds:
        # Copia: il poller può cambiare led_on in cache mentre il LED lampeggia
        _locating_leds[key] = asyncio.create_task(_locate_eero(key, dict(node)))
    return {"status": "success", "eero_id": key}


@router.post("/leds", dependencies=[Depends(require_permission("action_edit_devices"))])
async def toggle_all_leds(payload: ToggleLEDRequest):
    """Accende o spegne contemporaneamente i LED di tutti i nodi eero."""
    try:
        res = await eero_client.set_all_leds(payload.led_on)
        background_poller.patch_cached_eero_led(None, payload.led_on)
        return res
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.leds_toggle_all_failed", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/eeros/{eero_id}/led-brightness", dependencies=[Depends(require_permission("action_edit_devices"))])
async def update_eero_led_brightness(eero_id: str, payload: LEDBrightnessRequest):
    """Regola la luminosità LED frontale (0-100%) di un singolo nodo eero (Issue #152)."""
    try:
        res = await eero_client.set_eero_led_brightness(
            eero_id,
            payload.brightness,
            node=_find_cached_eero(eero_id),
        )
        background_poller.patch_cached_eero_led(eero_id, payload.brightness > 0, payload.brightness)
        return res
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.led_toggle_failed_api", eero_id=eero_id, error=e)
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/leds/brightness", dependencies=[Depends(require_permission("action_edit_devices"))])
async def update_all_leds_brightness(payload: LEDBrightnessRequest):
    """Regola la luminosità LED frontale (0-100%) di tutti i nodi eero non-Echo (Issue #152)."""
    try:
        res = await eero_client.set_all_leds_brightness(payload.brightness)
        background_poller.patch_cached_eero_led(None, payload.brightness > 0, payload.brightness)
        return res
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.leds_toggle_all_failed", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/guest", dependencies=[Depends(require_permission("view_guest_wifi"))])
async def get_guest_network():
    """Restituisce le impostazioni della rete ospiti e il QR Code Wi-Fi generato."""
    from app.services.timers import timed_action_service
    try:
        network = await eero_client.get_network_details()
        guest = network.get("guest_network", {})
        ssid = guest.get("name", "eero Guest")
        password = guest.get("password", "")
        
        qr_data_url = ""
        qr_data_url_light = ""
        qr_data_url_dark = ""
        if guest.get("enabled", False) and ssid:
            qr_data_url_light = generate_wifi_qr_code(ssid=ssid, password=password, dark_mode=False)
            qr_data_url_dark = generate_wifi_qr_code(ssid=ssid, password=password, dark_mode=True)
            qr_data_url = qr_data_url_light

        timer = await timed_action_service.get_guest_timer() if guest.get("enabled", False) else None
        return {
            "status": "success",
            "guest_network": guest,
            "timer": timer,
            "qr_code_data_url": qr_data_url,
            "qr_code_data_url_light": qr_data_url_light,
            "qr_code_data_url_dark": qr_data_url_dark,
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.guest_fetch_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/guest", dependencies=[Depends(require_permission("action_toggle_guest"))])
async def update_guest_network(payload: GuestNetworkRequest):
    """Aggiorna le impostazioni della rete ospiti (Attiva/Disattiva, SSID, Password, Timer)."""
    from app.services.timers import timed_action_service
    try:
        res = await eero_client.set_guest_network(
            enabled=payload.enabled,
            name=payload.name,
            password=payload.password
        )
        timer = None
        if payload.enabled:
            if payload.timer_preset == "none":
                await timed_action_service.cancel_guest_timer()
            elif (payload.timer_preset and payload.timer_preset.strip()) or payload.duration_minutes is not None:
                timer = await timed_action_service.set_guest_timer(
                    preset=payload.timer_preset,
                    duration_minutes=payload.duration_minutes,
                    guest_name=payload.name or (res.get("name") if isinstance(res, dict) else "") or "eero Guest",
                )
            else:
                timer = await timed_action_service.get_guest_timer()
        else:
            await timed_action_service.cancel_guest_timer()

        # Rigenera il QR Code aggiornato
        qr_code = ""
        qr_code_light = ""
        qr_code_dark = ""
        if payload.enabled:
            ssid = payload.name or "eero Guest"
            pwd = payload.password or ""
            qr_code_light = generate_wifi_qr_code(ssid=ssid, password=pwd, dark_mode=False)
            qr_code_dark = generate_wifi_qr_code(ssid=ssid, password=pwd, dark_mode=True)
            qr_code = qr_code_light

        return {
            "status": "success",
            "guest_network": res,
            "timer": timer,
            "qr_code_data_url": qr_code,
            "qr_code_data_url_light": qr_code_light,
            "qr_code_data_url_dark": qr_code_dark,
        }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.guest_update_failed", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/guest/timer", dependencies=[Depends(require_permission("action_toggle_guest"))])
async def set_guest_network_timer(payload: GuestTimerRequest):
    """Imposta o annulla lo spegnimento automatico temporizzato della rete ospiti."""
    from app.services.timers import timed_action_service
    try:
        preset_norm = (payload.preset or "").strip().lower()
        if preset_norm == "none" or (not preset_norm and payload.duration_minutes is None):
            await timed_action_service.cancel_guest_timer()
            return {"status": "success", "timer": None}

        network = await eero_client.get_network_details()
        guest = network.get("guest_network", {}) if isinstance(network, dict) else {}
        ssid = guest.get("name") or "eero Guest"
        password = guest.get("password") or ""
        if not guest.get("enabled", False):
            guest = await eero_client.set_guest_network(enabled=True, name=ssid, password=password)

        timer = await timed_action_service.set_guest_timer(
            preset=preset_norm or None,
            duration_minutes=payload.duration_minutes,
            guest_name=ssid,
        )
        qr_light = generate_wifi_qr_code(ssid=ssid, password=password, dark_mode=False) if ssid else ""
        qr_dark = generate_wifi_qr_code(ssid=ssid, password=password, dark_mode=True) if ssid else ""
        return {
            "status": "success",
            "guest_network": guest,
            "timer": timer,
            "qr_code_data_url": qr_light,
            "qr_code_data_url_light": qr_light,
            "qr_code_data_url_dark": qr_dark,
        }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.guest_update_failed", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/guest/generate-password", dependencies=[Depends(require_permission("action_toggle_guest"))])
async def generate_random_guest_password():
    """Genera una password sicura e memorabile per gli ospiti."""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    # Genera password di 12 caratteri con caratteri sicuri
    password = "".join(secrets.choice(alphabet) for _ in range(12))
    return {"status": "success", "password": password}


@router.get("/advanced", dependencies=[Depends(require_permission("view_rules"))])
@router.get("/settings", dependencies=[Depends(require_permission("view_rules"))])
async def get_advanced_settings():
    """Toggle nativi eero (UPnP, Band Steering, WPA3, SQM, Thread, IPv6) piu' campi in sola lettura."""
    try:
        current = await eero_client.get_network_settings()
        return {
            "status": "success",
            **current,
            # alias legacy per i client che leggevano i vecchi nomi
            "ipv6_enabled": bool(current.get("ipv6_upstream")),
            "upnp_enabled": current.get("upnp") is not False,
            "band_steering_enabled": current.get("band_steering") is not False,
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.advanced_fetch_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/advanced", dependencies=[Depends(require_permission("action_manage_rules"))])
@router.put("/settings", dependencies=[Depends(require_permission("action_manage_rules"))])
async def update_advanced_settings(payload: AdvancedSettingsRequest):
    """Applica davvero i toggle richiesti sul cloud eero e restituisce lo stato aggiornato."""
    changes = payload.changes()
    if not changes:
        raise HTTPException(status_code=400, detail="No settings provided")
    try:
        updated = await eero_client.update_network_settings(changes)
        background_poller.invalidate_cache()
        return {
            "status": "success",
            "message": tr("network.advanced_updated"),
            "settings": updated,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.advanced_update_failed", error=e)
        raise HTTPException(status_code=500, detail=str(e))


class SwitchNetworkRequest(BaseModel):
    network_id: str = Field(..., description="ID della rete eero verso cui effettuare lo switch")


@router.get("/list", dependencies=[Depends(require_permission("view_topology"))])
async def list_available_networks():
    """Restituisce l'elenco di tutte le reti mesh eero associate all'account (Issue #22)."""
    try:
        if not eero_client.available_networks and eero_client.is_authenticated:
            await eero_client.fetch_account_info()
        networks = eero_client.get_available_networks()
        return {
            "status": "success",
            "active_network_id": eero_client.current_network_id,
            "networks": networks
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.networks_list_failed", error=str(e))
        return {
            "status": "error",
            "message": str(e),
            "active_network_id": eero_client.current_network_id,
            "networks": eero_client.get_available_networks()
        }


@router.post("/switch", dependencies=[Depends(require_permission("__admin__"))])
async def switch_network(payload: SwitchNetworkRequest):
    """Hot-swap immediato della rete eero attiva con refresh istantaneo della cache RAM."""
    try:
        res = await eero_client.switch_network(payload.network_id)
        # Invalida cache poller ed esegue polling immediato per la nuova rete
        background_poller.invalidate_cache()
        await background_poller._poll_and_cache()
        cached = background_poller.get_cached_state()
        return {
            "status": "success",
            "message": tr("network.switched", network_id=payload.network_id),
            "active_network_id": eero_client.current_network_id,
            "data": cached
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.network_switch_failed", error=e)
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/top-hogs", dependencies=[Depends(require_permission("view_topology"))])
async def get_top_bandwidth_hogs(limit: int = 5, period: str = "daily"):
    """Classifica dei dispositivi che hanno consumato più banda (Top Hogs) - v1.5.0 Insights Suite."""
    try:
        curr_net = eero_client.current_network_id
        is_demo_flag = 1 if getattr(eero_client, "is_demo_mode", False) else 0
        raw_hogs = await db_service.get_top_bandwidth_hogs(network_id=curr_net, limit=limit, period=period, is_demo=is_demo_flag)
        hogs = []
        
        # Fallback dai dispositivi attualmente in cache se lo storico è ancora scarso
        if not raw_hogs:
            cached_devs = background_poller.cached_devices or []
            demo_factor = 1.0 if (period == "daily" or not is_demo_flag) else (4.2 if period == "weekly" else 14.8)
            sorted_devs = sorted(
                cached_devs,
                key=lambda d: float(d.get("rx_bytes") or 0) + float(d.get("tx_bytes") or 0),
                reverse=True
            )
            for d in sorted_devs:
                rx_b = round(float(d.get("rx_bytes") or 0) * demo_factor, 1)
                tx_b = round(float(d.get("tx_bytes") or 0) * demo_factor, 1)
                tot_b = rx_b + tx_b
                avg_dl = float(d.get("download_rate_mbps") or 0)
                avg_ul = float(d.get("upload_rate_mbps") or 0)
                if tot_b < 1024 and avg_dl <= 0 and avg_ul <= 0:
                    continue
                d_name = d.get("custom_name") or d.get("nickname") or d.get("hostname") or d.get("mac")
                hogs.append({
                    "mac": d.get("mac"),
                    "mac_address": d.get("mac"),
                    "nickname": d_name,
                    "hostname": d_name,
                    "display_name": d_name,
                    "custom_name": d.get("custom_name"),
                    "category": d.get("category") or "Altro",
                    "custom_icon": d.get("custom_icon") or "device",
                    "ip": d.get("ip"),
                    "rx_bytes": rx_b,
                    "tx_bytes": tx_b,
                    "download_bytes": rx_b,
                    "upload_bytes": tx_b,
                    "total_bytes": tot_b,
                    "avg_down_mbps": avg_dl,
                    "avg_up_mbps": avg_ul,
                })
                if len(hogs) >= limit:
                    break
        else:
            # Filtra i dispositivi < 1 KB (0 B nel periodo) come in /api/metrics/top-hogs (#151)
            # senza ricadere nel fallback dei contatori lifetime.
            cached_by_mac: Dict[str, Dict[str, Any]] = {}
            for d in (background_poller.cached_devices or []):
                m = str(d.get("mac") or d.get("mac_address") or "").lower().strip()
                if m:
                    cached_by_mac[m] = d

            meta_by_mac = await db_service.get_all_device_metadata()

            for h in raw_hogs:
                rx_val = float(h.get("rx_bytes") or 0)
                tx_val = float(h.get("tx_bytes") or 0)
                tot_val = float(h.get("total_bytes") if h.get("total_bytes") is not None else (rx_val + tx_val))
                if tot_val < 1024 and not is_demo_flag:
                    continue
                h.setdefault("download_bytes", rx_val)
                h.setdefault("upload_bytes", tx_val)

                m = str(h.get("mac") or "").lower().strip()
                cached_dev = cached_by_mac.get(m)
                meta = meta_by_mac.get(m)

                best_name = None
                if meta and meta.get("custom_name") and meta["custom_name"].strip():
                    best_name = meta["custom_name"].strip()
                elif cached_dev:
                    best_name = (
                        cached_dev.get("custom_name")
                        or cached_dev.get("nickname")
                        or cached_dev.get("hostname")
                    )

                if not best_name and h.get("hostname") and str(h.get("hostname")).lower() != m:
                    best_name = h["hostname"]

                final_name = best_name or h.get("hostname") or h.get("mac")
                h["nickname"] = final_name
                h["hostname"] = final_name
                h["display_name"] = final_name

                if cached_dev:
                    if not h.get("category") or h.get("category") == "Altro":
                        h["category"] = cached_dev.get("category") or (meta.get("category") if meta else "Altro")
                    if not h.get("custom_icon") or h.get("custom_icon") == "device":
                        h["custom_icon"] = cached_dev.get("custom_icon") or (meta.get("custom_icon") if meta else "device")
                    if "ip" not in h:
                        h["ip"] = cached_dev.get("ip")
                elif meta:
                    if not h.get("category") or h.get("category") == "Altro":
                        h["category"] = meta.get("category") or "Altro"
                    if not h.get("custom_icon") or h.get("custom_icon") == "device":
                        h["custom_icon"] = meta.get("custom_icon") or "device"

                hogs.append(h)

        return {
            "status": "success",
            "network_id": curr_net,
            "period": period,
            "top_hogs": hogs
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.bandwidth_hogs_failed", error=str(e))
        return {"status": "error", "message": str(e), "top_hogs": []}


# =========================================================================
# REVERSE CLIENT ENRICHMENT & NDP DISCOVERY (Issue #57 - @jpatchMC)
# =========================================================================

class NeighborMappingItem(BaseModel):
    ip: str = Field(..., description="Indirizzo IPv6 (ULA/GUA) o IPv4 da associare")
    mac: str = Field(..., description="Indirizzo MAC del dispositivo fisico")
    type: Optional[str] = Field("ULA", description="Tipo di indirizzo: ULA, GUA, IPv4")
    source: Optional[str] = Field("api", description="Origine della rilevazione (es. adguard_agent, cron, ndp)")


class NeighborIngestRequest(BaseModel):
    source: Optional[str] = Field("external_agent", description="Sorgente del feed di dati")
    mappings: list[NeighborMappingItem] = Field(..., description="Elenco di associazioni IP-MAC rilevate")


class DeleteNeighborMappingRequest(BaseModel):
    mac: str = Field(..., description="MAC address dell'associazione da eliminare")
    ip: str = Field(..., description="Indirizzo IP da rimuovere")


@router.post("/enrichment/neighbors", dependencies=[Depends(require_permission("action_edit_devices"))])
async def ingest_neighbor_mappings(
    payload: NeighborIngestRequest,
    _auth=Depends(require_permission("network_control"))
):
    """
    Riceve un payload di associazioni IP-MAC scoperte via NDP o da agenti esterni (AdGuard Home, cron host).
    Valida e normalizza gli indirizzi, aggiorna SQLite ed effettua l'aggiornamento a caldo della cache RAM.
    """
    from app.services.enrichment_service import enrichment_service
    raw_list = [item.model_dump() for item in payload.mappings]
    result = await enrichment_service.ingest_neighbor_mappings(raw_list, source=payload.source or "api")
    return result


@router.get("/enrichment/mappings", dependencies=[Depends(require_permission("view_devices"))])
async def get_discovered_mappings(limit: int = 500):
    """Restituisce l'elenco di tutti gli indirizzi IP scoperti e arricchiti via NDP / AdGuard."""
    rows = await db_service.get_all_discovered_ips_list(limit=limit)
    return {
        "status": "success",
        "total_mappings": len(rows),
        "mappings": rows
    }


@router.delete("/enrichment/mappings", dependencies=[Depends(require_permission("action_edit_devices"))])
async def delete_discovered_mapping(
    payload: DeleteNeighborMappingRequest,
    _auth=Depends(require_permission("network_control"))
):
    """Elimina una specifica associazione IP-MAC scoperta e aggiorna la cache in RAM."""
    from app.services.enrichment_service import enrichment_service
    deleted = await db_service.delete_discovered_ip(payload.mac, payload.ip)
    if deleted:
        await enrichment_service.refresh_cached_devices_enrichment()
        return {"status": "success", "message": tr("network.mapping_removed", ip=payload.ip, mac=payload.mac)}
    return {"status": "not_found", "message": tr("network.mapping_not_found")}


@router.post("/enrichment/scan-adguard", dependencies=[Depends(require_permission("action_edit_devices"))])
async def trigger_adguard_scan(
    _auth=Depends(require_permission("network_control"))
):
    """
    Avvia una scansione attiva on-demand delle istanze AdGuard Home configurate:
    identifica i client orfani/bare IP, invia una probe NDP per risolvere il MAC e aggiorna la dashboard.
    """
    from app.services.enrichment_service import enrichment_service
    res = await enrichment_service.scan_all_adguard_instances()
    return res


# =========================================================================
# v1.7.0 — IPv6 FIREWALL, PLACEMENT TEST, GUARDIAN VPN, SERIAL CLAIM & AI ASSISTANT
# =========================================================================

class IPv6FirewallRuleRequest(BaseModel):
    mac: str = Field(..., description="MAC address del dispositivo destinatario")
    device_name: Optional[str] = Field(None, description="Nome descrittivo del dispositivo")
    protocol: str = Field("tcp", description="Protocollo (tcp, udp, both)")
    ports: str = Field(..., description="Porta o range di porte (es. 443 o 8000-8080)")


class PlacementTestRequest(BaseModel):
    location: str = Field("New Node", description="Posizione del nodo da testare")


class GuardianVPNRequest(BaseModel):
    enabled: bool = Field(..., description="Attiva o disattiva Guardian VPN")


class RegisterEeroNodeRequest(BaseModel):
    serial: str = Field(..., description="Numero di serie del nodo eero")
    location: str = Field("Living Room", description="Posizione/stanza assegnata al nodo")


class AssistantPromptRequest(BaseModel):
    prompt: str = Field(..., description="Domanda o comando diagnostico per eero AI Assistant")
    stream: bool = Field(True, description="Se True, trasmette la risposta via Server-Sent Events (SSE)")


@router.get("/ipv6-firewall", dependencies=[Depends(require_permission("view_rules"))])
async def get_ipv6_firewall_rules():
    """Restituisce l'elenco delle regole del firewall IPv6 (Issue #90)."""
    rules = await eero_client.get_ipv6_firewall_rules()
    return {"status": "success", "rules": rules}


@router.post("/ipv6-firewall", dependencies=[Depends(require_permission("action_manage_rules"))])
async def create_ipv6_firewall_rule(
    payload: IPv6FirewallRuleRequest,
    _auth=Depends(require_permission("action_manage_rules")),
):
    """Aggiunge una nuova regola pinhole al firewall IPv6 (Issue #90)."""
    try:
        return await eero_client.add_ipv6_firewall_rule(payload.model_dump())
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/ipv6-firewall/{rule_id}", dependencies=[Depends(require_permission("action_manage_rules"))])
async def remove_ipv6_firewall_rule(
    rule_id: str,
    _auth=Depends(require_permission("action_manage_rules")),
):
    """Rimuove una regola dal firewall IPv6 (Issue #90)."""
    try:
        return await eero_client.delete_ipv6_firewall_rule(rule_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/placement-test", dependencies=[Depends(require_permission("view_topology"))])
async def run_mesh_placement_test(
    payload: PlacementTestRequest,
    _auth=Depends(require_permission("action_manage_rules")),
):
    """Esegue il test di posizionamento RF dei nodi mesh."""
    try:
        return await eero_client.run_placement_test(location=payload.location)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/guardian-vpn", dependencies=[Depends(require_permission("view_topology"))])
async def get_guardian_vpn():
    """Restituisce lo stato di Guardian VPN (eero Plus)."""
    return await eero_client.get_guardian_vpn_status()


@router.put("/guardian-vpn", dependencies=[Depends(require_permission("action_manage_rules"))])
async def update_guardian_vpn(
    payload: GuardianVPNRequest,
    _auth=Depends(require_permission("action_manage_rules")),
):
    """Attiva o disattiva Guardian VPN (eero Plus)."""
    try:
        return await eero_client.set_guardian_vpn_status(payload.enabled)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/eeros/register", dependencies=[Depends(require_permission("__admin__"))])
async def register_new_eero_node(
    payload: RegisterEeroNodeRequest,
    _auth=Depends(require_permission("action_manage_rules")),
):
    """Registra un nuovo nodo hardware eero tramite numero di serie."""
    try:
        res = await eero_client.register_eero_node(serial=payload.serial, location=payload.location)
        await background_poller.poll_once()
        return res
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


def _build_assistant_diagnostic_reply(prompt: str) -> str:
    """Genera una risposta diagnostica contestuale basata sulla telemetria reale in cache."""
    cached = background_poller.get_cached_state()
    net = cached.get("network") or {}
    eeros = cached.get("eeros") or []
    devices = cached.get("devices") or []
    health = cached.get("health_score") or 100
    connected_devs = [d for d in devices if d.get("connected")]
    wireless_devs = [d for d in connected_devs if d.get("wireless")]
    weak_devs = [
        d for d in wireless_devs
        if isinstance(d.get("signal_dbm"), (int, float)) and d["signal_dbm"] < -72
    ]
    echo_nodes = [n for n in eeros if n.get("is_echo_node")]
    gw_node = next((n for n in eeros if n.get("is_gateway")), eeros[0] if eeros else {})
    sp = (net.get("speedtest") or {})

    q = (prompt or "").strip().lower()
    lines = []
    lines.append(
        f"**{net.get('name') or 'eero Mesh'}** — Health Score: **{health}/100** | "
        f"Nodes: **{len(eeros)}** ({len(echo_nodes)} eero Built-in) | "
        f"Active Clients: **{len(connected_devs)}**/{len(devices)}."
    )
    if any(k in q for k in ("weak", "signal", "rssi", "dbm", "debol", "segnale", "wifi", "wi-fi")):
        if weak_devs:
            names = ", ".join(
                f"{d.get('nickname') or d.get('hostname')} ({d.get('signal_dbm')} dBm on {d.get('connected_eero_name')})"
                for d in weak_devs[:5]
            )
            lines.append(f"⚠️ Weak RF signal detected on **{len(weak_devs)}** client(s): {names}.")
        else:
            lines.append("✅ All connected wireless clients report healthy RSSI signal levels (>= -72 dBm).")
    elif any(k in q for k in ("speed", "wan", "isp", "velocit", "banda", "throughput")):
        lines.append(
            f"🌐 Gateway **{gw_node.get('name', 'Gateway')}** ({gw_node.get('ip', 'DHCP')}) — "
            f"Last Speedtest: **{sp.get('download_mbps', 0)} Mbit/s** down / **{sp.get('upload_mbps', 0)} Mbit/s** up "
            f"(ping **{sp.get('ping_ms', 0)} ms**)."
        )
    elif any(k in q for k in ("node", "mesh", "backhaul", "nodi", "echo", "gateway")):
        node_summaries = [
            f"{n.get('name')} ({n.get('model')}, {'Gateway' if n.get('is_gateway') else n.get('backhaul_type') or 'Mesh'}, {n.get('connected_clients_count', 0)} clients)"
            for n in eeros
        ]
        lines.append("📡 Mesh Topology: " + " • ".join(node_summaries))
    else:
        lines.append(
            f"🌐 Gateway: **{gw_node.get('name', 'Gateway')}** | Speedtest: **{sp.get('download_mbps', 0)}/{sp.get('upload_mbps', 0)} Mbit/s**."
        )
        if weak_devs:
            lines.append(f"💡 Tip: {len(weak_devs)} device(s) have RSSI below -72 dBm; consider running a Placement Test or checking 5/6 GHz steering.")
        else:
            lines.append("✅ RF spectrum, mesh backhaul, and client distribution are operating within optimal parameters.")

    return "\n\n".join(lines)


@router.post("/assistant", dependencies=[Depends(require_permission("view_topology"))])
async def query_network_assistant(payload: AssistantPromptRequest):
    """
    Assistente diagnostico AI con supporto streaming SSE (Server-Sent Events) (v1.7.0).
    Analizza in tempo reale la topologia mesh, il segnale RF e le metriche WAN.
    """
    reply_text = _build_assistant_diagnostic_reply(payload.prompt)
    if not payload.stream:
        return {"status": "success", "reply": reply_text}

    async def _sse_generator():
        words = reply_text.split(" ")
        chunk_size = 4
        for i in range(0, len(words), chunk_size):
            token = " ".join(words[i:i + chunk_size]) + (" " if i + chunk_size < len(words) else "")
            yield f"data: {json.dumps({'token': token, 'done': False})}\n\n"
            await asyncio.sleep(0.015)
        yield f"data: {json.dumps({'token': '', 'done': True, 'full_reply': reply_text})}\n\n"

    return StreamingResponse(_sse_generator(), media_type="text/event-stream")



