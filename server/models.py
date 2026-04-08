"""
Pydantic v2 models for the GDPR Compliance Auditor OpenEnv environment.

Defines:
- Enums: Severity, TaskDifficulty
- Action: ComplianceAction (what the AI agent submits)
- Observation: ComplianceObservation (what the environment returns)
- State: ComplianceState (episode metadata)
- StepResult: full response from step()
"""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class Severity(str, Enum):
    """Severity level of a GDPR violation."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TaskDifficulty(str, Enum):
    """Difficulty tier for tasks."""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


# ---------------------------------------------------------------------------
# ACTION -- what the AI agent sends to step()
# ---------------------------------------------------------------------------
class ComplianceAction(BaseModel):
    """The agent's analysis submitted via POST /step."""
    violations_found: list[str] = Field(
        description="List of GDPR violations found in the document.",
        examples=[["No data retention period specified"]],
    )
    gdpr_articles_cited: list[str] = Field(
        description="GDPR article numbers corresponding to each violation.",
        examples=[["Article 13(2)(a)", "Article 7(3)"]],
    )
    explanation: str = Field(
        description="Detailed explanation of WHY these are violations.",
        min_length=10,
    )
    suggested_fix: str = Field(
        description="Concrete, specific fix needed.",
        min_length=10,
    )
    severity: Severity = Field(description="Overall severity rating.")
    confidence: float = Field(default=0.8, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# OBSERVATION -- what the environment sends back
# ---------------------------------------------------------------------------
class ComplianceObservation(BaseModel):
    """Observation returned to the agent after reset() or step()."""
    document_type: str
    document_text: str
    task_description: str
    num_violations_hint: Optional[int] = None
    jurisdiction: str = "EU"
    feedback: Optional[str] = None


# ---------------------------------------------------------------------------
# STATE -- episode metadata
# ---------------------------------------------------------------------------
class ComplianceState(BaseModel):
    """Current state of the environment episode."""
    episode_id: str
    current_task: str
    difficulty: TaskDifficulty
    step_count: int = 0
    max_steps: int = 1
    done: bool = False
    current_score: float = 0.0


# ---------------------------------------------------------------------------
# STEP RESULT -- full response from step()
# ---------------------------------------------------------------------------
class StepResult(BaseModel):
    """Complete response from the step() endpoint."""
    observation: ComplianceObservation
    reward: float = Field(ge=0.0, le=1.0)
    done: bool
    info: dict = {}
