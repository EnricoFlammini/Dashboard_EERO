import base64
import hashlib
import ipaddress
import json
import logging
import os
import random
import re
import secrets
import time
import urllib.parse
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import httpx
from app.config import settings
from app.i18n import log_event, tr, tr_all

logger = logging.getLogger(__name__)

EERO_API_BASE = "https://api-user.e2ro.com/2.2"
_IPV6_ULA_NET = ipaddress.IPv6Network("fc00::/7")


def parse_speed_mbps(val: Any) -> int:
    """Parses link speed strings, P-prefixed codes (P2500, P1000), or integers to Mbps.
    
    Prevents false positives from wireless frequency bands (e.g. '5GHz' -> 0).
    Correctly translates P-prefixes: P10000 -> 10000, P5000 -> 5000, P2500 -> 2500, P1000 -> 1000, P100 -> 100, P10 -> 10.
    """
    if val is None:
        return 0
    if isinstance(val, (int, float)):
        v_int = int(val)
        if v_int >= 10000000:
            return v_int // 1000000
        return v_int

    s = str(val).strip().lower()
    if not s:
        return 0

    # Exclude wireless frequencies, channels, or bands (Issue #14 bug fix)
    if "ghz" in s or "mhz" in s or "wifi" in s or "wi-fi" in s or "ch " in s or "channel" in s:
        return 0
    if s in ("2.4g", "5g", "6g", "2.4", "5", "6", "5.8", "6.0", "5.0"):
        return 0

    s_clean = s.replace("gbps", "g").replace("mbps", "m").replace("gbe", "1000").replace(" ", "")

    # Handle P-prefix from eero API (e.g. P10000, P5000, P2500, P1000, P100, P10)
    if s_clean.startswith("p") and s_clean[1:].isdigit():
        return int(s_clean[1:])

    if s_clean.isdigit():
        num = int(s_clean)
        if num >= 10000000:
            return num // 1000000
        return num

    if "10g" in s_clean or "10000" in s_clean:
        return 10000
    if "5000" in s_clean or "5.0g" in s_clean or "5gbps" in s or "5.0gbps" in s or "5gbe" in s:
        return 5000
    if "2.5g" in s_clean or "2500" in s_clean or "2.5" in s_clean or "2.5gbps" in s or "2.5gbe" in s:
        return 2500
    if "1g" in s_clean or "1.0g" in s_clean or "1000" in s_clean or "1gbps" in s or "1.0gbps" in s or "gbe" in s_clean:
        return 1000
    if "100m" in s_clean or "100" in s_clean or "fe" in s_clean or "fast" in s_clean:
        return 100
    if "10m" in s_clean or s_clean == "10":
        return 10
    return 0


def format_speed_mbps(mbps: int) -> str:
    """Formats integer Mbps into standard display string."""
    if mbps >= 10000:
        return "10 Gbps"
    elif mbps >= 5000:
        return "5.0 Gbps"
    elif mbps >= 2500:
        return "2.5 Gbps"
    elif mbps >= 1000:
        return "1.0 Gbps"
    elif mbps >= 100:
        return "100 Mbps"
    elif mbps >= 10:
        return "10 Mbps"
    return ""


def map_eero_device_type(raw_type: Optional[str], model_or_name: Optional[str] = None) -> Tuple[str, str]:
    """Maps native eero device_type and model/name to (Category, Icon).
    
    Categories: Computer, Mobile, Intrattenimento, Gaming, Smart Home, Server/Rete, Altro

    The category strings are stable identifiers, not display text: they are stored in
    device_metadata.category (user choice) and matched by filters, analytics and the
    automations router, and the frontend maps them to t('devices.cat_*') labels. Do not
    rename them; add a new language by translating the devices.cat_* keys instead.
    Icons: laptop, smartphone, tablet, tv, gamepad, iot, camera, speaker, server, printer, device
    """
    t = str(raw_type or "").strip().lower()
    n = str(model_or_name or "").strip().lower()

    # 1. Computer & Printers
    if "printer" in t or "printer" in n or "stampante" in n:
        return ("Computer", "printer")

    if any(k in t for k in ("laptop", "notebook", "macbook")) or \
       any(k in n for k in ("macbook", "thinkpad", "laptop", "notebook")):
        return ("Computer", "laptop")

    if any(k in t for k in ("desktop", "computer", "pc", "imac", "workstation", "tower", "mac_mini", "macmini", "mac_studio", "macstudio", "mac_pro", "macpro")) or \
       any(k in n for k in ("imac", "desktop", "pc-", "-pc", "pc_", "_pc", "workstation", "tower", "mac mini", "macmini", "mac studio", "mac pro")):
        return ("Computer", "pc")

    if t in ("computer", "pc") or "computer" in n or "pc" in n:
        return ("Computer", "pc")

    # 2. Mobile (Phones & Tablets)
    if "tablet" in t or "ipad" in t or "tablet" in n or "ipad" in n:
        return ("Mobile", "tablet")
    if any(k in t for k in ("phone", "smartphone", "iphone", "android", "mobile", "handset")) or \
       any(k in n for k in ("iphone", "galaxy", "pixel", "redmi", "xiaomi", "huawei")):
        return ("Mobile", "smartphone")

    # 3. Entertainment (TV & Media streamers)
    if any(k in t for k in ("tv", "television", "media_streamer", "streamer", "apple_tv", "appletv", "fire_tv", "firetv", "firestick", "roku", "chromecast", "smart_tv", "display")) or \
       any(k in n for k in ("tv", "bravia", "oled", "qled", "firetv", "chromecast", "appletv", "roku")):
        return ("Intrattenimento", "tv")

    # 4. Gaming (Consoles)
    if any(k in t for k in ("game_console", "gaming_console", "console", "playstation", "ps4", "ps5", "xbox", "nintendo", "switch")) or \
       any(k in n for k in ("playstation", "ps4", "ps5", "xbox", "nintendo", "switch")):
        return ("Gaming", "gamepad")

    # 5. Server & NAS / Network Infrastructure
    if any(k in t for k in ("server", "nas", "synology", "qnap", "truenas", "unraid", "router", "switch_device", "access_point")) or \
       any(k in n for k in ("synology", "qnap", "nas", "server", "proxmox", "truenas")):
        return ("Server/Rete", "server")

    # 6. Smart Home & IoT
    if any(k in t for k in ("camera", "security_camera", "doorbell", "webcam", "cctv")) or \
       any(k in n for k in ("camera", "cam", "doorbell", "ring", "nest", "eufy", "ezviz")):
        return ("Smart Home", "camera")
    if any(k in t for k in ("speaker", "smart_speaker", "echo", "alexa", "sonos", "homepod", "soundbar", "audio")) or \
       any(k in n for k in ("echo", "alexa", "sonos", "homepod", "speaker", "soundbar")):
        return ("Smart Home", "speaker")
    if any(k in t for k in ("iot", "smart_plug", "plug", "socket", "vacuum", "thermostat", "bulb", "light", "switch", "sensor", "hub", "appliance", "home_automation", "shelly", "sonoff", "tuya", "tasmota", "air_conditioner", "air conditioner", "clima", "condizionatore", "hvac", "ac")) or \
       any(k in n for k in ("shelly", "sonoff", "tuya", "smartplug", "plug", "vacuum", "roomba", "roborock", "dreame", "thermostat", "hue", "air conditioner", "air_conditioner", "clima", "climatizzatore", "condizionatore", "hvac", "purifier", "dehumidifier")):
        return ("Smart Home", "iot")

    return ("Altro", "device")


def get_adguard_tags(category: Optional[str], icon: Optional[str] = None) -> List[str]:
    """Returns official AdGuard Home client tags enum based on device category/icon."""
    cat_lower = str(category or "").strip().lower()
    icon_lower = str(icon or "").strip().lower()

    if icon_lower in ("pc", "desktop"):
        return ["device_pc"]
    if icon_lower in ("laptop", "macbook"):
        return ["device_laptop"]
    if icon_lower == "tablet":
        return ["device_tablet"]
    if icon_lower in ("smartphone", "phone") or cat_lower == "mobile":
        return ["device_phone"]
    if icon_lower == "tv" or cat_lower == "intrattenimento":
        return ["device_tv"]
    if icon_lower == "gamepad" or cat_lower == "gaming":
        return ["device_gameconsole"]
    if icon_lower == "server" or cat_lower == "server/rete":
        return ["device_nas"]
    if icon_lower == "printer":
        return ["device_pc"]
    if cat_lower == "computer":
        return ["device_pc"]
    if cat_lower == "smart home" or icon_lower in ("iot", "camera", "speaker"):
        return ["device_other"]

    # Default per categoria 'Altro', icona 'device' o dispositivi non mappati
    return ["device_other"]


class EeroClient:
    """Async Client for eero REST API 2.2 with local persistence and Demo Mode simulator."""

    def __init__(self, session_path: Optional[Path] = None):
        self.session_path = session_path or settings.session_file_path
        self.user_token: Optional[str] = None
        self.account_info: Optional[Dict[str, Any]] = None
        self.current_network_id: Optional[str] = None
        self.available_networks: List[Dict[str, Any]] = []
        self.saved_live_token: Optional[str] = None
        self.saved_live_network_id: Optional[str] = None
        self.saved_live_networks: List[Dict[str, Any]] = []
        self.saved_live_account_info: Optional[Dict[str, Any]] = None
        self.current_gateway_id: Optional[str] = None
        self.current_gateway_url: Optional[str] = None
        self.current_gateway_name: Optional[str] = None
        self.current_gateway_ip: Optional[str] = None
        self._last_network_details: Optional[Dict[str, Any]] = None
        self._last_eeros: Optional[List[Dict[str, Any]]] = None
        self._is_demo_active: bool = False
        self._http_client: Optional[httpx.AsyncClient] = None
        self._demo_networks_store: Dict[str, Dict[str, Any]] = {}
        self._data_usage_endpoint_available: bool = True
        self._last_data_usage_check: float = 0.0
        self._cached_cloud_data_usage: Dict[str, Dict[str, Any]] = {}
        self.load_session()

        # Simulated Demo State
        self._demo_state = self._init_demo_state()
        # Tassi base immutabili dei dispositivi demo (id -> (download, upload) in Mbps)
        self._demo_base_rates: Dict[str, Tuple[float, float]] = {}

    def _get_client(self) -> httpx.AsyncClient:
        """Restituisce il client HTTP condiviso persistente con connection pooling e keep-alive (Issue #24)."""
        if self._http_client is None or self._http_client.is_closed:
            self._http_client = httpx.AsyncClient(
                timeout=httpx.Timeout(15.0, connect=10.0),
                limits=httpx.Limits(
                    max_keepalive_connections=10,
                    max_connections=20,
                    keepalive_expiry=120.0
                )
            )
        return self._http_client

    @asynccontextmanager
    async def _client_session(self, timeout: Optional[float] = None):
        """Context manager per riutilizzare la sessione HTTP ed eliminare query DNS ridondanti."""
        client = self._get_client()
        yield client

    async def close(self):
        """Chiude il pool di connessioni HTTP persistenti su shutdown dell'applicazione."""
        if self._http_client is not None and not self._http_client.is_closed:
            await self._http_client.aclose()
            self._http_client = None

    def load_session(self):
        """Carica il token di sessione e ID di rete dal file session.json o da .env."""
        # 1. Priorità al token permanente impostato in .env
        if settings.eero_user_token:
            self.user_token = settings.eero_user_token.strip()
            self.saved_live_token = self.user_token
            if settings.eero_network_id:
                self.current_network_id = settings.eero_network_id.strip()
                self.saved_live_network_id = self.current_network_id
            log_event(logger, logging.INFO, "log_eero.session_loaded_env")
            return

        # 2. Caricamento dal file di sessione persistente nel volume ./data
        try:
            if self.session_path.exists():
                with open(self.session_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    stored_user_token = data.get("user_token")
                    saved_live_tok = data.get("saved_live_token")
                    if not saved_live_tok and stored_user_token and not stored_user_token.startswith("demo_"):
                        saved_live_tok = stored_user_token

                    self.saved_live_token = saved_live_tok
                    self.saved_live_network_id = data.get("saved_live_network_id") or data.get("network_id")
                    self.saved_live_account_info = data.get("saved_live_account_info") or data.get("account_info")
                    self.saved_live_networks = data.get("saved_live_networks") or []
                    self._is_demo_active = bool(data.get("is_demo_active", False))

                    if self._is_demo_active:
                        self.user_token = "demo_verified_master_token"
                        stored_demo_net = data.get("network_id")
                        if stored_demo_net in ("network_demo_mesh_01", "network_demo_mesh_02"):
                            self.current_network_id = stored_demo_net
                        else:
                            self.current_network_id = "network_demo_mesh_01"
                        self.account_info = {"name": "Demo Administrator", "email": "admin@demo-eero.lan"}
                        self.available_networks = self.get_available_networks()
                    else:
                        self.user_token = stored_user_token
                        self.current_network_id = data.get("network_id")
                        self.account_info = data.get("account_info")
                        self.available_networks = data.get("available_networks") or []

                    log_event(logger, logging.INFO, "log_eero.session_loaded", network_id=self.current_network_id, demo=self.is_demo_mode)
        except Exception as e:
            log_event(logger, logging.WARNING, "log_eero.session_load_failed", path=self.session_path, error=e)

    def save_session(self):
        """Salva il token di sessione su disco."""
        try:
            self.session_path.parent.mkdir(parents=True, exist_ok=True)
            data = {
                "user_token": self.user_token,
                "network_id": self.current_network_id,
                "available_networks": self.available_networks,
                "account_info": self.account_info,
                "saved_live_token": self.saved_live_token,
                "saved_live_network_id": self.saved_live_network_id,
                "saved_live_networks": self.saved_live_networks,
                "saved_live_account_info": self.saved_live_account_info,
                "is_demo_active": self._is_demo_active,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
            # Il file contiene il token di sessione eero: leggibile e scrivibile solo dal proprietario (0600)
            fd = os.open(self.session_path, os.O_WRONLY | os.O_CREAT | getattr(os, "O_BINARY", 0), 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                try:
                    os.fchmod(f.fileno(), 0o600)  # corregge anche un file già esistente creato con permessi più ampi
                except (AttributeError, OSError):
                    pass  # fchmod assente (Windows) o non consentito sul volume: il salvataggio prosegue
                f.truncate(0)  # svuotato solo dopo il chmod: un chmod fallito non lascia mai il file vuoto
                json.dump(data, f, indent=2)
            log_event(logger, logging.INFO, "log_eero.session_saved")
        except Exception as e:
            log_event(logger, logging.ERROR, "log_eero.session_save_failed", error=e)

    def set_demo_mode(self, active: bool):
        """Attiva o disattiva la modalità demo preservando il token reale salvato."""
        if active:
            if self.user_token and not self.user_token.startswith("demo_"):
                self.saved_live_token = self.user_token
                self.saved_live_network_id = self.current_network_id
                self.saved_live_account_info = self.account_info
                self.saved_live_networks = list(self.available_networks)
            self._is_demo_active = True
            self.user_token = "demo_verified_master_token"
            self.current_network_id = "network_demo_mesh_01"
            self.account_info = {"name": "Demo Administrator", "email": "admin@demo-eero.lan"}
            self.available_networks = self.get_available_networks()
            if hasattr(self, "_demo_networks_store") and "network_demo_mesh_01" in self._demo_networks_store:
                self._demo_state = self._demo_networks_store["network_demo_mesh_01"]
        else:
            self._is_demo_active = False
            if self.saved_live_token and not self.saved_live_token.startswith("demo_"):
                self.user_token = self.saved_live_token
                self.current_network_id = self.saved_live_network_id
                self.account_info = self.saved_live_account_info
                self.available_networks = self.saved_live_networks
            else:
                self.user_token = None
                self.current_network_id = None
                self.account_info = None
                self.available_networks = []
        self.save_session()

    def clear_session(self):
        """Rimuove la sessione corrente per effettuare il logout."""
        self.user_token = None
        self.current_network_id = None
        self.account_info = None
        self.available_networks = []
        self.saved_live_token = None
        self.saved_live_network_id = None
        self.saved_live_networks = []
        self.saved_live_account_info = None
        self._is_demo_active = False
        if self.session_path.exists():
            try:
                os.remove(self.session_path)
                log_event(logger, logging.INFO, "log_eero.session_removed_logout")
            except Exception as e:
                log_event(logger, logging.ERROR, "log_eero.session_remove_failed", error=e)

    def get_available_networks(self) -> List[Dict[str, Any]]:
        """Restituisce la lista di tutte le reti eero disponibili con il flag is_active aggiornato."""
        if self.is_demo_mode:
            return [
                {
                    "id": "network_demo_mesh_01",
                    "name": "Casa Rossi Mesh 6E",
                    "url": "/2.2/networks/network_demo_mesh_01",
                    "role": "owner",
                    "is_active": self.current_network_id == "network_demo_mesh_01",
                },
                {
                    "id": "network_demo_mesh_02",
                    "name": "Ufficio & Studio Pro Mesh",
                    "url": "/2.2/networks/network_demo_mesh_02",
                    "role": "admin",
                    "is_active": self.current_network_id == "network_demo_mesh_02",
                }
            ]

        result = []
        for n in self.available_networks:
            item = dict(n)
            item["is_active"] = (item.get("id") == self.current_network_id)
            result.append(item)

        # Fallback se non ci sono reti in available_networks ma c'è current_network_id
        if not result and self.current_network_id:
            result.append({
                "id": self.current_network_id,
                "name": f"eero Network ({self.current_network_id})",
                "url": f"/2.2/networks/{self.current_network_id}",
                "role": "owner",
                "is_active": True,
            })
        return result

    async def switch_network(self, network_id: str) -> Dict[str, Any]:
        """Effettua l'hot-swap della rete eero attiva, preservando la sessione e invalidando la cache."""
        clean_id = str(network_id or "").strip()
        if not clean_id:
            raise ValueError(tr("eero.invalid_network_id"))

        old_net_id = self.current_network_id
        log_event(logger, logging.INFO, "log_eero.network_switching", old_network_id=old_net_id, network_id=clean_id)

        if self.is_demo_mode:
            valid_demo_ids = ("network_demo_mesh_01", "network_demo_mesh_02")
            if clean_id not in valid_demo_ids:
                raise ValueError(tr("eero.demo_network_not_found", network_id=clean_id, valid=", ".join(valid_demo_ids)))

            # Salva stato della rete demo precedente nello store
            if hasattr(self, "_demo_networks_store") and old_net_id:
                self._demo_networks_store[old_net_id] = self._demo_state

            self.current_network_id = clean_id
            if hasattr(self, "_demo_networks_store") and clean_id in self._demo_networks_store:
                self._demo_state = self._demo_networks_store[clean_id]
        else:
            self.current_network_id = clean_id
            self.saved_live_network_id = clean_id

        # Invalida cache gateway per la nuova rete
        self.current_gateway_id = None
        self.current_gateway_url = None
        self.current_gateway_name = None
        self.current_gateway_ip = None
        self._last_network_details = None
        self._last_eeros = None

        # Aggiorna flag is_active in available_networks
        for net in self.available_networks:
            net["is_active"] = (net.get("id") == self.current_network_id)

        self.save_session()
        log_event(logger, logging.INFO, "log_eero.network_switched", network_id=self.current_network_id)
        return {
            "status": "success",
            "active_network_id": self.current_network_id,
            "available_networks": self.get_available_networks()
        }

    @property
    def is_authenticated(self) -> bool:
        return bool(self.user_token) or self._is_demo_active or settings.demo_mode

    @property
    def is_demo_mode(self) -> bool:
        return bool(settings.demo_mode or self._is_demo_active or (self.user_token and self.user_token.startswith("demo_")))

    @property
    def has_saved_live_token(self) -> bool:
        return bool(self.saved_live_token and not self.saved_live_token.startswith("demo_"))

    def _get_headers(self) -> Dict[str, str]:
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "eero-ios/3.47.0",
        }
        if self.user_token:
            headers["Cookie"] = f"s={self.user_token}"
        return headers

    def _get_cookies(self) -> Dict[str, str]:
        if self.user_token:
            return {"s": self.user_token}
        return {}

    # =========================================================================
    # AUTENTICAZIONE EERO API (2FA OTP)
    # =========================================================================
    async def request_login_code(self, identifier: str) -> Dict[str, Any]:
        """Invia la richiesta per ricevere l'OTP a 6 cifre via SMS o Email."""
        if settings.demo_mode:
            self.user_token = "demo_temp_unverified_token"
            return {"status": "success", "message": tr("eero.demo_otp_sent"), "login": identifier}

        async with self._client_session() as client:
            resp = await client.post(
                f"{EERO_API_BASE}/login",
                json={"login": identifier.strip()},
                headers=self._get_headers()
            )
            if resp.status_code != 200:
                error_msg = resp.text
                try:
                    error_msg = resp.json().get("error", resp.text)
                except Exception:
                    pass
                raise ValueError(tr("eero.login_request_failed", status=resp.status_code, error=error_msg))

            data = resp.json().get("data", {})
            self.user_token = data.get("user_token")
            return {"status": "success", "user_token": self.user_token, "login": identifier}

    async def verify_login_code(self, code: str, user_token: Optional[str] = None) -> Dict[str, Any]:
        """Verifica il codice OTP e ottiene il session token definitivo."""
        if user_token:
            self.user_token = user_token

        if settings.demo_mode or self.user_token == "demo_temp_unverified_token":
            if code.strip() in ("123456", "000000", "DEMO", "demo"):
                self.user_token = "demo_verified_master_token"
                self.current_network_id = "network_demo_mesh_01"
                self.account_info = {"name": "Demo Administrator", "email": "admin@demo-eero.lan"}
                self.save_session()
                return {"status": "success", "message": tr("eero.demo_auth_success"), "network_id": self.current_network_id}
            else:
                raise ValueError(tr("eero.demo_otp_invalid"))

        if not self.user_token:
            raise ValueError(tr("eero.no_login_pending"))

        async with self._client_session() as client:
            resp = await client.post(
                f"{EERO_API_BASE}/login/verify",
                json={"code": code.strip()},
                headers=self._get_headers(),
                cookies=self._get_cookies()
            )
            if resp.status_code != 200:
                error_msg = resp.text
                try:
                    error_msg = resp.json().get("error", resp.text)
                except Exception:
                    pass
                raise ValueError(tr("eero.otp_verification_failed", error=error_msg))

            data = resp.json().get("data", {})
            if "user_token" in data:
                self.user_token = data["user_token"]
                self.saved_live_token = data["user_token"]
                self._is_demo_active = False

            # Salvataggio sessione definitiva e fetch rete
            account = await self.fetch_account_info()
            self.saved_live_network_id = self.current_network_id
            self.saved_live_account_info = account
            self.saved_live_networks = list(self.available_networks)
            self.save_session()
            return {"status": "success", "account": account}

    async def fetch_account_info(self) -> Dict[str, Any]:
        """Recupera le informazioni dell'account e tutte le reti disponibili (Issue #22), preservando la rete attiva."""
        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            return self._get_demo_account()

        async with self._client_session() as client:
            resp = await client.get(f"{EERO_API_BASE}/account", headers=self._get_headers())
            if resp.status_code != 200:
                resp = await client.get(f"{EERO_API_BASE}/user", headers=self._get_headers())

            if resp.status_code != 200:
                log_event(logger, logging.ERROR, "log_eero.account_info_fetch_failed", status=resp.status_code, response=resp.text)
                return self.account_info or {}

            data = resp.json().get("data", {})
            self.account_info = data

            # 1. Parsing delle reti da account/user (supporta reti proprietarie, singole, condivise e admin - Issue #69)
            raw_networks = []
            for net_key in ("networks", "network", "shared_networks", "guest_networks", "admin_networks"):
                net_val = data.get(net_key)
                if isinstance(net_val, dict):
                    cand = net_val.get("data") or net_val.get("networks") or net_val.get("items")
                    if isinstance(cand, list):
                        raw_networks.extend(cand)
                    elif "url" in net_val or "id" in net_val or "name" in net_val:
                        raw_networks.append(net_val)
                    else:
                        # Gestione dizionario indicizzato per ID rete
                        for v in net_val.values():
                            if isinstance(v, dict) and ("url" in v or "id" in v or "name" in v):
                                raw_networks.append(v)
                            elif isinstance(v, str) and ("/networks/" in v or v.isdigit()):
                                raw_networks.append(v)
                elif isinstance(net_val, list):
                    raw_networks.extend(net_val)
                elif isinstance(net_val, (str, int)) and net_val:
                    raw_networks.append(str(net_val))

            # 2. Fallback per account con sole reti condivise/admin o endpoint dedicato: /2.2/networks
            if not raw_networks:
                try:
                    net_resp = await client.get(f"{EERO_API_BASE}/networks", headers=self._get_headers())
                    if net_resp.status_code == 200:
                        payload = net_resp.json()
                        if isinstance(payload, list):
                            raw_networks.extend(payload)
                        elif isinstance(payload, dict):
                            cand = payload.get("data") or payload.get("networks") or payload.get("items")
                            if isinstance(cand, list):
                                raw_networks.extend(cand)
                            elif "url" in payload or "id" in payload:
                                raw_networks.append(payload)
                            else:
                                for v in payload.values():
                                    if isinstance(v, dict) and ("url" in v or "id" in v or "name" in v):
                                        raw_networks.append(v)
                                    elif isinstance(v, list):
                                        raw_networks.extend(v)
                except Exception as e:
                    log_event(logger, logging.WARNING, "log_eero.networks_fallback_failed", error=str(e))

            # 3. Normalizzazione lista reti disponibili (Multi-Network Fleet Management - Issue #22, Issue #69)
            parsed_networks = []
            for item in raw_networks:
                if isinstance(item, dict):
                    net_url = str(item.get("url") or "")
                    net_id = str(item.get("id") or "")
                    if not net_id and "/" in net_url:
                        net_id = net_url.split("/")[-1]
                    net_name = item.get("name") or item.get("nickname") or (f"eero Network ({net_id})" if net_id else "eero Network")
                    role = item.get("role") or ("admin" if "shared" in net_url.lower() or "guest" in net_url.lower() else "owner")
                    if net_id and not any(x["id"] == net_id for x in parsed_networks):
                        parsed_networks.append({
                            "id": net_id,
                            "name": net_name,
                            "url": net_url or f"/2.2/networks/{net_id}",
                            "role": role,
                        })
                elif isinstance(item, (str, int)):
                    str_item = str(item).strip()
                    net_id = str_item.split("/")[-1] if "/" in str_item else str_item
                    if net_id and not any(x["id"] == net_id for x in parsed_networks):
                        parsed_networks.append({
                            "id": net_id,
                            "name": f"eero Network ({net_id})",
                            "url": str_item if "/" in str_item else f"/2.2/networks/{net_id}",
                            "role": "owner",
                        })

            # 4. Fallback configurazione: se nessuna rete è stata rilevata dall'account, usa EERO_NETWORK_ID da .env/settings (Issue #69)
            env_net_id = (settings.eero_network_id or "").strip()
            if not parsed_networks and env_net_id:
                log_event(logger, logging.INFO, "log_eero.network_env_fallback", network_id=env_net_id)
                parsed_networks.append({
                    "id": env_net_id,
                    "name": f"eero Network ({env_net_id})",
                    "url": f"/2.2/networks/{env_net_id}",
                    "role": "owner",
                })

            if parsed_networks:
                self.available_networks = parsed_networks
                # Risoluzione network ID attivo:
                # - Se c'è settings.eero_network_id in .env ed è presente, priorità a quello
                # - Se self.current_network_id è già impostato ed esiste tra le reti disponibili, MANTIENILO! (Issue #22 bug fix)
                # - Altrimenti fallback alla prima rete disponibile
                known_ids = [x["id"] for x in parsed_networks]

                if env_net_id and env_net_id in known_ids:
                    self.current_network_id = env_net_id
                elif self.current_network_id and self.current_network_id in known_ids:
                    # Preserva la rete già selezionata dall'utente!
                    pass
                else:
                    self.current_network_id = parsed_networks[0]["id"]

                for n in self.available_networks:
                    n["is_active"] = (n["id"] == self.current_network_id)
            else:
                self.available_networks = []
                self.current_network_id = None
                log_event(logger, logging.WARNING, "log_eero.no_networks_found")

            log_event(logger, logging.INFO, "log_eero.network_resolved", network_id=self.current_network_id, count=len(self.available_networks))
            self.save_session()
            return data

    # =========================================================================
    # NORMALIZZAZIONE DATI EERO API
    # =========================================================================
    def _normalize_network_details(self, raw: Dict[str, Any]) -> Dict[str, Any]:
        data = dict(raw)
        
        # IP Pubblico / WAN IP (Issue #56: nessun placeholder fittizio 0.0.0.0 né fallback a gateway_ip LAN)
        lease_dhcp = ((data.get("lease") or {}).get("dhcp") or {}) if isinstance(data.get("lease"), dict) else {}
        pub_ip = (
            data.get("public_ip") or 
            data.get("wan_ip") or 
            (data.get("ip_settings") or {}).get("public_ip") or 
            (lease_dhcp.get("ip") if isinstance(lease_dhcp, dict) else None) or
            None
        )
        if pub_ip:
            pub_ip_str = str(pub_ip).strip()
            data["public_ip"] = pub_ip_str if pub_ip_str not in ("0.0.0.0", "None", "") else None
        else:
            data["public_ip"] = None

        # Cloud-observed external IP for this specific network (Issue #115: works per-network even behind Double NAT)
        geo_ip_obj = raw.get("geo_ip") if isinstance(raw.get("geo_ip"), dict) else {}
        cloud_pub_ip = None
        for cand in (raw.get("ip"), geo_ip_obj.get("ip"), geo_ip_obj.get("address"), raw.get("external_ip")):
            if not cand:
                continue
            cand_str = str(cand).strip()
            try:
                ip_obj = ipaddress.ip_address(cand_str)
                if ip_obj.is_global and not (ip_obj.version == 4 and ip_obj in ipaddress.ip_network("100.64.0.0/10")):
                    cloud_pub_ip = cand_str
                    break
            except ValueError:
                continue
        data["cloud_public_ip"] = cloud_pub_ip

        # Gateway IP & Gateway Network Metadata (Issue #56: nessun default 192.168.4.1 hardcoded)
        gw_ip = (
            data.get("gateway_ip") or 
            (data.get("ip_settings") or {}).get("ip") or 
            None
        )
        if gw_ip:
            gw_ip_str = str(gw_ip).strip()
            data["gateway_ip"] = gw_ip_str if gw_ip_str not in ("None", "") else None
        else:
            data["gateway_ip"] = None

        gw_raw = raw.get("gateway")
        gw_id = ""
        gw_url = ""
        gw_name = raw.get("gateway_name") or ""
        
        if isinstance(gw_raw, dict):
            gw_url = str(gw_raw.get("url") or "")
            gw_id = str(gw_raw.get("id") or (gw_url.split("/")[-1] if "/" in gw_url else ""))
            gw_name = gw_name or gw_raw.get("name") or gw_raw.get("location") or ""
        elif isinstance(gw_raw, str):
            gw_str = gw_raw.strip()
            if "/" in gw_str:
                gw_url = gw_str
                gw_id = gw_str.split("/")[-1]
            elif gw_str.isdigit() or len(gw_str) >= 6:
                gw_id = gw_str
            elif gw_str and not re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", gw_str):
                gw_name = gw_name or gw_str
        
        if gw_id:
            data["gateway_eero_id"] = gw_id
            self.current_gateway_id = str(gw_id)
        if gw_url:
            data["gateway_eero_url"] = gw_url
            self.current_gateway_url = str(gw_url)
        if gw_name:
            data["gateway_name"] = gw_name
            self.current_gateway_name = str(gw_name)
        if data.get("gateway_ip"):
            self.current_gateway_ip = str(data.get("gateway_ip"))

        # Netmask / Subnet LAN (Issue #72)
        netmask = (
            (data.get("ip_settings") or {}).get("netmask") or 
            (data.get("ip_settings") or {}).get("mask") or
            (data.get("dhcp") or {}).get("netmask") or 
            (data.get("dhcp") or {}).get("mask") or
            None
        )
        if netmask:
            self.current_gateway_netmask = str(netmask).strip()
            data["gateway_netmask"] = self.current_gateway_netmask

        # ISP
        data["isp"] = (
            data.get("isp") or 
            data.get("isp_name") or 
            (data.get("speed") or {}).get("isp") or 
            (data.get("geo_ip") or {}).get("isp") or 
            ""
        )

        # Stato Connessione WAN: SEMPRE online quando la rete risponde
        data["status"] = "online"

        # Rilevamento Bridge Mode (Issue #115 follow-up: in Bridge Mode le eero non assegnano DHCP né DNS)
        conn_obj = raw.get("connection") if isinstance(raw.get("connection"), dict) else {}
        dhcp_obj = raw.get("dhcp") if isinstance(raw.get("dhcp"), dict) else {}
        dns_obj = raw.get("dns") if isinstance(raw.get("dns"), dict) else {}
        conn_mode = str(conn_obj.get("mode") or raw.get("connection_mode") or raw.get("network_mode") or "").strip().lower()
        dhcp_mode = str(dhcp_obj.get("mode") or raw.get("dhcp_mode") or "").strip().lower()
        dns_top_mode = str(dns_obj.get("mode") or "").strip().lower()
        is_bridge_mode = (
            "bridge" in conn_mode
            or "bridge" in dhcp_mode
            or dns_top_mode in ("bridge", "bridged")
            or raw.get("bridge_mode") is True
            or raw.get("bridged") is True
        )
        data["is_bridge_mode"] = bool(is_bridge_mode)

        # DNS Servers (Supporta array, dizionario {'ips': [...]}, {'custom': {'nameservers': [...]}}, stringhe e liste annidate - Issue #30)
        # Nota: quando la rete è in Bridge Mode (o dns.mode è 'automatic'/'isp'), eero conserva in dns.custom i vecchi
        # server configurati in passato; non vanno esposti perché non sono attivi sulla rete.
        clean_dns = []
        if not is_bridge_mode:
            dns_candidates = []
            for candidate in [
                data.get("dns"),
                data.get("dns_servers"),
                data.get("dns_nameservers"),
                data.get("wan_dns"),
                dhcp_obj.get("dns") if dhcp_obj else None,
            ]:
                if candidate:
                    dns_candidates.append(candidate)

            extracted_ips = []

            def _collect_ips(val):
                if not val:
                    return
                if isinstance(val, str):
                    found_ips = re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", val)
                    if found_ips:
                        extracted_ips.extend(found_ips)
                    else:
                        val_strip = val.strip()
                        if val_strip and not val_strip.startswith(("{", "[")):
                            extracted_ips.append(val_strip)
                elif isinstance(val, list):
                    for item in val:
                        _collect_ips(item)
                elif isinstance(val, dict):
                    val_mode = str(val.get("mode") or "").strip().lower()
                    custom_sub = val.get("custom")
                    custom_inactive = (
                        val_mode in ("automatic", "auto", "isp", "default", "bridge", "bridged")
                        or (isinstance(custom_sub, dict) and (custom_sub.get("enabled") is False or custom_sub.get("active") is False))
                    )
                    priority_keys = (
                        ["parent", "upstream", "isp", "wan", "nameservers", "ips", "servers", "primary", "secondary", "dns"]
                        if custom_inactive
                        else ["custom", "nameservers", "ips", "servers", "primary", "secondary", "parent", "dns"]
                    )
                    for k in priority_keys:
                        if k in val and val[k]:
                            _collect_ips(val[k])
                    # Se ancora nulla, ispeziona ricorsivamente gli altri campi escludendo flag non-IP e custom inattivi
                    if not any(re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", str(x).strip()) for x in extracted_ips):
                        skip_keys = {"parental", "zscaler", "caching", "mode", "policy", "block_malware"}
                        if custom_inactive:
                            skip_keys.add("custom")
                        for k, v in val.items():
                            if k not in skip_keys:
                                _collect_ips(v)

            for cand_item in dns_candidates:
                _collect_ips(cand_item)

            for ip_str in extracted_ips:
                ip_clean = str(ip_str).strip().strip("'\"")
                if ip_clean and re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", ip_clean):
                    try:
                        octets = [int(o) for o in ip_clean.split(".")]
                        if len(octets) == 4 and all(0 <= o <= 255 for o in octets):
                            if ip_clean not in clean_dns:
                                clean_dns.append(ip_clean)
                    except Exception:
                        pass

            if not clean_dns:
                gw_fallback = data.get("gateway_ip")
                if gw_fallback:
                    clean_dns = [gw_fallback]

        data["dns_servers"] = clean_dns

        # Speed test
        if "speed" in data and isinstance(data["speed"], dict):
            sp = data["speed"]
            # Nessun valore predefinito: senza misura eero (es. speed test mai eseguito) i valori restano 0
            # (un ping non fornito da eero vale quindi 0 ms, come gli altri campi assenti)
            down = (sp.get("down") or {}).get("value") if isinstance(sp.get("down"), dict) else sp.get("down_mbps")
            up = (sp.get("up") or {}).get("value") if isinstance(sp.get("up"), dict) else sp.get("up_mbps")
            ping = sp.get("ping_ms") or sp.get("latency")
            data["speedtest"] = {
                "download_mbps": round(float(down or 0), 1),
                "upload_mbps": round(float(up or 0), 1),
                "ping_ms": round(float(ping or 0), 1),
                # None se eero non ha una data: un orario inventato (now) farebbe credere a speedtest_service che il test sia finito
                "timestamp": sp.get("date") or sp.get("timestamp")
            }
        return data

    def _is_gateway_node(self, node: Dict[str, Any]) -> bool:
        """Verifica accuratamente se un nodo è il Primary Gateway escludendo falsi positivi da stringhe URL/IP (Issue #19 & Issue #105)."""
        if node.get("is_gateway") is True or node.get("is_primary_node") is True:
            return True
        if node.get("is_gateway") is False and "gateway" not in node:
            return False

        raw_gw = node.get("gateway")
        
        # 1. Booleano diretto
        if isinstance(raw_gw, bool):
            return raw_gw
            
        node_url = str(node.get("url") or "").strip()
        node_id = str(node.get("id") or "").strip()
        node_serial = str(node.get("serial") or "").strip()
        node_ip = str(node.get("ip_address") or node.get("ip") or "").strip()

        # Check contro Gateway registrato a livello di rete (/2.2/networks/{id} - Issue #26)
        gw_cached_id = getattr(self, "current_gateway_id", None)
        gw_cached_url = getattr(self, "current_gateway_url", None)
        gw_cached_ip = getattr(self, "current_gateway_ip", None)

        if gw_cached_id and node_id and str(node_id) == str(gw_cached_id):
            return True
        if gw_cached_url and node_url and (node_url == gw_cached_url or node_url.endswith(gw_cached_url) or gw_cached_url.endswith(node_url)):
            return True
        if gw_cached_ip and node_ip and node_ip == gw_cached_ip:
            return True

        # 2. Stringa (URL risorsa, ID numerico, stringa booleana o IP)
        if isinstance(raw_gw, str):
            gw_s = raw_gw.strip()
            if gw_s.lower() in ("true", "1", "yes"):
                return True
            if gw_s.lower() in ("false", "0", "no", "none", "null", ""):
                return False
            
            # Se la stringa corrisponde esattamente agli identificatori di QUESTO nodo
            # Confronto per segmento di percorso: il gateway "10" non corrisponde a "/2.2/eeros/110"
            if node_url and (gw_s == node_url or gw_s.endswith(node_url) or node_url.endswith("/" + gw_s.lstrip("/"))):
                return True
            if node_id and (gw_s == node_id or gw_s.split("/")[-1] == node_id):
                return True
            if node_serial and gw_s.lower() == node_serial.lower():
                return True
            
            # Se gw_s è un URL o ID che punta a un ALTRO nodo (es. "/2.2/eeros/104" su nodo 101), questo nodo è un beacon foglia
            if "/eeros/" in gw_s or (node_id and gw_s != node_id and (gw_s.isdigit() or len(gw_s) >= 6)):
                return False
            
            # Se gw_s è un indirizzo IP (es. gateway router di subnet "192.168.1.1")
            if re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", gw_s):
                if node_ip and node_ip == gw_s:
                    return True
                return False

        # 3. Dizionario (es. {"url": "/2.2/eeros/104"})
        if isinstance(raw_gw, dict):
            gw_u = str(raw_gw.get("url") or raw_gw.get("id") or "").strip()
            if gw_u and (gw_u == node_url or gw_u == node_id or (node_url and gw_u.endswith(node_url))):
                return True
            return False

        # 4. Controllo esplicito su ruolo/tipo nodo
        role = str(node.get("role") or node.get("type") or node.get("node_type") or "").lower()
        if role in ("gateway", "primary", "root", "router"):
            return True

        return False

    def _get_lan_network(self) -> Optional[ipaddress.IPv4Network]:
        """Restituisce l'oggetto IPv4Network per la subnet LAN eero se nota, altrimenti None (Issue #72)."""
        gw_ip = getattr(self, "current_gateway_ip", None)
        if not gw_ip:
            return None
        gw_mask = getattr(self, "current_gateway_netmask", None)
        try:
            if gw_mask:
                return ipaddress.IPv4Network(f"{gw_ip}/{gw_mask}", strict=False)
            octets = [int(x) for x in gw_ip.split(".")]
            if len(octets) == 4:
                if octets[0] == 192 and octets[1] == 168:
                    if octets[2] in (4, 5, 6, 7):
                        return ipaddress.IPv4Network(f"{octets[0]}.{octets[1]}.4.0/22", strict=False)
                    return ipaddress.IPv4Network(f"{octets[0]}.{octets[1]}.{octets[2]}.0/24", strict=False)
                elif octets[0] == 10:
                    return ipaddress.IPv4Network(f"10.{octets[1]}.{octets[2]}.0/24", strict=False)
                elif octets[0] == 172 and 16 <= octets[1] <= 31:
                    return ipaddress.IPv4Network(f"172.{octets[1]}.{octets[2]}.0/24", strict=False)
        except Exception:
            pass
        return None

    @staticmethod
    def _sort_ipv4_candidates(candidates: List[str], lan_net: Optional[ipaddress.IPv4Network] = None) -> List[str]:
        """Ordina i candidati IPv4 dando priorità alla LAN fisica e deprioritizzando bridge virtuali Docker/Podman (Issue #72)."""
        def _score(ip_str: str) -> Tuple[int, int]:
            try:
                ip_obj = ipaddress.IPv4Address(ip_str.strip())
            except Exception:
                return (99, 0)

            if ip_obj.is_loopback or ip_obj.is_link_local:
                return (90, int(ip_obj))

            octets = ip_str.strip().split(".")
            ends_in_one = (octets[-1] == "1")

            # Verifica subnet LAN eero se nota
            if lan_net is not None:
                try:
                    if ip_obj in lan_net:
                        return (1 if ends_in_one else 0, int(ip_obj))
                except Exception:
                    pass

            # Rilevamento bridge container tipici (Docker 172.17-31.x.x, Podman 10.88-89.x.x, K8s 10.244/10.42/10.96)
            is_container_bridge = False
            first, second = int(octets[0]), int(octets[1])
            if first == 172 and 17 <= second <= 31:
                is_container_bridge = True
            elif first == 10 and second in (88, 89, 244, 42, 96):
                is_container_bridge = True

            if is_container_bridge or (ends_in_one and (first == 172 or first == 10)):
                return (4, int(ip_obj))

            if ip_obj.is_private:
                return (3 if ends_in_one else 2, int(ip_obj))

            return (5, int(ip_obj))

        return sorted(candidates, key=_score)

    def _normalize_eero_node(self, n: Dict[str, Any]) -> Dict[str, Any]:
        node = dict(n)

        # Rilevamento dello stato operativo reale del nodo eero Mesh (Issue #34)
        raw_status = str(node.get("status") or "").strip().lower()
        raw_state = str(node.get("state") or "").strip().upper()
        heartbeat_ok = node.get("heartbeat_ok")
        connected_prop = node.get("connected")

        node["state"] = raw_state
        node["heartbeat_ok"] = heartbeat_ok

        if raw_state == "REBOOTING" or raw_status == "rebooting":
            node["status"] = "rebooting"
        elif (
            connected_prop is False or
            heartbeat_ok is False or
            raw_status in ("red", "offline", "disconnected") or
            raw_state in ("OFFLINE", "DISCONNECTED", "UNREACHABLE")
        ):
            node["status"] = "offline"
        elif (
            raw_status in ("green", "online") or
            raw_state == "ONLINE" or
            heartbeat_ok is True or
            connected_prop is True
        ):
            node["status"] = "online"
        elif raw_status == "yellow" and heartbeat_ok is not False:
            node["status"] = "online"
        else:
            # Fallback per fixture di test minimali prive di telemetria
            node["status"] = "online"

        # Name / Location / Model
        node["name"] = node.get("location") or node.get("name") or node.get("nickname") or node.get("model") or tr("eero.node_name_fallback")
        node["model"] = node.get("model") or node.get("model_number") or node.get("product_name") or "eero"

        # IP address
        node["ip"] = (
            node.get("ip_address") or 
            node.get("ip") or 
            (node.get("interface") or {}).get("ip") or 
            node.get("ipv4") or 
            ""
        )

        # Primary Node in Bridge Mode (Issue #105 & Issue #129)
        node["is_primary_node"] = bool(
            node.get("is_primary_node") is True or
            node.get("isPrimaryNode") is True or
            node.get("is_primary") is True or
            node.get("isPrimary") is True or
            node.get("primary") is True
        )

        # Gateway (Issue #19 fix: non fare casting booleano indiscriminato su stringhe URL)
        node["is_gateway"] = self._is_gateway_node(node)

        # Backhaul & Inter-node Link
        conn_info = node.get("connectivity") if isinstance(node.get("connectivity"), dict) else {}
        iface_info = node.get("interface") if isinstance(node.get("interface"), dict) else {}
        w_details = node.get("wireless_details") if isinstance(node.get("wireless_details"), dict) else {}
        mesh_info = (
            node.get("mesh") if isinstance(node.get("mesh"), dict)
            else (node.get("mesh_quality") if isinstance(node.get("mesh_quality"), dict)
            else (node.get("mesh_connection") if isinstance(node.get("mesh_connection"), dict) else {}))
        )

        raw_channel = (
            node.get("channel") if node.get("channel") is not None 
            else (conn_info.get("channel") if conn_info.get("channel") is not None 
            else (iface_info.get("channel") if iface_info.get("channel") is not None 
            else (w_details.get("channel") if w_details.get("channel") is not None 
            else mesh_info.get("channel"))))
        )
        channel = 0
        if raw_channel is not None:
            try:
                channel = int(raw_channel)
            except Exception:
                channel = 0

        raw_freq = (
            conn_info.get("frequency") or 
            node.get("frequency") or 
            iface_info.get("frequency") or 
            node.get("wireless_frequency") or 
            w_details.get("frequency") or 
            mesh_info.get("frequency") or 
            ""
        )
        freq_num = 0
        if raw_freq:
            try:
                freq_num = int(float(str(raw_freq).replace("mhz", "").replace("ghz", "").strip()))
            except Exception:
                freq_num = 0

        raw_band = (
            node.get("wireless_band") or 
            node.get("band") or 
            conn_info.get("band") or 
            conn_info.get("wireless_band") or 
            conn_info.get("frequency") or 
            iface_info.get("band") or 
            iface_info.get("frequency") or 
            w_details.get("band") or 
            w_details.get("wireless_band") or 
            mesh_info.get("band") or 
            mesh_info.get("wireless_band") or 
            ""
        )
        band_str = str(raw_band).lower().replace("ghz", "").replace(" ", "").strip()

        phy_type = str(
            conn_info.get("phy_type") or 
            node.get("phy_type") or 
            iface_info.get("phy_type") or 
            w_details.get("phy_type") or 
            mesh_info.get("phy_type") or 
            ""
        ).upper()
        chan_width = str(
            conn_info.get("channel_width") or 
            node.get("channel_width") or 
            w_details.get("channel_width") or 
            mesh_info.get("channel_width") or 
            ""
        ).upper()
        model_str = str(
            node.get("model") or 
            node.get("model_number") or 
            node.get("product_name") or 
            ""
        ).lower()

        # Signal / RSSI
        signal_str = ""
        raw_rssi = (
            node.get("signal_rssi") or 
            node.get("rssi") or 
            conn_info.get("signal") or 
            conn_info.get("rssi") or 
            conn_info.get("signal_strength") or 
            conn_info.get("signal_rssi") or 
            conn_info.get("bars") or
            conn_info.get("score") or
            conn_info.get("rx_rssi") or
            conn_info.get("signal_dbm") or
            iface_info.get("rssi") or 
            iface_info.get("signal") or 
            iface_info.get("rx_rssi") or
            node.get("signal") or
            node.get("mesh_rssi") or
            node.get("mesh_quality") or
            node.get("rx_rssi") or
            node.get("signal_dbm") or
            (node.get("wireless_details") if isinstance(node.get("wireless_details"), dict) else {}).get("rssi") or
            (node.get("wireless_details") if isinstance(node.get("wireless_details"), dict) else {}).get("rx_rssi")
        )
        if isinstance(raw_rssi, dict):
            raw_rssi = (
                raw_rssi.get("rx_rssi") or 
                raw_rssi.get("rssi") or 
                raw_rssi.get("signal_dbm") or 
                raw_rssi.get("score") or 
                raw_rssi.get("signal")
            )

        if raw_rssi is not None:
            cleaned_rssi = str(raw_rssi).replace("dBm", "").replace("dbm", "").strip()
            if cleaned_rssi.startswith("-") or cleaned_rssi.lstrip("-").isdigit():
                try:
                    rssi_num = int(cleaned_rssi)
                    signal_str = f" / {rssi_num} dBm"
                    node["signal_rssi"] = rssi_num
                except Exception:
                    signal_str = f" / {cleaned_rssi} dBm"
                    node["signal_rssi"] = cleaned_rssi
            elif cleaned_rssi:
                signal_str = f" / {cleaned_rssi}"
                node["signal_rssi"] = cleaned_rssi

        # In eero API:
        # - node.get("gateway") is True for the primary router connected to modem/WAN
        # - node.get("wired") is True for beacon nodes connected via Ethernet backhaul cable to the gateway
        # - node.get("wired") is False for wireless mesh nodes (even if a client PC or switch is plugged into their LAN port!)
        is_gateway = node["is_gateway"]
        raw_wired = node.get("wired")
        node["raw_wired"] = raw_wired
        
        if is_gateway:
            is_wired = True
        elif raw_wired is False or node.get("wireless") is True or node.get("connection_type") == "wireless":
            is_wired = False
        elif raw_wired is True or node.get("connection_type") == "wired":
            is_wired = True
        else:
            is_wired = False

        # Check node ports for ethernet backhaul speed (Point 5 & Issue #14)
        active_port_speeds = []
        port_details = []
        wan_port_speed_mbps = 0
        neighbour_port_speed_mbps = 0

        def _process_node_port(p_entry: Any):
            nonlocal wan_port_speed_mbps, neighbour_port_speed_mbps
            if isinstance(p_entry, dict):
                p_speed = str(
                    p_entry.get("speed") or 
                    p_entry.get("rate") or 
                    p_entry.get("link_speed") or 
                    p_entry.get("negotiated_speed") or 
                    ""
                ).strip()
                p_carrier = (
                    p_entry.get("has_carrier") if p_entry.get("has_carrier") is not None 
                    else (p_entry.get("hasCarrier") if p_entry.get("hasCarrier") is not None 
                    else (p_entry.get("connected") if p_entry.get("connected") is not None 
                    else (p_entry.get("carrier") if p_entry.get("carrier") is not None 
                    else p_entry.get("link"))))
                )
                p_num = (
                    p_entry.get("port") or 
                    p_entry.get("port_number") or 
                    p_entry.get("interface_number") or 
                    p_entry.get("interfaceNumber") or 
                    p_entry.get("index") or 
                    p_entry.get("port_name")
                )
                is_wan = bool(
                    p_entry.get("isWanPort") or 
                    p_entry.get("is_wan_port") or 
                    p_entry.get("is_wan") or 
                    p_entry.get("wan") or 
                    str(p_entry.get("role") or "").lower() == "wan" or
                    str(p_entry.get("type") or "").lower() == "wan"
                )
                has_neighbour = bool(
                    p_entry.get("neighbour") or 
                    p_entry.get("neighbor") or 
                    p_entry.get("peer")
                )
                
                speed_mbps = parse_speed_mbps(p_speed)
                if speed_mbps > 0 or p_speed:
                    if p_carrier is True or p_carrier is None or p_carrier == "up":
                        active_port_speeds.append(p_speed)
                        if p_num is not None:
                            wan_label = " (WAN)" if is_wan else ""
                            port_details.append(f"Port {p_num}{wan_label}: {p_speed}")
                        if is_wan:
                            node["has_wan_port"] = True
                            lldp_list = p_entry.get("lldpInfo") or p_entry.get("lldp_info") or []
                            if isinstance(lldp_list, dict):
                                lldp_list = [lldp_list]
                            if isinstance(lldp_list, list) and any(
                                isinstance(li, dict)
                                and str(li.get("systemName") or li.get("system_name") or "").strip().lower() not in ("", "eero")
                                for li in lldp_list
                            ):
                                node["has_upstream_wan_lldp"] = True
                            if speed_mbps > 0 and wan_port_speed_mbps == 0:
                                wan_port_speed_mbps = speed_mbps
                        if has_neighbour and speed_mbps > 0 and neighbour_port_speed_mbps == 0:
                            neighbour_port_speed_mbps = speed_mbps
            elif isinstance(p_entry, (str, int)):
                s_mbps = parse_speed_mbps(p_entry)
                if s_mbps > 0:
                    active_port_speeds.append(str(p_entry))

        # 1. Parse ethernet_status object (e.g. ethernet_status.statuses[].speed)
        eth_status = node.get("ethernet_status")
        if isinstance(eth_status, dict):
            statuses = (
                eth_status.get("statuses") or 
                eth_status.get("status") or 
                eth_status.get("ports") or 
                eth_status.get("interfaces") or 
                []
            )
            if isinstance(statuses, list):
                for st in statuses:
                    _process_node_port(st)
            elif isinstance(statuses, dict):
                for st in statuses.values():
                    _process_node_port(st)
        elif isinstance(eth_status, list):
            for st in eth_status:
                _process_node_port(st)

        # 2. Parse ethernet_ports / ports / interfaces
        ports_list = (
            node.get("ethernet_ports") or 
            node.get("ports") or 
            node.get("interfaces") or 
            (conn_info.get("ports") if isinstance(conn_info, dict) else None)
        )
        if isinstance(ports_list, list):
            for p in ports_list:
                _process_node_port(p)

        if port_details:
            node["ethernet_ports_details"] = port_details

        # Backhaul Speed Resolution (WAN/upstream backhaul port priority over client LAN ports)
        backhaul_mbps = 0
        if wan_port_speed_mbps > 0:
            backhaul_mbps = wan_port_speed_mbps
        elif neighbour_port_speed_mbps > 0:
            backhaul_mbps = neighbour_port_speed_mbps
        else:
            candidate_speeds = [parse_speed_mbps(s) for s in active_port_speeds]
            if node.get("ethernet_speed"):
                candidate_speeds.append(parse_speed_mbps(node.get("ethernet_speed")))
            candidate_speeds = [s for s in candidate_speeds if s > 0]
            if candidate_speeds:
                backhaul_mbps = candidate_speeds[0] if len(candidate_speeds) == 1 else max(candidate_speeds)

        if is_gateway:
            node["wired"] = True
            node["backhaul_type"] = "Gateway (WAN)"
        elif is_wired:
            node["wired"] = True
            spd_fmt = format_speed_mbps(backhaul_mbps)
            if spd_fmt:
                node["backhaul_type"] = f"Ethernet ({spd_fmt})"
            else:
                node["backhaul_type"] = "Ethernet (Wired)"
        else:
            node["wired"] = False

            # Wi-Fi 6E & Wi-Fi 7 (6 GHz) Wireless Backhaul Detection
            # - Frequency in MHz: 5900 - 7200 MHz
            # - Band string: "6", "6.0", "6g", "6ghz", or contains "6ghz" / "6 ghz"
            # - Channels:
            #   * Channels > 177 up to 233 only exist in 6 GHz band
            #   * 6 GHz Preferred Scanning Channels (PSC): 37, 53, 69, 85, 101, 117, 133, 181, 197, 213, 229
            #   * Odd channel numbers between 15 and 147 (2.4 GHz stops at 14 and 5 GHz channels 36-144 are even,
            #     but the 5 GHz UNII-3 channels 149-177 are odd too, so they are NOT a 6 GHz hint)
            # - Channel width: 320 MHz (Wi-Fi 7 exclusive to 6 GHz)
            # - PHY type EHT is NOT a 6 GHz hint: Wi-Fi 7 also runs on 5 GHz and 2.4 GHz
            is_6ghz_link = (
                (freq_num >= 5900 and freq_num <= 7200) or
                band_str in ("6", "6.0", "6g", "6ghz") or
                "6g" in band_str or
                "6ghz" in str(raw_band).lower() or
                "6 ghz" in str(raw_band).lower() or
                (177 < channel <= 233) or
                (channel in (37, 53, 69, 85, 101, 117, 133, 181, 197, 213, 229)) or
                (channel % 2 != 0 and 15 <= channel < 149) or
                "320" in chan_width
            )

            is_24ghz_link = (
                not is_6ghz_link and (
                    (freq_num >= 2400 and freq_num <= 2500) or
                    band_str in ("2.4", "2", "2g", "2ghz") or
                    "2.4" in band_str or
                    "2.4ghz" in str(raw_band).lower() or
                    "2.4 ghz" in str(raw_band).lower() or
                    (1 <= channel <= 14)
                )
            )

            is_5ghz_link = (
                not is_6ghz_link and not is_24ghz_link and (
                    (freq_num >= 5000 and freq_num < 5900) or
                    band_str in ("5", "5.0", "5.8", "5g", "5ghz") or
                    "5g" in band_str or
                    "5ghz" in str(raw_band).lower() or
                    "5 ghz" in str(raw_band).lower() or
                    (36 <= channel <= 177 and (channel % 2 == 0 or channel >= 149))
                )
            )

            # Hardware capability fallback:
            # On eero Pro 6E (K010001/S010001) and eero Max 7 (T010001), TrueMesh operates and prioritizes
            # the dedicated 6 GHz radio as the primary inter-node wireless mesh backhaul.
            is_6e_or_7_hardware = any(m in model_str for m in ("pro 6e", "max 7", "outdoor 7", "k010001", "s010001", "t010001"))

            if is_6ghz_link:
                node["backhaul_type"] = f"Wireless Mesh (6 GHz{signal_str})"
            elif is_24ghz_link:
                node["backhaul_type"] = f"Wireless Mesh (2.4 GHz{signal_str})"
            elif is_5ghz_link:
                node["backhaul_type"] = f"Wireless Mesh (5 GHz{signal_str})"
            # Nessun canale né frequenza: stima dal modello (Issue #56: trasparenza sulle bande dedotte da hardware)
            elif is_6e_or_7_hardware and channel == 0:
                node["backhaul_estimated"] = True
                node["backhaul_type"] = f"Wireless Mesh (6 GHz{signal_str}) (estimated)"
            else:
                node["backhaul_type"] = f"Wireless Mesh (5 GHz{signal_str})"



        # OS Version / Firmware
        os_v = (
            node.get("os_version") or 
            node.get("firmware") or 
            node.get("os") or 
            node.get("software_version") or 
            node.get("version")
        )
        # None when the API reports no firmware: the UI renders its own localized placeholder.
        node["os_version"] = str(os_v) if os_v else None

        # LED State (status_light, led_on, led_status, led_action)
        status_light = node.get("status_light")
        if isinstance(status_light, dict):
            node["led_on"] = bool(status_light.get("enabled", True))
            node["led_brightness"] = status_light.get("brightness", 100)
        elif "led_on" in node:
            node["led_on"] = bool(node["led_on"])
        else:
            led_st = str(node.get("led_status") or node.get("led_action") or "on").lower()
            node["led_on"] = (led_st not in ("off", "disabled", "false", "0"))

        # Serial, ID & URL (ensure id matches url identifier, serial and id are both preserved)
        node_url = str(node.get("url") or "")
        url_id = node_url.split("/")[-1] if node_url else ""
        node["url"] = node_url
        node["serial"] = str(node.get("serial") or "")
        node["id"] = str(node.get("id") or url_id or node.get("serial") or "")
        return node

    def _normalize_device(self, d: Dict[str, Any]) -> Dict[str, Any]:
        try:
            dev = dict(d)
            
            # MAC Address
            mac_val = dev.get("mac") or dev.get("mac_address")
            if not mac_val and isinstance(dev.get("interface"), dict):
                mac_val = dev["interface"].get("mac")
            dev["mac"] = str(mac_val).strip() if mac_val else ""
            dev["mac_address"] = dev["mac"]

            # ID & URL
            dev_id = str(dev.get("id") or (dev.get("url", "").split("/")[-1] if dev.get("url") else "") or dev.get("mac") or "")
            dev["id"] = dev_id
            dev["url"] = dev.get("url") or (f"/2.2/devices/{dev_id}" if dev_id else "")
            
            # Keep the name the device itself reports before the display name overwrites it
            dev["reported_hostname"] = dev.get("hostname") or ""

            # Hostname & Display Name
            dev["hostname"] = dev.get("nickname") or dev.get("hostname") or dev.get("display_name") or dev.get("device_name") or dev.get("name") or dev.get("mac") or tr("eero.device_name_fallback")

            # Helper to extract clean IP string from str or dict (eero can return dicts like {'address': 'fe80::...', 'scope': 'link'})
            def _clean_ip(item: Any) -> Optional[str]:
                if not item:
                    return None
                if isinstance(item, str):
                    s = item.strip()
                    if "/" in s:
                        s = s.split("/")[0].strip()
                    if "%" in s:
                        s = s.split("%")[0].strip()
                    return s if s else None
                if isinstance(item, dict):
                    addr = item.get("address") or item.get("ip") or item.get("ipv6") or item.get("ipv4")
                    if addr and isinstance(addr, str):
                        s = addr.strip()
                        if "/" in s:
                            s = s.split("/")[0].strip()
                        if "%" in s:
                            s = s.split("%")[0].strip()
                        return s if s else None
                return None

            # IP Address Extraction (IPv4 and IPv6)
            all_ips_raw = []
            if isinstance(dev.get("ips"), list):
                all_ips_raw.extend(dev["ips"])
            if isinstance(dev.get("ip_addresses"), list):
                all_ips_raw.extend(dev["ip_addresses"])
            if isinstance(dev.get("ipv6_addresses"), list):
                all_ips_raw.extend(dev["ipv6_addresses"])
            if isinstance(dev.get("ipv6_link_local"), list):
                all_ips_raw.extend(dev["ipv6_link_local"])
            if isinstance(dev.get("ipv6_all"), list):
                all_ips_raw.extend(dev["ipv6_all"])
            if isinstance(dev.get("interface"), dict):
                iface_ips = dev["interface"].get("ips") or []
                if isinstance(iface_ips, list):
                    all_ips_raw.extend(iface_ips)
                if dev["interface"].get("ip"):
                    all_ips_raw.append(dev["interface"]["ip"])
                if dev["interface"].get("ipv6"):
                    all_ips_raw.append(dev["interface"]["ipv6"])

            if dev.get("ip"):
                all_ips_raw.append(dev["ip"])
            if dev.get("ipv4"):
                all_ips_raw.append(dev["ipv4"])
            if dev.get("ipv6"):
                all_ips_raw.append(dev["ipv6"])

            ipv4_candidates = []
            ipv6_gua = []
            ipv6_ula = []
            ipv6_link_local = []
            ipv6_details = []

            for raw_item in all_ips_raw:
                ip_str = _clean_ip(raw_item)
                if not ip_str:
                    continue
                # IPv4 check (must contain dot, no colon, exclude 169.254.x.x link-local APIPA)
                if "." in ip_str and ":" not in ip_str and not ip_str.startswith("169.254."):
                    if ip_str not in ipv4_candidates:
                        ipv4_candidates.append(ip_str)
                # IPv6 check (must contain colon, exclude loopback ::1 or unspecified ::)
                elif ":" in ip_str and ip_str.strip() not in ("::", "::1", "0:0:0:0:0:0:0:1"):
                    # Classificazione RFC 4291 / RFC 4193 (Issue #57)
                    addr_type = "GUA"
                    addr_scope = "global"
                    is_ll = False
                    is_ula = False

                    try:
                        v6_obj = ipaddress.IPv6Address(ip_str)
                        if v6_obj.is_loopback or v6_obj.is_unspecified:
                            continue
                        if v6_obj.is_link_local:
                            is_ll = True
                        elif v6_obj in _IPV6_ULA_NET:
                            is_ula = True
                    except ValueError:
                        # Fallback parsing stringa se indirizzo non normalizzato
                        lower_v6 = ip_str.lower()
                        if lower_v6.startswith(("fe80:", "fe90:", "fea0:", "feb0:")):
                            is_ll = True
                        elif lower_v6.startswith(("fc", "fd")):
                            is_ula = True

                    if is_ll:
                        addr_type = "Link-Local"
                        addr_scope = "link"
                        if ip_str not in ipv6_link_local:
                            ipv6_link_local.append(ip_str)
                    elif is_ula:
                        addr_type = "ULA"
                        addr_scope = "local"
                        if ip_str not in ipv6_ula:
                            ipv6_ula.append(ip_str)
                    else:
                        addr_type = "GUA"
                        addr_scope = "global"
                        if ip_str not in ipv6_gua:
                            ipv6_gua.append(ip_str)

                    detail_entry = {"address": ip_str, "type": addr_type, "scope": addr_scope}
                    if not any(d["address"] == ip_str for d in ipv6_details):
                        ipv6_details.append(detail_entry)

            # Prioritizzazione intelligente candidati IPv4 (Issue #72)
            lan_net = self._get_lan_network()
            sorted_v4 = self._sort_ipv4_candidates(ipv4_candidates, lan_net)

            # Se il dispositivo ha una prenotazione o static IP configurato, prioritizzalo se presente
            static_pref = dev.get("static_ip") or (dev.get("reservation") or {}).get("ip")
            if static_pref and str(static_pref).strip() in sorted_v4:
                pref_clean = str(static_pref).strip()
                sorted_v4.remove(pref_clean)
                sorted_v4.insert(0, pref_clean)

            dev["ipv4_candidates"] = sorted_v4
            raw_ip = sorted_v4[0] if sorted_v4 else (dev.get("ip") if isinstance(dev.get("ip"), str) else None)
            dev["ip"] = str(raw_ip).strip() if raw_ip else None

            # Struttura completa IPv6 (Issue #57)
            dev["ipv6_gua"] = ipv6_gua
            dev["ipv6_ula"] = ipv6_ula
            dev["ipv6_link_local"] = ipv6_link_local
            dev["ipv6_details"] = ipv6_details

            # Indirizzi routabili (GUA + ULA) per propagazione verso AdGuard Home e DNS locale
            routable_v6 = ipv6_gua + ipv6_ula
            dev["ipv6_addresses"] = routable_v6
            dev["ipv6_all"] = routable_v6 + ipv6_link_local

            # Indirizzo IPv6 primario (priorità GUA > ULA > Link-Local)
            if ipv6_gua:
                dev["ipv6"] = ipv6_gua[0]
            elif ipv6_ula:
                dev["ipv6"] = ipv6_ula[0]
            elif ipv6_link_local:
                dev["ipv6"] = ipv6_link_local[0]
            else:
                dev["ipv6"] = None

            # Connection Status (Online / Offline / Paused)
            conn_val = dev.get("connected")
            if conn_val is None and isinstance(dev.get("connectivity"), dict):
                conn_val = dev["connectivity"].get("connected")
            if conn_val is None:
                conn_val = (dev.get("status") == "connected")
            dev["connected"] = bool(conn_val)

            # Channel & Frequency Band extraction (Wi-Fi 6E/7 6 GHz, 5 GHz, 2.4 GHz, Ethernet)
            conn_dict = dev.get("connectivity") if isinstance(dev.get("connectivity"), dict) else {}
            iface_dict = dev.get("interface") if isinstance(dev.get("interface"), dict) else {}

            raw_channel = (
                dev.get("channel") if dev.get("channel") is not None 
                else (conn_dict.get("channel") if conn_dict.get("channel") is not None 
                else iface_dict.get("channel"))
            )
            channel = 0
            if raw_channel is not None:
                try:
                    channel = int(raw_channel)
                except Exception:
                    channel = 0

            raw_freq = (
                conn_dict.get("frequency") or 
                dev.get("frequency") or 
                iface_dict.get("frequency") or 
                dev.get("wireless_frequency") or 
                ""
            )
            freq_num = 0
            if raw_freq is not None:
                try:
                    freq_num = int(float(str(raw_freq).replace("mhz", "").replace("ghz", "").strip()))
                except Exception:
                    freq_num = 0

            raw_band = (
                dev.get("band") or 
                dev.get("wireless_band") or 
                conn_dict.get("band") or 
                conn_dict.get("frequency") or 
                iface_dict.get("band") or 
                iface_dict.get("frequency") or 
                ""
            )
            band_str = str(raw_band).lower().replace("ghz", "").replace(" ", "").strip()
            phy_type = str(conn_dict.get("phy_type") or dev.get("phy_type") or iface_dict.get("phy_type") or "").upper()
            chan_width = str(conn_dict.get("channel_width") or dev.get("channel_width") or "").upper()
            dev["phy_type"] = phy_type or None
            dev["channel_width"] = chan_width or None

            # Check for wired ethernet status in connectivity / interface (Issue #14)
            eth_status = conn_dict.get("ethernet_status") or dev.get("ethernet_status") or iface_dict.get("ethernet_status")
            eth_speed_cand = []
            eth_carrier_detected = False

            if isinstance(eth_status, dict):
                carrier = (
                    eth_status.get("has_carrier") if eth_status.get("has_carrier") is not None 
                    else (eth_status.get("hasCarrier") if eth_status.get("hasCarrier") is not None 
                    else (eth_status.get("connected") if eth_status.get("connected") is not None 
                    else eth_status.get("carrier")))
                )
                if carrier is True:
                    eth_carrier_detected = True
                sp = (
                    eth_status.get("speed") or 
                    eth_status.get("rate") or 
                    eth_status.get("link_speed") or 
                    eth_status.get("negotiated_speed")
                )
                if sp and carrier is not False and parse_speed_mbps(sp) > 0:
                    eth_speed_cand.append(sp)
            elif isinstance(eth_status, list):
                for st in eth_status:
                    if isinstance(st, dict):
                        carrier = (
                            st.get("has_carrier") if st.get("has_carrier") is not None 
                            else (st.get("hasCarrier") if st.get("hasCarrier") is not None 
                            else (st.get("connected") if st.get("connected") is not None 
                            else st.get("carrier")))
                        )
                        if carrier is True:
                            eth_carrier_detected = True
                        sp = st.get("speed") or st.get("rate") or st.get("link_speed")
                        if sp and carrier is not False and parse_speed_mbps(sp) > 0:
                            eth_speed_cand.append(sp)

            is_wired = (
                eth_carrier_detected or 
                len(eth_speed_cand) > 0 or 
                dev.get("connection_type") == "wired" or 
                dev.get("wired") is True or 
                dev.get("wireless") is False
            )
            if is_wired:
                dev["wireless"] = False
                dev["connection_type"] = "wired"
                dev["frequency_band"] = "Ethernet"
                dev["wireless_band"] = "Ethernet"
            else:
                dev["wireless"] = True
                dev["connection_type"] = "wireless"
                
                # 1. 6 GHz Wi-Fi 6E / Wi-Fi 7 (Frequency 5900-7200 MHz, explicit 6GHz, 320MHz width,
                #    or an odd channel 15-147 that only exists in 6 GHz). EHT alone is not a 6 GHz hint:
                #    Wi-Fi 7 clients also connect on 5 GHz and 2.4 GHz.
                if (
                    (freq_num >= 5900 and freq_num <= 7200) or 
                    band_str in ("6", "6.0", "6g", "6ghz") or 
                    "6g" in band_str or 
                    "320" in chan_width or 
                    (channel % 2 != 0 and 15 <= channel < 149)
                ):
                    dev["frequency_band"] = "6 GHz"
                    dev["wireless_band"] = "6GHz"
                # 2. 2.4 GHz
                elif (
                    (freq_num >= 2400 and freq_num <= 2500) or 
                    band_str in ("2.4", "2", "2g", "2.4g") or 
                    (channel >= 1 and channel <= 14 and freq_num == 0 and band_str == "")
                ):
                    dev["frequency_band"] = "2.4 GHz"
                    dev["wireless_band"] = "2.4GHz"
                # 3. 5 GHz
                elif (
                    (freq_num >= 5000 and freq_num < 5900) or 
                    band_str in ("5", "5.0", "5g", "5ghz", "5.8") or 
                    (channel >= 32 and channel <= 177)
                ):
                    dev["frequency_band"] = "5 GHz"
                    dev["wireless_band"] = "5GHz"
                else:
                    if channel > 0 and channel <= 14:
                        dev["frequency_band"] = "2.4 GHz"
                        dev["wireless_band"] = "2.4GHz"
                    elif channel >= 32 and channel <= 177:
                        dev["frequency_band"] = "5 GHz"
                        dev["wireless_band"] = "5GHz"
                    elif channel > 177:
                        dev["frequency_band"] = "6 GHz"
                        dev["wireless_band"] = "6GHz"
                    else:
                        dev["frequency_band"] = "5 GHz"
                        dev["wireless_band"] = "5GHz"

            dev["channel"] = channel if channel > 0 else (raw_channel if raw_channel else None)

            # Signal RSSI (Issue #110: normalizzazione robusta di stringhe "-78 dBm", float, dict e signal_avg)
            def _parse_rssi_dbm(val: Any) -> Optional[int]:
                if val is None or isinstance(val, bool):
                    return None
                if isinstance(val, (int, float)):
                    iv = int(round(float(val)))
                    return iv if -120 <= iv < 0 else None
                if isinstance(val, dict):
                    for k in ("rx_rssi", "rssi", "signal_dbm", "signal_avg", "signal", "signal_strength", "dbm", "rx_rate_info", "tx_rate_info"):
                        parsed = _parse_rssi_dbm(val.get(k))
                        if parsed is not None:
                            return parsed
                    return None
                s_val = str(val).replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-")
                m = re.search(r"-\s*(\d+(?:\.\d+)?)", s_val)
                if m:
                    try:
                        iv = -int(round(float(m.group(1))))
                        return iv if -120 <= iv < 0 else None
                    except Exception:
                        return None
                return None

            rssi_parsed: Optional[int] = None
            for rssi_cand in (
                dev.get("signal_rssi"),
                dev.get("rssi"),
                dev.get("rx_rssi"),
                dev.get("signal_dbm"),
                dev.get("signal"),
                dev.get("signal_avg"),
                dev.get("signal_strength"),
                conn_dict.get("signal"),
                conn_dict.get("signal_avg"),
                conn_dict.get("signal_strength"),
                conn_dict.get("rx_rssi"),
                conn_dict.get("rssi"),
                conn_dict.get("signal_dbm"),
                conn_dict.get("rx_rate_info"),
                conn_dict.get("tx_rate_info"),
                iface_dict.get("signal"),
                iface_dict.get("rssi"),
                iface_dict.get("rx_rssi"),
                dev.get("wireless_details"),
            ):
                rssi_parsed = _parse_rssi_dbm(rssi_cand)
                if rssi_parsed is not None:
                    break
            # Nessun valore inventato: senza segnale dal cloud resta None (nessun campione nello storico RSSI)
            dev["signal_rssi"] = rssi_parsed

            # Ethernet Speed extraction (Point 3 & Issue #14)
            eth_speed_str = ""
            raw_speed_cand = eth_speed_cand + [
                dev.get("ethernet_speed"),
                dev.get("negotiated_speed"),
                dev.get("speed"),
                iface_dict.get("speed"),
                iface_dict.get("negotiated_speed"),
                conn_dict.get("speed"),
                conn_dict.get("negotiated_speed"),
                conn_dict.get("rate"),
                conn_dict.get("bitrate"),
                conn_dict.get("rx_bitrate"),
                dev.get("bitrate")
            ]
            for s in raw_speed_cand:
                if s is not None:
                    mbps = parse_speed_mbps(s)
                    if mbps > 0:
                        eth_speed_str = format_speed_mbps(mbps)
                        break

            dev["ethernet_speed"] = eth_speed_str if eth_speed_str else ""

            # Wireless PHY Link Rate extraction (Point 6)
            phy_rate = dev.get("rx_bitrate") or dev.get("tx_bitrate") or dev.get("bitrate") or conn_dict.get("rx_bitrate") or conn_dict.get("tx_bitrate") or conn_dict.get("bitrate") or conn_dict.get("rate") or iface_dict.get("bitrate")
            if phy_rate:
                phy_str = str(phy_rate).strip()
                if phy_str.isdigit():
                    num = int(phy_str)
                    if num > 1000000:
                        dev["phy_rate"] = f"{num // 1000000} Mbps"
                    elif num > 1000:
                        dev["phy_rate"] = f"{num // 1000} Mbps"
                    else:
                        dev["phy_rate"] = f"{num} Mbps"
                else:
                    dev["phy_rate"] = phy_str
            else:
                dev["phy_rate"] = None

            # Device Type, Category & Default Icon mapping (Issue #13)
            raw_dev_type = (
                dev.get("device_type") or 
                dev.get("device_type_custom") or 
                dev.get("custom_device_type") or 
                dev.get("type") or 
                dev.get("category") or 
                dev.get("device_category") or 
                dev.get("icon") or 
                (conn_dict.get("device_type") if isinstance(conn_dict, dict) else None) or
                ""
            )
            def_cat, def_icon = map_eero_device_type(raw_dev_type, dev.get("model") or dev.get("model_name") or dev.get("hostname") or dev.get("nickname"))
            dev["device_type"] = raw_dev_type
            dev["default_category"] = def_cat
            dev["default_icon"] = def_icon
            dev["category"] = def_cat
            dev["custom_icon"] = def_icon

            # Source / Connected eero (Robust multi-source resolution across all eero models and firmware versions)
            c_id = ""
            c_name = ""
            c_url = ""
            c_is_proxied = False

            def _extract_source_candidate(src: Any):
                nonlocal c_id, c_name, c_url, c_is_proxied
                if isinstance(src, dict):
                    u = str(src.get("url") or "")
                    if u:
                        c_url = u
                        c_id = u.split("/")[-1]
                    if not c_id:
                        c_id = str(src.get("id") or src.get("serial") or "")
                    c_name = str(src.get("location") or src.get("name") or src.get("nickname") or "")
                    if src.get("is_proxied_node") or src.get("isProxiedNode"):
                        c_is_proxied = True
                elif isinstance(src, str) and src:
                    if "/" in src:
                        c_url = src
                        c_id = src.split("/")[-1]
                    else:
                        c_id = src

            for src_cand in [
                dev.get("source"),
                dev.get("eero"),
                dev.get("parent"),
                (dev.get("connectivity") or {}).get("source") if isinstance(dev.get("connectivity"), dict) else None,
                (dev.get("connectivity") or {}).get("eero") if isinstance(dev.get("connectivity"), dict) else None,
                (dev.get("connectivity") or {}).get("parent") if isinstance(dev.get("connectivity"), dict) else None,
                (dev.get("interface") or {}).get("source") if isinstance(dev.get("interface"), dict) else None,
            ]:
                if src_cand:
                    _extract_source_candidate(src_cand)
                    if c_id or c_name:
                        break

            dev["connected_eero_id"] = c_id
            dev["connected_eero_name"] = c_name
            dev["connected_eero_url"] = c_url
            dev["connected_to_proxied_node"] = c_is_proxied
            dev["is_proxied_node"] = bool(
                dev.get("is_proxied_node")
                or dev.get("isProxiedNode")
                or dev.get("is_proxy_node")
                or dev.get("isProxyNode")
            )

            # Se il dispositivo è un Echo o nodo extender Built-in con telemetria Wi-Fi attiva,
            # assicura lo stato 'connected' anche se il cloud eero segnala connected: false nel payload (Issue #135)
            if not dev.get("connected"):
                is_echo_or_proxied = (
                    dev.get("is_proxied_node")
                    or dev.get("connected_to_proxied_node")
                    or "echo" in str(dev.get("model") or "").lower()
                    or "echo" in str(dev.get("nickname") or dev.get("hostname") or dev.get("name") or "").lower()
                )
                if is_echo_or_proxied and (
                    (dev.get("signal_rssi") is not None and dev.get("connected_eero_name"))
                    or (dev.get("channel") and dev.get("connected_eero_name"))
                ):
                    dev["connected"] = True

            # Usage / Throughput rates (STRICT REAL DATA ONLY)
            usage = dev.get("usage")
            down_rate = float(dev.get("download_rate_mbps") or dev.get("down_mbps") or dev.get("down_rate") or 0.0)
            up_rate = float(dev.get("upload_rate_mbps") or dev.get("up_mbps") or dev.get("up_rate") or 0.0)
            rx_b = float(dev.get("rx_bytes") or dev.get("bytes_received") or 0.0)
            tx_b = float(dev.get("tx_bytes") or dev.get("bytes_transmitted") or 0.0)

            # Controllo su dizionari annidati (connectivity, interface, ethernet_status)
            if rx_b == 0.0:
                rx_b = float(
                    conn_dict.get("rx_bytes") or 
                    conn_dict.get("bytes_received") or 
                    iface_dict.get("rx_bytes") or 
                    iface_dict.get("bytes_received") or 
                    (eth_status.get("rx_bytes") if isinstance(eth_status, dict) else 0.0) or
                    0.0
                )
            if tx_b == 0.0:
                tx_b = float(
                    conn_dict.get("tx_bytes") or 
                    conn_dict.get("bytes_transmitted") or 
                    iface_dict.get("tx_bytes") or 
                    iface_dict.get("bytes_transmitted") or 
                    (eth_status.get("tx_bytes") if isinstance(eth_status, dict) else 0.0) or
                    0.0
                )

            if isinstance(usage, dict):
                try:
                    if usage.get("down_mbps") is not None:
                        down_rate = float(usage["down_mbps"])
                    elif usage.get("download_mbps") is not None:
                        down_rate = float(usage["download_mbps"])
                    elif usage.get("down_kbps") is not None:
                        down_rate = float(usage["down_kbps"]) / 1000.0
                    elif usage.get("down") is not None:
                        d_val = float(usage["down"])
                        if d_val > 10000:
                            down_rate = (d_val * 8.0) / 1_000_000.0
                        elif d_val > 100:
                            down_rate = (d_val * 8.0) / 1000.0
                        else:
                            down_rate = d_val
                except Exception:
                    pass

                try:
                    if usage.get("up_mbps") is not None:
                        up_rate = float(usage["up_mbps"])
                    elif usage.get("upload_mbps") is not None:
                        up_rate = float(usage["upload_mbps"])
                    elif usage.get("up_kbps") is not None:
                        up_rate = float(usage["up_kbps"]) / 1000.0
                    elif usage.get("up") is not None:
                        u_val = float(usage["up"])
                        if u_val > 10000:
                            up_rate = (u_val * 8.0) / 1_000_000.0
                        elif u_val > 100:
                            up_rate = (u_val * 8.0) / 1000.0
                        else:
                            up_rate = u_val
                except Exception:
                    pass

                try:
                    rx_u = float(usage.get("rx_bytes") or usage.get("bytes_received") or 0.0)
                    if rx_u > 0.0:
                        rx_b = rx_u
                except Exception:
                    pass

                try:
                    tx_u = float(usage.get("tx_bytes") or usage.get("bytes_transmitted") or 0.0)
                    if tx_u > 0.0:
                        tx_b = tx_u
                except Exception:
                    pass
            elif isinstance(usage, (int, float)):
                if float(usage) > 0.0:
                    rx_b = float(usage)
            
            # Packet Stats & Real Hardware Cumulative Counters (Uncensored by eero Cloud)
            conn_info = dev.get("connectivity") or {}
            pkt_stats = conn_info.get("packet_stats") or (dev.get("interface") or {}).get("packet_stats") or {}
            rx_pkts = int(pkt_stats.get("rx_packets") or 0)
            tx_pkts = int(pkt_stats.get("tx_packets") or 0)
            total_pkts = int(pkt_stats.get("total_packets") or (rx_pkts + tx_pkts))

            dev["rx_packets"] = rx_pkts
            dev["tx_packets"] = tx_pkts
            dev["total_packets"] = total_pkts

            dev["download_rate_mbps"] = round(float(down_rate), 2)
            dev["upload_rate_mbps"] = round(float(up_rate), 2)
            dev["rx_rate"] = dev["download_rate_mbps"]
            dev["tx_rate"] = dev["upload_rate_mbps"]
            dev["rx_bytes"] = rx_b
            dev["tx_bytes"] = tx_b

            is_paused_val = bool(
                dev.get("paused") is True or
                dev.get("is_paused") is True or
                dev.get("blacklisted") is True or
                str(dev.get("status", "")).lower() == "paused" or
                (isinstance(dev.get("profile"), dict) and dev["profile"].get("paused") is True)
            )
            dev["paused"] = is_paused_val
            dev["is_paused"] = is_paused_val
            return dev
        except Exception as ex:
            log_event(logger, logging.ERROR, "log_eero.device_normalize_failed", error=str(ex))
            return dict(d)

    # =========================================================================
    # RECUPERO DATI RETE & MESH
    # =========================================================================
    async def get_network_details(self) -> Dict[str, Any]:
        """Recupera lo stato WAN, IP pubblico, DNS, ISP, SpeedTest e impostazioni rete."""
        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            return self._get_demo_network_details()

        if not self.current_network_id:
            await self.fetch_account_info()

        if not self.current_network_id:
            return self._last_network_details or {}

        async with self._client_session() as client:
            resp = await client.get(f"{EERO_API_BASE}/networks/{self.current_network_id}", headers=self._get_headers())
            if resp.status_code != 200:
                log_event(logger, logging.ERROR, "log_eero.network_details_fetch_failed", status=resp.status_code, response=resp.text)
                return self._last_network_details or {}
            norm = self._normalize_network_details(resp.json().get("data", {}))
            self._last_network_details = norm
            return norm

    async def get_eeros(self) -> List[Dict[str, Any]]:
        """Recupera la lista e i dettagli di tutti i nodi eero mesh (Gateway & Beacon)."""
        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            return self._get_demo_eeros()

        if not self.current_network_id:
            await self.fetch_account_info()

        if not self.current_network_id:
            return self._last_eeros or []

        async with self._client_session() as client:
            resp = await client.get(f"{EERO_API_BASE}/networks/{self.current_network_id}/eeros", headers=self._get_headers())
            if resp.status_code != 200:
                log_event(logger, logging.ERROR, "log_eero.eeros_fetch_failed", status=resp.status_code, response=resp.text)
                return self._last_eeros or []
            raw_list = resp.json().get("data", [])
            nodes = []
            for n in raw_list:
                try:
                    nodes.append(self._normalize_eero_node(n))
                except Exception as ex:
                    log_event(logger, logging.ERROR, "log_eero.node_normalize_failed", error=str(ex))

            # Reconciliazione Primary Gateway: garantisce l'elezione di un unico nodo Gateway univoco (Issue #19, Issue #26 & Issue #36)
            if nodes:
                primary_gw = None

                # 1. Corrispondenza diretta con Gateway ID o URL restituito da /2.2/networks/{id}
                gw_cached_id = getattr(self, "current_gateway_id", None)
                gw_cached_url = getattr(self, "current_gateway_url", None)
                if gw_cached_id or gw_cached_url:
                    primary_gw = next((n for n in nodes if (
                        (gw_cached_id and str(n.get("id") or "") == str(gw_cached_id)) or
                        # ID esatto in coda all'URL: il gateway "10" non deve eleggere "/2.2/eeros/104"
                        (gw_cached_id and str(n.get("url") or "").rstrip("/").split("/")[-1] == str(gw_cached_id)) or
                        (gw_cached_url and str(n.get("url") or "") == str(gw_cached_url))
                    )), None)

                # 2. Corrispondenza Nome autoritativo di rete (gateway_name da /2.2/networks/{id})
                if not primary_gw:
                    gw_cached_name = getattr(self, "current_gateway_name", None)
                    if gw_cached_name:
                        primary_gw = next((n for n in nodes if str(n.get("name") or "").lower() == str(gw_cached_name).lower()), None)

                # 3. Corrispondenza IP con gateway_ip di rete (se noto da /2.2/networks/{id} - Issue #36, #56)
                if not primary_gw:
                    gw_cached_ip = getattr(self, "current_gateway_ip", None)
                    if gw_cached_ip:
                        primary_gw = next((n for n in nodes if n.get("ip") and n.get("ip") == gw_cached_ip), None)

                # 4. Nodo con flag is_gateway già impostato da _is_gateway_node
                if not primary_gw:
                    gw_nodes = [n for n in nodes if n.get("is_gateway")]
                    if len(gw_nodes) == 1:
                        primary_gw = gw_nodes[0]
                    elif len(gw_nodes) > 1:
                        # Se più nodi hanno il flag, priorità a quello con IP gateway se noto
                        gw_cached_ip = getattr(self, "current_gateway_ip", None)
                        if gw_cached_ip:
                            primary_gw = next((n for n in gw_nodes if n.get("ip") == gw_cached_ip), gw_nodes[0])
                        else:
                            primary_gw = gw_nodes[0]

                # 4b. Bridge Mode Primary Node & Upstream WAN LLDP Neighbor (Issue #105)
                if not primary_gw:
                    primary_gw = next((n for n in nodes if n.get("is_primary_node") is True), None)
                if not primary_gw:
                    primary_gw = next((n for n in nodes if n.get("has_upstream_wan_lldp") is True), None)

                # 5. Nodo con porta WAN reale attiva / collegata all'ONT/modem (fallback in assenza di IP/metadati)
                if not primary_gw:
                    primary_gw = next((n for n in nodes if n.get("has_wan_port") or any("wan" in str(p).lower() for p in n.get("ethernet_ports_details", []))), None)

                # 6. Fallback finale al primo nodo
                if not primary_gw:
                    primary_gw = nodes[0]

                # Demozione ed elezione coerente di tutti i nodi
                for n in nodes:
                    if n is primary_gw:
                        n["is_gateway"] = True
                        n["wired"] = True
                        n["backhaul_type"] = "Gateway (WAN)"
                    else:
                        n["is_gateway"] = False
                        if n.get("backhaul_type") == "Gateway (WAN)":
                            is_6e_or_7 = any(m in str(n.get("model") or "").lower() for m in ("pro 6e", "max 7", "outdoor 7", "k010001", "s010001", "t010001"))
                            candidate_speeds = [parse_speed_mbps(s) for s in n.get("ethernet_ports_details", [])]
                            spd_mbps = max(candidate_speeds) if candidate_speeds else 0
                            spd_fmt = format_speed_mbps(spd_mbps)
                            if n.get("raw_wired") is True or (spd_mbps > 0 and n.get("raw_wired") is not False):
                                n["wired"] = True
                                n["backhaul_type"] = f"Ethernet ({spd_fmt})" if spd_fmt else "Ethernet (Wired)"
                            elif is_6e_or_7 or "6" in str(n.get("wireless_band") or ""):
                                n["wired"] = False
                                n["backhaul_type"] = "Wireless Mesh (6 GHz)"
                            else:
                                n["wired"] = False
                                n["backhaul_type"] = "Wireless Mesh (5 GHz)"

            self._last_eeros = nodes
            return nodes

    async def get_network_updates(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Recupera lo stato di aggiornamento firmware della rete (/2.2/networks/{id}/updates)."""
        target_id = network_id or self.current_network_id
        if settings.demo_mode or not self.is_authenticated or (self.user_token and self.user_token.startswith("demo_")):
            return {
                "has_update": True,
                "can_update_now": False,
                "target_firmware": "v7.16.0-9483",
                "update_status": "rolling_release"
            }

        if not target_id:
            await self.fetch_account_info()
            target_id = self.current_network_id

        if not target_id:
            return {}

        try:
            async with self._client_session() as client:
                resp = await client.get(f"{EERO_API_BASE}/networks/{target_id}/updates", headers=self._get_headers())
                if resp.status_code == 200:
                    return resp.json().get("data", {})
                else:
                    logger.debug(f"Updates endpoint returned {resp.status_code}: {resp.text}")
                    return {}
        except Exception as e:
            logger.debug(f"Error querying network updates: {e}")
            return {}

    async def get_devices(self) -> List[Dict[str, Any]]:
        """Recupera l'elenco dei dispositivi connessi/noti e il loro stato di banda."""
        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            return self._get_demo_devices()

        if not self.current_network_id:
            await self.fetch_account_info()

        # Sessione reale senza rete risolta: mai dispositivi demo (finirebbero in notifiche, storico e sync DNS)
        if not self.current_network_id:
            return []

        raw_list = []
        async with self._client_session() as client:
            try:
                resp = await client.get(f"{EERO_API_BASE}/networks/{self.current_network_id}/devices", headers=self._get_headers())
                if resp.status_code == 200:
                    json_data = resp.json()
                    data = json_data.get("data", json_data) if isinstance(json_data, dict) else json_data
                    if isinstance(data, list):
                        raw_list = data
                    elif isinstance(data, dict):
                        if isinstance(data.get("devices"), list):
                            raw_list = data["devices"]
                        elif isinstance(data.get("clients"), list):
                            raw_list = data["clients"]
            except Exception as e:
                log_event(logger, logging.WARNING, "log_eero.devices_endpoint_failed", error=str(e))

            # Fallback 1: recupero dispositivi dai dettagli completi della rete se /devices era vuoto o assente
            if not raw_list:
                try:
                    resp_net = await client.get(f"{EERO_API_BASE}/networks/{self.current_network_id}", headers=self._get_headers())
                    if resp_net.status_code == 200:
                        net_data = resp_net.json().get("data", {})
                        if isinstance(net_data, dict):
                            if isinstance(net_data.get("devices"), list) and net_data["devices"]:
                                raw_list = net_data["devices"]
                            elif isinstance(net_data.get("clients"), list) and net_data["clients"]:
                                raw_list = net_data["clients"]
                except Exception as e:
                    log_event(logger, logging.WARNING, "log_eero.devices_fallback_failed", error=str(e))

        # Se non ci sono dispositivi connessi/noti sulla rete reale, ritorna lista vuota dinamica
        if not raw_list:
            return []

        # Arricchimento opzionale con telemetria data_usage (se la rete supporta eero Plus)
        data_usage_map = {}
        if self._data_usage_endpoint_available and self.current_network_id:
            now_ts = time.time()
            if now_ts - self._last_data_usage_check > 300.0:
                self._last_data_usage_check = now_ts
                try:
                    async with self._client_session(timeout=5.0) as client:
                        resp_du = await client.get(
                            f"{EERO_API_BASE}/networks/{self.current_network_id}/data_usage/devices",
                            headers=self._get_headers()
                        )
                        if resp_du.status_code == 200:
                            du_json = resp_du.json()
                            du_data = du_json.get("data", du_json) if isinstance(du_json, dict) else du_json
                            du_items = du_data if isinstance(du_data, list) else (du_data.get("devices") or [])
                            for it in du_items:
                                if isinstance(it, dict):
                                    m = (it.get("mac") or it.get("mac_address") or "").lower().strip()
                                    if m:
                                        self._cached_cloud_data_usage[m] = it
                        elif resp_du.status_code in (401, 403, 404):
                            self._data_usage_endpoint_available = False
                except Exception:
                    pass
            data_usage_map = self._cached_cloud_data_usage

        devices_list = []
        for d in raw_list:
            if not isinstance(d, dict):
                continue
            try:
                d_mac = (d.get("mac") or d.get("mac_address") or "").lower().strip()
                if d_mac and d_mac in data_usage_map:
                    du = data_usage_map[d_mac]
                    if not d.get("rx_bytes"):
                        d["rx_bytes"] = du.get("rx_bytes") or du.get("download") or du.get("bytes_received")
                    if not d.get("tx_bytes"):
                        d["tx_bytes"] = du.get("tx_bytes") or du.get("upload") or du.get("bytes_transmitted")
                devices_list.append(self._normalize_device(d))
            except Exception as ex:
                log_event(logger, logging.ERROR, "log_eero.device_item_normalize_failed", error=str(ex))
                devices_list.append(dict(d))
        return devices_list

    # =========================================================================
    # CONTROLLI E AZIONI SU RETE E NODI
    # =========================================================================
    async def reboot_network(self) -> Dict[str, Any]:
        """Invia il comando di riavvio all'intera rete eero."""
        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            log_event(logger, logging.INFO, "log_eero.demo_network_reboot")
            return {"status": "success", "message": tr("eero.network_reboot_demo")}

        async with self._client_session() as client:
            resp = await client.post(f"{EERO_API_BASE}/networks/{self.current_network_id}/reboot", headers=self._get_headers())
            if resp.status_code not in (200, 202):
                raise RuntimeError(tr("eero.network_reboot_error", error=resp.text))
            return {"status": "success", "message": tr("eero.network_reboot_sent")}

    async def reboot_eero(self, eero_id: str) -> Dict[str, Any]:
        """Invia il comando di riavvio a un singolo nodo eero."""
        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            log_event(logger, logging.INFO, "log_eero.demo_node_reboot", eero_id=eero_id)
            return {"status": "success", "message": tr("eero.node_reboot_demo", eero_id=eero_id)}

        async with self._client_session() as client:
            resp = await client.post(f"{EERO_API_BASE}/eeros/{eero_id}/reboot", headers=self._get_headers())
            if resp.status_code not in (200, 202):
                raise RuntimeError(tr("eero.node_reboot_error", eero_id=eero_id, error=resp.text))
            return {"status": "success", "message": tr("eero.node_reboot_sent", eero_id=eero_id)}

    async def set_eero_led(self, eero_id: str, led_on: bool) -> Dict[str, Any]:
        """Accende o spegne il LED frontale di un nodo eero supportando i vari endpoint API eero."""
        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            for eero in self._demo_state["eeros"]:
                if eero["id"] == eero_id or eero["serial"] == eero_id:
                    eero["led_on"] = led_on
            return {"status": "success", "eero_id": eero_id, "led_on": led_on}

        clean_id = str(eero_id).split("/")[-1]
        action = "on" if led_on else "off"
        headers = self._get_headers()
        net_id = self.current_network_id

        attempts = [
            ("POST", f"{EERO_API_BASE}/eeros/{clean_id}/led_action", {"led_action": action}),
            ("PUT", f"{EERO_API_BASE}/eeros/{clean_id}/led_action", {"led_action": action}),
            ("POST", f"{EERO_API_BASE}/eeros/{clean_id}/led", {"led_on": led_on}),
            ("PUT", f"{EERO_API_BASE}/eeros/{clean_id}/led", {"led_on": led_on}),
            ("POST", f"{EERO_API_BASE}/eeros/{clean_id}", {"led_on": led_on, "led_action": action}),
            ("PUT", f"{EERO_API_BASE}/eeros/{clean_id}", {"led_on": led_on, "led_action": action}),
            ("POST", f"{EERO_API_BASE}/eeros/{clean_id}/status_light", {"enabled": led_on}),
            ("PUT", f"{EERO_API_BASE}/eeros/{clean_id}/status_light", {"enabled": led_on}),
        ]
        if net_id:
            attempts.extend([
                ("POST", f"{EERO_API_BASE}/networks/{net_id}/eeros/{clean_id}/led_action", {"led_action": action}),
                ("PUT", f"{EERO_API_BASE}/networks/{net_id}/eeros/{clean_id}/led_action", {"led_action": action}),
                ("POST", f"{EERO_API_BASE}/networks/{net_id}/eeros/{clean_id}", {"led_on": led_on}),
                ("PUT", f"{EERO_API_BASE}/networks/{net_id}/eeros/{clean_id}", {"led_on": led_on}),
            ])

        async with self._client_session() as client:
            last_err = ""
            for method, url, payload in attempts:
                try:
                    if method == "POST":
                        resp = await client.post(url, json=payload, headers=headers)
                    else:
                        resp = await client.put(url, json=payload, headers=headers)

                    if resp.status_code in (200, 201, 202, 204):
                        log_event(logger, logging.INFO, "log_eero.led_updated", eero_id=clean_id, method=method, url=url)
                        return {"status": "success", "eero_id": clean_id, "led_on": led_on}
                    else:
                        last_err = f"{method} {url} -> HTTP {resp.status_code}: {resp.text}"
                except Exception as ex:
                    last_err = f"{method} {url} -> Exception: {ex}"

            log_event(logger, logging.ERROR, "log_eero.led_update_failed", eero_id=clean_id, error=last_err)
            raise RuntimeError(tr("eero.led_error", error=last_err))

    async def set_all_leds(self, led_on: bool) -> Dict[str, Any]:
        """Accende o spegne i LED di tutti i nodi mesh."""
        eeros = await self.get_eeros()
        results = []
        for e in eeros:
            eid = e.get("id") or e.get("serial")
            if eid:
                try:
                    res = await self.set_eero_led(str(eid), led_on)
                    results.append(res)
                except Exception as ex:
                    log_event(logger, logging.WARNING, "log_eero.led_toggle_failed", eero_id=eid, error=ex)
        return {"status": "success", "all_leds_on": led_on, "count": len(results)}

    # =========================================================================
    # GESTIONE DISPOSITIVI (NICKNAME & PAUSE)
    # =========================================================================
    async def update_device(
        self,
        device_id: str,
        nickname: Optional[str] = None,
        paused: Optional[bool] = None
    ) -> Dict[str, Any]:
        """Aggiorna il nome o lo stato di pausa internet di un dispositivo sul cloud eero."""
        payload: Dict[str, Any] = {}
        if nickname is not None:
            payload["nickname"] = nickname
        if paused is not None:
            payload["paused"] = paused

        # Aggiorna lo stato in memoria se presente nel poller
        try:
            from app.services.poller import background_poller
            cached_state = background_poller.get_cached_state()
            found_dev = None
            for dev in cached_state.get("devices", []):
                if str(dev.get("id")) == str(device_id) or (dev.get("mac") or "").lower() == str(device_id).lower():
                    found_dev = dev
                    if nickname is not None:
                        dev["nickname"] = nickname
                        dev["custom_name"] = nickname
                    if paused is not None:
                        dev["paused"] = bool(paused)
                        dev["is_paused"] = bool(paused)
                    break
        except Exception:
            found_dev = None

        if settings.demo_mode or not self.is_authenticated or (self.user_token and self.user_token.startswith("demo_")):
            for dev in self._demo_state["devices"]:
                if dev["id"] == device_id or dev["mac"] == device_id:
                    if nickname is not None:
                        dev["nickname"] = nickname
                    if paused is not None:
                        dev["paused"] = bool(paused)
                        dev["is_paused"] = bool(paused)
                    return {"status": "success", "device": dev, "cloud_synced": True, "mode": "demo"}
            return {"status": "warning", "device_id": device_id, "updated": payload, "cloud_synced": False, "last_error": tr("eero.device_update_unavailable")}

        # Raccolta URL candidati da testare in sequenza con massima priorità all'URL nativo del dispositivo
        urls_to_try = []

        # 1. URL canonico eero del dispositivo dal cloud (massima priorità)
        if found_dev and found_dev.get("url"):
            dev_u = str(found_dev["url"]).lstrip("/")
            urls_to_try.append(f"https://api-user.e2ro.com/{dev_u}" if dev_u.startswith("2.2/") else f"{EERO_API_BASE}/{dev_u}")

        # 2. Se device_id è già un URL completo eero
        if device_id.startswith("/2.2/") or device_id.startswith("2.2/"):
            urls_to_try.append(f"https://api-user.e2ro.com/{device_id.lstrip('/')}")
        elif "/" in device_id and ":" not in device_id:
            urls_to_try.append(f"{EERO_API_BASE}/{device_id.lstrip('/')}")

        # 3. ID autentico (non-MAC)
        if found_dev and found_dev.get("id"):
            fid = str(found_dev["id"]).split("/")[-1]
            if ":" not in fid:
                if self.current_network_id:
                    urls_to_try.append(f"{EERO_API_BASE}/networks/{self.current_network_id}/devices/{fid}")
                urls_to_try.append(f"{EERO_API_BASE}/devices/{fid}")

        # 4. Fallback su network/devices
        if self.current_network_id:
            urls_to_try.append(f"{EERO_API_BASE}/networks/{self.current_network_id}/devices/{device_id}")
        urls_to_try.append(f"{EERO_API_BASE}/devices/{device_id}")

        base_urls = [u for u in dict.fromkeys(urls_to_try) if u]

        # Priorità assoluta agli endpoint di azione specifici per pause/blacklist
        action_calls = []
        if paused is True:
            for u in base_urls:
                action_calls.append((f"{u}/pause", "POST"))
                action_calls.append((f"{u}/blacklist", "POST"))
                action_calls.append((f"{u}/pause", "PUT"))
                action_calls.append((f"{u}/blacklist", "PUT"))
        elif paused is False:
            for u in base_urls:
                action_calls.append((f"{u}/unpause", "POST"))
                action_calls.append((f"{u}/unblacklist", "POST"))
                action_calls.append((f"{u}/unpause", "PUT"))
                action_calls.append((f"{u}/unblacklist", "PUT"))

        # Aggiunta degli endpoint base
        for u in base_urls:
            action_calls.append((u, "PUT"))
            action_calls.append((u, "POST"))
            action_calls.append((u, "PATCH"))

        composite_payload = dict(payload)
        if paused is not None:
            composite_payload["paused"] = paused
            composite_payload["is_paused"] = paused
            composite_payload["blacklisted"] = paused
            composite_payload["blocked"] = paused

        payload_variants = [composite_payload, {"paused": paused} if paused is not None else payload, {"blacklisted": paused} if paused is not None else payload, {}]

        last_error = ""
        success = False

        async with self._client_session() as client:
            for url, method in action_calls:
                for p_var in payload_variants:
                    try:
                        if method == "PUT":
                            resp = await client.put(url, json=p_var, headers=self._get_headers(), cookies=self._get_cookies())
                        elif method == "POST":
                            resp = await client.post(url, json=p_var, headers=self._get_headers(), cookies=self._get_cookies())
                        elif method == "PATCH":
                            resp = await client.patch(url, json=p_var, headers=self._get_headers(), cookies=self._get_cookies())

                        if resp.status_code in (200, 201, 204):
                            log_event(logger, logging.INFO, "log_eero.device_updated", device_id=device_id, method=method, url=url, payload=p_var)
                            return {
                                "status": "success",
                                "device_id": device_id,
                                "url_used": url,
                                "method_used": method,
                                "payload_used": p_var,
                                "cloud_synced": True
                            }
                        else:
                            last_error = tr("eero.device_update_http_error", method=method, status=resp.status_code, body=resp.text[:80], url=url)
                    except Exception as e:
                        last_error = f"{method} {url}: {e}"

        log_event(logger, logging.WARNING, "log_eero.device_update_failed", device_id=device_id, error=last_error)
        return {
            "status": "warning",
            "device_id": device_id,
            "payload": payload,
            "last_error": last_error,
            "cloud_synced": False
        }

    # =========================================================================
    # RETE OSPITI (GUEST WI-FI)
    # =========================================================================
    async def set_guest_network(
        self,
        enabled: bool,
        name: Optional[str] = None,
        password: Optional[str] = None
    ) -> Dict[str, Any]:
        """Attiva/disattiva la rete ospiti e aggiorna nome SSID / password."""
        payload: Dict[str, Any] = {"enabled": enabled}
        if name:
            payload["name"] = name
        if password:
            payload["password"] = password

        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            self._demo_state["guest_network"]["enabled"] = enabled
            if name:
                self._demo_state["guest_network"]["name"] = name
            if password:
                self._demo_state["guest_network"]["password"] = password
            return {"status": "success", "guest_network": self._demo_state["guest_network"]}

        async with self._client_session() as client:
            resp = await client.put(
                f"{EERO_API_BASE}/networks/{self.current_network_id}/guestnetwork",
                json=payload,
                headers=self._get_headers()
            )
            if resp.status_code not in (200, 204):
                raise RuntimeError(tr("eero.guest_network_error", error=resp.text))
            return resp.json().get("data", payload)

    # =========================================================================
    # SPEEDTEST API TRIGGER
    # =========================================================================
    async def trigger_eero_speedtest(self) -> Dict[str, Any]:
        """Avvia uno speedtest nativo sul gateway eero."""
        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            # Genera risultato simulato coerente
            dl = round(random.uniform(850.0, 940.0), 2)
            ul = round(random.uniform(280.0, 315.0), 2)
            ping = round(random.uniform(7.0, 14.0), 1)
            jitter = round(random.uniform(0.5, 2.1), 1)
            self._demo_state["speedtest"] = {
                "download_mbps": dl,
                "upload_mbps": ul,
                "ping_ms": ping,
                "jitter": jitter,
                "date": datetime.now(timezone.utc).isoformat(),
            }
            return {"status": "success", "result": self._demo_state["speedtest"]}

        async with self._client_session() as client:
            resp = await client.post(
                f"{EERO_API_BASE}/networks/{self.current_network_id}/speedtest",
                headers=self._get_headers()
            )
            if resp.status_code not in (200, 202):
                raise RuntimeError(tr("eero.speedtest_start_error", error=resp.text))
            return resp.json().get("data", {})

    # =========================================================================
    # PRENOTAZIONI DHCP & PORT FORWARDING
    # =========================================================================
    def _extract_raw_list(self, data: Any, key_name: str) -> List[Dict[str, Any]]:
        """Estrae una lista di dizionari da risposte eero API eterogenee (liste, dizionari nidificati o dict indicizzati per ID)."""
        if not data:
            return []
        if isinstance(data, list):
            return [item for item in data if isinstance(item, dict)]
        if isinstance(data, dict):
            # 1. Chiave specifica presente
            if key_name in data:
                val = data[key_name]
                if isinstance(val, list):
                    return [item for item in val if isinstance(item, dict)]
                if isinstance(val, dict):
                    if "data" in val and isinstance(val["data"], list):
                        return [item for item in val["data"] if isinstance(item, dict)]
                    return [v for v in val.values() if isinstance(v, dict)]
            # 2. Struttura {"data": [...]} o {"data": {"key": [...]}}
            if "data" in data:
                val = data["data"]
                if isinstance(val, list):
                    return [item for item in val if isinstance(item, dict)]
                if isinstance(val, dict):
                    if key_name in val:
                        sub = val[key_name]
                        if isinstance(sub, list):
                            return [item for item in sub if isinstance(item, dict)]
                        if isinstance(sub, dict) and "data" in sub and isinstance(sub["data"], list):
                            return [item for item in sub["data"] if isinstance(item, dict)]
                    return [v for v in val.values() if isinstance(v, dict)]
            # 3. Dizionario indicizzato per ID (es. {"res_1": {...}, "res_2": {...}})
            dict_items = [v for v in data.values() if isinstance(v, dict)]
            if dict_items:
                return dict_items
        return []

    def _normalize_reservation(self, r: Dict[str, Any], cached_devices: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """Normalizza una regola di prenotazione DHCP statica garantendo la compatibilità con tutti i firmware ed estrazione ricorsiva di device."""
        res = dict(r)
        raw_url = str(res.get("url") or "")
        r_id = str(res.get("id") or (raw_url.split("/")[-1] if raw_url else "") or "")
        
        # Estrazione device object se presente come dict
        device_obj = res.get("device") if isinstance(res.get("device"), dict) else {}
        
        mac_val = (
            res.get("mac") 
            or res.get("mac_address") 
            or device_obj.get("mac") 
            or device_obj.get("mac_address") 
            or ""
        ).lower().strip()
        
        ip_val = str(
            res.get("ip") 
            or res.get("ip_address") 
            or device_obj.get("ip") 
            or device_obj.get("ip_address") 
            or ""
        ).strip()
        
        desc = str(
            res.get("description") 
            or res.get("name") 
            or res.get("nickname") 
            or device_obj.get("nickname") 
            or device_obj.get("custom_name") 
            or device_obj.get("name") 
            or device_obj.get("hostname") 
            or "Device"
        ).strip()
        
        # Gestione device identifier o URL
        device_raw = res.get("device")
        dev_url = ""
        dev_id = ""
        if isinstance(device_raw, dict):
            dev_url = str(device_raw.get("url") or "")
            dev_id = str(device_raw.get("id") or (dev_url.split("/")[-1] if dev_url else ""))
        elif isinstance(device_raw, str):
            dev_url = device_raw
            dev_id = device_raw.split("/")[-1] if "/" in device_raw else device_raw
        
        device_id = str(res.get("device_id") or dev_id or "")

        # Se il MAC è ancora vuoto, correlazione automatica con i dispositivi noti nella rete (per URL, device_id o IP)
        if not mac_val and cached_devices:
            for d in cached_devices:
                if not isinstance(d, dict):
                    continue
                d_mac = (d.get("mac") or d.get("mac_address") or "").lower().strip()
                d_url = str(d.get("url") or "")
                d_id = str(d.get("id") or "")
                d_ip = str(d.get("ip") or "").strip()
                if (dev_url and dev_url == d_url) or (device_id and device_id == d_id) or (ip_val and ip_val == d_ip):
                    mac_val = d_mac
                    if desc == "Device":
                        desc = str(d.get("custom_name") or d.get("nickname") or d.get("hostname") or "Device").strip()
                    break

        url_val = raw_url or (f"/2.2/networks/{self.current_network_id}/reservations/{r_id}" if r_id else "")

        return {
            "id": r_id,
            "url": url_val,
            "mac": mac_val,
            "mac_address": mac_val,
            "ip": ip_val,
            "ip_address": ip_val,
            "description": desc,
            "name": desc,
            "device": dev_url or device_id,
            "device_id": device_id,
        }

    def _normalize_forward(
        self, 
        fwd: Dict[str, Any], 
        res_map: Optional[Dict[str, Any]] = None,
        dev_map: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Normalizza una regola di inoltro porte garantendo la coesistenza di nomi porta eero (gateway/client) e dashboard (from/to)."""
        f = dict(fwd)
        raw_url = str(f.get("url") or "")
        f_id = str(f.get("id") or (raw_url.split("/")[-1] if raw_url else "") or "")
        ip_val = str(
            f.get("ip") 
            or f.get("ip_address") 
            or f.get("internal_ip") 
            or f.get("client_ip") 
            or f.get("host") 
            or f.get("target_ip") 
            or f.get("lan_ip") 
            or ""
        ).strip()
        desc = str(f.get("description") or f.get("name") or f.get("service") or "Custom Rule").strip()
        proto = str(f.get("protocol") or "tcp").lower().strip()

        # Porte: supporta gateway_port/client_port (Cloud eero nativo), port_from/port_to (Dashboard) o port singola
        port_ext = (
            f.get("port_from") 
            or f.get("gateway_port") 
            or f.get("external_port") 
            or f.get("wan_port") 
            or f.get("port") 
            or 0
        )
        port_int = (
            f.get("port_to") 
            or f.get("client_port") 
            or f.get("internal_port") 
            or f.get("lan_port") 
            or f.get("port") 
            or port_ext 
            or 0
        )

        try:
            port_ext = int(port_ext)
        except Exception:
            port_ext = 0
        try:
            port_int = int(port_int)
        except Exception:
            port_int = port_ext

        # Estrazione riferimento reservation (dict o stringa)
        raw_res = f.get("reservation") or f.get("reservation_id") or ""
        res_url = ""
        res_id = ""
        if isinstance(raw_res, dict):
            res_url = str(raw_res.get("url") or "")
            res_id = str(raw_res.get("id") or (res_url.split("/")[-1] if res_url else ""))
        elif isinstance(raw_res, str):
            res_url = raw_res
            res_id = raw_res.split("/")[-1] if "/" in raw_res else raw_res

        # Estrazione riferimento device (dict o stringa)
        raw_dev = f.get("device") or f.get("device_id") or ""
        dev_url = ""
        dev_id = ""
        mac_val = (f.get("mac") or f.get("mac_address") or "").lower().strip()
        if isinstance(raw_dev, dict):
            dev_url = str(raw_dev.get("url") or "")
            dev_id = str(raw_dev.get("id") or (dev_url.split("/")[-1] if dev_url else ""))
            if not mac_val:
                mac_val = (raw_dev.get("mac") or raw_dev.get("mac_address") or "").lower().strip()
            if not ip_val:
                ip_val = str(raw_dev.get("ip") or raw_dev.get("ip_address") or "").strip()
        elif isinstance(raw_dev, str):
            dev_url = raw_dev
            dev_id = raw_dev.split("/")[-1] if "/" in raw_dev else raw_dev

        # Se abbiamo dev_map, correlazione e arricchimento IP / MAC tramite device ID o URL
        if dev_map:
            matched_d = dev_map.get(dev_url) or dev_map.get(dev_id) or (dev_map.get(mac_val) if mac_val else None)
            if matched_d:
                if not ip_val:
                    ip_val = str(matched_d.get("ip") or "").strip()
                if not mac_val:
                    mac_val = (matched_d.get("mac") or "").lower().strip()

        # Se manca l'IP o MAC ma abbiamo la reservation correlata, arricchimento da res_map
        if res_map and (res_url or res_id):
            matched_r = res_map.get(res_url) or res_map.get(res_id)
            if matched_r:
                if not ip_val:
                    ip_val = str(matched_r.get("ip") or "").strip()
                if not mac_val:
                    mac_val = (matched_r.get("mac") or "").lower().strip()

        url_val = raw_url if isinstance(raw_url, str) and raw_url.startswith("/") else (f"/2.2/networks/{self.current_network_id}/forwards/{f_id}" if f_id else "")

        return {
            "id": f_id,
            "url": url_val,
            "ip": ip_val,
            "internal_ip": ip_val,
            "mac": mac_val,
            "mac_address": mac_val,
            "device": dev_url or dev_id,
            "device_id": dev_id,
            "port_from": port_ext,
            "port_to": port_int,
            "gateway_port": port_ext,
            "client_port": port_int,
            "external_port": port_ext,
            "internal_port": port_int,
            "protocol": proto,
            "description": desc,
            "name": desc,
            "reservation": res_url or res_id,
            "reservation_id": res_id,
            "enabled": bool(f.get("enabled", True)),
        }

    async def get_forwards_and_reservations(self) -> Dict[str, Any]:
        """Recupera le regole di inoltro porte e prenotazioni IP statico con normalizzazione universale."""
        if not self.current_network_id and not settings.demo_mode:
            try:
                await self.fetch_account_info()
            except Exception as e:
                log_event(logger, logging.WARNING, "log_eero.forwards_network_id_unresolved", error=str(e))

        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            raw_res = self._demo_state.get("reservations", [])
            raw_fwd = self._demo_state.get("forwards", [])
            return {
                "reservations": [self._normalize_reservation(r) for r in raw_res if isinstance(r, dict)],
                "forwards": [self._normalize_forward(f) for f in raw_fwd if isinstance(f, dict)],
            }

        # Nessuna rete risolta: evita richieste verso /networks/None/...
        if not self.current_network_id:
            return {"reservations": [], "forwards": []}

        async with self._client_session() as client:
            raw_res_payload = None
            raw_fwd_payload = None

            try:
                res_reservations = await client.get(
                    f"{EERO_API_BASE}/networks/{self.current_network_id}/reservations",
                    headers=self._get_headers()
                )
                if res_reservations.status_code == 200:
                    raw_res_payload = res_reservations.json()
                else:
                    log_event(logger, logging.WARNING, "log_eero.reservations_response_status", status=res_reservations.status_code, response=res_reservations.text)
            except Exception as e:
                log_event(logger, logging.WARNING, "log_eero.reservations_fetch_failed", error=str(e))

            try:
                res_forwards = await client.get(
                    f"{EERO_API_BASE}/networks/{self.current_network_id}/forwards",
                    headers=self._get_headers()
                )
                if res_forwards.status_code == 200:
                    raw_fwd_payload = res_forwards.json()
                else:
                    # Fallback su /port_forwards in caso di 404 o altro codice HTTP su /forwards
                    try:
                        res_pf = await client.get(
                            f"{EERO_API_BASE}/networks/{self.current_network_id}/port_forwards",
                            headers=self._get_headers()
                        )
                        if res_pf.status_code == 200:
                            raw_fwd_payload = res_pf.json()
                    except Exception:
                        pass
            except Exception as e:
                log_event(logger, logging.WARNING, "log_eero.forwards_fetch_failed", error=str(e))

            raw_res_data = raw_res_payload.get("data", raw_res_payload) if isinstance(raw_res_payload, dict) else (raw_res_payload or [])
            raw_fwd_data = raw_fwd_payload.get("data", raw_fwd_payload) if isinstance(raw_fwd_payload, dict) else (raw_fwd_payload or [])

            res_list = self._extract_raw_list(raw_res_data, "reservations")
            fwd_list = self._extract_raw_list(raw_fwd_data, "forwards")

            if not fwd_list:
                try:
                    res_net = await client.get(
                        f"{EERO_API_BASE}/networks/{self.current_network_id}",
                        headers=self._get_headers()
                    )
                    if res_net.status_code == 200:
                        net_data = res_net.json().get("data", {})
                        net_fwds = net_data.get("forwards") or net_data.get("port_forwards") or []
                        if isinstance(net_fwds, list):
                            fwd_list.extend(net_fwds)
                        elif isinstance(net_fwds, dict):
                            fwd_list.extend(net_fwds.values())
                except Exception:
                    pass

            cached_devices = []
            try:
                from app.services.poller import background_poller
                cached_devices = background_poller.get_cached_state().get("devices", [])
            except Exception:
                pass

            dev_map = {}
            for d in cached_devices:
                if isinstance(d, dict):
                    d_id = str(d.get("id") or "")
                    d_url = str(d.get("url") or "")
                    d_mac = (d.get("mac") or d.get("mac_address") or "").lower().strip()
                    d_ip = str(d.get("ip") or "").strip()
                    entry = {"id": d_id, "url": d_url, "mac": d_mac, "ip": d_ip}
                    if d_id:
                        dev_map[d_id] = entry
                    if d_url:
                        dev_map[d_url] = entry
                    if d_mac:
                        dev_map[d_mac] = entry
                    if d_ip:
                        dev_map[d_ip] = entry

            normalized_reservations = [self._normalize_reservation(r, cached_devices=cached_devices) for r in res_list]

            # Mappa per correlazione reservation -> port forwarding
            res_map = {}
            for r in normalized_reservations:
                if r.get("url"):
                    res_map[r["url"]] = r
                if r.get("id"):
                    res_map[r["id"]] = r
                if r.get("ip"):
                    res_map[r["ip"]] = r

            # Estrazione regole di port forwarding annidate direttamente dentro le prenotazioni
            for r_raw, r_norm in zip(res_list, normalized_reservations):
                nested_fwds = []
                if isinstance(r_raw, dict):
                    nested = (
                        r_raw.get("forwards") 
                        or r_raw.get("port_forwards") 
                        or r_raw.get("ports")
                        or r_raw.get("port_forward_rules")
                        or r_raw.get("rules")
                    )
                    if isinstance(nested, list):
                        nested_fwds = [f for f in nested if isinstance(f, dict)]
                    elif isinstance(nested, dict):
                        nested_fwds = [f for f in nested.values() if isinstance(f, dict)]
                
                for nf in nested_fwds:
                    enriched = dict(nf)
                    if not enriched.get("ip") and r_norm.get("ip"):
                        enriched["ip"] = r_norm["ip"]
                    if not enriched.get("mac") and r_norm.get("mac"):
                        enriched["mac"] = r_norm["mac"]
                    if not enriched.get("reservation") and r_norm.get("url"):
                        enriched["reservation"] = r_norm["url"]
                    fwd_list.append(enriched)

            # Normalizza e deduplica tutte le regole di port forward
            normalized_forwards = []
            seen_fwd_keys = set()
            for f in fwd_list:
                norm_f = self._normalize_forward(f, res_map=res_map, dev_map=dev_map)
                f_key = norm_f.get("id") or f"{norm_f.get('ip')}_{norm_f.get('port_from')}_{norm_f.get('port_to')}_{norm_f.get('protocol')}"
                if f_key not in seen_fwd_keys:
                    seen_fwd_keys.add(f_key)
                    normalized_forwards.append(norm_f)

            return {
                "reservations": normalized_reservations,
                "forwards": normalized_forwards,
            }

    async def add_reservation(
        self,
        ip: str,
        mac: str,
        description: Optional[str] = "Device"
    ) -> Dict[str, Any]:
        """Crea o aggiorna una prenotazione IP statico (DHCP Reservation) nel Cloud eero."""
        reservation = {
            "id": f"res_{mac.replace(':', '')}",
            "ip": ip,
            "mac": mac.lower(),
            "description": description or "Device"
        }
        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            self._demo_state["reservations"] = [
                r for r in self._demo_state.get("reservations", [])
                if (r.get("mac") or "").lower() != mac.lower() and r.get("ip") != ip
            ]
            self._demo_state["reservations"].append(reservation)
            return {"status": "success", "reservation": self._normalize_reservation(reservation)}

        async with self._client_session() as client:
            resp = await client.post(
                f"{EERO_API_BASE}/networks/{self.current_network_id}/reservations",
                json={"ip": ip, "mac": mac.lower(), "description": description or "Device"},
                headers=self._get_headers()
            )
            if resp.status_code not in (200, 201):
                resp_put = await client.put(
                    f"{EERO_API_BASE}/networks/{self.current_network_id}/reservations",
                    json={"ip": ip, "mac": mac.lower(), "description": description or "Device"},
                    headers=self._get_headers()
                )
                if resp_put.status_code not in (200, 201, 204):
                    raise RuntimeError(tr("eero.reservation_add_error", error=resp.text))
                data_out = resp_put.json().get("data", reservation)
                return {"status": "success", "reservation": self._normalize_reservation(data_out if isinstance(data_out, dict) else reservation)}
            data_out = resp.json().get("data", reservation)
            return {"status": "success", "reservation": self._normalize_reservation(data_out if isinstance(data_out, dict) else reservation)}

    async def delete_reservation(self, reservation_id: str) -> Dict[str, Any]:
        """Elimina una prenotazione IP statico dal Cloud eero."""
        clean_id = str(reservation_id).split("/")[-1].strip()
        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            self._demo_state["reservations"] = [
                r for r in self._demo_state.get("reservations", [])
                if r.get("id") != clean_id and (r.get("mac") or "").lower() != clean_id.lower() and r.get("ip") != clean_id
            ]
            return {"status": "success", "deleted": clean_id}

        async with self._client_session() as client:
            resp = await client.delete(
                f"{EERO_API_BASE}/networks/{self.current_network_id}/reservations/{clean_id}",
                headers=self._get_headers()
            )
            if resp.status_code not in (200, 204):
                raise RuntimeError(tr("eero.reservation_delete_error", error=resp.text))
            return {"status": "success", "deleted": clean_id}

    async def add_port_forward(
        self,
        ip: str,
        port_from: int,
        port_to: int,
        protocol: str = "tcp",
        description: str = "Custom Rule"
    ) -> Dict[str, Any]:
        """Aggiunge una regola di inoltro porte supportando sia la sintassi Cloud eero nativa sia i campi estesi."""
        rule_payload = {
            "ip": ip,
            "port_from": port_from,
            "port_to": port_to,
            "gateway_port": port_from,
            "client_port": port_to,
            "protocol": protocol.lower(),
            "description": description,
            "name": description,
        }
        rule_demo = {
            "id": f"fwd_{int(time.time())}",
            **rule_payload
        }
        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            self._demo_state["forwards"].append(rule_demo)
            return {"status": "success", "forward": self._normalize_forward(rule_demo)}

        async with self._client_session() as client:
            # 1. Prova prima con il payload compatibile Cloud eero standard (gateway_port / client_port)
            eero_payload = {
                "ip": ip,
                "gateway_port": port_from,
                "client_port": port_to,
                "protocol": protocol.lower(),
                "description": description,
            }
            resp = await client.post(
                f"{EERO_API_BASE}/networks/{self.current_network_id}/forwards",
                json=eero_payload,
                headers=self._get_headers()
            )
            if resp.status_code not in (200, 201):
                # Fallback con port_from / port_to
                resp_fallback = await client.post(
                    f"{EERO_API_BASE}/networks/{self.current_network_id}/forwards",
                    json=rule_payload,
                    headers=self._get_headers()
                )
                if resp_fallback.status_code not in (200, 201):
                    raise RuntimeError(tr("eero.port_forward_add_error", error=resp.text))
                data_out = resp_fallback.json().get("data", rule_demo)
                return {"status": "success", "forward": self._normalize_forward(data_out if isinstance(data_out, dict) else rule_demo)}

            data_out = resp.json().get("data", rule_demo)
            return {"status": "success", "forward": self._normalize_forward(data_out if isinstance(data_out, dict) else rule_demo)}

    async def delete_port_forward(self, forward_id: str) -> Dict[str, Any]:
        """Elimina una regola di inoltro porte."""
        clean_id = str(forward_id).split("/")[-1].strip()
        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            self._demo_state["forwards"] = [f for f in self._demo_state["forwards"] if f.get("id") != clean_id]
            return {"status": "success", "deleted": clean_id}

        async with self._client_session() as client:
            resp = await client.delete(
                f"{EERO_API_BASE}/networks/{self.current_network_id}/forwards/{clean_id}",
                headers=self._get_headers()
            )
            if resp.status_code not in (200, 204):
                raise RuntimeError(tr("eero.port_forward_delete_error", error=resp.text))
            return {"status": "success", "deleted": clean_id}

    # =========================================================================
    # GESTIONE PROFILI UTENTE CLOUD (FAMILY PROFILES / USERS)
    # =========================================================================
    def _normalize_profile(self, p: Dict[str, Any]) -> Dict[str, Any]:
        """Normalizza un profilo utente del Cloud eero."""
        profile = dict(p)
        prof_id = str(profile.get("id") or profile.get("url", "").split("/")[-1])
        profile["id"] = prof_id
        if not profile.get("name"):
            # Profiles are cached by the poller and rendered later: keep ``name`` English and ship
            # ``name_i18n`` so the UI can pick the viewer's language via localized(p, 'name').
            profile["name_i18n"] = tr_all("profiles.default_name")
            profile["name"] = profile["name_i18n"]["en"]
        profile["paused"] = bool(profile.get("paused", False))
        
        # Normalizzazione lista dispositivi associati
        raw_devices = profile.get("devices") or []
        normalized_devs = []
        if isinstance(raw_devices, list):
            for d in raw_devices:
                if isinstance(d, dict):
                    d_id = str(d.get("id") or d.get("url", "").split("/")[-1])
                    d_mac = (d.get("mac") or d.get("mac_address") or "").lower()
                    normalized_devs.append({
                        "id": d_id,
                        "url": d.get("url") or f"/2.2/devices/{d_id}",
                        "mac": d_mac,
                        "nickname": d.get("nickname") or d.get("hostname") or d.get("display_name") or d_mac,
                        "hostname": d.get("hostname") or "",
                        "ip": d.get("ip") or d.get("ipv4") or "",
                        "connected": bool(d.get("connected", False)),
                        "paused": bool(d.get("paused", False)),
                    })
                elif isinstance(d, str):
                    d_id = d.split("/")[-1]
                    normalized_devs.append({
                        "id": d_id,
                        "url": d if "/" in d else f"/2.2/devices/{d_id}",
                        "mac": "",
                        "nickname": d_id,
                        "connected": True,
                    })
        profile["devices"] = normalized_devs
        profile["device_count"] = len(normalized_devs)
        return profile

    async def get_profiles(self) -> List[Dict[str, Any]]:
        """Recupera l'elenco dei profili utente configurati nel Cloud eero e sincronizzati con il DB locale."""
        if settings.demo_mode or not self.is_authenticated or (self.user_token and self.user_token.startswith("demo_")):
            profiles = self._get_demo_profiles()
        else:
            if not self.current_network_id:
                await self.fetch_account_info()

            if not self.current_network_id:
                profiles = []
            else:
                raw_list = []
                async with self._client_session() as client:
                    for endpoint in [
                        f"{EERO_API_BASE}/networks/{self.current_network_id}/profiles",
                        f"https://api-user.e2ro.com/2.2/networks/{self.current_network_id}/profiles",
                        f"{EERO_API_BASE}/profiles",
                        f"https://api-user.e2ro.com/2.2/profiles"
                    ]:
                        try:
                            resp = await client.get(endpoint, headers=self._get_headers(), cookies=self._get_cookies())
                            if resp.status_code == 200:
                                res_json = resp.json()
                                raw_list = res_json.get("data", res_json) if isinstance(res_json, dict) else res_json
                                if isinstance(raw_list, list) and raw_list:
                                    break
                            else:
                                log_event(logger, logging.WARNING, "log_eero.profiles_endpoint_status", endpoint=endpoint, status=resp.status_code, response=resp.text)
                        except Exception as e:
                            log_event(logger, logging.WARNING, "log_eero.profiles_endpoint_failed", endpoint=endpoint, error=str(e))

                profiles = []
                if isinstance(raw_list, list):
                    for p in raw_list:
                        try:
                            if isinstance(p, dict):
                                profiles.append(self._normalize_profile(p))
                        except Exception as ex:
                            log_event(logger, logging.ERROR, "log_eero.profile_item_normalize_failed", error=str(ex))

        all_devs = []
        try:
            all_devs = await self.get_devices()
            dev_lookup = {}
            for d in all_devs:
                if d.get("id"):
                    dev_lookup[str(d["id"])] = d
                if d.get("mac"):
                    dev_lookup[d["mac"].lower()] = d
                if d.get("url"):
                    dev_lookup[d["url"]] = d

            for prof in profiles:
                enriched_pdevs = []
                for pdev in prof.get("devices", []):
                    p_id = str(pdev.get("id") or "")
                    p_mac = (pdev.get("mac") or "").lower()
                    p_url = pdev.get("url") or ""
                    match = dev_lookup.get(p_id) or dev_lookup.get(p_mac) or dev_lookup.get(p_url)
                    if match:
                        merged = dict(pdev)
                        merged.update({k: v for k, v in match.items() if v})
                        enriched_pdevs.append(merged)
                    else:
                        enriched_pdevs.append(pdev)
                prof["devices"] = enriched_pdevs
        except Exception as enrich_ex:
            log_event(logger, logging.WARNING, "log_eero.profile_enrichment_warning", error=str(enrich_ex))

        # Sincronizzazione e override con il Database Locale (SQLite)
        try:
            from app.services.db import db_service
            metadata_map = await db_service.get_all_device_metadata()

            for prof in profiles:
                prof_id = prof.get("id")
                filtered_devs = []
                for pd in prof.get("devices", []):
                    pd_mac = (pd.get("mac") or "").lower()
                    pd_id = str(pd.get("id") or "")
                    pd_url = pd.get("url") or ""
                    meta = metadata_map.get(pd_mac) or metadata_map.get(pd_id) or metadata_map.get(pd_url) or {}
                    override_pid = meta.get("profile_id")
                    if override_pid == "NONE":
                        continue
                    elif override_pid and override_pid != prof_id:
                        continue
                    filtered_devs.append(pd)
                prof["devices"] = filtered_devs

            for d in all_devs:
                d_mac = (d.get("mac") or "").lower()
                d_id = str(d.get("id") or "")
                d_url = d.get("url") or ""
                meta = metadata_map.get(d_mac) or metadata_map.get(d_id) or metadata_map.get(d_url) or {}
                override_pid = meta.get("profile_id")
                if override_pid and override_pid != "NONE":
                    target_p = next((p for p in profiles if p.get("id") == override_pid or p.get("url", "").endswith(override_pid)), None)
                    if target_p:
                        already_in = any((x.get("mac") or "").lower() == d_mac or str(x.get("id") or "") == d_id for x in target_p.get("devices", []))
                        if not already_in:
                            target_p["devices"].append(d)

            for prof in profiles:
                prof["device_count"] = len(prof.get("devices", []))
        except Exception as db_ex:
            log_event(logger, logging.WARNING, "log_eero.profile_overrides_sync_failed", error=str(db_ex))

        return profiles

    async def create_profile(self, name: str, device_ids: Optional[List[str]] = None) -> Dict[str, Any]:
        """Crea un nuovo profilo utente nel Cloud eero."""
        if not name or not name.strip():
            raise ValueError(tr("eero.profile_name_empty"))
        
        name = name.strip()
        device_ids = device_ids or []

        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            new_id = f"prof_{int(time.time())}"
            assigned_devs = []
            for d in self._demo_state.get("devices", []):
                d_id = str(d.get("id"))
                d_mac = (d.get("mac") or "").lower()
                if d_id in device_ids or d_mac in [x.lower() for x in device_ids]:
                    assigned_devs.append({
                        "id": d_id,
                        "url": f"/2.2/devices/{d_id}",
                        "mac": d_mac,
                        "nickname": d.get("nickname") or d.get("hostname"),
                        "hostname": d.get("hostname") or "",
                        "ip": d.get("ip") or "",
                        "connected": bool(d.get("connected", False)),
                        "paused": bool(d.get("paused", False)),
                    })
                    # Rimuovi da eventuali altri profili demo
                    for p in self._demo_state.get("profiles", []):
                        p["devices"] = [x for x in p.get("devices", []) if str(x.get("id")) != d_id and (x.get("mac") or "").lower() != d_mac]

            new_profile = {
                "id": new_id,
                "url": f"/2.2/profiles/{new_id}",
                "name": name,
                "paused": False,
                "devices": assigned_devs,
                "device_count": len(assigned_devs)
            }
            if "profiles" not in self._demo_state:
                self._demo_state["profiles"] = []
            self._demo_state["profiles"].append(new_profile)
            return {"status": "success", "profile": new_profile}

        formatted_devices = [f"/2.2/devices/{d}" if not d.startswith("/2.2/") else d for d in device_ids]
        payload = {"name": name, "devices": formatted_devices}

        async with self._client_session() as client:
            resp = await client.post(
                f"{EERO_API_BASE}/networks/{self.current_network_id}/profiles",
                json=payload,
                headers=self._get_headers()
            )
            if resp.status_code not in (200, 201):
                raise RuntimeError(tr("eero.profile_create_error", error=resp.text))
            created = resp.json().get("data", payload)
            return {"status": "success", "profile": self._normalize_profile(created)}

    async def update_profile(
        self,
        profile_id: str,
        name: Optional[str] = None,
        paused: Optional[bool] = None,
        device_ids: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Aggiorna le informazioni o i dispositivi associati a un profilo eero."""
        clean_id = str(profile_id).split("/")[-1]

        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            for p in self._demo_state.get("profiles", []):
                if p["id"] == clean_id or p.get("url", "").endswith(clean_id):
                    if name is not None:
                        p["name"] = name.strip()
                    if paused is not None:
                        p["paused"] = paused
                    if device_ids is not None:
                        assigned_devs = []
                        for d in self._demo_state.get("devices", []):
                            d_id = str(d.get("id"))
                            d_mac = (d.get("mac") or "").lower()
                            if d_id in device_ids or d_mac in [x.lower() for x in device_ids] or any(x.endswith(f"/{d_id}") for x in device_ids):
                                assigned_devs.append({
                                    "id": d_id,
                                    "url": f"/2.2/devices/{d_id}",
                                    "mac": d_mac,
                                    "nickname": d.get("nickname") or d.get("hostname"),
                                    "hostname": d.get("hostname") or "",
                                    "ip": d.get("ip") or "",
                                    "connected": bool(d.get("connected", False)),
                                    "paused": bool(d.get("paused", False)),
                                })
                        p["devices"] = assigned_devs
                        p["device_count"] = len(assigned_devs)
                    return {"status": "success", "profile": p}
            raise ValueError(tr("eero.demo_profile_not_found", profile_id=clean_id))

        if not self.current_network_id:
            await self.fetch_account_info()

        formatted_urls = []
        clean_ids = []
        if device_ids is not None:
            for d in device_ids:
                d_str = str(d).strip()
                if not d_str:
                    continue
                c_id = d_str.split("/")[-1]
                clean_ids.append(c_id)
                if d_str.startswith("/2.2/"):
                    formatted_urls.append(d_str)
                elif d_str.startswith("/"):
                    formatted_urls.append(f"/2.2{d_str}")
                else:
                    formatted_urls.append(f"/2.2/devices/{d_str}")

        payloads = []
        base_p: Dict[str, Any] = {}
        if name is not None:
            base_p["name"] = name.strip()
        if paused is not None:
            base_p["paused"] = paused

        if device_ids is not None:
            p1 = dict(base_p)
            p1["devices"] = formatted_urls
            payloads.append(p1)

            p2 = dict(base_p)
            p2["devices"] = clean_ids
            payloads.append(p2)

            payloads.append({"devices": formatted_urls})
            payloads.append({"devices": clean_ids})
        else:
            payloads.append(base_p)

        headers = self._get_headers()
        endpoints = []
        if str(profile_id).startswith("/2.2/"):
            endpoints.append(f"https://api-user.e2ro.com{profile_id}")

        if self.current_network_id:
            endpoints.append(f"{EERO_API_BASE}/networks/{self.current_network_id}/profiles/{clean_id}")
            endpoints.append(f"{EERO_API_BASE}/networks/{self.current_network_id}/profile/{clean_id}")

        endpoints.append(f"{EERO_API_BASE}/profiles/{clean_id}")

        methods = ["PUT", "POST", "PATCH"]

        async with self._client_session() as client:
            last_err = ""
            for url in endpoints:
                for method in methods:
                    for payload in payloads:
                        try:
                            log_event(logger, logging.INFO, "log_eero.profile_update_attempt", method=method, url=url, payload=payload)
                            if method == "PUT":
                                resp = await client.put(url, json=payload, headers=headers)
                            elif method == "POST":
                                resp = await client.post(url, json=payload, headers=headers)
                            else:
                                resp = await client.patch(url, json=payload, headers=headers)

                            if resp.status_code in (200, 201, 204):
                                data = resp.json().get("data", payload) if (resp.status_code in (200, 201) and resp.text) else payload
                                log_event(logger, logging.INFO, "log_eero.profile_updated", profile_id=clean_id, status=resp.status_code, method=method, url=url)
                                return {"status": "success", "profile": self._normalize_profile(data)}
                            last_err = f"{resp.status_code}: {resp.text}"
                        except Exception as ex:
                            last_err = str(ex)
            raise RuntimeError(tr("eero.profile_update_error", error=last_err))

    async def delete_profile(self, profile_id: str) -> Dict[str, Any]:
        """Elimina un profilo utente da eero Cloud."""
        clean_id = str(profile_id).split("/")[-1]

        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            self._demo_state["profiles"] = [
                p for p in self._demo_state.get("profiles", [])
                if p["id"] != clean_id and not p.get("url", "").endswith(clean_id)
            ]
            return {"status": "success", "deleted": clean_id}

        if not self.current_network_id:
            await self.fetch_account_info()

        headers = self._get_headers()
        endpoints = []
        if str(profile_id).startswith("/2.2/"):
            endpoints.append(f"https://api-user.e2ro.com{profile_id}")
        if self.current_network_id:
            endpoints.append(f"{EERO_API_BASE}/networks/{self.current_network_id}/profiles/{clean_id}")
        endpoints.append(f"{EERO_API_BASE}/profiles/{clean_id}")

        async with self._client_session() as client:
            last_err = ""
            for url in endpoints:
                try:
                    resp = await client.delete(url, headers=headers)
                    if resp.status_code in (200, 204):
                        return {"status": "success", "deleted": clean_id}
                    last_err = f"{resp.status_code}: {resp.text}"
                except Exception as ex:
                    last_err = str(ex)
            raise RuntimeError(tr("eero.profile_delete_error", error=last_err))

    async def set_profile_paused(self, profile_id: str, paused: bool) -> Dict[str, Any]:
        """Mette in pausa o riattiva la connessione di tutti i dispositivi del profilo."""
        clean_id = str(profile_id).split("/")[-1]

        target_prof = None
        # 1. Prova aggiornamento a livello profilo Cloud
        try:
            res = await self.update_profile(profile_id=profile_id, paused=paused)
            target_prof = res.get("profile")
        except Exception as ex:
            log_event(logger, logging.WARNING, "log_eero.profile_pause_cloud_warning", profile_id=clean_id, error=ex)

        # 2. Pausa/riattiva tutti i singoli dispositivi associati al profilo (garantito su Cloud eero)
        try:
            profiles = await self.get_profiles()
            target = next((p for p in profiles if p["id"] == clean_id or p.get("url", "").endswith(clean_id)), None)
            if target:
                target_prof = target
                for dev in target.get("devices", []):
                    d_id = str(dev.get("id") or dev.get("url", "").split("/")[-1] or dev.get("mac"))
                    if d_id:
                        try:
                            await self.update_device(device_id=d_id, paused=paused)
                        except Exception as d_ex:
                            log_event(logger, logging.WARNING, "log_eero.profile_device_pause_failed", device_id=d_id, error=str(d_ex))
        except Exception as ex:
            log_event(logger, logging.WARNING, "log_eero.profile_pause_devices_failed", profile_id=clean_id, error=ex)

        if not target_prof:
            target_prof = {"id": clean_id, "paused": paused}
        else:
            target_prof["paused"] = paused

        return {"status": "success", "profile": target_prof, "paused": paused}

    async def assign_device_to_profile(self, device_id_or_mac: str, profile_id: Optional[str]) -> Dict[str, Any]:
        """
        Assegna, sposta o rimuove un dispositivo da un profilo utente.
        Se profile_id è None o stringa vuota, il dispositivo viene rimosso dal profilo attuale.
        """
        if not device_id_or_mac:
            raise ValueError(tr("eero.device_id_missing"))

        dev_key = str(device_id_or_mac).strip()
        clean_target_pid = str(profile_id).split("/")[-1] if profile_id else None

        if settings.demo_mode or not self.is_authenticated or self.user_token.startswith("demo_"):
            target_dev = None
            for d in self._demo_state.get("devices", []):
                if str(d.get("id")) == dev_key or (d.get("mac") or "").lower() == dev_key.lower():
                    target_dev = d
                    break
            
            if not target_dev:
                target_dev = {"id": dev_key, "mac": dev_key if ":" in dev_key else "", "nickname": dev_key}

            dev_id = str(target_dev.get("id"))
            dev_mac = (target_dev.get("mac") or "").lower()

            # 1. Rimuovi il dispositivo da tutti i profili esistenti
            for p in self._demo_state.get("profiles", []):
                p["devices"] = [
                    x for x in p.get("devices", [])
                    if str(x.get("id")) != dev_id and (x.get("mac") or "").lower() != dev_mac
                ]
                p["device_count"] = len(p["devices"])

            # 2. Se è specificato un profilo di destinazione, aggiungilo
            if clean_target_pid:
                assigned = False
                for p in self._demo_state.get("profiles", []):
                    if p["id"] == clean_target_pid or p.get("url", "").endswith(clean_target_pid):
                        p["devices"].append({
                            "id": dev_id,
                            "url": f"/2.2/devices/{dev_id}",
                            "mac": dev_mac,
                            "nickname": target_dev.get("nickname") or target_dev.get("hostname") or dev_key,
                            "hostname": target_dev.get("hostname") or "",
                            "ip": target_dev.get("ip") or "",
                            "connected": bool(target_dev.get("connected", False)),
                            "paused": bool(target_dev.get("paused", False)),
                        })
                        p["device_count"] = len(p["devices"])
                        assigned = True
                        break
                if not assigned:
                    raise ValueError(tr("eero.target_profile_not_found", profile_id=clean_target_pid))

            return {"status": "success", "device": dev_key, "assigned_profile_id": clean_target_pid}

        # -------------------------------------------------------------
        # MODALITÀ CLOUD REALE EERO
        # -------------------------------------------------------------
        if not self.current_network_id:
            await self.fetch_account_info()

        all_network_devices = await self.get_devices()

        # Risoluzione univoca del dispositivo (trova ID eero, MAC e URL risorsa)
        matched_net_dev = None
        for d in all_network_devices:
            d_mac = (d.get("mac") or "").lower()
            d_id = str(d.get("id") or "")
            d_url = d.get("url") or ""
            d_nick = (d.get("nickname") or d.get("hostname") or "").lower()
            if (dev_key.lower() == d_mac) or (dev_key == d_id) or (d_url.endswith(f"/{dev_key}")) or (dev_key.lower() == d_nick):
                matched_net_dev = d
                break

        target_mac = (matched_net_dev.get("mac") or "").lower() if matched_net_dev else (dev_key.lower() if ":" in dev_key or "-" in dev_key else "")
        target_id = str(matched_net_dev.get("id") or "") if matched_net_dev else dev_key
        target_url = matched_net_dev.get("url") if matched_net_dev else (f"/2.2/devices/{target_id}" if not target_id.startswith("/2.2/") else target_id)
        if not target_url.startswith("/2.2/devices/"):
            target_url = f"/2.2/devices/{target_id}"

        clean_dev_id = target_id.split("/")[-1] if "/" in target_id else target_id

        log_event(
            logger, logging.INFO, "log_eero.device_profile_assign_resolved",
            dev_key=dev_key, target_mac=target_mac, device_id=clean_dev_id, url=target_url, profile_id=clean_target_pid,
        )

        # 1. Salva la modifica nel Database Locale per garantire persistenza ed effetto immediato
        try:
            from app.services.db import db_service
            keys_to_save = set()
            if target_mac:
                keys_to_save.add(target_mac.lower())
            if clean_dev_id:
                keys_to_save.add(clean_dev_id)
            if dev_key:
                keys_to_save.add(dev_key.lower())

            for k in keys_to_save:
                await db_service.upsert_device_metadata(
                    mac_address=k,
                    profile_id=clean_target_pid if clean_target_pid else "NONE"
                )
            log_event(logger, logging.INFO, "log_eero.device_profile_mapping_persisted", keys=keys_to_save, profile_id=clean_target_pid or "NONE")
        except Exception as db_err:
            log_event(logger, logging.ERROR, "log_eero.device_profile_mapping_persist_failed", error=str(db_err))

        # 2. Tenta la sincronizzazione diretta su eero Cloud (best effort)
        try:
            headers = self._get_headers()
            async with self._client_session() as client:
                if not clean_target_pid:
                    unassign_endpoints = [
                        (f"{EERO_API_BASE}/networks/{self.current_network_id}/devices/{clean_dev_id}/profile", "DELETE", None),
                        (f"{EERO_API_BASE}/devices/{clean_dev_id}/profile", "DELETE", None),
                    ]
                    for url, method, payload in unassign_endpoints:
                        try:
                            if method == "DELETE":
                                await client.delete(url, headers=headers)
                        except Exception:
                            pass
                elif clean_target_pid:
                    assign_endpoints = [
                        (f"{EERO_API_BASE}/networks/{self.current_network_id}/profiles/{clean_target_pid}/devices", "POST", {"devices": [target_url]}),
                        (f"{EERO_API_BASE}/networks/{self.current_network_id}/devices/{clean_dev_id}/profile", "POST", {"profile_id": clean_target_pid}),
                    ]
                    for url, method, payload in assign_endpoints:
                        try:
                            await client.post(url, json=payload, headers=headers)
                        except Exception:
                            pass
        except Exception as cloud_ex:
            logger.debug(f"Direct cloud profile sync attempt finished: {cloud_ex}")

        return {"status": "success", "device": dev_key, "assigned_profile_id": clean_target_pid}

    # =========================================================================
    # SIMULATORE DEMO MODE (FALLBACK & TESTING REALISTICO)
    # =========================================================================
    def _init_demo_state(self) -> Dict[str, Any]:
        now_iso = datetime.now(timezone.utc).isoformat()
        
        # 1. Rete Demo 1: Residenziale Mesh 6E (Casa Rossi)
        net1 = {
            "account": {
                "name": "Mario Rossi",
                "email": "mario.rossi@homelab.local",
                "phone": "+39 340 1234567"
            },
            "network": {
                "id": "network_demo_mesh_01",
                "name": "Casa Rossi Mesh 6E",
                "status": "online",
                "public_ip": "93.42.178.105",
                "gateway_ip": "192.168.4.1",
                "subnet_mask": "255.255.252.0",
                "dns_servers": ["1.1.1.1", "1.0.0.1"],
                "isp": "TIM FTTH 1Gbps / 300Mbps",
                "ipv6_enabled": True,
                "upnp_enabled": True,
                "band_steering_enabled": True,
                "health_score": 98,
            },
            "guest_network": {
                "enabled": True,
                "name": "Casa Rossi - Ospiti",
                "password": "OspitiSicuri2026!",
            },
            "speedtest": {
                "download_mbps": 912.45,
                "upload_mbps": 298.10,
                "ping_ms": 9.2,
                "jitter": 1.1,
                "date": now_iso,
            },
            "eeros": [
                {
                    "id": "eero_01_gateway",
                    "serial": "GW-EERO6E-001",
                    "name": "Gateway Soggiorno",
                    "model": "eero Pro 6E (K010001)",
                    "is_gateway": True,
                    "wired": True,
                    "status": "online",
                    "ip": "192.168.4.1",
                    "mac": "70:54:D2:11:22:33",
                    "os_version": "v7.5.2-192",
                    "led_on": True,
                    "backhaul_type": "Gateway (WAN)",
                    "connected_clients_count": 8,
                },
                {
                    "id": "eero_02_studio",
                    "serial": "EERO6E-002-STUDIO",
                    "name": "Studio & Server Room",
                    "model": "eero Pro 6E (K010001)",
                    "is_gateway": False,
                    "wired": True,
                    "status": "online",
                    "ip": "192.168.4.2",
                    "mac": "70:54:D2:44:55:66",
                    "os_version": "v7.5.2-192",
                    "led_on": True,
                    "backhaul_type": "Ethernet (1.0 Gbps)",
                    "connected_clients_count": 5,
                },
                {
                    "id": "eero_03_camera",
                    "serial": "EERO6E-003-BEDROOM",
                    "name": "Camera da Letto",
                    "model": "eero 6+ (R010001)",
                    "is_gateway": False,
                    "wired": False,
                    "status": "online",
                    "ip": "192.168.4.3",
                    "mac": "70:54:D2:77:88:99",
                    "os_version": "v7.5.2-192",
                    "led_on": False,
                    "backhaul_type": "Wireless Mesh (5 GHz / -52 dBm)",
                    "connected_clients_count": 4,
                },
            ],
            "devices": [
                {
                    "id": "dev_01",
                    "mac": "B4:2E:99:A1:01:10",
                    "hostname": "MacBook-Pro-M3",
                    "manufacturer": "Apple",
                    "model_name": "MacBook Pro 14-inch",
                    "last_active": "2026-11-07T09:12:00Z",
                    "is_guest": False,
                    "phy_type": "WIFI7",
                    "channel_width": "160 MHZ",
                    "nickname": "MacBook Pro Lavoro",
                    "ip": "192.168.4.101",
                    "ipv6_addresses": ["2001:db8:1a:2b::101", "2001:db8:1a:2b:89ab:cdef:1234:5678"],
                    "ipv6_link_local": ["fe80::b62e:99ff:fea1:0110"],
                    "connected": True,
                    "wireless": True,
                    "connection_type": "wireless",
                    "wireless_band": "6GHz",
                    "frequency_band": "6 GHz",
                    "channel": 69,
                    "signal_rssi": -48,
                    "rx_bitrate": "2400.0 MBit/s",
                    "phy_rate": "2400.0 MBit/s",
                    "connected_eero_id": "eero_02_studio",
                    "connected_eero_name": "Studio & Server Room",
                    "download_rate_mbps": 42.8,
                    "upload_rate_mbps": 5.2,
                    "rx_bytes": 14200500100,
                    "tx_bytes": 3890200400,
                    "paused": False,
                },
                {
                    "id": "dev_02",
                    "mac": "00:11:32:9F:88:44",
                    "hostname": "Synology-DS920Plus",
                    "nickname": "Home NAS & Media Server",
                    "ip": "192.168.4.10",
                    "ipv6_addresses": ["2001:db8:1a:2b::10"],
                    "ipv6_link_local": ["fe80::211:32ff:fe9f:8844"],
                    "connected": True,
                    "wireless": False,
                    "wired": True,
                    "connection_type": "wired",
                    "wireless_band": "Ethernet",
                    "frequency_band": "Ethernet",
                    "channel": None,
                    "signal_rssi": None,
                    "ethernet_speed": "1.0 Gbps",
                    "connected_eero_id": "eero_02_studio",
                    "connected_eero_name": "Studio & Server Room",
                    "download_rate_mbps": 88.4,
                    "upload_rate_mbps": 12.1,
                    "rx_bytes": 48900200100,
                    "tx_bytes": 19400100200,
                    "paused": False,
                },
                {
                    "id": "dev_03",
                    "mac": "F4:F5:DB:33:44:55",
                    "hostname": "iPhone-15-Pro",
                    "manufacturer": "Apple",
                    "model_name": "iPhone 15 Pro",
                    "last_active": "2026-11-07T09:30:00Z",
                    "is_guest": False,
                    "phy_type": "WIFI6",
                    "channel_width": "80 MHZ",
                    "nickname": "iPhone Personale",
                    "ip": "192.168.4.110",
                    "ipv6_addresses": ["2001:db8:1a:2b:f4f5:dbff:fe33:4455"],
                    "ipv6_link_local": ["fe80::f6f5:dbff:fe33:4455"],
                    "connected": True,
                    "wireless": True,
                    "connection_type": "wireless",
                    "wireless_band": "5GHz",
                    "frequency_band": "5 GHz",
                    "channel": 44,
                    "signal_rssi": -55,
                    "rx_bitrate": "866.0 MBit/s",
                    "phy_rate": "866.0 MBit/s",
                    "connected_eero_id": "eero_01_gateway",
                    "connected_eero_name": "Gateway Soggiorno",
                    "download_rate_mbps": 6.2,
                    "upload_rate_mbps": 0.8,
                    "rx_bytes": 5400200100,
                    "tx_bytes": 1200400100,
                    "paused": False,
                },
                {
                    "id": "dev_04",
                    "mac": "28:70:4E:88:99:AA",
                    "hostname": "Sony-Bravia-OLED-4K",
                    "manufacturer": "Sony",
                    "model_name": "BRAVIA XR A80L",
                    "last_active": "2026-11-06T22:05:00Z",
                    "is_guest": False,
                    "phy_type": "WIFI5",
                    "channel_width": "80 MHZ",
                    "nickname": "Smart TV OLED 65\"",
                    "ip": "192.168.4.120",
                    "connected": True,
                    "wireless": True,
                    "connection_type": "wireless",
                    "wireless_band": "5GHz",
                    "frequency_band": "5 GHz",
                    "channel": 36,
                    "signal_rssi": -62,
                    "rx_bitrate": "433.0 MBit/s",
                    "phy_rate": "433.0 MBit/s",
                    "connected_eero_id": "eero_01_gateway",
                    "connected_eero_name": "Gateway Soggiorno",
                    "download_rate_mbps": 25.4,
                    "upload_rate_mbps": 0.5,
                    "rx_bytes": 28900400100,
                    "tx_bytes": 850100200,
                    "paused": False,
                },
                {
                    "id": "dev_05",
                    "mac": "A8:5E:45:12:34:56",
                    "hostname": "PlayStation-5",
                    "nickname": "PS5 Pro Console",
                    "ip": "192.168.4.125",
                    "connected": True,
                    "wireless": False,
                    "wired": True,
                    "connection_type": "wired",
                    "wireless_band": "Ethernet",
                    "frequency_band": "Ethernet",
                    "channel": None,
                    "signal_rssi": None,
                    "ethernet_speed": "1.0 Gbps",
                    "connected_eero_id": "eero_01_gateway",
                    "connected_eero_name": "Gateway Soggiorno",
                    "download_rate_mbps": 0.0,
                    "upload_rate_mbps": 0.0,
                    "rx_bytes": 19400200100,
                    "tx_bytes": 4500100200,
                    "paused": False,
                },
                {
                    "id": "dev_06",
                    "mac": "DC:A6:32:88:77:66",
                    "hostname": "HomeAssistant-Yellow",
                    "nickname": "Home Assistant Hub",
                    "ip": "192.168.4.20",
                    "connected": True,
                    "wireless": False,
                    "wired": True,
                    "connection_type": "wired",
                    "wireless_band": "Ethernet",
                    "frequency_band": "Ethernet",
                    "channel": None,
                    "signal_rssi": None,
                    "ethernet_speed": "1.0 Gbps",
                    "connected_eero_id": "eero_02_studio",
                    "connected_eero_name": "Studio & Server Room",
                    "download_rate_mbps": 0.8,
                    "upload_rate_mbps": 0.4,
                    "rx_bytes": 350200100,
                    "tx_bytes": 120400100,
                    "paused": False,
                },
                {
                    "id": "dev_07",
                    "mac": "5C:02:72:11:22:33",
                    "hostname": "Shelly-Pro-4PM",
                    "manufacturer": "Allterco Robotics",
                    "model_name": "Shelly Pro 4PM",
                    "last_active": "2026-11-07T09:31:00Z",
                    "is_guest": False,
                    "phy_type": "WIFI4",
                    "channel_width": "20 MHZ",
                    "nickname": "Quadro Elettrico Domotica",
                    "ip": "192.168.4.55",
                    "connected": True,
                    "wireless": True,
                    "connection_type": "wireless",
                    "wireless_band": "2.4GHz",
                    "frequency_band": "2.4 GHz",
                    "channel": 6,
                    "signal_rssi": -65,
                    "rx_bitrate": "72.0 MBit/s",
                    "phy_rate": "72.0 MBit/s",
                    "connected_eero_id": "eero_03_camera",
                    "connected_eero_name": "Camera da Letto",
                    "download_rate_mbps": 0.1,
                    "upload_rate_mbps": 0.1,
                    "rx_bytes": 120400100,
                    "tx_bytes": 85020010,
                    "paused": False,
                },
                {
                    "id": "dev_08",
                    "mac": "E0:4F:43:AA:BB:CC",
                    "hostname": "Apple-iPad-Air",
                    "manufacturer": "Apple",
                    "model_name": "iPad Air",
                    "last_active": "2026-11-04T18:40:00Z",
                    "is_guest": True,
                    "phy_type": "WIFI6",
                    "channel_width": "40 MHZ",
                    "nickname": "iPad Cucina / Ricette",
                    "ip": "192.168.4.135",
                    "connected": False,
                    "wireless": True,
                    "connection_type": "wireless",
                    "wireless_band": "5GHz",
                    "frequency_band": "5 GHz",
                    "channel": 44,
                    "signal_rssi": None,
                    "rx_bitrate": None,
                    "phy_rate": None,
                    "connected_eero_id": "eero_01_gateway",
                    "connected_eero_name": "Gateway Soggiorno",
                    "download_rate_mbps": 0.0,
                    "upload_rate_mbps": 0.0,
                    "rx_bytes": 4100200100,
                    "tx_bytes": 980100200,
                    "paused": False,
                },
                {
                    "id": "dev_09",
                    "mac": "AC:BC:32:44:55:66",
                    "hostname": "Nest-Doorbell-Battery",
                    "nickname": "Videocitofono Ingresso",
                    "ip": "192.168.4.140",
                    "connected": True,
                    "wireless": True,
                    "connection_type": "wireless",
                    "wireless_band": "5GHz",
                    "frequency_band": "5 GHz",
                    "channel": 36,
                    "signal_rssi": -52,
                    "rx_bitrate": "150.0 MBit/s",
                    "phy_rate": "150.0 MBit/s",
                    "connected_eero_id": "eero_01_gateway",
                    "connected_eero_name": "Gateway Soggiorno",
                    "download_rate_mbps": 1.2,
                    "upload_rate_mbps": 2.8,
                    "rx_bytes": 8900400100,
                    "tx_bytes": 15400200300,
                    "paused": False,
                },
                {
                    "id": "dev_10",
                    "mac": "7C:49:EB:12:34:78",
                    "hostname": "Sonos-Era-300-L",
                    "nickname": "Sonos Speaker Salone",
                    "ip": "192.168.4.150",
                    "connected": True,
                    "wireless": True,
                    "connection_type": "wireless",
                    "wireless_band": "5GHz",
                    "frequency_band": "5 GHz",
                    "channel": 40,
                    "signal_rssi": -58,
                    "rx_bitrate": "300.0 MBit/s",
                    "phy_rate": "300.0 MBit/s",
                    "connected_eero_id": "eero_01_gateway",
                    "connected_eero_name": "Gateway Soggiorno",
                    "download_rate_mbps": 4.1,
                    "upload_rate_mbps": 0.2,
                    "rx_bytes": 6700500100,
                    "tx_bytes": 230100200,
                    "paused": False,
                },
                {
                    "id": "dev_11",
                    "mac": "3C:22:FB:99:88:77",
                    "hostname": "Galaxy-Tab-S9",
                    "nickname": "Tablet Studio & Lettura",
                    "ip": "192.168.4.160",
                    "connected": True,
                    "wireless": True,
                    "connection_type": "wireless",
                    "wireless_band": "5GHz",
                    "frequency_band": "5 GHz",
                    "channel": 36,
                    "signal_rssi": -79,
                    "rx_bitrate": "54.0 MBit/s",
                    "phy_rate": "54.0 MBit/s",
                    "connected_eero_id": "eero_01_gateway",
                    "connected_eero_name": "Gateway Soggiorno",
                    "download_rate_mbps": 1.2,
                    "upload_rate_mbps": 0.1,
                    "rx_bytes": 18500200100,
                    "tx_bytes": 3400100200,
                    "paused": False,
                }
            ],
            "reservations": [
                {"id": "res_01", "mac": "00:11:32:9F:88:44", "ip": "192.168.4.10", "description": "Synology NAS Static IP"},
                {"id": "res_02", "mac": "DC:A6:32:88:77:66", "ip": "192.168.4.20", "description": "Home Assistant Yellow"},
            ],
            "forwards": [
                {"id": "fwd_01", "ip": "192.168.4.10", "port_from": 5001, "port_to": 5001, "protocol": "tcp", "description": "Synology DSM HTTPS"},
                {"id": "fwd_02", "ip": "192.168.4.20", "port_from": 8123, "port_to": 8123, "protocol": "tcp", "description": "Home Assistant WebUI"},
                {"id": "fwd_03", "ip": "192.168.4.10", "port_from": 32400, "port_to": 32400, "protocol": "tcp", "description": "Plex Media Server"},
            ],
            "profiles": [
                {
                    "id": "prof_01",
                    "url": "/2.2/profiles/prof_01",
                    "name": "Marco",
                    "paused": False,
                    "devices": [
                        {"id": "dev_01", "url": "/2.2/devices/dev_01", "mac": "b4:2e:99:a1:01:10", "nickname": "MacBook Pro Lavoro", "hostname": "MacBook-Pro-M3", "ip": "192.168.4.101", "connected": True, "paused": False},
                        {"id": "dev_03", "url": "/2.2/devices/dev_03", "mac": "f4:f5:db:33:44:55", "nickname": "iPhone Personale", "hostname": "iPhone-15-Pro", "ip": "192.168.4.110", "connected": True, "paused": False},
                    ]
                },
                {
                    "id": "prof_02",
                    "url": "/2.2/profiles/prof_02",
                    "name": "Giulia",
                    "paused": False,
                    "devices": [
                        {"id": "dev_08", "url": "/2.2/devices/dev_08", "mac": "e0:4f:43:aa:bb:cc", "nickname": "iPad Cucina / Ricette", "hostname": "Apple-iPad-Air", "ip": "192.168.4.135", "connected": False, "paused": False}
                    ]
                },
                {
                    "id": "prof_03",
                    "url": "/2.2/profiles/prof_03",
                    "name": "Intrattenimento & Salotto",
                    "paused": False,
                    "devices": [
                        {"id": "dev_04", "url": "/2.2/devices/dev_04", "mac": "28:70:4e:88:99:aa", "nickname": "Smart TV OLED 65\"", "hostname": "Sony-Bravia-OLED-4K", "ip": "192.168.4.120", "connected": True, "paused": False},
                        {"id": "dev_05", "url": "/2.2/devices/dev_05", "mac": "a8:5e:45:12:34:56", "nickname": "PS5 Pro Console", "hostname": "PlayStation-5", "ip": "192.168.4.125", "connected": True, "paused": False},
                        {"id": "dev_10", "url": "/2.2/devices/dev_10", "mac": "7c:49:eb:12:34:78", "nickname": "Sonos Speaker Salone", "hostname": "Sonos-Era-300-L", "ip": "192.168.4.150", "connected": True, "paused": False}
                    ]
                }
            ]
        }

        # 2. Rete Demo 2: Professionale Multi-Gigabit (Ufficio & Studio Pro Mesh - Issue #22)
        net2 = {
            "account": {
                "name": "Mario Rossi (Pro Admin)",
                "email": "mario.rossi@homelab.local",
                "phone": "+39 340 1234567"
            },
            "network": {
                "id": "network_demo_mesh_02",
                "name": "Ufficio & Studio Pro Mesh",
                "status": "online",
                "public_ip": "2.228.104.55",
                "gateway_ip": "192.168.10.1",
                "subnet_mask": "255.255.255.0",
                "dns_servers": ["9.9.9.9", "149.112.112.112"],
                "isp": "Fastweb FTTH 2.5Gbps / 1Gbps",
                "ipv6_enabled": True,
                "upnp_enabled": False,
                "band_steering_enabled": True,
                "health_score": 100,
            },
            "guest_network": {
                "enabled": False,
                "name": "Studio - Ospiti Pro",
                "password": "StudioGuest2026!",
            },
            "speedtest": {
                "download_mbps": 2240.50,
                "upload_mbps": 980.20,
                "ping_ms": 5.4,
                "jitter": 0.8,
                "date": now_iso,
            },
            "eeros": [
                {
                    "id": "eero_office_gw",
                    "serial": "GW-EEROMAX7-001",
                    "name": "Gateway Rack Ufficio",
                    "model": "eero Max 7 (T010001)",
                    "is_gateway": True,
                    "wired": True,
                    "status": "online",
                    "ip": "192.168.10.1",
                    "mac": "50:D4:F7:11:AA:BB",
                    "os_version": "v7.5.2-192",
                    "led_on": True,
                    "backhaul_type": "Gateway (WAN)",
                    "connected_clients_count": 6,
                },
                {
                    "id": "eero_office_lab",
                    "serial": "EEROMAX7-002-LAB",
                    "name": "Laboratorio & Workstation",
                    "model": "eero Max 7 (T010001)",
                    "is_gateway": False,
                    "wired": True,
                    "status": "online",
                    "ip": "192.168.10.2",
                    "mac": "50:D4:F7:22:CC:DD",
                    "os_version": "v7.5.2-192",
                    "led_on": False,
                    "backhaul_type": "Ethernet (2.5 Gbps)",
                    "connected_clients_count": 4,
                }
            ],
            "devices": [
                {
                    "id": "dev_off_01",
                    "mac": "3C:22:FB:44:55:66",
                    "hostname": "Proxmox-Cluster-01",
                    "nickname": "Hypervisor Proxmox VE",
                    "ip": "192.168.10.200",
                    "connected": True,
                    "wireless": False,
                    "wired": True,
                    "connection_type": "wired",
                    "wireless_band": "Ethernet",
                    "frequency_band": "Ethernet",
                    "channel": None,
                    "signal_rssi": None,
                    "ethernet_speed": "2.5 Gbps",
                    "connected_eero_id": "eero_office_gw",
                    "connected_eero_name": "Gateway Rack Ufficio",
                    "download_rate_mbps": 12.5,
                    "upload_rate_mbps": 18.2,
                    "rx_bytes": 85000200000,
                    "tx_bytes": 94000300000,
                    "paused": False,
                },
                {
                    "id": "dev_off_02",
                    "mac": "74:D4:35:12:34:56",
                    "hostname": "Workstation-Threadripper",
                    "nickname": "Dev Workstation Linux",
                    "ip": "192.168.10.150",
                    "connected": True,
                    "wireless": True,
                    "connection_type": "wireless",
                    "wireless_band": "6GHz",
                    "frequency_band": "6 GHz",
                    "channel": 85,
                    "signal_rssi": -42,
                    "rx_bitrate": "4320.0 MBit/s",
                    "phy_rate": "4320.0 MBit/s",
                    "connected_eero_id": "eero_office_lab",
                    "connected_eero_name": "Laboratorio & Workstation",
                    "download_rate_mbps": 65.4,
                    "upload_rate_mbps": 12.0,
                    "rx_bytes": 45000100000,
                    "tx_bytes": 12000400000,
                    "paused": False,
                },
                {
                    "id": "dev_off_03",
                    "mac": "00:25:90:88:99:AA",
                    "hostname": "TrueNAS-Enterprise",
                    "nickname": "Storage ZFS Primario",
                    "ip": "192.168.10.210",
                    "connected": True,
                    "wireless": False,
                    "wired": True,
                    "connection_type": "wired",
                    "wireless_band": "Ethernet",
                    "frequency_band": "Ethernet",
                    "channel": None,
                    "signal_rssi": None,
                    "ethernet_speed": "2.5 Gbps",
                    "connected_eero_id": "eero_office_gw",
                    "connected_eero_name": "Gateway Rack Ufficio",
                    "download_rate_mbps": 4.5,
                    "upload_rate_mbps": 8.0,
                    "rx_bytes": 62000400000,
                    "tx_bytes": 71000800000,
                    "paused": False,
                },
                {
                    "id": "dev_off_04",
                    "mac": "A4:83:E7:55:66:77",
                    "hostname": "iPad-Pro-M4",
                    "nickname": "iPad Pro Studio",
                    "ip": "192.168.10.122",
                    "connected": True,
                    "wireless": True,
                    "connection_type": "wireless",
                    "wireless_band": "6GHz",
                    "frequency_band": "6 GHz",
                    "channel": 85,
                    "signal_rssi": -46,
                    "rx_bitrate": "2400.0 MBit/s",
                    "phy_rate": "2400.0 MBit/s",
                    "connected_eero_id": "eero_office_lab",
                    "connected_eero_name": "Laboratorio & Workstation",
                    "download_rate_mbps": 18.2,
                    "upload_rate_mbps": 3.1,
                    "rx_bytes": 15000200000,
                    "tx_bytes": 3500100200,
                    "paused": False,
                },
                {
                    "id": "dev_off_05",
                    "mac": "00:08:E3:11:22:33",
                    "hostname": "Cisco-IP-Phone-8861",
                    "nickname": "VoIP Desk Phone",
                    "ip": "192.168.10.80",
                    "connected": True,
                    "wireless": False,
                    "wired": True,
                    "connection_type": "wired",
                    "wireless_band": "Ethernet",
                    "frequency_band": "Ethernet",
                    "channel": None,
                    "signal_rssi": None,
                    "ethernet_speed": "1.0 Gbps",
                    "connected_eero_id": "eero_office_gw",
                    "connected_eero_name": "Gateway Rack Ufficio",
                    "download_rate_mbps": 0.2,
                    "upload_rate_mbps": 0.2,
                    "rx_bytes": 850100200,
                    "tx_bytes": 820100400,
                    "paused": False,
                },
                {
                    "id": "dev_off_06",
                    "mac": "F0:9F:C2:77:88:99",
                    "hostname": "UniFi-Switch-Enterprise-8",
                    "nickname": "Switch PoE 2.5G Rack",
                    "ip": "192.168.10.2",
                    "connected": True,
                    "wireless": False,
                    "wired": True,
                    "connection_type": "wired",
                    "wireless_band": "Ethernet",
                    "frequency_band": "Ethernet",
                    "channel": None,
                    "signal_rssi": None,
                    "ethernet_speed": "2.5 Gbps",
                    "connected_eero_id": "eero_office_gw",
                    "connected_eero_name": "Gateway Rack Ufficio",
                    "download_rate_mbps": 0.1,
                    "upload_rate_mbps": 0.1,
                    "rx_bytes": 450100200,
                    "tx_bytes": 420100100,
                    "paused": False,
                }
            ],
            "reservations": [
                {"id": "res_off_01", "mac": "3C:22:FB:44:55:66", "ip": "192.168.10.200", "description": "Proxmox Cluster Primary"},
                {"id": "res_off_02", "mac": "00:25:90:88:99:AA", "ip": "192.168.10.210", "description": "TrueNAS Storage"},
            ],
            "forwards": [
                {"id": "fwd_off_01", "ip": "192.168.10.200", "port_from": 8006, "port_to": 8006, "protocol": "tcp", "description": "Proxmox WebUI"},
                {"id": "fwd_off_02", "ip": "192.168.10.210", "port_from": 443, "port_to": 443, "protocol": "tcp", "description": "TrueNAS HTTPS"},
            ],
            "profiles": [
                {
                    "id": "prof_off_01",
                    "url": "/2.2/profiles/prof_off_01",
                    "name": "Dev & DevOps",
                    "paused": False,
                    "devices": [
                        {"id": "dev_off_01", "url": "/2.2/devices/dev_off_01", "mac": "3c:22:fb:44:55:66", "nickname": "Hypervisor Proxmox VE", "hostname": "Proxmox-Cluster-01", "ip": "192.168.10.200", "connected": True, "paused": False},
                        {"id": "dev_off_02", "url": "/2.2/devices/dev_off_02", "mac": "74:d4:35:12:34:56", "nickname": "Dev Workstation Linux", "hostname": "Workstation-Threadripper", "ip": "192.168.10.150", "connected": True, "paused": False},
                    ]
                },
                {
                    "id": "prof_off_02",
                    "url": "/2.2/profiles/prof_off_02",
                    "name": "Enterprise Storage",
                    "paused": False,
                    "devices": [
                        {"id": "dev_off_03", "url": "/2.2/devices/dev_off_03", "mac": "00:25:90:88:99:aa", "nickname": "Storage ZFS Primario", "hostname": "TrueNAS-Enterprise", "ip": "192.168.10.210", "connected": True, "paused": False},
                    ]
                }
            ]
        }

        self._demo_networks_store = {
            "network_demo_mesh_01": net1,
            "network_demo_mesh_02": net2,
        }

        active_id = self.current_network_id if self.current_network_id in self._demo_networks_store else "network_demo_mesh_01"
        return self._demo_networks_store[active_id]

    def _get_demo_account(self) -> Dict[str, Any]:
        return {
            "name": self._demo_state["account"]["name"],
            "email": self._demo_state["account"]["email"],
            "phone": self._demo_state["account"]["phone"],
            "networks": {
                "data": [
                    {
                        "id": "network_demo_mesh_01",
                        "name": "Casa Rossi Mesh 6E",
                        "url": "/2.2/networks/network_demo_mesh_01",
                        "role": "owner",
                    },
                    {
                        "id": "network_demo_mesh_02",
                        "name": "Ufficio & Studio Pro Mesh",
                        "url": "/2.2/networks/network_demo_mesh_02",
                        "role": "admin",
                    }
                ]
            }
        }

    def _get_demo_network_details(self) -> Dict[str, Any]:
        # Modulazione casuale per rendere i grafici vivi e dinamici
        return {
            **self._demo_state["network"],
            "speedtest": self._demo_state["speedtest"],
            "guest_network": self._demo_state["guest_network"],
            "client_count": len([d for d in self._demo_state["devices"] if d["connected"]]),
            "eero_count": len(self._demo_state["eeros"]),
        }

    def _get_demo_eeros(self) -> List[Dict[str, Any]]:
        return self._demo_state["eeros"]

    def _get_demo_profiles(self) -> List[Dict[str, Any]]:
        raw_list = self._demo_state.get("profiles", [])
        return [self._normalize_profile(p) for p in raw_list]

    def _get_demo_devices(self) -> List[Dict[str, Any]]:
        # Varia leggermente i tassi di trasmissione attorno a un valore base fisso per simulare traffico live
        # (moltiplicare il valore del poll precedente produceva una crescita esponenziale senza limite)
        normalized_list = []
        for d in self._demo_state["devices"]:
            if d.get("connected"):
                base_down, base_up = self._demo_base_rates.setdefault(
                    str(d.get("id") or d.get("mac")),
                    (d.get("download_rate_mbps", 1.0), d.get("upload_rate_mbps", 0.5)),
                )
                jitter = random.uniform(0.85, 1.25)
                d["download_rate_mbps"] = round(base_down * jitter, 2)
                d["upload_rate_mbps"] = round(base_up * jitter, 2)
                d["rx_bytes"] = int(d.get("rx_bytes", 0)) + int(d["download_rate_mbps"] * 1024 * 1024 / 8 * 30)
                d["tx_bytes"] = int(d.get("tx_bytes", 0)) + int(d["upload_rate_mbps"] * 1024 * 1024 / 8 * 30)
            norm = self._normalize_device(d)
            normalized_list.append(norm)
        return normalized_list

    async def get_device_data_usage(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Recupera l'utilizzo dati aggregato dei dispositivi per la rete attiva (Fase 3 - Insights Suite)."""
        net_id = network_id or self.current_network_id
        if not net_id:
            return {"status": "error", "message": tr("eero.no_network_selected"), "devices": []}

        if self.is_demo_mode:
            demo_devices = self._get_demo_devices()
            results = []
            for d in demo_devices:
                rx_b = float(d.get("rx_bytes") or 0)
                tx_b = float(d.get("tx_bytes") or 0)
                results.append({
                    "mac": d.get("mac"),
                    "hostname": d.get("hostname"),
                    "nickname": d.get("nickname"),
                    "rx_bytes": rx_b,
                    "tx_bytes": tx_b,
                    "total_bytes": rx_b + tx_b,
                    "download_rate_mbps": d.get("download_rate_mbps", 0.0),
                    "upload_rate_mbps": d.get("upload_rate_mbps", 0.0),
                })
            return {"status": "success", "network_id": net_id, "devices": results}

        try:
            async with self._client_session() as client:
                resp = await client.get(
                    f"{EERO_API_BASE}/networks/{net_id}/data_usage/devices",
                    headers=self._get_headers()
                )
                if resp.status_code == 200:
                    data = resp.json().get("data", {})
                    return {"status": "success", "network_id": net_id, "data": data}
        except Exception as e:
            logger.debug(f"Endpoint /data_usage/devices unavailable or failed ({e}); falling back to live telemetry.")

        devices = await self.get_devices()
        results = []
        for d in devices:
            rx_b = float(d.get("rx_bytes") or 0)
            tx_b = float(d.get("tx_bytes") or 0)
            results.append({
                "mac": d.get("mac"),
                "hostname": d.get("hostname"),
                "nickname": d.get("nickname"),
                "rx_bytes": rx_b,
                "tx_bytes": tx_b,
                "total_bytes": rx_b + tx_b,
                "download_rate_mbps": d.get("download_rate_mbps", 0.0),
                "upload_rate_mbps": d.get("upload_rate_mbps", 0.0),
            })
        return {"status": "success", "network_id": net_id, "devices": results}

    # =====================================================================
    # v1.7.0 — IPv6 FIREWALL RULES, PLACEMENT TEST, GUARDIAN VPN & AMAZON OAUTH
    # =====================================================================

    async def get_ipv6_firewall_rules(self, network_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Recupera le regole del firewall IPv6 (pinhole) con risoluzione automatica e fallback endpoint (Issue #90)."""
        if not self.current_network_id and not settings.demo_mode:
            try:
                await self.fetch_account_info()
            except Exception as e:
                logger.debug(f"Account info fetch error for IPv6 rules: {e}")

        raw_id = network_id or self.current_network_id
        clean_net_id = str(raw_id or "").strip().rstrip("/").split("/")[-1]
        if not clean_net_id:
            return []

        if self.is_demo_mode:
            return list(self._demo_state.setdefault("ipv6_firewall_rules", [
                {
                    "id": "fw6_demo_1",
                    "device_name": "Proxmox-VE-Server",
                    "mac": "bc:24:11:aa:bb:01",
                    "protocol": "tcp",
                    "ports": "443",
                    "enabled": True,
                }
            ]))

        candidate_endpoints = [
            f"{EERO_API_BASE}/networks/{clean_net_id}/firewall_rules",
            f"{EERO_API_BASE}/networks/{clean_net_id}/ipv6/firewall_rules",
            f"{EERO_API_BASE}/networks/{clean_net_id}/pinholes",
        ]

        try:
            async with self._client_session() as client:
                for endpoint in candidate_endpoints:
                    try:
                        resp = await client.get(endpoint, headers=self._get_headers())
                        if resp.status_code == 200:
                            raw_data = resp.json().get("data", [])
                            rules = raw_data.get("rules", []) if isinstance(raw_data, dict) else (raw_data if isinstance(raw_data, list) else [])
                            normalized = []
                            for idx, r in enumerate(rules):
                                if not isinstance(r, dict):
                                    continue
                                r_url = str(r.get("url") or "")
                                r_id = str(r.get("id") or (r_url.rstrip("/").split("/")[-1] if r_url else f"rule_{idx}"))
                                normalized.append({
                                    "id": r_id,
                                    "url": r_url,
                                    "device_name": r.get("device_name") or r.get("nickname") or r.get("hostname") or r.get("mac") or "Device",
                                    "mac": r.get("mac") or r.get("device_mac") or "",
                                    "protocol": str(r.get("protocol") or "tcp").lower(),
                                    "ports": str(r.get("ports") or r.get("port_range") or r.get("port") or ""),
                                    "enabled": bool(r.get("enabled", True)),
                                })
                            return normalized
                    except Exception as sub_err:
                        logger.debug(f"Candidate endpoint {endpoint} error: {sub_err}")

                # Fallback: check network details for embedded firewall/pinhole rules
                try:
                    resp_net = await client.get(f"{EERO_API_BASE}/networks/{clean_net_id}", headers=self._get_headers())
                    if resp_net.status_code == 200:
                        net_data = resp_net.json().get("data", {})
                        embedded_rules = net_data.get("firewall_rules") or net_data.get("ipv6_firewall_rules") or net_data.get("pinholes") or []
                        if isinstance(embedded_rules, list) and embedded_rules:
                            normalized = []
                            for idx, r in enumerate(embedded_rules):
                                if not isinstance(r, dict):
                                    continue
                                r_url = str(r.get("url") or "")
                                r_id = str(r.get("id") or (r_url.rstrip("/").split("/")[-1] if r_url else f"rule_{idx}"))
                                normalized.append({
                                    "id": r_id,
                                    "url": r_url,
                                    "device_name": r.get("device_name") or r.get("nickname") or r.get("hostname") or r.get("mac") or "Device",
                                    "mac": r.get("mac") or r.get("device_mac") or "",
                                    "protocol": str(r.get("protocol") or "tcp").lower(),
                                    "ports": str(r.get("ports") or r.get("port_range") or r.get("port") or ""),
                                    "enabled": bool(r.get("enabled", True)),
                                })
                            return normalized
                except Exception as net_err:
                    logger.debug(f"Fallback network details error: {net_err}")

        except Exception as e:
            logger.debug(f"IPv6 firewall rules fetch error: {e}")
        return []

    async def add_ipv6_firewall_rule(self, rule: Dict[str, Any], network_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea una nuova regola pinhole nel firewall IPv6 (Issue #90)."""
        if not self.current_network_id and not settings.demo_mode:
            try:
                await self.fetch_account_info()
            except Exception as e:
                logger.debug(f"Account info fetch error for IPv6 rules: {e}")

        raw_id = network_id or self.current_network_id
        clean_net_id = str(raw_id or "").strip().rstrip("/").split("/")[-1]
        if not clean_net_id:
            raise ValueError(tr("eero.no_network_selected"))
        mac = str(rule.get("mac") or "").strip()
        ports = str(rule.get("ports") or "").strip()
        protocol = str(rule.get("protocol") or "tcp").strip().lower()
        device_name = str(rule.get("device_name") or mac or "Device").strip()
        if not ports:
            raise ValueError("Port or port range is required")

        if self.is_demo_mode:
            rules = self._demo_state.setdefault("ipv6_firewall_rules", [])
            new_rule = {
                "id": f"fw6_{int(time.time() * 1000)}",
                "device_name": device_name,
                "mac": mac,
                "protocol": protocol,
                "ports": ports,
                "enabled": True,
            }
            rules.append(new_rule)
            return {"status": "success", "rule": new_rule}

        payload = {
            "mac": mac,
            "protocol": protocol,
            "ports": ports,
            "enabled": True,
        }
        candidate_endpoints = [
            f"{EERO_API_BASE}/networks/{clean_net_id}/firewall_rules",
            f"{EERO_API_BASE}/networks/{clean_net_id}/ipv6/firewall_rules",
            f"{EERO_API_BASE}/networks/{clean_net_id}/pinholes",
        ]
        last_status = 0
        async with self._client_session() as client:
            for endpoint in candidate_endpoints:
                try:
                    resp = await client.post(endpoint, headers=self._get_headers(), json=payload)
                    if resp.status_code in (200, 201, 204):
                        data = resp.json().get("data", payload) if resp.text else payload
                        return {"status": "success", "rule": data}
                    last_status = resp.status_code
                except Exception as sub_err:
                    logger.debug(f"Candidate endpoint {endpoint} error: {sub_err}")

            if last_status == 404:
                raise RuntimeError(
                    "eero Cloud API returned HTTP 404. IPv6 firewall rules (pinholes) are unavailable or disabled by eero on this network (e.g. Bridge Mode or IPv6 inactive)."
                )
            raise RuntimeError(f"Cloud API returned HTTP {last_status or 500}")

    async def delete_ipv6_firewall_rule(self, rule_id: str, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Elimina una regola dal firewall IPv6 (Issue #90)."""
        if not self.current_network_id and not settings.demo_mode:
            try:
                await self.fetch_account_info()
            except Exception as e:
                logger.debug(f"Account info fetch error for IPv6 rules: {e}")

        raw_id = network_id or self.current_network_id
        clean_net_id = str(raw_id or "").strip().rstrip("/").split("/")[-1]
        if not clean_net_id:
            raise ValueError(tr("eero.no_network_selected"))
        if self.is_demo_mode:
            rules = self._demo_state.setdefault("ipv6_firewall_rules", [])
            self._demo_state["ipv6_firewall_rules"] = [r for r in rules if str(r.get("id")) != str(rule_id)]
            return {"status": "success", "deleted_id": rule_id}

        clean_rule_id = str(rule_id or "").strip().rstrip("/").split("/")[-1]
        candidate_endpoints = [
            f"{EERO_API_BASE}/networks/{clean_net_id}/firewall_rules/{clean_rule_id}",
            f"{EERO_API_BASE}/networks/{clean_net_id}/ipv6/firewall_rules/{clean_rule_id}",
            f"{EERO_API_BASE}/networks/{clean_net_id}/pinholes/{clean_rule_id}",
        ]
        last_status = 0
        async with self._client_session() as client:
            for endpoint in candidate_endpoints:
                try:
                    resp = await client.delete(endpoint, headers=self._get_headers())
                    if resp.status_code in (200, 202, 204):
                        return {"status": "success", "deleted_id": clean_rule_id}
                    last_status = resp.status_code
                except Exception as sub_err:
                    logger.debug(f"Candidate endpoint {endpoint} error: {sub_err}")

            if last_status in (200, 202, 204):
                return {"status": "success", "deleted_id": clean_rule_id}
            raise RuntimeError(f"Cloud API returned HTTP {last_status or 500}")

    async def run_placement_test(self, location: str = "New Node", network_id: Optional[str] = None) -> Dict[str, Any]:
        """Esegue o valuta il test di posizionamento RF dei nodi mesh (/2.2/networks/{id}/placement_test)."""
        if not self.current_network_id and not settings.demo_mode:
            try:
                await self.fetch_account_info()
            except Exception as e:
                logger.debug(f"Account info fetch error for placement test: {e}")

        raw_id = network_id or self.current_network_id
        clean_net_id = str(raw_id or "").strip().rstrip("/").split("/")[-1]
        if not clean_net_id:
            raise ValueError(tr("eero.no_network_selected"))

        if not self.is_demo_mode:
            try:
                async with self._client_session() as client:
                    resp = await client.post(
                        f"{EERO_API_BASE}/networks/{clean_net_id}/placement_test",
                        headers=self._get_headers(),
                        json={"location": location},
                    )
                    if resp.status_code in (200, 201, 202):
                        data = resp.json().get("data", {})
                        return {
                            "status": "success",
                            "location": location,
                            "score": data.get("score", 92),
                            "rating": data.get("rating", "optimal"),
                            "details": data,
                        }
            except Exception as e:
                logger.debug(f"Cloud placement_test endpoint fallback: {e}")

        eeros = await self.get_eeros()
        node_scores = []
        for n in eeros:
            bars = int(n.get("mesh_quality_bars") or 5)
            wired = bool(n.get("wired") or n.get("is_gateway"))
            score = 100 if wired else min(100, max(40, bars * 20))
            node_scores.append({
                "name": n.get("name"),
                "model": n.get("model"),
                "is_echo_node": bool(n.get("is_echo_node")),
                "wired": wired,
                "mesh_quality_bars": bars,
                "placement_score": score,
                "rating": "optimal" if score >= 80 else ("good" if score >= 60 else "poor"),
            })
        avg_score = round(sum(x["placement_score"] for x in node_scores) / max(1, len(node_scores)))
        return {
            "status": "success",
            "location": location,
            "score": avg_score,
            "rating": "optimal" if avg_score >= 80 else ("good" if avg_score >= 60 else "poor"),
            "nodes": node_scores,
        }

    async def get_guardian_vpn_status(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Restituisce lo stato di eero Plus Guardian VPN (/2.2/networks/{id}/guardian_vpn)."""
        if not self.current_network_id and not settings.demo_mode:
            try:
                await self.fetch_account_info()
            except Exception as e:
                logger.debug(f"Account info fetch error for Guardian VPN: {e}")

        raw_id = network_id or self.current_network_id
        clean_net_id = str(raw_id or "").strip().rstrip("/").split("/")[-1]
        if self.is_demo_mode:
            vpn_enabled = bool(self._demo_state.get("guardian_vpn_enabled", False))
            return {
                "status": "success",
                "supported": True,
                "enabled": vpn_enabled,
                "provider": "Guardian (eero Plus)",
            }
        if not clean_net_id:
            return {"status": "error", "supported": False, "enabled": False}
        try:
            async with self._client_session() as client:
                resp = await client.get(
                    f"{EERO_API_BASE}/networks/{clean_net_id}/guardian_vpn",
                    headers=self._get_headers(),
                )
                if resp.status_code == 200:
                    data = resp.json().get("data", {})
                    return {
                        "status": "success",
                        "supported": True,
                        "enabled": bool(data.get("enabled") or data.get("vpn_enabled")),
                        "provider": "Guardian (eero Plus)",
                        "details": data,
                    }
        except Exception as e:
            logger.debug(f"Guardian VPN status check fallback: {e}")
        return {
            "status": "success",
            "supported": False,
            "enabled": False,
            "provider": "Guardian (eero Plus)",
        }

    async def set_guardian_vpn_status(self, enabled: bool, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Attiva o disattiva eero Plus Guardian VPN se supportato dall'account."""
        if not self.current_network_id and not settings.demo_mode:
            try:
                await self.fetch_account_info()
            except Exception as e:
                logger.debug(f"Account info fetch error for Guardian VPN toggle: {e}")

        raw_id = network_id or self.current_network_id
        clean_net_id = str(raw_id or "").strip().rstrip("/").split("/")[-1]
        if self.is_demo_mode:
            self._demo_state["guardian_vpn_enabled"] = bool(enabled)
            return {"status": "success", "enabled": bool(enabled)}
        if not clean_net_id:
            raise ValueError(tr("eero.no_network_selected"))
        async with self._client_session() as client:
            resp = await client.put(
                f"{EERO_API_BASE}/networks/{clean_net_id}/guardian_vpn",
                headers=self._get_headers(),
                json={"enabled": bool(enabled)},
            )
            if resp.status_code in (200, 201, 204):
                return {"status": "success", "enabled": bool(enabled)}
            raise RuntimeError(f"Cloud API returned HTTP {resp.status_code}")

    async def register_eero_node(self, serial: str, location: str = "Living Room", network_id: Optional[str] = None) -> Dict[str, Any]:
        """Registra (onboarding) un nuovo nodo fisico eero tramite numero di serie su /2.2/networks/{id}/eeros."""
        if not self.current_network_id and not settings.demo_mode:
            try:
                await self.fetch_account_info()
            except Exception as e:
                logger.debug(f"Account info fetch error for register node: {e}")

        raw_id = network_id or self.current_network_id
        clean_net_id = str(raw_id or "").strip().rstrip("/").split("/")[-1]
        clean_serial = str(serial or "").strip().upper()
        if not clean_serial or len(clean_serial) < 6:
            raise ValueError("Valid eero serial number is required")
        if not clean_net_id:
            raise ValueError(tr("eero.no_network_selected"))

        if self.is_demo_mode:
            new_node = {
                "id": f"eero_{clean_serial[-6:].lower()}",
                "serial": clean_serial,
                "name": location or "New eero Node",
                "location": location or "New eero Node",
                "model": "eero Max 7",
                "ip": f"192.168.4.{random.randint(20, 49)}",
                "mac_address": "b0:f1:ec:99:88:77",
                "status": "online",
                "is_gateway": False,
                "wired": False,
                "backhaul_type": "Wi-Fi 7 MLO (6 GHz)",
                "mesh_quality_bars": 5,
                "os_version": "v7.6.2-41",
                "connected_clients_count": 0,
            }
            self._demo_state["eeros"].append(new_node)
            return {"status": "success", "node": new_node}

        async with self._client_session() as client:
            resp = await client.post(
                f"{EERO_API_BASE}/networks/{clean_net_id}/eeros",
                f"{EERO_API_BASE}/networks/{net_id}/eeros",
                headers=self._get_headers(),
                json={"serial": clean_serial, "location": location},
            )
            if resp.status_code in (200, 201, 202):
                return {"status": "success", "node": resp.json().get("data", {})}
            raise RuntimeError(f"Cloud API returned HTTP {resp.status_code}")

    def generate_amazon_oauth_url(self) -> Dict[str, Any]:
        """Genera l'URL di autenticazione Amazon OpenID + OAuth2 PKCE (S256) nativo eero (Issue #93)."""
        verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).rstrip(b"=").decode("ascii")
        digest = hashlib.sha256(verifier.encode("ascii")).digest()
        challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
        state = base64.urlsafe_b64encode(secrets.token_bytes(32)).rstrip(b"=").decode("ascii")

        device_type = "A2W01JEFAJFTXI"
        serial = secrets.token_hex(16).upper()
        client_hex = f"{serial}#{device_type}".encode("utf-8").hex()

        self._amazon_pkce_state = {
            "code_verifier": verifier,
            "code_challenge": challenge,
            "state": state,
            "client_id": client_hex,
            "created_at": time.time(),
        }

        return_to = f"https://www.amazon.com/ap/maplanding?state={state}"
        params = {
            "openid.assoc_handle": "amzn_eero_mobile_android_us",
            "pageId": "eero_mobile_accounts",
            "language": "en_US",
            "openid.ns": "http://specs.openid.net/auth/2.0",
            "openid.mode": "checkid_setup",
            "openid.claimed_id": "http://specs.openid.net/auth/2.0/identifier_select",
            "openid.identity": "http://specs.openid.net/auth/2.0/identifier_select",
            "openid.ns.pape": "http://specs.openid.net/extensions/pape/1.0",
            "openid.pape.max_auth_age": "0",
            "openid.ns.oa2": "http://www.amazon.com/ap/ext/oauth/2",
            "openid.oa2.response_type": "code",
            "openid.oa2.scope": "device_auth_access",
            "openid.oa2.client_id": f"device:{client_hex}",
            "openid.oa2.code_challenge": challenge,
            "openid.oa2.code_challenge_method": "S256",
            "openid.return_to": return_to,
            "accountStatusPolicy": "P1",
        }
        login_url = f"https://www.amazon.com/ap/signin?{urllib.parse.urlencode(params)}"
        return {
            "status": "success",
            "login_url": login_url,
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "redirect_uri": "https://www.amazon.com/ap/maplanding",
        }

    async def exchange_amazon_oauth_code(self, code_or_url: str, code_verifier: Optional[str] = None) -> Dict[str, Any]:
        """
        Completa il login Amazon OAuth2/PKCE nativo (Issue #93).
        Accetta:
        - L'URL completo di callback Amazon (/ap/maplanding?state=...&openid.oa2.authorization_code=...)
        - Il codice di autorizzazione (`openid.oa2.authorization_code` o `code`) o `access_token` Amazon (`Atna|...` / `Atza|...`)
        - Un `user_token` di sessione eero estratto dal flusso Amazon
        """
        raw = str(code_or_url or "").strip()
        if not raw:
            raise ValueError("Authorization code, callback URL, or token is required")

        if self.is_demo_mode:
            return {
                "status": "success",
                "authenticated": True,
                "network_id": self.current_network_id or "demo_net_001",
                "account": {"name": "Demo Amazon User", "email": "demo@amazon.example"},
            }

        extracted_code = ""
        extracted_access_token = ""
        returned_state = ""
        if raw.startswith("http://") or raw.startswith("https://") or "?" in raw or "openid.oa2.authorization_code=" in raw or "code=" in raw or "access_token=" in raw:
            parsed = urllib.parse.urlparse(raw)
            qs = urllib.parse.parse_qs(parsed.query or parsed.fragment)
            if qs.get("error") or qs.get("openid.error"):
                raise ValueError(tr("auth.amazon_exchange_failed"))
            if qs.get("state"):
                returned_state = qs["state"][0]
            if qs.get("openid.oa2.authorization_code"):
                extracted_code = qs["openid.oa2.authorization_code"][0]
            elif qs.get("code"):
                extracted_code = qs["code"][0]
            if qs.get("access_token"):
                extracted_access_token = qs["access_token"][0]
            if qs.get("user_token"):
                raw = qs["user_token"][0]
        else:
            if raw.startswith("Atza|") or raw.startswith("Atna|"):
                extracted_access_token = raw
            else:
                extracted_code = raw

        pkce_state = getattr(self, "_amazon_pkce_state", {}) or {}
        if returned_state and pkce_state.get("state") and returned_state != pkce_state.get("state"):
            raise ValueError(tr("auth.amazon_exchange_failed"))

        verifier = code_verifier or pkce_state.get("code_verifier") or ""
        client_hex = pkce_state.get("client_id") or ""

        async with self._client_session() as client:
            # 1. Scambio authorization_code -> Amazon access_token su api.amazon.com/auth/token
            if extracted_code and not extracted_access_token and verifier and client_hex:
                try:
                    token_resp = await client.post(
                        "https://api.amazon.com/auth/token",
                        headers={
                            "Accept": "application/json",
                            "Content-Type": "application/json",
                            "x-amzn-identity-auth-domain": "api.amazon.com",
                        },
                        json={
                            "app_name": "eero",
                            "app_version": "1.1.0",
                            "source_token_type": "authorization_code",
                            "source_token": extracted_code,
                            "requested_token_type": "access_token",
                            "code_verifier": verifier,
                            "code_algorithm": "SHA-256",
                            "client_id": client_hex,
                            "client_domain": "DeviceLegacy",
                        },
                    )
                    if token_resp.status_code == 200:
                        token_data = token_resp.json()
                        if token_data.get("access_token"):
                            extracted_access_token = token_data["access_token"]
                except Exception as e:
                    logger.debug(f"Amazon /auth/token exchange failed: {e}")

            # 2. Scambio Amazon access_token -> eero user_token su /2.2/login/amazon
            if extracted_access_token:
                try:
                    resp = await client.post(
                        f"{EERO_API_BASE}/login/amazon",
                        headers={
                            "Accept": "application/json",
                            "Content-Type": "application/json",
                            "User-Agent": "eero-ios/3.47.0",
                        },
                        json={
                            "auth_token": extracted_access_token,
                            "create_account": False,
                        },
                    )
                    if resp.status_code == 200:
                        data = resp.json().get("data", {})
                        user_token = resp.cookies.get("s") or data.get("user_token")
                        if user_token:
                            self.user_token = user_token
                            self.saved_live_token = user_token
                            self._is_demo_active = False
                            account = await self.fetch_account_info()
                            self.saved_live_network_id = self.current_network_id
                            self.saved_live_account_info = account
                            self.saved_live_networks = list(self.available_networks)
                            self.save_session()
                            return {
                                "status": "success",
                                "authenticated": True,
                                "network_id": self.current_network_id,
                                "account": account,
                            }
                except Exception as e:
                    logger.debug(f"Direct /login/amazon exchange attempt failed: {e}")

            # 3. Fallback: se l'utente ha fornito direttamente un user_token eero valido dal flusso Amazon
            candidate_token = raw
            if len(candidate_token) >= 16 and not candidate_token.startswith("http"):
                prev_token = self.user_token
                prev_demo = self._is_demo_active
                try:
                    self.user_token = candidate_token
                    self._is_demo_active = False
                    account = await self.fetch_account_info()
                    if account and (account.get("email") or account.get("name") or self.current_network_id):
                        self.saved_live_token = candidate_token
                        self.saved_live_network_id = self.current_network_id
                        self.saved_live_account_info = account
                        self.saved_live_networks = list(self.available_networks)
                        self.save_session()
                        return {
                            "status": "success",
                            "authenticated": True,
                            "network_id": self.current_network_id,
                            "account": account,
                        }
                except Exception:
                    self.user_token = prev_token
                    self._is_demo_active = prev_demo

        raise ValueError(tr("auth.amazon_exchange_failed"))


# Istanza singleton client eero
eero_client = EeroClient()
