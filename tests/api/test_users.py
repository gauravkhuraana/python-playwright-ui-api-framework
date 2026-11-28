"""Users: create (via fixture), read, update, not-found."""

from __future__ import annotations

from typing import Any

import pytest

from framework.api.services import UsersService


@pytest.mark.regression
async def test_get_created_user(users_service: UsersService, created_user: dict[str, Any]) -> None:
    resp = await users_service.get(created_user["id"])

    assert resp.status_code == 200
    assert resp.json()["data"]["email"] == created_user["email"]


@pytest.mark.regression
async def test_patch_user_first_name(
    users_service: UsersService, created_user: dict[str, Any]
) -> None:
    resp = await users_service.patch(created_user["id"], {"firstName": "Updated"})

    assert resp.status_code == 200
    assert resp.json()["data"]["firstName"] == "Updated"


async def test_unknown_user_returns_404(users_service: UsersService) -> None:
    resp = await users_service.get("user-does-not-exist")

    assert resp.status_code == 404
