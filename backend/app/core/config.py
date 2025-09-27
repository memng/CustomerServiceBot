from __future__ import annotations

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    Provides sane development defaults with SQLite fallback
    if `DATABASE_URL` is not provided.
    """

    # App
    app_name: str = "Customer Service Bot API"
    debug: bool = True
    environment: str = "development"
    api_prefix: str = "/api/v1"

    # Logging
    log_dir: str = "backend/data/logs"
    log_level: str = "INFO"
    log_retention_days: int = 14

    # Security
    secret_key: str = "dev-secret-key"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24

    # Database
    database_url: str | None = None
    database_pool_size: int = 5
    database_max_overflow: int = 10

    # Redis (placeholder)
    redis_url: str | None = None

    # Rate limit (optional; disabled when 0)
    rate_limit_requests: int = 0
    rate_limit_window: int = 0  # seconds

    # File uploads
    upload_dir: str = "backend/data/uploads"
    max_file_size: int = 10 * 1024 * 1024
    allowed_file_types: list[str] = [".pdf", ".docx", ".txt", ".md"]

    # Auth middleware
    auth_middleware_enabled: bool = False
    auth_public_paths: list[str] = []
    auth_public_prefixes: list[str] = []

    # Email (SMTP) settings
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_from: str | None = None
    smtp_from_name: str | None = None
    smtp_use_tls: bool = True
    smtp_use_ssl: bool = False

    # Verification code TTL (seconds)
    register_code_ttl: int = 600

    # OpenAI / LLM settings
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    openai_base_url: str | None = None

    # Streaming (AI流式回复开关)
    streaming_enabled: bool = False

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
