"""Discovery and loading of Discord command extensions (cogs)."""

import logging
import pkgutil

from discord.ext import commands

import app.bot.commands as commands_package

logger = logging.getLogger(__name__)


def iter_extension_names() -> list[str]:
    """Return sorted extension paths for every command cog module.

    Any module placed in ``app/bot/commands/`` that is not private (no
    leading underscore) and exposes an async ``setup(bot)`` function is
    discovered automatically, so adding a command cog does not require
    editing the bot setup.
    """
    return sorted(
        f"{commands_package.__name__}.{module.name}"
        for module in pkgutil.iter_modules(commands_package.__path__)
        if not module.name.startswith("_")
    )


async def load_extensions(bot: commands.Bot) -> None:
    """Load every discovered extension into the bot."""
    for extension in iter_extension_names():
        await bot.load_extension(extension)
        logger.info("Loaded extension %s", extension)
