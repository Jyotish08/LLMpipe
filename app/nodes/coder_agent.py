# ==========================================
# FILE: app/nodes/coder_agent.py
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

def coder_agent(state):

    record_node(state, "coder_agent")

    problem = state["problem_statement"]

    research = state.get(
        "research",
        ""
    )

    prompt = f"""
Generate a technical implementation
strategy.

Task:
{problem}

Research:
{research}
"""

    response = call_model(
        model_name=provider_manager.get_fast_model(),
        prompt=prompt
    )

    state["code_solution"] = response

    log_success(
        "coder_completed",
        {"length": len(response or "")}
    )

    return state