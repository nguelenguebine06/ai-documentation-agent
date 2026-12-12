from ai_documentation_agent.analyzer import (
    analyze_dependencies,
    analyze_languages,
    analyze_requirements,
    analyze_technologies,
    analyze_tools,
    detect_project_dependencies,
)


def test_analyze_languages_counts_files():
    files = ["main.py", "utils.py", "app.js"]

    result = analyze_languages(files)

    assert result == {
        "languages": {"Python": 2, "JavaScript": 1},
        "primary_language": "Python",
    }


def test_analyze_languages_ignores_unknown_extensions():
    files = ["main.py", "README.md", "data.csv"]

    result = analyze_languages(files)

    assert result == {
        "languages": {
            "Python": 1,
        },
        "primary_language": "Python",
    }


def test_analyze_languages_with_empty_list():
    files = []

    result = analyze_languages(files)

    assert result == {"languages": {}, "primary_language": None}


def test_analyze_python_primary_extensions():
    files = ["main.py", "test.py", "README.md", "data.csv", "run.js"]

    result = analyze_languages(files)

    assert result == {
        "languages": {"Python": 2, "JavaScript": 1},
        "primary_language": "Python",
    }


def test_analyze_dependencies(tmp_path):
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        """
[project]
dependencies = ["langgraph>=1.3.2"]

[dependency-groups]
dev = ["pytest>=9.2.0", "ruff>=0.17.7"]
""",
        encoding="utf-8",
    )

    result = analyze_dependencies(tmp_path)

    assert result == {
        "production": ["langgraph>=1.3.2"],
        "development": ["pytest>=9.2.0", "ruff>=0.17.7"],
    }


def test_analyze_dependencies_without_dev_group(tmp_path):
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        """
[project]
dependencies = ["langgraph>=1.3.2"]
""",
        encoding="utf-8",
    )

    result = analyze_dependencies(tmp_path)

    assert result == {
        "production": ["langgraph>=1.3.2"],
        "development": [],
    }


def test_analyze_dependencies_without_dependencies(tmp_path):
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        """
[project]
name = "test-project"
version = "0.1.0"
""",
        encoding="utf-8",
    )

    result = analyze_dependencies(tmp_path)

    assert result == {
        "production": [],
        "development": [],
    }


def test_analyze_requirements(tmp_path):
    requirements = tmp_path / "requirements.txt"
    requirements.write_text(
        """
# Main dependencies

langgraph>=1.3.2
pytest
ruff==0.17.7
""",
        encoding="utf-8",
    )

    result = analyze_requirements(tmp_path)

    assert result == [
        "langgraph>=1.3.2",
        "pytest",
        "ruff==0.17.7",
    ]


def test_analyze_requirements_empty_file(tmp_path):
    requirements = tmp_path / "requirements.txt"
    requirements.write_text("", encoding="utf-8")

    result = analyze_requirements(tmp_path)

    assert result == []


def test_analyze_requirements_only_comments(tmp_path):
    requirements = tmp_path / "requirements.txt"
    requirements.write_text(
        "# Main dependencies\n\n# Development tools\n",
        encoding="utf-8",
    )

    result = analyze_requirements(tmp_path)

    assert result == []


def test_detect_dependencies_prioritizes_pyproject(tmp_path):
    requirements = tmp_path / "requirements.txt"
    requirements.write_text(
        """
# Main dependencies

langgraph>=1.3.2
pytest
ruff==0.17.7
""",
        encoding="utf-8",
    )

    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        """
[project]
dependencies = ["langgraph>=1.3.2"]
""",
        encoding="utf-8",
    )

    result = detect_project_dependencies(tmp_path)

    assert result == {
        "production": ["langgraph>=1.3.2"],
        "development": [],
    }


def test_detect_dependencies_without_config_files(tmp_path):
    result = detect_project_dependencies(tmp_path)

    assert result == {
        "production": [],
        "development": [],
    }


def test_detect_dependencies_uses_requirements_when_pyproject_missing(tmp_path):
    requirements = tmp_path / "requirements.txt"
    requirements.write_text(
        "langgraph>=1.3.2\npytest\n",
        encoding="utf-8",
    )

    result = detect_project_dependencies(tmp_path)

    assert result == {
        "production": ["langgraph>=1.3.2", "pytest"],
        "development": [],
    }


def test_analyze_technologies():
    dependencies = {
        "production": ["fastapi", "pandas"],
        "development": ["pytest"],
    }

    result = analyze_technologies(dependencies)

    assert result["production"] == [
        {
            "name": "fastapi",
            "category": "framework",
            "purpose": "API development",
        },
        {
            "name": "pandas",
            "category": "library",
            "purpose": "Data analysis",
        },
    ]

    assert result["development"] == [
        {
            "name": "pytest",
            "category": "testing_tool",
            "purpose": "Automated testing",
        }
    ]


def test_analyze_technologies_ignores_unknown_packages():
    dependencies = {
        "production": ["unknown-package"],
        "development": ["pytest"],
    }

    result = analyze_technologies(dependencies)

    assert result["production"] == []
    assert len(result["development"]) == 1


def test_analyze_technologies_with_versions():
    dependencies = {
        "production": ["langgraph>=1.3.2"],
        "development": ["ruff==0.17.7"],
    }

    result = analyze_technologies(dependencies)

    assert result["production"][0]["name"] == "langgraph"
    assert result["development"][0]["name"] == "ruff"


def test_analyze_technologies_empty_dependencies():
    dependencies = {
        "production": [],
        "development": [],
    }

    result = analyze_technologies(dependencies)

    assert result == {
        "production": [],
        "development": [],
    }


def test_analyze_tools_detects_docker(tmp_path):
    dockerfile = tmp_path / "Dockerfile"
    dockerfile.touch()

    result = analyze_tools(tmp_path)

    assert result["containerization"] == ["Docker"]


def test_analyze_tools_detects_github_actions(tmp_path):
    github_actions = tmp_path / ".github" / "workflows"
    github_actions.mkdir(parents=True)

    ci_yml = github_actions / "ci.yml"
    ci_yml.touch()

    result = analyze_tools(tmp_path)

    assert result["ci_cd"] == ["GitHub Actions"]


def test_analyze_tolls_detects_github_actions_yaml(tmp_path):
    github_actions = tmp_path / ".github" / "workflows"
    github_actions.mkdir(parents=True)

    ci_yaml = github_actions / "ci.yaml"
    ci_yaml.touch()

    result = analyze_tools(tmp_path)

    assert result["ci_cd"] == ["GitHub Actions"]


def test_analyze_tools_detects_ruff_in_pyproject(tmp_path):
    pyproject_path = tmp_path / "pyproject.toml"
    pyproject_path.write_text("[tool.ruff]\nline-length = 88\n", encoding="utf-8")

    result = analyze_tools(tmp_path)

    assert result["code_quality"] == ["Ruff"]


def test_analyze_tools_detects_ruff_toml(tmp_path):
    ruff_toml_path = tmp_path / "ruff.toml"
    ruff_toml_path.touch()

    result = analyze_tools(tmp_path)

    assert result["code_quality"] == ["Ruff"]


def test_analyze_tools_detects_dot_ruff_toml(tmp_path):
    ruff_dot_toml_path = tmp_path / ".ruff.toml"
    ruff_dot_toml_path.touch()

    result = analyze_tools(tmp_path)

    assert result["code_quality"] == ["Ruff"]


def test_analyze_tools_detects_pytest_ini(tmp_path):
    pytest_path = tmp_path / "pytest.ini"
    pytest_path.touch()

    result = analyze_tools(tmp_path)

    assert result["testing"] == ["Pytest"]


def test_analyze_tools_detects_pytest_in_pyproject(tmp_path):
    pyproject_path = tmp_path / "pyproject.toml"
    pyproject_path.write_text(
        '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n', encoding="utf-8"
    )

    result = analyze_tools(tmp_path)

    assert result["testing"] == ["Pytest"]


def test_analyze_tools_detects_all_tools(tmp_path):
    dockerfile = tmp_path / "Dockerfile"
    dockerfile.touch()

    pyproject_path = tmp_path / "pyproject.toml"
    pyproject_path.write_text(
        """[tool.ruff]
    line-length = 88

    [tool.pytest.ini_options]
    testpaths = ["tests"]
    """,
        encoding="utf-8",
    )

    ruff_toml_path = tmp_path / "ruff.toml"
    ruff_toml_path.touch()

    pytest_path = tmp_path / "pytest.ini"
    pytest_path.touch()

    github_actions = tmp_path / ".github" / "workflows"
    github_actions.mkdir(parents=True)

    ci_yml = github_actions / "ci.yml"
    ci_yml.touch()

    result = analyze_tools(tmp_path)

    assert result == {
        "containerization": ["Docker"],
        "ci_cd": ["GitHub Actions"],
        "code_quality": ["Ruff"],
        "testing": ["Pytest"],
    }
