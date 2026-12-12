from ai_documentation_agent.analyzer import analyze_languages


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
