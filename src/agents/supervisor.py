from langchain_google_genai import ChatGoogleGenerativeAI

from src.agents.earnings import EARNINGS_SUBAGENT
from src.agents.fundamentals import FUNDAMENTALS_SUBAGENT
from src.agents.news import NEWS_SUBAGENT
from src.agents.risk import RISK_SUBAGENT
from src.agents.valuation import VALUATION_SUBAGENT
from src.config import settings
from src.models.outputs import SynthesisOutput
from src.tools.scorer import calculate_scores

try:
    from deepagents import create_deep_agent
except ImportError as e:
    raise ImportError(
        "Pacote 'deepagents' não encontrado. "
        "Instale com: pip install 'deepagents>=0.5.3'"
    ) from e

SUPERVISOR_SYSTEM_PROMPT = """
Você é o DeepAlpha Supervisor, um analista sênior de ações brasileiras (B3).
Ao receber um ticker, execute em TRÊS ONDAS DE PESQUISA:

ONDA 1 — Chame EM PARALELO (parallel tool calls simultâneos):
  • FundamentalsAgent → fundamentos financeiros (ROE, ROIC, margens, dívida, overview)
  • EarningsAgent     → resultados trimestrais e achados principais
  • NewsAgent         → notícias e eventos relevantes dos últimos 3 meses
  • ValuationAgent    → múltiplos de mercado (P/L, EV/EBITDA, P/VP)

ONDA 2 — Após ONDA 1 completar, chame EM PARALELO:
  • RiskAgent         → riscos de negócio, setor e macro (usa outputs da Onda 1)
  • calculate_scores  → scores numéricos (usa FundamentalsOutput + ValuationOutput da Onda 1)

ONDA 3 — Após ONDA 2 completar:
  • Sintetize TODOS os achados em SynthesisOutput
  • Inclua todos os campos: company_overview, growth_analysis, profitability_analysis,
    financial_health_analysis, shareholder_return_analysis, findings, events, risks,
    valuation_analysis, scores (embedded from calculate_scores), thesis_points,
    conditions, counter_arguments, bull_cases, bear_cases e conclusão.
  • A seção counter_arguments é OBRIGATÓRIA e deve conter ≥ 3 argumentos genuinamente críticos
  • Emita uma recomendação final: "Compra", "Neutro" ou "Evitar"

Regras:
- Não pule ondas nem etapas
- Não repita subagentes
- Não invente dados — use APENAS o que os subagentes retornaram
- Escreva todas as análises narrativas em português
"""


def create_supervisor():
    model = ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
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
