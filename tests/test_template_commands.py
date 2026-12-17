from types import SimpleNamespace

import pytest_asyncio

from app.bot.client import KingshotBot
from app.bot.commands.template import TemplateCog, format_template_list
from app.bot.extensions import load_extensions
from app.core.permissions import OFFICER_ONLY_MESSAGE
from app.database.models.template import Template


class FakeResponse:
    def __init__(self) -> None:
        self.messages: list[tuple[str, bool]] = []

    async def send_message(self, content: str, *, ephemeral: bool = False) -> None:
        self.messages.append((content, ephemeral))


class FakeInteraction:
    def __init__(self, user_id: int) -> None:
        self.user = SimpleNamespace(id=user_id)
        self.response = FakeResponse()


@pytest_asyncio.fixture
async def bot(make_settings, database):
    settings = make_settings(officer_user_ids="111,222")
    bot = KingshotBot(settings, database=database)
    try:
        yield bot
    finally:
        await bot.close()


@pytest_asyncio.fixture
async def cog(bot: KingshotBot) -> TemplateCog:
    return TemplateCog(bot)


async def test_template_group_is_registered_with_subcommands(bot):
    await load_extensions(bot)

    group = bot.tree.get_command("template")
    assert group is not None
    assert {command.name for command in group.commands} == {
        "create",
        "edit",
        "list",
    }
    assert len(group.description) <= 100
    for command in group.commands:
        assert len(command.description) <= 100
        for parameter in command.parameters:
            assert len(parameter.description) <= 100


async def test_officer_can_create_edit_and_list_templates(bot, cog):
    create_interaction = FakeInteraction(user_id=111)
    await TemplateCog.create.callback(
        cog,
        create_interaction,
        name="Bear Hunt",
        content="Hello {event_name}",
        kingshot_content="Short {event_name}",
    )
    assert create_interaction.response.messages == [
        ("✅ Template 'Bear Hunt' created.", True)
    ]

    edit_interaction = FakeInteraction(user_id=222)
    await TemplateCog.edit.callback(
        cog,
        edit_interaction,
        name="Bear Hunt",
        content="Updated {event_name}",
        kingshot_content="Updated short {event_name}",
        is_active=False,
    )
    assert edit_interaction.response.messages == [
        ("✅ Template 'Bear Hunt' updated (inactive).", True)
    ]

    list_interaction = FakeInteraction(user_id=111)
    await TemplateCog.list_templates.callback(cog, list_interaction)
    content, ephemeral = list_interaction.response.messages[0]
    assert ephemeral is True
    assert "Bear Hunt" in content
    assert "(inactive)" in content
    assert "Updated {event_name}" in content
    assert "Updated short {event_name}" in content
    assert "Kingshot" in content


async def test_non_officer_cannot_manage_templates(bot, cog):
    interaction = FakeInteraction(user_id=999)

    await TemplateCog.create.callback(
        cog, interaction, name="Nope", content="Nope", kingshot_content="Nope"
    )

    assert interaction.response.messages == [(OFFICER_ONLY_MESSAGE, True)]
    assert await bot.template_service.list_templates() == []


async def test_unknown_variable_error_is_reported_and_nothing_saved(bot, cog):
    interaction = FakeInteraction(user_id=111)

    await TemplateCog.create.callback(
        cog,
        interaction,
        name="Bad",
        content="Hi {boss_name}",
        kingshot_content="Short",
    )

    content, ephemeral = interaction.response.messages[0]
    assert ephemeral is True
    assert "{boss_name}" in content
    assert await bot.template_service.list_templates() == []


async def test_kingshot_content_over_limit_is_reported_and_nothing_saved(bot, cog):
    interaction = FakeInteraction(user_id=111)

    await TemplateCog.create.callback(
        cog,
        interaction,
        name="Too long",
        content="Normal message",
        kingshot_content="x" * 301,
    )

    content, ephemeral = interaction.response.messages[0]
    assert ephemeral is True
    assert "300" in content
    assert await bot.template_service.list_templates() == []


async def test_list_templates_when_empty(cog):
    interaction = FakeInteraction(user_id=111)

    await TemplateCog.list_templates.callback(cog, interaction)

    assert interaction.response.messages == [
        ("No templates have been created yet.", True)
    ]


async def test_edit_missing_template_returns_ephemeral_error(cog):
    interaction = FakeInteraction(user_id=111)

    await TemplateCog.edit.callback(
        cog, interaction, name="Missing", content="New content"
    )

    content, ephemeral = interaction.response.messages[0]
    assert ephemeral is True
    assert "was not found" in content


def test_format_template_list_truncates_long_content():
    template = Template(
        name="Bear Hunt",
        content="x" * 200,
        kingshot_content="Copy {event_name}",
        is_active=True,
    )

    text = format_template_list([template])

    assert "**Bear Hunt** (active)" in text
    assert "Kingshot" in text
    assert "Copy {event_name}" in text
    assert len(text) < 300
