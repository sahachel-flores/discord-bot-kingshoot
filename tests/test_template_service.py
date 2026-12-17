import pytest

from app.database import models  # noqa: F401  # register models on Base.metadata
from app.database.base import Base
from app.database.session import Database
from app.services.errors import (
    DuplicateTemplateNameError,
    InvalidTemplateContentError,
    InvalidTemplateNameError,
    InvalidTemplateUpdateError,
    TemplateNotFoundError,
)
from app.services.template_service import TemplateService
from app.services.template_variables import UnknownTemplateVariablesError


async def test_create_template_persists_and_normalizes_name(template_service):
    created = await template_service.create_template(
        name="  Bear   Hunt Reminder  ",
        content="  {event_name} starts at {event_time}  ",
    )
    assert created.id is not None
    assert created.name == "Bear Hunt Reminder"
    assert created.content == "{event_name} starts at {event_time}"
    assert created.is_active is True

    templates = await template_service.list_templates()
    assert [template.name for template in templates] == ["Bear Hunt Reminder"]


async def test_create_template_rejects_duplicate_name(template_service):
    await template_service.create_template(name="Bear Hunt", content="First")

    with pytest.raises(DuplicateTemplateNameError, match="already exists"):
        await template_service.create_template(name="Bear Hunt", content="Second")

    assert len(await template_service.list_templates()) == 1


async def test_create_template_rejects_unknown_variables(template_service):
    with pytest.raises(UnknownTemplateVariablesError) as exc_info:
        await template_service.create_template(
            name="Bad",
            content="{event_name} {player_name} {boss_hp}",
        )

    assert exc_info.value.unknown_variables == ["boss_hp", "player_name"]
    assert await template_service.list_templates() == []


async def test_create_template_rejects_blank_name_and_content(template_service):
    with pytest.raises(InvalidTemplateNameError):
        await template_service.create_template(name="   ", content="Hello")

    with pytest.raises(InvalidTemplateContentError):
        await template_service.create_template(name="Valid", content="   ")


async def test_create_template_rejects_content_over_discord_limit(template_service):
    with pytest.raises(InvalidTemplateContentError, match="2000"):
        await template_service.create_template(name="Too long", content="x" * 2001)


async def test_edit_template_updates_content_name_and_active_flag(template_service):
    await template_service.create_template(
        name="Bear Hunt", content="Old {event_name}"
    )

    edited = await template_service.edit_template(
        name="Bear Hunt",
        content="New {event_name}",
        new_name="Bear Hunt Reminder",
        is_active=False,
    )

    assert edited.name == "Bear Hunt Reminder"
    assert edited.content == "New {event_name}"
    assert edited.is_active is False
    templates = await template_service.list_templates()
    assert [template.name for template in templates] == ["Bear Hunt Reminder"]


async def test_edit_template_can_keep_same_name_and_toggle_active(template_service):
    await template_service.create_template(name="Bear Hunt", content="Hi")

    edited = await template_service.edit_template(
        name="Bear Hunt", new_name=" Bear Hunt ", is_active=False
    )

    assert edited.name == "Bear Hunt"
    assert edited.is_active is False


async def test_edit_template_rejects_unknown_variable_without_changes(
    template_service,
):
    await template_service.create_template(
        name="Bear Hunt", content="Valid {event_name}"
    )

    with pytest.raises(UnknownTemplateVariablesError):
        await template_service.edit_template(name="Bear Hunt", content="Bad {oops}")

    templates = await template_service.list_templates()
    assert templates[0].content == "Valid {event_name}"


async def test_edit_template_requires_at_least_one_update(template_service):
    await template_service.create_template(name="Bear Hunt", content="Hi")

    with pytest.raises(InvalidTemplateUpdateError):
        await template_service.edit_template(name="Bear Hunt")


async def test_edit_template_rejects_missing_template(template_service):
    with pytest.raises(TemplateNotFoundError):
        await template_service.edit_template(name="Missing", content="New")


async def test_edit_template_rejects_renaming_to_existing_name(template_service):
    await template_service.create_template(name="One", content="Hi")
    await template_service.create_template(name="Two", content="Hi")

    with pytest.raises(DuplicateTemplateNameError):
        await template_service.edit_template(name="One", new_name="Two")

    names = [template.name for template in await template_service.list_templates()]
    assert names == ["One", "Two"]


async def test_created_template_persists_across_database_reopen(tmp_path):
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'persistence.db'}"

    first_database = Database(database_url)
    async with first_database.engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    try:
        first_service = TemplateService(first_database.session_factory)
        await first_service.create_template(
            name="Bear Hunt", content="Hello {event_name}"
        )
    finally:
        await first_database.dispose()

    second_database = Database(database_url)
    try:
        second_service = TemplateService(second_database.session_factory)
        templates = await second_service.list_templates()
        assert [template.name for template in templates] == ["Bear Hunt"]
        assert templates[0].content == "Hello {event_name}"
    finally:
        await second_database.dispose()
