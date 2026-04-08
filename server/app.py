"""
FastAPI server for GDPR Compliance Auditor OpenEnv environment.

Endpoints:
- GET  /health  — Health check
- POST /reset   — Start new episode, return legal document
- POST /step    — Submit analysis, receive graded score
- GET  /state   — Current episode metadata
- GET  /tasks   — List available tasks
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from server.environment import GDPRComplianceEnvironment
from server.models import (
    ComplianceAction,
    ComplianceObservation,
    ComplianceState,
    StepResult,
)
from server.tasks import TASKS


app = FastAPI(
    title="GDPR Compliance Auditor -- OpenEnv",
    version="1.0.0",
    description=(
        "An OpenEnv environment where AI agents audit legal documents "
        "for GDPR compliance violations."
    ),
)

# CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Single environment instance
env = GDPRComplianceEnvironment()


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok", "environment": "gdpr-compliance-env"}


@app.post("/reset", response_model=ComplianceObservation)
def reset(task_id: str = None):
    """
    Start a new episode.

    Args:
        task_id: Optional query param to select a specific task.
                 If not provided, cycles through tasks in order.
    """
    return env.reset(task_id=task_id)


@app.post("/step", response_model=StepResult)
def step(action: ComplianceAction):
    """
    Submit the agent's analysis and receive a graded result.

    Body must be a valid ComplianceAction JSON object.
    """
    try:
        return env.step(action)
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/state", response_model=ComplianceState)
def state():
    """Return current episode metadata."""
    return env.state()


@app.get("/tasks")
def list_tasks():
    """List all available tasks with their difficulty and document type."""
    return {
        tid: {
            "difficulty": t["difficulty"],
            "document_type": t["document_type"],
        }
        for tid, t in TASKS.items()
    }
