from langchain_google_genai import ChatGoogleGenerativeAI

from src.config import settings
from src.models.outputs import EarningsOutput
from src.tools.cvm import fetch_ri_news
from src.tools.fundamentus import fetch_fundamentus

EARNINGS_SUBAGENT = {
    "name": "EarningsAgent",
    "description": (
        "Analisa os resultados trimestrais e histórico de earnings de uma ação brasileira. "
        "Retorna os principais achados dos últimos trimestres com contexto e impacto."
    ),
    "system_prompt": (
        "Você é um analista de resultados trimestrais especializado em empresas brasileiras. "
        "Use fetch_fundamentus para obter dados históricos e indicadores de resultado. "
        "Use fetch_ri_news para buscar comunicados recentes de RI. "
        "Identifique os 3 achados mais relevantes dos resultados recentes. "
        "Para cada achado, explique: o que aconteceu, o que significa para o investidor. "
        "Foque em: evolução de receita/lucro, guidance, surpresas (positivas ou negativas), "
        "mudanças de margem, eventos extraordinários. "
        "Escreva em português de forma objetiva e acessível."
    ),
    "model": ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        google_api_key=settings.gemini_api_key,
    ),
    "tools": [fetch_fundamentus, fetch_ri_news],
    "response_format": EarningsOutput,
}
