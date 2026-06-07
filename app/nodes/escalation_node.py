from app.observability.structured_logger import (
    log_info
)
from app.metrics.metrics_tracker import (
    track_avoided_escalation
)
from app.orchestration.execution_analytics import (
    record_avoided_escalation,
    record_escalation,
    record_node
)
from app.orchestration.policy_engine import (
    decide_escalation,
    rank_model_chain
)
from app.providers.provider_manager import (
    provider_manager
)


def escalation_node(state):

    record_node(state, "escalation_node")

    confidence = (
        state.get("evaluation", {})
        .get("confidence", 0)
    )

    # ==========================================
    # SELF-IMPROVEMENT ESCALATION
    # ==========================================

    decision = decide_escalation(
        state,
        provider_manager
    )

    if decision["should_escalate"]:

        log_info(
            "escalation_triggered",
            {
                "confidence": confidence,
                "reasons": decision["reasons"]
            }
        )

        record_escalation(state)

        escalated_chain = provider_manager.get_model_chain(
            "evaluator"
        )

        state["selected_model_chain"] = rank_model_chain(
            escalated_chain,
            provider_manager
        )

    else:
        track_avoided_escalation()
        record_avoided_escalation(state)

    return state