# GDPR Compliance Auditor — OpenEnv Environment

> **An AI environment where agents learn to audit legal documents for GDPR compliance.**
>
> Built for the Meta × PyTorch × Scaler Hackathon — Round 1

---

## 🧠 What It Does

This OpenEnv-compatible environment simulates a **real-world GDPR compliance auditing workflow**. An AI agent receives a legal document (privacy policy, terms of service, or data transfer agreement) and must:

1. **Identify** all GDPR violations in the document
2. **Cite** the exact GDPR article(s) violated
3. **Explain** why each finding is a violation under EU data protection law
4. **Suggest** concrete, actionable fixes to achieve compliance

The environment grades the agent's analysis using deterministic, keyword-based graders that support **partial scoring** — rewarding correct identification, proper legal citations, explanation quality, and fix specificity.

---

## 🔄 System Loop

```
┌─────────────┐     POST /reset      ┌──────────────────┐
│  AI Agent   │ ──────────────────▶   │  Environment     │
│ (inference) │                       │  (FastAPI)       │
│             │ ◀──────────────────   │                  │
│             │   Observation         │  ┌────────────┐  │
│             │   (legal document)    │  │ tasks.py   │  │
│             │                       │  └────────────┘  │
│  LLM call   │                       │                  │
│  ↓          │     POST /step        │  ┌────────────┐  │
│  analysis   │ ──────────────────▶   │  │ graders.py │  │
│             │   Action              │  └────────────┘  │
│             │   (violations,        │                  │
│             │    articles, fix)     │  Score: 0.0-1.0  │
│             │ ◀──────────────────   │                  │
└─────────────┘   StepResult          └──────────────────┘
```

---

## 📋 Action Space

The agent submits a `ComplianceAction` JSON object:

```json
{
    "violations_found": ["No data retention period specified"],
    "gdpr_articles_cited": ["Article 13(2)(a)"],
    "explanation": "Article 13(2)(a) requires controllers to inform data subjects about the period for which personal data will be stored, or the criteria used to determine that period. This privacy policy lists data collection categories but never states how long data is retained.",
    "suggested_fix": "Add a 'Data Retention' section specifying: 'Personal data is retained for 24 months from last activity. Payment data is retained for 7 years as required by tax regulations. You may request earlier deletion by contacting privacy@novaspark.io.'",
    "severity": "high",
    "confidence": 0.9
}
```

| Field | Type | Description |
|-------|------|-------------|
| `violations_found` | `list[str]` | List of GDPR violations identified |
| `gdpr_articles_cited` | `list[str]` | Corresponding GDPR article numbers |
| `explanation` | `str` | Detailed reasoning (min 10 chars) |
| `suggested_fix` | `str` | Concrete remediation steps (min 10 chars) |
| `severity` | `enum` | `low` \| `medium` \| `high` \| `critical` |
| `confidence` | `float` | Agent's confidence score (0.0–1.0) |

---

## 👁️ Observation Space

After `/reset`, the environment returns a `ComplianceObservation`:

```json
{
    "document_type": "Privacy Policy",
    "document_text": "PRIVACY POLICY -- NovaSpark Technologies Ltd...",
    "task_description": "You are a GDPR compliance auditor...",
    "num_violations_hint": 1,
    "jurisdiction": "EU",
    "feedback": null
}
```

| Field | Type | Description |
|-------|------|-------------|
| `document_type` | `str` | Type of legal document |
| `document_text` | `str` | Full document text to analyze |
| `task_description` | `str` | Instructions for the agent |
| `num_violations_hint` | `int?` | Hint (null for hard task) |
| `jurisdiction` | `str` | Legal jurisdiction |
| `feedback` | `str?` | Grader feedback (after step) |

---

## 📝 Tasks

| Task | Difficulty | Document | Violations | Key Articles |
|------|-----------|----------|------------|-------------|
| `task_easy` | Easy | Privacy Policy | 1 | Article 13(2)(a) |
| `task_medium` | Medium | Terms of Service | 3 | Article 7(3), 13(1)(e), 20 |
| `task_hard` | Hard | Data Transfer Agreement | 4 | Article 46, 44, 28(2) |

### Scoring Breakdown

**Easy Task** (1 violation):
- Violation identified: 0.30
- Correct article cited: 0.25
- Explanation quality: 0.20
- Concrete fix: 0.25

**Medium Task** (3 violations):
- Each violation found: 0.30 × 3
- Bonus for all 3: 0.10

**Hard Task** (4 violations):
- Critical issues (SCCs/Schrems II): 0.40
- Secondary violations: 0.30
- Violation count: 0.20
- Remediation plan: 0.10

---

## 🚀 Setup & Run

### Prerequisites

- Python 3.11+
- Docker (for containerized deployment)
- OpenAI API key or compatible LLM endpoint

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Start the environment server
uvicorn server.app:app --host 0.0.0.0 --port 8000

# Test health check
curl http://localhost:8000/health
# → {"status": "ok", "environment": "gdpr-compliance-env"}

# Test reset
curl -X POST "http://localhost:8000/reset?task_id=task_easy"

# Test step (example)
curl -X POST http://localhost:8000/step \
  -H "Content-Type: application/json" \
  -d '{
    "violations_found": ["No data retention period specified"],
    "gdpr_articles_cited": ["Article 13(2)(a)"],
    "explanation": "The privacy policy does not specify how long personal data is stored, violating GDPR Article 13(2)(a) which requires transparency about retention periods.",
    "suggested_fix": "Add a data retention section specifying retention periods for each data category (e.g., 24 months for usage data, 7 years for payment records).",
    "severity": "high",
    "confidence": 0.9
  }'
```

### Run Inference

```bash
export API_BASE_URL=https://api.openai.com/v1
export MODEL_NAME=gpt-4o-mini
export HF_TOKEN=your_openai_api_key
export ENV_URL=http://localhost:8000
python inference.py
```

### Docker

```bash
# Build
docker build -t gdpr-compliance-env .

# Run
docker run -p 8000:8000 gdpr-compliance-env
```

### Deploy to Hugging Face Spaces

```bash
huggingface-cli login
openenv push
```

Set environment secrets on HF Spaces:
- `API_BASE_URL`
- `MODEL_NAME`
- `HF_TOKEN`
- `ENV_URL`

---

## 📁 Project Structure

```
gdpr-compliance-env/
├── openenv.yaml        # OpenEnv configuration
├── Dockerfile          # Container definition
├── README.md           # This file
├── requirements.txt    # Python dependencies
├── inference.py        # Baseline agent script
└── server/
    ├── __init__.py
    ├── app.py          # FastAPI server
    ├── environment.py  # Core reset/step/state logic
    ├── models.py       # Pydantic v2 data models
    ├── graders.py      # Deterministic scoring functions
    └── tasks.py        # Legal documents + ground truth
```

---

## 🏆 Hackathon Compliance

| Requirement | Status |
|------------|--------|
| Real-world task | ✅ Legal compliance auditing |
| Full OpenEnv spec | ✅ Pydantic models, /reset, /step, /state, openenv.yaml |
| Minimum 3 tasks | ✅ Easy → Medium → Hard progression |
| Meaningful reward | ✅ Partial scoring with 4 evaluation dimensions |
| Baseline inference | ✅ Reproducible, sequential, <20 min runtime |
| Docker deployment | ✅ Builds and runs without modification |
| README documentation | ✅ Action/observation spaces, tasks, setup |

---

## 📄 License

Built for the Meta × PyTorch × Scaler Hackathon — Round 1.
