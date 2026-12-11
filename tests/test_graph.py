import pytest

from ai_documentation_agent.graph import build_graph
from ai_documentation_agent.state import AgentState


@pytest.mark.parametrize(
    ("source_type", "expected_status"),
    [
        ("local", "ready_for_analysis"),
        ("invalid", "scan_failed"),
    ],
)
def test_graph_execution(
    tmp_path,
    source_type: str,
    expected_status: str,
):
    # Arrange
    (tmp_path / "README.md").write_text(
        "# Test project",
        encoding="utf-8",
    )
    (tmp_path / "main.py").write_text(
        "print('Hello World')",
        encoding="utf-8",
    )

    initial_state: AgentState = {
        "repository_location": str(tmp_path),
        "source_type": source_type,
        "files": [],
        "project_summary": None,
        "analysis_approved": None,
        "scan_status": "not_started",
        "error_message": None,
        "workflow_status": "not_started",
        "approval_status": "pending",
    }

    # Act
    graph = build_graph()

    config = {
        "configurable": {
            "thread_id": f"graph-test-{source_type}",
        }
    }

    result = graph.invoke(initial_state, config=config)

    # Assert
    assert result["workflow_status"] == expected_status

    if expected_status == "ready_for_analysis":
        assert result["files"] == ["README.md", "main.py"]
        assert result["scan_status"] == "completed"


def test_graph_execution_with_empty_repository_location():
    initial_state: AgentState = {
        "repository_location": "",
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
            "thread_id": "graph-test-empty-location",
        }
    }

    result = graph.invoke(initial_state, config=config)

    assert result["workflow_status"] == "scan_failed"
