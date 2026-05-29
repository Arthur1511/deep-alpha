# DEFINE: Deep Research Agent para Investimentos

> Backend de análise profunda de ações brasileiras que gera relatório executivo estruturado por ticker via API FastAPI, apoiando decisões de investimento de longo prazo.

## Metadata

| Attribute | Value |
|-----------|-------|
| **Feature** | DEEP_RESEARCH_INVESTIMENTOS |
| **Date** | 2026-05-29 |
| **Author** | define-agent |
| **Status** | ✅ Shipped |
| **Clarity Score** | 15/15 |
| **Source** | BRAINSTORM_DEEP_RESEARCH_INVESTIMENTOS.md v1.1 |

---

## Problem Statement

Investidores de longo prazo em ações brasileiras gastam horas consolidando manualmente fundamentos, resultados trimestrais, notícias, riscos e valuation em uma tese coerente. Não existe uma ferramenta pessoal que faça esse trabalho de forma estruturada, rastreável e imparcial (incluindo o contraponto à tese).

---

## Target Users

| User | Role | Pain Point |
|------|------|------------|
| Investidor pessoa física | Usuário direto da API via chamada local | Tempo alto para consolidar análise profunda e equilibrada de 1 ativo antes de decidir um aporte |

---

## Goals

| Priority | Goal |
|----------|------|
| **MUST** | Expor endpoint POST `/analyze` que recebe um ticker e retorna relatório markdown estruturado |
| **MUST** | Executar pipeline rígido de 6 etapas via Supervisor Agent: Fundamentos → Trimestral → Notícias → Riscos → Valuation → Síntese |
| **MUST** | Relatório final preenche todas as seções obrigatórias do template `templates/report.md` |
| **MUST** | Observabilidade integrada com LangSmith desde a primeira execução |
| **SHOULD** | Score quantitativo por critério (Qualidade, Crescimento, Valuation, Financeiro, Riscos, Governança) calculado em Python, não pelo LLM |
| **COULD** | Health check endpoint `/health` para verificação de disponibilidade da API |

---

## Success Criteria

- [ ] `POST /analyze` com ticker válido (ex: `VALE3`) retorna HTTP 200 com relatório markdown em até 120 segundos.
- [ ] Relatório gerado contém todas as seções definidas no template `templates/report.md`, incluindo `Contraponto à Tese` e `Resumo em 30 Segundos`.
- [ ] Pipeline executa obrigatoriamente as 6 etapas na ordem definida; qualquer falha retorna erro estruturado com a etapa que falhou.
- [ ] Cada execução gera trace rastreável no LangSmith com nome do ticker e timestamp.
- [ ] `POST /analyze` com ticker inválido retorna HTTP 422 com mensagem de erro clara.
- [ ] Cálculos de score (notas por critério) são realizados em Python puro, sem delegação ao LLM.

---

## Acceptance Tests

| ID | Scenario | Given | When | Then |
|----|----------|-------|------|------|
| AT-001 | Happy path — ticker válido | API rodando localmente, ticker `VALE3` | `POST /analyze {"ticker": "VALE3"}` | HTTP 200 com relatório markdown; todas seções do template presentes |
| AT-002 | Seção obrigatória de contraponto | Relatório gerado para qualquer ticker | Pipeline de síntese executado | Campo `Contraponto à Tese` preenchido com ≥ 2 argumentos contrários |
| AT-003 | Pipeline rastreável no LangSmith | LangSmith configurado com API key | Execução de qualquer ticker | Trace visível no LangSmith com as 6 etapas identificadas e seus outputs |
| AT-004 | Ticker inválido | API rodando | `POST /analyze {"ticker": "XXXXX"}` | HTTP 422 com `{"error": "ticker inválido", "detail": "..."}` |
| AT-005 | Falha em etapa do pipeline | Fonte de dados indisponível | `POST /analyze {"ticker": "PETR4"}` | HTTP 500 com `{"error": "pipeline_failed", "step": "news_agent", "detail": "..."}` |
| AT-006 | Score calculado em Python | Relatório gerado | Seção `Avaliação por Critério` presente | Notas são valores numéricos (0–10) derivados de cálculos Python, não de texto LLM |

---

## Out of Scope

- FIIs, ETFs e análise de carteira (Fases 2–4 do roadmap em `projet.md`).
- RAG sobre documentos históricos (releases, DFP, ITR).
- Memória persistente de análises anteriores ou preferências do investidor.
- Interface de usuário (Streamlit, chat, frontend).
- Suporte a ativos internacionais.
- Autenticação/autorização na API (uso pessoal local).

---

## Constraints

| Type | Constraint | Impact |
|------|------------|--------|
| Technical | LLM principal: Gemini 2.5 Flash | Estrutura de chamadas deve respeitar a API do Google Generative AI |
| Technical | Framework de agentes: LangChain DeepAgents (built on LangGraph) | Orquestração via LangGraph; subagentes com contexto isolado e saída estruturada (Pydantic) |
| Technical | Ferramenta de busca web: Tavily | Todas as buscas de notícias e eventos corporativos via Tavily API |
| Technical | LLM não faz cálculos financeiros | Scores, rankings, indicadores e valuation calculados em Python puro |
| Technical | Workspace de execução: diretório temporário por run | Sem persistência de dados intermediários após conclusão |
| Operational | Hospedagem: execução local | Sem Docker, VPS ou cloud no MVP |
| Operational | Fontes de dados: mix oficial + agregadores | Fundamentus, Status Invest, Yahoo Finance, B3, CVM, RI |
| Observability | LangSmith obrigatório desde MVP | API key de LangSmith necessária para execução |

---

## Technical Context

| Aspect | Value | Notes |
|--------|-------|-------|
| **Deployment Location** | `src/` | Estrutura Python padrão; `src/agents/`, `src/api/`, `src/tools/`, `src/report/` |
| **KB Domains** | LangChain DeepAgents, LangGraph, FastAPI, Pydantic, Gemini API | Contratos de entrada/saída entre subagentes via Pydantic models |
| **IaC Impact** | None | Execução local, sem infra cloud no MVP |
| **LLM** | Gemini 2.5 Flash (primary) / Groq / OpenRouter (fallback) | Variáveis de ambiente para API keys |
| **Observability** | LangSmith | `LANGSMITH_API_KEY`, `LANGCHAIN_PROJECT` via `.env` |
| **Search** | Tavily | `TAVILY_API_KEY` via `.env` |
| **Report Contract** | `templates/report.md` | Placeholders `{{...}}` são o contrato de saída do pipeline |

---

## Report Output Contract

O relatório final deve seguir o template `templates/report.md`. Seções obrigatórias para o MVP:

| Seção | Responsável | Obrigatória |
|-------|-------------|-------------|
| Resumo Executivo (ticker, score, classificação) | Investment Synthesizer | ✅ |
| O que essa empresa faz | Fundamentals Agent | ✅ |
| Como a empresa está hoje (crescimento, lucro, saúde financeira, dividendos) | Fundamentals Agent | ✅ |
| O que encontramos de mais importante (achados) | Investment Synthesizer | ✅ |
| O que aconteceu recentemente (eventos) | News Agent | ✅ |
| Principais riscos | Risk Agent | ✅ |
| A ação parece cara ou barata (valuation) | Valuation Agent | ✅ |
| Tese de Investimento | Investment Synthesizer | ✅ |
| **Contraponto à Tese** | Investment Synthesizer | ✅ obrigatório — anti-viés |
| O que mudaria minha opinião (bull/bear case) | Investment Synthesizer | ✅ |
| Avaliação por Critério (score tabela) | Python calculation | ✅ |
| Conclusão (compra, perfil do investidor, convicção) | Investment Synthesizer | ✅ |
| Resumo em 30 Segundos | Investment Synthesizer | ✅ |
| Aviso legal | Static | ✅ |

---

## Assumptions

| ID | Assumption | If Wrong, Impact | Validated? |
|----|------------|------------------|------------|
| A-001 | Gemini 2.5 Flash suporta a janela de contexto necessária para síntese do relatório completo | Precisaria de chunking ou troca de modelo | [ ] |
| A-002 | Fontes agregadoras (Fundamentus, Status Invest, Yahoo Finance) permitem scraping/acesso sem autenticação para uso pessoal | Precisaria de APIs pagas ou substituição por B3/CVM | [ ] |
| A-003 | Tempo de execução total do pipeline ≤ 120 segundos para um ticker | Precisaria de timeout configurável e resposta assíncrona | [ ] |
| A-004 | LangChain DeepAgents suporta execução paralela dos subagentes conforme documentado | Poderia exigir LangGraph manual com paralelismo explícito | [ ] |
| A-005 | Tavily retorna notícias relevantes para empresas B3 com frequência suficiente | Precisaria de fonte adicional de notícias brasileiras | [ ] |

---

## Clarity Score Breakdown

| Element | Score (0-3) | Notes |
|---------|-------------|-------|
| Problem | 3 | Específico, com dor clara do usuário e impacto descrito |
| Users | 3 | Persona definida com contexto de uso local via API |
| Goals | 3 | Prioridades MUST/SHOULD/COULD com metas mensuráveis |
| Success | 3 | Critérios testáveis com números, timeouts e contratos |
| Scope | 3 | In/out explícito, confirmado no brainstorm e iteração |
| **Total** | **15/15** | ✅ Ready for Design |

---

## Open Questions

Nenhuma questão em aberto — ready for Design.

> **Nota para o DESIGN:** validar A-002 (acesso às fontes agregadoras) antes de escolher a estratégia de scraping/HTTP para o Fundamentals Agent.

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-05-29 | define-agent | Initial version extraída de BRAINSTORM v1.1; decisões de search tool (Tavily), workspace (temporário) e LangSmith (obrigatório) incorporadas |

---

## Next Step

**Ready for:** `/design .github/sdd/features/DEFINE_DEEP_RESEARCH_INVESTIMENTOS.md`
