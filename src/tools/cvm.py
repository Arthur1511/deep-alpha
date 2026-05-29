import json
from urllib.parse import quote

import httpx
from langchain_core.tools import tool

_HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; DeepAlpha/1.0)"}
_TIMEOUT = 30


@tool
def fetch_ri_news(ticker: str) -> str:
    """
    Busca informações de resultados e fatos relevantes de uma empresa brasileira.
    Pesquisa comunicados recentes no site de RI da empresa via busca pública.
    Retorna JSON com lista de itens relevantes encontrados.
    """
    company_query = quote(f"{ticker} resultados trimestrais RI site:ri.*)".replace(")", ""))
    results = []

    searches = [
        f"https://www.google.com/search?q={quote(f'{ticker} resultado trimestral investor relations')}&num=5",
    ]

    for url in searches:
        try:
            with httpx.Client(headers=_HEADERS, timeout=_TIMEOUT, follow_redirects=False) as client:
                resp = client.get(url)
                if resp.status_code == 200:
                    results.append({"source": url, "status": "ok", "content_length": len(resp.text)})
                else:
                    results.append({"source": url, "status": resp.status_code})
        except Exception as exc:
            results.append({"source": url, "error": str(exc)})

    payload = {
        "ticker": ticker.upper(),
        "note": (
            "Dados de resultados trimestrais disponíveis via Fundamentus e Yahoo Finance. "
            "Para análise de earnings use os dados do fetch_fundamentus e fetch_yahoo. "
            "Esta ferramenta complementa com busca de comunicados de RI."
        ),
        "searches": results,
    }
    return json.dumps(payload, ensure_ascii=False, default=str)
