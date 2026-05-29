import asyncio
import re

import structlog
from fastapi import APIRouter, HTTPException

from src.agents.supervisor import create_supervisor
from src.config import settings
from src.models.report import AnalyzeRequest, AnalyzeResponse
from src.report.renderer import render_report

log = structlog.get_logger()

router = APIRouter()

TICKER_PATTERN = re.compile(r"^[A-Z]{4}[0-9]{1,2}[F]?$")


@router.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": "deep-alpha"}


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest) -> AnalyzeResponse:
    raw_ticker = req.ticker.strip()

    if not TICKER_PATTERN.match(raw_ticker):
        raise HTTPException(
            status_code=422,
            detail={"error": "ticker inválido", "detail": f"'{raw_ticker}' não é um formato válido de ticker B3"},
        )

    ticker = raw_ticker.upper()

    supervisor = create_supervisor()

    try:
        result = await asyncio.wait_for(
            supervisor.ainvoke(
                {"messages": [{"role": "user", "content": f"Analise o ticker {ticker} da B3."}]},
                config={"run_name": f"{ticker}-analysis"},
            ),
            timeout=settings.pipeline_timeout_seconds,
        )
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail={"error": "pipeline_timeout", "detail": f"Pipeline excedeu {settings.pipeline_timeout_seconds}s"},
        )
    except Exception as exc:
        log.error("pipeline_failed", ticker=ticker, error=str(exc))
        raise HTTPException(
            status_code=500,
            detail={"error": "pipeline_failed", "detail": str(exc)},
        )

    synthesis = result.get("structured_response")
    if not synthesis:
        raise HTTPException(
            status_code=500,
            detail={"error": "pipeline_failed", "detail": "supervisor did not return structured_response"},
        )

    report_md = render_report(synthesis=synthesis, ticker=ticker)
    log.info("analysis_complete", ticker=ticker)
    return AnalyzeResponse(ticker=ticker, report=report_md)
