"""Application configuration loaded from environment variables / `.env`."""

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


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
    officer_user_ids: str = Field(
        default="",
        description=(
            "Comma-separated Discord user IDs allowed to manage the bot "
            "(owner-only for the prototype)."
        ),
    )
    occurrence_horizon_days: int = Field(
        default=5,
        ge=1,
        le=30,
        description="Days ahead to materialize event occurrences.",
    )
    log_level: str = Field(default="INFO", description="Root logging level.")

    @field_validator("officer_user_ids")
    @classmethod
    def _validate_officer_user_ids(cls, value: str) -> str:
        parts = [part.strip() for part in value.split(",") if part.strip()]
        for part in parts:
            if not part.isdigit():
                raise ValueError(
                    "OFFICER_USER_IDS must be a comma-separated list of Discord user IDs"
                )
        return ",".join(parts)

    @field_validator("log_level")
    @classmethod
    def _validate_log_level(cls, value: str) -> str:
        normalized = value.strip().upper()
        if normalized not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ValueError(f"Unsupported LOG_LEVEL: {value!r}")
        return normalized

    @property
    def officer_ids(self) -> set[int]:
        """Officer user IDs parsed into integers."""
        if not self.officer_user_ids:
            return set()
        return {int(part) for part in self.officer_user_ids.split(",")}


@lru_cache
def get_settings() -> Settings:
    """Return the cached application settings."""
    return Settings()
