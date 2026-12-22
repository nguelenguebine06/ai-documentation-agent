# AI Documentation Agent

AI Documentation Agent is a Python-based project designed to analyze software repositories and generate reliable technical documentation. It combines repository analysis, LLM integration, and LangGraph orchestration to support an automated README generation workflow with human validation.

## 1. Project Status

| Feature | Status |
|---|---|
| Local repository scanning | Implemented |
| Programming language detection | Implemented |
| Dependency detection | Implemented |
| Technology identification | Implemented |
| Development tools detection | Implemented |
| GitHub API authentication | Implemented |
| GitHub Actions workflow discovery | Implemented |
| Workflow YAML analysis | Planned |
| Human approval before CI execution | Planned |
| GitHub Actions workflow dispatch | Planned |
| CI execution monitoring | Planned |
| Project summary generation using LLMs | Planned |
| README generation | Planned |
| README validation | Planned |
| CLI interface | Planned |
| Web interface | Planned |

## 2. Getting Started

### Prerequisites

- Python 3.12
- Git
- uv
- A GitHub account and a Fine-grained Personal Access Token for authenticated GitHub API access.

### Installation

Clone the repository:

```bash
git clone https://github.com/nguelenguebine06/ai-documentation-agent.git
cd ai-documentation-agent
```

Install project dependencies:

```bash
uv sync
```

### Environment Configuration

Create a `.env` file at the project root:

```env
GITHUB_TOKEN=your_github_personal_access_token
```

The token is used to authenticate requests to the GitHub REST API.

The `.env` file must remain private and must never be committed to version control.

The current GitHub integration requires repository metadata and Actions read permissions.

## 3. Usage

The application does not currently provide a functional main entry point or a unified CLI.

Individual modules can be executed and tested independently.

### GitHub Actions Workflow Discovery

```powershell
uv run python -c "from ai_documentation_agent.github_client import get_repository_workflows; result = get_repository_workflows('OWNER', 'REPOSITORY'); print('Status:', result['status']); print('Total:', result['total_count']); print('Workflows:', result['workflows'])"
```

Example output:

```text
Status: NOT_CONFIGURED
Total: 0
Workflows: []
```

## 4. Architecture

### Target Workflow

```mermaid
flowchart TD
    A["Local or GitHub Repository"] --> B["Repository Scanner"]
    B --> C["Project Analyzer"]
    C --> D["Workflow Discovery"]

    D --> E{"Human Approval"}
    E -->|Approved| F["GitHub Actions Execution"]
    E -->|Rejected| X["Execution Cancelled"]

    F --> G["CI Results Analysis"]
    G --> H["Project Summary Review"]
    H --> I["README Generator"]
    I --> J["README Validator"]
    J --> K["Final Human Approval"]
    K --> L["Generated README.md"]

    M["LLM: OpenAI / Ollama"] -.-> C
    M -.-> G
    M -.-> I

    N["LangGraph Orchestration"] -.-> B
    N -.-> E
    N -.-> H
    N -.-> K

    classDef planned stroke-dasharray: 5 5
    class E,F,G,H,I,J,K,L planned
```

Dashed components represent planned functionality that has not yet been implemented.

### Main Project Files

| File | Responsibility |
|---|---|
| `main.py` | Reserved application entry point; no functional implementation yet. |
| `state.py` | Defines the shared LangGraph state. |
| `nodes.py` | Contains workflow processing and approval nodes. |
| `graph.py` | Defines LangGraph orchestration and execution flow. |
| `repository.py` | Scans local repositories and collects file paths. |
| `analyzer.py` | Analyzes languages, dependencies, technologies, and development tools. |
| `technology_registry.py` | Stores recognized technology information. |
| `github_client.py` | Handles GitHub authentication and workflow discovery. |

## 5. Tech Stack

### In Use

| Technology | Purpose |
|---|---|
| Python 3.12 | Main development language |
| LangGraph | Workflow orchestration and state management |
| Requests | HTTP communication with GitHub |
| python-dotenv | Environment variable loading |
| GitHub REST API | Repository authentication and workflow discovery |
| Pytest | Automated testing |
| unittest.mock | Mocking external dependencies in tests |
| Ruff | Linting and code formatting |
| uv | Python dependency and environment management |
| tomllib | Parsing TOML configuration files |
| Python os.walk | Recursive repository scanning |

### Planned

| Technology | Intended Purpose |
|---|---|
| LangChain | LLM integration and tools |
| OpenAI / Ollama | LLM providers |
| Pydantic | Configuration and data validation |
| GitPython | Git repository inspection |
| Python AST | Source code analysis |
| Typer / Rich | Command-line interface |
| FastAPI / Streamlit | Web interface |
| Docker | Application containerization |
| SQLite checkpointing | Persistent workflow state |

## 6. Development

### Code Quality

Run Ruff linting:

```bash
uv run ruff check .
```

Check code formatting:

```bash
uv run ruff format --check .
```

### Automated Tests

Run the complete test suite:

```bash
uv run pytest
```

Tests cover repository scanning, project analysis, LangGraph workflow behavior, approval handling, and GitHub API client behavior.

## 7. Roadmap and Current Limitations

### Roadmap

- [x] Module 01 — Foundations and LangGraph orchestration.
- [x] Module 02 — Local repository scanner.
- [x] Module 03 — Project analyzer.
- [x] Module 04 — GitHub API authentication and workflow discovery.
- [ ] Module 04 — Workflow YAML analysis, approval, and execution management.
- [ ] Module 05 — CI monitoring and decision engine.
- [ ] Module 06 — Advanced Human-in-the-Loop validation.
- [ ] Module 07 — Complete LangGraph orchestration.
- [ ] Module 08 — README generation.
- [ ] Module 09 — README validation.
- [ ] Module 10 — CLI interface.
- [ ] Module 11 — Web interface.
- [ ] Module 12 — Industrialization, Docker, observability, and security.

### Current Limitations

- Repository scanning currently supports local repositories.
- GitHub integration currently focuses on authentication and workflow discovery.
- Workflow YAML analysis and execution are not yet implemented.
- CI results are not yet monitored or validated against target commit SHAs.
- LLM-based project analysis and README generation are not yet implemented.
- No finalized CLI or web interface is currently available.
- The generated README workflow and its human approval stages remain planned.

## 8. License

License not yet defined.