# AI Documentation Agent

An AI-powered agent designed to analyze software repositories, understand their structure, verify existing CI workflows, and generate reliable technical documentation.

The system combines **Large Language Models (LLMs)**, **LangGraph orchestration**, and **Human-in-the-Loop validation** to produce accurate and structured README files.

## Technology Stack

| Category | Technology | Purpose |
|---|---|---|
| Language | Python 3.12 | Main development language |
| AI / LLM | LangChain | LLM integration and tools |
| AI Orchestration | LangGraph | Workflow orchestration and state management |
| LLM Providers | OpenAI / Ollama | AI model providers |
| Data Validation | Pydantic | Configuration and data validation |
| Repository Analysis | GitPython / Python AST | Repository scanning and code analysis |
| CI Integration | GitHub Actions API | Workflow execution and monitoring |
| Testing | Pytest | Unit and integration testing |
| Code Quality | Ruff | Linting and formatting |
| CLI | Typer / Rich | Command-line interface |
| Web | FastAPI / Streamlit | Future web interface |
| Containerization | Docker | Application packaging |
| Version Control<br/> | Git / GitHub | Source code management |

## System Architecture

```mermaid
flowchart TD
    A["Repository<br/>Local or GitHub"] --> B["Repository Scanner"]
    B --> C["Project Analyzer"]
    C --> D["GitHub Actions<br/>CI Verification"]
    D --> E["CI Results Analysis"]
    E --> F["Human Review"]
    F --> G["README Generator"]
    G --> H["README Validator"]
    H --> I["Final Human Approval"]
    I --> J["Generated README.md"]
    
    L["LLM<br/>OpenAI / Ollama"] -.-> C
    L -.-> E
    L -.-> G
    K["LangGraph"] -.-> B
    K -.-> F
    K -.-> G
```

## Development Quality Checks

The project uses the following tools to ensure code quality:

- **Ruff**: Python linting and code formatting.
- **Pytest**: Automated unit testing.

### Validation commands

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest
```
## Module 01 — Foundations and LangGraph Orchestration

### Objective

Set up the technical foundations of the agent and build an initial LangGraph workflow integrating state management, conditional routing, and human intervention.

### Implemented Architecture

- **AgentState**: Centralized structure containing the data shared between workflow steps.
- **Nodes**: Functions responsible for executing individual tasks.
- **Conditional Edges**: Route the workflow according to the repository preparation result.
- **Human-in-the-Loop (HITL)**: Interrupt the workflow to request human approval.
- **Checkpointer**: Saves the execution state to support workflow resumption.
- **Thread ID**: Identifies a specific execution and allows it to be resumed after an interruption.

### Workflow Execution

1. Prepare and validate repository information.
2. Check the preparation result.
3. Route execution to the success or error branch.
4. Request human approval if preparation succeeds.
5. Resume execution after approval or rejection.

### Testing and Code Quality

- Pytest: 8 tests passed.
- Ruff: All code quality checks passed.
- Ruff Format: All files passed formatting checks.
- Human approval interruption and resumption successfully tested.

### Current Limitations

Repository file scanning, project analysis, and GitHub API integration have not yet been implemented. The current implementation provides a functional foundation for workflow orchestration.

## Module 02 — Repository Scanner

### Objective

Implement a local repository scanner capable of exploring a software project, identifying relevant files, and providing repository information to the LangGraph workflow.

### Implemented Features

- **Recursive Scanning**: Explore repository directories using Python `os.walk()`.
- **Directory Exclusion**: Ignore predefined directories such as `.git`, `.venv`, `__pycache__`, `node_modules`, `dist`, and `build`.
- **File Exclusion**: Ignore predefined files and extensions such as `.DS_Store`, `.pyc`, `.log`, and `.tmp`.
- **Relative Paths**: Return normalized relative file paths.
- **README Detection**: Detect README files regardless of filename capitalization.
- **Repository Validation**: Check whether the repository path exists and is a directory.
- **LangGraph Integration**: Connect the scanner to the workflow through a dedicated node and update `AgentState`.

### Workflow Integration

The repository scanning node is executed after repository input validation.

The scanner returns the discovered file paths, which are stored in the shared `AgentState` and passed to subsequent workflow nodes.

### Testing and Code Quality

- Pytest: 17 tests passed.
- Ruff: All code quality checks passed.
- Ruff Format: All files passed formatting checks.
- Repository scanning, exclusion rules, node execution, graph integration, and human approval tested.

### Current Limitations

The scanner currently supports local repositories. GitHub repository scanning, advanced filesystem error handling, and configurable exclusion rules have not yet been implemented.


## Module 03 – Project Analyzer

### Step 1: Programming Language Detection

**Objective**

Identify the programming languages used in a repository based on file extensions.

**Implemented Features**

- Language detection using file extensions.
- File counting by programming language.
- Identification of the primary language.
- Ignoring unsupported file extensions.
- Handling repositories with no recognized languages.

**Architecture**

The Project Analyzer is separated from the Repository Scanner to maintain the Single Responsibility Principle.

- `repository.py`: scans the repository and collects relevant files.
- `analyzer.py`: analyzes collected files and identifies programming languages.

**Testing and Code Quality**

- 21 tests passed across the entire project.
- Ruff linting checks passed.
- Ruff formatting checks passed.
- Unit tests cover language counting, unsupported extensions, empty repositories and primary language detection.

**Current Limitations**

- Language detection relies exclusively on file extensions.
- The analysis does not yet inspect source code.
- Project dependencies and frameworks are not yet identified.


### Step 2: Dependency Detection

**Objective**

Identify project dependencies from Python configuration files without executing the repository.

**Implemented Features**

- Read dependencies from `pyproject.toml` using `tomllib`.
- Separate production and development dependencies.
- Read dependencies from `requirements.txt`.
- Ignore empty lines and comments.
- Prioritize `pyproject.toml` when both files exist.
- Fall back to `requirements.txt` when `pyproject.toml` is missing.
- Return an empty dependency structure when neither file exists.

**Architecture**

- `analyze_dependencies()`: parses dependencies from `pyproject.toml`.
- `analyze_requirements()`: extracts dependencies from `requirements.txt`.
- `detect_project_dependencies()`: selects the available configuration file and returns a consistent result.

**Testing and Code Quality**

- 13 analyzer tests passed.
- 30 tests passed across the entire project.
- Ruff linting checks passed.
- Ruff formatting checks passed.

**Current Limitations**

- Only `pyproject.toml` and `requirements.txt` are supported.
- Requirements files are read as direct dependency lines; nested requirements and advanced pip directives are not yet resolved.
- Dependency versions are preserved as declared, not resolved to installed versions.

### Technology Identification

The project analyzer identifies recognized technologies based on the dependencies declared in `pyproject.toml` or `requirements.txt`.

**Implemented features:**
- Extract package names from dependency specifications.
- Match dependencies against a predefined technology registry.
- Retrieve technology categories and purposes.
- Separate production and development technologies.
- Ignore dependencies that are not present in the registry.

**Validation:**
- 4 dedicated tests added.
- All 34 project tests passing.
- Ruff checks and formatting validated.

### Development Tools Detection

The project analyzer detects development tools based on repository configuration files.

**Supported tools:**
- Docker: `Dockerfile`
- GitHub Actions: `.github/workflows/*.yml` and `*.yaml`
- Ruff: `pyproject.toml`, `ruff.toml`, `.ruff.toml`
- Pytest: `pytest.ini` and `[tool.pytest.ini_options]` in `pyproject.toml`

**Implemented features:**
- Detect tools from multiple configuration sources.
- Avoid duplicate tool entries.
- Group tools by category: containerization, CI/CD, code quality, and testing.

**Validation:**
- Dedicated unit tests added.
- All 43 project tests passing.
- Ruff checks and formatting validated.