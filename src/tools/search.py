import json

from langchain_core.tools import tool
from tavily import TavilyClient

from src.config import settings

_client = TavilyClient(api_key=settings.tavily_api_key)


@tool
def tavily_search(query: str, max_results: int = 5) -> str:
    """
    Pesquisa notícias e informações na web sobre empresas brasileiras.
    Retorna JSON com lista de resultados contendo título, URL e conteúdo relevante.
    Use para buscar notícias recentes, fatos relevantes e análises de mercado.
    """
    response = _client.search(query=query, max_results=max_results)
    results = [
        {
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "content": r.get("content", ""),
            "score": r.get("score", 0.0),
        }
        for r in response.get("results", [])
    ]
    return json.dumps(results, ensure_ascii=False)
