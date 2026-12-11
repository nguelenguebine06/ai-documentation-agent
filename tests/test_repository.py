from ai_documentation_agent.repository import has_readme


def test_has_readme_when_file_exists():
    # Arrange
    files = ["README.md", "main.py", "pyproject.toml"]

    # Act
    result = has_readme(files)

    # Assert
    assert result is True


def test_has_readme_when_file_is_missing():
    # Arrange
    files = ["main.py", "pyproject.toml"]

    # Act
    result = has_readme(files)

    # Assert
    assert result is False
