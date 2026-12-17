"""Supported announcement template variables and content validation."""

from __future__ import annotations

import re

from app.services.errors import InvalidTemplateContentError

SUPPORTED_VARIABLES: dict[str, str] = {
    "event_name": "Name of the event.",
    "event_date": "Date of the event occurrence in UTC.",
    "event_time": "Start time of the event occurrence in UTC.",
    "time_until_event": "Time remaining until the event starts.",
    "assigned_officer": "Officer assigned to the event, when assignment is available.",
}

_VARIABLE_PATTERN = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


class UnknownTemplateVariablesError(InvalidTemplateContentError):
    """Template content references variables that are not supported."""

    def __init__(self, unknown_variables: list[str]) -> None:
        self.unknown_variables = sorted(set(unknown_variables))
        unknown = ", ".join(f"{{{name}}}" for name in self.unknown_variables)
        supported = ", ".join(f"{{{name}}}" for name in SUPPORTED_VARIABLES)
        super().__init__(
            f"Unsupported template variable(s): {unknown}. "
            f"Supported variables: {supported}."
        )


def extract_variables(content: str) -> list[str]:
    """Return variable names referenced in template content, in order."""
    return _VARIABLE_PATTERN.findall(content)


def find_unknown_variables(content: str) -> list[str]:
    """Return sorted unsupported variable names referenced in the content."""
    return sorted(
        {name for name in extract_variables(content) if name not in SUPPORTED_VARIABLES}
    )


def validate_template_content(content: str) -> None:
    """Validate template content, raising a TemplateError on problems."""
    if not content.strip():
        raise InvalidTemplateContentError("Template content cannot be empty.")
    unknown = find_unknown_variables(content)
    if unknown:
        raise UnknownTemplateVariablesError(unknown)
