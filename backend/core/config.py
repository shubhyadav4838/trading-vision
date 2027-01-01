"""Typed environment configuration and Trading Safety Law guards."""

from __future__ import annotations

import os
from collections.abc import Mapping, Sequence
from enum import StrEnum
from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from dotenv import dotenv_values
from pydantic import BaseModel, Field, SecretStr, field_validator, model_validator
from pydantic.fields import FieldInfo
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict

ROOT_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

_LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1", "0.0.0.0"})
_POSTGRES_SCHEMES = frozenset({"postgresql", "postgres", "postgresql+asyncpg"})

_FORBIDDEN_EXACT_KEYS = frozenset(
    {
        "LIVE_EXECUTION_ENABLED",
        "ENABLE_LIVE_TRADING",
        "TRADING_API_KEY",
        "TRADING_API_SECRET",
        "ORDER_EXECUTION_KEY",
        "ORDER_EXECUTION_SECRET",
    }
)
_FORBIDDEN_PREFIXES = (
    "BINANCE_",
    "BYBIT_",
    "OKX_",
    "COINBASE_",
    "KRAKEN_",
    "BITGET_",
    "MEXC_",
    "KUCOIN_",
    "ALPACA_",
    "IBKR_",
    "ZERODHA_",
    "KITE_",
    "DHAN_",
    "UPSTOX_",
    "EXCHANGE_",
    "BROKER_",
    "LIVE_TRADING_",
)
_FORBIDDEN_SUFFIXES = (
    "API_KEY",
    "API_SECRET",
    "SECRET",
    "SECRET_KEY",
    "PASSPHRASE",
    "PRIVATE_KEY",
    "ACCESS_TOKEN",
    "TRADE_KEY",
)


class AppEnv(StrEnum):
    """Supported application runtime environments."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TEST = "test"


class ExecutionMode(StrEnum):
    """Safe execution modes allowed before live-trading sign-off."""

    ALERT_ONLY = "ALERT_ONLY"
    PAPER = "PAPER"


def _is_local_host(hostname: str) -> bool:
    host = hostname.strip().lower().rstrip(".")
    return host in _LOCAL_HOSTS or host.endswith(".local") or host.endswith(".localhost")


def _is_populated(value: Any) -> bool:
    if value is None or value is False:
        return False
    if isinstance(value, SecretStr):
        return bool(value.get_secret_value().strip())
    if isinstance(value, str):
        return bool(value.strip())
    return True


def _is_forbidden_live_key_name(key: str) -> bool:
    upper = key.strip().upper()
    if upper in _FORBIDDEN_EXACT_KEYS:
        return True
    return upper.startswith(_FORBIDDEN_PREFIXES) and upper.endswith(_FORBIDDEN_SUFFIXES)


def find_forbidden_live_trading_keys(mapping: Mapping[str, Any]) -> list[str]:
    """Return sorted forbidden live-trading key names with populated values."""
    hits = {
        key.strip().upper()
        for key, value in mapping.items()
        if isinstance(key, str) and _is_forbidden_live_key_name(key) and _is_populated(value)
    }
    return sorted(hits)


def _iter_env_files(env_file: Any) -> list[Path]:
    if env_file is None:
        return []
    if isinstance(env_file, (str, Path)):
        return [Path(env_file)]
    if isinstance(env_file, Sequence):
        return [Path(item) for item in env_file if isinstance(item, (str, Path))]
    return []


class _LiveKeyAuditSource(PydanticBaseSettingsSource):
    """Audit os.environ and active dotenv file(s) for forbidden live trading keys."""

    def __init__(
        self,
        settings_cls: type[BaseSettings],
        dotenv_source: PydanticBaseSettingsSource,
    ) -> None:
        super().__init__(settings_cls)
        self._dotenv_source = dotenv_source

    def get_field_value(self, field: FieldInfo, field_name: str) -> tuple[Any, str, bool]:
        return None, field_name, False

    def __call__(self) -> dict[str, Any]:
        forbidden = set(find_forbidden_live_trading_keys(os.environ))
        encoding = getattr(self._dotenv_source, "env_file_encoding", None) or "utf-8"
        for env_path in _iter_env_files(getattr(self._dotenv_source, "env_file", None)):
            if env_path.is_file():
                values = dotenv_values(env_path, encoding=encoding)
                forbidden.update(find_forbidden_live_trading_keys(values))
        if forbidden:
            return {"__forbidden_live_keys__": sorted(forbidden)}
        return {}


class R2Config(BaseModel):
    """Required Cloudflare R2 object storage configuration (Phase 1.7)."""

    account_id: str | None = None
    access_key_id: SecretStr
    secret_access_key: SecretStr
    bucket_name: str
    endpoint_url: str


class QdrantConfig(BaseModel):
    """Required Qdrant Cloud vector index configuration (Phase 1.8)."""

    url: str
    api_key: SecretStr


class NotionConfig(BaseModel):
    """Required Notion integration configuration (Phase 2.1)."""

    api_key: SecretStr
    database_id: str


class TelegramConfig(BaseModel):
    """Required Telegram alert dispatch configuration (Phase 10.6)."""

    bot_token: SecretStr
    chat_id: str


def _validate_https_cloud_url(value: str | None, field_label: str) -> str | None:
    if value is None:
        return None
    parsed = urlsplit(value)
    if parsed.scheme.lower() != "https" or not parsed.hostname:
        raise ValueError(f"{field_label} must be a valid https:// cloud URL.")
    if _is_local_host(parsed.hostname):
        raise ValueError(f"{field_label} must not point to a local host ({parsed.hostname}).")
    return value


class Settings(BaseSettings):
    """Typed Trading Vision backend settings backed by root .env."""

    model_config = SettingsConfigDict(
        env_file=ROOT_ENV_FILE,
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
        case_sensitive=False,
    )

    app_env: AppEnv = Field(default=AppEnv.DEVELOPMENT)
    execution_mode: ExecutionMode = Field(default=ExecutionMode.ALERT_ONLY)
    database_url: SecretStr

    r2_account_id: str | None = None
    r2_access_key_id: SecretStr | None = None
    r2_secret_access_key: SecretStr | None = None
    r2_bucket_name: str | None = None
    r2_endpoint_url: str | None = None

    qdrant_url: str | None = None
    qdrant_api_key: SecretStr | None = None

    notion_api_key: SecretStr | None = None
    notion_database_id: str | None = None

    telegram_bot_token: SecretStr | None = None
    telegram_chat_id: str | None = None

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (
            init_settings,
            env_settings,
            dotenv_settings,
            _LiveKeyAuditSource(settings_cls, dotenv_settings),
            file_secret_settings,
        )

    @model_validator(mode="before")
    @classmethod
    def _reject_live_trading_keys(cls, data: Any) -> Any:
        if not isinstance(data, Mapping):
            return data
        payload = dict(data)
        flagged = set(payload.pop("__forbidden_live_keys__", ()))
        flagged.update(find_forbidden_live_trading_keys(payload))
        if flagged:
            names = ", ".join(sorted(flagged))
            raise ValueError(
                f"Live trading keys are forbidden by the Trading Safety Law: {names}"
            )
        return payload

    @field_validator("app_env", mode="before")
    @classmethod
    def _normalize_app_env(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("execution_mode", mode="before")
    @classmethod
    def _normalize_execution_mode(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.strip().upper()
        return value

    @field_validator(
        "r2_account_id",
        "r2_access_key_id",
        "r2_secret_access_key",
        "r2_bucket_name",
        "r2_endpoint_url",
        "qdrant_url",
        "qdrant_api_key",
        "notion_api_key",
        "notion_database_id",
        "telegram_bot_token",
        "telegram_chat_id",
        mode="before",
    )
    @classmethod
    def _blank_to_none(cls, value: Any) -> Any:
        if isinstance(value, SecretStr):
            stripped = value.get_secret_value().strip()
            return SecretStr(stripped) if stripped else None
        if isinstance(value, str):
            stripped = value.strip()
            return stripped or None
        return value

    @field_validator("database_url")
    @classmethod
    def _validate_database_url(cls, value: SecretStr) -> SecretStr:
        raw = value.get_secret_value().strip()
        if not raw:
            raise ValueError("DATABASE_URL must not be empty.")
        parsed = urlsplit(raw)
        if parsed.scheme.lower() not in _POSTGRES_SCHEMES:
            raise ValueError(
                "DATABASE_URL must use postgresql://, postgres://, or postgresql+asyncpg://."
            )
        if not parsed.hostname:
            raise ValueError("DATABASE_URL must include a cloud database hostname.")
        if _is_local_host(parsed.hostname):
            raise ValueError(
                f"DATABASE_URL must not point to a local host ({parsed.hostname})."
            )
        return SecretStr(raw)

    @field_validator("r2_endpoint_url")
    @classmethod
    def _validate_r2_endpoint_url(cls, value: str | None) -> str | None:
        return _validate_https_cloud_url(value, "R2_ENDPOINT_URL")

    @field_validator("qdrant_url")
    @classmethod
    def _validate_qdrant_url(cls, value: str | None) -> str | None:
        return _validate_https_cloud_url(value, "QDRANT_URL")

    def require_r2(self) -> R2Config:
        """Validate and return required Cloudflare R2 settings."""
        return R2Config.model_validate(
            {
                "account_id": self.r2_account_id,
                "access_key_id": self.r2_access_key_id,
                "secret_access_key": self.r2_secret_access_key,
                "bucket_name": self.r2_bucket_name,
                "endpoint_url": self.r2_endpoint_url,
            }
        )

    def require_qdrant(self) -> QdrantConfig:
        """Validate and return required Qdrant Cloud settings."""
        return QdrantConfig.model_validate(
            {
                "url": self.qdrant_url,
                "api_key": self.qdrant_api_key,
            }
        )

    def require_notion(self) -> NotionConfig:
        """Validate and return required Notion integration settings."""
        return NotionConfig.model_validate(
            {
                "api_key": self.notion_api_key,
                "database_id": self.notion_database_id,
            }
        )

    def require_telegram(self) -> TelegramConfig:
        """Validate and return required Telegram alert settings."""
        return TelegramConfig.model_validate(
            {
                "bot_token": self.telegram_bot_token,
                "chat_id": self.telegram_chat_id,
            }
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached Settings instance loaded from env and root .env."""
    return Settings()
