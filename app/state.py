from typing import (
    Annotated,
    Any,
    Dict,
    List,
    TypedDict
)

import operator


def overwrite(old, new):
    return new


class PipelineState(TypedDict, total=False):

    # ==========================================
    # CORE PAYLOADS
    # ==========================================

    problem_statement: Annotated[str, overwrite]
    analysis: Annotated[Dict[str, Any], overwrite]
    evaluation: Annotated[Dict[str, Any], overwrite]

    # ==========================================
    # ROUTING
    # ==========================================

    task_type: Annotated[str, overwrite]
    selected_model_chain: Annotated[List[str], overwrite]

    # ==========================================
    # MEMORY
    # ==========================================

    retrieved_memories: Annotated[List[Dict[str, Any]], overwrite]

    # ==========================================
    # FLAGS
    # ==========================================

    is_verified: Annotated[bool, overwrite]
    errors: Annotated[List[str], operator.add]

    # ==========================================
    # OBSERVABILITY
    # ==========================================

    model_used: Annotated[str, overwrite]
    retry_count: Annotated[int, overwrite]
    fallback_used: Annotated[bool, overwrite]
    latency: Annotated[float, overwrite]
    graph_retry_count: Annotated[int, overwrite]

    # ==========================================
    # TOOLING
    # ==========================================

    selected_tool: Annotated[str, overwrite]
    tool_result: Annotated[Dict[str, Any], overwrite]

    # ==========================================
    # MULTI-AGENT OUTPUTS
    # ==========================================

    plan: Annotated[str, overwrite]
    research: Annotated[str, overwrite]
    code_solution: Annotated[str, overwrite]
    critique: Annotated[str, overwrite]
    final_answer: Annotated[str, overwrite]

    # ==========================================
    # EXECUTION TRACE
    # ==========================================

    execution_trace: Annotated[List[Dict[str, Any]], overwrite]

    # ==========================================
    # EXECUTION ANALYTICS
    # ==========================================

    graph_start_time: Annotated[float, overwrite]
    graph_end_time: Annotated[float, overwrite]
    graph_duration: Annotated[float, overwrite]
    node_execution_order: Annotated[List[str], overwrite]
    provider_switches: Annotated[int, overwrite]
    fallback_depth: Annotated[int, overwrite]
    retry_depth: Annotated[int, overwrite]
    retry_savings: Annotated[int, overwrite]
    provider_calls: Annotated[int, overwrite]
    avoided_escalations: Annotated[int, overwrite]
    escalation_count: Annotated[int, overwrite]
    parse_failure_count: Annotated[int, overwrite]
    parse_success_count: Annotated[int, overwrite]
    last_provider: Annotated[str, overwrite]
    model_cost: Annotated[float, overwrite]


def create_initial_state(problem_statement: str) -> PipelineState:

    return {
        "problem_statement": problem_statement,
        "analysis": {},
        "evaluation": {},
        "task_type": "",
        "selected_model_chain": [],
        "retrieved_memories": [],
        "is_verified": False,
        "errors": [],
        "model_used": "",
        "retry_count": 0,
        "fallback_used": False,
        "latency": 0.0,
        "graph_retry_count": 0,
        "selected_tool": "",
        "tool_result": {},
        "plan": "",
        "research": "",
        "code_solution": "",
        "critique": "",
        "final_answer": "",
        "execution_trace": [],
        "graph_start_time": 0.0,
        "graph_end_time": 0.0,
        "graph_duration": 0.0,
        "node_execution_order": [],
        "provider_switches": 0,
        "fallback_depth": 0,
        "retry_depth": 0,
        "retry_savings": 0,
        "provider_calls": 0,
        "avoided_escalations": 0,
        "escalation_count": 0,
        "parse_failure_count": 0,
        "parse_success_count": 0,
        "last_provider": "",
        "model_cost": 0.0
    }