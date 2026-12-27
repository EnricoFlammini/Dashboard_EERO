import os
from pathlib import Path

from app.i18n import DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES
from app.paths import get_default_data_dir, get_resource_file

def _normalize_language(value: object) -> str:
    """Maps DASHBOARD_LANG values such as 'IT', 'it-IT' or 'it_IT' to a supported code; anything else is the default (English)."""
    code = str(value or "").strip().lower().replace("_", "-").split("-", 1)[0]
    return code if code in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE


def _default_language() -> str:
    return _normalize_language(os.getenv("DASHBOARD_LANG", DEFAULT_LANGUAGE))


def _get_default_build_number() -> str:
    env_b = os.getenv("BUILD_NUMBER")
    if env_b and env_b.strip():
        return env_b.strip()
    try:
        f = get_resource_file("BUILD_NUMBER")
        if f is not None and f.exists():
            content = f.read_text(encoding="utf-8").strip()
            if content:
                return content
    except Exception:
        pass
    return "1"


try:
    from pydantic import field_validator
    from pydantic_settings import BaseSettings, SettingsConfigDict
    
    class Settings(BaseSettings):
        """Application settings with environment variable fallbacks."""
        app_name: str = "eero Custom Dashboard & Management Suite"
        app_version: str = os.getenv("APP_VERSION", "1.8.2")
        build_number: str = _get_default_build_number()
        debug: bool = False
        
        # Path configuration (supports explicit DATA_DIR, containers, local ./data, and OS defaults)
        data_dir: str = str(get_default_data_dir())
        
        # Polling & History
        poll_interval: int = int(os.getenv("POLL_INTERVAL", "10"))
        history_retention_days: int = int(os.getenv("HISTORY_RETENTION_DAYS", "30"))
        speedtest_interval_hours: int = int(os.getenv("SPEEDTEST_INTERVAL_HOURS", "12"))
        
        # Demo Mode
        demo_mode: bool = os.getenv("DEMO_MODE", "false").lower() in ("true", "1", "yes")

        # Documentazione interattiva API (/docs, /redoc, /openapi.json): disattivata per default
        api_docs: bool = os.getenv("API_DOCS", "false").lower() in ("true", "1", "yes")
        
        # Permanent eero Authentication Token (Optional)
        eero_user_token: str = os.getenv("EERO_USER_TOKEN", "")
        eero_network_id: str = os.getenv("EERO_NETWORK_ID", "")

        # Notifications & Webhooks
        telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
        telegram_chat_id: str = os.getenv("TELEGRAM_CHAT_ID", "")
        webhook_url: str = os.getenv("WEBHOOK_URL", "")
        dashboard_lang: str = _default_language()
        daily_digest_hour: int = int(os.getenv("DAILY_DIGEST_HOUR", "21"))
        tz: str = os.getenv("TZ", "")

        # CORS: origini esterne consentite, separate da virgola (vuoto = solo stessa origine)
        cors_origins: str = os.getenv("CORS_ORIGINS", "")
        # Extra origins allowed to embed the dashboard in an iframe (CSP frame-ancestors, Issue #116)
        frame_ancestors: str = os.getenv("FRAME_ANCESTORS", "")
        # Optional read-only token allowing /api/widget/summary and /metrics when REQUIRE_LOCAL_AUTH=true (Issue #116)
        widget_token: str = os.getenv("WIDGET_TOKEN", "")

        # Auto-Update & Docker Integration
        docker_socket_path: str = os.getenv("DOCKER_SOCKET_PATH", "/var/run/docker.sock")
        watchtower_url: str = os.getenv("WATCHTOWER_URL", "")
        watchtower_token: str = os.getenv("WATCHTOWER_TOKEN", "")
        update_check_interval_hours: int = int(os.getenv("UPDATE_CHECK_INTERVAL_HOURS", "6"))

        # Local Authentication & Admin Bootstrap (v1.6.0 Module 1)
        admin_user: str = os.getenv("ADMIN_USER", "admin")
        admin_password: str = os.getenv("ADMIN_PASSWORD", "")
        require_local_auth: bool = os.getenv("REQUIRE_LOCAL_AUTH", "false").lower() in ("true", "1", "yes")

        # Data Retention & Multi-Tier Compaction (v1.6.0 Module 2)
        retention_raw_hours: int = int(os.getenv("RETENTION_RAW_HOURS", "48"))
        retention_hourly_days: int = int(os.getenv("RETENTION_HOURLY_DAYS", "30"))
        retention_daily_days: int = int(os.getenv("RETENTION_DAILY_DAYS", "365"))
        retention_worker_interval_minutes: int = int(os.getenv("RETENTION_WORKER_INTERVAL_MINUTES", "60"))

        # MQTT & Home Assistant Integration (v1.6.0 Module 4)
        mqtt_enabled: bool = os.getenv("MQTT_ENABLED", "false").lower() in ("true", "1", "yes")
        mqtt_broker_host: str = os.getenv("MQTT_BROKER_HOST", "localhost")
        mqtt_broker_port: int = int(os.getenv("MQTT_BROKER_PORT", "1883"))
        mqtt_username: str = os.getenv("MQTT_USERNAME", "")
        mqtt_password: str = os.getenv("MQTT_PASSWORD", "")
        mqtt_base_topic: str = os.getenv("MQTT_BASE_TOPIC", "eero_dashboard")
        mqtt_ha_discovery_prefix: str = os.getenv("MQTT_HA_DISCOVERY_PREFIX", "homeassistant")
        mqtt_discovery_enabled: bool = os.getenv("MQTT_DISCOVERY_ENABLED", "true").lower() in ("true", "1", "yes")
        mqtt_publish_interval: int = int(os.getenv("MQTT_PUBLISH_INTERVAL", "30"))
        mqtt_live_interval: int = int(os.getenv("MQTT_LIVE_INTERVAL", "0"))

        # Custom / Split DNS Resolver (Issue #98)
        custom_dns_servers: str = os.getenv("CUSTOM_DNS_SERVERS", "")
        custom_dns_domains: str = os.getenv("CUSTOM_DNS_DOMAINS", "")

        # Public WAN IP lookup over HTTPS when eero reports a private WAN IP (Issue #115)
        public_ip_lookup: bool = (os.getenv("PUBLIC_IP_LOOKUP") or "true").strip().lower() in ("true", "1", "yes")

        # Addresses used by the Internet outage log (Issue #163): "ip:port, ..." or "off"; empty = built-in list
        outage_check_targets: str = os.getenv("OUTAGE_CHECK_TARGETS", "")

        # Multi-Channel Alerts: Discord, Pushover & Ntfy (v1.6.0 / v1.7.0)
        discord_webhook_url: str = os.getenv("DISCORD_WEBHOOK_URL", "")
        discord_alerts_enabled: bool = os.getenv("DISCORD_ALERTS_ENABLED", "false").lower() in ("true", "1", "yes")
        pushover_user_key: str = os.getenv("PUSHOVER_USER_KEY", "")
        pushover_api_token: str = os.getenv("PUSHOVER_API_TOKEN", "")
        pushover_alerts_enabled: bool = os.getenv("PUSHOVER_ALERTS_ENABLED", "false").lower() in ("true", "1", "yes")
        ntfy_url: str = os.getenv("NTFY_URL", "https://ntfy.sh")
        ntfy_topic: str = os.getenv("NTFY_TOPIC", "")
        ntfy_token: str = os.getenv("NTFY_TOKEN", "")
        ntfy_alerts_enabled: bool = os.getenv("NTFY_ALERTS_ENABLED", "false").lower() in ("true", "1", "yes")

        # Apprise: one or more Apprise URLs, comma/space separated (Teams, Slack, Google Chat, Gotify, Matrix, ...)
        apprise_urls: str = os.getenv("APPRISE_URLS", "")

        @field_validator("public_ip_lookup", mode="before")
        @classmethod
        def _validate_public_ip_lookup(cls, value: object) -> bool:
            if isinstance(value, bool):
                return value
            s = str(value if value is not None else "").strip().lower()
            if not s:
                return True
            return s in ("true", "1", "yes", "on")

        @field_validator("build_number", mode="before")
        @classmethod
        def _validate_build_number(cls, value: object) -> str:
            s = str(value or "").strip()
            return s if s else _get_default_build_number()

        @field_validator("data_dir", mode="before")
        @classmethod
        def _validate_data_dir(cls, value: object) -> str:
            s = str(value or "").strip()
            return s if s else str(get_default_data_dir())

        @field_validator("dashboard_lang", mode="before")
        @classmethod
        def _validate_dashboard_lang(cls, value: object) -> str:
            return _normalize_language(value)

        model_config = SettingsConfigDict(
            env_file=".env",
            env_file_encoding="utf-8",
            extra="ignore"
        )

        @property
        def full_version(self) -> str:
            """Restituisce la versione con numero di build, es. '1.5.0 build 1'."""
            b = str(self.build_number).strip()
            if b:
                return f"{self.app_version} build {b}"
            return self.app_version

        @property
        def data_path(self) -> Path:
            p = Path(self.data_dir)
            p.mkdir(parents=True, exist_ok=True)
            return p

        @property
        def session_file_path(self) -> Path:
            return self.data_path / "session.json"

        @property
        def db_file_path(self) -> Path:
            return self.data_path / "metrics.db"

        @property
        def log_file_path(self) -> Path:
            return self.data_path / "system.log"

except ImportError:
    # Standalone lightweight fallback if running outside Docker without pydantic-settings
    class Settings:
        def __init__(self):
            self.app_name = "eero Custom Dashboard & Management Suite"
            self.app_version = os.getenv("APP_VERSION", "1.8.2")
            self.build_number = _get_default_build_number()
            self.debug = os.getenv("DEBUG", "false").lower() in ("true", "1", "yes")
            self.data_dir = str(get_default_data_dir())
            self.poll_interval = int(os.getenv("POLL_INTERVAL", "30"))
            self.history_retention_days = int(os.getenv("HISTORY_RETENTION_DAYS", "30"))
            self.speedtest_interval_hours = int(os.getenv("SPEEDTEST_INTERVAL_HOURS", "12"))
            self.demo_mode = os.getenv("DEMO_MODE", "false").lower() in ("true", "1", "yes")
            self.api_docs = os.getenv("API_DOCS", "false").lower() in ("true", "1", "yes")
            self.telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "")
            self.telegram_chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
            self.webhook_url = os.getenv("WEBHOOK_URL", "")
            self.dashboard_lang = _default_language()
            self.daily_digest_hour = int(os.getenv("DAILY_DIGEST_HOUR", "21"))
            self.tz = os.getenv("TZ", "")
            self.docker_socket_path = os.getenv("DOCKER_SOCKET_PATH", "/var/run/docker.sock")
            self.watchtower_url = os.getenv("WATCHTOWER_URL", "")
            self.watchtower_token = os.getenv("WATCHTOWER_TOKEN", "")
            self.update_check_interval_hours = int(os.getenv("UPDATE_CHECK_INTERVAL_HOURS", "6"))
            self.cors_origins = os.getenv("CORS_ORIGINS", "")
            self.frame_ancestors = os.getenv("FRAME_ANCESTORS", "")
            self.widget_token = os.getenv("WIDGET_TOKEN", "")
            self.admin_user = os.getenv("ADMIN_USER", "admin")
            self.admin_password = os.getenv("ADMIN_PASSWORD", "")
            self.require_local_auth = os.getenv("REQUIRE_LOCAL_AUTH", "false").lower() in ("true", "1", "yes")
            self.retention_raw_hours = int(os.getenv("RETENTION_RAW_HOURS", "48"))
            self.retention_hourly_days = int(os.getenv("RETENTION_HOURLY_DAYS", "30"))
            self.retention_daily_days = int(os.getenv("RETENTION_DAILY_DAYS", "365"))
            self.retention_worker_interval_minutes = int(os.getenv("RETENTION_WORKER_INTERVAL_MINUTES", "60"))
            self.mqtt_enabled = os.getenv("MQTT_ENABLED", "false").lower() in ("true", "1", "yes")
            self.mqtt_broker_host = os.getenv("MQTT_BROKER_HOST", "localhost")
            self.mqtt_broker_port = int(os.getenv("MQTT_BROKER_PORT", "1883"))
            self.mqtt_username = os.getenv("MQTT_USERNAME", "")
            self.mqtt_password = os.getenv("MQTT_PASSWORD", "")
            self.mqtt_base_topic = os.getenv("MQTT_BASE_TOPIC", "eero_dashboard")
            self.mqtt_ha_discovery_prefix = os.getenv("MQTT_HA_DISCOVERY_PREFIX", "homeassistant")
            self.mqtt_discovery_enabled = os.getenv("MQTT_DISCOVERY_ENABLED", "true").lower() in ("true", "1", "yes")
            self.mqtt_publish_interval = int(os.getenv("MQTT_PUBLISH_INTERVAL", "30"))
            self.mqtt_live_interval = int(os.getenv("MQTT_LIVE_INTERVAL", "0"))
            self.custom_dns_servers = os.getenv("CUSTOM_DNS_SERVERS", "")
            self.custom_dns_domains = os.getenv("CUSTOM_DNS_DOMAINS", "")
            self.public_ip_lookup = (os.getenv("PUBLIC_IP_LOOKUP") or "true").strip().lower() in ("true", "1", "yes")
            self.outage_check_targets = os.getenv("OUTAGE_CHECK_TARGETS", "")
            self.discord_webhook_url = os.getenv("DISCORD_WEBHOOK_URL", "")
            self.discord_alerts_enabled = os.getenv("DISCORD_ALERTS_ENABLED", "false").lower() in ("true", "1", "yes")
            self.pushover_user_key = os.getenv("PUSHOVER_USER_KEY", "")
            self.pushover_api_token = os.getenv("PUSHOVER_API_TOKEN", "")
            self.pushover_alerts_enabled = os.getenv("PUSHOVER_ALERTS_ENABLED", "false").lower() in ("true", "1", "yes")
            self.ntfy_url = os.getenv("NTFY_URL", "https://ntfy.sh")
            self.ntfy_topic = os.getenv("NTFY_TOPIC", "")
            self.ntfy_token = os.getenv("NTFY_TOKEN", "")
            self.ntfy_alerts_enabled = os.getenv("NTFY_ALERTS_ENABLED", "false").lower() in ("true", "1", "yes")
            self.apprise_urls = os.getenv("APPRISE_URLS", "")

        @property
        def full_version(self) -> str:
            """Restituisce la versione con numero di build, es. '1.5.0 build 1'."""
            b = str(self.build_number).strip()
            if b:
                return f"{self.app_version} build {b}"
            return self.app_version

        @property
        def data_path(self) -> Path:
            p = Path(self.data_dir)
            p.mkdir(parents=True, exist_ok=True)
            return p

        @property
        def session_file_path(self) -> Path:
            return self.data_path / "session.json"

        @property
        def db_file_path(self) -> Path:
            return self.data_path / "metrics.db"

        @property
        def log_file_path(self) -> Path:
            return self.data_path / "system.log"


settings = Settings()
