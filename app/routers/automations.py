import json
import logging
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

from app.config import settings
from app.i18n import log_event, tr
from app.routers.dependencies import require_permission

from app.services.adguard import adguard_service
from app.services.db import db_service
from app.services.dns_manager import dns_manager, parse_insecure_tls
from app.services.eero_client import eero_client
from app.services.notifications import notification_service
from app.services.mqtt_client import mqtt_service
from app.services.poller import background_poller

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/automations", tags=["Automations & Controls"])


class FocusModeRequest(BaseModel):
    active: bool = Field(..., description="Attiva (True) o Disattiva (False) la Gaming/Focus Low-Latency Mode")


class NightModeSettingsRequest(BaseModel):
    enabled: bool
    start_time: str = Field("23:00", description="Orario di inizio (HH:MM)")
    end_time: str = Field("07:00", description="Orario di fine (HH:MM)")


class NotificationSettingsRequest(BaseModel):
    telegram_enabled: bool
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    webhook_enabled: bool
    webhook_url: Optional[str] = None
    discord_enabled: Optional[bool] = False
    discord_webhook_url: Optional[str] = None
    pushover_enabled: Optional[bool] = False
    pushover_user_key: Optional[str] = None
    pushover_api_token: Optional[str] = None
    ntfy_enabled: Optional[bool] = False
    ntfy_url: Optional[str] = None
    ntfy_topic: Optional[str] = None
    ntfy_token: Optional[str] = None
    apprise_enabled: Optional[bool] = False
    apprise_urls: Optional[str] = None
    quiet_hours_enabled: Optional[bool] = None
    quiet_hours_start: Optional[str] = None
    quiet_hours_end: Optional[str] = None
    quiet_hours_allow_wan_down: Optional[bool] = None
    suppress_alerts_during_eero_update: Optional[bool] = None
    language: Optional[str] = None


class MQTTConfigRequest(BaseModel):
    enabled: Optional[bool] = None
    broker_host: Optional[str] = None
    broker_port: Optional[int] = None
    username: Optional[str] = None
    password: Optional[str] = None
    base_topic: Optional[str] = None
    ha_discovery_prefix: Optional[str] = None
    discovery_prefix: Optional[str] = None
    discovery_enabled: Optional[bool] = None
    publish_interval: Optional[int] = None
    live_interval: Optional[int] = None


class DigestSettingsRequest(BaseModel):
    enabled: bool
    hour: Optional[int] = Field(None, ge=0, le=23, description="Ora programmata invio daily digest (0-23)")


class DigestGenerateRequest(BaseModel):
    language: Optional[str] = None


class NotificationTestRequest(BaseModel):
    language: Optional[str] = None


class DNSInstanceModel(BaseModel):
    id: Optional[str] = None
    name: Optional[str] = "DNS Server"
    engine: Optional[str] = "adguard"  # "adguard" | "pihole" | "technitium" | "nextdns" (username = ID profilo, token = API Key)
    url: str
    username: Optional[str] = ""
    password: Optional[str] = None
    token: Optional[str] = None
    zone: Optional[str] = "lan"
    enabled: Optional[bool] = True
    has_password: Optional[bool] = False
    last_sync_time: Optional[str] = ""
    last_sync_status: Optional[str] = ""
    last_sync_count: Optional[int] = 0
    prune_stale_ips: Optional[bool] = Field(True, description="Pota automaticamente indirizzi SLAAC obsoleti e lease scaduti (Issue #31)")
    drop_ipv6: Optional[bool] = Field(False, description="Esclude completamente tutti gli indirizzi IPv6 dalla sincronizzazione DNS")
    insecure_tls: Optional[bool] = Field(None, description="Disattiva la verifica del certificato HTTPS (solo server fidati con certificato autofirmato). Assente: valore già salvato, altrimenti verifica attiva")

    @field_validator("insecure_tls", mode="before")
    @classmethod
    def _strict_insecure_tls(cls, value: Any) -> Optional[bool]:
        # Stessa interpretazione rigorosa del database ("t", "y", 1.0 non disattivano la verifica)
        return None if value is None else parse_insecure_tls(value)


class DNSSettingsRequest(BaseModel):
    enabled: bool = Field(False, description="Abilita la sincronizzazione automatica periodica Multi-DNS")
    instances: List[DNSInstanceModel] = Field(default_factory=list, description="Elenco istanze DNS multiple (AdGuard, Pi-hole, Technitium, NextDNS)")
    prune_stale_ips: Optional[bool] = Field(True, description="Default potatura indirizzi obsoleti")
    drop_ipv6: Optional[bool] = Field(False, description="Default esclusione IPv6")


class DNSTestRequest(BaseModel):
    instance_id: Optional[str] = None
    instance: Optional[DNSInstanceModel] = None


class DNSSyncRequest(BaseModel):
    instance_id: Optional[str] = None
    prune_stale_ips: Optional[bool] = None
    drop_ipv6: Optional[bool] = None


# Modelli retrocompatibili per chiamate preesistenti AdGuard
class AdGuardInstanceModel(BaseModel):
    id: Optional[str] = None
    name: Optional[str] = "DNS Server"
    url: str
    username: Optional[str] = ""
    password: Optional[str] = None
    enabled: Optional[bool] = True


class AdGuardSettingsRequest(BaseModel):
    enabled: bool = Field(False, description="Abilita la sincronizzazione automatica periodica")
    url: Optional[str] = Field(None, description="URL per compatibilità istanza singola (es. http://192.168.4.2:80)")
    username: Optional[str] = None
    password: Optional[str] = None
    instances: Optional[List[AdGuardInstanceModel]] = Field(None, description="Elenco istanze AdGuard multiple")


class AdGuardTestRequest(BaseModel):
    url: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    instances: Optional[List[AdGuardInstanceModel]] = None


class AdGuardSyncRequest(BaseModel):
    url: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    instances: Optional[List[AdGuardInstanceModel]] = None


@router.get("/focus-mode", dependencies=[Depends(require_permission("view_rules"))])
async def get_focus_mode_status():
    """Restituisce lo stato corrente della modalità Gaming / Focus Mode."""
    active_str = await db_service.get_setting("focus_mode_active", "false")
    paused_macs_json = await db_service.get_setting("focus_mode_paused_macs", "[]")
    
    try:
        paused_macs = json.loads(paused_macs_json)
    except Exception:
        paused_macs = []

    # Recupera tutti i dispositivi configurati per la prioritizzazione
    all_metadata = await db_service.get_all_device_metadata()
    target_devices = [m for m in all_metadata.values() if m.get("is_low_latency_target")]

    return {
        "status": "success",
        "active": active_str.lower() == "true",
        "target_devices_count": len(target_devices),
        "paused_macs": paused_macs,
    }


@router.post("/focus-mode", dependencies=[Depends(require_permission("action_pause_devices"))])
async def toggle_focus_mode(payload: FocusModeRequest):
    """
    Attiva o disattiva con 1 clic la Gaming / Focus Mode.
    Quando attiva, mette in pausa automaticamente gli apparati secondari / IoT
    selezionati per azzerare la latenza e riservare la banda alle console e PC gaming.
    """
    cached = background_poller.get_cached_state()
    devices = cached.get("devices", [])
    all_metadata = await db_service.get_all_device_metadata()
    
    # Identifica apparati da mettere in pausa (quelli contrassegnati come target a bassa priorità o categoria IoT/Streaming)
    targets_to_pause = []
    for d in devices:
        mac = (d.get("mac") or d.get("mac_address") or "").upper()
        meta = all_metadata.get(mac, {})
        # Se esplicitamente marcato per la pausa o IoT non prioritario
        if meta.get("is_low_latency_target") or meta.get("category") in ("Smart Home", "Intrattenimento"):
            targets_to_pause.append(d)

    if payload.active:
        paused_list = []
        for dev in targets_to_pause:
            dev_id = dev.get("id") or dev.get("mac")
            try:
                await eero_client.update_device(device_id=str(dev_id), paused=True)
                paused_list.append(dev.get("mac"))
            except Exception as ex:
                log_event(logger, logging.WARNING, "log_ops.focus_pause_failed", device=dev_id, error=str(ex))

        await db_service.set_setting("focus_mode_active", "true")
        await db_service.set_setting("focus_mode_paused_macs", json.dumps(paused_list))
        
        await db_service.save_alert(
            alert_type="focus_mode",
            title=tr("automations.focus_alert_on_title"),
            message=tr("automations.focus_alert_on_message", count=len(paused_list))
        )

        return {
            "status": "success",
            "active": True,
            "message": tr("automations.focus_on", count=len(paused_list)),
            "paused_macs": paused_list,
        }
    else:
        # Ripristina i dispositivi precedentemente messi in pausa
        paused_macs_json = await db_service.get_setting("focus_mode_paused_macs", "[]")
        try:
            paused_macs = json.loads(paused_macs_json)
        except Exception:
            paused_macs = []

        unpaused_count = 0
        for dev in devices:
            if dev.get("mac") in paused_macs:
                dev_id = dev.get("id") or dev.get("mac")
                try:
                    await eero_client.update_device(device_id=str(dev_id), paused=False)
                    unpaused_count += 1
                except Exception as ex:
                    log_event(logger, logging.WARNING, "log_ops.focus_unpause_failed", device=dev_id, error=str(ex))

        await db_service.set_setting("focus_mode_active", "false")
        await db_service.set_setting("focus_mode_paused_macs", "[]")

        await db_service.save_alert(
            alert_type="focus_mode",
            title=tr("automations.focus_alert_off_title"),
            message=tr("automations.focus_alert_off_message")
        )

        return {
            "status": "success",
            "active": False,
            "message": tr("automations.focus_off"),
            "unpaused_count": unpaused_count,
        }


@router.get("/night-mode", dependencies=[Depends(require_permission("view_rules"))])
async def get_night_mode_settings():
    """Restituisce le impostazioni della Modalità Notte automatica per i LED."""
    enabled = (await db_service.get_setting("night_mode_enabled", "false")).lower() == "true"
    start_time = await db_service.get_setting("night_mode_start", "23:00")
    end_time = await db_service.get_setting("night_mode_end", "07:00")

    return {
        "status": "success",
        "enabled": enabled,
        "start_time": start_time,
        "end_time": end_time,
    }


@router.post("/night-mode", dependencies=[Depends(require_permission("action_pause_devices"))])
async def update_night_mode_settings(payload: NightModeSettingsRequest):
    """Aggiorna gli orari dello scheduler per spegnere i LED durante la notte."""
    await db_service.set_setting("night_mode_enabled", "true" if payload.enabled else "false")
    await db_service.set_setting("night_mode_start", payload.start_time)
    await db_service.set_setting("night_mode_end", payload.end_time)

    return {
        "status": "success",
        "message": tr("automations.night_mode_saved"),
        "settings": payload.model_dump()
    }


_NOTIFICATION_SECRET_FIELDS = (
    "telegram_bot_token",
    "webhook_url",
    "discord_webhook_url",
    "pushover_user_key",
    "pushover_api_token",
    "ntfy_token",
    "apprise_urls",
)
_MASKED_SECRET_PLACEHOLDER = "••••••••"


@router.get("/notifications", dependencies=[Depends(require_permission("view_rules"))])
async def get_notification_settings():
    """Restituisce la configurazione dei canali di allarme (Telegram & Webhook) con segreti mascherati."""
    settings_dict = dict(await notification_service.get_settings())
    for field in _NOTIFICATION_SECRET_FIELDS:
        val = settings_dict.get(field) or ""
        settings_dict[f"has_{field}"] = bool(val)
        if val:
            settings_dict[field] = _MASKED_SECRET_PLACEHOLDER
    return {
        "status": "success",
        **settings_dict
    }


@router.post("/notifications", dependencies=[Depends(require_permission("action_manage_rules"))])
async def update_notification_settings(payload: NotificationSettingsRequest):
    """Salva le credenziali e i toggle per tutti i canali di notifica, preservando i segreti mascherati."""
    existing = await notification_service.get_settings()

    def _keep_or_set(new_val: Optional[str], field: str) -> str:
        if new_val == _MASKED_SECRET_PLACEHOLDER:
            return existing.get(field) or ""
        return new_val or ""

    await notification_service.save_settings(
        telegram_enabled=payload.telegram_enabled,
        telegram_bot_token=_keep_or_set(payload.telegram_bot_token, "telegram_bot_token"),
        telegram_chat_id=payload.telegram_chat_id,
        webhook_enabled=payload.webhook_enabled,
        webhook_url=_keep_or_set(payload.webhook_url, "webhook_url"),
        discord_enabled=bool(payload.discord_enabled),
        discord_webhook_url=_keep_or_set(payload.discord_webhook_url, "discord_webhook_url"),
        pushover_enabled=bool(payload.pushover_enabled),
        pushover_user_key=_keep_or_set(payload.pushover_user_key, "pushover_user_key"),
        pushover_api_token=_keep_or_set(payload.pushover_api_token, "pushover_api_token"),
        ntfy_enabled=bool(payload.ntfy_enabled),
        ntfy_url=payload.ntfy_url,
        ntfy_topic=payload.ntfy_topic,
        ntfy_token=_keep_or_set(payload.ntfy_token, "ntfy_token"),
        apprise_enabled=bool(payload.apprise_enabled),
        apprise_urls=_keep_or_set(payload.apprise_urls, "apprise_urls"),
        quiet_hours_enabled=payload.quiet_hours_enabled,
        quiet_hours_start=payload.quiet_hours_start,
        quiet_hours_end=payload.quiet_hours_end,
        quiet_hours_allow_wan_down=payload.quiet_hours_allow_wan_down,
        suppress_alerts_during_eero_update=payload.suppress_alerts_during_eero_update,
        language=payload.language
    )
    return {"status": "success", "message": tr("automations.notifications_saved")}


@router.post("/notifications/test", dependencies=[Depends(require_permission("action_manage_rules"))])
async def test_notification_channels(payload: Optional[NotificationTestRequest] = None):
    """Invia un messaggio di prova per verificare che Telegram, Webhook, Discord, Pushover, Ntfy e Apprise funzionino."""
    lang = payload.language if payload else None
    active_lang = await notification_service.get_language(lang)
    msg = tr("automations.test_notification_body", lang=active_lang)
    wh_msg = tr("automations.test_notification_webhook", lang=active_lang)
    title = tr("automations.test_notification_title", lang=active_lang)

    tg_res = await notification_service.send_telegram_message(msg, ignore_enabled=True)
    wh_res = await notification_service.send_webhook("test_ping", {"test": True, "message": wh_msg}, ignore_enabled=True)
    discord_res = await notification_service.send_discord_message(title=title, description=msg, ignore_enabled=True)
    pushover_res = await notification_service.send_pushover_message(title=title, message=msg, ignore_enabled=True)
    ntfy_res = await notification_service.send_ntfy_message(title=title, message=msg, ignore_enabled=True)
    apprise_res = await notification_service.send_apprise_message(title=title, body_html=msg, ignore_enabled=True)
    
    return {
        "status": "success",
        "telegram_sent": tg_res,
        "webhook_sent": wh_res,
        "discord_sent": discord_res,
        "pushover_sent": pushover_res,
        "ntfy_sent": ntfy_res,
        "apprise_sent": apprise_res,
    }


@router.get("/mqtt/config", dependencies=[Depends(require_permission("view_rules"))])
async def get_mqtt_configuration():
    """Restituisce la configurazione MQTT e lo stato di connessione."""
    cfg = await mqtt_service.get_config()
    return {"status": "success", "config": cfg, **cfg}


@router.post("/mqtt/config")
async def update_mqtt_configuration(
    payload: MQTTConfigRequest,
    _=Depends(require_permission("action_manage_rules"))
):
    """Aggiorna i parametri di configurazione del broker MQTT."""
    data = payload.model_dump(exclude_unset=True)
    await mqtt_service.update_config(data)
    return {"status": "success", "message": tr("automations.mqtt_config_saved"), "config": await mqtt_service.get_config()}


@router.post("/mqtt/test")
async def test_mqtt_publishing(
    payload: Optional[MQTTConfigRequest] = None,
    _=Depends(require_permission("action_manage_rules"))
):
    """Verifica la connessione verso il broker MQTT (con parametri correnti o temporanei forniti)."""
    host = payload.broker_host if payload and payload.broker_host else None
    port = payload.broker_port if payload and payload.broker_port else None
    user = payload.username if payload and payload.username is not None else None
    pw = payload.password if payload and payload.password is not None else None

    result = await mqtt_service.test_connection(host=host, port=port, username=user, password=pw)
    if not result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=result.get("error") or tr("automations.mqtt_connect_failed")
        )
    return {
        "status": "success",
        "message": result.get("message") or tr("automations.mqtt_test_ok"),
        "broker": result.get("broker"),
        "base_topic": result.get("base_topic") or mqtt_service._base_topic,
        "simulated": result.get("simulated", False)
    }


@router.get("/alerts", dependencies=[Depends(require_permission("view_logs"))])
async def get_recent_alerts(limit: int = Query(100, ge=1, le=500)):
    """Restituisce la cronologia degli ultimi 30 giorni di notifiche e allarmi."""
    alerts = await db_service.get_alerts(limit=limit, days=30)
    unread_count = await db_service.get_unread_alerts_count(days=30)
    return {"status": "success", "count": len(alerts), "unread_count": unread_count, "alerts": alerts}


@router.post("/alerts/read", dependencies=[Depends(require_permission("view_logs"))])
async def mark_all_alerts_read():
    """Segna tutti gli allarmi come letti."""
    await db_service.mark_alerts_read()
    return {"status": "success", "message": tr("automations.alerts_marked_read")}


@router.delete("/alerts", dependencies=[Depends(require_permission("action_manage_rules"))])
async def clear_alerts_history():
    """Svuota la cronologia in-app delle notifiche."""
    deleted = await db_service.clear_alerts()
    return {"status": "success", "deleted": deleted}


@router.get("/timers", dependencies=[Depends(require_permission("view_rules"))])
async def get_active_timers():
    """Restituisce tutti i timer persistenti attivi (Guest Wi-Fi, dispositivi e profili)."""
    from app.services.timers import timed_action_service
    data = await timed_action_service.list_active_timers()
    return {"status": "success", **data}


@router.get("/digest", dependencies=[Depends(require_permission("view_logs"))])
async def get_digest_settings():
    """Restituisce le impostazioni del report digest giornaliero."""
    val = await db_service.get_setting("daily_digest_enabled", "true")
    hour = int(await db_service.get_setting("daily_digest_hour", str(getattr(settings, "daily_digest_hour", 21))))
    last_sent = await db_service.get_setting("last_daily_digest_date", "")
    return {
        "status": "success",
        "enabled": val.lower() == "true",
        "hour": hour,
        "last_sent_date": last_sent or None
    }


@router.post("/digest", dependencies=[Depends(require_permission("action_manage_rules"))])
async def update_digest_settings(payload: DigestSettingsRequest):
    """Aggiorna lo stato di abilitazione e l'orario del report digest giornaliero."""
    await db_service.set_setting("daily_digest_enabled", "true" if payload.enabled else "false")
    if payload.hour is not None:
        await db_service.set_setting("daily_digest_hour", str(payload.hour))
    hour = int(await db_service.get_setting("daily_digest_hour", str(getattr(settings, "daily_digest_hour", 21))))
    return {
        "status": "success",
        "message": tr("automations.digest_saved"),
        "enabled": payload.enabled,
        "hour": hour
    }


@router.post("/digest/generate", dependencies=[Depends(require_permission("action_manage_rules"))])
async def generate_immediate_digest(payload: Optional[DigestGenerateRequest] = None):
    """Genera e invia immediatamente il report di riepilogo della rete."""
    try:
        lang = payload.language if payload else None
        data = await background_poller._send_daily_digest(lang=lang)
        return {"status": "success", "message": tr("automations.digest_sent"), "data": data}
    except Exception as e:
        log_event(logger, logging.ERROR, "log_ops.digest_generate_failed", error=str(e))
        raise HTTPException(status_code=500, detail=tr("automations.digest_send_error", error=str(e)))


# =========================================================================
# MULTI-ENGINE DNS SYNCHRONIZER (AdGuard, Pi-hole, Technitium)
# =========================================================================

@router.get("/dns", dependencies=[Depends(require_permission("view_dns_sync"))])
async def get_multi_dns_settings():
    """Restituisce lo stato globale e l'elenco delle istanze DNS configurate."""
    settings = await dns_manager.get_settings()
    return {
        "status": "success",
        **settings
    }


@router.post("/dns", dependencies=[Depends(require_permission("action_sync_dns"))])
async def update_multi_dns_settings(payload: DNSSettingsRequest):
    """Salva la configurazione globale e l'elenco delle istanze DNS."""
    inst_dicts = [i.dict() for i in payload.instances]
    await dns_manager.save_settings(enabled=payload.enabled, instances=inst_dicts)
    return {
        "status": "success",
        "message": tr("automations.dns_saved"),
        "instances": inst_dicts
    }


@router.post("/dns/test", dependencies=[Depends(require_permission("action_sync_dns"))])
async def test_dns_instance(payload: Optional[DNSTestRequest] = None):
    """Testa la connettività di una specifica istanza DNS o di tutte le istanze contemporaneamente."""
    if payload and payload.instance:
        res = await dns_manager.test_instance(payload.instance.dict())
    elif payload and payload.instance_id:
        settings = await dns_manager.get_settings()
        target = next((i for i in settings.get("instances", []) if i.get("id") == payload.instance_id), None)
        if not target:
            raise HTTPException(status_code=404, detail=tr("automations.dns_instance_not_found"))
        res = await dns_manager.test_instance(target)
    else:
        res = await dns_manager.test_all_instances()
    return {"status": "success" if res.get("success") else "error", **res}


@router.post("/dns/sync", dependencies=[Depends(require_permission("action_sync_dns"))])
async def sync_dns_devices(payload: Optional[DNSSyncRequest] = None):
    """Sincronizza l'elenco dei dispositivi verso tutte le istanze DNS abilitate (o una specifica)."""
    cached = background_poller.get_cached_state()
    devices = cached.get("devices", [])
    if not devices:
        raise HTTPException(status_code=400, detail=tr("automations.no_cached_devices"))

    inst_id = payload.instance_id if payload else None
    res = await dns_manager.sync_devices(devices, instance_id=inst_id)
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("message") or tr("automations.sync_failed"))

    return {
        "status": "success",
        **res
    }


# =========================================================================
# ADGUARD HOME DNS INTEGRATION (Retrocompatibilità)
# =========================================================================

@router.get("/adguard", dependencies=[Depends(require_permission("view_dns_sync"))])
async def get_adguard_settings():
    """Restituisce la configurazione corrente dell'integrazione AdGuard Home."""
    settings = await adguard_service.get_settings()
    return {
        "status": "success",
        **settings
    }


@router.post("/adguard", dependencies=[Depends(require_permission("action_sync_dns"))])
async def update_adguard_settings(payload: AdGuardSettingsRequest):
    """Salva le impostazioni di connessione verso AdGuard Home (singola o multiple istanze)."""
    insts = [i.dict() for i in payload.instances] if payload.instances is not None else None
    await adguard_service.save_settings(
        enabled=payload.enabled,
        instances=insts,
        url=payload.url,
        username=payload.username,
        password=payload.password
    )
    return {"status": "success", "message": tr("automations.adguard_saved")}


@router.post("/adguard/test", dependencies=[Depends(require_permission("action_sync_dns"))])
async def test_adguard_connection(payload: Optional[AdGuardTestRequest] = None):
    """Verifica la connessione e l'autenticazione con l'istanza o le istanze AdGuard Home."""
    url = payload.url if payload else None
    username = payload.username if payload else None
    password = payload.password if payload else None
    instances = [i.dict() for i in payload.instances] if payload and payload.instances is not None else None
    res = await adguard_service.test_connection(url=url, username=username, password=password, instances=instances)
    return res


@router.post("/adguard/sync", dependencies=[Depends(require_permission("action_sync_dns"))])
async def sync_adguard_devices(payload: Optional[AdGuardSyncRequest] = None):
    """Forza la sincronizzazione immediata di tutti i dispositivi correnti verso AdGuard Home."""
    cached = background_poller.get_cached_state()
    devices = cached.get("devices", [])
    if not devices:
        raise HTTPException(status_code=400, detail=tr("automations.no_cached_devices"))
    
    url = payload.url if payload else None
    username = payload.username if payload else None
    password = payload.password if payload else None
    instances = [i.dict() for i in payload.instances] if payload and payload.instances is not None else None
    
    res = await adguard_service.sync_devices(devices, url=url, username=username, password=password, instances=instances)
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("message") or tr("automations.sync_failed"))
        
    return {
        "status": "success",
        **res
    }


# =========================================================================
# ROUTINE DI MANUTENZIONE NOTTURNA AUTOMATICA MESH & SQLITE (v1.6.0 Modulo 1)
# =========================================================================

class NightlyMaintenanceSettingsRequest(BaseModel):
    enabled: bool = Field(False, description="Abilita il ciclo di manutenzione notturna automatica")
    time: str = Field("04:00", description="Orario di esecuzione giornaliero (HH:MM)")
    auto_reboot: bool = Field(False, description="Abilita riavvio preventivo controllato se la stabilità mesh degrada sotto soglia")
    reboot_threshold_score: int = Field(50, ge=10, le=90, description="Soglia Health Score per scatenare il riavvio (default: 50)")
    vacuum: bool = Field(False, description="Esegui compattazione profonda VACUUM oltre a PRAGMA optimize")


@router.get("/nightly-maintenance", dependencies=[Depends(require_permission("view_rules"))])
async def get_nightly_maintenance_settings():
    """Recupera le impostazioni correnti di manutenzione notturna e ultimo timestamp di esecuzione."""
    from app.services.scheduler import maintenance_engine
    cfg = await maintenance_engine.get_settings()
    return {"status": "success", "settings": cfg}


@router.post("/nightly-maintenance", dependencies=[Depends(require_permission("action_manage_rules"))])
async def update_nightly_maintenance_settings(payload: NightlyMaintenanceSettingsRequest):
    """Aggiorna le impostazioni del ciclo di manutenzione notturna."""
    from app.services.scheduler import maintenance_engine
    await maintenance_engine.save_settings(
        enabled=payload.enabled,
        time=payload.time,
        auto_reboot=payload.auto_reboot,
        reboot_threshold_score=payload.reboot_threshold_score,
        vacuum=payload.vacuum
    )
    return {"status": "success", "message": tr("automations.nightly_maintenance_saved")}


@router.post("/nightly-maintenance/run", dependencies=[Depends(require_permission("action_reboot_nodes"))])
async def run_nightly_maintenance_now():
    """Avvia manualmente ed immediatamente il ciclo di manutenzione e compattazione database."""
    from app.services.scheduler import maintenance_engine
    res = await maintenance_engine.run_maintenance_now(force=True)
    return res

