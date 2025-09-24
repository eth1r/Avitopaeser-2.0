from __future__ import annotations

import json
import os
import random
from typing import Dict, Any, Optional

from curl_cffi import requests as curl

from utils.header_loader import load_custom_headers
from utils.user_agent_loader import load_user_agents


class CurlHttpClient:
    def __init__(self, cookie_path: Optional[str] = None) -> None:
        self.cookie_path = cookie_path or os.path.join(os.getcwd(), "services", "cookie.json")
        self._session = curl.Session()
        self._session.impersonate = "chrome"
        self._headers = load_custom_headers()
        self._user_agents = load_user_agents()
        if os.path.exists(self.cookie_path):
            try:
                with open(self.cookie_path, "r", encoding="utf-8") as f:
                    cookies = json.load(f)
                self._session.cookies.update(cookies)
            except Exception:
                pass

    def _choose_ua(self) -> str:
        if self._user_agents:
            return random.choice(self._user_agents)
        return self._headers.get("user-agent", "Mozilla/5.0")

    def _build_headers(self) -> Dict[str, str]:
        headers = dict(self._headers)
        headers["user-agent"] = self._choose_ua()
        return headers

    def get_text(self, url: str, timeout: int = 30) -> str:
        resp = self._session.get(
            url,
            headers=self._build_headers(),
            timeout=timeout,
            allow_redirects=True,
            impersonate="chrome",
        )
        resp.raise_for_status()
        self._persist_cookies()
        return resp.text

    def _persist_cookies(self) -> None:
        try:
            os.makedirs(os.path.dirname(self.cookie_path), exist_ok=True)
            with open(self.cookie_path, "w", encoding="utf-8") as f:
                json.dump(self._session.cookies.get_dict(), f)
        except Exception:
            pass



