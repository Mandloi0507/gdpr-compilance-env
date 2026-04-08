"""
Deterministic graders for GDPR Compliance Auditor.

Each grader scores the agent's response with partial credit using
keyword matching and structural checks.

Scoring breakdown:
- Easy:   violation(0.30) + article(0.25) + explanation(0.20) + fix(0.25)
- Medium: per-violation(0.30 each) + bonus(0.10)
- Hard:   critical(0.40) + secondary(0.30) + count(0.20) + remediation(0.10)
"""

from server.models import ComplianceAction
from server.tasks import TASKS


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def _combined_text(action: ComplianceAction) -> str:
    """Combine all text fields from the action into a single lowercase string."""
    parts = []
    parts.extend(action.violations_found)
    parts.extend(action.gdpr_articles_cited)
    parts.append(action.explanation)
    parts.append(action.suggested_fix)
    return " ".join(parts).lower()


def _contains_any(text: str, keywords: list[str]) -> bool:
    """Check if the text contains any of the given keywords (case-insensitive)."""
    return any(kw.lower() in text for kw in keywords)


# ---------------------------------------------------------------------------
# Grader 1 — Easy Task
# Components: violation(0.30) + article(0.25) + explanation(0.20) + fix(0.25)
# ---------------------------------------------------------------------------
def grade_task_easy(action: ComplianceAction) -> tuple[float, str]:
    """Grade the easy task: single violation in a privacy policy."""
    score = 0.0
    feedback_parts = []
    gt = TASKS["task_easy"]["ground_truth"]
    full_text = _combined_text(action)

    # Component 1: Retention violation identified? (0.30)
    if _contains_any(full_text, gt["keywords_violation"]):
        score += 0.30
        feedback_parts.append("Correctly identified missing data retention period.")
    else:
        feedback_parts.append("Missed main violation: no data retention period.")

    # Component 2: Article 13 cited? (0.25)
    if _contains_any(full_text, gt["keywords_article"]):
        score += 0.25
        feedback_parts.append("Correctly cited Article 13.")
    else:
        feedback_parts.append("Did not cite Article 13(2)(a).")

    # Component 3: Explanation quality (0.20)
    if len(action.explanation) >= 80:
        score += 0.20
        feedback_parts.append("Good explanation provided.")
    elif len(action.explanation) >= 40:
        score += 0.10
        feedback_parts.append("Partial explanation — could be more detailed.")
    else:
        feedback_parts.append("Explanation too brief.")

    # Component 4: Concrete fix suggested? (0.25)
    if _contains_any(full_text, gt["correct_fix_keywords"]) and len(action.suggested_fix) >= 30:
        score += 0.25
        feedback_parts.append("Concrete fix with retention period suggested.")
    elif len(action.suggested_fix) >= 20:
        score += 0.10
        feedback_parts.append("Fix suggested but lacks specificity.")
    else:
        feedback_parts.append("No meaningful fix suggested.")

    return round(min(score, 1.0), 4), " | ".join(feedback_parts)


# ---------------------------------------------------------------------------
# Grader 2 — Medium Task
# Components: per-violation(0.30 each) + bonus(0.10) = max 1.0
# ---------------------------------------------------------------------------
def grade_task_medium(action: ComplianceAction) -> tuple[float, str]:
    """Grade the medium task: three violations in Terms of Service."""
    score = 0.0
    found_count = 0
    feedback_parts = []
    gt = TASKS["task_medium"]["ground_truth"]
    full_text = _combined_text(action)

    for v in gt["per_violation"]:
        if _contains_any(full_text, v["keywords"]):
            score += 0.30
            found_count += 1
            feedback_parts.append(f"Found violation: {v['name']}.")
        else:
            feedback_parts.append(f"Missed violation: {v['name']}.")

    # Bonus for finding all 3
    if found_count == 3:
        score += 0.10
        feedback_parts.append("Bonus: all 3 violations identified!")

    return round(min(score, 1.0), 4), " | ".join(feedback_parts)


# ---------------------------------------------------------------------------
# Grader 3 — Hard Task
# Components: critical(0.40) + secondary(0.30) + count(0.20) + remediation(0.10)
# ---------------------------------------------------------------------------
def grade_task_hard(action: ComplianceAction) -> tuple[float, str]:
    """Grade the hard task: cross-border data transfer agreement."""
    score = 0.0
    feedback_parts = []
    gt = TASKS["task_hard"]["ground_truth"]
    full_text = _combined_text(action)

    # Critical: SCCs + Schrems II found? (0.40)
    critical_found = sum(1 for kw in gt["keywords_critical"] if kw.lower() in full_text)
    if critical_found >= 2:
        score += 0.40
        feedback_parts.append("Identified critical issues (SCCs / Schrems II / TIA).")
    elif critical_found >= 1:
        score += 0.20
        feedback_parts.append("Partially identified critical transfer issues.")
    else:
        feedback_parts.append("Missed critical transfer safeguard issues.")

    # Secondary violations (0.30)
    secondary_count = sum(1 for kw in gt["keywords_good"] if kw.lower() in full_text)
    if secondary_count >= 3:
        score += 0.30
        feedback_parts.append("Identified secondary violations (Article 44, 28, etc.).")
    elif secondary_count >= 1:
        score += 0.15
        feedback_parts.append("Partially identified secondary violations.")
    else:
        feedback_parts.append("Missed secondary violations.")

    # Number of violations identified (0.20)
    if len(action.violations_found) >= gt["min_violations_expected"]:
        score += 0.20
        feedback_parts.append(f"Identified {len(action.violations_found)} violations (minimum {gt['min_violations_expected']} expected).")
    else:
        score += 0.10
        feedback_parts.append(f"Only identified {len(action.violations_found)} violations (expected at least {gt['min_violations_expected']}).")

    # Remediation plan quality (0.10)
    if len(action.suggested_fix) >= 100:
        score += 0.10
        feedback_parts.append("Comprehensive remediation plan provided.")
    elif len(action.suggested_fix) >= 40:
        score += 0.05
        feedback_parts.append("Basic remediation plan — could be more detailed.")
    else:
        feedback_parts.append("Remediation plan too brief.")

    return round(min(score, 1.0), 4), " | ".join(feedback_parts)


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------
GRADERS = {
    "task_easy": grade_task_easy,
    "task_medium": grade_task_medium,
    "task_hard": grade_task_hard,
}


def grade(task_id: str, action: ComplianceAction) -> tuple[float, str]:
    """Dispatch grading to the appropriate task-specific grader."""
    if task_id not in GRADERS:
        raise ValueError(f"Unknown task_id: {task_id}")
    return GRADERS[task_id](action)
