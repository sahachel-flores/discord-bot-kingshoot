import pytest

from app.core.config import Settings


@pytest.fixture
def make_settings():
    """Build Settings from explicit values, ignoring any local `.env` file."""

    def _make(**overrides) -> Settings:
        values = {
            "discord_token": "test-token",
            "discord_guild_id": 123456789012345678,
            "database_url": "sqlite+aiosqlite:///:memory:",
            "officer_user_ids": "111,222",
            "occurrence_horizon_days": 5,
            "log_level": "INFO",
        }
        values.update(overrides)
        return Settings(_env_file=None, **values)

    return _make
