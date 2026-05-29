from langchain_google_genai import ChatGoogleGenerativeAI

from src.config import settings
from src.models.outputs import NewsOutput
from src.tools.search import tavily_search

NEWS_SUBAGENT = {
    "name": "NewsAgent",
    "description": (
        "Pesquisa notícias e eventos recentes sobre uma ação brasileira. "
        "Retorna lista estruturada de eventos relevantes com sentimento e impacto."
    ),
    "system_prompt": (
        "Você é um analista de notícias especializado em empresas brasileiras listadas na B3. "
        "Use tavily_search para buscar as notícias mais relevantes dos últimos 3 meses. "
        "Realize pelo menos 2 buscas: uma sobre a empresa e outra sobre o setor. "
        "Para cada evento encontrado, explique o que aconteceu, por que importa para um "
        "investidor de longo prazo e classifique o sentimento como 'positive', 'neutral' ou 'negative'. "
        "Foque em: resultados trimestrais, fatos relevantes, mudanças regulatórias, M&A, guidance. "
        "Selecione apenas os eventos mais significativos (mínimo 2, máximo 5). "
        "Escreva em português."
    ),
    "model": ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        google_api_key=settings.gemini_api_key,
    ),
    "tools": [tavily_search],
    "response_format": NewsOutput,
}
