"""Чертёж к вопросу повторения

Revision ID: c4d8e2f6a1b5
Revises: b7e3c5d2a914
Create Date: 2026-10-17 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'c4d8e2f6a1b5'
down_revision: Union[str, Sequence[str], None] = 'b7e3c5d2a914'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('review_questions', sa.Column('figure', sa.String(length=200), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('review_questions', 'figure')
