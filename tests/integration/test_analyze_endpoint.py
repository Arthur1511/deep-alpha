from unittest.mock import AsyncMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from src.api.main import app
from src.models.outputs import SynthesisOutput


@pytest.fixture
def mock_synthesis(sample_synthesis) -> SynthesisOutput:
    return sample_synthesis


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


async def test_health_endpoint(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


async def test_invalid_ticker_returns_422(client):
    resp = await client.post("/analyze", json={"ticker": "INVALID_TICKER"})
    assert resp.status_code == 422
    body = resp.json()
    assert body["detail"]["error"] == "ticker inválido"


async def test_invalid_ticker_lowercase_returns_422(client):
    resp = await client.post("/analyze", json={"ticker": "vale3"})
    assert resp.status_code == 422


async def test_valid_ticker_calls_supervisor(client, mock_synthesis):
    mock_graph = AsyncMock()
    mock_graph.ainvoke.return_value = {"structured_response": mock_synthesis}

    with patch("src.api.routes.create_supervisor", return_value=mock_graph):
        resp = await client.post("/analyze", json={"ticker": "VALE3"})

    assert resp.status_code == 200
    body = resp.json()
    assert body["ticker"] == "VALE3"
    assert "DeepAlpha" in body["report"]
    assert "Vale S.A." in body["report"]


async def test_supervisor_none_response_returns_500(client):
    mock_graph = AsyncMock()
    mock_graph.ainvoke.return_value = {"structured_response": None}

    with patch("src.api.routes.create_supervisor", return_value=mock_graph):
        resp = await client.post("/analyze", json={"ticker": "PETR4"})

    assert resp.status_code == 500
    assert resp.json()["detail"]["error"] == "pipeline_failed"


async def test_supervisor_exception_returns_500(client):
    mock_graph = AsyncMock()
    mock_graph.ainvoke.side_effect = RuntimeError("LLM quota exceeded")

    with patch("src.api.routes.create_supervisor", return_value=mock_graph):
        resp = await client.post("/analyze", json={"ticker": "PETR4"})

    assert resp.status_code == 500


async def test_report_contains_contraponto(client, mock_synthesis):
    mock_graph = AsyncMock()
    mock_graph.ainvoke.return_value = {"structured_response": mock_synthesis}

    with patch("src.api.routes.create_supervisor", return_value=mock_graph):
        resp = await client.post("/analyze", json={"ticker": "VALE3"})

    assert resp.status_code == 200
    assert "Contraponto" in resp.json()["report"]
