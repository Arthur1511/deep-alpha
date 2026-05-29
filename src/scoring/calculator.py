from src.models.outputs import (
    FundamentalsOutput,
    KeyMetrics,
    ScoreDimension,
    ScoreOutput,
    ValuationOutput,
)

SCORE_WEIGHTS: dict[str, float] = {
    "business_quality": 0.25,
    "financial_health": 0.20,
    "growth": 0.20,
    "valuation": 0.20,
    "risks": 0.10,
    "governance": 0.05,
}


class ScoreCalculator:
    def calculate(
        self,
        fundamentals: FundamentalsOutput,
        valuation: ValuationOutput,
    ) -> ScoreOutput:
        m = fundamentals.key_metrics
        mult = valuation.multiples

        biz = self._score_business_quality(m)
        fin = self._score_financial_health(m)
        growth = self._score_growth(m)
        val = self._score_valuation(mult)
        risk = self._score_risks(m)
        gov = self._score_governance(m)

        scores_map = {
            "business_quality": biz,
            "financial_health": fin,
            "growth": growth,
            "valuation": val,
            "risks": risk,
            "governance": gov,
        }
        overall = sum(scores_map[k].score * w for k, w in SCORE_WEIGHTS.items())

        return ScoreOutput(
            business_quality=biz,
            financial_health=fin,
            growth=growth,
            valuation=val,
            risks=risk,
            governance=gov,
            overall=round(min(overall, 10.0), 1),
        )

    def _score_business_quality(self, m: KeyMetrics) -> ScoreDimension:
        score = 5.0
        notes = []
        if m.roe > 0.15:
            score += 1.5
            notes.append(f"ROE forte ({m.roe:.1%})")
        if m.roic > 0.12:
            score += 1.5
            notes.append(f"ROIC sólido ({m.roic:.1%})")
        if m.net_margin > 0.10:
            score += 2.0
            notes.append(f"Margem líquida elevada ({m.net_margin:.1%})")
        return ScoreDimension(score=min(score, 10.0), comment="; ".join(notes) or "Métricas neutras")

    def _score_financial_health(self, m: KeyMetrics) -> ScoreDimension:
        score = 5.0
        notes = []
        if m.net_debt_ebitda < 0:
            score += 2.0
            notes.append("Caixa líquido")
        elif m.net_debt_ebitda < 1.5:
            score += 1.5
            notes.append(f"Dívida controlada (ND/EBITDA {m.net_debt_ebitda:.1f}×)")
        elif m.net_debt_ebitda > 3.0:
            score -= 1.5
            notes.append(f"Alavancagem elevada ({m.net_debt_ebitda:.1f}×)")
        if m.current_ratio > 1.5:
            score += 1.0
            notes.append("Liquidez corrente saudável")
        elif m.current_ratio < 1.0:
            score -= 1.0
            notes.append("Liquidez corrente abaixo de 1")
        return ScoreDimension(score=max(min(score, 10.0), 0.0), comment="; ".join(notes) or "Saúde financeira OK")

    def _score_growth(self, m: KeyMetrics) -> ScoreDimension:
        score = 5.0
        notes = []
        if m.revenue_growth_yoy > 0.15:
            score += 2.5
            notes.append(f"Crescimento de receita acelerado ({m.revenue_growth_yoy:.1%} a.a.)")
        elif m.revenue_growth_yoy > 0.05:
            score += 1.0
            notes.append(f"Crescimento moderado ({m.revenue_growth_yoy:.1%} a.a.)")
        elif m.revenue_growth_yoy < 0:
            score -= 1.5
            notes.append(f"Receita em queda ({m.revenue_growth_yoy:.1%})")
        return ScoreDimension(score=max(min(score, 10.0), 0.0), comment="; ".join(notes) or "Crescimento neutro")

    def _score_valuation(self, mult: dict[str, str]) -> ScoreDimension:
        score = 5.0
        notes: list[str] = []
        try:
            pl_raw = mult.get("P/L", "")
            pl = float(str(pl_raw).replace(",", ".")) if pl_raw else None
            if pl is not None:
                if pl < 0:
                    score -= 1.0
                    notes.append("P/L negativo (prejuízo)")
                elif pl < 10:
                    score += 2.0
                    notes.append(f"P/L atrativo ({pl:.1f}×)")
                elif pl < 20:
                    score += 0.5
                    notes.append(f"P/L razoável ({pl:.1f}×)")
                else:
                    score -= 0.5
                    notes.append(f"P/L esticado ({pl:.1f}×)")
        except (ValueError, TypeError):
            pass
        try:
            pvp_raw = mult.get("P/VP", "")
            pvp = float(str(pvp_raw).replace(",", ".")) if pvp_raw else None
            if pvp is not None and pvp < 1.0:
                score += 1.5
                notes.append(f"P/VP abaixo do patrimônio ({pvp:.2f}×)")
        except (ValueError, TypeError):
            pass
        return ScoreDimension(score=max(min(score, 10.0), 0.0), comment="; ".join(notes) or "Valuation neutro")

    def _score_risks(self, m: KeyMetrics) -> ScoreDimension:
        score = 7.0
        notes = []
        if m.net_debt_ebitda > 3.0:
            score -= 2.0
            notes.append("Alavancagem financeira preocupante")
        if m.current_ratio < 0.8:
            score -= 1.5
            notes.append("Liquidez de curto prazo crítica")
        if m.net_margin < 0:
            score -= 1.5
            notes.append("Empresa operando no prejuízo")
        return ScoreDimension(score=max(min(score, 10.0), 0.0), comment="; ".join(notes) or "Riscos dentro do normal")

    def _score_governance(self, m: KeyMetrics) -> ScoreDimension:
        score = 6.0
        notes: list[str] = []
        if m.payout_ratio > 0 and m.payout_ratio < 0.9:
            score += 1.5
            notes.append(f"Payout saudável ({m.payout_ratio:.0%})")
        elif m.payout_ratio >= 0.9:
            score += 0.5
            notes.append("Payout muito elevado")
        return ScoreDimension(score=min(score, 10.0), comment="; ".join(notes) or "Governança não avaliada")
