"""
Baseline inference script for GDPR Compliance Auditor.

Runs all 3 tasks sequentially:
1. Calls /reset to get the legal document
2. Sends document to LLM via OpenAI client
3. Parses structured JSON response
4. Calls /step with the analysis
5. Prints [START], [STEP], [END] JSON logs

Required environment variables:
- API_BASE_URL: OpenAI-compatible API base URL
- MODEL_NAME:   Model identifier
- HF_TOKEN:     API key / Hugging Face token
- ENV_URL:      Environment server URL (default: http://localhost:8000)
"""

import os
import json
import time
import requests
from openai import OpenAI


# ---------------------------------------------------------------------------
# Configuration from environment variables
# ---------------------------------------------------------------------------
API_BASE_URL = os.environ["API_BASE_URL"]
MODEL_NAME = os.environ["MODEL_NAME"]
HF_TOKEN = os.environ["HF_TOKEN"]
ENV_URL = os.environ.get("ENV_URL", "http://localhost:8000")

client = OpenAI(base_url=API_BASE_URL, api_key=HF_TOKEN)

TASK_IDS = ["task_easy", "task_medium", "task_hard"]

# ---------------------------------------------------------------------------
# System prompt for structured JSON output
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """You are a senior GDPR compliance auditor with deep expertise in EU data protection law.
Analyze the provided legal document for GDPR violations.

Respond ONLY in valid JSON with this exact structure:
{
    "violations_found": ["violation 1", "violation 2"],
    "gdpr_articles_cited": ["Article X(Y)", "Article Z"],
    "explanation": "Detailed explanation of why these are violations under GDPR...",
    "suggested_fix": "Specific, concrete fixes needed to achieve compliance...",
    "severity": "high",
    "confidence": 0.85
}

Rules:
- Be thorough and identify ALL violations
- Cite specific GDPR article numbers (e.g., Article 13(2)(a), Article 7(3))
- Provide detailed explanations with legal reasoning
- Suggest concrete, actionable fixes
- severity must be one of: low, medium, high, critical
- confidence must be a float between 0.0 and 1.0
"""


# ---------------------------------------------------------------------------
# Helper: call environment endpoints
# ---------------------------------------------------------------------------
def call_env(endpoint: str, method: str = "GET", data: dict = None) -> dict:
    """Make an HTTP request to the environment server."""
    url = f"{ENV_URL}{endpoint}"
    if method == "POST":
        resp = requests.post(url, json=data, timeout=60)
    else:
        resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    return resp.json()


# ---------------------------------------------------------------------------
# Run a single task
# ---------------------------------------------------------------------------
def run_task(task_id: str, episode_num: int) -> dict:
    """Execute one full episode: reset → LLM → step."""
    # Step 1: Reset environment with specific task
    obs = call_env(f"/reset?task_id={task_id}", method="POST")
    state = call_env("/state")

    # Log [START]
    print(json.dumps({
        "type": "[START]",
        "episode": episode_num,
        "task_id": task_id,
        "episode_id": state.get("episode_id"),
    }))

    # Step 2: Send document to LLM
    user_msg = (
        f"Document Type: {obs['document_type']}\n"
        f"Jurisdiction: {obs.get('jurisdiction', 'EU')}\n\n"
        f"{obs['task_description']}\n\n"
        f"--- DOCUMENT START ---\n"
        f"{obs['document_text']}\n"
        f"--- DOCUMENT END ---"
    )

    t0 = time.time()
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        response_format={"type": "json_object"},
        temperature=0.0,
    )
    latency = round(time.time() - t0, 2)

    # Parse the LLM response
    raw_content = response.choices[0].message.content
    parsed = json.loads(raw_content)

    # Log [STEP]
    print(json.dumps({
        "type": "[STEP]",
        "episode": episode_num,
        "task_id": task_id,
        "step": 1,
        "latency_seconds": latency,
    }))

    # Step 3: Submit analysis to environment
    result = call_env("/step", method="POST", data=parsed)
    reward = result.get("reward", 0.0)

    # Log [END]
    print(json.dumps({
        "type": "[END]",
        "episode": episode_num,
        "task_id": task_id,
        "reward": reward,
        "done": result.get("done", True),
    }))

    return {"task_id": task_id, "reward": reward}


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------
def main():
    """Run all tasks sequentially and compute average score."""
    print("=" * 60)
    print("GDPR Compliance Auditor — Inference Run")
    print("=" * 60)

    # Health check
    health = call_env("/health")
    assert health.get("status") == "ok", "Health check failed!"
    print(f"Health check: {health}")

    # Run all tasks
    results = []
    for i, tid in enumerate(TASK_IDS):
        print(f"\n--- Task {i + 1}/{len(TASK_IDS)}: {tid} ---")
        result = run_task(tid, i + 1)
        results.append(result)
        print(f"Score: {result['reward']:.4f}")

    # Summary
    avg = sum(r["reward"] for r in results) / len(results)
    print("\n" + "=" * 60)
    print("RESULTS SUMMARY")
    print("=" * 60)
    for r in results:
        print(f"  {r['task_id']}: {r['reward']:.4f}")
    print(f"\nAverage Score: {avg:.4f}")
    print("=" * 60)


if __name__ == "__main__":
    main()
