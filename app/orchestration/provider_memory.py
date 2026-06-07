import json
import os
from typing import Any, Dict

MEMORY_FILE = "memory/provider_reliability.json"


def _load() -> Dict[str, Any]:

    os.makedirs("memory", exist_ok=True)

    if not os.path.exists(MEMORY_FILE):
        return {"models": {}, "providers": {}}

    with open(MEMORY_FILE, "r") as handle:
        try:
            return json.load(handle)
        except Exception:
            return {"models": {}, "providers": {}}


def _save(data: Dict[str, Any]) -> None:

    os.makedirs("memory", exist_ok=True)

    with open(MEMORY_FILE, "w") as handle:
        json.dump(data, handle, indent=2)


def _init_entry(data: Dict[str, Any], scope: str, name: str) -> Dict[str, Any]:

    if name not in data[scope]:
        data[scope][name] = {
            "success": 0,
            "failure": 0,
            "timeout": 0,
            "malformed_json": 0,
            "low_confidence": 0,
            "recovery_success": 0,
            "total_latency": 0.0,
            "total_confidence": 0.0,
            "confidence_samples": 0
        }
    return data[scope][name]


def _record_event(
    entry: Dict[str, Any],
    event_type: str,
    latency: float,
    confidence: float | None
) -> None:

    if event_type == "success":
        entry["success"] += 1
    elif event_type == "failure":
        entry["failure"] += 1
    elif event_type == "timeout":
        entry["timeout"] += 1
    elif event_type == "malformed_json":
        entry["malformed_json"] += 1
    elif event_type == "low_confidence":
        entry["low_confidence"] += 1
    elif event_type == "recovery_success":
        entry["recovery_success"] += 1

    if latency > 0:
        entry["total_latency"] += latency

    if confidence is not None:
        entry["total_confidence"] += confidence
        entry["confidence_samples"] += 1


def record_provider_event(
    model_name: str,
    provider_name: str,
    event_type: str,
    latency: float = 0.0,
    confidence: float | None = None
) -> None:

    data = _load()

    model_entry = _init_entry(data, "models", model_name)
    provider_entry = _init_entry(data, "providers", provider_name)

    _record_event(model_entry, event_type, latency, confidence)
    _record_event(provider_entry, event_type, latency, confidence)

    _save(data)


def _summarize(entry: Dict[str, Any]) -> Dict[str, float]:

    successes = entry["success"]
    failures = entry["failure"]
    timeouts = entry["timeout"]
    malformed = entry["malformed_json"]
    low_conf = entry["low_confidence"]
    total = successes + failures

    avg_latency = (
        entry["total_latency"] / total
        if total else 0.0
    )

    avg_confidence = (
        entry["total_confidence"] / entry["confidence_samples"]
        if entry["confidence_samples"] else 0.0
    )

    success_rate = (
        successes / total
        if total else 0.0
    )

    return {
        "success_rate": success_rate,
        "failure_rate": (
            failures / total
            if total else 0.0
        ),
        "timeout_rate": (
            timeouts / total
            if total else 0.0
        ),
        "malformed_rate": (
            malformed / total
            if total else 0.0
        ),
        "low_confidence_rate": (
            low_conf / total
            if total else 0.0
        ),
        "average_latency": avg_latency,
        "average_confidence": avg_confidence,
        "sample_size": float(total)
    }


def get_model_memory(model_name: str) -> Dict[str, float]:

    data = _load()
    entry = data.get("models", {}).get(model_name)
    if not entry:
        return {
            "success_rate": 0.0,
            "failure_rate": 0.0,
            "timeout_rate": 0.0,
            "malformed_rate": 0.0,
            "low_confidence_rate": 0.0,
            "average_latency": 0.0,
            "average_confidence": 0.0,
            "sample_size": 0.0
        }

    return _summarize(entry)


def get_provider_memory(provider_name: str) -> Dict[str, float]:

    data = _load()
    entry = data.get("providers", {}).get(provider_name)
    if not entry:
        return {
            "success_rate": 0.0,
            "failure_rate": 0.0,
            "timeout_rate": 0.0,
            "malformed_rate": 0.0,
            "low_confidence_rate": 0.0,
            "average_latency": 0.0,
            "average_confidence": 0.0,
            "sample_size": 0.0
        }

    return _summarize(entry)


def get_all_model_memory() -> Dict[str, Dict[str, float]]:

    data = _load()
    return {
        model: _summarize(entry)
        for model, entry in data.get("models", {}).items()
    }


def get_all_provider_memory() -> Dict[str, Dict[str, float]]:

    data = _load()
    return {
        provider: _summarize(entry)
        for provider, entry in data.get("providers", {}).items()
    }


def score_model(model_name: str) -> float:

    stats = get_model_memory(model_name)

    if stats["sample_size"] == 0.0:
        return 0.0

    return (
        (stats["success_rate"] * 1.4)
        - (stats["failure_rate"] * 1.2)
        - (stats["timeout_rate"] * 1.5)
        - (stats["malformed_rate"] * 1.0)
        - (stats["low_confidence_rate"] * 0.4)
        + (stats["average_confidence"] * 0.6)
        - (stats["average_latency"] * 0.05)
    )
