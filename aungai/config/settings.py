from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ModelName = Literal["ollama", "openai", "claude"]


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = Field(default="dev", alias="APP_ENV")
    safe_mode: bool = Field(default=True, alias="SAFE_MODE")
    default_model: ModelName = Field(default="openai", alias="DEFAULT_MODEL")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    quiet_http_logs: bool = Field(default=True, alias="QUIET_HTTP_LOGS")

    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    anthropic_api_key: str | None = Field(default=None, alias="ANTHROPIC_API_KEY")
    ollama_host: str = Field(default="http://localhost:11434", alias="OLLAMA_HOST")
    ollama_model: str = Field(default="llama3.1:8b", alias="OLLAMA_MODEL")
    openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")
    claude_model: str = Field(default="claude-3-5-sonnet-latest", alias="CLAUDE_MODEL")

    supabase_url: str | None = Field(default=None, alias="SUPABASE_URL")
    supabase_service_role_key: str | None = Field(default=None, alias="SUPABASE_SERVICE_ROLE_KEY")

    telegram_bot_token: str | None = Field(default=None, alias="TELEGRAM_BOT_TOKEN")

    google_client_secrets_file: str = Field(
        default="config/google_client_secret.json", alias="GOOGLE_CLIENT_SECRETS_FILE"
    )
    google_oauth_scopes: str = Field(
        default="https://www.googleapis.com/auth/spreadsheets,https://www.googleapis.com/auth/documents",
        alias="GOOGLE_OAUTH_SCOPES",
    )
    google_token_file: str = Field(default=".secrets/google_token.enc", alias="GOOGLE_TOKEN_FILE")
    token_encryption_key: str | None = Field(default=None, alias="TOKEN_ENCRYPTION_KEY")

    @property
    def oauth_scopes(self) -> list[str]:
        return [s.strip() for s in self.google_oauth_scopes.split(",") if s.strip()]


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    return AppSettings()
