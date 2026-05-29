from typing import Literal

from pydantic import BaseModel, Field


class KeyMetrics(BaseModel):
    roe: float = 0.0
    roic: float = 0.0
    net_margin: float = 0.0
    gross_margin: float = 0.0
    ebitda_margin: float = 0.0
    revenue_growth_yoy: float = 0.0
    net_debt_ebitda: float = 0.0
    current_ratio: float = 0.0
    payout_ratio: float = 0.0


class FundamentalsOutput(BaseModel):
    company_name: str
    key_metrics: KeyMetrics = Field(default_factory=KeyMetrics)
    company_overview: str
    growth_analysis: str
    profitability_analysis: str
    financial_health_analysis: str
    shareholder_return_analysis: str


class Finding(BaseModel):
    title: str
    description: str


class EarningsOutput(BaseModel):
    findings: list[Finding] = Field(min_length=3)
    quarterly_summary: str


class NewsEvent(BaseModel):
    what_happened: str
    why_it_matters: str
    sentiment: Literal["positive", "neutral", "negative"]


class NewsOutput(BaseModel):
    events: list[NewsEvent] = Field(min_length=2)
    overall_sentiment: Literal["positive", "neutral", "negative"]


class Risk(BaseModel):
    title: str
    description: str
    potential_impact: str


class RiskOutput(BaseModel):
    risks: list[Risk] = Field(min_length=3)
    risk_summary: str


class ValuationOutput(BaseModel):
    multiples: dict[str, str] = Field(default_factory=dict)
    valuation_analysis: str


class ScoreDimension(BaseModel):
    score: float = Field(ge=0, le=10)
    comment: str = ""


class ScoreOutput(BaseModel):
    business_quality: ScoreDimension = Field(default_factory=lambda: ScoreDimension(score=5.0))
    financial_health: ScoreDimension = Field(default_factory=lambda: ScoreDimension(score=5.0))
    growth: ScoreDimension = Field(default_factory=lambda: ScoreDimension(score=5.0))
    valuation: ScoreDimension = Field(default_factory=lambda: ScoreDimension(score=5.0))
    risks: ScoreDimension = Field(default_factory=lambda: ScoreDimension(score=5.0))
    governance: ScoreDimension = Field(default_factory=lambda: ScoreDimension(score=5.0))
    overall: float = Field(ge=0, le=10, default=5.0)


class SynthesisOutput(BaseModel):
    company_name: str
    one_sentence_summary: str
    positive_points: list[str] = Field(min_length=3, max_length=3)
    attention_points: list[str] = Field(min_length=3, max_length=3)

    company_overview: str
    growth_analysis: str
    profitability_analysis: str
    financial_health_analysis: str
    shareholder_return_analysis: str

    findings: list[Finding] = Field(min_length=3)
    events: list[NewsEvent] = Field(min_length=2)
    risks: list[Risk] = Field(min_length=3)
    valuation_analysis: str

    scores: ScoreOutput = Field(default_factory=ScoreOutput)

    thesis_points: list[str] = Field(min_length=3, max_length=3)
    conditions: list[str] = Field(min_length=3, max_length=3)
    counter_arguments: list[str] = Field(min_length=3, max_length=3)
    bull_cases: list[str] = Field(min_length=3, max_length=3)
    bear_cases: list[str] = Field(min_length=3, max_length=3)

    buy_decision: str
    investor_profile: str
    conviction_level: Literal["Alta", "Média", "Baixa"]
    conviction_reasoning: str
    thirty_second_summary: str
    recommendation: Literal["Compra", "Neutro", "Evitar"]
