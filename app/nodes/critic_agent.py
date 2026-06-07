# ==========================================
# FILE: app/nodes/critic_agent.py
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

def critic_agent(state):

    record_node(state, "critic_agent")

    solution = state.get(
        "code_solution",
        ""
    )

    prompt = f"""
Critically analyze the following
solution.

Find:
- weaknesses
- scalability issues
- missing edge cases
- hallucinations

Solution:
{solution}
"""

    response = call_model(
        model_name=provider_manager.get_strong_model(),
        prompt=prompt
    )

    state["critique"] = response

    log_success(
        "critic_completed",
        {"length": len(response or "")}
    )

    return state