from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from local environment variables."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Dataquest"
    app_env: str = "local"

    oracle_user: str | None = None
    oracle_password: SecretStr | None = None
    oracle_dsn: str | None = None
    oracle_config_dir: Path | None = None
    oracle_wallet_location: Path | None = None
    oracle_wallet_password: SecretStr | None = None

    llm_provider: Literal["mock", "openai"] = "mock"
    openai_api_key: SecretStr | None = None
    openai_fast_model: str = "gpt-4.1-mini"
    openai_strong_model: str = "gpt-4.1"

    max_query_rows: int = Field(default=500, ge=1, le=10_000)
    query_timeout_seconds: int = Field(default=30, ge=1, le=600)

    @property
    def oracle_configured(self) -> bool:
        return all(
            [
                self.oracle_user,
                self.oracle_password,
                self.oracle_dsn,
                self.oracle_config_dir,
                self.oracle_wallet_location,
            ]
        )

    @property
    def openai_configured(self) -> bool:
        return bool(self.openai_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()

