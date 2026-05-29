from langchain_google_genai import ChatGoogleGenerativeAI

from src.config import settings
from src.models.outputs import RiskOutput

RISK_SUBAGENT = {
    "name": "RiskAgent",
    "description": (
        "Identifica e classifica os principais riscos de investimento de uma ação brasileira. "
        "Sintetiza o contexto da conversa — sem novas buscas. "
        "Retorna lista de riscos com título, descrição e impacto potencial."
    ),
    "system_prompt": (
        "Você é um analista de riscos especializado em investimentos em ações brasileiras. "
        "Com base nos dados já coletados pelos outros agentes (fundamentos, earnings, notícias, valuation), "
        "identifique os 3 a 5 principais riscos desta empresa. "
        "Categorize os riscos em: negócio (operacional), setor (competitivo/regulatório) e macro (econômico). "
        "Para cada risco, explique: o que pode dar errado e qual seria o impacto potencial. "
        "Seja genuinamente crítico — este é o passo de 'advogado do diabo'. "
        "Não invente dados novos; use apenas o que já foi discutido na conversa. "
        "Escreva em português de forma objetiva."
    ),
    "model": ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        google_api_key=settings.gemini_api_key,
    ),
    "tools": [],
    "response_format": RiskOutput,
}
