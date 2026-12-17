from app.bot.client import KingshotBot
from app.bot.extensions import iter_extension_names, load_extensions
from app.core.config import Settings


def test_hello_extension_is_discovered():
    assert "app.bot.commands.hello" in iter_extension_names()


async def test_hello_command_is_registered():
    bot = KingshotBot(
        Settings(
            _env_file=None,
            discord_token="test-token",
            discord_guild_id=1,
            database_url="sqlite+aiosqlite:///:memory:",
        )
    )
    try:
        await load_extensions(bot)
        command_names = [command.name for command in bot.tree.get_commands()]
        assert "hello" in command_names
    finally:
        await bot.close()
