import pytest

from ai_documentation_agent.graph import build_graph
from ai_documentation_agent.state import AgentState


@pytest.mark.parametrize(
    ("repository_location", "source_type", "expected_status"),
    [
        ("./my-project", "local", "ready_for_analysis"),
        ("", "local", "scan_failed"),
        ("./my-project", "invalid", "scan_failed"),
    ],
)
def test_graph_execution(
    repository_location: str,
    source_type: str,
    expected_status: str,
):
    initial_state: AgentState = {
        "repository_location": repository_location,
        "source_type": source_type,
        "files": [],
        "project_summary": None,
        "analysis_approved": None,
        "scan_status": "not_started",
        "error_message": None,
        "workflow_status": "not_started",
        "approval_status": "pending",
    }

    graph = build_graph()

    config = {
        "configurable": {
            "thread_id": f"graph-test-{repository_location}-{source_type}",
        }
    }

    result = graph.invoke(initial_state, config=config)

    assert result["workflow_status"] == expected_status
