from pprint import pprint

from app.evaluation.evaluation_suite import (
    evaluate_pipeline_output
)
from app.graph.pipeline_graph import (
    graph
)
from app.memory.memory_store import (
    save_execution
)
from app.metrics.metrics_tracker import (
    get_metrics
)
from app.observability.structured_logger import (
    log_info
)
from app.state import (
    PipelineState,
    create_initial_state
)


def main() -> None:

    initial_state: PipelineState = create_initial_state(
        "Design a scalable distributed rate limiter."
    )

    final_state = graph.invoke(
        initial_state
    )

    save_execution(final_state)

    evaluation = evaluate_pipeline_output(
        final_state
    )

    log_info(
        "pipeline_completed",
        {
            "evaluation": evaluation,
            "metrics": get_metrics()
        }
    )

    print(
        "\n================ "
        "FINAL STATE "
        "================\n"
    )

    pprint(final_state)

    print(
        "\n================"
        "================"
        "================\n"
    )


if __name__ == "__main__":
    main()