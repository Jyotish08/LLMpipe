# ==========================================
# FILE: app/nodes/synthesizer_agent.py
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

def synthesizer_agent(state):

    record_node(state, "synthesizer_agent")

    plan = state.get("plan", "")

    research = state.get(
        "research",
        ""
    )

    solution = state.get(
        "code_solution",
        ""
    )

    critique = state.get(
        "critique",
        ""
    )

    prompt = f"""
Synthesize the following into one
final coherent response.

PLAN:
{plan}

RESEARCH:
{research}

SOLUTION:
{solution}

CRITIQUE:
{critique}
"""

    response = call_model(
        model_name=provider_manager.get_strong_model(),
        prompt=prompt
    )

    state["final_answer"] = response

    log_success(
        "synthesizer_completed",
        {"length": len(response or "")}
    )

    return state