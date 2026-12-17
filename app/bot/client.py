"""Discord bot client definition."""

from __future__ import annotations

import logging

import discord
from discord.ext import commands

from app.bot.extensions import load_extensions
from app.core.config import Settings
from app.database.session import Database
from app.services.template_service import TemplateService

logger = logging.getLogger(__name__)


class KingshotBot(commands.Bot):
    """Discord bot for the Kingshot Alliance Assistant.

    This class handles Discord concerns only: loading command cogs, syncing
    slash commands, and lifecycle logging. Business logic belongs in service
    modules so command handlers stay thin and easy to test.
    """

    def __init__(self, settings: Settings, database: Database | None = None) -> None:
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents)
        self.settings = settings
        self.database = database or Database(settings.database_url)
        self.template_service = TemplateService(self.database.session_factory)

    async def setup_hook(self) -> None:
        await load_extensions(self)
        await self.sync_application_commands()

    async def sync_application_commands(self) -> None:
        """Sync slash commands to the configured development guild."""
        guild = discord.Object(id=self.settings.discord_guild_id)
        self.tree.copy_global_to(guild=guild)
        synced = await self.tree.sync(guild=guild)
        logger.info(
            "Synced %d application command(s) to guild %s", len(synced), guild.id
        )

    async def on_ready(self) -> None:
        user = self.user
        logger.info("Logged in as %s (id=%s)", user, user.id if user else "unknown")

    async def close(self) -> None:
        try:
            await super().close()
        finally:
            await self.database.dispose()
