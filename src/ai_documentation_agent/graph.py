from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from ai_documentation_agent.nodes import (
    analyze_workflows_node,
    associate_workflows_node,
    discover_github_workflows_node,
    handle_scan_error,
    mark_ready,
    prepare_scan,
    request_approval,
    route_after_prepare,
    scan_repository_node,
)
from ai_documentation_agent.state import AgentState


def build_graph():
    builder = StateGraph(AgentState)

    builder.add_node("prepare_scan", prepare_scan)
    builder.add_node("scan_repository", scan_repository_node)
    builder.add_node("analyze_workflows", analyze_workflows_node)
    builder.add_node("mark_ready", mark_ready)
    builder.add_node("handle_scan_error", handle_scan_error)
    builder.add_node("request_approval", request_approval)
    builder.add_node(
        "discover_github_workflows",
        discover_github_workflows_node,
    )
    builder.add_node(
        "associate_workflows",
        associate_workflows_node,
    )

    builder.add_edge(START, "prepare_scan")

    builder.add_conditional_edges(
        "prepare_scan",
        route_after_prepare,
        {
            "local": "scan_repository",
            "github": "discover_github_workflows",
            "error": "handle_scan_error",
        },
    )

    builder.add_edge("scan_repository", "analyze_workflows")
    builder.add_edge("analyze_workflows", "mark_ready")
    builder.add_edge(
        "discover_github_workflows",
        "associate_workflows",
    )
    builder.add_edge("associate_workflows", "mark_ready")
    builder.add_edge("mark_ready", "request_approval")
    builder.add_edge("request_approval", END)

    return builder.compile(checkpointer=InMemorySaver())
