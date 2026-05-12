from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    anthropic_api_key: str
    brave_search_api_key: str = ""

    claude_orchestrator_model: str = "claude-opus-4-5"
    claude_specialist_model: str = "claude-sonnet-4-5"

    redis_url: str = "redis://localhost:6379"
    chroma_persist_dir: str = "./data/chroma"

    max_tool_iterations: int = 10
    rag_top_k: int = 8
    session_ttl_seconds: int = 3600

    cors_origins: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()
