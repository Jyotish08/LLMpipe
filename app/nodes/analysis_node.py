# ==========================================
# FILE: app/nodes/analysis_node.py
# ==========================================

import json
import time
from typing import Any, Dict

from app.config.settings import (
    MAX_RETRIES
)
from app.metrics.metrics_tracker import (
    track_fallback_used,
    track_parse_failure,
    track_parse_success,
    track_retry_savings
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
    record_fallback,
    record_node,
    record_parse_failure,
    record_parse_success,
    record_provider_switch,
    record_provider_call,
    record_retry,
    record_retry_saved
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
# ANALYSIS NODE
# ==========================================

def _append_trace(
    state: Dict[str, Any],
    trace: Dict[str, Any]
) -> None:

    if "execution_trace" not in state:
        state["execution_trace"] = []

    state["execution_trace"].append(trace)

def analysis_node(state):

    record_node(state, "analysis_node")

    if state.get("analysis"):
        log_info(
            "analysis_reuse",
            {"message": "Reusing existing analysis"}
        )
        return state

    problem = state["problem_statement"]

    tool_result = (
    state.get("tool_result")
    )

# ==========================================
# TOOL CONTEXT INJECTION
# ==========================================

    if tool_result:

        problem += (
            "\n\nTool Result:\n"
            f"{tool_result}"
        )
    if "errors" not in state:
        state["errors"] = []

    system_prompt = """
You are a strict JSON API.

Return ONLY valid raw JSON.

DO NOT:
- explain
- add markdown
- add comments
- add text before JSON
- add text after JSON

The response MUST follow EXACTLY this structure:

{
  "algorithm": "string",
  "time_complexity": "string",
  "mistakes": [
    "string",
    "string"
  ]
}

IMPORTANT:
"mistakes" MUST be a JSON array of strings.
"""

    # ==========================================
    # MODEL LOOP
    # ==========================================

    model_chain = state.get(
        "selected_model_chain",
        provider_manager.get_model_chain(
            "analysis"
        )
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
                    "stage": "analysis",
                    "model": model_name,
                    "reasons": skip_decision["reasons"]
                }
            )
            continue

        log_info(
            "model_start",
            {
                "stage": "analysis",
                "model": model_name
            }
        )

        print(f"\n[MODEL LOOP] Trying: {model_name}")

        # ==========================================
        # RETRY LOOP
        # ==========================================

        for attempt in range(1, MAX_RETRIES + 1):

            log_info(
                "retry_attempt",
                {
                    "stage": "analysis",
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
                    prompt=problem,
                    system_prompt=system_prompt
                )

                end_time = time.time()

                if not raw_response:
                    log_error(
                        "empty_response",
                        {
                            "stage": "analysis",
                            "model": model_name
                        }
                    )
                    raise ValueError("Empty API response")

                cleaned = clean_json_output(
                    raw_response
                )

                try:
                    parsed = json.loads(cleaned)
                except json.JSONDecodeError as exc:
                    log_error(
                        "malformed_json",
                        {
                            "stage": "analysis",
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
                    "algorithm",
                    "time_complexity",
                    "mistakes"
                ]

                for key in required_keys:

                    if key not in parsed:
                        raise KeyError(f"Missing key: {key}")

                if not isinstance(parsed["algorithm"], str):
                    raise TypeError("'algorithm' must be string")

                if not parsed["algorithm"].strip():
                    raise ValueError("'algorithm' cannot be empty")

                if not isinstance(parsed["time_complexity"], str):
                    raise TypeError("'time_complexity' must be string")

                if not parsed["time_complexity"].strip():
                    raise ValueError("'time_complexity' cannot be empty")

                if not isinstance(parsed["mistakes"], list):
                    raise TypeError("'mistakes' must be list")

                if len(parsed["mistakes"]) == 0:
                    raise ValueError("'mistakes' cannot be empty")

                # ==========================================
                # SUCCESS
                # ==========================================

                state["analysis"] = parsed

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
                    state["latency"]
                )

                record_provider_event(
                    model_name,
                    provider_manager.get_provider_for_model(
                        model_name
                    ),
                    "success",
                    latency=state["latency"]
                )

                if state["fallback_used"]:
                    track_fallback_used()
                    record_fallback(state)
                    log_info(
                        "fallback_activated",
                        {
                            "stage": "analysis",
                            "model": model_name
                        }
                    )

                track_parse_success()
                record_parse_success(state)

                record_provider_switch(
                    state,
                    provider_manager.get_provider_for_model(
                        model_name
                    )
                )

                _append_trace(
                    state,
                    {
                        "stage": "analysis",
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
                        "confidence": None
                    }
                )

                log_success(
                    "analysis_completed",
                    {
                        "model": model_name,
                        "attempt": attempt,
                        "latency": state["latency"]
                    }
                )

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
                        "stage": "analysis",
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
                    "analysis_failed",
                    {
                        "model": model_name,
                        "attempt": attempt,
                        "error": str(exc)
                    }
                )

                time.sleep(1)

        log_info(
            "analysis_model_failed",
            {"model": model_name}
        )

    # ==========================================
    # TOTAL FAILURE
    # ==========================================

    state["errors"].append(
        "All analysis models failed"
    )

    return state