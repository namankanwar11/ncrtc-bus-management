"""
NCRTC Bus Management System — Application Configuration
Loads settings from environment variables / .env file.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central config loaded from .env or environment variables."""

    # ── Database ────────────────────────────────────────────────
    POSTGRES_USER: str = "ncrtc"
    POSTGRES_PASSWORD: str = "ncrtc_secret"
    POSTGRES_DB: str = "ncrtc_bus"
    POSTGRES_HOST: str = "db"
    POSTGRES_PORT: int = 5432
    DATABASE_URL: str = "postgresql+asyncpg://ncrtc:ncrtc_secret@db:5432/ncrtc_bus"
    DATABASE_URL_SYNC: str = "postgresql+psycopg2://ncrtc:ncrtc_secret@db:5432/ncrtc_bus"

    # ── JWT ─────────────────────────────────────────────────────
    JWT_SECRET_KEY: str = "change-this-to-a-random-secret-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    # ── Tick Script ─────────────────────────────────────────────
    TICK_INTERVAL_SECONDS: int = 7

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
