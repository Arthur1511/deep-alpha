import os

from fastapi import FastAPI

from src.config import settings


def create_app() -> FastAPI:
    os.environ["LANGCHAIN_TRACING_V2"] = str(settings.langchain_tracing_v2).lower()
    os.environ["LANGCHAIN_PROJECT"] = settings.langchain_project
    os.environ["LANGSMITH_API_KEY"] = settings.langsmith_api_key

    app = FastAPI(
        title="DeepAlpha",
        description="AI-powered investment research agent for Brazilian equities (B3)",
        version="0.1.0",
    )

    from src.api.routes import router
    app.include_router(router)

    return app


app = create_app()
