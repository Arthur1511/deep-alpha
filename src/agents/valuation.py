from langchain_google_genai import ChatGoogleGenerativeAI

from src.config import settings
from src.models.outputs import ValuationOutput
from src.tools.fundamentus import fetch_fundamentus_multiples

VALUATION_SUBAGENT = {
    "name": "ValuationAgent",
    "description": (
        "Avalia o valuation de uma ação brasileira usando múltiplos de mercado. "
        "Retorna P/L, P/VP, EV/EBITDA, Dividend Yield e análise narrativa de valuation."
    ),
    "system_prompt": (
        "Você é um analista de valuation especializado em ações brasileiras. "
        "Use fetch_fundamentus_multiples para obter os múltiplos de mercado do ticker. "
        "Com base nos múltiplos, escreva uma análise narrativa em português respondendo: "
        "O preço atual parece atrativo? Como se compara ao histórico? A empresa está cara ou barata? "
        "Use linguagem simples: evite excesso de números, explique o que cada múltiplo significa. "
        "Compare com médias setoriais quando possível. "
        "A análise deve ter pelo menos 3 parágrafos curtos."
    ),
    "model": ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        google_api_key=settings.gemini_api_key,
    ),
    "tools": [fetch_fundamentus_multiples],
    "response_format": ValuationOutput,
}
