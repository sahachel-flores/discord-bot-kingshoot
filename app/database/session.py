"""Async database engine and session factory management."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


class Database:
    """Owns the SQLAlchemy async engine and session factory.

    Services open a short-lived session per operation from
    ``session_factory`` and commit or roll back explicitly; sessions are
    never shared across Discord requests or scheduler callbacks.
    """

    def __init__(self, database_url: str) -> None:
        self.engine: AsyncEngine = create_async_engine(database_url)
        self.session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
            self.engine,
            expire_on_commit=False,
        )

    async def dispose(self) -> None:
        """Dispose of the connection pool."""
        await self.engine.dispose()
