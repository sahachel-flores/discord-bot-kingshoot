"""Slash commands for managing announcement templates."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from app.core.permissions import OFFICER_ONLY_MESSAGE, is_officer
from app.database.models.template import Template
from app.services.errors import TemplateError
from app.services.template_service import MAX_KINGSHOT_CONTENT_LENGTH

if TYPE_CHECKING:
    from app.bot.client import KingshotBot

logger = logging.getLogger(__name__)


def _preview(text: str, limit: int = 80) -> str:
    preview = " ".join(text.split())
    if len(preview) > limit:
        preview = preview[: limit - 1] + "…"
    return preview


def format_template_list(templates: list[Template]) -> str:
    """Render templates as a concise Discord-friendly list."""
    lines = ["**Announcement templates**"]
    for template in templates:
        status = "active" if template.is_active else "inactive"
        lines.append(
            f"• **{template.name}** ({status}) — {_preview(template.content)}"
        )
        kingshot_content = template.kingshot_content or ""
        lines.append(
            f"  ↳ Kingshot ({len(kingshot_content)}/"
            f"{MAX_KINGSHOT_CONTENT_LENGTH}): {_preview(kingshot_content)}"
        )
    text = "\n".join(lines)
    if len(text) > 1900:
        text = text[:1899] + "…"
    return text


class TemplateCog(commands.Cog):
    """Officer commands for creating, editing, and listing templates."""

    template_group = app_commands.Group(
        name="template", description="Manage announcement templates."
    )

    def __init__(self, bot: KingshotBot) -> None:
        self.bot = bot

    async def _check_officer(self, interaction: discord.Interaction) -> bool:
        if is_officer(interaction.user, self.bot.settings):
            return True
        await interaction.response.send_message(OFFICER_ONLY_MESSAGE, ephemeral=True)
        return False

    @template_group.command(
        name="create", description="Create an announcement template."
    )
    @app_commands.describe(
        name="Unique template name, e.g. 'Bear Hunt Reminder'.",
        content="Normal Discord message; supports variables like {event_name}.",
        kingshot_content="Message to copy into Kingshot (max 300 chars).",
    )
    async def create(
        self,
        interaction: discord.Interaction,
        name: str,
        content: str,
        kingshot_content: str,
    ) -> None:
        if not await self._check_officer(interaction):
            return
        try:
            template = await self.bot.template_service.create_template(
                name=name, content=content, kingshot_content=kingshot_content
            )
        except TemplateError as exc:
            await interaction.response.send_message(f"❌ {exc}", ephemeral=True)
            return
        await interaction.response.send_message(
            f"✅ Template '{template.name}' created.", ephemeral=True
        )

    @template_group.command(name="edit", description="Edit an existing template.")
    @app_commands.describe(
        name="Name of the template to edit.",
        content="New normal Discord message (optional).",
        kingshot_content="New Kingshot copy message (optional, max 300 chars).",
        new_name="New template name (optional).",
        is_active="Whether the template is active (optional).",
    )
    async def edit(
        self,
        interaction: discord.Interaction,
        name: str,
        content: str | None = None,
        kingshot_content: str | None = None,
        new_name: str | None = None,
        is_active: bool | None = None,
    ) -> None:
        if not await self._check_officer(interaction):
            return
        try:
            template = await self.bot.template_service.edit_template(
                name=name,
                content=content,
                kingshot_content=kingshot_content,
                new_name=new_name,
                is_active=is_active,
            )
        except TemplateError as exc:
            await interaction.response.send_message(f"❌ {exc}", ephemeral=True)
            return
        status = "active" if template.is_active else "inactive"
        await interaction.response.send_message(
            f"✅ Template '{template.name}' updated ({status}).", ephemeral=True
        )

    @template_group.command(name="list", description="List announcement templates.")
    async def list_templates(self, interaction: discord.Interaction) -> None:
        if not await self._check_officer(interaction):
            return
        try:
            templates = await self.bot.template_service.list_templates()
        except TemplateError as exc:
            await interaction.response.send_message(f"❌ {exc}", ephemeral=True)
            return
        if not templates:
            await interaction.response.send_message(
                "No templates have been created yet.", ephemeral=True
            )
            return
        await interaction.response.send_message(
            format_template_list(templates), ephemeral=True
        )


async def setup(bot: KingshotBot) -> None:
    await bot.add_cog(TemplateCog(bot))
