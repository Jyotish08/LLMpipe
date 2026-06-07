# ==========================================
# FILE: app/nodes/research_agent.py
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

def research_agent(state):

    record_node(state, "research_agent")

    problem = state["problem_statement"]

    plan = state.get("plan", "")

    prompt = f"""
Research architectural concepts relevant
to this task.

Task:
{problem}

Plan:
{plan}
"""

    response = call_model(
        model_name=provider_manager.get_fast_model(),
        prompt=prompt
    )

    state["research"] = response

    log_success(
        "research_completed",
        {"length": len(response or "")}
    )

    return state