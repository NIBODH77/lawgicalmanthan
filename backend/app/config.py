from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env."""

    app_name: str = "LawGical Manthan API"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = True

    # PostgreSQL (pgAdmin database: ritesh-db)
    database_url: str = Field(
        default="postgresql+psycopg://postgres:postgres@localhost:5432/ritesh-db",
        description="Async SQLAlchemy URL for PostgreSQL database ritesh-db",
    )
    db_echo: bool = False
    db_pool_size: int = 5
    db_max_overflow: int = 10

    # Security & CORS
    cors_origins: str = "http://localhost:8000,http://127.0.0.1:8000,https://www.lawgicalmanthan.co.in,https://lawgicalmanthan.co.in"
    admin_api_key: str = ""

    # Serve static frontend from FastAPI
    serve_frontend: bool = True

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("database_url", mode="before")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        """Convert Render/Heroku postgres:// or postgresql:// URLs to postgresql+psycopg://."""
        if not isinstance(value, str):
            return value
        url = value.strip()
        if url.startswith("postgres://"):
            return "postgresql+psycopg://" + url[len("postgres://") :]
        if url.startswith("postgresql://") and not url.startswith("postgresql+"):
            return "postgresql+psycopg://" + url[len("postgresql://") :]
        return url

    @property
    def cors_origin_list(self) -> list[str]:
        origins = [o.strip() for o in self.cors_origins.split(",") if o.strip()]
        return origins or ["*"]

    @property
    def database_name(self) -> str:
        return self.database_url.rsplit("/", 1)[-1].split("?", 1)[0] or "ritesh-db"


@lru_cache
def get_settings() -> Settings:
    return Settings()
