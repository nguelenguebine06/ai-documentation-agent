from ai_documentation_agent.nodes import prepare_scan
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
