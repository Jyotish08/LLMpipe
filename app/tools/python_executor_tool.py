# ==========================================
# FILE: app/tools/python_executor_tool.py
# ==========================================

import io
import contextlib

def python_executor_tool(code):

    output_buffer = io.StringIO()

    try:

        with contextlib.redirect_stdout(
            output_buffer
        ):

            exec(code)

        output = output_buffer.getvalue()

        return {
            "success": True,
            "output": output
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }