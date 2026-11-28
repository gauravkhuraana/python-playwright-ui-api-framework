"""API test data fixtures: create a resource, hand it to the test, delete it afterwards."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

import pytest

from framework.api.services import BillersService, UsersService
from framework.data import BillerFactory, UserFactory


@pytest.fixture
async def created_user(users_service: UsersService) -> AsyncIterator[dict[str, Any]]:
    resp = await users_service.create(UserFactory.build())
    assert resp.status_code == 201, resp.text
    user = resp.json()["data"]
    yield user
    await users_service.delete(user["id"])


@pytest.fixture
async def created_biller(billers_service: BillersService) -> AsyncIterator[dict[str, Any]]:
    resp = await billers_service.create(BillerFactory.build())
    assert resp.status_code == 201, resp.text
    biller = resp.json()["data"]
    yield biller
    await billers_service.delete(biller["id"])
