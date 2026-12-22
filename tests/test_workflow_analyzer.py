import pytest
import yaml

from ai_documentation_agent.workflow_analyzer import (
    associate_workflows,
    extract_workflow_metadata,
    parse_workflow_yaml,
)


def test_parse_workflow_yaml_preserves_on_key():
    content = """
on:
  push:
  pull_request:
  workflow_dispatch:
"""

    result = parse_workflow_yaml(content)

    assert "on" in result
    assert "push" in result["on"]
    assert "pull_request" in result["on"]
    assert "workflow_dispatch" in result["on"]


def test_parse_workflow_yaml_preserves_data_types():
    content = """
name: Python Tests
enabled: true
disabled: false
retries: 3
"""

    result = parse_workflow_yaml(content)

    assert result["name"] == "Python Tests"
    assert result["enabled"] is True
    assert result["disabled"] is False
    assert result["retries"] == 3


def test_parse_workflow_yaml_rejects_invalid_yaml():
    content = """
name: Python Tests
jobs:
  test:
    runs-on: ubuntu-latest
      steps:
"""

    with pytest.raises(yaml.YAMLError):
        parse_workflow_yaml(content)


def test_parse_workflow_yaml_rejects_empty_content():
    with pytest.raises(ValueError):
        parse_workflow_yaml("")


def test_extract_workflow_metadata():
    content = """
name: Python Tests

on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:

jobs:
  test:
    runs-on: ubuntu-latest
"""

    workflow = parse_workflow_yaml(content)
    result = extract_workflow_metadata(workflow)

    assert result["name"] == "Python Tests"
    assert result["triggers"] == [
        "push",
        "pull_request",
        "workflow_dispatch",
    ]


def test_extract_workflow_metadata_without_name():
    workflow = {"on": {"push": None}}

    result = extract_workflow_metadata(workflow)

    assert result["name"] == "Unnamed workflow"
    assert result["triggers"] == ["push"]


def test_extract_workflow_metadata_without_triggers():
    workflow = {"name": "Python Tests"}

    result = extract_workflow_metadata(workflow)

    assert result["name"] == "Python Tests"
    assert result["triggers"] == []


def test_extract_workflow_jobs():
    workflow = {
        "name": "Python Tests",
        "jobs": {
            "test": {
                "runs-on": "ubuntu-latest",
                "steps": [
                    {
                        "name": "Install dependencies",
                        "run": "pip install -r requirements.txt",
                    },
                    {"name": "Run tests", "run": "pytest"},
                ],
            }
        },
    }

    result = extract_workflow_metadata(workflow)

    assert result["jobs"] == [
        {
            "id": "test",
            "runner": "ubuntu-latest",
            "steps_count": 2,
            "self_hosted": False,
            "commands": [
                "pip install -r requirements.txt",
                "pytest",
            ],
            "actions": [],
            "permissions": {},
            "permissions_source": "workflow",
            "effective_permissions": {},
        }
    ]


def test_extract_workflow_jobs_identifies_self_hosted_runner():
    workflow = {
        "jobs": {
            "test": {
                "runs-on": "self-hosted",
                "steps": [],
            }
        }
    }

    result = extract_workflow_metadata(workflow)

    assert result["jobs"][0]["self_hosted"] is True


def test_extract_workflow_jobs_identifies_self_hosted_runner_list():
    workflow = {
        "jobs": {
            "test": {
                "runs-on": ["self-hosted", "linux", "x64"],
                "steps": [],
            }
        }
    }

    result = extract_workflow_metadata(workflow)

    assert result["jobs"][0]["self_hosted"] is True


def test_extract_workflow_steps():
    workflow = {
        "jobs": {
            "test": {
                "runs-on": "ubuntu-latest",
                "steps": [
                    {
                        "name": "Install dependencies",
                        "run": "pip install -r requirements.txt",
                    },
                    {
                        "name": "Checkout repository",
                        "uses": "actions/checkout@v4",
                    },
                    {
                        "name": "Run tests",
                        "run": "pytest",
                    },
                ],
            }
        }
    }

    result = extract_workflow_metadata(workflow)

    assert result["jobs"][0]["commands"] == [
        "pip install -r requirements.txt",
        "pytest",
    ]

    assert result["jobs"][0]["actions"] == [
        "actions/checkout@v4",
    ]


def test_extract_workflow_permissions():
    workflow = {
        "name": "Python CI",
        "permissions": {
            "contents": "read",
            "actions": "write",
        },
    }

    result = extract_workflow_metadata(workflow)

    assert result["permissions"] == {
        "contents": "read",
        "actions": "write",
    }


def test_extract_job_permissions():
    workflow = {
        "permissions": {
            "contents": "read",
            "actions": "read",
        },
        "jobs": {
            "publish": {
                "runs-on": "ubuntu-latest",
                "permissions": {
                    "contents": "write",
                    "packages": "write",
                },
                "steps": [],
            }
        }
    }

    result = extract_workflow_metadata(workflow)

    assert result["jobs"][0]["permissions"] == {
        "contents": "write",
        "packages": "write",
    }
    assert result["jobs"][0]["permissions_source"] == "job"

    assert result["jobs"][0]["effective_permissions"] == {
        "contents": "write",
        "packages": "write",
    }

def test_associate_workflows():
    github_workflows = [
        {
            "id": 123,
            "name": "Python CI",
            "path": ".github/workflows/ci.yml",
            "state": "active",
        }
    ]

    workflow_metadata = [
        {
            "path": ".github/workflows/ci.yml",
            "triggers": ["push", "workflow_dispatch"],
            "jobs": [{"id": "test", "runner": "ubuntu-latest"}],
        }
    ]

    result = associate_workflows(
        github_workflows,
        workflow_metadata,
    )

    assert len(result) == 1
    assert result[0]["id"] == 123
    assert result[0]["name"] == "Python CI"
    assert result[0]["triggers"] == ["push", "workflow_dispatch"]
    assert result[0]["jobs"][0]["runner"] == "ubuntu-latest"


def test_associate_workflows_without_metadata():
    github_workflows = [
        {
            "id": 456,
            "name": "Deployment",
            "path": ".github/workflows/deploy.yml",
            "state": "active",
        }
    ]

    result = associate_workflows(github_workflows, [])

    assert len(result) == 1
    assert result[0]["id"] == 456
    assert result[0]["metadata_available"] is False
    assert result[0]["triggers"] == []
    assert result[0]["jobs"] == []


def test_associate_workflows_with_partial_metadata():
    github_workflows = [
        {
            "id": 123,
            "name": "Python CI",
            "path": ".github/workflows/ci.yml",
        },
        {
            "id": 456,
            "name": "Deployment",
            "path": ".github/workflows/deploy.yml",
        },
    ]

    workflow_metadata = [
        {
            "path": ".github/workflows/ci.yml",
            "triggers": ["push"],
            "jobs": [{"id": "test"}],
        }
    ]

    result = associate_workflows(
        github_workflows,
        workflow_metadata,
    )

    assert len(result) == 2
    assert result[0]["metadata_available"] is True
    assert result[1]["metadata_available"] is False

def test_extract_job_inherits_workflow_permissions():
    workflow = {
        "permissions": {
            "contents": "read",
            "actions": "read",
        },
        "jobs": {
            "test": {
                "runs-on": "ubuntu-latest",
                "steps": [],
            }
        },
    }

    result = extract_workflow_metadata(workflow)

    job = result["jobs"][0]

    assert job["permissions_source"] == "workflow"
    assert job["effective_permissions"] == {
        "contents": "read",
        "actions": "read",
    }