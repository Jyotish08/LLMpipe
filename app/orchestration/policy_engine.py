from typing import Any, Dict, List

from app.config.settings import (
    CONFIDENCE_THRESHOLD,
    ESCALATION_PARSE_FAILURES,
    ESCALATION_RETRY_DEPTH,
    RELIABILITY_MIN_SUCCESS_RATE,
    MODEL_COST_WEIGHT,
    MODEL_SKIP_SUCCESS_RATE,
    RELIABILITY_SKIP_SCORE
)
from app.orchestration.provider_memory import (
    get_model_memory,
    get_provider_memory,
    score_model
)
from app.providers.provider_manager import (
    ProviderManager
)


def rank_model_chain(
    models: List[str],
    provider_manager: ProviderManager
) -> List[str]:

    scored = []

    for model in models:
        reliability_score = provider_manager.reliability.score(
            model
        )
        memory_score = score_model(model)
        cost_penalty = (
            provider_manager.get_model_cost(model)
            * MODEL_COST_WEIGHT
        )
        scored.append(
            (
                model,
                reliability_score + memory_score - cost_penalty
            )
        )

    scored_sorted = sorted(
        scored,
        key=lambda item: item[1],
        reverse=True
    )

    return [model for model, _ in scored_sorted]


def should_skip_model(
    model: str,
    provider_manager: ProviderManager
) -> Dict[str, Any]:

    reasons = []

    memory = get_model_memory(model)
    if memory["sample_size"] and (
        memory["success_rate"] < MODEL_SKIP_SUCCESS_RATE
    ):
        reasons.append("low_success_rate")

    reliability_score = provider_manager.reliability.score(
        model
    )
    if provider_manager.has_reliability_data([model]) and (
        reliability_score < RELIABILITY_SKIP_SCORE
    ):
        reasons.append("low_reliability_score")

    return {
        "should_skip": bool(reasons),
        "reasons": reasons
    }


def decide_escalation(
    state: Dict[str, Any],
    provider_manager: ProviderManager
) -> Dict[str, Any]:

    reasons = []

    confidence = (
        state.get("evaluation", {})
        .get("confidence", 0.0)
    )

    if confidence and confidence < CONFIDENCE_THRESHOLD:
        reasons.append("low_confidence")

    if state.get("parse_failure_count", 0) >= ESCALATION_PARSE_FAILURES:
        reasons.append("parse_failures")

    if state.get("retry_depth", 0) >= ESCALATION_RETRY_DEPTH:
        reasons.append("retry_depth")

    last_model = state.get("model_used", "")
    if last_model:
        provider_name = provider_manager.get_provider_for_model(
            last_model
        )
        provider_stats = provider_manager.get_provider_health(
            provider_name
        )
        provider_memory = get_provider_memory(
            provider_name
        )
        if provider_stats["sample_size"] and (
            provider_stats["success_rate"]
            < RELIABILITY_MIN_SUCCESS_RATE
        ):
            reasons.append("provider_reliability")

        if provider_memory["sample_size"] and (
            provider_memory["success_rate"]
            < RELIABILITY_MIN_SUCCESS_RATE
        ):
            reasons.append("provider_memory_reliability")

    return {
        "should_escalate": bool(reasons),
        "reasons": reasons
    }
