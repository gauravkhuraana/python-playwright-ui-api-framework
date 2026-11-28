"""Typed settings for the framework.

Where a value comes from (first match wins):

1. Environment variables, e.g. ``API_BASE_URL=... pytest``
2. ``.env`` file in the project root
3. ``config/<APP_ENV>.yaml``  (APP_ENV defaults to ``dev``)
4. The defaults written below
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    YamlConfigSettingsSource,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CONFIG_DIR = PROJECT_ROOT / "config"


class RetryPolicy(BaseModel):
    """Retry behaviour for API calls (network errors and the status codes below)."""

    max_attempts: int = 3
    backoff_factor: float = 0.5
    retry_on_status: list[int] = [500, 502, 503, 504]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_nested_delimiter="__", extra="ignore")

    app_env: Literal["dev", "stage", "prod"] = "dev"

    # URLs
    api_base_url: str = "https://billpay-api.gauravkhurana-practice-api.workers.dev"
    ui_base_url: str = "https://gauravkhurana.com/test-automation-play/"
    e2e_base_url: str = "https://gauravkhurana.com/practise-api/ui/index.html"

    # Timeouts: seconds for the API, milliseconds for Playwright
    api_timeout_s: float = 30.0
    ui_default_timeout_ms: int = 15_000
    ui_navigation_timeout_ms: int = 30_000

    retry: RetryPolicy = RetryPolicy()

    # Secrets: demo values for the public practice API. Override via env/.env or Key Vault.
    use_keyvault: bool = False
    keyvault_name: str | None = None
    api_key: str = "demo-api-key-123"
    oauth_client_id: str = "demo-client"
    oauth_client_secret: str = "demo-secret-789"
    basic_auth_username: str = "demo"
    basic_auth_password: str = "password123"

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        yaml_file = CONFIG_DIR / f"{os.getenv('APP_ENV', 'dev')}.yaml"
        yaml_settings = YamlConfigSettingsSource(settings_cls, yaml_file=yaml_file)
        # Order = precedence. .env is already loaded into the environment by get_settings().
        return init_settings, env_settings, yaml_settings


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load settings once per test session."""
    load_dotenv(PROJECT_ROOT / ".env")  # never overrides real environment variables
    return Settings()
