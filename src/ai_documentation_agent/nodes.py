from pathlib import Path

from langgraph.types import interrupt

from ai_documentation_agent.github_client import (
    get_repository_workflows,
    parse_github_url,
)
from ai_documentation_agent.repository import scan_repository
from ai_documentation_agent.state import AgentState
from ai_documentation_agent.workflow_analyzer import (
    associate_workflows,
    extract_workflow_metadata,
    parse_workflow_yaml,
)


def prepare_scan(state: AgentState) -> dict[str, str | None]:
    if not state["repository_location"].strip():
        return {
            "scan_status": "error",
            "error_message": "Repository location cannot be empty.",
        }

    if state["source_type"] not in {"local", "github"}:
        return {
            "scan_status": "error",
            "error_message": "Unsupported repository source.",
        }

    return {
        "scan_status": "started",
        "error_message": None,
    }


def route_after_prepare(state: AgentState) -> str:
    if state["scan_status"] != "started":
        return "error"

    if state["source_type"] == "local":
        return "local"

    if state["source_type"] == "github":
        return "github"

    return "error"


def mark_ready(state: AgentState) -> dict[str, str]:
    return {"workflow_status": "ready_for_analysis"}


def handle_scan_error(state: AgentState) -> dict[str, str]:
    return {"workflow_status": "scan_failed"}


def request_approval(state: AgentState) -> dict[str, str]:
    decision = interrupt(
        {
            "action": "github_workflow_execution",
            "repository": state["repository_location"],
            "question": "Do you approve this action?",
        }
    )

    if not isinstance(decision, dict) or not isinstance(decision.get("approved"), bool):
        raise ValueError("A valid human approval decision is required.")

    approval_status = "approved" if decision["approved"] else "rejected"

    return {"approval_status": approval_status}


def scan_repository_node(state: AgentState) -> dict:
    """Scan the local repository and update the shared state."""

    files = scan_repository(state["repository_location"])

    return {
        "files": files,
        "scan_status": "completed",
        "error_message": None,
    }


def analyze_workflows_node(state: AgentState) -> dict:
    repository_path = Path(state["repository_location"])
    files = state.get("files", [])

    workflow_metadata = []

    for file_path in files:
        path = Path(file_path)

        if (
            len(path.parts) == 3
            and path.parts[0] == ".github"
            and path.parts[1] == "workflows"
            and path.suffix.lower() in {".yml", ".yaml"}
        ):
            workflow_file = repository_path / path

            content = workflow_file.read_text(encoding="utf-8")

            workflow = parse_workflow_yaml(content)

            metadata = extract_workflow_metadata(workflow)
            metadata["path"] = path.as_posix()

            workflow_metadata.append(metadata)
    return {"workflow_metadata": workflow_metadata}


def discover_github_workflows_node(state: AgentState) -> dict:
    repository_url = state["repository_location"]

    owner, repo = parse_github_url(repository_url)

    result = get_repository_workflows(owner, repo)

    return {
        "github_workflows": result["workflows"],
        "workflow_status": result["status"],
    }


def associate_workflows_node(state: AgentState) -> dict:
    github_workflows = state.get("github_workflows", [])
    workflow_metadata = state.get("workflow_metadata", [])

    associated_workflows = associate_workflows(
        github_workflows,
        workflow_metadata,
    )

    return {"associated_workflows": associated_workflows}
