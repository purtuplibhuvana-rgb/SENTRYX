"""
SENTRYX — dashboard/api_client.py
Single source of truth for all backend communication.

Critical fix: analyze() now sends {"prompt": ..., "task": ...}
so the backend evaluates the REAL user prompt instead of a canned scenario.
"""
from __future__ import annotations

import requests
from typing import Any

API_BASE = "http://localhost:7860"
TIMEOUT  = 10


class APIError(Exception):
    """Raised on any backend communication failure."""
    def __init__(self, message: str, status_code: int = 0):
        super().__init__(message)
        self.status_code = status_code


def _post(endpoint: str, payload: dict) -> dict:
    try:
        r = requests.post(f"{API_BASE}{endpoint}", json=payload, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()
    except requests.ConnectionError:
        raise APIError(
            "Cannot connect to SENTRYX backend at localhost:7860. "
            "Start it with: uvicorn backend.server:app --reload --port 7860"
        )
    except requests.Timeout:
        raise APIError(f"Request to {endpoint} timed out after {TIMEOUT}s.")
    except requests.HTTPError as exc:
        detail = ""
        try:
            detail = exc.response.json().get("detail", exc.response.text)
        except Exception:
            detail = exc.response.text
        raise APIError(
            f"HTTP {exc.response.status_code} from {endpoint}: {detail}",
            status_code=exc.response.status_code,
        ) from exc


def _get(endpoint: str) -> dict:
    try:
        r = requests.get(f"{API_BASE}{endpoint}", timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()
    except requests.ConnectionError:
        raise APIError("Cannot connect to SENTRYX backend at localhost:7860.")
    except requests.Timeout:
        raise APIError(f"GET {endpoint} timed out.")
    except requests.HTTPError as exc:
        raise APIError(f"HTTP {exc.response.status_code} from {endpoint}") from exc


# ── Public API ─────────────────────────────────────────────────────────────────

def health_check() -> bool:
    """Returns True if the backend is reachable and reports status=online."""
    try:
        data = _get("/")
        return data.get("status") == "online"
    except APIError:
        return False


def analyze(prompt: str, task: str = "general") -> dict[str, Any]:
    """
    POST /analyze with the user's actual prompt.

    Payload:  {"prompt": "<user text>", "task": "<task name>"}
    Returns:  {prompt, risk_score, threat_level, sensitivity, attack_type,
               detected_entities, action, reason, reward}
    """
    return _post("/analyze", {"prompt": prompt, "task": task})


def get_tasks() -> list[dict]:
    return _get("/tasks").get("tasks", [])


def reset(task: str) -> dict:
    return _post("/reset", {"task": task})


def step(action_type: str) -> dict:
    return _post("/step", {"action_type": action_type})


def get_state() -> dict:
    return _get("/state")