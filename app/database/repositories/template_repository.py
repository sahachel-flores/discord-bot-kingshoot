"""Database access for announcement templates."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.template import Template


class TemplateRepository:
    """CRUD operations for ``Template`` records.

    The repository operates on the session it is given and flushes changes;
    the calling service owns commit and rollback boundaries.
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, template_id: int) -> Template | None:
        return await self._session.get(Template, template_id)

    async def get_by_name(self, name: str) -> Template | None:
        result = await self._session.execute(
            select(Template).where(Template.name == name)
        )
        return result.scalar_one_or_none()

    async def list_all(self) -> list[Template]:
        result = await self._session.execute(select(Template).order_by(Template.name))
        return list(result.scalars().all())

    async def create(
        self,
        *,
        name: str,
        content: str,
        kingshot_content: str,
        is_active: bool = True,
    ) -> Template:
        template = Template(
            name=name,
            content=content,
            kingshot_content=kingshot_content,
            is_active=is_active,
        )
        self._session.add(template)
        await self._session.flush()
        return template

    async def update(
        self,
        template: Template,
        *,
        name: str | None = None,
        content: str | None = None,
        kingshot_content: str | None = None,
        is_active: bool | None = None,
    ) -> Template:
        if name is not None:
            template.name = name
        if content is not None:
            template.content = content
        if kingshot_content is not None:
            template.kingshot_content = kingshot_content
        if is_active is not None:
            template.is_active = is_active
        await self._session.flush()
        return template

    async def delete(self, template: Template) -> None:
        await self._session.delete(template)
        await self._session.flush()
