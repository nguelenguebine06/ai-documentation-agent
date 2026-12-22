from unittest.mock import Mock, patch

import pytest
import requests

from ai_documentation_agent.github_client import get_repository_workflows


@patch("ai_documentation_agent.github_client.requests.get")
def test_get_repository_workflows_not_configured(mock_get):
    mock_response = Mock()

    mock_response.json.return_value = {
        "total_count": 0,
        "workflows": [],
    }

    mock_get.return_value = mock_response

    result = get_repository_workflows(
        "nguelenguebine06",
        "ai-documentation-agent",
    )

    assert result["status"] == "NOT_CONFIGURED"
    assert result["total_count"] == 0
    assert result["workflows"] == []


@patch("ai_documentation_agent.github_client.requests.get")
def test_get_repository_workflows_configured(mock_get):
    mock_response = Mock()

    mock_response.json.return_value = {
        "total_count": 2,
        "workflows": [
            {"id": 1, "name": "Tests"},
            {"id": 2, "name": "Lint"},
        ],
    }

    mock_get.return_value = mock_response

    result = get_repository_workflows(
        "nguelenguebine06",
        "ai-documentation-agent",
    )

    assert result["status"] == "CONFIGURED"
    assert result["total_count"] == 2
    assert len(result["workflows"]) == 2


@patch("ai_documentation_agent.github_client.requests.get")
def test_get_repository_workflows_http_error(mock_get):
    mock_response = Mock()
    mock_response.status_code = 403

    mock_get.return_value = mock_response
    mock_get.return_value.raise_for_status.side_effect = requests.exceptions.HTTPError(
        "403 Forbidden"
    )

    with pytest.raises(requests.exceptions.HTTPError):
        get_repository_workflows(
            "nguelenguebine06",
            "ai-documentation-agent",
        )
