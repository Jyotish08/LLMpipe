from app.config.settings import (
    TOOL_FAILURE_THRESHOLD
)
from app.observability.structured_logger import (
    log_info
)
from app.orchestration.execution_analytics import (
    record_node
)
from app.tools.tool_reliability import (
    rank_tools,
    should_avoid
)


def tool_router_node(state):

    record_node(state, "tool_router_node")

    problem = (
        state["problem_statement"]
        .lower()
    )

    selected_tool = None

    # ==========================================
    # SIMPLE TOOL DETECTION
    # ==========================================

    math_keywords = [
        "calculate",
        "solve",
        "equation",
        "probability",
        "integral"
    ]

    code_keywords = [
        "execute",
        "run code",
        "python code",
        "debug"
    ]

    # ==========================================
    # TOOL ROUTING
    # ==========================================

    if any(
        word in problem
        for word in math_keywords
    ):

        selected_tool = "calculator"

    elif any(
        word in problem
        for word in code_keywords
    ):

        selected_tool = "python_executor"

    if selected_tool and should_avoid(
        selected_tool,
        threshold=TOOL_FAILURE_THRESHOLD
    ):

        ranked_tools = rank_tools(
            ["calculator", "python_executor"]
        )
        selected_tool = (
            ranked_tools[0]
            if ranked_tools else None
        )

        log_info(
            "tool_reroute",
            {"selected_tool": selected_tool}
        )

    state["selected_tool"] = (
        selected_tool
    )

    log_info(
        "tool_router",
        {"selected_tool": selected_tool}
    )

    return state