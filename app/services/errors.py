"""Domain errors raised by application services."""

from __future__ import annotations


class ServiceError(Exception):
    """Base class for business-rule errors raised by services."""


class TemplateError(ServiceError):
    """Base class for template errors."""


class InvalidTemplateNameError(TemplateError):
    """Template name is empty or too long."""


class InvalidTemplateContentError(TemplateError):
    """Template content is empty, too long, or invalid."""


class InvalidTemplateUpdateError(TemplateError):
    """Template edit request did not include any fields to update."""


class DuplicateTemplateNameError(TemplateError):
    """Another template already uses the requested name."""


class TemplateNotFoundError(TemplateError):
    """No template exists with the requested name."""
