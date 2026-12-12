from ai_documentation_agent.analyzer import (
    analyze_dependencies,
    analyze_languages,
    analyze_requirements,
    analyze_technologies,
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
