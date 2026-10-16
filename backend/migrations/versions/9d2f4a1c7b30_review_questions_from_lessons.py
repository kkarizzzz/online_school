"""Вопросы повторения из сценариев уроков: уровень, урок, ключ источника

Revision ID: 9d2f4a1c7b30
Revises: 4b1ea043e173
Create Date: 2026-10-15 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '9d2f4a1c7b30'
down_revision: Union[str, Sequence[str], None] = '4b1ea043e173'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('review_questions', sa.Column('level', sa.Integer(), nullable=True))
    op.add_column('review_questions', sa.Column('lesson_id', sa.String(length=16), nullable=True))
    op.add_column('review_questions', sa.Column('source_key', sa.String(length=64), nullable=True))
    op.create_unique_constraint(op.f('uq_review_questions_source_key'), 'review_questions', ['source_key'])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(op.f('uq_review_questions_source_key'), 'review_questions', type_='unique')
    op.drop_column('review_questions', 'source_key')
    op.drop_column('review_questions', 'lesson_id')
    op.drop_column('review_questions', 'level')
