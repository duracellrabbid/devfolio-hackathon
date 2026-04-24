from __future__ import annotations

from typing import Any

import requests


class ApiClient:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    def _get(self, path: str, timeout: int = 10) -> tuple[bool, dict[str, Any]]:
        try:
            response = requests.get(f"{self.base_url}{path}", timeout=timeout)
            response.raise_for_status()
            payload = response.json()
            if isinstance(payload, dict):
                return True, payload
            return True, {"data": payload}
        except Exception as exc:  # noqa: BLE001
            return False, {"error": str(exc)}

    def _post(self, path: str, body: dict[str, Any], timeout: int = 20) -> tuple[bool, dict[str, Any]]:
        try:
            response = requests.post(f"{self.base_url}{path}", json=body, timeout=timeout)
            response.raise_for_status()
            payload = response.json()
            if isinstance(payload, dict):
                return True, payload
            return True, {"data": payload}
        except Exception as exc:  # noqa: BLE001
            return False, {"error": str(exc)}

    def health(self) -> tuple[bool, dict[str, Any]]:
        return self._get("/health", timeout=5)

    def flight_schedule(self, flight_no: str) -> tuple[bool, dict[str, Any]]:
        return self._get(f"/flights/{flight_no}")

    def assigned_crew(self, flight_no: str) -> tuple[bool, dict[str, Any]]:
        return self._get(f"/assigned-crew/{flight_no}")

    def analyze_disruption(self, payload: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
        return self._post("/disruption/analyze", payload)
