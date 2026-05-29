import json
from io import StringIO

import pandas as pd
import requests
from bs4 import BeautifulSoup
from langchain_core.tools import tool

_FUNDAMENTUS_BASE = "http://www.fundamentus.com.br/detalhes.php"
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/58.0.3029.110 Safari/537.3"
    )
}


def _get_html(ticker: str) -> bytes:
    url = f"{_FUNDAMENTUS_BASE}?papel={ticker.upper()}"
    r = requests.get(url, headers=_HEADERS, timeout=30)
    r.encoding = "utf-8"
    if r.status_code != 200:
        raise RuntimeError(f"Fundamentus retornou HTTP {r.status_code} para ticker {ticker}")
    return r.content


def _parse_to_dict(html: bytes) -> dict:
    """
    Parse das tabelas HTML do Fundamentus em um dict chave→valor.
    Remove '?' antes do parse — quirk específico do Fundamentus.
    """
    soup = BeautifulSoup(html, features="lxml")
    tables = soup.find_all("table")
    if not tables:
        raise ValueError("Nenhuma tabela encontrada na página do Fundamentus.")

    dfs = pd.read_html(
        StringIO(str(tables).replace("?", "")),
        decimal=",",
        thousands=".",
    )
    df = pd.concat(dfs, ignore_index=True)

    result: dict = {}
    for i in range(0, df.shape[1], 2):
        keys = df.iloc[:, i]
        values = df.iloc[:, i + 1] if i + 1 < df.shape[1] else [None] * len(keys)
        for k, v in zip(keys, values):
            if pd.notna(k) and pd.notna(v):
                result[str(k).strip()] = v
    return result


@tool
def fetch_fundamentus(ticker: str) -> str:
    """
    Busca indicadores fundamentalistas do ticker na B3 via Fundamentus.
    Retorna JSON com ROE, ROIC, margens, dívida, P/L, EV/EBITDA e demais indicadores.
    Use para coletar fundamentos financeiros completos de uma ação.
    """
    data = _parse_to_dict(_get_html(ticker))
    return json.dumps(data, ensure_ascii=False, default=str)


@tool
def fetch_fundamentus_multiples(ticker: str) -> str:
    """
    Busca apenas os múltiplos de valuation do ticker (P/L, P/VP, EV/EBITDA,
    Dividend Yield, PSR) via Fundamentus. Use para análise de valuation.
    """
    data = _parse_to_dict(_get_html(ticker))
    multiple_keys = {"P/L", "P/VP", "EV/EBITDA", "EV/EBIT", "PSR", "Div. Yield", "P/Ativos", "P/Cap. Giro"}
    multiples = {k: v for k, v in data.items() if k in multiple_keys}
    return json.dumps(multiples, ensure_ascii=False, default=str)


@tool
def lookup_company_name(ticker: str) -> str:
    """
    Busca o nome da empresa e razão social para um ticker B3 via Fundamentus.
    Retorna JSON com 'nome' e 'razao_social'. Use para enriquecer o relatório.
    """
    r = requests.get(_FUNDAMENTUS_BASE, headers=_HEADERS, timeout=30)
    r.encoding = "utf-8"
    soup = BeautifulSoup(r.text, "lxml")
    table = soup.find("table", {"id": "test1", "class": "resultado"})
    if table is None:
        return json.dumps({"nome": ticker, "razao_social": ""})

    for row in table.find_all("tr")[1:]:
        cells = row.find_all("td")
        if len(cells) >= 3 and cells[0].text.strip().upper() == ticker.upper():
            return json.dumps(
                {
                    "codigo": cells[0].text.strip(),
                    "nome": cells[1].text.strip(),
                    "razao_social": cells[2].text.strip(),
                },
                ensure_ascii=False,
            )

    return json.dumps({"nome": ticker, "razao_social": ""})
