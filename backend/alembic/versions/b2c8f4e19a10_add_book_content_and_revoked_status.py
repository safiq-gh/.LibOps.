"""Add book content and revoked borrow status

Revision ID: b2c8f4e19a10
Revises: a1aa643b2e00
Create Date: 2026-12-03 02:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b2c8f4e19a10'
down_revision: Union[str, Sequence[str], None] = 'a1aa643b2e00'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('books', sa.Column('content', sa.Text(), nullable=True))
    with op.get_context().autocommit_block():
        op.execute("ALTER TYPE status ADD VALUE IF NOT EXISTS 'REVOKED'")


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('books', 'content')
