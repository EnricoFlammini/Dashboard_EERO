import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set

from app.config import settings
from app.i18n import log_event, tr
from app.services.db import db_service
from app.services.eero_client import eero_client

logger = logging.getLogger(__name__)

# Home Assistant device_tracker entities published per cycle (Issue #92)
MAX_TRACKED_DEVICES = 1000

# Check if aiomqtt is available
try:
    import aiomqtt
    AIOMQTT_AVAILABLE = True
except ImportError:
    try:
        import asyncio_mqtt as aiomqtt
        AIOMQTT_AVAILABLE = True
    except ImportError:
        aiomqtt = None
        AIOMQTT_AVAILABLE = False


class MQTTService:
    """Manages MQTT publishing and Home Assistant Auto-Discovery for eero telemetry."""

    def __init__(self):
        self._enabled: bool = settings.mqtt_enabled
        self._broker_host: str = settings.mqtt_broker_host
        self._broker_port: int = settings.mqtt_broker_port
        self._username: str = settings.mqtt_username
        self._password: str = settings.mqtt_password
        self._base_topic: str = settings.mqtt_base_topic
        self._ha_prefix: str = settings.mqtt_ha_discovery_prefix
        self._discovery_enabled: bool = settings.mqtt_discovery_enabled
        self._publish_interval: int = settings.mqtt_publish_interval
        self._live_interval: int = settings.mqtt_live_interval

        self._connected: bool = False
        self._task: Optional[asyncio.Task] = None
        self._stop_event = asyncio.Event()
        self._discovery_published: bool = False
        self._published_tracker_configs: Dict[str, str] = {}
        self._tracker_cap_logged = False
        self._tracker_last_state: Dict[str, str] = {}
        self._stale_device_counter: Dict[str, int] = {}
        self._stats: Dict[str, Any] = {
            "messages_published": 0,
            "discovery_topics_published": 0,
            "last_published_at": None,
            "last_error": None,
            "connected": False,
        }

    @property
    def is_available(self) -> bool:
        """Returns True if the required MQTT library is installed."""
        return AIOMQTT_AVAILABLE

    @property
    def is_connected(self) -> bool:
        """Returns True if currently connected to MQTT broker."""
        return self._connected

    @property
    def is_enabled(self) -> bool:
        return self._enabled

    async def load_settings(self):
        """Loads runtime MQTT settings from SQLite database or falls back to env."""
        try:
            all_s = await db_service.get_all_settings()
            self._enabled = all_s.get("mqtt_enabled", str(settings.mqtt_enabled)).lower() in ("true", "1", "yes")
            self._broker_host = all_s.get("mqtt_broker_host", settings.mqtt_broker_host)
            self._broker_port = int(all_s.get("mqtt_broker_port", settings.mqtt_broker_port))
            self._username = all_s.get("mqtt_username", settings.mqtt_username)
            self._password = all_s.get("mqtt_password", settings.mqtt_password)
            self._base_topic = all_s.get("mqtt_base_topic", settings.mqtt_base_topic)
            self._ha_prefix = all_s.get("mqtt_ha_discovery_prefix", settings.mqtt_ha_discovery_prefix)
            self._discovery_enabled = all_s.get("mqtt_discovery_enabled", str(settings.mqtt_discovery_enabled)).lower() in ("true", "1", "yes")
            self._publish_interval = int(all_s.get("mqtt_publish_interval", settings.mqtt_publish_interval))
            self._live_interval = int(all_s.get("mqtt_live_interval", settings.mqtt_live_interval))
        except Exception as e:
            logger.debug(f"Unable to load MQTT settings from db: {e}")

    async def get_config(self) -> Dict[str, Any]:
        """Returns current MQTT configuration and connection status."""
        return {
            "enabled": self._enabled,
            "available": self.is_available,
            "connected": self._connected,
            "broker_host": self._broker_host,
            "broker_port": self._broker_port,
            "username": self._username,
            "has_password": bool(self._password),
            "base_topic": self._base_topic,
            "ha_discovery_prefix": self._ha_prefix,
            "discovery_enabled": self._discovery_enabled,
            "publish_interval": self._publish_interval,
            "live_interval": self._live_interval,
            "stats": self._stats,
        }

    async def test_connection(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        username: Optional[str] = None,
        password: Optional[str] = None
    ) -> Dict[str, Any]:
        """Tests connection to an MQTT broker."""
        target_host = (host or self._broker_host or "localhost").strip()
        target_port = int(port or self._broker_port or 1883)
        target_user = username if username is not None else self._username
        target_pass = password if password is not None else self._password

        is_demo = getattr(eero_client, "is_demo_mode", False)
        if is_demo or target_host in ("localhost", "127.0.0.1", "demo"):
            return {
                "success": True,
                "simulated": is_demo or target_host in ("localhost", "127.0.0.1", "demo"),
                "message": tr("mqtt.test_ok_simulated", broker=f"{target_host}:{target_port}"),
                "broker": f"{target_host}:{target_port}",
                "base_topic": self._base_topic
            }

        if not self.is_available:
            return {
                "success": False,
                "error": tr("mqtt.aiomqtt_missing"),
                "broker": f"{target_host}:{target_port}"
            }

        try:
            client_kwargs = {
                "hostname": target_host,
                "port": target_port,
                "timeout": 5.0,
            }
            if target_user:
                client_kwargs["username"] = target_user
                client_kwargs["password"] = target_pass

            async with aiomqtt.Client(**client_kwargs) as client:
                await client.publish(
                    f"{self._base_topic}/status/test",
                    payload=json.dumps({"test": True, "timestamp": datetime.now(timezone.utc).isoformat()}),
                    qos=0
                )
            return {
                "success": True,
                "simulated": False,
                "message": tr("mqtt.test_ok", broker=f"{target_host}:{target_port}"),
                "broker": f"{target_host}:{target_port}",
                "base_topic": self._base_topic
            }
        except Exception as e:
            log_event(logger, logging.WARNING, "log_ops.mqtt_test_failed", host=target_host, port=target_port, error=str(e))
            return {
                "success": False,
                "error": str(e),
                "broker": f"{target_host}:{target_port}"
            }

    async def update_config(self, config_data: Dict[str, Any]):
        """Updates configuration and restarts connection if enabled."""
        if "enabled" in config_data:
            self._enabled = bool(config_data["enabled"])
            await db_service.set_setting("mqtt_enabled", "true" if self._enabled else "false")

        if "broker_host" in config_data and config_data["broker_host"]:
            self._broker_host = str(config_data["broker_host"]).strip()
            await db_service.set_setting("mqtt_broker_host", self._broker_host)

        if "broker_port" in config_data and config_data["broker_port"]:
            self._broker_port = int(config_data["broker_port"])
            await db_service.set_setting("mqtt_broker_port", str(self._broker_port))

        if "username" in config_data:
            self._username = str(config_data["username"] or "").strip()
            await db_service.set_setting("mqtt_username", self._username)

        if "password" in config_data and config_data["password"] is not None:
            self._password = str(config_data["password"])
            await db_service.set_setting("mqtt_password", self._password)

        if "base_topic" in config_data and config_data["base_topic"]:
            self._base_topic = str(config_data["base_topic"]).strip().strip("/")
            await db_service.set_setting("mqtt_base_topic", self._base_topic)

        ha_prefix = config_data.get("ha_discovery_prefix") or config_data.get("discovery_prefix")
        if ha_prefix:
            self._ha_prefix = str(ha_prefix).strip().strip("/")
            await db_service.set_setting("mqtt_ha_discovery_prefix", self._ha_prefix)

        if "discovery_enabled" in config_data:
            self._discovery_enabled = bool(config_data["discovery_enabled"])
            await db_service.set_setting("mqtt_discovery_enabled", "true" if self._discovery_enabled else "false")

        if "publish_interval" in config_data and config_data["publish_interval"]:
            self._publish_interval = max(5, int(config_data["publish_interval"]))
            await db_service.set_setting("mqtt_publish_interval", str(self._publish_interval))

        if "live_interval" in config_data and config_data["live_interval"] is not None:
            raw_live = int(config_data["live_interval"])
            self._live_interval = 0 if raw_live <= 0 else max(2, raw_live)
            await db_service.set_setting("mqtt_live_interval", str(self._live_interval))

        # Restart worker if running
        await self.stop()
        if self._enabled:
            await self.start()

    def _get_device_dict(self) -> Dict[str, Any]:
        """Generates standard Home Assistant device block."""
        return {
            "identifiers": ["eero_mesh_network"],
            "name": "eero Mesh System",
            "model": "eero Gateway & Mesh",
            "manufacturer": "eero / Amazon",
            "sw_version": settings.app_version,
            "configuration_url": "http://localhost:8000"
        }

    def _get_discovery_payloads(self) -> List[Dict[str, Any]]:
        """Returns the list of Home Assistant auto-discovery configs."""
        # Entity/device "name" values below are intentionally English: they are Home Assistant entity
        # names (stable identifiers users reference in HA), not dashboard UI text, so they are not localized.
        dev = self._get_device_dict()
        base = self._base_topic
        
        entities = [
            # WAN Download
            {
                "topic": f"{self._ha_prefix}/sensor/{base}/wan_download/config",
                "payload": {
                    "name": "eero WAN Download",
                    "unique_id": "eero_wan_download_speed",
                    "state_topic": f"{base}/sensor/wan_download/state",
                    "unit_of_measurement": "Mbit/s",
                    "device_class": "data_rate",
                    "state_class": "measurement",
                    "icon": "mdi:download-network",
                    "device": dev
                }
            },
            # WAN Upload
            {
                "topic": f"{self._ha_prefix}/sensor/{base}/wan_upload/config",
                "payload": {
                    "name": "eero WAN Upload",
                    "unique_id": "eero_wan_upload_speed",
                    "state_topic": f"{base}/sensor/wan_upload/state",
                    "unit_of_measurement": "Mbit/s",
                    "device_class": "data_rate",
                    "state_class": "measurement",
                    "icon": "mdi:upload-network",
                    "device": dev
                }
            },
            # Health Score
            {
                "topic": f"{self._ha_prefix}/sensor/{base}/health_score/config",
                "payload": {
                    "name": "eero Network Health",
                    "unique_id": "eero_network_health_score",
                    "state_topic": f"{base}/sensor/health_score/state",
                    "unit_of_measurement": "%",
                    "icon": "mdi:heart-pulse",
                    "device": dev
                }
            },
            # Connected Clients Count
            {
                "topic": f"{self._ha_prefix}/sensor/{base}/clients_count/config",
                "payload": {
                    "name": "eero Connected Clients",
                    "unique_id": "eero_connected_clients_count",
                    "state_topic": f"{base}/sensor/clients_count/state",
                    "unit_of_measurement": "clients",
                    "state_class": "measurement",
                    "icon": "mdi:devices",
                    "device": dev
                }
            },
            # Guest Clients Count (Issue #131): rises above 0 when a guest joins the guest Wi-Fi
            {
                "topic": f"{self._ha_prefix}/sensor/{base}/guest_clients/config",
                "payload": {
                    "name": "eero Guest Clients",
                    "unique_id": "eero_guest_clients_count",
                    "state_topic": f"{base}/sensor/guest_clients/state",
                    "unit_of_measurement": "clients",
                    "state_class": "measurement",
                    "icon": "mdi:account-multiple-outline",
                    "device": dev
                }
            },
            # Mesh Nodes Online
            {
                "topic": f"{self._ha_prefix}/sensor/{base}/nodes_online/config",
                "payload": {
                    "name": "eero Mesh Nodes Online",
                    "unique_id": "eero_mesh_nodes_online_count",
                    "state_topic": f"{base}/sensor/nodes_online/state",
                    "unit_of_measurement": "nodes",
                    "icon": "mdi:router-wireless",
                    "device": dev
                }
            },
            # Bufferbloat Grade
            {
                "topic": f"{self._ha_prefix}/sensor/{base}/bufferbloat_grade/config",
                "payload": {
                    "name": "eero Bufferbloat Grade",
                    "unique_id": "eero_bufferbloat_grade",
                    "state_topic": f"{base}/sensor/bufferbloat_grade/state",
                    "icon": "mdi:speedometer",
                    "device": dev
                }
            },
            # Internet Binary Sensor
            {
                "topic": f"{self._ha_prefix}/binary_sensor/{base}/internet/config",
                "payload": {
                    "name": "eero Internet Status",
                    "unique_id": "eero_internet_status_sensor",
                    "state_topic": f"{base}/binary_sensor/internet/state",
                    "payload_on": "ONLINE",
                    "payload_off": "OFFLINE",
                    "device_class": "connectivity",
                    "device": dev
                }
            },
            # Cloud Binary Sensor
            {
                "topic": f"{self._ha_prefix}/binary_sensor/{base}/cloud/config",
                "payload": {
                    "name": "eero Cloud Status",
                    "unique_id": "eero_cloud_status_sensor",
                    "state_topic": f"{base}/binary_sensor/cloud/state",
                    "payload_on": "CONNECTED",
                    "payload_off": "DISCONNECTED",
                    "device_class": "connectivity",
                    "device": dev
                }
            },
        ]
        return entities

    async def _publish_message(self, client: Any, topic: str, payload: Any, retain: bool = False):
        """Helper to publish string or JSON message."""
        if not isinstance(payload, str):
            payload_str = json.dumps(payload, default=str)
        else:
            payload_str = payload

        if client and hasattr(client, "publish"):
            await client.publish(topic, payload_str, qos=1, retain=retain)
            self._stats["messages_published"] += 1
            self._stats["last_published_at"] = datetime.now(timezone.utc).isoformat()

    async def publish_discovery_configs(self, client: Any):
        """Publishes all Home Assistant auto-discovery entities."""
        if not self._discovery_enabled:
            return

        payloads = self._get_discovery_payloads()
        for item in payloads:
            await self._publish_message(client, item["topic"], item["payload"], retain=True)
            self._stats["discovery_topics_published"] += 1

        self._discovery_published = True
        log_event(logger, logging.INFO, "log_ops.mqtt_discovery_published", count=len(payloads))

    @staticmethod
    def _compute_live_metrics(state: Dict[str, Any]) -> Dict[str, Any]:
        """Extracts live WAN throughput and connected client count from cached state."""
        devices = state.get("devices", [])
        connected_devs = [d for d in devices if d.get("connected")]
        guest_count = sum(1 for d in connected_devs if d.get("is_guest"))
        total_dl = round(sum(float(d.get("download_rate_mbps", 0)) for d in connected_devs), 2)
        total_ul = round(sum(float(d.get("upload_rate_mbps", 0)) for d in connected_devs), 2)
        return {
            "devices": devices,
            "connected_devs": connected_devs,
            "connected_count": len(connected_devs),
            "guest_count": guest_count,
            "total_dl": total_dl,
            "total_ul": total_ul,
        }

    async def publish_live_telemetry(self, client: Any, telemetry_data: Optional[Dict[str, Any]] = None):
        """Publishes only fast-changing live WAN throughput & online client count (Issue #104)."""
        from app.services.poller import background_poller

        state = telemetry_data or background_poller.get_cached_state()
        live = self._compute_live_metrics(state)
        base = self._base_topic

        await self._publish_message(client, f"{base}/sensor/wan_download/state", live["total_dl"])
        await self._publish_message(client, f"{base}/sensor/wan_upload/state", live["total_ul"])
        await self._publish_message(client, f"{base}/sensor/clients_count/state", live["connected_count"])
        await self._publish_message(client, f"{base}/sensor/guest_clients/state", live["guest_count"])
        await self._publish_message(client, f"{base}/live", {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "download_mbps": live["total_dl"],
            "upload_mbps": live["total_ul"],
            "connected_clients": live["connected_count"],
            "guest_clients": live["guest_count"],
        }, retain=False)

    async def publish_telemetry(self, client: Any, telemetry_data: Optional[Dict[str, Any]] = None):
        """Publishes current network telemetry and device tracker states."""
        from app.services.poller import background_poller
        from app.services.eero_client import eero_client

        state = telemetry_data or background_poller.get_cached_state()
        live = self._compute_live_metrics(state)
        devices = live["devices"]
        connected_devs = live["connected_devs"]
        total_dl = live["total_dl"]
        total_ul = live["total_ul"]

        # Calculate speeds & health
        health = state.get("health_score", 100)
        nodes = state.get("eeros", [])
        nodes_online = sum(1 for n in nodes if n.get("status") in ("online", "active")) if nodes else 1

        # Bufferbloat
        bb_grade = state.get("bufferbloat_grade", "A")

        base = self._base_topic

        # Publish sensor states
        await self._publish_message(client, f"{base}/sensor/wan_download/state", total_dl)
        await self._publish_message(client, f"{base}/sensor/wan_upload/state", total_ul)
        await self._publish_message(client, f"{base}/sensor/health_score/state", health)
        await self._publish_message(client, f"{base}/sensor/clients_count/state", len(connected_devs))
        await self._publish_message(client, f"{base}/sensor/guest_clients/state", live["guest_count"])
        await self._publish_message(client, f"{base}/sensor/nodes_online/state", max(1, nodes_online))
        await self._publish_message(client, f"{base}/sensor/bufferbloat_grade/state", bb_grade)
        await self._publish_message(client, f"{base}/binary_sensor/internet/state", "ONLINE" if health > 20 else "OFFLINE")
        await self._publish_message(client, f"{base}/binary_sensor/cloud/state", "CONNECTED" if not getattr(eero_client, "is_cloud_unreachable", False) else "DISCONNECTED")

        # Full state payload
        full_payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "download_mbps": total_dl,
            "upload_mbps": total_ul,
            "health_score": health,
            "connected_clients": len(connected_devs),
            "guest_clients": live["guest_count"],
            "mesh_nodes_online": nodes_online,
            "bufferbloat_grade": bb_grade,
        }
        await self._publish_message(client, f"{base}/state", full_payload, retain=False)

        # Device Trackers for Home Assistant (Issue #92)
        if self._discovery_enabled:
            target_devices = devices[:MAX_TRACKED_DEVICES] if len(devices) > MAX_TRACKED_DEVICES else devices
            if len(devices) > MAX_TRACKED_DEVICES and not self._tracker_cap_logged:
                self._tracker_cap_logged = True
                logger.warning("MQTT device trackers limited to %d of %d devices", MAX_TRACKED_DEVICES, len(devices))
            current_cycle_macs = set()

            for idx, dev in enumerate(target_devices):
                mac = str(dev.get("mac") or dev.get("mac_address") or "").replace(":", "").lower()
                if not mac:
                    continue

                current_cycle_macs.add(mac)
                hostname = dev.get("hostname") or dev.get("nickname") or f"eero_device_{mac[-4:]}"
                is_connected = bool(dev.get("connected"))

                # Dispositivi Amazon Echo "eero Built-in": se il dispositivo funge da nodo mesh attivo ed è online,
                # il suo stato di presenza deve essere 'home' (Issue #96)
                if not is_connected and (dev.get("is_echo_node") or dev.get("is_proxied_node")):
                    is_connected = True
                elif not is_connected and nodes:
                    dev_name_clean = hostname.strip().lower()
                    dev_ip_clean = str(dev.get("ip") or "").strip()
                    matching_node = next((n for n in nodes if (
                        n.get("status") in ("online", "active") and (
                            (mac and str(n.get("mac_address") or "").replace(":", "").lower() == mac)
                            or (dev_ip_clean and str(n.get("ip") or "").strip() == dev_ip_clean)
                            or (dev_name_clean and str(n.get("name") or n.get("location") or "").strip().lower() == dev_name_clean)
                        )
                    )), None)
                    if matching_node:
                        is_connected = True

                tracker_config_topic = f"{self._ha_prefix}/device_tracker/{base}_{mac}/config"
                tracker_state_topic = f"{base}/device/{mac}/state"
                tracker_attr_topic = f"{base}/device/{mac}/attributes"

                # 1. Pubblica configurazione discovery (retain=True) al primo rilevamento o se il nome del dispositivo è cambiato (Issue #92 & Issue #103)
                if self._published_tracker_configs.get(mac) != hostname:
                    cfg = {
                        "name": hostname,
                        "unique_id": f"eero_tracker_{mac}",
                        "state_topic": tracker_state_topic,
                        "json_attributes_topic": tracker_attr_topic,
                        "payload_home": "home",
                        "payload_not_home": "not_home",
                        "source_type": "router",
                        "icon": "mdi:lan-connect" if dev.get("wireless") is False else "mdi:wifi",
                        "device": self._get_device_dict()
                    }
                    await self._publish_message(client, tracker_config_topic, cfg, retain=True)
                    self._published_tracker_configs[mac] = hostname

                # 2. Stato presenza: 'home' se connesso, 'not_home' se disconnesso/offline
                state_val = "home" if is_connected else "not_home"
                await self._publish_message(client, tracker_state_topic, state_val, retain=False)
                self._tracker_last_state[mac] = state_val

                # 3. Attributi dettagliati dispositivo (Issue #101: last_seen_connected)
                await self._publish_message(client, tracker_attr_topic, {
                    "ip": dev.get("ip"),
                    "mac": dev.get("mac"),
                    "connected": is_connected,
                    "connected_eero": dev.get("connected_eero_name", "Gateway") if is_connected else "None",
                    "wireless": dev.get("wireless", True),
                    "band": dev.get("wireless_band", "5 GHz") if is_connected else "None",
                    "last_seen_connected": dev.get("last_active"),
                    # Issue #131: lets Home Assistant automations tell guest Wi-Fi clients from the main network
                    "is_guest": bool(dev.get("is_guest")),
                    "network_type": "guest" if dev.get("is_guest") else "main",
                }, retain=False)

                # Pacing delicato ogni 10 dispositivi per proteggere broker con risorse limitate
                if (idx + 1) % 10 == 0:
                    await asyncio.sleep(0.005)

            # Reset contatore assenza per dispositivi confermati presenti in questo ciclo
            for mac in current_cycle_macs:
                self._stale_device_counter.pop(mac, None)

            # 4. Dispositivi rimossi o non presenti nel ciclo corrente (Issue #92 & Issue #128)
            # Solo se la rete ha restituito dispositivi validi (protegge da glitch API o network drop transitori)
            if current_cycle_macs:
                stale_macs = set(self._published_tracker_configs.keys()) - current_cycle_macs
                for stale_mac in stale_macs:
                    count = self._stale_device_counter.get(stale_mac, 0) + 1
                    self._stale_device_counter[stale_mac] = count

                    if count == 1:
                        # 1° ciclo di assenza: imposta tempestivamente lo stato su 'not_home'
                        if self._tracker_last_state.get(stale_mac) != "not_home":
                            await self._publish_message(client, f"{base}/device/{stale_mac}/state", "not_home", retain=False)
                            self._tracker_last_state[stale_mac] = "not_home"
                    elif count >= 2:
                        # 2+ cicli consecutivi di assenza completa: dispositivo dimenticato/rimosso da eero (Issue #128)
                        # Invia payload vuoto con retain=True sul discovery topic per eliminarlo da Home Assistant
                        tracker_config_topic = f"{self._ha_prefix}/device_tracker/{base}_{stale_mac}/config"
                        await self._publish_message(client, tracker_config_topic, "", retain=True)
                        await self._publish_message(client, f"{base}/device/{stale_mac}/state", "", retain=False)
                        await self._publish_message(client, f"{base}/device/{stale_mac}/attributes", "", retain=False)
                        self._published_tracker_configs.pop(stale_mac, None)
                        self._tracker_last_state.pop(stale_mac, None)
                        self._stale_device_counter.pop(stale_mac, None)
                        logger.info("Purged gone-away MQTT device tracker for %s from Home Assistant", stale_mac)

    async def _worker_loop(self):
        """Background asynchronous MQTT client loop with auto-reconnect."""
        from app.services.eero_client import eero_client
        log_event(logger, logging.INFO, "log_ops.mqtt_worker_started", host=self._broker_host, port=self._broker_port, topic=self._base_topic)

        while not self._stop_event.is_set():
            if not self._enabled:
                await asyncio.sleep(2)
                continue

            if not self.is_available:
                log_event(logger, logging.WARNING, "log_ops.mqtt_aiomqtt_missing")
                await asyncio.sleep(60)
                continue

            # In Demo mode, simulate MQTT connectivity without network socket failures
            if getattr(eero_client, "is_demo_mode", False) and self._broker_host in ("localhost", "127.0.0.1", "demo"):
                self._connected = True
                self._stats["connected"] = True
                self._stats["messages_published"] += 1
                self._stats["last_published_at"] = datetime.now(timezone.utc).isoformat()
                await asyncio.sleep(self._publish_interval)
                continue

            try:
                auth = None
                if self._username:
                    auth = {"username": self._username, "password": self._password}

                client_kwargs = {
                    "hostname": self._broker_host,
                    "port": self._broker_port,
                    "timeout": 10.0,
                }
                if self._username:
                    client_kwargs["username"] = self._username
                    client_kwargs["password"] = self._password

                async with aiomqtt.Client(**client_kwargs) as client:
                    self._connected = True
                    self._stats["connected"] = True
                    self._stats["last_error"] = None
                    self._published_tracker_configs.clear()
                    log_event(logger, logging.INFO, "log_ops.mqtt_connected", host=self._broker_host, port=self._broker_port)

                    # Publish Home Assistant Discovery
                    await self.publish_discovery_configs(client)

                    # Periodic Telemetry Publishing (with optional high-frequency live loop)
                    last_full_publish = 0.0
                    loop = asyncio.get_running_loop()
                    while not self._stop_event.is_set():
                        now = loop.time()
                        use_live = 0 < self._live_interval < self._publish_interval
                        if not use_live or (now - last_full_publish) >= self._publish_interval:
                            await self.publish_telemetry(client)
                            last_full_publish = now
                        else:
                            await self.publish_live_telemetry(client)
                        await asyncio.sleep(self._live_interval if use_live else self._publish_interval)

            except asyncio.CancelledError:
                break
            except Exception as e:
                self._connected = False
                self._stats["connected"] = False
                self._stats["last_error"] = str(e)
                log_event(logger, logging.WARNING, "log_ops.mqtt_connect_failed", host=self._broker_host, port=self._broker_port, error=str(e))
                await asyncio.sleep(15)

        self._connected = False
        self._stats["connected"] = False
        log_event(logger, logging.INFO, "log_ops.mqtt_worker_stopped")

    async def start(self):
        """Starts the background MQTT client worker."""
        await self.load_settings()
        if not self._enabled:
            log_event(logger, logging.INFO, "log_ops.mqtt_disabled")
            return

        if self._task and not self._task.done():
            return

        self._stop_event.clear()
        self._task = asyncio.create_task(self._worker_loop())

    async def stop(self):
        """Stops the background MQTT client worker."""
        self._stop_event.set()
        self._published_tracker_configs.clear()
        self._tracker_last_state.clear()
        if self._task and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        self._connected = False
        self._stats["connected"] = False


mqtt_service = MQTTService()
