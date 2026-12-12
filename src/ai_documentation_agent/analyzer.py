from pathlib import Path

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
