"""add kingshot content to templates

Revision ID: 058b482513d5
Revises: ad1798a330c2
Create Date: 2026-12-17 07:23:02.104990

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '058b482513d5'
down_revision: Union[str, Sequence[str], None] = 'ad1798a330c2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add the Kingshot copy message column.

    A temporary server default lets existing databases add the NOT NULL
    column; it is removed afterwards so the schema matches the model.
    Existing templates get an empty value and must be edited to set their
    Kingshot message.
    """
    with op.batch_alter_table('templates') as batch_op:
        batch_op.add_column(
            sa.Column(
                'kingshot_content',
                sa.Text(),
                nullable=False,
                server_default=sa.text("''"),
            )
        )
    with op.batch_alter_table('templates') as batch_op:
        batch_op.alter_column(
            'kingshot_content',
            existing_type=sa.Text(),
            server_default=None,
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('templates') as batch_op:
        batch_op.drop_column('kingshot_content')
