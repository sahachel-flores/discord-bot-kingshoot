from app.core.config import Settings
from app.main import KingshotBot


async def test_hello_command_is_registered():
    bot = KingshotBot(
        Settings(_env_file=None, discord_token="test-token", discord_guild_id=1)
    )
    try:
        await bot.load_extension("app.bot.commands.hello")
        command_names = [command.name for command in bot.tree.get_commands()]
        assert "hello" in command_names
    finally:
        await bot.close()
