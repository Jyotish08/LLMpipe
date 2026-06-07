# ==========================================
# FILE: app/subgraphs/coding_subgraph.py
# ==========================================

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from app.state import PipelineState

from app.nodes.analysis_node import analysis_node

from app.nodes.evaluator_node import evaluator_node

builder = StateGraph(PipelineState)

builder.add_node(
    "analysis_node",
    analysis_node
)

builder.add_node(
    "evaluator_node",
    evaluator_node
)

builder.add_edge(
    START,
    "analysis_node"
)

builder.add_edge(
    "analysis_node",
    "evaluator_node"
)

builder.add_edge(
    "evaluator_node",
    END
)

coding_subgraph = builder.compile()