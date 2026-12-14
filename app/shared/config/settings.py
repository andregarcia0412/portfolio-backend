from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    PORT: int = 8080
    APP_VERSION: str

    GOOGLE_API_KEY: SecretStr
    EMBEDDING_MODEL: str = "models/gemini-embedding-001"
    CHAT_MODEL: str = "gemini-3.5-flash-lite"

    CHROMA_RUN_MODE: Literal["embedded", "client"] = "embedded"
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8000
    CHROMA_DIR: str = "db"

    BASE_FOLDER: str = "app/base"
    INGEST_API_KEY: str


@lru_cache
def get_settings() -> Settings:
    return Settings()
