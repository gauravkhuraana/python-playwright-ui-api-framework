"""Shared pytest fixtures and hooks.

API fixtures (``api_client`` and one fixture per service) live here so any test
folder can use them. Playwright fixtures (``page``, ``browser`` ...) come from
pytest-playwright.
"""

from __future__ import annotations

import os
from collections.abc import AsyncIterator
from pathlib import Path

import pytest

from framework.api import ApiKeyAuth, AsyncApiClient, AuthStrategy, OAuth2ClientCredentialsAuth
from framework.api.services import (
    AuthService,
    BillersService,
    BillsService,
    FilesService,
    HealthService,
    PaymentMethodsService,
    PaymentsService,
    UsersService,
)
from framework.config import Settings, get_settings
from framework.secrets import get_secret

# ---------- settings ---------------------------------------------------------


@pytest.fixture(scope="session")
def settings() -> Settings:
    return get_settings()


# ---------- API client ---------------------------------------------------------


@pytest.fixture
def auth(settings: Settings) -> AuthStrategy:
    """Auth used by ``api_client``. Override this fixture in a test module to switch."""
    return ApiKeyAuth(api_key=get_secret("api-key", default=settings.api_key))


@pytest.fixture
def oauth2_auth(settings: Settings) -> OAuth2ClientCredentialsAuth:
    return OAuth2ClientCredentialsAuth(
        client_id=settings.oauth_client_id,
        client_secret=get_secret("oauth-client-secret", default=settings.oauth_client_secret),
    )


@pytest.fixture
async def api_client(auth: AuthStrategy) -> AsyncIterator[AsyncApiClient]:
    async with AsyncApiClient(auth=auth) as client:
        yield client


# ---------- one fixture per service ----------------------------------------------


@pytest.fixture
def health_service(api_client: AsyncApiClient) -> HealthService:
    return HealthService(api_client)


@pytest.fixture
def auth_service(api_client: AsyncApiClient) -> AuthService:
    return AuthService(api_client)


@pytest.fixture
def billers_service(api_client: AsyncApiClient) -> BillersService:
    return BillersService(api_client)


@pytest.fixture
def bills_service(api_client: AsyncApiClient) -> BillsService:
    return BillsService(api_client)


@pytest.fixture
def payments_service(api_client: AsyncApiClient) -> PaymentsService:
    return PaymentsService(api_client)


@pytest.fixture
def payment_methods_service(api_client: AsyncApiClient) -> PaymentMethodsService:
    return PaymentMethodsService(api_client)


@pytest.fixture
def users_service(api_client: AsyncApiClient) -> UsersService:
    return UsersService(api_client)


@pytest.fixture
def files_service(api_client: AsyncApiClient) -> FilesService:
    return FilesService(api_client)


# ---------- hooks ----------------------------------------------------------------


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Tag tests by folder, so ``-m api`` / ``-m ui`` / ``-m e2e`` always work."""
    for item in items:
        folder = Path(item.path).parent.name
        if folder in ("api", "ui", "e2e"):
            item.add_marker(folder)


def pytest_sessionstart(session: pytest.Session) -> None:
    """Show the environment on the Allure report's overview page."""
    settings = get_settings()
    results_dir = Path("reports/allure-results")
    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "environment.properties").write_text(
        f"app_env={settings.app_env}\n"
        f"api_base_url={settings.api_base_url}\n"
        f"ui_base_url={settings.ui_base_url}\n"
        f"ci={os.getenv('CI', 'false')}\n",
        encoding="utf-8",
    )
