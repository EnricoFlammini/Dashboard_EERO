import logging
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from app.i18n import log_event, tr
from app.routers.dependencies import require_permission
from app.services.eero_client import eero_client
from app.services.poller import background_poller

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/profiles", tags=["Profile & User Management"])


class CreateProfileRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=60, description="Nome del profilo o utente (es. Marco, Ufficio)")
    device_ids: Optional[List[str]] = Field(default=[], description="Lista di ID o MAC dei dispositivi da associare inizialmente")


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=60, description="Nuovo nome del profilo")
    device_ids: Optional[List[str]] = Field(None, description="Nuova lista completa di dispositivi associati")
    paused: Optional[bool] = Field(None, description="Stato pausa internet del profilo")


class PauseProfileRequest(BaseModel):
    paused: bool = Field(..., description="True per mettere in pausa internet sul profilo, False per riattivare")
    preset: Optional[str] = Field(None, description="Preset opzionale: 30m, 1h, 2h, 4h, 8h, until_7am o none")
    duration_minutes: Optional[int] = Field(None, ge=1, le=10080, description="Durata opzionale in minuti (1-10080)")


class AssignDevicesRequest(BaseModel):
    device_ids: List[str] = Field(..., description="Lista di ID o MAC da assegnare a questo profilo")


class AssignSingleDeviceRequest(BaseModel):
    profile_id: Optional[str] = Field(None, description="ID del profilo a cui assegnare il dispositivo (null per disassociare)")


@router.get("", dependencies=[Depends(require_permission("view_profiles"))])
async def list_profiles():
    """Restituisce l'elenco dei profili utente configurati e i relativi dispositivi."""
    cached = background_poller.get_cached_state()
    profiles = cached.get("profiles", [])
    
    # Se la cache è vuota ma il client è configurato, recupera direttamente
    if not profiles and eero_client.is_authenticated:
        try:
            profiles = await eero_client.get_profiles()
        except Exception as e:
            log_event(logger, logging.WARNING, "log_eero.profiles_direct_fetch_failed", error=str(e))
            profiles = []

    # Arricchimento pause temporizzate persistenti (v1.8.2 Build 2)
    try:
        from app.services.timers import timed_action_service
        prof_timers = (await timed_action_service.list_active_timers()).get("profiles") or {}
    except Exception:
        prof_timers = {}

    enriched_profiles = []
    for p in profiles:
        pid = str(p.get("id") or "")
        timer = prof_timers.get(pid)
        if timer or "pause_timer" in p:
            item = dict(p)
            item["pause_timer"] = timer
            enriched_profiles.append(item)
        else:
            enriched_profiles.append(p)

    return {
        "status": "success",
        "count": len(enriched_profiles),
        "profiles": enriched_profiles
    }


@router.post("", dependencies=[Depends(require_permission("action_manage_profiles"))])
async def create_profile(req: CreateProfileRequest):
    """Crea un nuovo profilo utente su eero Cloud."""
    try:
        res = await eero_client.create_profile(name=req.name, device_ids=req.device_ids)
        # Forza un polling rapido in background
        cached_p = await eero_client.get_profiles()
        background_poller.update_cached_profiles(cached_p)
        failed = res.get("failed_device_ids") or []
        if failed:
            return {
                "status": "warning",
                "message": tr("profiles.created_partial", name=req.name, count=len(failed)),
                "profile": res.get("profile"),
                "failed_device_ids": failed,
            }
        return {
            "status": "success",
            "message": tr("profiles.created", name=req.name),
            "profile": res.get("profile")
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.profile_create_failed", exc_info=True, error=e)
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{profile_id}", dependencies=[Depends(require_permission("action_manage_profiles"))])
async def update_profile(profile_id: str, req: UpdateProfileRequest):
    """Aggiorna il nome o i dispositivi di un profilo."""
    try:
        res = await eero_client.update_profile(
            profile_id=profile_id,
            name=req.name,
            device_ids=req.device_ids,
            paused=req.paused
        )
        cached_p = await eero_client.get_profiles()
        background_poller.update_cached_profiles(cached_p)
        return {
            "status": "success",
            "message": tr("profiles.updated"),
            "profile": res.get("profile")
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.profile_update_failed", exc_info=True, profile_id=profile_id, error=e)
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{profile_id}/pause", dependencies=[Depends(require_permission("action_pause_devices"))])
async def pause_profile(profile_id: str, req: PauseProfileRequest):
    """Mette in pausa o riattiva l'accesso internet per tutti i dispositivi del profilo, con timer opzionale."""
    from app.services.timers import timed_action_service
    try:
        res = await eero_client.set_profile_paused(profile_id=profile_id, paused=req.paused)
        profile_obj = res.get("profile") if isinstance(res, dict) else None
        label = (profile_obj.get("name") if isinstance(profile_obj, dict) else None) or profile_id
        timer = None
        if req.paused:
            preset_norm = (req.preset or "").strip().lower()
            if preset_norm and preset_norm != "none":
                timer = await timed_action_service.set_profile_pause_timer(
                    profile_id=profile_id,
                    label=str(label),
                    preset=preset_norm,
                )
            elif req.duration_minutes is not None:
                timer = await timed_action_service.set_profile_pause_timer(
                    profile_id=profile_id,
                    label=str(label),
                    duration_minutes=req.duration_minutes,
                )
            else:
                await timed_action_service.cancel_profile_pause_timer(profile_id)
        else:
            await timed_action_service.cancel_profile_pause_timer(profile_id)

        cached_p = await eero_client.get_profiles()
        background_poller.update_cached_profiles(cached_p)
        return {
            "status": "success",
            "profile_id": profile_id,
            "paused": req.paused,
            "timer": timer,
            "profile": profile_obj,
        }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.profile_update_failed", exc_info=True, profile_id=profile_id, error=e)
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{profile_id}", dependencies=[Depends(require_permission("action_manage_profiles"))])
async def delete_profile(profile_id: str):
    """Elimina un profilo utente da eero Cloud."""
    try:
        res = await eero_client.delete_profile(profile_id=profile_id)
        cached_p = await eero_client.get_profiles()
        background_poller.update_cached_profiles(cached_p)
        return {
            "status": "success",
            "message": tr("profiles.deleted"),
            "result": res
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.profile_delete_failed", exc_info=True, profile_id=profile_id, error=e)
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{profile_id}/assign", dependencies=[Depends(require_permission("action_manage_profiles"))])
async def assign_devices_to_profile(profile_id: str, req: AssignDevicesRequest):
    """Assegna una lista di dispositivi al profilo specificato."""
    try:
        for dev_id in req.device_ids:
            await eero_client.assign_device_to_profile(device_id_or_mac=dev_id, profile_id=profile_id)
        
        cached_p = await eero_client.get_profiles()
        background_poller.update_cached_profiles(cached_p)
        return {
            "status": "success",
            "message": tr("profiles.devices_assigned", count=len(req.device_ids)),
            "profile_id": profile_id
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.profile_devices_assign_failed", exc_info=True, profile_id=profile_id, error=e)
        raise HTTPException(status_code=400, detail=str(e))
