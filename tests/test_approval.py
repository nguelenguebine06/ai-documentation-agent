import pytest
from langgraph.types import Command

from ai_documentation_agent.graph import build_graph
from ai_documentation_agent.state import AgentState


@pytest.mark.parametrize(
    ("decision", "expected_status"),
    [
        (True, "approved"),
        (False, "rejected"),
    ],
)
def test_human_approval(decision: bool, expected_status: str):
    initial_state: AgentState = {
        "repository_location": "./my-project",
        "source_type": "local",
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
            "thread_id": "approval-test-001",
        }
    }

    paused_result = graph.invoke(initial_state, config=config)

    assert "__interrupt__" in paused_result

    final_result = graph.invoke(
        Command(resume={"approved": decision}),
        config=config,
    )

    assert final_result["approval_status"] == expected_status
