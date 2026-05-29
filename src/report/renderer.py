import re
from datetime import datetime
from pathlib import Path

from src.models.outputs import SynthesisOutput

TEMPLATE_PATH = Path("templates/report.md")

_RECOMMENDATION_DISPLAY = {
    "Compra": "* 🟢 **Compra** ✓\n* 🟡 Neutro\n* 🔴 Evitar",
    "Neutro": "* 🟢 Compra\n* 🟡 **Neutro** ✓\n* 🔴 Evitar",
    "Evitar": "* 🟢 Compra\n* 🟡 Neutro\n* 🔴 **Evitar** ✓",
}

_CONVICTION_DISPLAY = {
    "Alta": "* **Alta** ✓\n* Média\n* Baixa",
    "Média": "* Alta\n* **Média** ✓\n* Baixa",
    "Baixa": "* Alta\n* Média\n* **Baixa** ✓",
}


def render_report(synthesis: SynthesisOutput, ticker: str) -> str:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")

    s = synthesis
    sc = s.scores

    def _safe(items: list[str], idx: int, fallback: str = "") -> str:
        return items[idx] if idx < len(items) else fallback

    def _finding_title(idx: int) -> str:
        return s.findings[idx].title if idx < len(s.findings) else f"Achado {idx + 1}"

    def _finding_desc(idx: int) -> str:
        return s.findings[idx].description if idx < len(s.findings) else ""

    def _event_what(idx: int) -> str:
        return s.events[idx].what_happened if idx < len(s.events) else ""

    def _event_impact(idx: int) -> str:
        return s.events[idx].why_it_matters if idx < len(s.events) else ""

    def _risk_title(idx: int) -> str:
        return s.risks[idx].title if idx < len(s.risks) else f"Risco {idx + 1}"

    def _risk_impact(idx: int) -> str:
        return s.risks[idx].potential_impact if idx < len(s.risks) else ""

    replacements: dict[str, str] = {
        "ticker": ticker,
        "company_name": s.company_name,
        "analysis_date": datetime.now().strftime("%d/%m/%Y"),
        "overall_score": str(sc.overall),
        "one_sentence_summary": s.one_sentence_summary,
        "positive_point_1": _safe(s.positive_points, 0),
        "positive_point_2": _safe(s.positive_points, 1),
        "positive_point_3": _safe(s.positive_points, 2),
        "attention_point_1": _safe(s.attention_points, 0),
        "attention_point_2": _safe(s.attention_points, 1),
        "attention_point_3": _safe(s.attention_points, 2),
        "company_overview": s.company_overview,
        "growth_analysis": s.growth_analysis,
        "profitability_analysis": s.profitability_analysis,
        "financial_health_analysis": s.financial_health_analysis,
        "shareholder_return_analysis": s.shareholder_return_analysis,
        "finding_title_1": _finding_title(0),
        "finding_description_1": _finding_desc(0),
        "finding_title_2": _finding_title(1),
        "finding_description_2": _finding_desc(1),
        "finding_title_3": _finding_title(2),
        "finding_description_3": _finding_desc(2),
        "event_1": _event_what(0),
        "event_1_impact": _event_impact(0),
        "event_2": _event_what(1),
        "event_2_impact": _event_impact(1),
        "risk_1": _risk_title(0),
        "risk_1_impact": _risk_impact(0),
        "risk_2": _risk_title(1),
        "risk_2_impact": _risk_impact(1),
        "risk_3": _risk_title(2),
        "risk_3_impact": _risk_impact(2),
        "valuation_analysis": s.valuation_analysis,
        "thesis_point_1": _safe(s.thesis_points, 0),
        "thesis_point_2": _safe(s.thesis_points, 1),
        "thesis_point_3": _safe(s.thesis_points, 2),
        "condition_1": _safe(s.conditions, 0),
        "condition_2": _safe(s.conditions, 1),
        "condition_3": _safe(s.conditions, 2),
        "counter_argument_1": _safe(s.counter_arguments, 0),
        "counter_argument_2": _safe(s.counter_arguments, 1),
        "counter_argument_3": _safe(s.counter_arguments, 2),
        "bull_case_1": _safe(s.bull_cases, 0),
        "bull_case_2": _safe(s.bull_cases, 1),
        "bull_case_3": _safe(s.bull_cases, 2),
        "bear_case_1": _safe(s.bear_cases, 0),
        "bear_case_2": _safe(s.bear_cases, 1),
        "bear_case_3": _safe(s.bear_cases, 2),
        "business_quality_score": str(sc.business_quality.score),
        "business_quality_comment": sc.business_quality.comment,
        "financial_score": str(sc.financial_health.score),
        "financial_comment": sc.financial_health.comment,
        "growth_score": str(sc.growth.score),
        "growth_comment": sc.growth.comment,
        "valuation_score": str(sc.valuation.score),
        "valuation_comment": sc.valuation.comment,
        "risk_score": str(sc.risks.score),
        "risk_comment": sc.risks.comment,
        "governance_score": str(sc.governance.score),
        "governance_comment": sc.governance.comment,
        "buy_decision": s.buy_decision,
        "investor_profile": s.investor_profile,
        "conviction_reasoning": s.conviction_reasoning,
        "thirty_second_summary": s.thirty_second_summary,
    }

    template = template.replace(
        "* 🟢 Compra\n* 🟡 Neutro\n* 🔴 Evitar",
        _RECOMMENDATION_DISPLAY.get(s.recommendation, "* 🟢 Compra\n* 🟡 Neutro\n* 🔴 Evitar"),
    )
    template = template.replace(
        "* Alta\n* Média\n* Baixa",
        _CONVICTION_DISPLAY.get(s.conviction_level, "* Alta\n* Média\n* Baixa"),
    )

    def replace_placeholder(match: re.Match) -> str:
        key = match.group(1)
        return replacements.get(key, f"{{{{MISSING:{key}}}}}")

    return re.sub(r"\{\{(\w+)\}\}", replace_placeholder, template)
