from __future__ import annotations

import logging
from typing import Optional

from bs4 import BeautifulSoup

from core.dispatcher import OutputDispatcher
from core.http_client import CurlHttpClient
from core.browser_client import PlaywrightBrowser


logger = logging.getLogger(__name__)


class Parser:
    def __init__(self, dispatcher: OutputDispatcher) -> None:
        self.dispatcher = dispatcher
        self.http = CurlHttpClient()

    def parse_with_http(self, url: str) -> None:
        html = self.http.get_text(url)
        self._emit_page_text(html)

    async def parse_with_browser(self, url: str, wait_selector: Optional[str] = None) -> None:
        async with PlaywrightBrowser(headless=True) as browser:
            html = await browser.get_page_content(url, wait_selector=wait_selector)
        self._emit_page_text(html)

    def _emit_page_text(self, html: str) -> None:
        soup = BeautifulSoup(html, "lxml")
        text = soup.get_text("\n", strip=True)
        self.dispatcher.dispatch(text)



