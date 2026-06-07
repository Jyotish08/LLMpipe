# ==========================================
# FILE: app/metrics/metrics_tracker.py
# ==========================================

from typing import Dict, List, Union, cast

MetricValue = Union[int, List[float]]

metrics: Dict[str, MetricValue] = {
    "successful_runs": 0,
    "failed_runs": 0,
    "confidence_scores": [],
    "latency_values": [],
    "fallback_used": 0,
    "parse_success": 0,
    "parse_failure": 0,
    "provider_calls": 0,
    "cache_hits": 0,
    "retry_savings": 0,
    "avoided_escalations": 0,
    "estimated_token_savings": 0
}


def track_success() -> None:

    current = cast(
        int,
        metrics["successful_runs"]
    )
    metrics["successful_runs"] = current + 1


def track_failure() -> None:

    current = cast(
        int,
        metrics["failed_runs"]
    )
    metrics["failed_runs"] = current + 1


def track_confidence(score: float) -> None:

    scores = cast(
        List[float],
        metrics["confidence_scores"]
    )
    scores.append(score)


def track_latency(latency: float) -> None:

    latencies = cast(
        List[float],
        metrics["latency_values"]
    )
    latencies.append(latency)


def track_fallback_used() -> None:

    current = cast(
        int,
        metrics["fallback_used"]
    )
    metrics["fallback_used"] = current + 1


def track_parse_success() -> None:

    current = cast(
        int,
        metrics["parse_success"]
    )
    metrics["parse_success"] = current + 1


def track_parse_failure() -> None:

    current = cast(
        int,
        metrics["parse_failure"]
    )
    metrics["parse_failure"] = current + 1


def track_provider_call() -> None:

    current = cast(
        int,
        metrics["provider_calls"]
    )
    metrics["provider_calls"] = current + 1


def track_cache_hit() -> None:

    current = cast(
        int,
        metrics["cache_hits"]
    )
    metrics["cache_hits"] = current + 1


def track_retry_savings(count: int = 1) -> None:

    current = cast(
        int,
        metrics["retry_savings"]
    )
    metrics["retry_savings"] = current + count


def track_avoided_escalation() -> None:

    current = cast(
        int,
        metrics["avoided_escalations"]
    )
    metrics["avoided_escalations"] = current + 1


def track_token_savings(tokens: int) -> None:

    current = cast(
        int,
        metrics["estimated_token_savings"]
    )
    metrics["estimated_token_savings"] = current + tokens


def _average(values: List[float]) -> float:

    if not values:
        return 0.0
    return sum(values) / len(values)


def get_metrics() -> Dict[str, object]:

    confidence_scores = cast(
        List[float],
        metrics.get("confidence_scores", [])
    )
    latency_values = cast(
        List[float],
        metrics.get("latency_values", [])
    )

    successful_runs = cast(int, metrics["successful_runs"])
    failed_runs = cast(int, metrics["failed_runs"])
    total_runs = successful_runs + failed_runs
    fallback_used = cast(int, metrics["fallback_used"])
    parse_success = cast(int, metrics["parse_success"])
    parse_failure = cast(int, metrics["parse_failure"])
    parse_total = parse_success + parse_failure
    provider_calls = cast(int, metrics["provider_calls"])
    cache_hits = cast(int, metrics["cache_hits"])
    retry_savings = cast(int, metrics["retry_savings"])
    avoided_escalations = cast(int, metrics["avoided_escalations"])
    estimated_token_savings = cast(
        int,
        metrics["estimated_token_savings"]
    )

    return {
        "successful_runs": successful_runs,
        "failed_runs": failed_runs,
        "average_confidence": _average(confidence_scores),
        "average_latency": _average(latency_values),
        "fallback_frequency": (
            fallback_used / total_runs
            if total_runs else 0.0
        ),
        "parse_success_rate": (
            parse_success / parse_total
            if parse_total else 0.0
        ),
        "provider_calls": provider_calls,
        "cache_hits": cache_hits,
        "retry_savings": retry_savings,
        "avoided_escalations": avoided_escalations,
        "estimated_token_savings": estimated_token_savings
    }