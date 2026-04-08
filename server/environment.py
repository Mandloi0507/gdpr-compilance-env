"""
Core environment logic for GDPR Compliance Auditor.

Implements the OpenEnv step-reset pattern:
- reset(): initialize episode, select task, return document
- step():  validate state, call grader, return StepResult
- state(): return environment metadata
"""

import uuid

from server.models import (
    ComplianceAction,
    ComplianceObservation,
    ComplianceState,
    StepResult,
    TaskDifficulty,
)
from server.tasks import TASKS, TASK_ORDER
from server.graders import grade


class GDPRComplianceEnvironment:
    """OpenEnv-compatible GDPR compliance auditing environment."""

    def __init__(self):
        self._episode_id: str = ""
        self._current_task_id: str = ""
        self._step_count: int = 0
        self._done: bool = False
        self._current_score: float = 0.0
        self._task_index: int = 0

    def reset(self, task_id: str | None = None) -> ComplianceObservation:
        """
        Start a new episode.

        Args:
            task_id: Optional specific task to load. If None, cycles through
                     tasks in order (easy → medium → hard).

        Returns:
            ComplianceObservation with the legal document and task description.
        """
        self._episode_id = str(uuid.uuid4())
        self._step_count = 0
        self._done = False
        self._current_score = 0.0

        if task_id and task_id in TASKS:
            self._current_task_id = task_id
        else:
            self._current_task_id = TASK_ORDER[self._task_index % len(TASK_ORDER)]
            self._task_index += 1

        task = TASKS[self._current_task_id]

        return ComplianceObservation(
            document_type=task["document_type"],
            document_text=task["document_text"],
            task_description=task["task_description"],
            num_violations_hint=task.get("num_violations_hint"),
            jurisdiction=task.get("jurisdiction", "EU"),
            feedback=None,
        )

    def step(self, action: ComplianceAction) -> StepResult:
        """
        Process the agent's analysis and return a graded result.

        Args:
            action: The agent's compliance analysis.

        Returns:
            StepResult with reward score, feedback, and done flag.

        Raises:
            RuntimeError: If the episode is already done.
        """
        if self._done:
            raise RuntimeError("Episode done. Call reset() to start new episode.")

        self._step_count += 1
        self._done = True

        score, feedback = grade(self._current_task_id, action)
        self._current_score = score

        return StepResult(
            observation=ComplianceObservation(
                document_type=TASKS[self._current_task_id]["document_type"],
                document_text="",
                task_description="Episode complete.",
                feedback=feedback,
            ),
            reward=score,
            done=True,
            info={
                "task_id": self._current_task_id,
                "episode_id": self._episode_id,
            },
        )

    def state(self) -> ComplianceState:
        """Return the current environment state metadata."""
        task = TASKS.get(self._current_task_id, {})
        difficulty_map = {
            "easy": TaskDifficulty.EASY,
            "medium": TaskDifficulty.MEDIUM,
            "hard": TaskDifficulty.HARD,
        }

        return ComplianceState(
            episode_id=self._episode_id,
            current_task=self._current_task_id,
            difficulty=difficulty_map.get(
                task.get("difficulty", "easy"), TaskDifficulty.EASY
            ),
            step_count=self._step_count,
            max_steps=1,
            done=self._done,
            current_score=self._current_score,
        )
