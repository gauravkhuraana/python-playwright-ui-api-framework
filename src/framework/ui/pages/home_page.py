"""Page object for https://gauravkhurana.com/test-automation-play/."""

from __future__ import annotations

import re
from typing import Self

from playwright.sync_api import Locator, expect

from ..base_page import BasePage


class HomePage(BasePage):
    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading").first

    def expect_loaded(self) -> Self:
        expect(self.page).to_have_url(re.compile("test-automation-play"))
        expect(self.heading).to_be_visible()
        return self
