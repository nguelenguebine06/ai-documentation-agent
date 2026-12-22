from ai_documentation_agent.nodes import (
    analyze_workflows_node,
    associate_workflows_node,
    discover_github_workflows_node,
    prepare_scan,
    scan_repository_node,
)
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


def test_analyze_workflows_node(tmp_path):
    workflow_directory = tmp_path / ".github" / "workflows"
    workflow_directory.mkdir(parents=True)

    workflow_file = workflow_directory / "ci.yml"
    workflow_file.write_text(
        """
name: Python CI

on:
  push:
  workflow_dispatch:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: Run tests
        run: pytest
""",
        encoding="utf-8",
    )

    state = {
        "repository_location": str(tmp_path),
        "files": [".github/workflows/ci.yml"],
    }

    result = analyze_workflows_node(state)

    assert len(result["workflow_metadata"]) == 1
    assert result["workflow_metadata"][0]["name"] == "Python CI"
    assert result["workflow_metadata"][0]["triggers"] == [
        "push",
        "workflow_dispatch",
    ]
    assert result["workflow_metadata"][0]["jobs"][0]["commands"] == ["pytest"]
    assert result["workflow_metadata"][0]["path"] == (".github/workflows/ci.yml")


def test_discover_github_workflows_node(monkeypatch):
    def mock_get_repository_workflows(owner, repo):
        assert owner == "openai"
        assert repo == "gym"

        return {
            "status": "CONFIGURED",
            "total_count": 1,
            "workflows": [
                {
                    "id": 123,
                    "name": "Python CI",
                    "path": ".github/workflows/ci.yml",
                }
            ],
        }

    monkeypatch.setattr(
        "ai_documentation_agent.nodes.get_repository_workflows",
        mock_get_repository_workflows,
    )

    state = {
        "repository_location": "https://github.com/openai/gym",
    }

    result = discover_github_workflows_node(state)

    assert result["workflow_status"] == "CONFIGURED"
    assert len(result["github_workflows"]) == 1
    assert result["github_workflows"][0]["id"] == 123


def test_discover_github_workflows_node_without_workflows(monkeypatch):
    def mock_get_repository_workflows(owner, repo):
        return {
            "status": "NOT_CONFIGURED",
            "total_count": 0,
            "workflows": [],
        }

    monkeypatch.setattr(
        "ai_documentation_agent.nodes.get_repository_workflows",
        mock_get_repository_workflows,
    )

    state = {
        "repository_location": "https://github.com/openai/gym",
    }

    result = discover_github_workflows_node(state)

    assert result["workflow_status"] == "NOT_CONFIGURED"
    assert result["github_workflows"] == []


def test_associate_workflows_node():
    state = {
        "github_workflows": [
            {
                "id": 123,
                "name": "Python CI",
                "path": ".github/workflows/ci.yml",
            }
        ],
        "workflow_metadata": [
            {
                "path": ".github/workflows/ci.yml",
                "triggers": ["push"],
                "jobs": [{"id": "test"}],
            }
        ],
    }

    result = associate_workflows_node(state)

    assert len(result["associated_workflows"]) == 1
    assert result["associated_workflows"][0]["id"] == 123
    assert result["associated_workflows"][0]["metadata_available"] is True
    assert result["associated_workflows"][0]["triggers"] == ["push"]
