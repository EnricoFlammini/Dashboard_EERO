import asyncio
import logging
import re
from datetime import datetime, time as dt_time, timezone
import os
import zoneinfo
from typing import Any, Dict, List, Optional
import httpx
from app import i18n
from app.i18n import log_event, tr
from app.config import settings
from app.services.db import db_service

logger = logging.getLogger(__name__)


def _json_safe(obj: Any) -> Any:
    """Converte ricorsivamente qualsiasi oggetto in tipi JSON serializzabili (stringhe, numeri, liste, dict)."""
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    if hasattr(obj, "isoformat") and callable(obj.isoformat):
        return obj.isoformat()
    if isinstance(obj, (list, tuple, set)):
        return [_json_safe(item) for item in obj]
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    return str(obj)


_apprise_module: Any = None
_apprise_unavailable = False


def _load_apprise() -> Any:
    """Imports Apprise once and caches it. Returns None if the package is not installed.

    The first import loads ~180 plugins and takes several seconds, so it is warmed up in a background
    thread at startup (and when the channel is enabled) instead of delaying the first alert.
    """
    global _apprise_module, _apprise_unavailable
    if _apprise_module is not None or _apprise_unavailable:
        return _apprise_module
    try:
        import apprise  # optional dependency: a missing package must never break the app
    except ImportError:
        _apprise_unavailable = True
        log_event(logger, logging.WARNING, "log_ops.apprise_not_installed")
        return None
    _apprise_module = apprise
    return apprise


def _prepare_apprise_body(title: str, body_html: str) -> str:
    """Adapts a shared Telegram-style HTML alert body for Apprise.

    The templates open with the title on its own line ("<b>{title}</b>" or "🔔 <b>...</b>"); Apprise already
    renders the title as a heading, so that line is dropped to avoid showing it twice. Raw "\\n" is plain
    whitespace in HTML (the converter would collapse every line into one paragraph), so line breaks become <br>.
    """
    body = body_html.strip()
    first_line, _, rest = body.partition("\n")
    if re.sub(r"<[^>]+>", "", first_line).strip() == title.strip():
        body = rest.lstrip("\n")
    return body.replace("\n", "<br>")


class NotificationService:
    """Dispatches event alerts and reports via Telegram Bot, custom Webhook, Discord, Pushover, Ntfy and Apprise."""

    def __init__(self):
        self._apprise_warm_up_task: Optional[asyncio.Task] = None
        self._demo_settings: Dict[str, Any] = {
            "telegram_enabled": True,
            "telegram_bot_token": "123456789:AAFakeDemoTelegramBotToken_Example",
            "telegram_chat_id": "-1001234567890",
            "webhook_enabled": True,
            "webhook_url": "https://demo-webhook.lan/events",
            "discord_enabled": True,
            "discord_webhook_url": "https://discord.com/api/webhooks/demo/fake",
            "pushover_enabled": True,
            "pushover_user_key": "uFakeDemoPushoverUserKey",
            "pushover_api_token": "aFakeDemoPushoverToken",
            "ntfy_enabled": True,
            "ntfy_url": "https://ntfy.sh",
            "ntfy_topic": "eero-demo-mesh-alerts",
            "ntfy_token": "",
            "apprise_enabled": True,
            "apprise_urls": "workflows://demo-tenant.environment.api.powerplatform.com:443/demoWorkflowId/demoSignature",
            "quiet_hours_enabled": False,
            "quiet_hours_start": "23:00",
            "quiet_hours_end": "07:00",
            "quiet_hours_allow_wan_down": True,
            "suppress_alerts_during_eero_update": True,
            "system_language": settings.dashboard_lang,
        }

    async def get_language(self, override_lang: Optional[str] = None) -> str:
        """Determines the active notification language (one of i18n.SUPPORTED_LANGUAGES)."""
        if override_lang and override_lang.lower() in i18n.SUPPORTED_LANGUAGES:
            return override_lang.lower()
        from app.services.eero_client import eero_client
        if eero_client.is_demo_mode and "system_language" in self._demo_settings:
            demo_lang = self._demo_settings.get("system_language")
            if demo_lang and demo_lang.lower() in i18n.SUPPORTED_LANGUAGES:
                i18n.set_system_language(demo_lang)
                return demo_lang.lower()
        lang = await db_service.get_setting("system_language", settings.dashboard_lang)
        resolved = lang.lower() if lang and lang.lower() in i18n.SUPPORTED_LANGUAGES else i18n.DEFAULT_LANGUAGE
        i18n.set_system_language(resolved)
        return resolved

    async def set_language(self, lang: str):
        """Sets the active system language."""
        lang = lang.lower().strip()
        if lang in i18n.SUPPORTED_LANGUAGES:
            self._demo_settings["system_language"] = lang
            await db_service.set_setting("system_language", lang)
            i18n.set_system_language(lang)

    async def get_settings(self) -> Dict[str, Any]:
        """Recupera le impostazioni correnti di notifica salvate nel database o fittizie in ambiente demo."""
        from app.services.eero_client import eero_client
        if eero_client.is_demo_mode:
            return dict(self._demo_settings)

        all_s = await db_service.get_all_settings()
        wh_url = all_s.get("webhook_url", settings.webhook_url)
        tg_tok = all_s.get("telegram_bot_token", settings.telegram_bot_token)
        dc_url = all_s.get("discord_webhook_url", settings.discord_webhook_url)
        po_key = all_s.get("pushover_user_key", settings.pushover_user_key)
        ntfy_top = all_s.get("ntfy_topic", settings.ntfy_topic)
        ap_urls = all_s.get("apprise_urls", settings.apprise_urls)
        return {
            "telegram_enabled": all_s.get("telegram_alerts_enabled", "true" if tg_tok else "false").lower() in ("true", "1", "yes"),
            "telegram_bot_token": tg_tok,
            "telegram_chat_id": all_s.get("telegram_chat_id", settings.telegram_chat_id),
            "webhook_enabled": all_s.get("webhook_alerts_enabled", "true" if wh_url else "false").lower() in ("true", "1", "yes"),
            "webhook_url": wh_url,
            "discord_enabled": all_s.get("discord_alerts_enabled", "true" if dc_url else "false").lower() in ("true", "1", "yes"),
            "discord_webhook_url": dc_url,
            "pushover_enabled": all_s.get("pushover_alerts_enabled", "true" if po_key else "false").lower() in ("true", "1", "yes"),
            "pushover_user_key": po_key,
            "pushover_api_token": all_s.get("pushover_api_token", settings.pushover_api_token),
            "ntfy_enabled": all_s.get("ntfy_alerts_enabled", "true" if ntfy_top else "false").lower() in ("true", "1", "yes"),
            "ntfy_url": all_s.get("ntfy_url", settings.ntfy_url) or "https://ntfy.sh",
            "ntfy_topic": ntfy_top,
            "ntfy_token": all_s.get("ntfy_token", settings.ntfy_token),
            "apprise_enabled": all_s.get("apprise_alerts_enabled", "true" if ap_urls else "false").lower() in ("true", "1", "yes"),
            "apprise_urls": ap_urls,
            "quiet_hours_enabled": all_s.get("quiet_hours_enabled", "false").lower() in ("true", "1", "yes"),
            "quiet_hours_start": all_s.get("quiet_hours_start", "23:00") or "23:00",
            "quiet_hours_end": all_s.get("quiet_hours_end", "07:00") or "07:00",
            "quiet_hours_allow_wan_down": all_s.get("quiet_hours_allow_wan_down", "true").lower() in ("true", "1", "yes"),
            "suppress_alerts_during_eero_update": all_s.get("suppress_alerts_during_eero_update", "true").lower() in ("true", "1", "yes"),
            "system_language": all_s.get("system_language", settings.dashboard_lang),
        }

    async def save_settings(
        self,
        telegram_enabled: bool,
        telegram_bot_token: Optional[str] = None,
        telegram_chat_id: Optional[str] = None,
        webhook_enabled: bool = False,
        webhook_url: Optional[str] = None,
        discord_enabled: bool = False,
        discord_webhook_url: Optional[str] = None,
        pushover_enabled: bool = False,
        pushover_user_key: Optional[str] = None,
        pushover_api_token: Optional[str] = None,
        ntfy_enabled: bool = False,
        ntfy_url: Optional[str] = None,
        ntfy_topic: Optional[str] = None,
        ntfy_token: Optional[str] = None,
        apprise_enabled: bool = False,
        apprise_urls: Optional[str] = None,
        quiet_hours_enabled: Optional[bool] = None,
        quiet_hours_start: Optional[str] = None,
        quiet_hours_end: Optional[str] = None,
        quiet_hours_allow_wan_down: Optional[bool] = None,
        suppress_alerts_during_eero_update: Optional[bool] = None,
        language: Optional[str] = None
    ) -> None:
        """Salva le impostazioni di notifica per tutti i canali."""
        from app.services.eero_client import eero_client
        if eero_client.is_demo_mode:
            self._demo_settings["telegram_enabled"] = telegram_enabled
            if telegram_bot_token is not None:
                self._demo_settings["telegram_bot_token"] = telegram_bot_token.strip()
            if telegram_chat_id is not None:
                self._demo_settings["telegram_chat_id"] = telegram_chat_id.strip()
            self._demo_settings["webhook_enabled"] = webhook_enabled
            if webhook_url is not None:
                self._demo_settings["webhook_url"] = webhook_url.strip()
            self._demo_settings["discord_enabled"] = discord_enabled
            if discord_webhook_url is not None:
                self._demo_settings["discord_webhook_url"] = discord_webhook_url.strip()
            self._demo_settings["pushover_enabled"] = pushover_enabled
            if pushover_user_key is not None:
                self._demo_settings["pushover_user_key"] = pushover_user_key.strip()
            if pushover_api_token is not None:
                self._demo_settings["pushover_api_token"] = pushover_api_token.strip()
            self._demo_settings["ntfy_enabled"] = ntfy_enabled
            if ntfy_url is not None:
                self._demo_settings["ntfy_url"] = ntfy_url.strip() or "https://ntfy.sh"
            if ntfy_topic is not None:
                self._demo_settings["ntfy_topic"] = ntfy_topic.strip()
            if ntfy_token is not None:
                self._demo_settings["ntfy_token"] = ntfy_token.strip()
            self._demo_settings["apprise_enabled"] = apprise_enabled
            if apprise_urls is not None:
                self._demo_settings["apprise_urls"] = apprise_urls.strip()
            if quiet_hours_enabled is not None:
                self._demo_settings["quiet_hours_enabled"] = bool(quiet_hours_enabled)
            if quiet_hours_start is not None:
                self._demo_settings["quiet_hours_start"] = quiet_hours_start.strip() or "23:00"
            if quiet_hours_end is not None:
                self._demo_settings["quiet_hours_end"] = quiet_hours_end.strip() or "07:00"
            if quiet_hours_allow_wan_down is not None:
                self._demo_settings["quiet_hours_allow_wan_down"] = bool(quiet_hours_allow_wan_down)
            if suppress_alerts_during_eero_update is not None:
                self._demo_settings["suppress_alerts_during_eero_update"] = bool(suppress_alerts_during_eero_update)
            if language is not None and language.lower().strip() in i18n.SUPPORTED_LANGUAGES:
                self._demo_settings["system_language"] = language.lower().strip()
                i18n.set_system_language(language)
            return

        await db_service.set_setting("telegram_alerts_enabled", "true" if telegram_enabled else "false")
        if telegram_bot_token is not None:
            await db_service.set_setting("telegram_bot_token", telegram_bot_token.strip())
        if telegram_chat_id is not None:
            await db_service.set_setting("telegram_chat_id", telegram_chat_id.strip())
        await db_service.set_setting("webhook_alerts_enabled", "true" if webhook_enabled else "false")
        if webhook_url is not None:
            await db_service.set_setting("webhook_url", webhook_url.strip())
        await db_service.set_setting("discord_alerts_enabled", "true" if discord_enabled else "false")
        if discord_webhook_url is not None:
            await db_service.set_setting("discord_webhook_url", discord_webhook_url.strip())
        await db_service.set_setting("pushover_alerts_enabled", "true" if pushover_enabled else "false")
        if pushover_user_key is not None:
            await db_service.set_setting("pushover_user_key", pushover_user_key.strip())
        if pushover_api_token is not None:
            await db_service.set_setting("pushover_api_token", pushover_api_token.strip())
        await db_service.set_setting("ntfy_alerts_enabled", "true" if ntfy_enabled else "false")
        if ntfy_url is not None:
            await db_service.set_setting("ntfy_url", ntfy_url.strip() or "https://ntfy.sh")
        if ntfy_topic is not None:
            await db_service.set_setting("ntfy_topic", ntfy_topic.strip())
        if ntfy_token is not None:
            await db_service.set_setting("ntfy_token", ntfy_token.strip())
        await db_service.set_setting("apprise_alerts_enabled", "true" if apprise_enabled else "false")
        if apprise_urls is not None:
            await db_service.set_setting("apprise_urls", apprise_urls.strip())
        if quiet_hours_enabled is not None:
            await db_service.set_setting("quiet_hours_enabled", "true" if quiet_hours_enabled else "false")
        if quiet_hours_start is not None:
            await db_service.set_setting("quiet_hours_start", quiet_hours_start.strip() or "23:00")
        if quiet_hours_end is not None:
            await db_service.set_setting("quiet_hours_end", quiet_hours_end.strip() or "07:00")
        if quiet_hours_allow_wan_down is not None:
            await db_service.set_setting("quiet_hours_allow_wan_down", "true" if quiet_hours_allow_wan_down else "false")
        if suppress_alerts_during_eero_update is not None:
            await db_service.set_setting("suppress_alerts_during_eero_update", "true" if suppress_alerts_during_eero_update else "false")
        if apprise_enabled:
            self.schedule_apprise_warm_up()
        if language is not None and language.lower().strip() in i18n.SUPPORTED_LANGUAGES:
            await db_service.set_setting("system_language", language.lower().strip())
            i18n.set_system_language(language)

    async def send_telegram_message(self, message: str, ignore_enabled: bool = False) -> bool:
        from app.services.eero_client import eero_client
        if eero_client.is_demo_mode:
            if not ignore_enabled and not self._demo_settings.get("telegram_enabled", True):
                logger.debug("[Demo Mode] Telegram notifications are disabled in the demo settings.")
                return False
            log_event(logger, logging.INFO, "log_ops.telegram_demo_sent", preview=message[:80])
            return True

        token = await db_service.get_setting("telegram_bot_token", settings.telegram_bot_token)
        chat_id = await db_service.get_setting("telegram_chat_id", settings.telegram_chat_id)

        if not token or not chat_id:
            logger.debug("Telegram credentials not configured. Skipping Telegram notification.")
            return False

        if not ignore_enabled:
            default_enabled = "true" if (token and chat_id) else "false"
            enabled = await db_service.get_setting("telegram_alerts_enabled", default_enabled)
            if enabled.lower() not in ("true", "1", "yes"):
                logger.debug("Telegram alerts are disabled in settings.")
                return False

        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    log_event(logger, logging.INFO, "log_ops.telegram_sent")
                    return True
                else:
                    log_event(logger, logging.ERROR, "log_ops.telegram_send_failed", status=resp.status_code, response=resp.text)
                    return False
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.telegram_error", error=str(e))
            return False

    async def send_webhook(self, event_type: str, data: Dict[str, Any], ignore_enabled: bool = False) -> bool:
        from app.services.eero_client import eero_client
        if eero_client.is_demo_mode:
            if not ignore_enabled and not self._demo_settings.get("webhook_enabled", True):
                logger.debug(f"[Demo Mode] Webhook is disabled in the demo settings ({event_type}).")
                return False
            log_event(logger, logging.INFO, "log_ops.webhook_demo_sent", event=event_type)
            return True

        webhook_url = await db_service.get_setting("webhook_url", settings.webhook_url)
        if not webhook_url:
            return False

        if not ignore_enabled:
            default_enabled = "true" if webhook_url else "false"
            enabled = await db_service.get_setting("webhook_alerts_enabled", default_enabled)
            if enabled.lower() not in ("true", "1", "yes"):
                return False

        payload = {
            "event": event_type,
            "timestamp": data.get("timestamp") or datetime.now(timezone.utc).isoformat(),
            "data": _json_safe(data),
            "source": "eero_custom_dashboard"
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(webhook_url, json=payload)
                return resp.status_code in (200, 201, 202, 204)
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.webhook_error", error=str(e))
            return False

    async def send_discord_message(
        self,
        title: str,
        description: str,
        color: int = 0x38bdf8,
        fields: Optional[List[Dict[str, Any]]] = None,
        ignore_enabled: bool = False
    ) -> bool:
        """Invia un alert formattato tramite Webhook Discord con embed card."""
        from app.services.eero_client import eero_client
        if eero_client.is_demo_mode:
            if not ignore_enabled and not self._demo_settings.get("discord_enabled", True):
                return False
            log_event(logger, logging.INFO, "log_ops.discord_demo_sent", title=title)
            return True

        webhook_url = await db_service.get_setting("discord_webhook_url", settings.discord_webhook_url)
        if not webhook_url:
            return False

        if not ignore_enabled:
            default_enabled = "true" if webhook_url else "false"
            enabled = await db_service.get_setting("discord_alerts_enabled", default_enabled)
            if enabled.lower() not in ("true", "1", "yes"):
                return False

        clean_desc = description.replace("<b>", "**").replace("</b>", "**").replace("<code>", "`").replace("</code>", "`")
        payload = {
            "username": "eero Dashboard Alert",
            "embeds": [
                {
                    "title": title,
                    "description": clean_desc,
                    "color": color,
                    "fields": _json_safe(fields or []),
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "footer": {"text": "eero Management Suite"}
                }
            ]
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(webhook_url, json=payload)
                return resp.status_code in (200, 204)
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.discord_error", error=str(e))
            return False

    async def send_pushover_message(
        self,
        title: str,
        message: str,
        priority: int = 0,
        ignore_enabled: bool = False
    ) -> bool:
        """Invia una notifica push tramite l'API di Pushover."""
        from app.services.eero_client import eero_client
        if eero_client.is_demo_mode:
            if not ignore_enabled and not self._demo_settings.get("pushover_enabled", True):
                return False
            log_event(logger, logging.INFO, "log_ops.pushover_demo_sent", title=title)
            return True

        user_key = await db_service.get_setting("pushover_user_key", settings.pushover_user_key)
        api_token = await db_service.get_setting("pushover_api_token", settings.pushover_api_token)
        if not user_key or not api_token:
            return False

        if not ignore_enabled:
            default_enabled = "true" if (user_key and api_token) else "false"
            enabled = await db_service.get_setting("pushover_alerts_enabled", default_enabled)
            if enabled.lower() not in ("true", "1", "yes"):
                return False

        clean_msg = message.replace("<b>", "").replace("</b>", "").replace("<code>", "").replace("</code>", "")
        payload = {
            "token": api_token,
            "user": user_key,
            "title": title,
            "message": clean_msg,
            "priority": priority,
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post("https://api.pushover.net/1/messages.json", data=payload)
                return resp.status_code == 200
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.pushover_error", error=str(e))
            return False

    async def send_ntfy_message(
        self,
        title: str,
        message: str,
        priority: int = 3,
        ignore_enabled: bool = False
    ) -> bool:
        """Invia una notifica push tramite server Ntfy (ntfy.sh o istanza self-hosted)."""
        from app.services.eero_client import eero_client
        if eero_client.is_demo_mode:
            if not ignore_enabled and not self._demo_settings.get("ntfy_enabled", True):
                return False
            log_event(logger, logging.INFO, "log_ops.ntfy_demo_sent", title=title)
            return True

        ntfy_url = (await db_service.get_setting("ntfy_url", settings.ntfy_url) or "https://ntfy.sh").strip().rstrip("/")
        ntfy_topic = (await db_service.get_setting("ntfy_topic", settings.ntfy_topic) or "").strip().lstrip("/")
        ntfy_token = (await db_service.get_setting("ntfy_token", settings.ntfy_token) or "").strip()
        if not ntfy_url or not ntfy_topic:
            return False

        if not ignore_enabled:
            default_enabled = "true" if ntfy_topic else "false"
            enabled = await db_service.get_setting("ntfy_alerts_enabled", default_enabled)
            if enabled.lower() not in ("true", "1", "yes"):
                return False

        clean_msg = message.replace("<b>", "").replace("</b>", "").replace("<code>", "").replace("</code>", "").replace("<i>", "").replace("</i>", "")
        headers: Dict[str, str] = {}
        if ntfy_token:
            headers["Authorization"] = f"Bearer {ntfy_token}"
        payload = {
            "topic": ntfy_topic,
            "title": title,
            "message": clean_msg,
            "priority": priority,
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(ntfy_url, json=payload, headers=headers)
                return resp.status_code in (200, 201, 202, 204)
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.ntfy_error", error=str(e))
            return False

    def schedule_apprise_warm_up(self) -> None:
        """Fire-and-forget Apprise warm-up; keeps a reference so the task is not garbage-collected mid-run."""
        try:
            self._apprise_warm_up_task = asyncio.get_running_loop().create_task(self.warm_up_apprise())
        except RuntimeError:
            pass  # no running loop (e.g. called from sync tooling): the first send will import lazily instead

    async def warm_up_apprise(self) -> None:
        """Pre-imports Apprise in a background thread when the channel is configured, so the first alert is instant."""
        from app.services.eero_client import eero_client
        if eero_client.is_demo_mode:
            return
        try:
            current = await self.get_settings()
            if current.get("apprise_enabled") and (current.get("apprise_urls") or "").strip():
                await asyncio.to_thread(_load_apprise)
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.apprise_error", error=str(e))

    async def send_apprise_message(
        self,
        title: str,
        body_html: str,
        color: int = 0x38bdf8,
        ignore_enabled: bool = False,
    ) -> bool:
        """Fans an alert out to every configured Apprise URL (Microsoft Teams, Slack, Google Chat, Gotify, ...).

        Apprise is a library, not a service: it runs in-process and posts directly to each destination.
        The body is sent as HTML so Apprise converts the existing <b>/<code> markup per target service.
        """
        from app.services.eero_client import eero_client
        if eero_client.is_demo_mode:
            if not ignore_enabled and not self._demo_settings.get("apprise_enabled", True):
                return False
            log_event(logger, logging.INFO, "log_ops.apprise_demo_sent", title=title)
            return True

        urls = await db_service.get_setting("apprise_urls", settings.apprise_urls)
        if not urls or not urls.strip():
            return False

        if not ignore_enabled:
            enabled = await db_service.get_setting("apprise_alerts_enabled", "true")
            if enabled.lower() not in ("true", "1", "yes"):
                return False

        apprise = await asyncio.to_thread(_load_apprise)
        if apprise is None:
            return False

        # Map the existing severity colours onto Apprise notify types (drives icons/colours per service).
        if color in (0xef4444,):
            notify_type = apprise.NotifyType.FAILURE
        elif color in (0x10b981,):
            notify_type = apprise.NotifyType.SUCCESS
        elif color in (0xf59e0b, 0xf97316, 0xd97706):
            notify_type = apprise.NotifyType.WARNING
        else:
            notify_type = apprise.NotifyType.INFO

        body = _prepare_apprise_body(title, body_html)

        apobj = apprise.Apprise()
        apobj.add(urls)
        count = len(apobj)
        if count == 0:
            log_event(logger, logging.ERROR, "log_ops.apprise_no_valid_urls")
            return False

        try:
            # apprise.notify() is blocking network I/O: keep it off the FastAPI event loop.
            ok = await asyncio.to_thread(
                apobj.notify,
                body=body,
                title=title,
                notify_type=notify_type,
                body_format=apprise.NotifyFormat.HTML,
            )
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.apprise_error", error=str(e))
            return False

        if ok:
            log_event(logger, logging.INFO, "log_ops.apprise_sent", count=count)
        else:
            log_event(logger, logging.WARNING, "log_ops.apprise_partial_failure", count=count)
        return bool(ok)

    @staticmethod
    def is_within_quiet_hours(start_str: str, end_str: str, local_now: Optional[datetime] = None) -> bool:
        """Checks whether local_now falls inside the configured HH:MM quiet hours window."""
        if local_now is None:
            tz_str = (getattr(settings, "tz", "") or os.getenv("TZ", "") or "").strip()
            if tz_str:
                try:
                    local_now = datetime.now(timezone.utc if tz_str.upper() == "UTC" else zoneinfo.ZoneInfo(tz_str))
                except Exception:
                    local_now = datetime.now().astimezone()
            else:
                local_now = datetime.now().astimezone()
        try:
            sh, sm = map(int, str(start_str or "23:00").split(":"))
            eh, em = map(int, str(end_str or "07:00").split(":"))
            start_t = dt_time(sh, sm)
            end_t = dt_time(eh, em)
            cur_t = local_now.time()
            if start_t == end_t:
                return False
            if start_t < end_t:
                return start_t <= cur_t < end_t
            return cur_t >= start_t or cur_t < end_t
        except Exception:
            return False

    @staticmethod
    def is_eero_update_in_progress(
        network_state: Optional[Dict[str, Any]] = None,
        eeros: Optional[List[Dict[str, Any]]] = None,
    ) -> bool:
        """Returns True if an eeroOS firmware update is currently downloading or installing."""
        if network_state is None or eeros is None:
            try:
                from app.services.poller import background_poller
                cached = background_poller.get_cached_state() or {}
                if network_state is None:
                    network_state = cached.get("network") or {}
                if eeros is None:
                    eeros = cached.get("eeros") or []
            except Exception:
                network_state = network_state or {}
                eeros = eeros or []

        updates = network_state.get("updates") if isinstance(network_state, dict) else None
        if isinstance(updates, dict):
            if updates.get("has_update_in_progress"):
                return True
            u_status = str(updates.get("status") or "").strip().lower()
            if u_status in ("updating", "downloading", "installing", "rebooting", "in_progress"):
                return True

        for node in eeros or []:
            if not isinstance(node, dict):
                continue
            if node.get("is_updating"):
                return True
            n_status = str(node.get("status") or "").strip().lower()
            if n_status in ("updating", "upgrading", "rebooting_for_update"):
                return True
        return False

    async def _dispatch_all_channels(self, event_type: str, title: str, text: str, db_msg: str, data: Dict[str, Any], color: int = 0x38bdf8):
        """Helper to dispatch across SQLite alerts, Telegram, Webhook, Discord, Pushover, Ntfy and Apprise."""
        delivery_status = "sent"
        try:
            cfg = await self.get_settings()
        except Exception:
            cfg = {}

        if (
            cfg.get("suppress_alerts_during_eero_update", True)
            and event_type in ("node_offline", "cloud_unreachable", "wan_down", "mesh_warning")
            and self.is_eero_update_in_progress()
        ):
            delivery_status = "suppressed_update"
        elif cfg.get("quiet_hours_enabled", False) and self.is_within_quiet_hours(
            cfg.get("quiet_hours_start", "23:00"),
            cfg.get("quiet_hours_end", "07:00"),
        ):
            allow_wan = bool(cfg.get("quiet_hours_allow_wan_down", True))
            if not (allow_wan and event_type in ("cloud_unreachable", "wan_down")):
                delivery_status = "held_quiet_hours"

        try:
            await db_service.save_alert(
                alert_type=event_type,
                title=title,
                message=db_msg,
                delivery_status=delivery_status,
            )
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.alert_persist_failed", error=str(e))

        if delivery_status != "sent":
            logger.info("Alert '%s' stored in history with delivery_status=%s (external push skipped).", event_type, delivery_status)
            return

        try:
            await self.send_telegram_message(text)
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.telegram_alert_error", error=str(e))

        try:
            await self.send_webhook(event_type, data)
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.webhook_alert_error", error=str(e))

        try:
            await self.send_discord_message(title=title, description=text, color=color)
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.discord_alert_error", error=str(e))

        try:
            await self.send_pushover_message(title=title, message=db_msg)
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.pushover_alert_error", error=str(e))

        try:
            await self.send_ntfy_message(title=title, message=db_msg)
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.ntfy_alert_error", error=str(e))

        try:
            await self.send_apprise_message(title=title, body_html=text, color=color)
        except Exception as e:
            log_event(logger, logging.ERROR, "log_ops.apprise_alert_error", error=str(e))

    async def notify_new_device(self, device: Dict[str, Any], lang: Optional[str] = None):
        active_lang = await self.get_language(lang)

        title = tr("notifications.new_device_title", lang=active_lang)
        not_available = tr("notifications.not_available", lang=active_lang)
        hostname = device.get("hostname") or device.get("nickname") or tr("notifications.unknown", lang=active_lang)
        mac = device.get("mac") or device.get("mac_address") or not_available
        ip = device.get("ip") or not_available
        band = device.get("wireless_band") or device.get("connection_type") or not_available
        eero_node = device.get("connected_eero_name") or "Gateway"

        params = {"title": title, "hostname": hostname, "ip": ip, "mac": mac, "node": eero_node, "band": band}
        text = tr("notifications.new_device_text", lang=active_lang, **params)
        db_msg = tr("notifications.new_device_db", lang=active_lang, **params)

        await self._dispatch_all_channels("new_device", title, text, db_msg, device, color=0x38bdf8)

    async def notify_node_offline(self, eero_node: Dict[str, Any], lang: Optional[str] = None):
        active_lang = await self.get_language(lang)

        title = tr("notifications.node_offline_title", lang=active_lang)
        name = eero_node.get("name", tr("notifications.node_default_name", lang=active_lang))
        ip = eero_node.get("ip", tr("notifications.not_available", lang=active_lang))

        text = tr("notifications.node_offline_text", lang=active_lang, title=title, name=name, ip=ip)
        db_msg = tr("notifications.node_offline_db", lang=active_lang, name=name, ip=ip)

        await self._dispatch_all_channels("node_offline", title, text, db_msg, eero_node, color=0xf59e0b)

    async def notify_cloud_unreachable(self, reason: str = "unreachable", consecutive_failures: int = 3, lang: Optional[str] = None):
        active_lang = await self.get_language(lang)
        is_auth = (reason == "unauthorized")

        if is_auth:
            title = tr("notifications.cloud_expired_title", lang=active_lang)
            body = tr("notifications.cloud_expired_body", lang=active_lang)
            db_msg = tr("notifications.cloud_expired_db", lang=active_lang)
        else:
            title = tr("notifications.cloud_unreachable_title", lang=active_lang)
            body = tr("notifications.cloud_unreachable_body", lang=active_lang, failures=consecutive_failures)
            db_msg = tr("notifications.cloud_unreachable_db", lang=active_lang, failures=consecutive_failures)
        text = tr("notifications.titled_text", lang=active_lang, title=title, body=body)

        await self._dispatch_all_channels("cloud_unreachable", title, text, db_msg, {"reason": reason, "consecutive_failures": consecutive_failures}, color=0xef4444)

    async def notify_cloud_recovered(self, lang: Optional[str] = None):
        active_lang = await self.get_language(lang)

        title = tr("notifications.cloud_recovered_title", lang=active_lang)
        body = tr("notifications.cloud_recovered_body", lang=active_lang)
        text = tr("notifications.titled_text", lang=active_lang, title=title, body=body)
        db_msg = tr("notifications.cloud_recovered_db", lang=active_lang)

        await self._dispatch_all_channels("cloud_recovered", title, text, db_msg, {"status": "connected"}, color=0x10b981)

    async def notify_digest(self, digest_summary: Dict[str, Any], lang: Optional[str] = None):
        active_lang = await self.get_language(lang)

        title = tr("notifications.digest_title", lang=active_lang)
        net_name = digest_summary.get("network_name", tr("notifications.default_network_name", lang=active_lang))
        health = digest_summary.get("health_score", 100)
        isp = digest_summary.get("isp", tr("notifications.not_available", lang=active_lang))
        active = digest_summary.get("active_devices_count", 0)
        c_6g = digest_summary.get("count_6ghz", 0)
        c_5g = digest_summary.get("count_5ghz", 0)
        c_24g = digest_summary.get("count_24ghz", 0)
        c_wired = digest_summary.get("count_wired", 0)
        nodes_on = digest_summary.get("online_nodes", 0)
        nodes_tot = digest_summary.get("total_nodes", 0)
        down = digest_summary.get("wan_down", 0)
        up = digest_summary.get("wan_up", 0)

        bands_detail = []
        if c_6g > 0: bands_detail.append(f"6 GHz: {c_6g}")
        if c_5g > 0: bands_detail.append(f"5 GHz: {c_5g}")
        if c_24g > 0: bands_detail.append(f"2.4 GHz: {c_24g}")
        if c_wired > 0: bands_detail.append(tr("notifications.digest_wired", lang=active_lang, count=c_wired))
        bands_str = " | ".join(bands_detail) if bands_detail else tr("notifications.digest_total", lang=active_lang, count=active)

        text = tr(
            "notifications.digest_text",
            lang=active_lang,
            title=title,
            network=net_name,
            health=health,
            isp=isp,
            nodes_on=nodes_on,
            nodes_tot=nodes_tot,
            active=active,
            bands=bands_str,
            down=down,
            up=up,
        )
        db_msg = tr("notifications.digest_db", lang=active_lang, active=active, nodes_on=nodes_on, nodes_tot=nodes_tot, isp=isp)

        await self._dispatch_all_channels("daily_digest", title, text, db_msg, digest_summary, color=0x6366f1)

    async def notify_bufferbloat_degradation(self, bb_result: Dict[str, Any], lang: Optional[str] = None):
        """Notifica degrado delle prestazioni di latenza sotto carico (Bufferbloat Grade D o F)."""
        active_lang = await self.get_language(lang)

        grade = str(bb_result.get("grade") or "D").upper()
        unloaded = bb_result.get("unloaded_latency_ms", 0)
        dl_lat = bb_result.get("download_latency_ms", 0)
        ul_lat = bb_result.get("upload_latency_ms", 0)

        title = tr("notifications.bufferbloat_title", lang=active_lang, grade=grade)
        text = tr("notifications.bufferbloat_text", lang=active_lang, title=title, grade=grade, unloaded=unloaded, dl=dl_lat, ul=ul_lat)
        db_msg = tr("notifications.bufferbloat_db", lang=active_lang, grade=grade, dl=dl_lat, ul=ul_lat)

        await self._dispatch_all_channels("bufferbloat_warning", title, text, db_msg, bb_result, color=0xf97316)

    async def notify_mesh_quality_warning(self, node_name: str, issue: str, lang: Optional[str] = None):
        """Notifica calo di qualità o interferenze su un nodo mesh."""
        active_lang = await self.get_language(lang)

        title = tr("notifications.mesh_warning_title", lang=active_lang, node=node_name)
        text = tr("notifications.mesh_warning_text", lang=active_lang, title=title, node=node_name, issue=issue)
        db_msg = tr("notifications.mesh_warning_db", lang=active_lang, node=node_name, issue=issue)

        await self._dispatch_all_channels("mesh_warning", title, text, db_msg, {"node_name": node_name, "issue": issue}, color=0xf59e0b)

    async def notify_security_auth_alert(self, ip: str, username: str, attempts: int, action: str, lang: Optional[str] = None):
        """Notifica alert di sicurezza su tentativi ripetuti di accesso fallito (Brute-Force)."""
        active_lang = await self.get_language(lang)

        title = tr("notifications.security_title", lang=active_lang)
        params = {"ip": ip, "username": username, "attempts": attempts, "action": action}
        text = tr("notifications.security_text", lang=active_lang, title=title, **params)
        db_msg = tr("notifications.security_db", lang=active_lang, **params)

        await self._dispatch_all_channels("security_auth", title, text, db_msg, {"ip": ip, "username": username, "attempts": attempts, "action": action}, color=0xd97706)

    async def notify_backup_status(self, success: bool, backup_name: str, details: str, lang: Optional[str] = None):
        """Notifica l'esito dell'esecuzione del backup programmato o di emergenza."""
        active_lang = await self.get_language(lang)

        if success:
            title = tr("notifications.backup_success_title", lang=active_lang)
            db_msg = tr("notifications.backup_success_db", lang=active_lang, name=backup_name, details=details)
            status_text = tr("notifications.backup_status_success", lang=active_lang)
            color = 0x10b981
        else:
            title = tr("notifications.backup_failed_title", lang=active_lang)
            db_msg = tr("notifications.backup_failed_db", lang=active_lang, name=backup_name, details=details)
            status_text = tr("notifications.backup_status_failed", lang=active_lang)
            color = 0xef4444

        text = tr("notifications.backup_text", lang=active_lang, title=title, name=backup_name, status=status_text, details=details)

        await self._dispatch_all_channels("backup_status", title, text, db_msg, {"success": success, "backup_name": backup_name, "details": details}, color=color)


notification_service = NotificationService()
