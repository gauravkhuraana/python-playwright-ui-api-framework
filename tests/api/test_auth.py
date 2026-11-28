"""Auth: OAuth2 token endpoint, API key, Basic auth, OAuth2 token caching."""

from __future__ import annotations

import pytest

from framework.api import AsyncApiClient, BasicAuth, OAuth2ClientCredentialsAuth
from framework.api.services import AuthService
from framework.config import Settings


@pytest.mark.smoke
async def test_get_oauth_token(auth_service: AuthService, settings: Settings) -> None:
    resp = await auth_service.get_token(
        client_id=settings.oauth_client_id,
        client_secret=settings.oauth_client_secret,
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["access_token"]
    assert body["token_type"].lower() == "bearer"
    assert body["expires_in"] > 0


async def test_oauth_token_with_wrong_secret_is_rejected(
    auth_service: AuthService, settings: Settings
) -> None:
    resp = await auth_service.get_token(
        client_id=settings.oauth_client_id, client_secret="wrong-secret"
    )

    assert resp.status_code == 401


async def test_me_with_api_key(auth_service: AuthService) -> None:
    resp = await auth_service.me()

    assert resp.status_code == 200
    assert resp.json()["data"]["authMethod"] == "api_key"


async def test_me_with_basic_auth(settings: Settings) -> None:
    auth = BasicAuth(settings.basic_auth_username, settings.basic_auth_password)
    async with AsyncApiClient(auth=auth) as client:
        resp = await client.get("/v1/auth/me")

    assert resp.status_code == 200
    assert resp.json()["data"]["authMethod"] == "basic"


async def test_oauth2_token_is_reused(oauth2_auth: OAuth2ClientCredentialsAuth) -> None:
    async with AsyncApiClient(auth=oauth2_auth) as client:
        first = await client.get("/v1/auth/me")
        token = oauth2_auth.access_token
        second = await client.get("/v1/auth/me")

    assert first.status_code == second.status_code == 200
    assert token is not None
    assert oauth2_auth.access_token == token, "token should be cached, not fetched again"
