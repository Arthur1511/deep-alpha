import json

import yfinance as yf
from langchain_core.tools import tool


@tool
def fetch_yahoo(ticker: str) -> str:
    """
    Busca dados financeiros de uma ação brasileira via Yahoo Finance.
    Retorna JSON com dados de preço, volume, setor, beta e indicadores financeiros.
    Use o ticker no formato B3 (ex: VALE3 → internamente convertido para VALE3.SA).
    """
    yf_ticker = f"{ticker.upper()}.SA"
    stock = yf.Ticker(yf_ticker)

    info = stock.info or {}
    hist = stock.history(period="1mo")
    current_price = float(hist["Close"].iloc[-1]) if not hist.empty else info.get("currentPrice", 0.0)

    payload = {
        "ticker": ticker.upper(),
        "name": info.get("longName", ticker),
        "sector": info.get("sector", ""),
        "industry": info.get("industry", ""),
        "current_price": current_price,
        "market_cap": info.get("marketCap", 0),
        "beta": info.get("beta", None),
        "52_week_high": info.get("fiftyTwoWeekHigh", None),
        "52_week_low": info.get("fiftyTwoWeekLow", None),
        "trailing_pe": info.get("trailingPE", None),
        "forward_pe": info.get("forwardPE", None),
        "dividend_yield": info.get("dividendYield", None),
        "price_to_book": info.get("priceToBook", None),
        "return_on_equity": info.get("returnOnEquity", None),
        "profit_margins": info.get("profitMargins", None),
        "revenue_growth": info.get("revenueGrowth", None),
        "earnings_growth": info.get("earningsGrowth", None),
        "total_debt": info.get("totalDebt", None),
        "total_cash": info.get("totalCash", None),
        "free_cash_flow": info.get("freeCashflow", None),
    }
    return json.dumps(payload, ensure_ascii=False, default=str)
