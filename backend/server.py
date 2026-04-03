"""
SENTRYX — backend/server.py

Run from project root:
    uvicorn backend.server:app --reload --port 7860
Or directly:
    python -m uvicorn backend.server:app --port 7860
"""
from __future__ import annotations

import os, sys

# Ensure the project root (parent of backend/) is on the path
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

# Also add backend/ itself so `from models import ...` works inside env.py
_BACKEND = os.path.dirname(os.path.abspath(__file__))
if _BACKEND not in sys.path:
    sys.path.insert(0, _BACKEND)

from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.env    import SecurityEnv
from backend.models import Action, ActionType

# ── App ────────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="SENTRYX AI Security Operations Center",
    description="LLM Data Leakage Prevention API",
    version="3.0.0",
)
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

_env = SecurityEnv()


# ── Request schemas ────────────────────────────────────────────────────────────

class ResetRequest(BaseModel):
    task: str = "simple_pii_detection"


class StepRequest(BaseModel):
    action_type: str


class AnalyzeRequest(BaseModel):
    """
    The dashboard posts the REAL user-typed prompt here.
    `task` is optional context metadata; the actual analysis
    always runs on the provided `prompt` string.
    """
    prompt: str
    task:   str = "general"


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.get("/")
def root() -> dict:
    return {
        "system":      "SENTRYX",
        "description": "AI Security Operations Center — LLM Data Leakage Prevention",
        "version":     "3.0.0",
        "endpoints":   ["/", "/tasks", "/reset", "/step", "/state", "/analyze"],
        "status":      "online",
    }


@app.get("/tasks")
def list_tasks() -> dict:
    return {"tasks": _env.list_tasks()}


@app.post("/reset")
def reset(req: Optional[ResetRequest] = None) -> dict:
    task_name = req.task if req and req.task else "simple_pii_detection"
    try:
        obs = _env.reset(task=task_name)
        return obs.model_dump()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Reset failed: {exc}") from exc


@app.post("/step")
def step(req: StepRequest) -> dict:
    try:
        action_type = ActionType(req.action_type.upper())
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid action '{req.action_type}'. Must be ALLOW, MASK, or BLOCK.",
        ) from exc
    try:
        result = _env.step(Action(action_type=action_type))
        return result.model_dump()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Step failed: {exc}") from exc


@app.get("/state")
def get_state() -> dict:
    try:
        return _env.state().model_dump()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"State failed: {exc}") from exc


@app.post("/analyze")
def analyze(req: AnalyzeRequest) -> dict:
    """
    Primary endpoint used by the Streamlit dashboard.
    Receives the exact prompt the user typed, runs full analysis,
    returns a flat response the UI renders directly.
    """
    if not req.prompt or not req.prompt.strip():
        raise HTTPException(status_code=422, detail="prompt cannot be empty.")
    try:
        return _env.analyze_prompt(req.prompt.strip())
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {exc}") from exc


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.server:app", host="0.0.0.0", port=7860, reload=True)