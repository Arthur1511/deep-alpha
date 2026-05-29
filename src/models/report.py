from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    ticker: str = Field(..., description="Ticker B3, ex: VALE3, BBDC4, MXRF11")


class AnalyzeResponse(BaseModel):
    ticker: str
    report: str = Field(..., description="Relatório de análise em Markdown")
