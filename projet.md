# Projeto: Deep Research Agent para Investimentos

## Objetivo

Construir uma aplicação pessoal de IA para análise de investimentos capaz de gerar relatórios aprofundados, auxiliar decisões de aporte e analisar ativos e carteira de forma semelhante a ferramentas de Deep Research.

A aplicação será utilizada principalmente para:

* Análise de ações brasileiras
* Avaliação de oportunidades de compra
* Geração de relatórios executivos
* Apoio à tomada de decisão para investimentos de longo prazo

O foco não é trading, mas sim investimentos de longo prazo, crescimento patrimonial e geração de renda.

---

# Decisões já tomadas

## Escopo do MVP

### Fase 1 (MVP)

Suportar exclusivamente ações brasileiras.

Funcionalidades:

* Deep Research sobre uma empresa
* Análise fundamentalista
* Análise de resultados trimestrais
* Análise de notícias recentes
* Identificação de riscos
* Construção da tese de investimento
* Geração de relatório executivo
* Score consolidado da análise

Exemplos de ativos:

* VALE3
* PETR4
* ITUB4
* WEGE3
* BBAS3
* BBDC4

---

## Evolução planejada

### Fase 2

Adicionar FIIs:

* Dividend Yield
* P/VP
* Vacância
* Gestão
* Segmentação
* Diversificação

### Fase 3

Adicionar ETFs:

* ETFs brasileiros
* ETFs internacionais
* Composição
* Taxa de administração
* Exposição geográfica
* Tracking error

### Fase 4

Análise integrada da carteira:

* Ações
* FIIs
* ETFs

---

## Arquitetura Geral

A solução seguirá o conceito de Deep Research Agent com múltiplos subagentes especializados.

Fluxo:

Usuário → Supervisor → Subagentes Paralelos → Síntese → Relatório

---

## Framework Principal

Escolha atual:

* Deep Agents (LangChain)

Motivos:

* Subagents nativos
* Contexto isolado
* Fresh start
* Execução paralela
* Gerenciamento automático de contexto
* Workspace compartilhado
* Construído sobre LangGraph

---

## Estratégia de Controle

Não utilizar um agente completamente livre.

O Supervisor Agent seguirá um pipeline obrigatório.

Fluxo padrão:

1. Fundamentos
2. Resultados Trimestrais
3. Notícias
4. Riscos
5. Valuation
6. Síntese Final

Os subagentes possuem autonomia apenas dentro de sua especialidade.

---

## Modelo LLM

Escolha inicial:

* Gemini 2.5 Flash

Motivos:

* Excelente tier gratuito
* Grande janela de contexto
* Baixo custo
* Boa capacidade de análise documental

Fallbacks potenciais:

* Groq
* OpenRouter

---

## Hospedagem

Decisão inicial:

Execução local.

Motivos:

* Custo zero
* Uso esporádico
* Maior simplicidade operacional

Evolução futura:

* Docker
* VPS
* FastAPI
* PostgreSQL

---

## Observabilidade

Ferramenta considerada:

* LangSmith

Objetivos:

* Debug dos agentes
* Avaliação de prompts
* Avaliação de relatórios
* Rastreamento das execuções

---

## Estratégia dos Subagentes

Cada subagente terá:

* Contexto isolado
* Ferramentas próprias
* Fresh start
* Saída estruturada

Preferencialmente utilizando Pydantic.

---

## Papel do LLM

O LLM não será responsável por cálculos financeiros.

Os cálculos serão realizados em Python.

Exemplos:

* Scores
* Rankings
* Indicadores
* Valuation
* Balanceamento de carteira

Responsabilidades do LLM:

* Pesquisa
* Interpretação
* Consolidação
* Explicação
* Geração de relatórios

---

## Estrutura Inicial de Agentes

### Supervisor Agent

Responsável por:

* Planejamento
* Coordenação
* Delegação das tarefas

### Fundamentals Agent

Responsável por:

* Indicadores fundamentalistas
* Demonstrações financeiras
* Histórico da empresa

### Earnings Agent

Responsável por:

* Resultados trimestrais
* Releases
* Conference calls
* Guidance

### News Agent

Responsável por:

* Notícias recentes
* Fatos relevantes
* Eventos corporativos

### Risk Agent

Responsável por:

* Riscos do negócio
* Riscos setoriais
* Riscos macroeconômicos

### Valuation Agent

Responsável por:

* Comparáveis
* Métricas históricas
* Avaliação relativa

### Investment Synthesizer

Responsável por:

* Tese de investimento
* Consolidação dos resultados
* Relatório final
* Recomendação

---

## Estratégia de Pesquisa

Arquitetura em duas camadas.

### Camada 1 — Fact Gathering

Objetivo:

Coletar fatos verificáveis.

Exemplos:

* Indicadores financeiros
* Notícias
* Resultados
* Eventos corporativos

Sem emitir opinião.

### Camada 2 — Investment Reasoning

Objetivo:

Construir a análise.

Exemplos:

* Tese de investimento
* Riscos
* Catalisadores
* Oportunidades
* Conclusões

---

# Questões em Aberto

## Fontes de Dados

Definir quais fontes serão utilizadas.

Possibilidades:

* Fundamentus
* Status Invest
* Yahoo Finance
* B3
* CVM
* Relações com Investidores (RI)
* APIs financeiras

---

## Ferramenta de Busca

Ainda não definida.

Possibilidades:

* Tavily
* Exa
* Serper

---

## Persistência

Ainda não definida.

Possibilidades:

* Sem persistência inicialmente
* PostgreSQL
* PostgreSQL + pgvector

---

## Workspace do Deep Agent

Definir estratégia de armazenamento intermediário.

Possibilidades:

* Diretório por execução
* Diretório por ativo
* Histórico completo

---

## Interface

Ainda não definida.

Possibilidades:

* CLI
* Streamlit
* FastAPI + Frontend
* Interface de chat

---

## Formato dos Relatórios

Ainda não definido.

Possibilidades:

* Markdown
* PDF
* HTML

Estrutura candidata:

* Resumo Executivo
* Visão Geral da Empresa
* Fundamentos
* Resultados
* Notícias
* Riscos
* Valuation
* Tese de Investimento
* Score Final

---

## Sistema de Score

Ainda precisa ser projetado.

Possíveis dimensões:

* Valuation
* Qualidade
* Crescimento
* Eficiência
* Endividamento
* Dividendos
* Riscos
* Governança

---

## Carteira de Investimentos

Ainda não definido se fará parte do MVP.

Possíveis funcionalidades futuras:

* Upload da carteira
* Sugestão de aportes
* Diversificação
* Controle de concentração
* Rebalanceamento

---

## RAG

Ainda não definido.

Possibilidades:

* Sem RAG inicialmente
* RAG para releases trimestrais
* RAG para fatos relevantes
* RAG para histórico de análises

---

## Memória

Ainda não definida.

Possibilidades:

* Sem memória
* Histórico de análises
* Preferências do investidor
* Evolução das teses ao longo do tempo

---

# Roadmap Inicial

## Sprint 1

* Deep Agents configurado
* Fundamentals Agent
* Earnings Agent
* News Agent
* Investment Synthesizer
* Relatório em Markdown

## Sprint 2

* Risk Agent
* Valuation Agent
* Score quantitativo
* Exportação para PDF

## Sprint 3

* Suporte a FIIs

## Sprint 4

* Suporte a ETFs

## Sprint 5

* Análise integrada de carteira
* Recomendações de aporte
* Balanceamento entre classes de ativos
