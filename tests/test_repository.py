import os
from pathlib import Path

import pytest

from ai_documentation_agent.repository import has_readme, scan_repository


def test_has_readme_when_file_exists():
    # Arrange
    files = ["README.md", "main.py", "pyproject.toml"]

    # Act
    result = has_readme(files)

    # Assert
    assert result is True


def test_has_readme_is_case_insensitive():
    assert has_readme(["Readme.md"])
    assert has_readme(["readme.md"])
    assert has_readme(["README.md"])


def test_has_readme_when_file_is_missing():
    # Arrange
    files = ["main.py", "pyproject.toml"]

    # Act
    result = has_readme(files)

    # Assert
    assert result is False


def test_scan_repository_returns_relative_paths(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text(
        "print('Hello World')",
        encoding="utf-8",
    )
    (tmp_path / "README.md").write_text(
        "# My project",
        encoding="utf-8",
    )

    result = scan_repository(tmp_path)

    assert result == ["README.md", "src/main.py"]


def test_scan_repository_excludes_unnecessary_directories(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text(
        "print('Hello')",
        encoding="utf-8",
    )

    (tmp_path / ".venv" / "Lib").mkdir(parents=True)
    (tmp_path / ".venv" / "Lib" / "package.py").write_text(
        "pass",
        encoding="utf-8",
    )

    (tmp_path / ".git" / "objects").mkdir(parents=True)
    (tmp_path / ".git" / "objects" / "data").write_text(
        "data",
        encoding="utf-8",
    )

    result = scan_repository(tmp_path)

    assert result == ["src/main.py"]


def test_scan_repository_raises_error_if_path_does_not_exist(tmp_path):
    invalid_path = tmp_path / "missing"

    with pytest.raises(FileNotFoundError):
        scan_repository(invalid_path)


def test_scan_repository_raises_error_if_path_is_a_file(tmp_path):
    file_path = tmp_path / "document.txt"
    file_path.write_text("test", encoding="utf-8")

    with pytest.raises(NotADirectoryError):
        scan_repository(file_path)


def test_scan_repository_excludes_files_by_name_and_extension(tmp_path):
    (tmp_path / "main.py").write_text("print('Hello')", encoding="utf-8")
    (tmp_path / ".DS_Store").write_text("metadata", encoding="utf-8")
    (tmp_path / "debug.log").write_text("log data", encoding="utf-8")
    (tmp_path / "cache.pyc").write_text("compiled data", encoding="utf-8")
    (tmp_path / "notes.md").write_text("# Notes", encoding="utf-8")

    result = scan_repository(tmp_path)

    assert result == ["main.py", "notes.md"]


def test_scan_repository_excludes_nested_directories(tmp_path):
    nested_dir = tmp_path / "src" / "node_modules"
    nested_dir.mkdir(parents=True)

    (nested_dir / "package.js").write_text(
        "console.log('test')",
        encoding="utf-8",
    )

    (tmp_path / "src" / "main.py").write_text(
        "print('Hello')",
        encoding="utf-8",
    )

    result = scan_repository(tmp_path)

    assert result == ["src/main.py"]


def test_scan_repository_does_not_enter_excluded_directories(
    tmp_path,
    monkeypatch,
):
    excluded_dir = tmp_path / "node_modules"
    excluded_dir.mkdir()

    (excluded_dir / "package.js").write_text(
        "console.log('test')",
        encoding="utf-8",
    )

    visited_roots = []
    original_walk = os.walk

    def tracking_walk(*args, **kwargs):
        for current_root, directories, filenames in original_walk(*args, **kwargs):
            visited_roots.append(Path(current_root).name)
            yield current_root, directories, filenames

    monkeypatch.setattr(
        "ai_documentation_agent.repository.os.walk",
        tracking_walk,
    )

    scan_repository(tmp_path)

    assert "node_modules" not in visited_roots
