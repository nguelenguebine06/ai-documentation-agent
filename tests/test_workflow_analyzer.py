import pytest
import yaml

from ai_documentation_agent.workflow_analyzer import (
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
