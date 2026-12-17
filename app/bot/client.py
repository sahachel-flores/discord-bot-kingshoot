"""Discord bot client definition."""

import logging

import discord
from discord.ext import commands

from app.bot.extensions import load_extensions
from app.core.config import Settings

logger = logging.getLogger(__name__)


class KingshotBot(commands.Bot):
    """Discord bot for the Kingshot Alliance Assistant.

    This class handles Discord concerns only: loading command cogs, syncing
    slash commands, and lifecycle logging. Business logic belongs in service
    modules so command handlers stay thin and easy to test.
    """

    def __init__(self, settings: Settings) -> None:
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents)
        self.settings = settings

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
