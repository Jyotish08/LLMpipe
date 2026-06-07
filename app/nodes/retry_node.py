from app.observability.structured_logger import (
    log_info
)
from app.orchestration.execution_analytics import (
    record_node,
    record_retry
)


def retry_node(state):

    record_node(state, "retry_node")
    record_retry(state)

    print("\n[RETRY NODE ACTIVATED]")

    # ==========================================
    # INITIALIZE RETRY COUNTER
    # ==========================================

    if "graph_retry_count" not in state:
        state["graph_retry_count"] = 0

    # ==========================================
    # INCREMENT RETRY COUNT
    # ==========================================

    current_retry = state.get(
        "graph_retry_count",
        0
    )

    state["graph_retry_count"] = (
        current_retry + 1
    )
    log_info(
        "graph_retry",
        {
            "count": state["graph_retry_count"]
        }
    )

    # ==========================================
    # CLEAR OLD ERRORS
    # ==========================================

    state["errors"] = state["errors"][-3:]

    # ==========================================
    # RESET VERIFICATION FLAG
    # ==========================================

    state["is_verified"] = False

    return state