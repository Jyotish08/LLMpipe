from app.observability.structured_logger import (
    log_info
)
from app.orchestration.execution_analytics import (
    record_node,
    set_graph_start_if_missing
)
from app.orchestration.policy_engine import (
    rank_model_chain
)
from app.orchestration.provider_memory import (
    get_model_memory
)
from app.providers.provider_manager import (
    provider_manager
)


def router_node(state):

    set_graph_start_if_missing(state)
    record_node(state, "router_node")

    problem = (
        state["problem_statement"]
        .lower()
    )

    task_type = "general"

    # ==========================================
    # CLASSIFICATION
    # ==========================================

    coding_keywords = [
        "algorithm",
        "rate limiter",
        "database",
        "cache",
        "graph"
    ]

    math_keywords = [
        "probability",
        "integral",
        "equation"
    ]

    reasoning_keywords = [
        "architecture",
        "tradeoff",
        "optimization"
    ]

    if any(
        word in problem
        for word in coding_keywords
    ):

        task_type = "coding"

    elif any(
        word in problem
        for word in math_keywords
    ):

        task_type = "math"

    elif any(
        word in problem
        for word in reasoning_keywords
    ):

        task_type = "reasoning"

    state["task_type"] = task_type

    # ==========================================
    # DEFAULT MODEL CHAINS
    # ==========================================

    model_chain = provider_manager.get_model_chain(
        "default"
    )

    # ==========================================
    # MEMORY-AWARE ROUTING
    # ==========================================

    memories = (
        state.get(
            "retrieved_memories",
            []
        )
    )

    successful_models = {}

    for memory in memories:

        if memory.get("verified"):

            model = memory.get("model_used")

            confidence = (
                memory.get("confidence", 0)
            )

            if model not in successful_models:

                successful_models[model] = []

            successful_models[model].append(
                confidence
            )

    ranked_models = []

    for model, scores in (
        successful_models.items()
    ):

        avg_score = sum(scores) / len(scores)

        ranked_models.append(
            (model, avg_score)
        )

    ranked_models.sort(
        key=lambda x: x[1],
        reverse=True
    )

    if ranked_models:

        model_chain = [
            model
            for model, _
            in ranked_models
        ]

        log_info(
            "memory_routing",
            {
                "message": (
                    "Using historically successful models"
                )
            }
        )

    has_memory = any(
        get_model_memory(model)["sample_size"] > 0
        for model in model_chain
    )

    if provider_manager.has_reliability_data(
        model_chain
    ) or has_memory:
        model_chain = rank_model_chain(
            model_chain,
            provider_manager
        )

        log_info(
            "reliability_routing",
            {
                "message": (
                    "Ranking models by reliability"
                )
            }
        )

    state["selected_model_chain"] = model_chain

    log_info(
        "router_selection",
        {
            "task_type": task_type,
            "selected_chain": model_chain
        }
    )

    return state