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


class AssignDevicesRequest(BaseModel):
    device_ids: List[str] = Field(..., description="Lista di ID o MAC da assegnare a questo profilo")


class AssignSingleDeviceRequest(BaseModel):
    profile_id: Optional[str] = Field(None, description="ID del profilo a cui assegnare il dispositivo (null per disassociare)")


@router.get("", dependencies=[Depends(require_permission("view_rules"))])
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

    return {
        "status": "success",
        "count": len(profiles),
        "profiles": profiles
    }


@router.post("", dependencies=[Depends(require_permission("action_manage_rules"))])
async def create_profile(req: CreateProfileRequest):
    """Crea un nuovo profilo utente su eero Cloud."""
    try:
        res = await eero_client.create_profile(name=req.name, device_ids=req.device_ids)
        # Forza un polling rapido in background
        cached_p = await eero_client.get_profiles()
        background_poller.update_cached_profiles(cached_p)
        return {
            "status": "success",
            "message": tr("profiles.created", name=req.name),
            "profile": res.get("profile")
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.profile_create_failed", exc_info=True, error=e)
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{profile_id}", dependencies=[Depends(require_permission("action_manage_rules"))])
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
        background_poller.invalidate_cache()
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
    """Mette in pausa o riattiva l'accesso internet per tutti i dispositivi del profilo (Issue #152)."""
    try:
        res = await eero_client.set_profile_paused(profile_id=profile_id, paused=req.paused)
        cached_p = await eero_client.get_profiles()
        background_poller.update_cached_profiles(cached_p)
        background_poller.invalidate_cache()
        return {
            "status": "success",
            "profile_id": profile_id,
            "paused": req.paused,
            "profile": res.get("profile"),
        }
    except Exception as e:
        log_event(logger, logging.ERROR, "log_eero.profile_update_failed", exc_info=True, profile_id=profile_id, error=e)
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{profile_id}", dependencies=[Depends(require_permission("action_manage_rules"))])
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


@router.post("/{profile_id}/assign", dependencies=[Depends(require_permission("action_edit_devices"))])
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
