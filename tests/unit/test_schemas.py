import pytest
from pydantic import ValidationError

from src.models.outputs import (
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
from src.models.report import AnalyzeRequest, AnalyzeResponse


def test_key_metrics_defaults():
    m = KeyMetrics()
    assert m.roe == 0.0
    assert m.net_margin == 0.0


def test_fundamentals_output_requires_company_name():
    with pytest.raises(ValidationError):
        FundamentalsOutput(
            key_metrics=KeyMetrics(),
            company_overview="x",
            growth_analysis="x",
            profitability_analysis="x",
            financial_health_analysis="x",
            shareholder_return_analysis="x",
        )


def test_score_dimension_bounds():
    with pytest.raises(ValidationError):
        ScoreDimension(score=11.0, comment="out of range")
    with pytest.raises(ValidationError):
        ScoreDimension(score=-1.0, comment="out of range")
    sd = ScoreDimension(score=5.0, comment="ok")
    assert sd.score == 5.0


def test_score_output_defaults():
    so = ScoreOutput()
    assert so.overall == 5.0
    assert so.business_quality.score == 5.0


def test_synthesis_output_lists_exact_length(sample_synthesis):
    assert len(sample_synthesis.positive_points) == 3
    assert len(sample_synthesis.attention_points) == 3
    assert len(sample_synthesis.thesis_points) == 3
    assert len(sample_synthesis.conditions) == 3
    assert len(sample_synthesis.counter_arguments) == 3
    assert len(sample_synthesis.bull_cases) == 3
    assert len(sample_synthesis.bear_cases) == 3


def test_synthesis_recommendation_valid(sample_synthesis):
    assert sample_synthesis.recommendation in ("Compra", "Neutro", "Evitar")


def test_synthesis_conviction_valid(sample_synthesis):
    assert sample_synthesis.conviction_level in ("Alta", "Média", "Baixa")


def test_news_event_sentiment_valid():
    ev = NewsEvent(what_happened="x", why_it_matters="y", sentiment="positive")
    assert ev.sentiment == "positive"
    with pytest.raises(ValidationError):
        NewsEvent(what_happened="x", why_it_matters="y", sentiment="very_positive")


def test_risk_output_min_3_risks():
    with pytest.raises(ValidationError):
        RiskOutput(
            risks=[Risk(title="r1", description="d1", potential_impact="i1")],
            risk_summary="only one risk",
        )


def test_earnings_output_min_3_findings():
    with pytest.raises(ValidationError):
        EarningsOutput(
            findings=[Finding(title="f1", description="d1")],
            quarterly_summary="only one finding",
        )


def test_analyze_request_schema():
    req = AnalyzeRequest(ticker="VALE3")
    assert req.ticker == "VALE3"


def test_analyze_response_schema():
    resp = AnalyzeResponse(ticker="VALE3", report="# Report")
    assert resp.ticker == "VALE3"
    assert resp.report == "# Report"
