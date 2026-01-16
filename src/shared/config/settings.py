"""Application settings management using Pydantic Settings."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # OpenRouter Configuration
    openrouter_api_key: str
    openrouter_base_url: str = "https://openrouter.ai/api/v1"

    # Database Configuration
    database_url: str
    postgres_user: str = "popcorn"
    postgres_password: str = "popcorn_password"
    postgres_db: str = "popcorn_db"
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    # Model Configuration
    guardrail_model_name: str = "google/gemini-3-flash-preview"
    generation_model_name: str = "google/gemini-3-flash-preview"
    embedding_model_name: str = "text-embedding-3-small"

    # Application Configuration
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"

    # RAG Configuration
    rag_top_k: int = 3
    rag_similarity_threshold: float = 0.7
    embedding_dimension: int = 1536


@lru_cache()
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()
