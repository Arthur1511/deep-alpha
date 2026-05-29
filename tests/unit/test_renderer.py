import re

import pytest

from src.report.renderer import render_report


def _all_placeholders(text: str) -> list[str]:
    return re.findall(r"\{\{(\w+)\}\}", text)


def _all_missing(text: str) -> list[str]:
    return re.findall(r"\{\{MISSING:(\w+)\}\}", text)


def test_render_produces_string(sample_synthesis):
    result = render_report(synthesis=sample_synthesis, ticker="VALE3")
    assert isinstance(result, str)
    assert len(result) > 100


def test_all_placeholders_replaced(sample_synthesis):
    result = render_report(synthesis=sample_synthesis, ticker="VALE3")
    remaining = _all_placeholders(result)
    assert remaining == [], f"Placeholders não substituídos: {remaining}"


def test_no_missing_markers(sample_synthesis):
    result = render_report(synthesis=sample_synthesis, ticker="VALE3")
    missing = _all_missing(result)
    assert missing == [], f"Placeholders sem mapeamento: {missing}"


def test_ticker_in_report(sample_synthesis):
    result = render_report(synthesis=sample_synthesis, ticker="VALE3")
    assert "VALE3" in result


def test_company_name_in_report(sample_synthesis):
    result = render_report(synthesis=sample_synthesis, ticker="VALE3")
    assert sample_synthesis.company_name in result


def test_recommendation_highlighted(sample_synthesis):
    result = render_report(synthesis=sample_synthesis, ticker="VALE3")
    assert "**Compra** ✓" in result
    assert "**Neutro**" not in result


def test_conviction_highlighted(sample_synthesis):
    result = render_report(synthesis=sample_synthesis, ticker="VALE3")
    assert "**Média** ✓" in result


def test_counter_arguments_present(sample_synthesis):
    result = render_report(synthesis=sample_synthesis, ticker="VALE3")
    assert sample_synthesis.counter_arguments[0] in result
    assert sample_synthesis.counter_arguments[1] in result
    assert sample_synthesis.counter_arguments[2] in result


def test_scores_in_report(sample_synthesis):
    result = render_report(synthesis=sample_synthesis, ticker="VALE3")
    assert "8.0" in result  # business_quality score


def test_thirty_second_summary_present(sample_synthesis):
    result = render_report(synthesis=sample_synthesis, ticker="VALE3")
    assert sample_synthesis.thirty_second_summary in result


def test_contraponto_section_present(sample_synthesis):
    result = render_report(synthesis=sample_synthesis, ticker="VALE3")
    assert "Contraponto" in result
