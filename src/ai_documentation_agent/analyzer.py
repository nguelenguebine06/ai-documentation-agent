import re
import tomllib
from pathlib import Path

from ai_documentation_agent.technology_registry import TECHNOLOGY_REGISTRY

LANGUAGE_EXTENSIONS = {
    ".py": "Python",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".java": "Java",
    ".cpp": "C++",
    ".cs": "C#",
    ".go": "Go",
    ".rs": "Rust",
}


def analyze_languages(files: list[str]) -> dict:
    """Analyze the languages used in the repository."""
    results = {}

    for file in files:
        extension = Path(file).suffix

        if extension in LANGUAGE_EXTENSIONS:
            language = LANGUAGE_EXTENSIONS[extension]
            results[language] = results.get(language, 0) + 1

    if results:
        primary_language = max(results, key=results.get)
    else:
        primary_language = None

    return {
        "languages": results,
        "primary_language": primary_language,
    }


def analyze_dependencies(repository_path: str | Path) -> dict:
    """Analyze project dependencies from pyproject.toml."""
    pyproject_path = Path(repository_path) / "pyproject.toml"

    with open(pyproject_path, "rb") as file:
        data = tomllib.load(file)

    production_dependencies = data.get("project", {}).get("dependencies", [])

    development_dependencies = data.get("dependency-groups", {}).get("dev", [])

    return {
        "production": production_dependencies,
        "development": development_dependencies,
    }


def analyze_requirements(repository_path: str | Path) -> list[str]:
    """Analyze dependencies from requirements.txt."""
    requirements_path = Path(repository_path) / "requirements.txt"
    dependencies = []

    with open(requirements_path, encoding="utf-8") as file:
        for line in file:
            dependency = line.strip()

            if not dependency or dependency.startswith("#"):
                continue

            dependencies.append(dependency)

    return dependencies


def detect_project_dependencies(repository_path: str | Path) -> dict:
    """Detect and analyze project dependencies."""
    repository_path = Path(repository_path)

    pyproject_path = repository_path / "pyproject.toml"
    requirements_path = repository_path / "requirements.txt"

    if pyproject_path.exists():
        return analyze_dependencies(repository_path)

    elif requirements_path.exists():
        return {
            "production": analyze_requirements(repository_path),
            "development": [],
        }

    else:
        return {
            "production": [],
            "development": [],
        }


def analyze_technologies(
    dependencies: dict[str, list[str]],
) -> dict[str, list[dict[str, str]]]:
    results = {
        "production": [],
        "development": [],
    }

    for category, packages in dependencies.items():
        if category not in results:
            continue
        for dependency in packages:
            package_name = (
                re.split(r"[<>=!~;\[]", dependency, maxsplit=1)[0].strip().lower()
            )

            if package_name in TECHNOLOGY_REGISTRY:
                technology_info = TECHNOLOGY_REGISTRY[package_name]

                results[category].append(
                    {
                        "name": package_name,
                        "category": technology_info["category"],
                        "purpose": technology_info["purpose"],
                    }
                )

    return results


def analyze_tools(repository_path: str | Path) -> dict:
    """Analyze the tools used in the repository."""

    repository_path = Path(repository_path)

    docker_path = repository_path / "Dockerfile"
    workflow_path = repository_path / ".github" / "workflows"

    yml_files = list(workflow_path.glob("*.yml"))
    yaml_files = list(workflow_path.glob("*.yaml"))

    workflow_files = yml_files + yaml_files

    pyproject_path = repository_path / "pyproject.toml"
    ruff_path = repository_path / "ruff.toml"
    dot_ruff_path = repository_path / ".ruff.toml"
    pytest_path = repository_path / "pytest.ini"

    results = {
        "containerization": [],
        "ci_cd": [],
        "code_quality": [],
        "testing": [],
    }

    if workflow_files:
        results["ci_cd"].append("GitHub Actions")

    if docker_path.is_file():
        results["containerization"].append("Docker")

    if pyproject_path.is_file():
        with open(pyproject_path, "rb") as file:
            data = tomllib.load(file)

        tool_config = data.get("tool", {})

        if "ruff" in tool_config:
            results["code_quality"].append("Ruff")

        if "ini_options" in tool_config.get("pytest", {}):
            results["testing"].append("Pytest")

    if ruff_path.is_file() or dot_ruff_path.is_file():
        if "Ruff" not in results["code_quality"]:
            results["code_quality"].append("Ruff")

    if pytest_path.is_file():
        if "Pytest" not in results["testing"]:
            results["testing"].append("Pytest")

    return results
