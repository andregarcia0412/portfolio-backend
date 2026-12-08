from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    PORT: int = 8080
    APP_VERSION: str

    GOOGLE_API_KEY: str
    GOOGLE_MODEL: str = "gemini-3.5-flash-lite"
