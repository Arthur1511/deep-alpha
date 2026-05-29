# DeepAlpha

AI-powered investment research agent for Brazilian equities (B3).
Given a B3 ticker, it orchestrates 5 parallel AI subagents and returns a structured markdown report via a FastAPI endpoint.

---

## Architecture Overview

```text
POST /analyze {"ticker": "VALE3"}
      │
      ▼
SupervisorAgent (create_deep_agent — deepagents>=0.5.3)
      │
      │ WAVE 1 — parallel tool calls
      ├─► FundamentalsAgent  → Fundamentus scraper + Yahoo Finance
      ├─► EarningsAgent      → Fundamentus + CVM/RI (httpx)
      ├─► NewsAgent          → Tavily Search
      └─► ValuationAgent     → Fundamentus multiples
      │
      │ WAVE 2 — parallel, after Wave 1
      ├─► RiskAgent          → synthesizes Wave 1 context
      └─► calculate_scores   → deterministic Python scoring (no LLM)
      │
      │ WAVE 3
      └─► SynthesisOutput (structured Pydantic)
            │
            ▼
      render_report() → templates/report.md → Markdown string
            │
            ▼
      AnalyzeResponse {"ticker": ..., "report": "..."}
```

| Layer | Technology | Purpose |
|-------|------------|---------|
| API | FastAPI + uvicorn | HTTP entry point |
| Orchestration | `deepagents.create_deep_agent` | Supervisor + subagent dispatch |
| LLM | Gemini 2.5 Flash (`langchain-google-genai`) | All agent reasoning |
| Web search | Tavily (`tavily-python`) | News + macro search |
| Fundamentals | Fundamentus scraper (requests + pandas) | Brazilian financial data |
| Market data | yfinance | Price + market cap |
| CVM/RI | httpx | Regulatory filings |
| Scoring | Pure Python `ScoreCalculator` | Deterministic, no LLM |
| Rendering | `render_report()` template engine | Fills `{{placeholder}}` in report.md |
| Observability | LangSmith + structlog | Tracing + structured logs |

---

## Project Structure

```text
deep-alpha/
├── main.py                          # Entry point: uvicorn.run(src.api.main:app)
├── pyproject.toml                   # uv/hatch project; use `uv sync --extra dev`
├── .env.example                     # Required env vars template
├── templates/
│   └── report.md                    # 340-line output template with {{placeholders}}
├── src/
│   ├── config.py                    # pydantic-settings Settings (module-level singleton)
│   ├── models/
│   │   ├── outputs.py               # All Pydantic agent output models + SynthesisOutput
│   │   └── report.py                # AnalyzeRequest / AnalyzeResponse
│   ├── tools/
│   │   ├── fundamentus.py           # Fundamentus scraper (Chrome UA, BR locale)
│   │   ├── search.py                # tavily_search LangChain tool
│   │   ├── yahoo.py                 # fetch_yahoo yfinance tool
│   │   ├── cvm.py                   # fetch_ri_news httpx tool
│   │   └── scorer.py                # calculate_scores LangChain @tool wrapper
│   ├── scoring/
│   │   └── calculator.py            # ScoreCalculator: 6 dimensions, weighted average
│   ├── agents/
│   │   ├── supervisor.py            # create_supervisor() → CompiledStateGraph
│   │   ├── fundamentals.py          # FUNDAMENTALS_SUBAGENT dict
│   │   ├── earnings.py              # EARNINGS_SUBAGENT dict
│   │   ├── news.py                  # NEWS_SUBAGENT dict
│   │   ├── risk.py                  # RISK_SUBAGENT dict
│   │   └── valuation.py             # VALUATION_SUBAGENT dict
│   ├── report/
│   │   └── renderer.py              # render_report(synthesis, ticker) → str
│   └── api/
│       ├── main.py                  # FastAPI app factory
│       └── routes.py                # POST /analyze + GET /health
├── tests/
│   ├── conftest.py                  # Env vars pre-setup + all shared fixtures
│   ├── unit/
│   │   ├── test_scoring.py          # 8 deterministic ScoreCalculator tests
│   │   ├── test_renderer.py         # 11 renderer placeholder tests
│   │   └── test_schemas.py          # 16 Pydantic model validation tests
│   └── integration/
│       └── test_analyze_endpoint.py # 7 tests with mocked supervisor
└── .github/
    ├── copilot-instructions.md      # This file
    └── sdd/
        ├── features/                # BRAINSTORM / DEFINE / DESIGN documents
        └── reports/                 # BUILD_REPORT documents
```

---

## Coding Standards

### Language & Runtime

- **Python** `>=3.12` (dev: 3.14); modern type hints (`list[str]`, `dict[str, T]`, `X | Y`)
- **Package manager**: `uv` — use `uv sync --extra dev` (never pip)
- **Formatter/linter**: `ruff` — `line-length = 100`, `select = ["E", "F", "I"]`

### Conventions

- **Models**: Pydantic v2 dataclasses for all inter-agent contracts; subagent configs are plain `dict`
- **Settings**: `pydantic-settings` `Settings` class — module-level singleton in `src/config.py`
- **Logging**: `structlog` structured logging (`log.info(...)`, `log.error(...)`)
- **Async**: `async def` for all API handlers; `asyncio.wait_for` for timeouts
- **Tests**: `pytest` + `pytest-asyncio` (`asyncio_mode = "auto"`); mock supervisor to avoid real API calls
- **HTTP client in tests**: `httpx.AsyncClient(transport=ASGITransport(app=app), ...)` — not `app=` kwarg
- **No comments** unless code genuinely needs clarification

### Key Patterns

| Pattern | Where | Notes |
|---------|-------|-------|
| Subagent as `dict` | `src/agents/*.py` | `{name, description, system_prompt, model, tools, response_format}` |
| `@tool` decorator | `src/tools/scorer.py`, `src/tools/*.py` | LangChain tools passed to `create_deep_agent` |
| Template rendering | `src/report/renderer.py` | Regex `\{\{(\w+)\}\}` replace; unmapped → `{{MISSING:key}}` |
| Deterministic scoring | `src/scoring/calculator.py` | Pure Python, no LLM; explicit `scores_map` dict for weighted avg |
| Env pre-setup in tests | `tests/conftest.py` | `os.environ.setdefault(...)` BEFORE any `src.*` imports |

---

## SDD Workflow

This project uses **Spec-Driven Development**. The full pipeline lives under `.github/sdd/features/`:

```text
/brainstorm → BRAINSTORM_{FEATURE}.md
/define     → DEFINE_{FEATURE}.md
/design     → DESIGN_{FEATURE}.md
/build      → Code + BUILD_REPORT_{FEATURE}.md   ← current stage
/ship       → .github/sdd/archive/{FEATURE}/
```

Current feature: `DEEP_RESEARCH_INVESTIMENTOS` — Build complete, ready for `/ship`.

---

## Agent Usage Guidelines

### Recommended Agents by Task

| Task | Agent |
|------|-------|
| New feature from scratch | `/brainstorm` → `/define` → `/design` → `/build` → `/ship` |
| Refine an existing phase doc | `/iterate` |
| Python code review | `agentspec:python-code-reviewer` |
| Write / extend tests | `agentspec:test-generator` |
| Clean up Python code | `agentspec:python-code-cleaner` |
| Optimize SQL queries | `agentspec:de-sql-optimizer` |
| Prompt engineering | `agentspec:python-llm-specialist` |
| Architecture decisions | `agentspec:architect-the-planner` |
| Document code / README | `agentspec:python-code-documenter` |

### Subagent Parallelism Rule

> Subagents **must** execute in parallel when their tasks are independent.
> Pass all independent subagent calls in the same tool-calling turn.

---

## Commands Reference

| Command | Purpose |
|---------|---------|
| `uv sync --extra dev` | Install all dependencies |
| `uv run pytest` | Run full test suite (38 tests) |
| `uv run pytest tests/unit/` | Unit tests only |
| `uv run pytest tests/integration/` | Integration tests only |
| `uv run ruff check .` | Lint |
| `uv run ruff format .` | Format |
| `python main.py` | Start API server (port 8000) |

---

## Environment Variables

| Variable | Purpose | Required |
|----------|---------|----------|
| `GEMINI_API_KEY` | Gemini 2.5 Flash LLM | ✅ |
| `TAVILY_API_KEY` | Web/news search | ✅ |
| `LANGSMITH_API_KEY` | LangSmith tracing | ✅ |
| `LANGCHAIN_PROJECT` | LangSmith project name | default: `deep-alpha` |
| `LANGCHAIN_TRACING_V2` | Enable tracing | default: `true` |
| `PIPELINE_TIMEOUT_SECONDS` | Max seconds for `/analyze` | default: `120` |

---

## Critical Implementation Notes

- **`SynthesisOutput` is the central contract**: all 5 subagent narratives + embedded `ScoreOutput` — the supervisor assembles everything here; `render_report()` only receives `synthesis + ticker`
- **Fundamentus scraper quirks**: Chrome User-Agent required; `.replace('?', '')` before `pd.read_html()`; `decimal=','`, `thousands='.'`; `r.encoding = 'utf-8'` forced
- **`deepagents` package**: import as `from deepagents import create_deep_agent` (pip: `deepagents>=0.5.3`)
- **Settings instantiation**: `settings = Settings()` is module-level → importing any `src.*` module instantiates settings → tests must set env vars before imports
- **Ticker validation**: validate raw input (before `.upper()`) to reject lowercase tickers with 422
