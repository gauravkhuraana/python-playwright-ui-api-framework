"""End-to-end: the scenarios UI loads and the backend API behind it is healthy.

UI tests use Playwright's sync API, so the API check here uses Playwright's own
request client (``page.request``) instead of the async httpx client.
"""

from __future__ import annotations

import pytest
from playwright.sync_api import Page, expect

from framework.config import Settings
from framework.ui.pages import ScenariosPage


@pytest.mark.smoke
def test_scenarios_page_loads(page: Page) -> None:
    ScenariosPage(page).open().expect_loaded()


def test_scenarios_page_and_api_are_both_up(page: Page, settings: Settings) -> None:
    ScenariosPage(page).open().expect_loaded()

    resp = page.request.get(f"{settings.api_base_url}/health")
    expect(resp).to_be_ok()
    assert resp.json()["data"]["status"] == "healthy"
