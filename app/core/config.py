"""Application configuration loaded from environment variables / `.env`."""

from functools import lru_cache
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the Kingshot Alliance Assistant.

    Kingshot uses UTC for all event times, so no timezone setting is needed.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    discord_token: str = Field(min_length=1, description="Discord bot token.")
    discord_guild_id: int = Field(
        gt=0, description="Development guild ID used for command syncing."
    )
    database_url: str = Field(
        default="sqlite+aiosqlite:///./kingshot.db",
        description="SQLAlchemy async database URL.",
    )
    officer_user_ids: Annotated[list[int], NoDecode] = Field(
        default_factory=list,
        description=(
            "Discord user IDs allowed to manage the bot, given as a "
            "comma-separated list in the environment (owner-only for the "
            "prototype)."
        ),
    )
    occurrence_horizon_days: int = Field(
        default=5,
        ge=1,
        le=30,
        description="Days ahead to materialize event occurrences.",
    )
    log_level: str = Field(default="INFO", description="Root logging level.")

    @field_validator("officer_user_ids", mode="before")
    @classmethod
    def _parse_officer_user_ids(cls, value: object) -> object:
        if value is None or value == "":
            return []
        if isinstance(value, str):
            parsed: list[int] = []
            for part in value.split(","):
                part = part.strip()
                if not part:
                    continue
                if not part.isdigit() or int(part) <= 0:
                    raise ValueError(
                        "OFFICER_USER_IDS must be a comma-separated list of "
                        "positive Discord user IDs"
                    )
                parsed.append(int(part))
            return parsed
        if isinstance(value, (list, tuple, set)):
            return list(value)
        return value

    @field_validator("officer_user_ids")
    @classmethod
    def _validate_officer_ids_positive(cls, value: list[int]) -> list[int]:
        if any(user_id <= 0 for user_id in value):
            raise ValueError(
                "OFFICER_USER_IDS must contain positive Discord user IDs"
            )
        return value

    @field_validator("log_level")
    @classmethod
    def _validate_log_level(cls, value: str) -> str:
        normalized = value.strip().upper()
        if normalized not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ValueError(f"Unsupported LOG_LEVEL: {value!r}")
        return normalized

    @property
    def officer_ids(self) -> frozenset[int]:
        """Officer user IDs as an immutable set for fast membership checks."""
        return frozenset(self.officer_user_ids)


@lru_cache
def get_settings() -> Settings:
    """Return the cached application settings."""
    return Settings()
