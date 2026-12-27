"""Record what happened to the model call for one question (plan.md section 12)."""

import os
from collections.abc import Mapping
from typing import Literal

from backend.schemas import Generation, Mode

Outcome = Literal[
    "ok",
    "abstained",
    "skipped_no_source",
    "not_requested",
    "skipped_no_key",
    "error",
    "invalid_output",
    "skipped_budget",
]

# outcome: generated_by, llm_invoked, fallback_reason
STATES = {
    "ok": ("claude", True, None),
    "abstained": ("none", True, None),
    "skipped_no_source": ("none", False, None),
    "not_requested": ("none", False, None),
    "skipped_no_key": ("rules", False, None),
    "error": ("rules", True, "LLM_ERROR"),
    "invalid_output": ("rules", True, "VALIDATION_FAILED"),
    "skipped_budget": ("rules", False, "BUDGET_EXHAUSTED"),
}


def configured_mode(environ: Mapping[str, str] = os.environ) -> Mode:
    """The mode depends on the key alone. A failed call never changes it."""
    return "LIVE" if environ.get("ANTHROPIC_API_KEY", "").strip() else "EVIDENCE_ONLY"


def record(outcome: Outcome, model: str | None = None) -> Generation:
    generated_by, invoked, reason = STATES[outcome]
    if invoked != bool(model):
        raise ValueError("Name the model exactly when it was called")
    return Generation(
        generated_by=generated_by,
        llm_invoked=invoked,
        llm_outcome=outcome,
        fallback_reason=reason,
        model=model,
    )
