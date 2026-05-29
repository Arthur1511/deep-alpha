from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    gemini_api_key: str
    tavily_api_key: str
    langsmith_api_key: str
    langchain_project: str = "deep-alpha"
    langchain_tracing_v2: bool = True
    pipeline_timeout_seconds: int = 120


settings = Settings()
