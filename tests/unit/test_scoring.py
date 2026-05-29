import pytest

from src.models.outputs import FundamentalsOutput, KeyMetrics, ScoreOutput, ValuationOutput
from src.scoring.calculator import ScoreCalculator


@pytest.fixture
def calculator() -> ScoreCalculator:
    return ScoreCalculator()


def test_calculate_returns_score_output(calculator, sample_fundamentals, sample_valuation):
    result = calculator.calculate(sample_fundamentals, sample_valuation)
    assert result.overall >= 0
    assert result.overall <= 10


def test_overall_is_weighted_average(calculator, sample_fundamentals, sample_valuation):
    result = calculator.calculate(sample_fundamentals, sample_valuation)
    expected = (
        result.business_quality.score * 0.25
        + result.financial_health.score * 0.20
        + result.growth.score * 0.20
        + result.valuation.score * 0.20
        + result.risks.score * 0.10
        + result.governance.score * 0.05
    )
    assert abs(result.overall - round(expected, 1)) < 0.01


def test_high_roe_boosts_business_quality(calculator):
    metrics = KeyMetrics(roe=0.25, roic=0.18, net_margin=0.20)
    fundamentals = FundamentalsOutput(
        company_name="Test",
        key_metrics=metrics,
        company_overview="x",
        growth_analysis="x",
        profitability_analysis="x",
        financial_health_analysis="x",
        shareholder_return_analysis="x",
    )
    valuation = ValuationOutput(multiples={}, valuation_analysis="x")
    result = calculator.calculate(fundamentals, valuation)
    assert result.business_quality.score >= 9.0


def test_low_roe_does_not_boost_quality(calculator):
    metrics = KeyMetrics(roe=0.05, roic=0.05, net_margin=0.02)
    fundamentals = FundamentalsOutput(
        company_name="Test",
        key_metrics=metrics,
        company_overview="x",
        growth_analysis="x",
        profitability_analysis="x",
        financial_health_analysis="x",
        shareholder_return_analysis="x",
    )
    valuation = ValuationOutput(multiples={}, valuation_analysis="x")
    result = calculator.calculate(fundamentals, valuation)
    assert result.business_quality.score <= 5.0


def test_net_cash_boosts_financial_health(calculator):
    metrics = KeyMetrics(net_debt_ebitda=-1.0, current_ratio=2.5)
    fundamentals = FundamentalsOutput(
        company_name="Test",
        key_metrics=metrics,
        company_overview="x",
        growth_analysis="x",
        profitability_analysis="x",
        financial_health_analysis="x",
        shareholder_return_analysis="x",
    )
    valuation = ValuationOutput(multiples={}, valuation_analysis="x")
    result = calculator.calculate(fundamentals, valuation)
    assert result.financial_health.score >= 7.0


def test_high_leverage_penalizes_risks(calculator):
    metrics = KeyMetrics(net_debt_ebitda=4.5, current_ratio=0.7, net_margin=-0.05)
    fundamentals = FundamentalsOutput(
        company_name="Test",
        key_metrics=metrics,
        company_overview="x",
        growth_analysis="x",
        profitability_analysis="x",
        financial_health_analysis="x",
        shareholder_return_analysis="x",
    )
    valuation = ValuationOutput(multiples={}, valuation_analysis="x")
    result = calculator.calculate(fundamentals, valuation)
    assert result.risks.score < 5.0


def test_attractive_pe_boosts_valuation(calculator):
    metrics = KeyMetrics()
    fundamentals = FundamentalsOutput(
        company_name="Test",
        key_metrics=metrics,
        company_overview="x",
        growth_analysis="x",
        profitability_analysis="x",
        financial_health_analysis="x",
        shareholder_return_analysis="x",
    )
    valuation = ValuationOutput(multiples={"P/L": "7,5"}, valuation_analysis="x")
    result = calculator.calculate(fundamentals, valuation)
    assert result.valuation.score >= 6.0


def test_score_comments_not_empty(calculator, sample_fundamentals, sample_valuation):
    result = calculator.calculate(sample_fundamentals, sample_valuation)
    assert result.business_quality.comment != ""
    assert result.financial_health.comment != ""
    assert result.growth.comment != ""
