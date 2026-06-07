# ==========================================
# FILE: app/nodes/tool_execution_node.py
# ==========================================

from app.tools.tool_registry import (
    TOOLS
)
from app.observability.structured_logger import (
    log_error,
    log_info
)
from app.orchestration.execution_analytics import (
    record_node
)
from app.tools.tool_reliability import (
    record_failure,
    record_success
)

def tool_execution_node(state):

    record_node(state, "tool_execution_node")

    selected_tool = (
        state.get("selected_tool")
    )

    # ==========================================
    # NO TOOL REQUIRED
    # ==========================================

    if not selected_tool:

        log_info(
            "tool_execution",
            {"message": "No tool required"}
        )

        return state

    log_info(
        "tool_execution",
        {"tool": selected_tool}
    )

    tool_function = (
        TOOLS[selected_tool]["function"]
    )

    # ==========================================
    # SIMPLE INPUT EXTRACTION
    # ==========================================

    tool_input = (
        state["problem_statement"]
    )

    # ==========================================
    # EXECUTE TOOL
    # ==========================================

    tool_result = tool_function(
        tool_input
    )

    state["tool_result"] = tool_result

    if tool_result.get("success"):
        record_success(selected_tool)
    else:
        record_failure(selected_tool)
        log_error(
            "tool_failed",
            {"tool": selected_tool}
        )

    return state