# DESIGN: Deep Research Agent para Investimentos

> Technical design for implementing the Deep Research Investment Analysis backend

## Metadata

| Attribute | Value |
|-----------|-------|
| **Feature** | DEEP_RESEARCH_INVESTIMENTOS |
| **Date** | 2026-05-29 |
| **Author** | design-agent |
| **DEFINE** | [DEFINE_DEEP_RESEARCH_INVESTIMENTOS.md](./DEFINE_DEEP_RESEARCH_INVESTIMENTOS.md) |
| **Status** | ✅ Shipped |
| **Version** | 2.2 |

---

## Iteration Update (2026-05-29) — v2.2

**Change Type:** Modifying (Medium impact)

**Change Applied:** Repositório [`feliperafael/fundamentus-data-scraping`](https://github.com/feliperafael/fundamentus-data-scraping) adotado como referência de implementação para `src/tools/fundamentus.py`. Padrão de scraping atualizado com detalhes técnicos validados do repositório.

**Key findings do repositório de referência:**
- `pd.read_html(StringIO(...), decimal=',', thousands='.')` — parsing de locale BR via pandas (não BeautifulSoup manual)
- `.replace('?', '')` no HTML antes do parse — quirk específico do Fundamentus
- User-Agent Chrome **obrigatório** — sem ele o site retorna erro
- `requests` biblioteca validada; encoding forçado para `utf-8`
- `extract_stock_code_b3.py` — lookup de nome da empresa via `table#test1.resultado`
- Nova dependência: `pandas` (para `read_html`)

**Sections Changed:** Decision 5 (atualizado com `pandas.read_html` e `requests`), File Manifest #1 (adiciona `pandas`) e #10 (descrição expandida), Pattern 9 (novo — implementação completa do scraper Fundamentus), Integration Points (URL e User-Agent documentados).

**Downstream Cascade:** Nenhum — mudança puramente na camada de implementação.

---

## Iteration Update (2026-05-29) — v2.1

**Change Type:** Modifying (Medium impact)

**Change Applied:** Subagentes independentes devem executar em paralelo (parallel tool calls). O supervisor é instruído via `system_prompt` a chamar subagentes sem dependências mútuas na mesma onda de execução.

**Dependency Analysis:**
- **Wave 1 (paralelo):** FundamentalsAgent ‖ EarningsAgent ‖ NewsAgent ‖ ValuationAgent — nenhuma dependência entre si, cada um usa apenas o ticker e suas próprias tools
- **Wave 2 (paralelo, após Wave 1):** RiskAgent ‖ calculate_scores — RiskAgent precisa dos outputs da Wave 1; calculate_scores precisa de FundamentalsOutput + ValuationOutput
- **Wave 3 (sequencial):** Supervisor sintetiza todos os outputs → SynthesisOutput

**Why:** Execução sequencial de 4 agentes independentes desperdiça tempo. Em paralelo, Wave 1 leva o tempo do agente mais lento (não a soma). Impacto direto na Assumption A-003 (≤120s): redução estimada de ~4× no tempo da Wave 1.

**Sections Changed:** Decision 1 (adicionado Wave strategy), Pattern 1 (system_prompt atualizado com ondas), Architecture Diagram (adicionado wave notation), Data Flow (atualizado com paralelismo).

**Downstream Cascade:** Nenhum — sem alteração em DEFINE.

---

## Iteration Update (2026-05-29) — v2.0

**Change Type:** Architectural (High impact)

**Change Applied:** Substituição do `LangGraph StateGraph` com nós sequenciais fixos pelo `create_deep_agent` (DeepAgents LangChain) com supervisor autônomo + subagentes nomeados com `response_format` Pydantic.

**Why:** O usuário quer aproveitar as capacidades nativas do DeepAgent (workspace compartilhado, `task` tool, subagentes com saída estruturada) em vez de construir o pipeline manualmente com nós LangGraph.

**Sections Changed:** Architecture Overview, Components, Decision 1 (reversed), File Manifest (remove state.py, score_node.py; update supervisor.py, agent files; add tools/scorer.py), Code Patterns 1 & 3, Data Flow.

**Downstream Cascade:** Nenhum cascade para DEFINE — a mudança é somente na camada de orquestração; requisitos funcionais, ATs e report contract permanecem intactos.

---

## Architecture Overview

```text
┌─────────────────────────────────────────────────────────────────────┐
│                        DeepAlpha MVP                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  User                                                               │
│   │  POST /analyze {"ticker": "VALE3"}                             │
│   ▼                                                                 │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  FastAPI  (src/api/)                                          │  │
│  │  • Validates ticker format                                    │  │
│  │  • Injects LangSmith tracer context                           │  │
│  └──────────────┬───────────────────────────────────────────────┘  │
│                 │                                                   │
│                 ▼                                                   │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  SupervisorAgent  (src/agents/supervisor.py)                  │  │
│  │  create_deep_agent(model, system_prompt, subagents,           │  │
│  │                    tools=[calculate_scores],                   │  │
│  │                    response_format=SynthesisOutput)            │  │
│  │                                                               │  │
│  │  Supervisor LLM — system_prompt: 3-wave parallel strategy     │  │
│  │       │                                                        │  │
│  │       │  ══════════════ WAVE 1 (parallel tool calls) ═══════  │  │
│  │       │                                                        │  │
│  │       ├──────────────► FundamentalsAgent (SubAgent)           │  │
│  │       │  (parallel)     tools: fetch_fundamentus, yfinance    │  │
│  │       │                 response_format: FundamentalsOutput    │  │
│  │       │                                                        │  │
│  │       ├──────────────► EarningsAgent (SubAgent)               │  │
│  │       │  (parallel)     tools: fetch_ri_cvm                   │  │
│  │       │                 response_format: EarningsOutput        │  │
│  │       │                                                        │  │
│  │       ├──────────────► NewsAgent (SubAgent)                   │  │
│  │       │  (parallel)     tools: tavily_search                  │  │
│  │       │                 response_format: NewsOutput            │  │
│  │       │                                                        │  │
│  │       ├──────────────► ValuationAgent (SubAgent)              │  │
│  │       │  (parallel)     tools: fetch_fundamentus_multiples    │  │
│  │       │                 response_format: ValuationOutput       │  │
│  │       │                                                        │  │
│  │       │  ══════════════ WAVE 2 (parallel, após Wave 1) ══════  │  │
│  │       │                                                        │  │
│  │       ├──────────────► RiskAgent (SubAgent)                   │  │
│  │       │  (parallel)     tools: (none — sintetiza contexto)    │  │
│  │       │                 response_format: RiskOutput            │  │
│  │       │                                                        │  │
│  │       ├──────────────► calculate_scores(fund, val) ← Python  │  │
│  │       │  (parallel)     (NO LLM — deterministic Python only)  │  │
│  │       │                 returns: ScoreOutput                   │  │
│  │       │                                                        │  │
│  │       │  ══════════════ WAVE 3 (síntese final) ════════════   │  │
│  │       │                                                        │  │
│  │       └──────────────  Supervisor assembles SynthesisOutput   │  │
│  │                        (response_format=SynthesisOutput)       │  │
│  │                                                               │  │
│  └──────────────┬───────────────────────────────────────────────┘  │
│                 │                                                   │
│                 ▼                                                   │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  ReportRenderer  (src/report/)                                │  │
│  │  • Fills templates/report.md placeholders                     │  │
│  │  • Returns final markdown string                              │  │
│  └──────────────┬───────────────────────────────────────────────┘  │
│                 │                                                   │
│                 ▼                                                   │
│  HTTP 200 {"ticker": "VALE3", "report": "# DeepAlpha..."}          │
│                                                                     │
│  ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─  │
│  LangSmith: traces all nodes with ticker + timestamp               │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Components

| Component | Purpose | Technology |
|-----------|---------|------------|
| `FastAPI app` | Expõe `POST /analyze`, valida input, retorna relatório | FastAPI + Uvicorn |
| `SupervisorAgent` | Supervisor autônomo que delega para subagentes via `task` tool; system_prompt impõe ordem | `create_deep_agent` (langchain-deepagents) + Gemini 2.5 Flash |
| `FundamentalsAgent` | SubAgent: coleta fundamentos (scraping) + análise LLM | SubAgent dict + Gemini 2.5 Flash + httpx/yfinance tools |
| `EarningsAgent` | SubAgent: resultados trimestrais + guidance | SubAgent dict + Gemini 2.5 Flash + httpx tools |
| `NewsAgent` | SubAgent: pesquisa e sumariza notícias recentes | SubAgent dict + Gemini 2.5 Flash + Tavily tool |
| `RiskAgent` | SubAgent: identifica e classifica riscos (sem busca nova) | SubAgent dict + Gemini 2.5 Flash |
| `ValuationAgent` | SubAgent: múltiplos e posicionamento de preço | SubAgent dict + Gemini 2.5 Flash + httpx tools |
| `ScoreCalculator` | Calcula scores numéricos por dimensão (Python tool para o supervisor) | Python puro (sem LLM) — `calculate_scores` LangChain tool |
| `ReportRenderer` | Preenche `templates/report.md` com outputs agregados | Python string templating |
| `Pydantic Output Models` | `response_format` de cada SubAgent + do SupervisorAgent | Pydantic v2 `BaseModel` |
| `Tools` | Scrapers e wrappers de API externos | httpx, yfinance, Tavily SDK |
| `Config` | Gerenciamento de variáveis de ambiente | `pydantic-settings` |

---

## Key Decisions

### Decision 1: `create_deep_agent` (DeepAgents) com supervisor autônomo + subagentes nomeados

| Attribute | Value |
|-----------|-------|
| **Status** | Accepted (Supersedes v1.0 Decision 1) |
| **Date** | 2026-05-29 |

**Context:** O DESIGN v1.0 usava LangGraph `StateGraph` com 7 nós sequenciais fixos. O usuário solicitou mudança para `create_deep_agent` da lib `langchain-deepagents`, que retorna um `CompiledStateGraph` onde o supervisor decide autonomamente como chamar os subagentes via `task` tool.

**Choice:** Usar `create_deep_agent` com:
- **Supervisor LLM:** Gemini 2.5 Flash com `system_prompt` que codifica as **3 ondas de execução paralela**
- **5 SubAgents nomeados:** `FundamentalsAgent`, `EarningsAgent`, `NewsAgent`, `RiskAgent`, `ValuationAgent` — cada um com `response_format` Pydantic
- **1 Python tool no supervisor:** `calculate_scores` (sem LLM) — chamado em paralelo com RiskAgent na Wave 2
- **`response_format=SynthesisOutput`** no supervisor para estruturar a síntese final

**Rationale:**
- `create_deep_agent` fornece workspace compartilhado, gerenciamento de contexto e `task` tool nativamente
- Subagentes com `response_format` Pydantic garantem contratos estruturados (mesma garantia que `with_structured_output`)
- A autonomia do supervisor é **controlada via `system_prompt`** com ondas explícitas, satisfazendo AT-003 (rastreabilidade LangSmith)
- **Execução paralela reduz drasticamente o tempo:** Wave 1 com 4 agentes independentes em paralelo ≈ tempo do mais lento (não a soma)
- Remove a necessidade de `GraphState TypedDict` — o framework gerencia estado internamente

**Supervisor system_prompt (estratégia de "autonomia controlada com ondas paralelas"):**
```
Você é o DeepAlpha Supervisor, analista sênior de ações brasileiras (B3).
Ao receber um ticker, execute em TRÊS ONDAS DE PESQUISA:

ONDA 1 — Chame EM PARALELO (parallel tool calls simultâneos):
  • FundamentalsAgent → fundamentos financeiros (ROE, ROIC, margens, dívida)
  • EarningsAgent     → resultados trimestrais e guidance
  • NewsAgent         → notícias e eventos relevantes dos últimos 3 meses
  • ValuationAgent    → múltiplos de mercado (P/L, EV/EBITDA, P/VP)

ONDA 2 — Após ONDA 1 completar, chame EM PARALELO:
  • RiskAgent         → riscos de negócio, setor e macro (usa outputs da Onda 1)
  • calculate_scores  → scores numéricos (usa FundamentalsOutput + ValuationOutput)

ONDA 3 — Após ONDA 2 completar:
  • Sintetize TODOS os achados em SynthesisOutput
  • A seção de Contraponto à Tese é OBRIGATÓRIA e deve ser genuinamente crítica
  • Emita uma recomendação final: "Compra", "Neutro" ou "Evitar"

Regras:
- Não pule ondas nem etapas
- Não repita subagentes
- Não invente dados — use APENAS o que os subagentes retornaram
```

**Alternatives Rejected:**
1. `LangGraph StateGraph` (v1.0) — rejeitado por ser mais verboso e não aproveitar o ecossistema nativo de DeepAgents
2. Execução totalmente sequencial (v2.0) — rejeitado; desperdiça tempo em agentes sem dependência mútua
3. `CrewAI` — rejeitado porque o projeto já escolheu LangChain stack

**Consequences:**
- Aceita: o supervisor é autônomo — se o `system_prompt` não for bem calibrado, pode desviar das ondas; mitigação: teste de integração (AT-003) valida ordem no LangSmith
- Ganha: Wave 1 com 4 agentes em paralelo ≈ 4× mais rápido; ajuda a satisfazer A-003 (≤120s)
- Ganha: menos boilerplate, workspace compartilhado nativo, subagentes isolados, `response_format` nativo
- Ganha: AT-003 ainda satisfeito — cada `task` tool call gera span no LangSmith
- Remove `src/models/state.py` (GraphState TypedDict) do manifest
- Remove `src/agents/score_node.py` — ScoreCalculator vira `calculate_scores` tool em `src/tools/scorer.py`

---

### Decision 2: Pydantic v2 como contrato de saída entre agentes

| Attribute | Value |
|-----------|-------|
| **Status** | Accepted |
| **Date** | 2026-05-29 |

**Context:** Com `create_deep_agent`, o estado acumulado não é mais um `TypedDict` mas sim as mensagens internas do supervisor. Os subagentes retornam `ToolMessage` com JSON serializado do seu `response_format`. O supervisor precisa de contratos claros para interpretar esses JSONs.

**Choice:** Cada SubAgent usa `response_format=<PydanticModel>`, o que força o subagente a retornar JSON validado. O supervisor recebe o JSON e pode desserializar para o modelo Pydantic correspondente.

**Rationale:** Pydantic v2 é nativo no LangChain/LangGraph, elimina a necessidade de parsing manual de JSON e serve como documentação viva do contrato de cada agente.

**Alternatives Rejected:**
1. Dicts livres com TypedDict — rejeitado porque sem validação automática de campos obrigatórios
2. JSON Schema manual — rejeitado por verbosidade e falta de integração nativa com LangChain

**Consequences:**
- Aceita: agentes precisam retornar JSON válido conforme schema; falhas de schema viram erros de pipeline
- Ganha: contrato explícito, type hints em todo o código, validação gratuita

---

### Decision 3: Endpoint síncrono (blocking) no MVP

| Attribute | Value |
|-----------|-------|
| **Status** | Accepted |
| **Date** | 2026-05-29 |

**Context:** Pipeline pode levar até 120s; alternativa seria endpoint assíncrono com polling.

**Choice:** `POST /analyze` é síncrono — aguarda o pipeline completar e retorna o relatório na mesma resposta.

**Rationale:** Uso pessoal local; não há múltiplos usuários simultâneos. Simplicidade operacional supera a necessidade de job queue para MVP.

**Alternatives Rejected:**
1. Async + polling (POST retorna job_id, GET /result/{job_id}) — desnecessário para uso single-user local
2. WebSocket com streaming — overkill para MVP

**Consequences:**
- Aceita: client fica bloqueado por até 120s aguardando resposta
- Ganha: zero complexidade de estado de jobs, sem necessidade de Redis/Celery

---

### Decision 4: Score calculado em Python puro, LLM gera apenas o comentário

| Attribute | Value |
|-----------|-------|
| **Status** | Accepted |
| **Date** | 2026-05-29 |

**Context:** Scores numéricos (0-10 por dimensão) não devem depender de LLM por questão de consistência e auditabilidade.

**Choice:** `ScoreCalculator` é um módulo Python puro em `src/scoring/calculator.py`. Recebe `FundamentalsOutput` + `ValuationOutput` como input, calcula scores via fórmulas determinísticas. O LLM gera apenas o `comment` (texto explicativo) como parte do `SynthesisNode`.

**Rationale:** Scores determinísticos permitem comparação histórica entre tickers. LLM não é confiável para aritmética consistente.

**Alternatives Rejected:**
1. LLM gera nota E comentário — rejeitado: nota variaria entre execuções do mesmo ticker
2. Score fixo sem comentário — rejeitado: perde contexto qualitativo

**Consequences:**
- Aceita: fórmulas de score precisam ser calibradas manualmente
- Ganha: scores comparáveis entre tickers e entre execuções do mesmo ticker

---

### Decision 5: Scraping Fundamentus via `requests` + `pandas.read_html` (locale BR); yfinance para Yahoo Finance

| Attribute | Value |
|-----------|-------|
| **Status** | Accepted (updated v2.2) |
| **Date** | 2026-05-29 |
| **Reference** | [feliperafael/fundamentus-data-scraping](https://github.com/feliperafael/fundamentus-data-scraping) |

**Context:** O repositório de referência `feliperafael/fundamentus-data-scraping` prova que o Fundamentus é acessível via scraping simples sem auth, e revela detalhes técnicos críticos do parser.

**Choice:** Usar `requests` + `BeautifulSoup4` + `pandas.read_html()` para Fundamentus; `httpx` para CVM (async-capable); `yfinance` para Yahoo Finance. Encapsular cada fonte em LangChain tool.

**Rationale:**
- `pd.read_html(decimal=',', thousands='.')` resolve o parsing de locale brasileiro automaticamente — superior a parsear manualmente com BeautifulSoup
- `requests` validado pelo repositório de referência; biblioteca simples e madura para chamadas síncronas em tools
- User-Agent Chrome obrigatório (site retorna erro sem ele)
- Fundamentus é HTML estático — sem JavaScript rendering, sem necessidade de Selenium/Playwright
- A-002 **validada**: Fundamentus acessível sem auth ✅

**Quirks técnicos do Fundamentus (validados pelo repo de referência):**
- URL individual: `http://www.fundamentus.com.br/detalhes.php?papel={ticker}`
- URL listagem: `http://www.fundamentus.com.br/detalhes.php` (sem params = lista todos)
- HTML contém `?` em células que quebram o parser → deve-se fazer `.replace('?', '')` antes do `pd.read_html()`
- Encoding: forçar `r.encoding = 'utf-8'` após `requests.get()`
- Tabela de listagem: `table#test1.resultado` (seletor CSS direto)

**Alternatives Rejected:**
1. Selenium/Playwright — overkill para HTML estático
2. BeautifulSoup manual para parse das tabelas — inferior ao `pd.read_html()` que lida com locale automaticamente
3. APIs pagas (Economatica, Quantum) — custo incompatível com objetivo de custo zero

**Consequences:**
- Aceita: scraping pode quebrar se o site mudar estrutura HTML; `pandas` adicionado como dependência
- Ganha: custo zero, sem auth, parsing robusto com locale BR via pandas, comportamento validado pelo repositório de referência

---

## File Manifest

| # | File | Action | Purpose | Dependencies |
|---|------|--------|---------|--------------|
| 1 | `pyproject.toml` | Create | Dependências e metadados do projeto (uv/pip) — inclui `langchain-deepagents`, `pandas`, `requests` | None |
| 2 | `.env.example` | Create | Template de variáveis de ambiente | None |
| 3 | `src/__init__.py` | Create | Package marker | None |
| 4 | `src/config.py` | Create | Configuração via `pydantic-settings`; carrega `.env` | 1, 2 |
| 5 | `src/models/__init__.py` | Create | Package marker | None |
| 6 | `src/models/outputs.py` | Create | Pydantic output models: `FundamentalsOutput`, `EarningsOutput`, `NewsOutput`, `RiskOutput`, `ValuationOutput`, `ScoreOutput`, `SynthesisOutput` | None |
| 7 | `src/models/report.py` | Create | `AnalyzeRequest`, `AnalyzeResponse` (schemas da API) | None |
| 8 | `src/tools/__init__.py` | Create | Package marker | None |
| 9 | `src/tools/search.py` | Create | Wrapper Tavily — `tavily_search(query, max_results)` como LangChain tool | 4 |
| 10 | `src/tools/fundamentus.py` | Create | Scraper Fundamentus baseado em [`feliperafael/fundamentus-data-scraping`](https://github.com/feliperafael/fundamentus-data-scraping): `fetch_fundamentus(ticker)` + `fetch_fundamentus_multiples(ticker)` + `lookup_company_name(ticker)` como LangChain tools — usa `requests` + `pd.read_html(decimal=',', thousands='.')` + User-Agent Chrome | 4 |
| 11 | `src/tools/yahoo.py` | Create | Wrapper yfinance — `fetch_yahoo(ticker)` como LangChain tool | 4 |
| 12 | `src/tools/cvm.py` | Create | Fetcher CVM/B3 — `fetch_ri_news(ticker)` como LangChain tool | 4 |
| 13 | `src/tools/scorer.py` | Create | `calculate_scores(fundamentals_json, valuation_json)` → `ScoreOutput` como LangChain tool (Python puro, sem LLM) | 6, 14 |
| 14 | `src/scoring/__init__.py` | Create | Package marker | None |
| 15 | `src/scoring/calculator.py` | Create | `ScoreCalculator.calculate(fundamentals, valuation)` → `ScoreOutput` — Python puro | 6 |
| 16 | `src/agents/__init__.py` | Create | Package marker | None |
| 17 | `src/agents/supervisor.py` | Create | `create_supervisor()` → `CompiledStateGraph` via `create_deep_agent(model, system_prompt, subagents, tools=[calculate_scores], response_format=SynthesisOutput)` | 18–22, 13 |
| 18 | `src/agents/fundamentals.py` | Create | `FUNDAMENTALS_SUBAGENT` dict — SubAgent config com `response_format=FundamentalsOutput` + tools: `[fetch_fundamentus, fetch_yahoo, lookup_company_name]` | 4, 6, 9, 10, 11 |
| 19 | `src/agents/earnings.py` | Create | `EARNINGS_SUBAGENT` dict — SubAgent config com `response_format=EarningsOutput` + tools: `[fetch_ri_news]` | 4, 6, 12 |
| 20 | `src/agents/news.py` | Create | `NEWS_SUBAGENT` dict — SubAgent config com `response_format=NewsOutput` + tools: `[tavily_search]` | 4, 6, 9 |
| 21 | `src/agents/risk.py` | Create | `RISK_SUBAGENT` dict — SubAgent config com `response_format=RiskOutput`; sintetiza contexto sem novas buscas | 4, 6 |
| 22 | `src/agents/valuation.py` | Create | `VALUATION_SUBAGENT` dict — SubAgent config com `response_format=ValuationOutput` + tools: `[fetch_fundamentus_multiples]` | 4, 6, 10 |
| 23 | `src/report/__init__.py` | Create | Package marker | None |
| 24 | `src/report/renderer.py` | Create | `render_report(synthesis, fundamentals, news, risks, valuation, scores, ticker) → str` — preenche `templates/report.md` | 6 |
| 25 | `src/api/__init__.py` | Create | Package marker | None |
| 26 | `src/api/main.py` | Create | FastAPI app factory + LangSmith setup | 4 |
| 27 | `src/api/routes.py` | Create | `POST /analyze`, `GET /health` | 4, 7, 17, 24 |
| 28 | `tests/__init__.py` | Create | Package marker | None |
| 29 | `tests/unit/__init__.py` | Create | Package marker | None |
| 30 | `tests/unit/test_scoring.py` | Create | Testa `ScoreCalculator` com fixtures; sem LLM | 15 |
| 31 | `tests/unit/test_renderer.py` | Create | Testa que todos os placeholders são preenchidos no relatório | 24 |
| 32 | `tests/unit/test_schemas.py` | Create | Testa validação dos Pydantic models | 6, 7 |
| 33 | `tests/integration/__init__.py` | Create | Package marker | None |
| 34 | `tests/integration/test_analyze_endpoint.py` | Create | Testa `POST /analyze` com mocks dos subagentes | 26, 27 |
| 35 | `README.md` | Create | Setup, instalação, uso rápido | None |

**Total Files:** 35

---

## Agent Assignment Rationale

| Agent | Files | Why |
|-------|-------|-----|
| `@python-developer` | 6, 7, 13, 15, 24 | Output models, Pydantic contracts, scorer tool, calculator, renderer |
| `@agentspec:architect-genai` | 17, 18, 19, 20, 21, 22 | DeepAgent supervisor + SubAgent configs + Gemini integration |
| `@agentspec:cloud-lambda-builder` → FastAPI variant | 26, 27 | FastAPI app factory, route handlers, error handling patterns |
| `@python-developer` | 9, 10, 11, 12 | httpx scrapers, yfinance wrapper, LangChain tool wrappers |
| `@test-generator` | 30, 31, 32, 34 | pytest unit + integration tests with fixtures |
| (general) | 1, 2, 35 | pyproject.toml, .env.example, README.md |

---

## Code Patterns

### Pattern 1: Supervisor DeepAgent — orquestrador autônomo

```python
# src/agents/supervisor.py
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from deepagents import create_deep_agent
from src.agents.fundamentals import FUNDAMENTALS_SUBAGENT
from src.agents.earnings import EARNINGS_SUBAGENT
from src.agents.news import NEWS_SUBAGENT
from src.agents.risk import RISK_SUBAGENT
from src.agents.valuation import VALUATION_SUBAGENT
from src.tools.scorer import calculate_scores
from src.models.outputs import SynthesisOutput
from src.config import settings

SUPERVISOR_SYSTEM_PROMPT = """
Você é o DeepAlpha Supervisor, um analista sênior de ações brasileiras (B3).
Ao receber um ticker, execute em TRÊS ONDAS DE PESQUISA:

ONDA 1 — Chame EM PARALELO (parallel tool calls simultâneos):
  • FundamentalsAgent → fundamentos financeiros (ROE, ROIC, margens, dívida)
  • EarningsAgent     → resultados trimestrais e guidance
  • NewsAgent         → notícias e eventos relevantes dos últimos 3 meses
  • ValuationAgent    → múltiplos de mercado (P/L, EV/EBITDA, P/VP)

ONDA 2 — Após ONDA 1 completar, chame EM PARALELO:
  • RiskAgent         → riscos de negócio, setor e macro (usa outputs da Onda 1)
  • calculate_scores  → scores numéricos (usa FundamentalsOutput + ValuationOutput)

ONDA 3 — Após ONDA 2 completar:
  • Sintetize TODOS os achados em SynthesisOutput
  • A seção de Contraponto à Tese é OBRIGATÓRIA e deve ser genuinamente crítica
  • Emita uma recomendação final: "Compra", "Neutro" ou "Evitar"

Regras:
- Não pule ondas nem etapas
- Não repita subagentes
- Não invente dados — use APENAS o que os subagentes retornaram
"""

def create_supervisor():
    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=settings.gemini_api_key,
    )
    return create_deep_agent(
        model=model,
        system_prompt=SUPERVISOR_SYSTEM_PROMPT,
        subagents=[
            FUNDAMENTALS_SUBAGENT,
            EARNINGS_SUBAGENT,
            NEWS_SUBAGENT,
            RISK_SUBAGENT,
            VALUATION_SUBAGENT,
        ],
        tools=[calculate_scores],
        response_format=SynthesisOutput,
    )
```

---

### Pattern 2: Pydantic output models (contrato entre agentes)

```python
# src/models/outputs.py
from pydantic import BaseModel, Field
from typing import Literal

class NewsEvent(BaseModel):
    what_happened: str
    why_it_matters: str
    sentiment: Literal["positive", "neutral", "negative"]

class Risk(BaseModel):
    title: str
    description: str
    potential_impact: str

class ScoreDimension(BaseModel):
    score: float = Field(ge=0, le=10)
    comment: str

class ScoreOutput(BaseModel):
    business_quality: ScoreDimension
    financial_health: ScoreDimension
    growth: ScoreDimension
    valuation: ScoreDimension
    risks: ScoreDimension
    governance: ScoreDimension
    overall: float = Field(ge=0, le=10)  # weighted average — Python only

class SynthesisOutput(BaseModel):
    one_sentence_summary: str
    positive_points: list[str] = Field(min_length=3, max_length=3)
    attention_points: list[str] = Field(min_length=3, max_length=3)
    thesis_points: list[str] = Field(min_length=3, max_length=3)
    conditions: list[str] = Field(min_length=3, max_length=3)
    counter_arguments: list[str] = Field(min_length=3, max_length=3)  # OBRIGATÓRIO
    bull_cases: list[str] = Field(min_length=3, max_length=3)
    bear_cases: list[str] = Field(min_length=3, max_length=3)
    buy_decision: str
    investor_profile: str
    conviction_level: Literal["Alta", "Média", "Baixa"]
    conviction_reasoning: str
    thirty_second_summary: str
    recommendation: Literal["Compra", "Neutro", "Evitar"]
```

---

### Pattern 3: SubAgent config — padrão para todos os agentes de pesquisa

```python
# src/agents/news.py — exemplo representativo
from langchain_google_genai import ChatGoogleGenerativeAI
from src.models.outputs import NewsOutput, NewsEvent
from src.tools.search import tavily_search
from src.config import settings

NEWS_SUBAGENT = {
    "name": "NewsAgent",
    "description": (
        "Pesquisa notícias e eventos recentes sobre uma ação brasileira. "
        "Recebe: ticker e nome da empresa. "
        "Retorna: lista estruturada de eventos com sentimento e impacto."
    ),
    "system_prompt": (
        "Você é um analista de notícias especializado em empresas brasileiras listadas na B3. "
        "Use a ferramenta tavily_search para buscar as notícias mais relevantes dos últimos 3 meses. "
        "Para cada evento encontrado, explique o que aconteceu, por que importa para um investidor "
        "de longo prazo e classifique o sentimento como 'positive', 'neutral' ou 'negative'. "
        "Foque em: resultados trimestrais, fatos relevantes, mudanças regulatórias, M&A, guidance."
    ),
    "model": ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=settings.gemini_api_key,
    ),
    "tools": [tavily_search],
    "response_format": NewsOutput,
}
```

---

### Pattern 4: ScoreCalculator (Python puro — sem LLM)

```python
# src/scoring/calculator.py
from src.models.outputs import FundamentalsOutput, ValuationOutput, ScoreOutput, ScoreDimension

SCORE_WEIGHTS = {
    "business_quality": 0.25,
    "financial_health": 0.20,
    "growth": 0.20,
    "valuation": 0.20,
    "risks": 0.10,
    "governance": 0.05,
}

class ScoreCalculator:
    def calculate(
        self,
        fundamentals: FundamentalsOutput,
        valuation: ValuationOutput,
    ) -> ScoreOutput:
        metrics = fundamentals.key_metrics
        multiples = valuation.multiples

        biz = self._score_business_quality(metrics)
        fin = self._score_financial_health(metrics)
        growth = self._score_growth(metrics)
        val = self._score_valuation(multiples)
        risk = self._score_risks(metrics)
        gov = self._score_governance(metrics)

        overall = sum(
            getattr(locals()[k], "score") * w
            for k, w in SCORE_WEIGHTS.items()
            # NOTE: use explicit mapping in production
        )

        return ScoreOutput(
            business_quality=biz,
            financial_health=fin,
            growth=growth,
            valuation=val,
            risks=risk,
            governance=gov,
            overall=round(overall, 1),
        )

    def _score_business_quality(self, m: dict) -> ScoreDimension:
        # ROE > 15% → bonus, ROIC > 12% → bonus, margem líquida > 10% → bonus
        score = 5.0
        if m.get("roe", 0) > 0.15: score += 1.5
        if m.get("roic", 0) > 0.12: score += 1.5
        if m.get("net_margin", 0) > 0.10: score += 2.0
        return ScoreDimension(score=min(score, 10), comment="")
```

---

### Pattern 4b: `calculate_scores` — LangChain tool wrapper (src/tools/scorer.py)

```python
# src/tools/scorer.py
import json
from langchain_core.tools import tool
from src.models.outputs import FundamentalsOutput, ValuationOutput, ScoreOutput
from src.scoring.calculator import ScoreCalculator

_calculator = ScoreCalculator()

@tool
def calculate_scores(fundamentals_json: str, valuation_json: str) -> str:
    """
    Calcula os scores de investimento por dimensão (Python puro, sem LLM).
    Recebe fundamentals e valuation como JSON strings e retorna ScoreOutput como JSON.
    Deve ser chamada após FundamentalsAgent e ValuationAgent completarem.
    """
    fundamentals = FundamentalsOutput.model_validate_json(fundamentals_json)
    valuation = ValuationOutput.model_validate_json(valuation_json)
    scores: ScoreOutput = _calculator.calculate(fundamentals, valuation)
    return scores.model_dump_json()
```

---

### Pattern 5: ReportRenderer — preenche o template

```python
# src/report/renderer.py
import re
from datetime import datetime
from pathlib import Path
from src.models.outputs import (
    SynthesisOutput, FundamentalsOutput, NewsOutput,
    RiskOutput, ValuationOutput, ScoreOutput,
)

TEMPLATE_PATH = Path("templates/report.md")

def render_report(
    synthesis: SynthesisOutput,
    ticker: str,
    fundamentals: FundamentalsOutput | None = None,
    news: NewsOutput | None = None,
    risks: RiskOutput | None = None,
    valuation: ValuationOutput | None = None,
    scores: ScoreOutput | None = None,
) -> str:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")

    replacements: dict[str, str] = {
        "ticker": ticker,
        "company_name": fundamentals.company_name if fundamentals else ticker,
        "analysis_date": datetime.now().strftime("%d/%m/%Y"),
        "overall_score": str(scores.overall) if scores else "N/A",
        "one_sentence_summary": synthesis.one_sentence_summary,
        "recommendation": synthesis.recommendation,
        "conviction_level": synthesis.conviction_level,
        "thirty_second_summary": synthesis.thirty_second_summary,
        # ... todos os demais placeholders mapeados aqui
    }

    def replace(match: re.Match) -> str:
        key = match.group(1)
        return replacements.get(key, f"{{{{MISSING:{key}}}}}")

    return re.sub(r"\{\{(\w+)\}\}", replace, template)
```

---

### Pattern 6: FastAPI endpoint com tratamento de erro estruturado

```python
# src/api/routes.py
from fastapi import APIRouter, HTTPException
from src.models.report import AnalyzeRequest, AnalyzeResponse
from src.agents.supervisor import create_supervisor
from src.report.renderer import render_report
import re

router = APIRouter()
TICKER_PATTERN = re.compile(r"^[A-Z]{4}[0-9]{1,2}[F]?$")  # ex: VALE3, BBDC4, MXRF11

@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest) -> AnalyzeResponse:
    if not TICKER_PATTERN.match(req.ticker.upper()):
        raise HTTPException(status_code=422, detail={"error": "ticker inválido", "detail": f"{req.ticker} não é um formato válido de ticker B3"})

    supervisor = create_supervisor()

    try:
        result = await supervisor.ainvoke({
            "messages": [{"role": "user", "content": f"Analise o ticker {req.ticker.upper()} da B3."}]
        })
    except Exception as exc:
        raise HTTPException(status_code=500, detail={"error": "pipeline_failed", "detail": str(exc)})

    synthesis = result.get("structured_response")
    if not synthesis:
        raise HTTPException(status_code=500, detail={"error": "pipeline_failed", "detail": "supervisor did not return structured_response"})

    report_md = render_report(synthesis=synthesis, ticker=req.ticker.upper())
    return AnalyzeResponse(ticker=req.ticker.upper(), report=report_md)
```

---

### Pattern 7: Configuração via pydantic-settings

```python
# src/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    gemini_api_key: str
    tavily_api_key: str
    langsmith_api_key: str
    langchain_project: str = "deep-alpha"
    langchain_tracing_v2: bool = True
    pipeline_timeout_seconds: int = 120

settings = Settings()
```

### Pattern 8: .env.example

```dotenv
# LLM
GEMINI_API_KEY=your_gemini_api_key_here

# Search
TAVILY_API_KEY=your_tavily_api_key_here

# Observability
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGCHAIN_PROJECT=deep-alpha
LANGCHAIN_TRACING_V2=true

# Pipeline
PIPELINE_TIMEOUT_SECONDS=120
```

---

### Pattern 9: Fundamentus Scraper — `src/tools/fundamentus.py`

> **Referência:** [`feliperafael/fundamentus-data-scraping`](https://github.com/feliperafael/fundamentus-data-scraping)

```python
# src/tools/fundamentus.py
import json
from io import StringIO

import pandas as pd
import requests
from bs4 import BeautifulSoup
from langchain_core.tools import tool

_FUNDAMENTUS_BASE = "http://www.fundamentus.com.br/detalhes.php"
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/58.0.3029.110 Safari/537.3"
    )
}


def _get_html(ticker: str) -> bytes:
    """GET da página de detalhes do ticker no Fundamentus."""
    url = f"{_FUNDAMENTUS_BASE}?papel={ticker.upper()}"
    r = requests.get(url, headers=_HEADERS, timeout=30)
    r.encoding = "utf-8"
    if r.status_code != 200:
        raise RuntimeError(
            f"Fundamentus retornou HTTP {r.status_code} para ticker {ticker}"
        )
    return r.content


def _parse_to_dict(html: bytes) -> dict:
    """
    Parse das tabelas HTML do Fundamentus em um dict chave→valor.
    Usa pd.read_html com locale brasileiro (decimal=',', thousands='.').
    Remove '?' do HTML antes do parse — quirk específico do Fundamentus.
    """
    soup = BeautifulSoup(html, features="lxml")
    tables = soup.find_all("table")
    if not tables:
        raise ValueError("Nenhuma tabela encontrada na página do Fundamentus.")

    dfs = pd.read_html(
        StringIO(str(tables).replace("?", "")),
        decimal=",",
        thousands=".",
    )
    df = pd.concat(dfs, ignore_index=True)

    result: dict = {}
    for i in range(0, df.shape[1], 2):
        keys = df.iloc[:, i]
        values = df.iloc[:, i + 1] if i + 1 < df.shape[1] else [None] * len(keys)
        for k, v in zip(keys, values):
            if pd.notna(k) and pd.notna(v):
                result[str(k).strip()] = v
    return result


@tool
def fetch_fundamentus(ticker: str) -> str:
    """
    Busca indicadores fundamentalistas do ticker na B3 via Fundamentus.
    Retorna JSON com ROE, ROIC, margens, dívida, P/L, EV/EBITDA e demais indicadores.
    Use para coletar fundamentos financeiros completos de uma ação.
    """
    data = _parse_to_dict(_get_html(ticker))
    return json.dumps(data, ensure_ascii=False, default=str)


@tool
def fetch_fundamentus_multiples(ticker: str) -> str:
    """
    Busca apenas os múltiplos de valuation do ticker (P/L, P/VP, EV/EBITDA,
    Dividend Yield, PSR) via Fundamentus. Use para análise de valuation.
    """
    data = _parse_to_dict(_get_html(ticker))
    multiple_keys = {"P/L", "P/VP", "EV/EBITDA", "EV/EBIT", "PSR", "Div. Yield", "P/Ativos", "P/Cap. Giro"}
    multiples = {k: v for k, v in data.items() if k in multiple_keys}
    return json.dumps(multiples, ensure_ascii=False, default=str)


@tool
def lookup_company_name(ticker: str) -> str:
    """
    Busca o nome da empresa e razão social para um ticker B3 via Fundamentus.
    Retorna JSON com 'nome' e 'razao_social'. Use para enriquecer o relatório.
    """
    url = _FUNDAMENTUS_BASE  # sem parâmetro = página de listagem
    r = requests.get(url, headers=_HEADERS, timeout=30)
    r.encoding = "utf-8"
    soup = BeautifulSoup(r.text, "lxml")
    table = soup.find("table", {"id": "test1", "class": "resultado"})
    if table is None:
        return json.dumps({"nome": ticker, "razao_social": ""})

    for row in table.find_all("tr")[1:]:
        cells = row.find_all("td")
        if len(cells) >= 3 and cells[0].text.strip().upper() == ticker.upper():
            return json.dumps({
                "codigo": cells[0].text.strip(),
                "nome": cells[1].text.strip(),
                "razao_social": cells[2].text.strip(),
            }, ensure_ascii=False)

    return json.dumps({"nome": ticker, "razao_social": ""})
```

---

## Data Flow

```text
1. POST /analyze {"ticker": "VALE3"}
   │  FastAPI valida formato do ticker via regex B3
   │  LangSmith trace context ativado automaticamente via env vars
   ▼
2. supervisor.ainvoke({"messages": [{"role": "user", "content": "Analise VALE3"}]})
   │  SupervisorAgent (create_deep_agent) inicia loop autônomo com 3-wave strategy
   │
   │  ══════════ WAVE 1 — parallel tool calls ══════════════════════
   │
   ├──(parallel)──► task("FundamentalsAgent", "Colete fundamentos para VALE3")
   │                  • SubAgent usa: fetch_fundamentus(VALE3), fetch_yahoo(VALE3)
   │                  • response_format=FundamentalsOutput → JSON em ToolMessage
   │
   ├──(parallel)──► task("EarningsAgent", "Analise trimestrais de VALE3")
   │                  • SubAgent usa: fetch_ri_news(VALE3)
   │                  • response_format=EarningsOutput → JSON em ToolMessage
   │
   ├──(parallel)──► task("NewsAgent", "Pesquise notícias sobre VALE3")
   │                  • SubAgent usa: tavily_search(query)
   │                  • response_format=NewsOutput → JSON em ToolMessage
   │
   ├──(parallel)──► task("ValuationAgent", "Avalie múltiplos de VALE3")
   │                  • SubAgent usa: fetch_fundamentus_multiples(VALE3)
   │                  • response_format=ValuationOutput → JSON em ToolMessage
   │
   │  ══════════ WAVE 2 — parallel, após Wave 1 ════════════════════
   │
   ├──(parallel)──► task("RiskAgent", "Identifique riscos — contexto: [Wave 1 outputs]")
   │                  • Sintetiza mensagens anteriores, sem nova busca
   │                  • response_format=RiskOutput → JSON em ToolMessage
   │
   ├──(parallel)──► calculate_scores(fundamentals_json, valuation_json)
   │                  • Python puro — ScoreCalculator.calculate()
   │                  • Retorna ScoreOutput JSON — SEM LLM
   │
   │  ══════════ WAVE 3 — síntese final ════════════════════════════
   │
   └──────────────  Supervisor sintetiza todos os outputs
                     • response_format=SynthesisOutput
                     • GARANTE counter_arguments ≥ 3 (Pydantic)
                     • result["structured_response"] → SynthesisOutput
   │
3. render_report(synthesis=..., ticker="VALE3")
   │  Regex substitui {{placeholder}} no templates/report.md
   │  Missing placeholders marcados como {{MISSING:key}}
   ▼
4. HTTP 200 {"ticker": "VALE3", "report": "# DeepAlpha Research Report\n..."}
```

---

## Integration Points

| External System | Integration Type | Authentication | Tool File |
|-----------------|-----------------|----------------|-----------|
| Gemini 2.5 Flash | REST API via `langchain-google-genai` SDK | `GEMINI_API_KEY` env var | — (direto nos agentes) |
| Tavily Search | REST API via `tavily-python` SDK | `TAVILY_API_KEY` env var | `src/tools/search.py` |
| Fundamentus | HTTP scraping via `requests` + `BeautifulSoup4` + `pandas.read_html` | Nenhuma (User-Agent Chrome obrigatório) | `src/tools/fundamentus.py` |
| Yahoo Finance | Python SDK `yfinance` | Nenhuma | `src/tools/yahoo.py` |
| CVM / RI sites | HTTP scraping via `httpx` | Nenhuma | `src/tools/cvm.py` |
| LangSmith | LangChain tracing (automático via env vars) | `LANGSMITH_API_KEY` env var | Configurado em `src/config.py` |

---

## Testing Strategy

| Test Type | Scope | Files | Tools | Coverage Goal |
|-----------|-------|-------|-------|---------------|
| Unit | `ScoreCalculator` com inputs controlados | `tests/unit/test_scoring.py` | pytest | 100% dos métodos de score |
| Unit | `ReportRenderer` — todos os placeholders preenchidos | `tests/unit/test_renderer.py` | pytest + fixtures | Todos os 30+ placeholders do template |
| Unit | Validação dos Pydantic models | `tests/unit/test_schemas.py` | pytest | Campos obrigatórios e validações |
| Integration | `POST /analyze` com agentes mockados | `tests/integration/test_analyze_endpoint.py` | pytest + `httpx.AsyncClient` + `unittest.mock` | ATs 001, 004, 005 do DEFINE |
| Manual | Pipeline end-to-end com ticker real | — | Uvicorn local + curl/httpie | AT-001, AT-002, AT-003 (LangSmith) |

**Convenções de teste:**
- Mocks para todos os agentes LLM nos testes de integração (sem chamadas reais à API Gemini)
- Fixtures de `FundamentalsOutput` / outros outputs em `tests/conftest.py`
- Testes unitários de scoring são determinísticos e não precisam de mock

---

## Error Handling

| Error Type | Handling Strategy | HTTP Code | Retry? |
|------------|-------------------|-----------|--------|
| Ticker formato inválido | HTTPException 422 antes de invocar o pipeline | 422 | No |
| Timeout do pipeline (> 120s) | `asyncio.wait_for` com `TimeoutError`; retorna step = "timeout" | 504 | No |
| Falha de scraping (Fundamentus/Yahoo) | Capturada no nó; `failed_step` setado no state; pipeline para | 500 | No (MVP) |
| Falha de LLM (Gemini rate limit / quota) | Capturada no nó com `failed_step`; detail contém mensagem da API | 500 | No (MVP) |
| Pydantic validation error (output inválido do LLM) | Re-raise como `PipelineStepError(step=nome_do_no)` | 500 | No (MVP) |
| Missing placeholder no relatório | Substituído por `{{MISSING:key}}` no output; não bloqueia resposta | — | N/A |

---

## Configuration

| Config Key | Type | Default | Description |
|------------|------|---------|-------------|
| `GEMINI_API_KEY` | string | — | API key do Google Generative AI |
| `TAVILY_API_KEY` | string | — | API key do Tavily Search |
| `LANGSMITH_API_KEY` | string | — | API key do LangSmith |
| `LANGCHAIN_PROJECT` | string | `deep-alpha` | Nome do projeto no LangSmith |
| `LANGCHAIN_TRACING_V2` | bool | `true` | Ativa tracing LangSmith |
| `PIPELINE_TIMEOUT_SECONDS` | int | `120` | Timeout máximo do pipeline por execução |

---

## Security Considerations

- Todas as API keys via variáveis de ambiente (`.env`); `.env` no `.gitignore`.
- Sem autenticação na API (uso pessoal local). Se exposto em rede, adicionar bearer token simples.
- Validação de ticker via regex antes de qualquer IO externo (evita path traversal ou injection em queries de scraping).
- `httpx` com `follow_redirects=False` por padrão e `timeout=30s` em todos os scrapers.

---

## Observability

| Aspect | Implementation |
|--------|----------------|
| Tracing | LangSmith automático via `LANGCHAIN_TRACING_V2=true`; cada `task` tool call do supervisor é um span separado no LangSmith |
| Run naming | `run_name = f"{ticker}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}"` passado em `config` ao invocar o supervisor |
| Logging | `structlog` com JSON output; nível INFO em produção, DEBUG opcional |
| Métricas | Não implementadas no MVP; tempo de execução logado no fim do pipeline |

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-05-29 | design-agent | Initial version — arquitetura completa, 37 arquivos, 5 ADRs, code patterns prontos para /build |
| 2.0 | 2026-05-29 | iterate-agent | **Architectural change:** substituição de LangGraph StateGraph por `create_deep_agent` (langchain-deepagents). ADR Decision 1 revertido. File manifest atualizado (35 arquivos). Code Patterns 1 & 3 reescritos. Data Flow e diagrama ASCII atualizados. |
| 2.1 | 2026-05-29 | iterate-agent | **Parallel execution strategy:** supervisor system_prompt atualizado com 3 ondas (Wave 1: 4 agentes independentes em paralelo; Wave 2: RiskAgent ‖ calculate_scores em paralelo; Wave 3: síntese). Diagrama e Data Flow atualizados com notação de ondas. |
| 2.2 | 2026-05-29 | iterate-agent | **Fundamentus scraper reference:** Decision 5 atualizado; Pattern 9 adicionado com implementação completa baseada em [`feliperafael/fundamentus-data-scraping`](https://github.com/feliperafael/fundamentus-data-scraping). Detalha `pd.read_html(decimal=',', thousands='.')`, User-Agent obrigatório, quirk `.replace('?', '')`, `lookup_company_name()`. A-002 validada. |

---

## Next Step

**Ready for:** `/build .github/sdd/features/DESIGN_DEEP_RESEARCH_INVESTIMENTOS.md`
