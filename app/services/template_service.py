"""Business logic for announcement templates."""

from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.database.models.template import Template
from app.database.repositories.template_repository import TemplateRepository
from app.services.errors import (
    DuplicateTemplateNameError,
    InvalidTemplateContentError,
    InvalidTemplateNameError,
    InvalidTemplateUpdateError,
    TemplateNotFoundError,
)
from app.services.template_variables import validate_template_content

MAX_TEMPLATE_NAME_LENGTH = 100
MAX_TEMPLATE_CONTENT_LENGTH = 2000
MAX_KINGSHOT_CONTENT_LENGTH = 300


def normalize_template_name(name: str) -> str:
    """Normalize and validate a template name."""
    normalized = " ".join(name.split())
    if not normalized:
        raise InvalidTemplateNameError("Template name cannot be empty.")
    if len(normalized) > MAX_TEMPLATE_NAME_LENGTH:
        raise InvalidTemplateNameError(
            f"Template name must be at most {MAX_TEMPLATE_NAME_LENGTH} characters."
        )
    return normalized


def normalize_template_content(content: str) -> str:
    """Normalize and validate template content."""
    normalized = content.strip()
    if not normalized:
        raise InvalidTemplateContentError("Template content cannot be empty.")
    if len(normalized) > MAX_TEMPLATE_CONTENT_LENGTH:
        raise InvalidTemplateContentError(
            "Template content must be at most "
            f"{MAX_TEMPLATE_CONTENT_LENGTH} characters (Discord's message limit)."
        )
    validate_template_content(normalized)
    return normalized


def normalize_kingshot_content(content: str) -> str:
    """Normalize and validate the short copy message for Kingshot."""
    normalized = content.strip()
    if not normalized:
        raise InvalidTemplateContentError("Kingshot message cannot be empty.")
    if len(normalized) > MAX_KINGSHOT_CONTENT_LENGTH:
        raise InvalidTemplateContentError(
            "Kingshot message must be at most "
            f"{MAX_KINGSHOT_CONTENT_LENGTH} characters "
            "(Kingshot alliance chat limit)."
        )
    validate_template_content(normalized)
    return normalized


class TemplateService:
    """Application workflows for creating, editing, and listing templates."""

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def create_template(
        self, *, name: str, content: str, kingshot_content: str
    ) -> Template:
        """Create a new active template after validating name and content."""
        normalized_name = normalize_template_name(name)
        normalized_content = normalize_template_content(content)
        normalized_kingshot_content = normalize_kingshot_content(kingshot_content)
        async with self._session_factory() as session:
            repository = TemplateRepository(session)
            if await repository.get_by_name(normalized_name) is not None:
                raise DuplicateTemplateNameError(
                    f"A template named '{normalized_name}' already exists."
                )
            try:
                template = await repository.create(
                    name=normalized_name,
                    content=normalized_content,
                    kingshot_content=normalized_kingshot_content,
                )
                await session.commit()
            except IntegrityError as exc:
                await session.rollback()
                raise DuplicateTemplateNameError(
                    f"A template named '{normalized_name}' already exists."
                ) from exc
            return template

    async def edit_template(
        self,
        *,
        name: str,
        content: str | None = None,
        kingshot_content: str | None = None,
        new_name: str | None = None,
        is_active: bool | None = None,
    ) -> Template:
        """Update a template's content, Kingshot content, name, and/or active flag."""
        if (
            content is None
            and kingshot_content is None
            and new_name is None
            and is_active is None
        ):
            raise InvalidTemplateUpdateError(
                "Provide at least one of content, kingshot_content, new_name, "
                "or is_active to update."
            )
        lookup_name = normalize_template_name(name)
        normalized_new_name = (
            normalize_template_name(new_name) if new_name is not None else None
        )
        normalized_content = (
            normalize_template_content(content) if content is not None else None
        )
        normalized_kingshot_content = (
            normalize_kingshot_content(kingshot_content)
            if kingshot_content is not None
            else None
        )
        duplicate_name = normalized_new_name or lookup_name
        async with self._session_factory() as session:
            repository = TemplateRepository(session)
            template = await repository.get_by_name(lookup_name)
            if template is None:
                raise TemplateNotFoundError(f"Template '{lookup_name}' was not found.")
            if normalized_new_name is not None and normalized_new_name != template.name:
                if await repository.get_by_name(normalized_new_name) is not None:
                    raise DuplicateTemplateNameError(
                        f"A template named '{normalized_new_name}' already exists."
                    )
            try:
                await repository.update(
                    template,
                    name=normalized_new_name,
                    content=normalized_content,
                    kingshot_content=normalized_kingshot_content,
                    is_active=is_active,
                )
                await session.commit()
            except IntegrityError as exc:
                await session.rollback()
                raise DuplicateTemplateNameError(
                    f"A template named '{duplicate_name}' already exists."
                ) from exc
            return template

    async def list_templates(self) -> list[Template]:
        """Return all templates sorted by name."""
        async with self._session_factory() as session:
            repository = TemplateRepository(session)
            return await repository.list_all()
