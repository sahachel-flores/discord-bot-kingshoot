import pytest
import pytest_asyncio

from app.core.config import Settings
from app.database import models  # noqa: F401  # register models on Base.metadata
from app.database.base import Base
from app.database.session import Database
from app.services.template_service import TemplateService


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


@pytest_asyncio.fixture
async def database():
    """In-memory async database with the ORM schema created."""
    db = Database("sqlite+aiosqlite:///:memory:")
    async with db.engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    try:
        yield db
    finally:
        await db.dispose()


@pytest_asyncio.fixture
async def template_service(database: Database) -> TemplateService:
    return TemplateService(database.session_factory)

