import os
from pathlib import Path

EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    "node_modules",
    "dist",
    "build",
}

EXCLUDED_FILES = {
    ".DS_Store",
    "Thumbs.db",
}

EXCLUDED_EXTENSIONS = {
    ".pyc",
    ".log",
    ".tmp",
}


def has_readme(files: list[str]) -> bool:
    """Check whether a repository contains a README file."""

    return any(Path(file).name.lower() == "readme.md" for file in files)


def scan_repository(repository_path: str | Path) -> list[str]:
    """Scan a local repository and return relative file paths."""

    root = Path(repository_path)

    if not root.exists():
        raise FileNotFoundError(f"Repository does not exist: {root}")

    if not root.is_dir():
        raise NotADirectoryError(f"Repository path is not a directory: {root}")

    files = []

    for current_root, directories, filenames in os.walk(
        root,
        topdown=True,
        followlinks=False,
    ):
        # Prevent traversal into excluded directories.
        directories[:] = [
            directory for directory in directories if directory not in EXCLUDED_DIRS
        ]

        current_path = Path(current_root)

        for filename in filenames:
            if filename in EXCLUDED_FILES:
                continue

            if Path(filename).suffix.lower() in EXCLUDED_EXTENSIONS:
                continue

            file_path = current_path / filename
            relative_path = file_path.relative_to(root)

            files.append(relative_path.as_posix())

    return sorted(files)
