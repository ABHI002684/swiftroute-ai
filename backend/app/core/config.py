
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "SwiftRoute AI"
    API_V1_PREFIX: str = "/api/v1"
    DATABASE_URL: str = "sqlite:///./swiftroute.db"
    DEBUG: bool = True
    CORS_ORIGINS: str = "http://localhost:5173"

    LLM_PROVIDER: Literal[
    "local", "cloud", "groq", "openrouter"
] = "groq"

    LLM_LOCAL_BASE_URL: str = "http://localhost:11434/v1"
    LLM_LOCAL_MODEL: str = "qwen2.5:1.5b"

    LLM_CLOUD_BASE_URL: str = "https://api.openai.com/v1"
    LLM_CLOUD_MODEL: str = "gpt-6.2-sol"

    LLM_API_KEY: str | None = None

    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    GROQ_MODEL: str = "openai/gpt-oss-120b"
    GROQ_API_KEY: str | None = None
    GROQ_API_KEYS: str | None = None

    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    OPENROUTER_MODEL: str = "openrouter/free"
    OPENROUTER_API_KEY: str | None = None

    LLM_TIMEOUT: int = 120
    LLM_MAX_TOOL_ITERATIONS: int = 6
    LLM_MAX_OUTPUT_TOKENS: int = 2000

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

        if self.LLM_PROVIDER == "local":
            if not self.LLM_LOCAL_BASE_URL.strip():
                raise ValueError("LLM_LOCAL_BASE_URL cannot be empty")
            if not self.LLM_LOCAL_MODEL.strip():
                raise ValueError("LLM_LOCAL_MODEL cannot be empty")

        if self.LLM_PROVIDER == "cloud":
            if not self.LLM_CLOUD_BASE_URL.strip():
                raise ValueError("LLM_CLOUD_BASE_URL cannot be empty")
            if not self.LLM_CLOUD_MODEL.strip():
                raise ValueError("LLM_CLOUD_MODEL cannot be empty")

        if self.LLM_PROVIDER == "groq":
            if not self.GROQ_API_KEYS and not self.GROQ_API_KEY:
                raise ValueError(
                    "GROQ_API_KEYS or GROQ_API_KEY is required"
                )

        if self.LLM_PROVIDER == "openrouter" and not self.OPENROUTER_API_KEY:
            raise ValueError("OPENROUTER_API_KEY is required")

        if self.LLM_TIMEOUT <= 0:
            raise ValueError("LLM_TIMEOUT must be greater than zero")

        if self.LLM_MAX_TOOL_ITERATIONS < 1:
            raise ValueError(
                "LLM_MAX_TOOL_ITERATIONS must be at least 1"
            )

        if self.LLM_MAX_OUTPUT_TOKENS < 1:
            raise ValueError(
                "LLM_MAX_OUTPUT_TOKENS must be greater than zero"
            )

        return self


settings = Settings()
