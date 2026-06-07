from langgraph.graph import (
    StateGraph,
    START,
    END
)

from app.config.settings import (
    MAX_GRAPH_RETRIES
)
from app.state import (
    PipelineState
)
from app.nodes.analysis_node import (
    analysis_node
)
from app.nodes.evaluator_node import (
    evaluator_node
)
from app.nodes.retry_node import (
    retry_node
)
from app.nodes.router_node import (
    router_node
)
from app.nodes.escalation_node import (
    escalation_node
)
from app.nodes.memory_retrieval_node import (
    memory_retrieval_node
)
from app.nodes.tool_router_node import (
    tool_router_node
)
from app.nodes.tool_execution_node import (
    tool_execution_node
)
from app.nodes.planner_agent import (
    planner_agent
)
from app.nodes.research_agent import (
    research_agent
)
from app.nodes.coder_agent import (
    coder_agent
)
from app.nodes.critic_agent import (
    critic_agent
)
from app.nodes.synthesizer_agent import (
    synthesizer_agent
)

# ==========================================
# CREATE GRAPH BUILDER
# ==========================================

builder = StateGraph(PipelineState)

# ==========================================
# REGISTER NODES
# ==========================================

builder.add_node("router_node", router_node)
builder.add_node("memory_retrieval_node", memory_retrieval_node)
builder.add_node("tool_router_node", tool_router_node)
builder.add_node("tool_execution_node", tool_execution_node)
builder.add_node("planner_agent", planner_agent)
builder.add_node("research_agent", research_agent)
builder.add_node("coder_agent", coder_agent)
builder.add_node("critic_agent", critic_agent)
builder.add_node("synthesizer_agent", synthesizer_agent)
builder.add_node("analysis_node", analysis_node)
builder.add_node("evaluator_node", evaluator_node)
builder.add_node("retry_node", retry_node)
builder.add_node("escalation_node", escalation_node)

# ==========================================
# MAIN FLOW
# ==========================================

builder.add_edge(START, "router_node")
builder.add_edge("router_node", "memory_retrieval_node")
builder.add_edge("memory_retrieval_node", "tool_router_node")
builder.add_edge("tool_router_node", "tool_execution_node")
builder.add_edge("tool_execution_node", "planner_agent")
builder.add_edge("planner_agent", "research_agent")
builder.add_edge("research_agent", "coder_agent")
builder.add_edge("coder_agent", "critic_agent")
builder.add_edge("critic_agent", "synthesizer_agent")
builder.add_edge("synthesizer_agent", "analysis_node")
builder.add_edge("analysis_node", "evaluator_node")

# ==========================================
# CONDITIONAL ROUTING LOGIC
# ==========================================

def decide_next_step(state: PipelineState) -> str:

    if state.get("is_verified", False):
        return "route_to_end"

    retry_count = state.get(
        "graph_retry_count",
        0
    )

    if retry_count >= MAX_GRAPH_RETRIES:
        return "route_to_end"

    return "route_to_retry"


builder.add_conditional_edges(
    "evaluator_node",
    decide_next_step,
    {
        "route_to_end": END,
        "route_to_retry": "retry_node"
    }
)

# ==========================================
# RETRY LOOP
# ==========================================

builder.add_edge("retry_node", "escalation_node")
builder.add_edge("escalation_node", "analysis_node")

# ==========================================
# COMPILE GRAPH
# ==========================================

graph = builder.compile()