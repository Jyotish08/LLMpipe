# ==========================================
# FILE: app/tools/calculator_tool.py
# ==========================================

def calculator_tool(expression):

    try:

        result = eval(expression)

        return {
            "success": True,
            "result": result
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }