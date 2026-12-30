"""ЕГЭ 2027: 20 номеров профильной математики, перенумерация банка, шкала на 33 балла

Структура — по проекту демоверсии и спецификации ФИПИ 2027 (docs/ege-2027.md):
новые № 6 (случайные величины) и № 17 (моделирование), финансовая задача № 16 → № 13 с кратким ответом,
бывший № 12 (наибольшее и наименьшее значение) вошёл в № 9, остальные номера сдвинулись.

Revision ID: e2027a1b2c3d
Revises: c4d8e2f6a1b5
Create Date: 2026-10-18 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'e2027a1b2c3d'
down_revision: Union[str, Sequence[str], None] = 'c4d8e2f6a1b5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# номер 2026 → номер 2027 (как app/services/exam_structure.py; в миграции — копия, чтобы она не зависела от кода)
FROM_2026 = {1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 7, 7: 8, 8: 9, 9: 10, 10: 11, 11: 12, 12: 9,
             13: 14, 14: 15, 15: 16, 16: 13, 17: 18, 18: 19, 19: 20}

NUMBERS_2027 = [
    (1, 1, 1, 'Планиметрия'),
    (2, 1, 1, 'Векторы'),
    (3, 1, 1, 'Стереометрия'),
    (4, 1, 1, 'Простая теория вероятностей'),
    (5, 1, 1, 'Сложная теория вероятностей'),
    (6, 1, 1, 'Случайные величины и распределения'),
    (7, 1, 1, 'Простейшие уравнения'),
    (8, 1, 1, 'Вычисления и преобразования'),
    (9, 1, 1, 'Производная и первообразная'),
    (10, 1, 1, 'Задачи с прикладным содержанием'),
    (11, 1, 1, 'Текстовые задачи'),
    (12, 1, 1, 'Графики функций'),
    (13, 1, 1, 'Финансовая математика'),
    (14, 2, 2, 'Уравнения'),
    (15, 2, 3, 'Стереометрия'),
    (16, 2, 2, 'Неравенства'),
    (17, 2, 2, 'Математическое моделирование'),
    (18, 2, 3, 'Планиметрия'),
    (19, 2, 4, 'Задачи с параметром'),
    (20, 2, 4, 'Числа и их свойства'),
]

NUMBERS_2026 = [
    (1, 1, 1, 'Планиметрия'), (2, 1, 1, 'Векторы'), (3, 1, 1, 'Стереометрия'),
    (4, 1, 1, 'Простая теория вероятностей'), (5, 1, 1, 'Сложная теория вероятностей'),
    (6, 1, 1, 'Простейшие уравнения'), (7, 1, 1, 'Вычисления и преобразования'),
    (8, 1, 1, 'Производная и первообразная'), (9, 1, 1, 'Задачи с прикладным содержанием'),
    (10, 1, 1, 'Текстовые задачи'), (11, 1, 1, 'Графики функций'),
    (12, 1, 1, 'Наибольшее и наименьшее значение функций'), (13, 2, 2, 'Уравнения'), (14, 2, 3, 'Стереометрия'),
    (15, 2, 2, 'Неравенства'), (16, 2, 2, 'Финансовая математика'), (17, 2, 3, 'Планиметрия'),
    (18, 2, 4, 'Задачи с параметром'), (19, 2, 4, 'Числа и их свойства'),
]

SCALE_2025 = [0, 6, 11, 17, 22, 27, 34, 40, 46, 52, 58, 64, 70, 72, 74, 76, 78, 80, 82, 84, 86, 88, 90, 92, 94,
              95, 96, 97, 98, 99, 100, 100, 100]


def _scale_2027() -> list[int]:
    """Оценочная шкала на 33 первичных балла: шкала 2025 года, растянутая по доле от максимума.
    Официальную ФИПИ публикует после экзамена — тогда её нужно заменить"""
    result = []
    for p in range(34):
        x = p * 32 / 33
        lo = int(x)
        hi = min(lo + 1, 32)
        result.append(round(SCALE_2025[lo] + (SCALE_2025[hi] - SCALE_2025[lo]) * (x - lo)))
    result[-1] = 100
    return result


def _case(mapping: dict[int, int]) -> str:
    return 'CASE task_number ' + ' '.join(f'WHEN {a} THEN {b}' for a, b in mapping.items()) + ' ELSE task_number END'


def _numbers(rows: list[tuple]) -> None:
    op.execute("DELETE FROM exam_numbers WHERE subject = 'math'")
    exam_numbers = sa.table(
        'exam_numbers', sa.column('subject'), sa.column('number'), sa.column('part'),
        sa.column('max_score'), sa.column('answer_type'), sa.column('title'),
    )
    op.bulk_insert(exam_numbers, [
        {'subject': 'math', 'number': n, 'part': part, 'max_score': score,
         'answer_type': 'short' if part == 1 else 'detailed', 'title': title}
        for n, part, score, title in rows
    ])


def upgrade() -> None:
    """Upgrade schema."""
    _numbers(NUMBERS_2027)

    # Финансовая задача (№ 16) становится № 13 с кратким ответом: годится только числовой ответ
    op.execute(r"""
        UPDATE tasks SET is_active = false
        WHERE subject = 'math' AND task_number = 16 AND (
            answer IS NULL OR jsonb_typeof(answer -> 'accepted') IS DISTINCT FROM 'array'
            OR jsonb_array_length(answer -> 'accepted') = 0
            OR EXISTS (SELECT 1 FROM jsonb_array_elements_text(answer -> 'accepted') a WHERE a !~ '^-?\d+([.,]\d+)?$')
        )
    """)
    op.execute("UPDATE tasks SET answer_type = 'short' WHERE subject = 'math' AND task_number = 16")

    op.execute(f"UPDATE tasks SET task_number = {_case(FROM_2026)} WHERE subject = 'math'")
    op.execute(f"UPDATE topics SET task_number = {_case(FROM_2026)} WHERE subject = 'math'")
    op.execute("""
        UPDATE tasks t SET part = e.part, max_score = e.max_score
        FROM exam_numbers e WHERE e.subject = t.subject AND e.number = t.task_number AND t.subject = 'math'
    """)

    score_scales = sa.table('score_scales', sa.column('subject'), sa.column('year'),
                            sa.column('primary_score'), sa.column('secondary_score'))
    op.bulk_insert(score_scales, [
        {'subject': 'math', 'year': 2027, 'primary_score': p, 'secondary_score': s} for p, s in enumerate(_scale_2027())
    ])
    op.execute("UPDATE achievements SET description = '10 верных задач с параметрами (№ 19)' WHERE code = 'param_guru'")


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DELETE FROM score_scales WHERE subject = 'math' AND year = 2027")
    # новых номеров в 2026 нет — их задания прячем; № 9 возвращаем в № 8 целиком (№ 12 не восстановить)
    back = {b: a for a, b in FROM_2026.items() if a != 12}
    op.execute("UPDATE tasks SET is_active = false WHERE subject = 'math' AND task_number IN (6, 17)")
    op.execute(f"UPDATE tasks SET task_number = {_case(back)} WHERE subject = 'math' AND task_number NOT IN (6, 17)")
    op.execute(f"UPDATE topics SET task_number = {_case(back)} WHERE subject = 'math' AND task_number NOT IN (6, 17)")
    op.execute("UPDATE tasks SET answer_type = 'detailed' WHERE subject = 'math' AND task_number = 16")
    _numbers(NUMBERS_2026)
    op.execute("""
        UPDATE tasks t SET part = e.part, max_score = e.max_score
        FROM exam_numbers e WHERE e.subject = t.subject AND e.number = t.task_number AND t.subject = 'math'
    """)
    op.execute("UPDATE achievements SET description = '10 верных задач с параметрами' WHERE code = 'param_guru'")
