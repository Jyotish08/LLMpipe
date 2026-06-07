# ==========================================
# FILE: app/benchmarks/benchmark_runner.py
# ==========================================

from app.graph.pipeline_graph import (
    graph
)
from app.state import (
    create_initial_state
)
from app.evaluation.evaluation_suite import (
    evaluate_pipeline_output
)
from app.orchestration.provider_memory import (
    get_all_model_memory,
    get_all_provider_memory
)
from app.providers.provider_manager import (
    provider_manager
)
from app.config.settings import (
    DEFAULT_MODEL_COST
)

benchmark_tasks = [
    "Design a distributed cache.",
    "Solve a probability problem.",
    "Design a scalable API gateway."
]


def run_benchmarks() -> None:

    successes = 0
    latencies = []
    confidences = []
    fallback_count = 0
    retry_depths = []
    costs = []
    success_costs = []
    success_latencies = []
    retry_savings = []

    for task in benchmark_tasks:

        state = create_initial_state(task)

        result = graph.invoke(state)

        evaluation = evaluate_pipeline_output(
            result
        )

        if evaluation.get("passed"):
            successes += 1
            success_costs.append(
                float(result.get("model_cost", 0.0))
            )
            success_latencies.append(
                float(result.get("latency", 0.0))
            )

        latency = result.get("latency", 0.0)
        latencies.append(float(latency))

        costs.append(
            float(result.get("model_cost", 0.0))
        )

        confidence = evaluation.get("confidence", 0.0)
        confidences.append(float(confidence))

        if result.get("fallback_used"):
            fallback_count += 1

        retry_depths.append(
            int(result.get("retry_depth", 0))
        )

        retry_savings.append(
            int(result.get("retry_savings", 0))
        )

        print("\n===================")
        print(task)
        print("===================")

        print(
            {
                "task": task,
                "model_chain": result.get(
                    "selected_model_chain",
                    []
                ),
                "confidence": evaluation.get(
                    "confidence",
                    0.0
                ),
                "latency": result.get(
                    "latency",
                    0.0
                ),
                "passed": evaluation.get(
                    "passed",
                    False
                ),
                "error_count": len(
                    result.get("errors", [])
                )
            }
        )

    total = len(benchmark_tasks)
    avg_latency = (
        sum(latencies) / len(latencies)
        if latencies else 0.0
    )
    avg_confidence = (
        sum(confidences) / len(confidences)
        if confidences else 0.0
    )
    fallback_frequency = (
        fallback_count / total
        if total else 0.0
    )

    retry_frequency = (
        sum(retry_depths) / total
        if total else 0.0
    )

    retry_reduction = (
        sum(retry_savings) / total
        if total else 0.0
    )

    cheapest_success_cost = (
        min(success_costs)
        if success_costs else 0.0
    )
    fastest_success_latency = (
        min(success_latencies)
        if success_latencies else 0.0
    )

    provider_stats = get_all_provider_memory()
    model_stats = get_all_model_memory()

    best_provider = None
    if provider_stats:
        best_provider = max(
            provider_stats.items(),
            key=lambda item: item[1]["success_rate"]
        )[0]

    most_reliable_model = None
    if model_stats:
        most_reliable_model = max(
            model_stats.items(),
            key=lambda item: item[1]["success_rate"]
        )[0]

    fastest_model = None
    if model_stats:
        fastest_model = min(
            model_stats.items(),
            key=lambda item: item[1]["average_latency"]
        )[0]

    low_cost_models = [
        model for model in model_stats.keys()
        if provider_manager.get_model_cost(model)
        <= DEFAULT_MODEL_COST
    ]
    most_reliable_low_cost = None
    if low_cost_models:
        most_reliable_low_cost = max(
            low_cost_models,
            key=lambda model: model_stats[model]["success_rate"]
        )

    print("\n===================")
    print("Benchmark Summary")
    print("===================")
    print(
        {
            "success_rate": (
                successes / total
                if total else 0.0
            ),
            "average_latency": avg_latency,
            "average_confidence": avg_confidence,
            "fallback_frequency": fallback_frequency,
            "retry_frequency": retry_frequency,
            "retry_reduction_effectiveness": retry_reduction,
            "cheapest_success_cost": cheapest_success_cost,
            "fastest_success_latency": fastest_success_latency,
            "best_provider": best_provider,
            "most_reliable_model": most_reliable_model,
            "fastest_model": fastest_model,
            "most_reliable_low_cost_model": most_reliable_low_cost,
            "average_confidence_per_provider": {
                provider: stats["average_confidence"]
                for provider, stats in provider_stats.items()
            }
        }
    )