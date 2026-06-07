import json
import os
from typing import Any, Dict

MEMORY_FILE = "memory/orchestration_memory.json"


def _load() -> Dict[str, Any]:

    os.makedirs("memory", exist_ok=True)

    if not os.path.exists(MEMORY_FILE):
        return {
            "runs": [],
            "successful_chains": [],
            "failed_models": {},
            "escalation_paths": [],
            "provider_issues": {}
        }

    with open(MEMORY_FILE, "r") as handle:
        try:
            return json.load(handle)
        except Exception:
            return {
                "runs": [],
                "successful_chains": [],
                "failed_models": {},
                "escalation_paths": [],
                "provider_issues": {}
            }


def _save(data: Dict[str, Any]) -> None:

    os.makedirs("memory", exist_ok=True)

    with open(MEMORY_FILE, "w") as handle:
        json.dump(data, handle, indent=2)


def record_run_summary(state: Dict[str, Any]) -> None:

    data = _load()

    run_entry = {
        "model_chain": state.get("selected_model_chain", []),
        "model_used": state.get("model_used", ""),
        "is_verified": state.get("is_verified", False),
        "errors": state.get("errors", []),
        "fallback_used": state.get("fallback_used", False),
        "retry_depth": state.get("retry_depth", 0),
        "escalation_count": state.get("escalation_count", 0)
    }

    data["runs"].append(run_entry)

    if run_entry["is_verified"]:
        data["successful_chains"].append(
            run_entry["model_chain"]
        )
    else:
        model_used = run_entry["model_used"]
        if model_used:
            data["failed_models"].setdefault(
                model_used, 0
            )
            data["failed_models"][model_used] += 1

    if run_entry["escalation_count"]:
        data["escalation_paths"].append({
            "chain": run_entry["model_chain"],
            "count": run_entry["escalation_count"]
        })

    trace = state.get("execution_trace", [])
    for entry in trace:
        if entry.get("error"):
            provider = entry.get("provider", "unknown")
            data["provider_issues"].setdefault(
                provider, 0
            )
            data["provider_issues"][provider] += 1

    _save(data)
