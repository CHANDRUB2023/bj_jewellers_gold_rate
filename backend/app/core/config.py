import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "BJ JEWELLERS Market Backend"
    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"

    DATABASE_URL: str = "postgresql+psycopg://postgres:postgres@localhost:5432/bj_jewellers"

    # Provider API keys (loaded from .env)
    GOLDAPI_IO_API_KEY: str = ""
    GOLDAPI_DEV_API_KEY: str = ""
    METALS_DEV_API_KEY: str = ""
    GOLDPRICE_DEV_API_KEY: str = ""

    # Security
    API_KEY_WRITE_SECRET: str = "bj_jewellers_admin_secure_key_2026"

    # Server binding
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000

    # Collector settings
    MARKET_POLL_INTERVAL_SECONDS: int = 300
    ENABLE_BACKGROUND_COLLECTOR: bool = True

settings = Settings()
