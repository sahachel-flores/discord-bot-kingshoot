import pytest
from sqlalchemy.exc import IntegrityError

from app.database.repositories import TemplateRepository


async def test_repository_crud_round_trip(database):
    async with database.session_factory() as session:
        repository = TemplateRepository(session)
        created = await repository.create(
            name="Bear Hunt",
            content="Hello {event_name}",
            kingshot_content="Short {event_name}",
        )
        await session.commit()
        assert created.id is not None
        assert created.is_active is True
        assert created.created_at is not None
        template_id = created.id

    async with database.session_factory() as session:
        repository = TemplateRepository(session)
        fetched = await repository.get_by_id(template_id)
        assert fetched is not None
        assert fetched.name == "Bear Hunt"
        assert fetched.content == "Hello {event_name}"
        assert fetched.kingshot_content == "Short {event_name}"
        assert await repository.get_by_name("Bear Hunt") is fetched
        assert await repository.get_by_name("Missing") is None

        updated = await repository.update(
            fetched,
            name="Renamed",
            content="Updated",
            kingshot_content="Updated short",
            is_active=False,
        )
        await session.commit()
        assert updated.name == "Renamed"
        assert updated.content == "Updated"
        assert updated.kingshot_content == "Updated short"
        assert updated.is_active is False

    async with database.session_factory() as session:
        repository = TemplateRepository(session)
        listed = await repository.list_all()
        assert [template.name for template in listed] == ["Renamed"]
        assert await repository.get_by_id(template_id) is not None
        await repository.delete(listed[0])
        await session.commit()

    async with database.session_factory() as session:
        repository = TemplateRepository(session)
        assert await repository.list_all() == []
        assert await repository.get_by_id(template_id) is None


async def test_repository_lists_templates_sorted_by_name(database):
    async with database.session_factory() as session:
        repository = TemplateRepository(session)
        await repository.create(name="Zeta", content="Z", kingshot_content="Z")
        await repository.create(name="Alpha", content="A", kingshot_content="A")
        await repository.create(name="Bear", content="B", kingshot_content="B")
        await session.commit()

    async with database.session_factory() as session:
        repository = TemplateRepository(session)
        templates = await repository.list_all()
        assert [template.name for template in templates] == [
            "Alpha",
            "Bear",
            "Zeta",
        ]


async def test_repository_rejects_duplicate_name(database):
    async with database.session_factory() as session:
        repository = TemplateRepository(session)
        await repository.create(
            name="Bear Hunt", content="First", kingshot_content="First"
        )
        await session.commit()

    async with database.session_factory() as session:
        repository = TemplateRepository(session)
        with pytest.raises(IntegrityError):
            await repository.create(
                name="Bear Hunt", content="Second", kingshot_content="Second"
            )
            await session.commit()
