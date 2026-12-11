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
