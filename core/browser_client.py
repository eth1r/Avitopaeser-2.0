from __future__ import annotations

import asyncio
import json
import os
from typing import Optional

from playwright.async_api import async_playwright, BrowserContext


class PlaywrightBrowser:
    def __init__(self, cookie_path: Optional[str] = None, headless: bool = True) -> None:
        self.cookie_path = cookie_path or os.path.join(os.getcwd(), "services", "cookie.json")
        self.headless = headless
        self._context: Optional[BrowserContext] = None

    async def __aenter__(self) -> "PlaywrightBrowser":
        self._pw = await async_playwright().start()
        browser = await self._pw.chromium.launch(headless=self.headless, args=[
            "--disable-blink-features=AutomationControlled",
        ])
        context_args = {
            "user_agent": None,
            "viewport": {"width": 1366, "height": 768},
            "bypass_csp": True,
        }
        self._context = await browser.new_context(**context_args)
        await self._restore_cookies()
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        await self._save_cookies()
        if self._context is not None:
            await self._context.close()
        await self._pw.stop()

    async def _restore_cookies(self) -> None:
        if self._context is None:
            return
        if os.path.exists(self.cookie_path):
            try:
                with open(self.cookie_path, "r", encoding="utf-8") as f:
                    cookies = json.load(f)
                if cookies:
                    await self._context.add_cookies([
                        {"name": k, "value": v, "domain": ".", "path": "/"}
                        for k, v in cookies.items()
                    ])
            except Exception:
                pass

    async def _save_cookies(self) -> None:
        if self._context is None:
            return
        try:
            os.makedirs(os.path.dirname(self.cookie_path), exist_ok=True)
            cookies = await self._context.cookies()
            # Flatten to simple name->value for reuse in curl-cffi
            data = {c["name"]: c["value"] for c in cookies}
            with open(self.cookie_path, "w", encoding="utf-8") as f:
                json.dump(data, f)
        except Exception:
            pass

    async def get_page_content(self, url: str, wait_selector: Optional[str] = None, timeout_ms: int = 30000) -> str:
        if self._context is None:
            raise RuntimeError("Browser context is not initialized")
        page = await self._context.new_page()
        # Basic stealth: remove webdriver flag
        await page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        await page.route("**/*", lambda route: route.continue_())
        response = await page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
        if wait_selector:
            try:
                await page.wait_for_selector(wait_selector, timeout=timeout_ms)
            except Exception:
                pass
        content = await page.content()
        await page.close()
        return content



