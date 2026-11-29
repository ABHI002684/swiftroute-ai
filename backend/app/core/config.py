
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "SwiftRoute AI"
    API_V1_PREFIX: str = "/api/v1"
    DATABASE_URL: str = "sqlite:///./swiftroute.db"
    DEBUG: bool = True

    # LLM configuration
    LLM_PROVIDER: Literal["local", "cloud"] = "local"
    LLM_BASE_URL: str = "http://localhost:11434/v1"
    LLM_MODEL: str = "qwen2.5:1.5b"
    LLM_API_KEY: str | None = None
    LLM_TIMEOUT: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_llm_config(self):
        if self.LLM_PROVIDER == "cloud" and not self.LLM_API_KEY:
            raise ValueError(
                "LLM_API_KEY is required when LLM_PROVIDER is cloud"
            )

        if not self.LLM_BASE_URL.strip():
            raise ValueError("LLM_BASE_URL cannot be empty")

        if not self.LLM_MODEL.strip():
            raise ValueError("LLM_MODEL cannot be empty")

        if self.LLM_TIMEOUT <= 0:
            raise ValueError("LLM_TIMEOUT must be greater than zero")

        return self


settings = Settings()
