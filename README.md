# DeepAlpha

AI-powered investment research agent for Brazilian equities (B3). Generates a structured markdown analysis report for any B3 ticker using FastAPI + LangChain DeepAgents + Gemini 2.5 Flash.

## Architecture

```
POST /analyze {"ticker": "VALE3"}
      │
      ▼
SupervisorAgent (create_deep_agent)
      │
      │ WAVE 1 — parallel
      ├─► FundamentalsAgent  (Fundamentus + Yahoo Finance)
      ├─► EarningsAgent      (Fundamentus + CVM/RI)
      ├─► NewsAgent          (Tavily Search)
      └─► ValuationAgent     (Fundamentus multiples)
      │
      │ WAVE 2 — parallel, after Wave 1
      ├─► RiskAgent          (synthesizes context)
      └─► calculate_scores   (Python, no LLM)
      │
      │ WAVE 3
      └─► SynthesisOutput (structured Pydantic)
            │
            ▼
      ReportRenderer → templates/report.md → Markdown report
```

## Setup

### 1. Install dependencies

```bash
pip install -e ".[dev]"
# or with uv
uv sync --extra dev
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

Required keys:
- `GEMINI_API_KEY` — [Google AI Studio](https://aistudio.google.com/)
- `TAVILY_API_KEY` — [Tavily](https://tavily.com/)
- `LANGSMITH_API_KEY` — [LangSmith](https://smith.langchain.com/)

### 3. Run

```bash
python main.py
# or
uvicorn src.api.main:app --reload
```

API available at `http://localhost:8000`

## Usage

```bash
# Analyze a ticker
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"ticker": "VALE3"}'

# Health check
curl http://localhost:8000/health
```

Response:
```json
{
  "ticker": "VALE3",
  "report": "# DeepAlpha Research Report\n..."
}
```

## Development

```bash
# Run tests
pytest

# Lint
ruff check .
ruff format .
```

## API Reference

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/analyze` | Generate investment report for a B3 ticker |
| `GET` | `/health` | Service health check |

### POST /analyze

**Request:**
```json
{"ticker": "VALE3"}
```

Valid ticker format: 4 uppercase letters + 1-2 digits + optional F (e.g., `VALE3`, `BBDC4`, `MXRF11`).

**Response:** `{"ticker": "VALE3", "report": "<markdown>"}` — takes up to 120s.

**Errors:**
- `422` — ticker format invalid
- `504` — pipeline timeout (> 120s)
- `500` — pipeline or LLM failure
AI-Powered Investment Research Agent
