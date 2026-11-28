"""Health endpoints (no auth needed)."""

from __future__ import annotations

import pytest

from framework.api.models import HealthResponse
from framework.api.services import HealthService


@pytest.mark.smoke
async def test_health_is_healthy(health_service: HealthService) -> None:
    resp = await health_service.check()

    assert resp.status_code == 200
    HealthResponse.model_validate(resp.json())  # fails if the response shape is wrong
    assert resp.json()["data"]["status"] == "healthy"


async def test_health_db(health_service: HealthService) -> None:
    resp = await health_service.check_db()

    assert resp.status_code in (200, 503)
    assert "data" in resp.json()
