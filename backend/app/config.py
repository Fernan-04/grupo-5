from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Single source of truth for configuration, loaded from environment / .env."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    api_key: str = "dev-secret-key"
    database_url: str = "sqlite+aiosqlite:///./app.db"
    redis_url: str = "redis://localhost:6379/0"
    celery_task_always_eager: bool = True

    # Empty => use the mocked AI services. Fill in to switch to real providers.
    stability_api_key: str = ""
    openai_api_key: str = ""

    # Google Gemini (Google AI Studio). If set, the app uses Gemini for both
    # style analysis and image generation instead of the mocks.
    google_api_key: str = ""
    gemini_text_model: str = "gemini-2.5-flash"
    gemini_image_model: str = "gemini-2.5-flash-image"


@lru_cache
def get_settings() -> Settings:
    return Settings()
