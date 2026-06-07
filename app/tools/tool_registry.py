# ==========================================
# FILE: app/tools/tool_registry.py
# ==========================================

from app.tools.calculator_tool import (
    calculator_tool
)

from app.tools.python_executor_tool import (
    python_executor_tool
)

TOOLS = {

    "calculator": {
        "function": calculator_tool,
        "description": (
            "Performs deterministic "
            "mathematical calculations."
        )
    },

    "python_executor": {
        "function": python_executor_tool,
        "description": (
            "Executes Python code "
            "and returns output."
        )
    }
}