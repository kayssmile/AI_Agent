"""Application settings loaded from environment variables and `.env`."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed configuration values used across the backend."""

    # `extra="ignore"` allows .env to contain keys that this class does not use,
    # such as OPENAI_API_KEY, which is read directly by the OpenAI SDK.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Chat Agent Boilerplate"
    app_env: str = "development"
    log_level: str = "INFO"
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    # This protects your own backend endpoints. It is not the OpenAI API key.
    api_key: str = "change-me"

    # PostgreSQL connection inside the Docker Compose network.
    database_url: str = (
    "postgresql+psycopg://"
    "ai_engineering:change-me@db:5432/ai_engineering"
    )

    # Laminar tracing/evals. The project API key is optional so local dev still
    # works without tracing.
    lmnr_project_api_key: str | None = None
    lmnr_base_url: str = "http://host.docker.internal"
    lmnr_http_port: int = 8000
    lmnr_grpc_port: int = 8001


@lru_cache
def get_settings() -> Settings:
    """Build a settings object from the current environment."""
    return Settings()


settings = get_settings()
