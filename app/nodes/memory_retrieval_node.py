# ==========================================
# FILE: app/nodes/memory_retrieval_node.py
# ==========================================

from app.memory.memory_store import (
    load_memory
)
from app.orchestration.execution_analytics import (
    record_node
)

def memory_retrieval_node(state):

    record_node(state, "memory_retrieval_node")

    memory = load_memory()

    current_task_type = (
        state.get("task_type")
    )

    relevant_memories = []

    # ==========================================
    # RETRIEVE SIMILAR TASKS
    # ==========================================

    for entry in memory:

        if (
            entry.get("task_type")
            == current_task_type
        ):

            relevant_memories.append(entry)

    state["retrieved_memories"] = (
        relevant_memories[-5:]
    )

    print(
        f"\n[MEMORY RETRIEVAL] "
        f"Retrieved "
        f"{len(state['retrieved_memories'])} "
        f"similar executions"
    )

    return state