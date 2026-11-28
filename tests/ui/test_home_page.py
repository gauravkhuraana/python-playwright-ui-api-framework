"""UI tests for the test-automation-play home page."""

from __future__ import annotations

import pytest
from playwright.sync_api import Page, expect

from framework.ui.pages import HomePage


@pytest.mark.smoke
def test_home_page_loads(page: Page) -> None:
    HomePage(page).open().expect_loaded()


def test_home_page_has_a_title(page: Page) -> None:
    HomePage(page).open()

    expect(page).not_to_have_title("")
