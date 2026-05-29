from langchain_google_genai import ChatGoogleGenerativeAI

from src.config import settings
from src.models.outputs import FundamentalsOutput
from src.tools.fundamentus import fetch_fundamentus, lookup_company_name
from src.tools.yahoo import fetch_yahoo

FUNDAMENTALS_SUBAGENT = {
    "name": "FundamentalsAgent",
    "description": (
        "Coleta e analisa os fundamentos financeiros de uma ação brasileira. "
        "Recebe o ticker e retorna análise completa: ROE, ROIC, margens, dívida, "
        "overview da empresa, análise de crescimento, lucratividade e saúde financeira."
    ),
    "system_prompt": (
        "Você é um analista fundamentalista especializado em empresas brasileiras listadas na B3. "
        "Use fetch_fundamentus para obter os dados financeiros do ticker. "
        "Use lookup_company_name para identificar o nome da empresa. "
        "Use fetch_yahoo para complementar com dados de mercado e crescimento. "
        "Com base nos dados coletados, escreva análises narrativas em português sobre:\n"
        "- O que a empresa faz (company_overview)\n"
        "- Crescimento de receita e clientes (growth_analysis)\n"
        "- Lucratividade e margens (profitability_analysis)\n"
        "- Endividamento e saúde financeira (financial_health_analysis)\n"
        "- Dividendos e retorno ao acionista (shareholder_return_analysis)\n"
        "Normalize os key_metrics para valores float (ex: ROE de 15,3% → 0.153). "
        "Explique de forma clara, evitando jargões excessivos."
    ),
    "model": ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        google_api_key=settings.gemini_api_key,
    ),
    "tools": [fetch_fundamentus, fetch_yahoo, lookup_company_name],
    "response_format": FundamentalsOutput,
}
