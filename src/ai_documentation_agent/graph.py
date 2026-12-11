from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from ai_documentation_agent.nodes import (
    handle_scan_error,
    mark_ready,
    prepare_scan,
    request_approval,
    route_after_scan,
)
from ai_documentation_agent.state import AgentState


def build_graph():
    builder = StateGraph(AgentState)

    builder.add_node("prepare_scan", prepare_scan)
    builder.add_node("mark_ready", mark_ready)
    builder.add_node("handle_scan_error", handle_scan_error)

    builder.add_edge(START, "prepare_scan")

    builder.add_conditional_edges(
        "prepare_scan",
        route_after_scan,
        {
            "success": "mark_ready",
            "error": "handle_scan_error",
        },
    )

    builder.add_node("request_approval", request_approval)

    builder.add_edge("mark_ready", "request_approval")
    builder.add_edge("request_approval", END)

    return builder.compile(checkpointer=InMemorySaver())
