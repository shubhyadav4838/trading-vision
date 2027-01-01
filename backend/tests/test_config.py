"""Unit tests for typed environment settings and Trading Safety Law guards."""

from pathlib import Path

import pytest
from dotenv import dotenv_values
from pydantic import ValidationError

from core.config import (
    ROOT_ENV_FILE,
    AppEnv,
    ExecutionMode,
    Settings,
    find_forbidden_live_trading_keys,
    get_settings,
)

VALID_DATABASE_URL = (
    "postgresql+asyncpg://trader:super-secret@ep-example.us-east-2.aws.neon.tech/"
    "neondb?sslmode=require&channel_binding=require"
)

MANAGED_ENV_KEYS = (
    "APP_ENV",
    "EXECUTION_MODE",
    "DATABASE_URL",
    "R2_ACCOUNT_ID",
    "R2_ACCESS_KEY_ID",
    "R2_SECRET_ACCESS_KEY",
    "R2_BUCKET_NAME",
    "R2_ENDPOINT_URL",
    "QDRANT_URL",
    "QDRANT_API_KEY",
    "NOTION_API_KEY",
    "NOTION_DATABASE_ID",
    "TELEGRAM_BOT_TOKEN",
    "TELEGRAM_CHAT_ID",
    "BINANCE_API_KEY",
    "BYBIT_API_SECRET",
    "EXCHANGE_API_KEY",
    "LIVE_EXECUTION_ENABLED",
)


@pytest.fixture(autouse=True)
def clean_env_and_cache(monkeypatch: pytest.MonkeyPatch):
    """Isolate every test from ambient environment variables and cached settings."""
    for key in MANAGED_ENV_KEYS:
        monkeypatch.delenv(key, raising=False)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_missing_database_url_raises_validation_error() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


@pytest.mark.parametrize(
    "bad_url",
    [
        "",
        "   ",
        "sqlite:///local.db",
        "mysql://user:pass@example.com/db",
        "postgresql+asyncpg://user:pass@localhost:5432/neondb",
        "postgresql+asyncpg://user:pass@127.0.0.1:5432/neondb",
        "postgresql+asyncpg://user:pass@[::1]:5432/neondb",
    ],
)
def test_invalid_or_local_database_url_raises_validation_error(
    monkeypatch: pytest.MonkeyPatch,
    bad_url: str,
) -> None:
    monkeypatch.setenv("DATABASE_URL", bad_url)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_minimal_valid_database_url_defaults_safe_and_masks_secret(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", VALID_DATABASE_URL)

    settings = Settings(_env_file=None)

    assert settings.app_env is AppEnv.DEVELOPMENT
    assert settings.execution_mode is ExecutionMode.ALERT_ONLY
    assert settings.database_url.get_secret_value() == VALID_DATABASE_URL
    assert "super-secret" not in repr(settings)


def test_execution_mode_paper_allowed_and_live_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", VALID_DATABASE_URL)
    monkeypatch.setenv("EXECUTION_MODE", "paper")
    assert Settings(_env_file=None).execution_mode is ExecutionMode.PAPER

    for bad_mode in ("LIVE", "AUTO", "invalid"):
        monkeypatch.setenv("EXECUTION_MODE", bad_mode)
        with pytest.raises(ValidationError):
            Settings(_env_file=None)


@pytest.mark.parametrize(
    "forbidden_key",
    [
        "BINANCE_API_KEY",
        "BYBIT_API_SECRET",
        "EXCHANGE_API_KEY",
        "LIVE_EXECUTION_ENABLED",
    ],
)
def test_live_trading_keys_rejected_across_env_dotenv_and_kwargs(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    forbidden_key: str,
) -> None:
    # Channel 1: os.environ
    monkeypatch.setenv("DATABASE_URL", VALID_DATABASE_URL)
    monkeypatch.setenv(forbidden_key, "live-secret-value")
    with pytest.raises(ValidationError, match=forbidden_key):
        Settings(_env_file=None)

    # Channel 2: dotenv file
    monkeypatch.delenv(forbidden_key)
    env_file = tmp_path / ".env"
    env_file.write_text(
        f"DATABASE_URL={VALID_DATABASE_URL}\n{forbidden_key}=live-secret-value\n",
        encoding="utf-8",
    )
    with pytest.raises(ValidationError, match=forbidden_key):
        Settings(_env_file=env_file)

    # Channel 3: direct kwargs
    with pytest.raises(ValidationError, match=forbidden_key):
        Settings(
            _env_file=None,
            DATABASE_URL=VALID_DATABASE_URL,
            **{forbidden_key: "live-secret-value"},
        )


def test_empty_live_key_placeholder_does_not_false_positive(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        f"DATABASE_URL={VALID_DATABASE_URL}\nBINANCE_API_KEY=\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("BINANCE_API_KEY", "   ")

    settings = Settings(_env_file=env_file)
    assert settings.execution_mode is ExecutionMode.ALERT_ONLY


def test_env_example_copy_with_only_database_url_and_service_subcontracts(
    tmp_path: Path,
) -> None:
    template_path = ROOT_ENV_FILE.parent / ".env.example"
    template_text = template_path.read_text(encoding="utf-8")
    env_file = tmp_path / ".env"
    env_file.write_text(
        template_text.replace("DATABASE_URL=", f"DATABASE_URL={VALID_DATABASE_URL}", 1),
        encoding="utf-8",
    )

    settings = Settings(_env_file=env_file)
    assert settings.execution_mode is ExecutionMode.ALERT_ONLY
    assert settings.r2_endpoint_url is None
    assert settings.qdrant_url is None

    with pytest.raises(ValidationError):
        settings.require_r2()
    with pytest.raises(ValidationError):
        settings.require_qdrant()
    with pytest.raises(ValidationError):
        settings.require_notion()
    with pytest.raises(ValidationError):
        settings.require_telegram()

    populated = Settings(
        _env_file=None,
        database_url=VALID_DATABASE_URL,
        r2_account_id="acct123",
        r2_access_key_id="r2-key",
        r2_secret_access_key="r2-secret",
        r2_bucket_name="trading-vision-media",
        r2_endpoint_url="https://acct123.r2.cloudflarestorage.com",
        qdrant_url="https://cluster.aws.cloud.qdrant.io:6333",
        qdrant_api_key="qdrant-key",
        notion_api_key="ntn_test",
        notion_database_id="0123456789abcdef0123456789abcdef",
        telegram_bot_token="123456:ABC",
        telegram_chat_id="987654321",
    )

    assert populated.require_r2().bucket_name == "trading-vision-media"
    assert populated.require_qdrant().url == "https://cluster.aws.cloud.qdrant.io:6333"
    assert populated.require_notion().database_id == "0123456789abcdef0123456789abcdef"
    assert populated.require_telegram().chat_id == "987654321"


@pytest.mark.parametrize(
    "field_name,bad_url",
    [
        ("r2_endpoint_url", "http://acct123.r2.cloudflarestorage.com"),
        ("r2_endpoint_url", "https://localhost:9000"),
        ("qdrant_url", "http://cluster.aws.cloud.qdrant.io:6333"),
        ("qdrant_url", "https://127.0.0.1:6333"),
    ],
)
def test_non_https_or_local_cloud_urls_rejected(
    field_name: str,
    bad_url: str,
) -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, database_url=VALID_DATABASE_URL, **{field_name: bad_url})


def test_get_settings_caches_and_reloads_after_cache_clear(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", VALID_DATABASE_URL)
    first = get_settings()
    second = get_settings()
    assert first is second

    monkeypatch.setenv("EXECUTION_MODE", "PAPER")
    assert get_settings().execution_mode is ExecutionMode.ALERT_ONLY

    get_settings.cache_clear()
    reloaded = get_settings()
    assert reloaded is not first
    assert reloaded.execution_mode is ExecutionMode.PAPER


def test_repo_env_example_contract_is_safe() -> None:
    template_path = ROOT_ENV_FILE.parent / ".env.example"
    assert template_path.is_file()

    values = dotenv_values(template_path, encoding="utf-8")
    assert values["EXECUTION_MODE"] == "ALERT_ONLY"
    assert values["APP_ENV"] == "development"
    assert find_forbidden_live_trading_keys(values) == []

    secret_keys = (
        "DATABASE_URL",
        "R2_ACCOUNT_ID",
        "R2_ACCESS_KEY_ID",
        "R2_SECRET_ACCESS_KEY",
        "R2_BUCKET_NAME",
        "R2_ENDPOINT_URL",
        "QDRANT_URL",
        "QDRANT_API_KEY",
        "NOTION_API_KEY",
        "NOTION_DATABASE_ID",
        "TELEGRAM_BOT_TOKEN",
        "TELEGRAM_CHAT_ID",
    )
    for key in secret_keys:
        assert key in values
        assert not values[key]
