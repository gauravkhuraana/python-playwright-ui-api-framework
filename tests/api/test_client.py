"""Behaviour of the API client itself, using the API's /v1/simulate endpoints."""

from __future__ import annotations

import pytest

from framework.api import AsyncApiClient


async def test_retries_end_with_the_real_response(api_client: AsyncApiClient) -> None:
    """A 503 is retried; when retries run out the test gets the 503, not a tenacity error."""
    resp = await api_client.get("/v1/simulate/status/503")

    assert resp.status_code == 503


async def test_expected_status_gives_a_readable_error(api_client: AsyncApiClient) -> None:
    with pytest.raises(AssertionError, match="expected 200, got 404"):
        await api_client.get("/v1/simulate/status/404", expected_status=200)
