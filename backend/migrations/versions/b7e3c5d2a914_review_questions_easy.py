"""Лёгкие вопросы повторения (режим «Разминка»)

Revision ID: b7e3c5d2a914
Revises: 9d2f4a1c7b30
Create Date: 2026-10-16 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'b7e3c5d2a914'
down_revision: Union[str, Sequence[str], None] = '9d2f4a1c7b30'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('review_questions', sa.Column('easy', sa.Boolean(), server_default=sa.text('false'), nullable=False))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('review_questions', 'easy')
