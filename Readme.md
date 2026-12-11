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

