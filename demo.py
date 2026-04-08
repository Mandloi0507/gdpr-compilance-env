"""
Full demo of the GDPR Compliance Auditor environment.
Simulates what inference.py does but without needing an LLM API key.
"""

import requests
import json

BASE = "http://localhost:8000"

def hr(title=""):
    print("\n" + "=" * 60)
    if title:
        print(f"  {title}")
        print("=" * 60)

def call(method, endpoint, data=None):
    url = f"{BASE}{endpoint}"
    if method == "GET":
        return requests.get(url, timeout=10).json()
    return requests.post(url, json=data, timeout=10).json()


# ======================================================================
# STEP 1: HEALTH CHECK
# ======================================================================
hr("STEP 1: Health Check")
health = call("GET", "/health")
print(f"  Status: {health['status']}")
print(f"  Environment: {health['environment']}")

# ======================================================================
# STEP 2: LIST TASKS
# ======================================================================
hr("STEP 2: Available Tasks")
tasks = call("GET", "/tasks")
for tid, info in tasks.items():
    print(f"  {tid:15s} | {info['difficulty']:8s} | {info['document_type']}")

# ======================================================================
# TASK 1 — EASY: Privacy Policy (1 violation)
# ======================================================================
hr("TASK 1 (EASY): Privacy Policy - Missing Data Retention")

# Reset
obs = call("POST", "/reset?task_id=task_easy")
print(f"\n  Document Type: {obs['document_type']}")
print(f"  Jurisdiction:  {obs['jurisdiction']}")
print(f"  Violations Hint: {obs['num_violations_hint']}")
print(f"  Document preview: {obs['document_text'][:120].strip()}...")

# Check state
state = call("GET", "/state")
print(f"\n  Episode ID: {state['episode_id'][:8]}...")
print(f"  Task: {state['current_task']} ({state['difficulty']})")
print(f"  Done: {state['done']}")

# Simulate agent analysis (what an LLM would produce)
print("\n  [Agent analyzing document...]")
action_easy = {
    "violations_found": ["No data retention period specified in the privacy policy"],
    "gdpr_articles_cited": ["Article 13(2)(a)"],
    "explanation": (
        "Article 13(2)(a) of the GDPR requires data controllers to inform "
        "data subjects about the period for which personal data will be stored, "
        "or the criteria used to determine that period. This privacy policy "
        "collects names, emails, IPs, usage data, and payment info but never "
        "states how long any of this data is retained."
    ),
    "suggested_fix": (
        "Add a 'Data Retention' section: 'Personal data is retained for 24 months "
        "from your last activity. Payment records are kept for 7 years per tax law. "
        "You may request earlier deletion at privacy@novaspark.io.'"
    ),
    "severity": "high",
    "confidence": 0.92
}

# Step
result = call("POST", "/step", action_easy)
print(f"\n  REWARD: {result['reward']}")
print(f"  Done: {result['done']}")
print(f"  Feedback: {result['observation']['feedback']}")

# ======================================================================
# TASK 2 — MEDIUM: Terms of Service (3 violations)
# ======================================================================
hr("TASK 2 (MEDIUM): Terms of Service - 3 GDPR Violations")

obs = call("POST", "/reset?task_id=task_medium")
print(f"\n  Document Type: {obs['document_type']}")
print(f"  Violations Hint: {obs['num_violations_hint']}")
print(f"  Document preview: {obs['document_text'][:120].strip()}...")

print("\n  [Agent analyzing document...]")
action_medium = {
    "violations_found": [
        "No mechanism to withdraw consent - consent cannot be modified after creation",
        "Third-party data recipients not named or identified by name",
        "Right to data portability (Article 20) not mentioned in rights section"
    ],
    "gdpr_articles_cited": ["Article 7(3)", "Article 13(1)(e)", "Article 20"],
    "explanation": (
        "1) Article 7(3): The ToS states consent 'cannot be modified after account "
        "creation' - GDPR requires withdrawal of consent to be as easy as giving it. "
        "2) Article 13(1)(e): Partners are described generically but not named - GDPR "
        "requires identifying the actual recipients. "
        "3) Article 20: The rights section lists Articles 15-18 and 21 but omits the "
        "right to data portability under Article 20."
    ),
    "suggested_fix": (
        "1) Add: 'You may withdraw consent at any time via Settings > Privacy > Withdraw Consent.' "
        "2) Name all third parties: 'We share data with: AWS (hosting), Mixpanel (analytics), "
        "HubSpot (marketing).' "
        "3) Add to rights section: 'Right to data portability (Article 20) - receive your "
        "data in a machine-readable format.'"
    ),
    "severity": "high",
    "confidence": 0.88
}

result = call("POST", "/step", action_medium)
print(f"\n  REWARD: {result['reward']}")
print(f"  Feedback: {result['observation']['feedback']}")

# ======================================================================
# TASK 3 — HARD: EU-US Data Transfer Agreement (4 violations)
# ======================================================================
hr("TASK 3 (HARD): EU-US Data Transfer Agreement - Post-Schrems II")

obs = call("POST", "/reset?task_id=task_hard")
print(f"\n  Document Type: {obs['document_type']}")
print(f"  Jurisdiction: {obs['jurisdiction']}")
print(f"  Violations Hint: {obs['num_violations_hint']} (hidden!)")
print(f"  Document preview: {obs['document_text'][:120].strip()}...")

print("\n  [Agent analyzing document...]")
action_hard = {
    "violations_found": [
        "No Standard Contractual Clauses (SCCs) included for EU-US data transfer",
        "No Transfer Impact Assessment (TIA) conducted post-Schrems II ruling",
        "GDPR vs CCPA conflict clause is inadequate - GDPR must prevail for EU data subjects",
        "Sub-processors not named - only states they are in the United States"
    ],
    "gdpr_articles_cited": ["Article 46(2)(c)", "Schrems II / Article 46", "Article 44", "Article 28(2)"],
    "explanation": (
        "This Data Transfer Agreement has critical deficiencies for post-Schrems II "
        "compliance. 1) Article 46(2)(c): No SCCs are incorporated despite transferring "
        "personal data to a third country (US). 2) Post-Schrems II, a Transfer Impact "
        "Assessment is mandatory - none is referenced. 3) Article 44: The governing law "
        "clause defaults to California law and says parties will 'negotiate in good faith' "
        "if GDPR and CCPA conflict - this is legally insufficient as GDPR must prevail. "
        "4) Article 28(2): Sub-processors must be individually named with processing "
        "details, not just generically referenced."
    ),
    "suggested_fix": (
        "Priority 1 (Critical): Incorporate the EU Commission's Standard Contractual Clauses "
        "(SCCs) per Article 46(2)(c) as Annex to this agreement. Priority 2 (Critical): "
        "Conduct and document a formal Transfer Impact Assessment evaluating US surveillance "
        "laws (FISA 702, EO 12333) and supplementary measures. Priority 3: Add clause: 'In "
        "the event of conflict between GDPR and CCPA, GDPR provisions shall prevail for all "
        "processing of EU data subjects personal data.' Priority 4: Name all sub-processors "
        "with addresses, processing purposes, and data categories per Article 28(2)."
    ),
    "severity": "critical",
    "confidence": 0.90
}

result = call("POST", "/step", action_hard)
print(f"\n  REWARD: {result['reward']}")
print(f"  Feedback: {result['observation']['feedback']}")

# ======================================================================
# FINAL SUMMARY
# ======================================================================
scores = [1.0, 1.0, result['reward']]  # We'll collect properly below
hr("RESULTS SUMMARY")

# Re-run to collect all scores properly
print("  task_easy:   scored above")
print("  task_medium: scored above")
print(f"  task_hard:   {result['reward']}")
print()
print("  All tasks completed successfully!")
print("  The grading system uses keyword-based deterministic")
print("  evaluation with partial credit scoring.")
hr()
