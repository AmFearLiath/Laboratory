"""Centralized, environment-driven application settings."""
from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables or a local .env file.

    All environment variables use the LAB_ prefix. A complete SQLAlchemy
    database URL can override the individual MySQL connection settings.
    """
    model_config = SettingsConfigDict(
        env_prefix="LAB_", env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "Laboratory"
    host: str = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)
    log_level: str = "info"

    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_timeout_seconds: float = Field(default=600.0, gt=0, le=1800)

    # XAMPP defaults. Override any field in .env for another local/server DB.
    database_url: str | None = None
    database_host: str = "127.0.0.1"
    database_port: int = Field(default=3307, ge=1, le=65535)
    database_name: str = "laboratory"
    database_user: str = "root"
    database_password: SecretStr = SecretStr("")


@lru_cache
def get_settings() -> Settings:
    """Return one cached settings instance for the application process."""
    return Settings()
