# ==========================================
# FILE: app/nodes/planner_agent.py
# ==========================================

from app.models.openrouter_client import (
    call_model
)
from app.observability.structured_logger import (
    log_success
)
from app.orchestration.execution_analytics import (
    record_node
)
from app.providers.provider_manager import (
    provider_manager
)

def planner_agent(state):

    record_node(state, "planner_agent")

    problem = state["problem_statement"]

    prompt = f"""
Decompose the following task into
high-level execution steps.

Task:
{problem}
"""

    response = call_model(
        model_name=provider_manager.get_fast_model(),
        prompt=prompt
    )

    state["plan"] = response

    log_success(
        "planner_completed",
        {"length": len(response or "")}
    )

    return state