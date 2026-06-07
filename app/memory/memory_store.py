# ==========================================
# FILE: app/memory/memory_store.py
# ==========================================

import json
import os

MEMORY_FILE = "memory/execution_memory.json"

# ==========================================
# INITIALIZE MEMORY FILE
# ==========================================

def initialize_memory():

    os.makedirs("memory", exist_ok=True)

    if not os.path.exists(MEMORY_FILE):

        with open(MEMORY_FILE, "w") as f:

            json.dump([], f)

# ==========================================
# LOAD MEMORY
# ==========================================

def load_memory():

    initialize_memory()

    with open(MEMORY_FILE, "r") as f:

        try:
            return json.load(f)

        except:
            return []

# ==========================================
# SAVE EXECUTION ENTRY
# ==========================================

def save_execution(state):

    memory = load_memory()

    execution_entry = {

        "problem_statement": (
            state.get("problem_statement")
        ),

        "task_type": (
            state.get("task_type")
        ),

        "model_used": (
            state.get("model_used")
        ),

        "confidence": (
            state.get("evaluation", {})
            .get("confidence")
        ),

        "verified": (
            state.get("is_verified")
        ),

        "latency": (
            state.get("latency")
        ),

        "fallback_used": (
            state.get("fallback_used")
        ),

        "errors": (
            state.get("errors")
        )
    }

    memory.append(execution_entry)

    with open(MEMORY_FILE, "w") as f:

        json.dump(
            memory,
            f,
            indent=2
        )

    print("\n[MEMORY STORE] Execution saved")