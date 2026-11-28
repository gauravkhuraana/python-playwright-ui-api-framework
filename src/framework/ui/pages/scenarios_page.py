"""Page object for the practise-api scenarios screen (a hash-routed SPA)."""

from __future__ import annotations

import re
from typing import Self

from playwright.sync_api import Locator, expect

from ..base_page import BasePage


class ScenariosPage(BasePage):
    path = "#/scenarios"

    @property
    def base_url(self) -> str:
        return self.settings.e2e_base_url

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading").first

    def expect_loaded(self) -> Self:
        expect(self.page).to_have_url(re.compile("#/scenarios"))
        expect(self.heading).to_be_visible()
        return self
