import os

os.environ.setdefault("GEMINI_API_KEY", "test-gemini-key")
os.environ.setdefault("TAVILY_API_KEY", "test-tavily-key")
os.environ.setdefault("LANGSMITH_API_KEY", "test-langsmith-key")

import pytest  # noqa: E402

from src.models.outputs import (  # noqa: E402
    EarningsOutput,
    Finding,
    FundamentalsOutput,
    KeyMetrics,
    NewsEvent,
    NewsOutput,
    Risk,
    RiskOutput,
    ScoreDimension,
    ScoreOutput,
    SynthesisOutput,
    ValuationOutput,
)


@pytest.fixture
def sample_key_metrics() -> KeyMetrics:
    return KeyMetrics(
        roe=0.22,
        roic=0.15,
        net_margin=0.18,
        gross_margin=0.35,
        ebitda_margin=0.30,
        revenue_growth_yoy=0.12,
        net_debt_ebitda=1.2,
        current_ratio=2.0,
        payout_ratio=0.40,
    )


@pytest.fixture
def sample_fundamentals(sample_key_metrics) -> FundamentalsOutput:
    return FundamentalsOutput(
        company_name="Vale S.A.",
        key_metrics=sample_key_metrics,
        company_overview="A Vale é uma mineradora global...",
        growth_analysis="Receita cresceu 12% no último ano...",
        profitability_analysis="Margens sólidas com ROE de 22%...",
        financial_health_analysis="Dívida controlada em 1.2× EBITDA...",
        shareholder_return_analysis="Dividend yield de 8% nos últimos 12 meses...",
    )


@pytest.fixture
def sample_valuation() -> ValuationOutput:
    return ValuationOutput(
        multiples={"P/L": "5,2", "P/VP": "1,8", "EV/EBITDA": "3,4", "Div. Yield": "8,5%"},
        valuation_analysis="A ação negocia com P/L de 5,2×, abaixo da média histórica...",
    )


@pytest.fixture
def sample_scores() -> ScoreOutput:
    return ScoreOutput(
        business_quality=ScoreDimension(score=8.0, comment="ROE forte; ROIC sólido"),
        financial_health=ScoreDimension(score=7.5, comment="Dívida controlada"),
        growth=ScoreDimension(score=6.5, comment="Crescimento moderado"),
        valuation=ScoreDimension(score=8.0, comment="P/L atrativo"),
        risks=ScoreDimension(score=7.0, comment="Riscos dentro do normal"),
        governance=ScoreDimension(score=7.0, comment="Payout saudável"),
        overall=7.4,
    )


@pytest.fixture
def sample_synthesis(sample_scores) -> SynthesisOutput:
    return SynthesisOutput(
        company_name="Vale S.A.",
        one_sentence_summary="Vale é uma mineradora global com valuation atrativo e forte geração de caixa.",
        positive_points=["ROE de 22% acima da média setorial", "Geração de caixa consistente", "P/L de 5×"],
        attention_points=["Exposição a commodities", "Risco regulatório Brasil", "Ciclicidade do minério"],
        company_overview="A Vale é uma das maiores mineradoras do mundo...",
        growth_analysis="Receita cresceu 12% impulsionada por volumes maiores de minério...",
        profitability_analysis="Margens EBITDA de 30% mostram eficiência operacional...",
        financial_health_analysis="Dívida líquida/EBITDA de 1,2× com sólida posição de caixa...",
        shareholder_return_analysis="Dividend yield de 8,5% representa retorno significativo...",
        findings=[
            Finding(title="Resultado 3T forte", description="EBITDA ajustado cresceu 15% vs 3T anterior."),
            Finding(title="Guidance mantido", description="Empresa manteve guidance de produção para 2025."),
            Finding(title="Redução de dívida", description="Dívida líquida caiu R$5bi no trimestre."),
        ],
        events=[
            NewsEvent(what_happened="Vale reportou resultado 3T acima do esperado", why_it_matters="Mostra resiliência operacional", sentiment="positive"),
            NewsEvent(what_happened="Incerteza sobre política de dividendos para 2026", why_it_matters="Pode reduzir yield esperado", sentiment="neutral"),
        ],
        risks=[
            Risk(title="Queda no preço do minério", description="Preços de minério são voláteis e afetam receita diretamente", potential_impact="Redução de 30% na receita em cenário de queda prolongada"),
            Risk(title="Risco regulatório/ambiental", description="Histórico de incidentes ambientais eleva risco regulatório", potential_impact="Multas e restrições operacionais"),
            Risk(title="Câmbio USD/BRL", description="Receita em dólar vs custos em reais cria exposição cambial", potential_impact="Volatilidade de margens com apreciação do real"),
        ],
        valuation_analysis="A ação negocia a P/L de 5,2×, significativamente abaixo da média histórica...",
        scores=sample_scores,
        thesis_points=["Valuation atrativo para mineradora de classe mundial", "Dividendos elevados sustentáveis", "Liderança global em minério de ferro"],
        conditions=["Preço do minério acima de USD 90/t", "Câmbio BRL/USD favorável", "Sem novos incidentes ambientais"],
        counter_arguments=["Setor commodity puro sem pricing power", "Histórico de destruição de valor em capex", "Competição crescente de mineradoras australianas"],
        bull_cases=["Aceleração de infraestrutura na China", "Novo ciclo de minério de ferro", "Recompra agressiva de ações"],
        bear_cases=["Recessão chinesa reduz demanda de aço", "Nova regulamentação ambiental severa", "Queda estrutural do minério de ferro"],
        buy_decision="Sim, para investidores de longo prazo com tolerância a ciclos de commodity.",
        investor_profile="Investidor de longo prazo (5+ anos) com tolerância a volatilidade de commodities.",
        conviction_level="Média",
        conviction_reasoning="Valuation atrativo mas ciclicidade do negócio limita convicção.",
        thirty_second_summary="Vale é uma mineradora global com P/L de 5×, ROE de 22% e dividend yield de 8%. Valuation atrativo mas exposição a ciclos de commodity exige horizonte longo.",
        recommendation="Compra",
    )
