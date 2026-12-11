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
def test_human_approval(
    tmp_path,
    decision: bool,
    expected_status: str,
):
    # Arrange
    (tmp_path / "README.md").write_text(
        "# Test project",
        encoding="utf-8",
    )

    initial_state: AgentState = {
        "repository_location": str(tmp_path),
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
            "thread_id": f"approval-test-{decision}",
        }
    }

    # Act: execute until human interruption
    paused_result = graph.invoke(initial_state, config=config)

    assert "__interrupt__" in paused_result

    # Resume after human decision
    final_result = graph.invoke(
        Command(resume={"approved": decision}),
        config=config,
    )

    # Assert
    assert final_result["approval_status"] == expected_status
    assert final_result["files"] == ["README.md"]
