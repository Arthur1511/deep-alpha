# BRAINSTORM: Deep Research Agent para Investimentos

> Exploratory session to clarify intent and approach before requirements capture

## Metadata

| Attribute | Value |
|-----------|-------|
| **Feature** | DEEP_RESEARCH_INVESTIMENTOS |
| **Date** | 2026-05-29 |
| **Author** | brainstorm-agent |
| **Status** | Ready for Define |
| **Version** | 1.1 |

---

## Initial Idea

**Raw Input:** Construir um agente de deep research para investimentos de longo prazo, iniciando com acoes brasileiras e relatorio executivo.

**Context Gathered:**
- O documento `projet.md` ja define escopo em fases e pipeline de analise com supervisor e subagentes.
- O MVP deve focar em 1 ticker por execucao, com saida de alto valor para tomada de decisao de longo prazo.
- Decisao de uso principal para o MVP: API FastAPI sem interface.

**Technical Context Observed (for Define):**

| Aspect | Observation | Implication |
|--------|-------------|-------------|
| Likely Location | Projeto ainda sem codigo-fonte | DEFINE deve fixar estrutura inicial (`src/`, `app/` ou equivalente) |
| Relevant KB Domains | agentes, LLM orchestration, investment analysis | Fluxo com supervisor + subagentes precisa contratos claros |
| IaC Patterns | N/A no estado atual | Infra pode ficar fora do MVP inicial |

---

## Iteration Update (2026-05-29)

**Change Type:** Additive (low impact)

**Change Applied:** incorporado `templates/report.md` como template oficial do relatorio final por ticker no MVP.

**Why:** reduzir ambiguidade de saida e transformar o relatorio em contrato estruturado para o pipeline do supervisor.

**Downstream Impact (Cascade):**
- DEFINE: deve explicitar o template como requisito funcional de output.
- DESIGN: deve mapear placeholders do template para saídas dos subagentes e validacao de campos obrigatorios.

---

## Discovery Questions & Answers

| # | Question | Answer | Impact |
|---|----------|--------|--------|
| 1 | Qual resultado do MVP priorizar? | Relatorio completo de uma acao | Foco em profundidade para 1 ticker, nao em cobertura multipla |
| 2 | Qual forma principal de uso no MVP? | API FastAPI sem interface | Define boundary tecnica backend-first |
| 3 | Qual prioridade de fontes de dados? | Mix oficial + agregadores | Balanceia confiabilidade com velocidade de entrega |
| 4 | Qual criterio de sucesso minimo? | Relatorio util e consistente para 1 ticker por execucao | Meta mensuravel para aceite do MVP |

---

## Sample Data Inventory

| Type | Location | Count | Notes |
|------|----------|-------|-------|
| Input files | N/A | 0 | Ainda nao disponivel |
| Output examples | `templates/report.md` | 1 | Template oficial de saida do relatorio por ticker |
| Ground truth | N/A | 0 | Ainda nao disponivel |
| Related code | `projet.md` | 1 | Fonte de decisoes de produto e arquitetura |

**How samples will be used:**

- Quando disponiveis, exemplos de relatorio servirao como contrato de saida.
- Ground truth futuro servira para calibracao de score e avaliacao.
- O template `templates/report.md` ja deve ser usado como contrato base de formato e secoes obrigatorias.

---

## Approaches Explored

### Approach A: API Orchestrated DeepAgent Pipeline ⭐ Recommended

**Description:** FastAPI expõe endpoint para 1 ticker; supervisor executa pipeline fixo com subagentes especializados e produz relatorio markdown estruturado.

**Pros:**
- Alinhada com decisoes atuais de produto e arquitetura.
- Entrega valor rapido com escopo claro de MVP.
- Facilita evolucao futura para score multiplo, FIIs/ETFs e UI.

**Cons:**
- Menor flexibilidade inicial de exploracao livre.
- Qualidade depende de bons contratos de entrada/saida por etapa.

**Why Recommended:** Maximiza tempo-valor com risco controlado, respeitando o escopo confirmado (API + 1 ticker + relatorio consistente).

---

### Approach B: Data-First Foundation Before Analysis

**Description:** Construir primeiro uma camada robusta de coleta/normalizacao/persistencia e adiar orquestracao de analise profunda.

**Pros:**
- Base de dados mais solida para escalar depois.
- Menor retrabalho em integracoes futuras.

**Cons:**
- Adia entrega do valor principal (relatorio profundo).
- Maior tempo ate primeira validacao com usuario final.

---

### Approach C: Conversational-First Experience

**Description:** Priorizar interface de chat e analise incremental antes do relatorio formal profundo.

**Pros:**
- Experiencia interativa rapida.
- Bom para exploracao inicial.

**Cons:**
- Pode comprometer consistencia e profundidade do output.
- Desalinhada com objetivo principal do MVP definido.

---

## Selected Approach

| Attribute | Value |
|-----------|-------|
| **Chosen** | Approach A |
| **User Confirmation** | 2026-05-29 |
| **Reasoning** | Usuario confirmou "Abordagem A utilizando o LangChain DeepAgent", com API FastAPI e pipeline rigido |

---

## Key Decisions Made

| # | Decision | Rationale | Alternative Rejected |
|---|----------|-----------|----------------------|
| 1 | MVP orientado a relatorio completo de 1 ticker | Entrega valor direto para decisao de longo prazo | Score multiplo de tickers no MVP |
| 2 | Interface inicial via FastAPI sem UI | Simplifica entrega e reduz escopo | Streamlit/chat no MVP |
| 3 | Fontes em mix oficial + agregadores | Melhor compromisso entre confiabilidade e velocidade | Apenas oficial ou apenas agregadores |
| 4 | Pipeline do supervisor permanece rigido | Garante rastreabilidade e consistencia | Fluxo totalmente livre/autonomo |

---

## Features Removed (YAGNI)

| Feature Suggested | Reason Removed | Can Add Later? |
|-------------------|----------------|----------------|
| FIIs e ETFs no MVP | Escopo inicial e somente acoes brasileiras | Yes |
| Analise de carteira no MVP | Aumenta complexidade e dependencias | Yes |
| RAG no MVP | Requer base documental e estrategia de indexacao | Yes |
| Memoria de usuario no MVP | Nao essencial para primeira entrega de valor | Yes |
| UI (Streamlit/chat/frontend) no MVP | API-first reduz tempo de entrega | Yes |

---

## Incremental Validations

| Section | Presented | User Feedback | Adjusted? |
|---------|-----------|---------------|-----------|
| Arquitetura/pipeline do supervisor | ✅ | "Sim, alinhado" | No |
| Escopo YAGNI do MVP | ✅ | "Sim, adiar tudo isso no MVP" | No |

---

## Suggested Requirements for /define

Based on this brainstorm session, the following should be captured in the DEFINE phase:

### Problem Statement (Draft)
Criar um backend de analise profunda de acoes brasileiras que gere relatorio executivo consistente por ticker, apoiando decisoes de investimento de longo prazo.

### Target Users (Draft)
| User | Pain Point |
|------|------------|
| Investidor pessoa fisica | Tempo alto para consolidar fundamentos, noticias, riscos e tese de forma estruturada |

### Success Criteria (Draft)
- [ ] Endpoint da API gera relatorio executivo consistente para 1 ticker por execucao.
- [ ] Pipeline obrigatorio e rastreavel executa etapas: fundamentos, trimestral, noticias, riscos, valuation e sintese.
- [ ] Relatorio final segue estrutura padrao definida.
- [ ] Relatorio final preenche secoes obrigatorias do template, incluindo "Contraponto a Tese", "Avaliacao por Criterio" e "Resumo em 30 Segundos".

### Constraints Identified
- Escopo MVP restrito a acoes brasileiras.
- Sem UI no MVP (API-first).
- Fontes de dados em mix oficial + agregadores.

### Out of Scope (Confirmed)
- FIIs, ETFs e analise de carteira no MVP.
- RAG e memoria persistente no MVP.

### Report Output Contract (Draft for DEFINE)
- Formato de saida principal: markdown estruturado.
- Template base obrigatorio: `templates/report.md`.
- O pipeline deve preencher placeholders essenciais (resumo executivo, achados, riscos, valuation, tese, contraponto, conclusao).
- A secao de contraponto e obrigatoria para mitigar vies de confirmacao.

---

## Session Summary

| Metric | Value |
|--------|-------|
| Questions Asked | 5 |
| Approaches Explored | 3 |
| Features Removed (YAGNI) | 5 |
| Validations Completed | 2 |
| Duration | Sessao curta (iterativa) |

---

## Next Step

**Ready for:** `/define .github/sdd/features/BRAINSTORM_DEEP_RESEARCH_INVESTIMENTOS.md`

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-05-29 | brainstorm-agent | Initial brainstorm document |
| 1.1 | 2026-05-29 | iterate-agent | Added `templates/report.md` as MVP output contract and documented cascade impacts for DEFINE/DESIGN |
