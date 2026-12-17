"""ORM models.

Importing this package registers every model on ``Base.metadata`` so
Alembic autogenerate and test schema creation see the full schema.
"""

from app.database.models.template import Template

__all__ = ["Template"]
