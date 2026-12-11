from ai_documentation_agent.nodes import prepare_scan, scan_repository_node
from ai_documentation_agent.state import AgentState


def test_prepare_scan():

    state: AgentState = {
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

    result = prepare_scan(state)

    assert result == {
        "scan_status": "started",
        "error_message": None,
    }


def test_scan_repository_node_updates_state(tmp_path):
    # Arrange: create a temporary repository
    (tmp_path / "README.md").write_text(
        "# Test project",
        encoding="utf-8",
    )

    (tmp_path / "main.py").write_text(
        "print('Hello World')",
        encoding="utf-8",
    )

    state = {
        "repository_location": str(tmp_path),
    }

    # Act: execute the node
    result = scan_repository_node(state)

    # Assert: verify the returned state updates
    assert result["files"] == ["README.md", "main.py"]
    assert result["scan_status"] == "completed"
    assert result["error_message"] is None
