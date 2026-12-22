from typing import TypedDict


class AgentState(TypedDict):
    repository_location: str
    source_type: str
    files: list[str]
    project_summary: str | None
    analysis_approved: bool | None
    scan_status: str
    workflow_status: str
    error_message: str | None
    approval_status: str
    workflow_metadata: list[dict]
    github_workflows: list[dict]
    selected_workflows: list[dict]
    associated_workflows: list[dict]
