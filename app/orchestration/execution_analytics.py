import time
from typing import Any, Dict


def set_graph_start_if_missing(state: Dict[str, Any]) -> None:

    if "graph_start_time" not in state:
        state["graph_start_time"] = time.time()


def finalize_graph(state: Dict[str, Any]) -> None:

    start_time = state.get("graph_start_time")
    end_time = time.time()
    state["graph_end_time"] = end_time
    if start_time:
        state["graph_duration"] = round(
            end_time - start_time,
            3
        )


def record_node(state: Dict[str, Any], node_name: str) -> None:

    if "node_execution_order" not in state:
        state["node_execution_order"] = []

    state["node_execution_order"].append(node_name)


def record_provider_switch(
    state: Dict[str, Any],
    provider_name: str
) -> None:

    last_provider = state.get("last_provider")
    if last_provider and last_provider != provider_name:
        state["provider_switches"] = (
            state.get("provider_switches", 0) + 1
        )
    state["last_provider"] = provider_name


def record_retry(state: Dict[str, Any]) -> None:

    state["retry_depth"] = (
        state.get("retry_depth", 0) + 1
    )


def record_retry_saved(state: Dict[str, Any]) -> None:

    state["retry_savings"] = (
        state.get("retry_savings", 0) + 1
    )


def record_fallback(state: Dict[str, Any]) -> None:

    state["fallback_depth"] = (
        state.get("fallback_depth", 0) + 1
    )


def record_escalation(state: Dict[str, Any]) -> None:

    state["escalation_count"] = (
        state.get("escalation_count", 0) + 1
    )


def record_avoided_escalation(state: Dict[str, Any]) -> None:

    state["avoided_escalations"] = (
        state.get("avoided_escalations", 0) + 1
    )


def record_parse_success(state: Dict[str, Any]) -> None:

    state["parse_success_count"] = (
        state.get("parse_success_count", 0) + 1
    )


def record_parse_failure(state: Dict[str, Any]) -> None:

    state["parse_failure_count"] = (
        state.get("parse_failure_count", 0) + 1
    )


def record_provider_call(state: Dict[str, Any]) -> None:

    state["provider_calls"] = (
        state.get("provider_calls", 0) + 1
    )
