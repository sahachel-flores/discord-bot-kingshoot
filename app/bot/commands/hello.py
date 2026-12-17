"""Basic health-check command."""

import discord
from discord import app_commands
from discord.ext import commands


class HelloCog(commands.Cog):
    """Simple command to verify the bot is online."""

    @app_commands.command(
        name="hello", description="Check that the Kingshot Assistant is online."
    )
    async def hello(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message(
            "Hello from Kingshot Assistant!", ephemeral=True
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(HelloCog(bot))
