"""Billers: list, filter, CRUD, validation errors."""

from __future__ import annotations

from typing import Any

import pytest

from framework.api.models import BillersListResponse
from framework.api.services import BillersService


@pytest.mark.smoke
async def test_list_billers_is_paginated(billers_service: BillersService) -> None:
    resp = await billers_service.list(page=1, limit=5)

    assert resp.status_code == 200
    BillersListResponse.model_validate(resp.json())  # fails if the response shape is wrong
    pagination = resp.json()["meta"]["pagination"]
    assert pagination["page"] == 1
    assert pagination["limit"] == 5


async def test_filter_billers_by_category(billers_service: BillersService) -> None:
    resp = await billers_service.list(category="telecom", limit=20)

    assert resp.status_code == 200
    categories = {biller["category"] for biller in resp.json()["data"]}
    assert categories <= {"telecom"}


async def test_list_biller_categories(billers_service: BillersService) -> None:
    resp = await billers_service.categories()

    assert resp.status_code == 200
    assert resp.json()["success"] is True


@pytest.mark.regression
async def test_get_and_check_created_biller(
    billers_service: BillersService, created_biller: dict[str, Any]
) -> None:
    resp = await billers_service.get(created_biller["id"])
    assert resp.status_code == 200
    assert resp.json()["data"]["name"] == created_biller["name"]

    head = await billers_service.exists(created_biller["id"])
    assert head.status_code == 200


async def test_create_biller_with_missing_fields_fails(billers_service: BillersService) -> None:
    resp = await billers_service.create({"name": "x"})

    assert resp.status_code == 400
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"
