"""Entry point for the Kingshot Alliance Assistant bot."""

import asyncio
import logging
import signal
import sys

import discord
from discord.ext import commands
from pydantic import ValidationError

from app.core.config import Settings, get_settings
from app.core.logging import setup_logging

logger = logging.getLogger(__name__)


class KingshotBot(commands.Bot):
    """Discord bot for the Kingshot Alliance Assistant."""

    def __init__(self, settings: Settings) -> None:
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents)
        self.settings = settings

    async def setup_hook(self) -> None:
        await self.load_extension("app.bot.commands.hello")
        guild = discord.Object(id=self.settings.discord_guild_id)
        self.tree.copy_global_to(guild=guild)
        synced = await self.tree.sync(guild=guild)
        logger.info(
            "Synced %d application command(s) to guild %s", len(synced), guild.id
        )

    async def on_ready(self) -> None:
        user = self.user
        logger.info("Logged in as %s (id=%s)", user, user.id if user else "unknown")


async def run_bot(settings: Settings | None = None) -> None:
    """Start the bot and block until shutdown is requested."""
    settings = settings or get_settings()
    setup_logging(settings.log_level)

    bot = KingshotBot(settings)
    loop = asyncio.get_running_loop()
    shutdown_event = asyncio.Event()

    def request_shutdown(signum: int | None = None) -> None:
        if not shutdown_event.is_set():
            logger.info("Shutdown requested (signal=%s)", signum)
            shutdown_event.set()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, request_shutdown, sig)
        except (NotImplementedError, RuntimeError):
            # Signal handlers are not supported on every platform (e.g. Windows).
            pass

    bot_task = asyncio.create_task(
        bot.start(settings.discord_token), name="discord-bot"
    )
    shutdown_task = asyncio.create_task(shutdown_event.wait(), name="shutdown-wait")
    try:
        done, _ = await asyncio.wait(
            {bot_task, shutdown_task}, return_when=asyncio.FIRST_COMPLETED
        )
        if shutdown_task in done and not bot_task.done():
            await bot.close()
            try:
                await bot_task
            except asyncio.CancelledError:
                pass
        else:
            # The bot exited on its own (e.g. invalid token); surface the error.
            bot_task.result()
    finally:
        if not shutdown_task.done():
            shutdown_task.cancel()
        if not bot_task.done():
            await bot.close()
            try:
                await bot_task
            except asyncio.CancelledError:
                pass
        logger.info("Shutdown complete")


def main() -> None:
    """CLI entry point."""
    try:
        asyncio.run(run_bot())
    except KeyboardInterrupt:
        pass
    except ValidationError as exc:
        print(
            f"Configuration error: {exc}\nCheck your .env file (see .env.example).",
            file=sys.stderr,
        )
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
