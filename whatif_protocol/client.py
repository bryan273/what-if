"""Read-only health & protocol client for the hosted WHAT IF cloud simulation service."""

from __future__ import annotations

import json
import urllib.request
from typing import Any, Dict

DEFAULT_PUBLIC_API = "https://wzdkroxbfrlqijbeiwpk.supabase.co/functions/v1/whatif-ai"


class WhatIfCloudClient:
    def __init__(self, base_url: str = DEFAULT_PUBLIC_API, timeout_sec: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_sec = timeout_sec

    def health(self) -> Dict[str, Any]:
        url = f"{self.base_url}/health"
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
            return json.loads(resp.read().decode("utf-8"))
