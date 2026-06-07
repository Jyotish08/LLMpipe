# ==========================================
# FILE: app/nodes/evaluator_node.py
# ==========================================

import json
import time
from typing import Any, Dict

from app.config.settings import (
    CONFIDENCE_THRESHOLD,
    MAX_RETRIES
)
from app.metrics.metrics_tracker import (
    track_confidence,
    track_failure,
    track_fallback_used,
    track_latency,
    track_parse_failure,
    track_parse_success,
    track_success,
    track_retry_savings,
    track_avoided_escalation
)
from app.models.openrouter_client import (
    call_model
)
from app.observability.structured_logger import (
    log_error,
    log_info,
    log_success
)
from app.orchestration.execution_analytics import (
    finalize_graph,
    record_fallback,
    record_node,
    record_parse_failure,
    record_parse_success,
    record_provider_switch,
    record_provider_call,
    record_retry,
    record_retry_saved,
    record_avoided_escalation
)
from app.orchestration.orchestration_memory import (
    record_run_summary
)
from app.orchestration.policy_engine import (
    rank_model_chain,
    should_skip_model
)
from app.orchestration.provider_memory import (
    record_provider_event
)
from app.providers.provider_manager import (
    provider_manager
)
from app.utils.json_utils import (
    clean_json_output
)

# ==========================================
# EVALUATOR NODE
# ==========================================

def _append_trace(
    state: Dict[str, Any],
    trace: Dict[str, Any]
) -> None:

    if "execution_trace" not in state:
        state["execution_trace"] = []

    state["execution_trace"].append(trace)

def evaluator_node(state):

    record_node(state, "evaluator_node")

    if state.get("evaluation") and (
        state.get("evaluation", {})
        .get("confidence", 0.0)
        >= CONFIDENCE_THRESHOLD
    ):
        log_info(
            "evaluation_reuse",
            {"message": "Reusing existing evaluation"}
        )
        track_avoided_escalation()
        record_avoided_escalation(state)
        finalize_graph(state)
        record_run_summary(state)
        return state

    analysis = state["analysis"]

    problem = state["problem_statement"]

    if "errors" not in state:
        state["errors"] = []

    prompt = f"""
Problem:
{problem}

Analysis:
{json.dumps(analysis, indent=2)}

Evaluate correctness.
"""

    system_prompt = """
You are a strict evaluator model.

Return ONLY valid JSON.

DO NOT:
- explain
- add markdown
- add comments

Required structure:

{
  "confidence": 0.0,
  "verified": true,
  "issues": [
    "string"
  ]
}
"""

    # ==========================================
    # MODEL LOOP
    # ==========================================

    model_chain = provider_manager.get_model_chain(
        "evaluator"
    )

    ranked_chain = rank_model_chain(
        model_chain,
        provider_manager
    )

    for model_name in ranked_chain:

        skip_decision = should_skip_model(
            model_name,
            provider_manager
        )
        if skip_decision["should_skip"]:
            track_retry_savings()
            record_retry_saved(state)
            log_info(
                "model_skipped",
                {
                    "stage": "evaluation",
                    "model": model_name,
                    "reasons": skip_decision["reasons"]
                }
            )
            continue

        log_info(
            "model_start",
            {
                "stage": "evaluation",
                "model": model_name
            }
        )

        print(f"\n[MODEL LOOP] Trying evaluator: {model_name}")

        # ==========================================
        # RETRY LOOP
        # ==========================================

        for attempt in range(1, MAX_RETRIES + 1):

            log_info(
                "retry_attempt",
                {
                    "stage": "evaluation",
                    "model": model_name,
                    "attempt": attempt
                }
            )

            record_retry(state)
            record_provider_call(state)

            print(
                f"[RETRY] Attempt {attempt}/{MAX_RETRIES}"
            )

            start_time = time.time()

            try:

                raw_response = call_model(
                    model_name=model_name,
                    prompt=prompt,
                    system_prompt=system_prompt
                )

                end_time = time.time()

                if not raw_response:
                    log_error(
                        "empty_response",
                        {
                            "stage": "evaluation",
                            "model": model_name
                        }
                    )
                    raise ValueError("Empty evaluator response")

                cleaned = clean_json_output(
                    raw_response
                )

                try:
                    parsed = json.loads(cleaned)
                except json.JSONDecodeError as exc:
                    log_error(
                        "malformed_json",
                        {
                            "stage": "evaluation",
                            "model": model_name,
                            "error": str(exc)
                        }
                    )
                    record_provider_event(
                        model_name,
                        provider_manager.get_provider_for_model(
                            model_name
                        ),
                        "malformed_json"
                    )
                    raise

                # ==========================================
                # STRICT VALIDATION
                # ==========================================

                required_keys = [
                    "confidence",
                    "verified",
                    "issues"
                ]

                for key in required_keys:

                    if key not in parsed:
                        raise KeyError(f"Missing key: {key}")

                if not isinstance(
                    parsed["confidence"],
                    (float, int)
                ):
                    raise TypeError(
                        "'confidence' must be numeric"
                    )

                if not isinstance(
                    parsed["verified"],
                    bool
                ):
                    raise TypeError(
                        "'verified' must be boolean"
                    )

                if not isinstance(
                    parsed["issues"],
                    list
                ):
                    raise TypeError(
                        "'issues' must be list"
                    )

                # ==========================================
                # CONFIDENCE THRESHOLD
                # ==========================================

                if parsed["confidence"] < CONFIDENCE_THRESHOLD:

                    print(
                        f"[LOW CONFIDENCE] "
                        f"{parsed['confidence']}"
                    )

                    state["errors"].append(
                        f"Low confidence: "
                        f"{parsed['confidence']}"
                    )

                    state["is_verified"] = False

                    record_provider_event(
                        model_name,
                        provider_manager.get_provider_for_model(
                            model_name
                        ),
                        "low_confidence",
                        confidence=float(parsed["confidence"])
                    )

                else:
                    state["is_verified"] = (
                        parsed["verified"]
                    )

                # ==========================================
                # SUCCESS
                # ==========================================

                state["evaluation"] = parsed

                state["model_used"] = model_name

                state["retry_count"] = attempt

                state["fallback_used"] = (
                    model_name != ranked_chain[0]
                )

                state["latency"] = round(
                    end_time - start_time,
                    3
                )

                state["model_cost"] = (
                    provider_manager.get_model_cost(
                        model_name
                    )
                )

                provider_manager.record_success(
                    model_name,
                    state["latency"],
                    confidence=float(parsed["confidence"])
                )

                record_provider_event(
                    model_name,
                    provider_manager.get_provider_for_model(
                        model_name
                    ),
                    "success",
                    latency=state["latency"],
                    confidence=float(parsed["confidence"])
                )

                if state["fallback_used"]:
                    track_fallback_used()
                    record_fallback(state)
                    log_info(
                        "fallback_activated",
                        {
                            "stage": "evaluation",
                            "model": model_name
                        }
                    )

                track_confidence(
                    float(parsed["confidence"])
                )

                track_latency(
                    float(state["latency"])
                )

                track_parse_success()
                record_parse_success(state)

                record_provider_switch(
                    state,
                    provider_manager.get_provider_for_model(
                        model_name
                    )
                )

                if state.get("is_verified"):
                    track_success()
                else:
                    track_failure()

                _append_trace(
                    state,
                    {
                        "stage": "evaluation",
                        "provider": (
                            provider_manager.get_provider_for_model(
                                model_name
                            )
                        ),
                        "model": model_name,
                        "latency": state["latency"],
                        "retries": attempt,
                        "fallback_used": state["fallback_used"],
                        "parse_success": True,
                        "confidence": parsed["confidence"]
                    }
                )

                log_success(
                    "evaluation_completed",
                    {
                        "model": model_name,
                        "attempt": attempt,
                        "confidence": parsed["confidence"]
                    }
                )

                finalize_graph(state)
                record_run_summary(state)

                return state

            except Exception as exc:

                error_latency = round(
                    time.time() - start_time,
                    3
                )

                provider_manager.record_failure(
                    model_name,
                    error_latency
                )

                record_provider_event(
                    model_name,
                    provider_manager.get_provider_for_model(
                        model_name
                    ),
                    "failure",
                    latency=error_latency
                )

                track_parse_failure()
                record_parse_failure(state)

                if "timeout" in str(exc).lower():
                    record_provider_event(
                        model_name,
                        provider_manager.get_provider_for_model(
                            model_name
                        ),
                        "timeout",
                        latency=error_latency
                    )

                _append_trace(
                    state,
                    {
                        "stage": "evaluation",
                        "provider": (
                            provider_manager.get_provider_for_model(
                                model_name
                            )
                        ),
                        "model": model_name,
                        "latency": error_latency,
                        "retries": attempt,
                        "fallback_used": (
                            model_name != ranked_chain[0]
                        ),
                        "parse_success": False,
                        "confidence": None,
                        "error": str(exc)
                    }
                )

                log_error(
                    "evaluation_failed",
                    {
                        "model": model_name,
                        "attempt": attempt,
                        "error": str(exc)
                    }
                )

                time.sleep(1)

        log_info(
            "evaluator_model_failed",
            {"model": model_name}
        )

    # ==========================================
    # TOTAL FAILURE
    # ==========================================

    state["errors"].append(
        "All evaluator models failed"
    )

    state["is_verified"] = False

    finalize_graph(state)
    record_run_summary(state)

    return state