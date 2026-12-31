import logging
from typing import Any, Dict, List, Optional
import re
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

from app.i18n import log_event, tr
from app.routers.dependencies import require_permission

from app.services.db import db_service
from app.services.eero.devices import is_echo_builtin_eligible
from app.services.eero_client import eero_client, get_adguard_tags
from app.services.poller import background_poller

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/devices", tags=["Device Management"])


class DeviceMetadataRequest(BaseModel):
    custom_name: Optional[str] = None
    custom_icon: Optional[str] = Field("device", description="Icona: laptop, smartphone, server, tv, gamepad, iot, camera, printer, tablet, speaker")
    category: Optional[str] = Field("Altro", description="Categoria: Computer, Mobile, Smart Home, Intrattenimento, Server/Rete, Gaming")
    custom_notes: Optional[str] = None
    static_ip: Optional[str] = None
    is_favorite: Optional[bool] = False
    is_low_latency_target: Optional[bool] = False
    dns_sync_excluded: Optional[bool] = False
    is_echo_builtin: Optional[bool] = False


class DeviceSeenRequest(BaseModel):
    macs: List[str] = Field(..., min_length=1, max_length=1000, description="MAC address dei dispositivi da aggiornare")
    seen: bool = Field(True, description="True = segna come visto (nasconde NUOVO), False = annulla")


MAC_RE = re.compile(r"^[0-9a-f]{2}(:[0-9a-f]{2}){5}$")


class DeviceRenameRequest(BaseModel):
    nickname: str = Field(..., description="Nuovo nome dispositivo da sincronizzare con il cloud eero")


class ReservationRequest(BaseModel):
    ip: str = Field(..., max_length=45, description="Indirizzo IP statico da riservare per il dispositivo")
    description: Optional[str] = Field(None, max_length=100, description="Descrizione della prenotazione")


class PortForwardRequest(BaseModel):
    ip: str = Field(..., max_length=45, description="Indirizzo IP interno di destinazione")
    port_from: int = Field(..., ge=1, le=65535, description="Porta esterna WAN (1-65535)")
    port_to: int = Field(..., ge=1, le=65535, description="Porta interna LAN (1-65535)")
    protocol: str = Field("tcp", pattern="^(tcp|udp|both)$", description="Protocollo: tcp, udp, o both")
    description: str = Field("Custom Service", max_length=100, description="Etichetta descrittiva della regola")


class DeviceProfileAssignRequest(BaseModel):
    profile_id: Optional[str] = Field(None, description="ID del profilo utente Cloud a cui associare il dispositivo (null per disassociare)")


@router.get("", dependencies=[Depends(require_permission("view_devices"))])
async def list_devices(
    search: Optional[str] = None,
    band: Optional[str] = None,
    node: Optional[str] = None,
    connected_only: Optional[bool] = None,
    category: Optional[str] = None,
    profile: Optional[str] = None,
    is_new_only: Optional[bool] = None,
    sort_by: Optional[str] = None,
):
    """Restituisce l'elenco dei dispositivi arricchiti con metadati locali, first_seen e filtri."""
    cached = background_poller.get_cached_state()
    devices = cached.get("devices", [])

    filtered = []
    for d in devices:
        # Filtro connessione
        if connected_only is not None and d.get("connected") != connected_only:
            continue

        # Filtro nuovi dispositivi (Issue #60)
        if is_new_only is True and not d.get("is_new"):
            continue
        
        # Filtro frequenza wireless
        if band and d.get("wireless_band") != band and band != "all":
            if band == "wired" and d.get("connection_type") != "wired":
                continue
            elif band != "wired" and d.get("wireless_band") != band:
                continue

        # Filtro nodo eero collegato
        if node and node != "all":
            if str(d.get("connected_eero_id")) != node and str(d.get("connected_eero_name")) != node:
                continue

        # Filtro categoria
        if category and category != "all" and d.get("category") != category:
            continue

        # Filtro profilo utente
        if profile and profile != "all":
            if profile == "unassigned":
                if d.get("profile_id"):
                    continue
            else:
                p_id = str(d.get("profile_id") or "")
                p_name = str(d.get("profile_name") or "").lower()
                if p_id != profile and p_name != profile.lower():
                    continue

        # Filtro ricerca testuale
        if search:
            s = search.lower()
            name = (d.get("custom_name") or d.get("nickname") or d.get("hostname") or "").lower()
            ip = (d.get("ip") or "").lower()
            mac = (d.get("mac") or d.get("mac_address") or "").lower()
            notes = (d.get("custom_notes") or "").lower()
            prof_n = (d.get("profile_name") or "").lower()
            if s not in name and s not in ip and s not in mac and s not in notes and s not in prof_n:
                continue

        filtered.append(d)

    # Ordinamento per primo accesso / più recenti (Issue #60)
    if sort_by == "first_seen_desc":
        filtered.sort(key=lambda x: str(x.get("first_seen") or ""), reverse=True)
    elif sort_by == "first_seen_asc":
        filtered.sort(key=lambda x: str(x.get("first_seen") or ""))

    # Arricchimento pause temporizzate persistenti (v1.8.2 Build 2)
    try:
        from app.services.timers import timed_action_service
        active_timers = await timed_action_service.list_active_timers()
        dev_timers = active_timers.get("devices") or {}
    except Exception:
        dev_timers = {}

    enriched = []
    for d in filtered:
        mac_k = str(d.get("mac") or d.get("mac_address") or "").strip().lower()
        id_k = str(d.get("id") or "").strip().lower()
        timer = dev_timers.get(mac_k) or dev_timers.get(id_k)
        if timer or "pause_timer" in d:
            item = dict(d)
            item["pause_timer"] = timer
            enriched.append(item)
        else:
            enriched.append(d)

    return {
        "status": "success",
        "total": len(devices),
        "count": len(enriched),
        "devices": enriched
    }


@router.get("/export/hosts", response_class=PlainTextResponse, dependencies=[Depends(require_permission("view_devices"))])
async def export_hosts(
    connected_only: bool = Query(True, description="Esporta solo dispositivi attualmente connessi"),
    domain_suffix: Optional[str] = Query(None, description="Suffisso dominio opzionale (es. .lan o .home)")
):
    """Esporta la lista dispositivi in formato standard /etc/hosts (compatibile con AdGuard Home, Pi-hole, dnsmasq)."""
    cached = background_poller.get_cached_state()
    devices = cached.get("devices", [])

    lines = [
        "# ========================================================================",
        "# eero Mesh Network - Hosts Export for AdGuard Home / Pi-hole / dnsmasq",
        "# ========================================================================",
        ""
    ]

    suffix = f".{domain_suffix.lstrip('.')}" if domain_suffix else ""

    for d in devices:
        if d.get("dns_sync_excluded"):
            continue
        if connected_only and not d.get("connected"):
            continue
        ip = d.get("ip")
        if not ip or ip.startswith("169.254."):
            continue

        raw_name = d.get("nickname") or d.get("hostname") or d.get("device_name") or f"device-{ip.replace('.', '-')}"
        clean_name = re.sub(r"[^a-zA-Z0-9\-_]", "-", raw_name).strip("-").lower()
        if not clean_name:
            clean_name = f"device-{ip.replace('.', '-')}"

        host_fqdn = f"{clean_name}{suffix}"
        mac = d.get("mac") or tr("notifications.not_available")
        lines.append(f"{ip:<16} {host_fqdn:<32} # {raw_name} ({mac})")

    return "\n".join(lines) + "\n"


@router.get("/export/adguard", dependencies=[Depends(require_permission("view_devices"))])
async def export_adguard(
    connected_only: bool = Query(True, description="Esporta solo dispositivi attualmente connessi"),
    include_ipv6: bool = Query(True, description="Includi indirizzi IPv6 negli identificatori del client")
):
    """Esporta i dispositivi in formato JSON conforme alla configurazione client di AdGuard Home (/control/clients)."""
    cached = background_poller.get_cached_state()
    devices = cached.get("devices", [])

    clients = []
    for d in devices:
        if d.get("dns_sync_excluded"):
            continue
        if connected_only and not d.get("connected"):
            continue
        ip = d.get("ip")
        mac = d.get("mac")
        if not ip and not mac:
            continue

        ids = []
        if ip and isinstance(ip, str) and "." in ip and not ip.startswith("169.254."):
            ids.append(ip.strip())
        if include_ipv6:
            for v6 in (d.get("ipv6_addresses") or []):
                if isinstance(v6, str) and ":" in v6 and not v6.lower().startswith("fe80:"):
                    v6_clean = v6.strip()
                    if v6_clean and v6_clean not in ids:
                        ids.append(v6_clean)
        if mac and isinstance(mac, str) and len(mac) >= 12:
            mac_clean = mac.strip().upper()
            if mac_clean not in ids:
                ids.append(mac_clean)

        if not ids:
            continue

        name = d.get("nickname") or d.get("hostname") or d.get("device_name") or f"eero-client-{ip or mac}"
        cat = d.get("category", "")
        icon = d.get("custom_icon", "")

        clients.append({
            "name": name,
            "ids": ids,
            "tags": get_adguard_tags(cat, icon),
            "upstreams": [],
            "blocked_services": [],
            "use_global_blocked_services": True,
            "use_global_settings": True,
            "filtering_enabled": True,
            "parental_enabled": False,
            "safebrowsing_enabled": True,
            "safesearch_enabled": False,
        })

    return {
        "status": "success",
        "count": len(clients),
        "clients": clients
    }



@router.post("/seen", dependencies=[Depends(require_permission("action_edit_devices"))])
async def mark_devices_seen(payload: DeviceSeenRequest):
    """Segna uno o più dispositivi come visti, rimuovendo il badge NUOVO, o annulla l'operazione (Issue #60)."""
    macs = {m.strip().lower() for m in payload.macs if m and m.strip()}
    invalid = sorted(m for m in macs if not MAC_RE.match(m))
    if invalid:
        raise HTTPException(status_code=400, detail=tr("devices.invalid_mac", macs=", ".join(invalid[:5])))
    updated = await db_service.set_known_devices_seen(macs, seen=payload.seen)
    background_poller.mark_cached_devices_seen(macs, seen=payload.seen)
    return {"status": "success", "updated": updated, "seen": payload.seen}


@router.post("/{device_id_or_mac:path}/metadata", dependencies=[Depends(require_permission("action_edit_devices"))])
async def save_device_metadata(device_id_or_mac: str, payload: DeviceMetadataRequest):
    """Salva nel database SQLite locale note, categoria, icona personalizzata e preferiti per il dispositivo."""
    clean_target = device_id_or_mac.strip().lower()
    cached = background_poller.get_cached_state()
    devices = cached.get("devices", [])
    
    target_dev = next(
        (d for d in devices if (d.get("mac") or "").lower() == clean_target or str(d.get("id", "")).lower() == clean_target or str(d.get("url", "")).lower().endswith(clean_target) or str(d.get("ip", "")).lower() == clean_target),
        None
    )

    if payload.is_echo_builtin is True and target_dev is not None and not is_echo_builtin_eligible(target_dev):
        raise HTTPException(status_code=400, detail=tr("devices.echo_builtin_incompatible"))

    target_mac = (target_dev.get("mac") if target_dev else (clean_target if ":" in clean_target else None)) or clean_target
    
    updated = await db_service.upsert_device_metadata(
        mac_address=target_mac.lower(),
        **payload.model_dump(exclude_unset=True)
    )
    background_poller.update_cached_device_metadata(target_mac, updated)
    return {"status": "success", "metadata": updated}


@router.post("/{device_id:path}/rename", dependencies=[Depends(require_permission("action_edit_devices"))])
async def rename_device(device_id: str, payload: DeviceRenameRequest):
    """Rinomina il dispositivo sincronizzando il nuovo nickname con il cloud eero."""
    try:
        res = await eero_client.update_device(device_id=device_id, nickname=payload.nickname.strip())
        return res
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.device_rename_failed", device_id=device_id, error=e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{mac_address}/rules", dependencies=[Depends(require_permission("view_devices"))])
async def get_device_rules(mac_address: str):
    """Restituisce la prenotazione DHCP attiva e tutte le regole di port forwarding per questo dispositivo con associazione multi-chiave."""
    try:
        mac_clean = mac_address.lower().strip()
        cached = background_poller.get_cached_state()
        live_device = next((d for d in cached.get("devices", []) if (d.get("mac") or "").lower() == mac_clean), None)
        live_ip = (live_device.get("ip") if live_device else "") or ""
        live_id = str(live_device.get("id") or "") if live_device else ""
        live_url = str(live_device.get("url") or "") if live_device else ""
        
        forwards_res = await eero_client.get_forwards_and_reservations()
        all_reservations = forwards_res.get("reservations", [])
        all_forwards = forwards_res.get("forwards", [])
        
        # 1. Trova prenotazione per questo MAC, IP o URL/ID device
        dev_reservation = None
        for r in all_reservations:
            if not isinstance(r, dict):
                continue
            r_mac = (r.get("mac") or r.get("mac_address") or "").lower().strip()
            r_ip = str(r.get("ip") or r.get("ip_address") or "").strip()
            r_dev = str(r.get("device") or r.get("device_id") or "")
            
            if r_mac and r_mac == mac_clean:
                dev_reservation = r
                break
            if live_ip and r_ip and r_ip == live_ip:
                dev_reservation = r
                break
            if live_id and r_dev and (live_id in r_dev or r_dev == live_id):
                dev_reservation = r
                break
            if live_url and r_dev and (live_url in r_dev or r_dev == live_url):
                dev_reservation = r
                break
        
        # Determina l'IP effettivo o prenotato
        dev_ip = dev_reservation.get("ip") if dev_reservation else live_ip
        res_url = str(dev_reservation.get("url") or "") if dev_reservation else ""
        res_id = str(dev_reservation.get("id") or "") if dev_reservation else ""

        # 2. Trova tutte le regole di port forward associate a questo dispositivo o alla sua prenotazione
        dev_forwards = []
        for f in all_forwards:
            if not isinstance(f, dict):
                continue
            f_ip = str(f.get("ip") or f.get("internal_ip") or f.get("ip_address") or "").strip()
            f_ip_clean = f_ip.split("/")[0].split(":")[0].strip()
            f_mac = (f.get("mac") or f.get("mac_address") or "").lower().strip()
            f_res = str(f.get("reservation") or f.get("reservation_id") or "")
            f_dev = str(f.get("device") or f.get("device_id") or "")
            
            # Match per MAC diretto
            if f_mac and f_mac == mac_clean:
                dev_forwards.append(f)
                continue
            # Match per IP target, live o prenotato
            target_ips = {ip for ip in (dev_ip, live_ip, (dev_reservation.get("ip") if dev_reservation else None)) if ip}
            if f_ip_clean and f_ip_clean in target_ips:
                dev_forwards.append(f)
                continue
            # Match per device ID o URL
            if live_id and f_dev and (live_id in f_dev or f_dev == live_id):
                dev_forwards.append(f)
                continue
            elif live_url and f_dev and (live_url in f_dev or f_dev == live_url):
                dev_forwards.append(f)
                continue
            # Match per reservation URL o ID
            if res_url and f_res and (f_res == res_url or res_id in f_res or res_url in f_res):
                dev_forwards.append(f)
                continue
            elif res_id and f_res and res_id in f_res:
                dev_forwards.append(f)
                continue
        
        return {
            "status": "success",
            "mac_address": mac_clean,
            "current_ip": dev_ip or live_ip or None,
            "reservation": dev_reservation,
            "forwards": dev_forwards,
            "all_reservations": all_reservations,
            "all_forwards": all_forwards,
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.device_rules_fetch_failed", exc_info=True, mac=mac_address, error=str(e))
        return {
            "status": "success",
            "mac_address": mac_address.lower(),
            "current_ip": None,
            "reservation": None,
            "forwards": [],
            "all_reservations": [],
            "all_forwards": [],
        }


@router.post("/{mac_address}/reservation", dependencies=[Depends(require_permission("action_manage_rules"))])
async def set_device_reservation(mac_address: str, payload: ReservationRequest):
    """Riserva un IP statico DHCP per il dispositivo su Amazon eero, riassegnando se necessario."""
    mac_clean = mac_address.lower().strip()
    target_ip = payload.ip.strip()
    
    # Se l'IP era già prenotato per un vecchio MAC o un'altra interfaccia dello stesso host, elimina prima la vecchia prenotazione per evitare conflitti su eero
    forwards_res = await eero_client.get_forwards_and_reservations()
    for res in forwards_res.get("reservations", []):
        if not isinstance(res, dict):
            continue
        res_ip = str(res.get("ip") or res.get("ip_address") or "").strip()
        res_mac = (res.get("mac") or res.get("mac_address") or "").lower().strip()
        if res_ip == target_ip and res_mac != mac_clean:
            old_res_id = res.get("id") or res_mac
            log_event(logger, logging.INFO, "log_eero.reservation_reassigning", ip=target_ip, old_mac=res_mac, mac=mac_clean, reservation_id=old_res_id)
            try:
                await eero_client.delete_reservation(old_res_id)
            except Exception as e:
                log_event(logger, logging.WARNING, "log_eero.reservation_old_delete_failed", reservation_id=old_res_id, error=e)
            
    try:
        res = await eero_client.add_reservation(
            ip=target_ip,
            mac=mac_clean,
            description=payload.description or "Static IP"
        )
        # Aggiorna anche static_ip nei metadati locali
        await db_service.upsert_device_metadata(mac_address=mac_clean, static_ip=target_ip)
        return {"status": "success", "reservation": res}
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.reservation_add_failed", mac=mac_clean, error=e)
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{mac_address}/reservation", dependencies=[Depends(require_permission("action_manage_rules"))])
async def delete_device_reservation(mac_address: str):
    """Rimuove la prenotazione IP statico dal router eero."""
    mac_clean = mac_address.lower().strip()
    cached = background_poller.get_cached_state()
    live_device = next((d for d in cached.get("devices", []) if (d.get("mac") or "").lower() == mac_clean), None)
    live_ip = (live_device.get("ip") if live_device else "") or ""

    forwards_res = await eero_client.get_forwards_and_reservations()
    target_res = next((
        r for r in forwards_res.get("reservations", []) 
        if isinstance(r, dict) and (
            (r.get("mac") or r.get("mac_address") or "").lower() == mac_clean
            or (live_ip and (r.get("ip") or "") == live_ip)
        )
    ), None)
    
    res_id = target_res.get("id") if target_res else mac_clean
    try:
        res = await eero_client.delete_reservation(res_id)
        # Pulisce static_ip nei metadati locali
        await db_service.upsert_device_metadata(mac_address=mac_clean, static_ip="")
        return {"status": "success", "deleted": res}
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.reservation_delete_failed", mac=mac_clean, error=e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/rules/forwards", dependencies=[Depends(require_permission("view_devices"))])
async def get_port_forwards_and_reservations():
    """Restituisce tutte le regole di port forwarding e prenotazioni IP configurate."""
    try:
        res = await eero_client.get_forwards_and_reservations()
        return {"status": "success", **res}
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.forwards_list_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{mac_address}/forwards", dependencies=[Depends(require_permission("action_manage_rules"))])
async def create_device_port_forward(mac_address: str, payload: PortForwardRequest):
    """Aggiunge una nuova regola di inoltro porte per il dispositivo."""
    try:
        res = await eero_client.add_port_forward(
            ip=payload.ip.strip(),
            port_from=payload.port_from,
            port_to=payload.port_to,
            protocol=payload.protocol,
            description=payload.description.strip()
        )
        return {"status": "success", "forward": res}
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.forward_add_failed", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{mac_address}/forwards/{forward_id}", dependencies=[Depends(require_permission("action_manage_rules"))])
async def delete_device_port_forward(mac_address: str, forward_id: str):
    """Elimina una regola di inoltro porte."""
    try:
        res = await eero_client.delete_port_forward(forward_id)
        return {"status": "success", "deleted": res}
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.forward_delete_failed", forward_id=forward_id, error=e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{mac_address}/profile", dependencies=[Depends(require_permission("action_manage_profiles"))])
async def assign_device_profile(mac_address: str, payload: DeviceProfileAssignRequest):
    """Assegna, sposta o rimuove un dispositivo da un profilo utente Cloud eero."""
    try:
        res = await eero_client.assign_device_to_profile(
            device_id_or_mac=mac_address,
            profile_id=payload.profile_id
        )
        # Sincronizza cache in memoria e re-indicizza tutti i dispositivi
        cached_p = await eero_client.get_profiles()
        background_poller.update_cached_profiles(cached_p)

        msg = tr("devices.profile_removed") if not payload.profile_id else tr("devices.profile_updated")
        return {
            "status": "success",
            "message": msg,
            "result": res
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.device_profile_assign_failed", exc_info=True, mac=mac_address, error=e)
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{mac_address}/usage", dependencies=[Depends(require_permission("view_devices"))])
async def get_device_usage(
    mac_address: str, 
    period: str = "daily", 
    resolution: int = Query(15, ge=5, le=1440)
):
    """Restituisce lo storico dell'utilizzo dati per il dispositivo (Daily, Weekly, Monthly) aggregato per intervallo."""
    try:
        is_demo_flag = 1 if getattr(eero_client, "is_demo_mode", False) else 0
        usage_data = await db_service.get_device_usage_history(
            mac_address=mac_address, 
            period=period, 
            resolution_minutes=resolution,
            is_demo=is_demo_flag
        )
        return {
            "status": "success",
            "data": usage_data
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.device_usage_fetch_failed", mac=mac_address, error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{mac}/clear-ula", dependencies=[Depends(require_permission("action_edit_devices"))])
async def clear_device_discovered_ula(mac: str):
    """Rimuove tutti gli indirizzi IPv6 ULA scoperti via NDP per il dispositivo specificato."""
    from app.services.enrichment_service import enrichment_service
    res = await enrichment_service.clear_device_discovered_ips(mac)
    return {
        "status": "success",
        "message": tr("devices.ula_cleared"),
        **res
    }


class PauseDeviceRequest(BaseModel):
    paused: bool = Field(..., description="True per mettere in pausa il dispositivo, False per riattivarlo")
    preset: Optional[str] = Field(None, description="Preset opzionale: 30m, 1h, 2h, 4h, 8h, until_7am o none")
    duration_minutes: Optional[int] = Field(None, ge=1, le=10080, description="Durata opzionale in minuti (1-10080)")


@router.post("/{device_id_or_mac:path}/pause", dependencies=[Depends(require_permission("action_pause_devices"))])
async def pause_device(device_id_or_mac: str, payload: PauseDeviceRequest):
    """Mette in pausa o riattiva un dispositivo, con timer persistente opzionale (v1.8.2 Build 2)."""
    from app.services.timers import timed_action_service

    clean_target = device_id_or_mac.strip().lower()
    cached = background_poller.get_cached_state()
    devices = cached.get("devices", [])
    live_device = next(
        (
            d for d in devices
            if (d.get("mac") or "").lower() == clean_target
            or str(d.get("id", "")).lower() == clean_target
            or str(d.get("url", "")).lower().endswith(clean_target)
        ),
        None,
    )
    target_id = str((live_device.get("id") if live_device else None) or device_id_or_mac).strip()
    target_mac = str((live_device.get("mac") if live_device else None) or (clean_target if ":" in clean_target else "")).strip().lower()
    label = (
        (live_device.get("custom_name") or live_device.get("nickname") or live_device.get("hostname"))
        if live_device else device_id_or_mac
    )

    try:
        cloud_res = await eero_client.update_device(device_id=target_id, paused=payload.paused)
        if isinstance(cloud_res, dict) and cloud_res.get("pause_confirmed") is False:
            # eero non ha confermato: nessun timer e nessuna pausa finta in cache.
            raise HTTPException(
                status_code=502,
                detail=tr("eero.device_pause_failed", error=cloud_res.get("last_error") or "-"),
            )
        timer = None
        if payload.paused:
            preset_norm = (payload.preset or "").strip().lower()
            if preset_norm and preset_norm != "none":
                timer = await timed_action_service.set_device_pause_timer(
                    device_id=target_id,
                    mac=target_mac,
                    label=str(label or target_id),
                    preset=preset_norm,
                )
            elif payload.duration_minutes is not None:
                timer = await timed_action_service.set_device_pause_timer(
                    device_id=target_id,
                    mac=target_mac,
                    label=str(label or target_id),
                    duration_minutes=payload.duration_minutes,
                )
            else:
                await timed_action_service.cancel_device_pause_timer(target_mac or target_id)
        else:
            await timed_action_service.cancel_device_pause_timer(target_mac or target_id)

        # Patch in-place della cache così la UI si aggiorna istantaneamente
        for d in background_poller.cached_devices:
            d_mac = str(d.get("mac") or d.get("mac_address") or "").strip().lower()
            d_id = str(d.get("id") or "").strip().lower()
            if (target_mac and d_mac == target_mac) or d_id == target_id.lower():
                d["paused"] = bool(payload.paused)
                d["is_paused"] = bool(payload.paused)
                d["pause_timer"] = timer

        return {
            "status": "success",
            "device_id": target_id,
            "mac": target_mac,
            "paused": bool(payload.paused),
            "timer": timer,
        }
    except HTTPException:
        raise
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.device_update_failed", exc_info=True, device=target_id, error=e)
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{device_id_or_mac:path}", dependencies=[Depends(require_permission("view_devices"))])
async def get_device_detail(device_id_or_mac: str):
    """Restituisce la scheda completa del dispositivo: stato live e metadati locali (catch-all)."""
    clean_target = device_id_or_mac.strip().lower()
    cached = background_poller.get_cached_state()
    devices = cached.get("devices", [])
    
    live_device = next(
        (d for d in devices if (d.get("mac") or "").lower() == clean_target or str(d.get("id", "")).lower() == clean_target or str(d.get("url", "")).lower().endswith(clean_target) or str(d.get("ip", "")).lower() == clean_target),
        None
    )
    
    target_mac = (live_device.get("mac") if live_device else (clean_target if ":" in clean_target else None)) or clean_target
    metadata = await db_service.get_device_metadata(target_mac.lower())

    return {
        "status": "success",
        "device": live_device,
        "metadata": metadata,
    }

