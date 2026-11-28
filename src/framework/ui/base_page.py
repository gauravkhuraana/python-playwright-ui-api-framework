"""Base class for page objects.

Playwright already auto-waits on every action and pytest-playwright already saves
screenshots, videos and traces for failed tests, so this class stays small:
it only knows the page URL and applies the timeouts from settings.
"""

from __future__ import annotations

import logging
from typing import Self

from playwright.sync_api import Page

from ..config import Settings, get_settings

log = logging.getLogger(__name__)


class BasePage:
    #: Path added to :attr:`base_url`, e.g. ``"login"`` or ``"#/scenarios"``.
    path: str = ""

    def __init__(self, page: Page, settings: Settings | None = None) -> None:
        self.page = page
        self.settings = settings or get_settings()
        page.set_default_timeout(self.settings.ui_default_timeout_ms)
        page.set_default_navigation_timeout(self.settings.ui_navigation_timeout_ms)

    @property
    def base_url(self) -> str:
        """Override in a page object that lives on a different site."""
        return self.settings.ui_base_url

    @property
    def url(self) -> str:
        return self.base_url + self.path

    def open(self) -> Self:
        log.info("Opening %s", self.url)
        self.page.goto(self.url)
        return self
