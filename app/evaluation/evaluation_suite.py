# ==========================================
# FILE: app/evaluation/evaluation_suite.py
# ==========================================

from typing import Any, Dict

from app.config.settings import (
    CONFIDENCE_THRESHOLD
)


def evaluate_pipeline_output(
    state: Dict[str, Any]
) -> Dict[str, Any]:

    evaluation = state.get(
        "evaluation",
        {}
    )

    confidence = evaluation.get(
        "confidence",
        0.0
    )

    verified = evaluation.get(
        "verified",
        False
    )

    notes = evaluation.get(
        "issues",
        []
    )

    passed = (
        confidence >= CONFIDENCE_THRESHOLD
        and verified
    )

    return {
        "passed": passed,
        "confidence": confidence,
        "verified": verified,
        "notes": notes
    }