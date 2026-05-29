import json

from langchain_core.tools import tool

from src.models.outputs import FundamentalsOutput, ScoreOutput, ValuationOutput
from src.scoring.calculator import ScoreCalculator

_calculator = ScoreCalculator()


@tool
def calculate_scores(fundamentals_json: str, valuation_json: str) -> str:
    """
    Calcula os scores de investimento por dimensão (Python puro, sem LLM).
    Recebe fundamentals e valuation como JSON strings e retorna ScoreOutput como JSON.
    Deve ser chamada após FundamentalsAgent e ValuationAgent completarem (Wave 2).
    Retorna scores para: qualidade do negócio, saúde financeira, crescimento, valuation, riscos, governança.
    """
    fundamentals = FundamentalsOutput.model_validate_json(fundamentals_json)
    valuation = ValuationOutput.model_validate_json(valuation_json)
    scores: ScoreOutput = _calculator.calculate(fundamentals, valuation)
    return scores.model_dump_json()
