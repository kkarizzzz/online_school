"""Утверждённый КИМ ЕГЭ 2027: снова 19 номеров и 32 первичных балла, нумерация 2026 года

ФИПИ, 13.11.2026: «Изменения структуры и содержания КИМ отсутствуют» (docs/ege-2027.md). Обратный ход к e2027a1b2c3d:
№ 9 делится на № 8 и № 12 по исходному номеру шаблона, финансовая задача № 13 — снова № 16 с развёрнутым ответом.
Задания проекта № 6 и № 17 не удаляются: получают номера 106 и 117 и становятся неактивными.
Ответы, попытки и прогресс учеников ссылаются на id заданий и тем, поэтому не меняются.

После миграции: import_content, import_bank, build_variants (программа, банк и варианты на 19 заданий).

Revision ID: a19f2027c3d4
Revises: f2027d1e2f3a
Create Date: 2026-12-30 07:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'a19f2027c3d4'
down_revision: Union[str, Sequence[str], None] = 'f2027d1e2f3a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# номер проекта КИМ (20 заданий) → утверждённый номер. № 9 — отдельно: в нём были бывшие № 8 и № 12
FROM_DRAFT = {6: 106, 7: 6, 8: 7, 10: 9, 11: 10, 12: 11, 13: 16, 14: 13, 15: 14, 16: 15, 17: 117, 18: 17, 19: 18, 20: 19}

NUMBERS = [
    (1, 1, 1, 'Планиметрия'), (2, 1, 1, 'Векторы'), (3, 1, 1, 'Стереометрия'),
    (4, 1, 1, 'Простая теория вероятностей'), (5, 1, 1, 'Сложная теория вероятностей'),
    (6, 1, 1, 'Простейшие уравнения'), (7, 1, 1, 'Вычисления и преобразования'),
    (8, 1, 1, 'Производная и первообразная'), (9, 1, 1, 'Задачи с прикладным содержанием'),
    (10, 1, 1, 'Текстовые задачи'), (11, 1, 1, 'Графики функций'),
    (12, 1, 1, 'Наибольшее и наименьшее значение функций'), (13, 2, 2, 'Уравнения'), (14, 2, 3, 'Стереометрия'),
    (15, 2, 2, 'Неравенства'), (16, 2, 2, 'Финансовая математика'), (17, 2, 3, 'Планиметрия'),
    (18, 2, 4, 'Задачи с параметром'), (19, 2, 4, 'Числа и их свойства'),
]
NUMBERS_DRAFT = [
    (1, 1, 1, 'Планиметрия'), (2, 1, 1, 'Векторы'), (3, 1, 1, 'Стереометрия'),
    (4, 1, 1, 'Простая теория вероятностей'), (5, 1, 1, 'Сложная теория вероятностей'),
    (6, 1, 1, 'Случайные величины и распределения'), (7, 1, 1, 'Простейшие уравнения'),
    (8, 1, 1, 'Вычисления и преобразования'), (9, 1, 1, 'Производная и первообразная'),
    (10, 1, 1, 'Задачи с прикладным содержанием'), (11, 1, 1, 'Текстовые задачи'), (12, 1, 1, 'Графики функций'),
    (13, 1, 1, 'Финансовая математика'), (14, 2, 2, 'Уравнения'), (15, 2, 3, 'Стереометрия'), (16, 2, 2, 'Неравенства'),
    (17, 2, 2, 'Математическое моделирование'), (18, 2, 3, 'Планиметрия'), (19, 2, 4, 'Задачи с параметром'),
    (20, 2, 4, 'Числа и их свойства'),
]

# Шкала 2026 года (совпадает со шкалой 2025). На 2027 год Рособрнадзор её ещё не опубликовал — когда выйдет, добавить год 2027
SCALE_2026 = [0, 6, 11, 17, 22, 27, 34, 40, 46, 52, 58, 64, 70, 72, 74, 76, 78, 80, 82, 84, 86, 88, 90, 92, 94,
              95, 96, 97, 98, 99, 100, 100, 100]
# Прежняя оценка на 33 балла — для отката
SCALE_DRAFT = [0, 6, 11, 16, 21, 26, 33, 39, 45, 50, 56, 62, 68, 71, 73, 75, 77, 79, 81, 83, 85, 87, 89, 91, 93,
               94, 95, 96, 97, 98, 99, 100, 100, 100]

# Бывший № 12 внутри № 9: шаблон банка «12.…» / «manual.12», код демо-задания «12-…» / «math-12-…»
WAS_12 = r"""(coalesce(raw ->> 'template', '') ~ '^(manual\.)?12(\.|$)'
              OR (raw ->> 'template' IS NULL AND coalesce(external_id, '') ~ '^(math-)?12-'))"""

NO_ATTEMPTS = 'NOT EXISTS (SELECT 1 FROM attempts a WHERE a.set_id = i.set_id)'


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


def _scale(drop_year: int, year: int, scale: list[int]) -> None:
    op.execute(f"DELETE FROM score_scales WHERE subject = 'math' AND year IN ({drop_year}, {year})")
    score_scales = sa.table('score_scales', sa.column('subject'), sa.column('year'),
                            sa.column('primary_score'), sa.column('secondary_score'))
    op.bulk_insert(score_scales, [
        {'subject': 'math', 'year': year, 'primary_score': p, 'secondary_score': s} for p, s in enumerate(scale)
    ])


def _parts_and_scores() -> None:
    op.execute("""
        UPDATE tasks t SET part = e.part, max_score = e.max_score
        FROM exam_numbers e WHERE e.subject = t.subject AND e.number = t.task_number AND t.subject = 'math'
    """)
    # Свои баллы у задания в наборе есть только в вариантах. Наборы с попытками не трогаем: там баллы уже учтены
    op.execute(f"""
        UPDATE task_set_items i SET max_score = t.max_score
        FROM tasks t WHERE t.id = i.task_id AND t.subject = 'math' AND i.max_score IS NOT NULL
          AND i.max_score <> t.max_score AND {NO_ATTEMPTS}
    """)


def upgrade() -> None:
    """Upgrade schema."""
    _numbers(NUMBERS)

    # № 9 → № 12 или № 8. Сначала помечаем 112 / 108, чтобы не смешать со старыми № 12 и № 8
    op.execute(f"""
        UPDATE tasks SET task_number = CASE WHEN {WAS_12} THEN 112 ELSE 108 END
        WHERE subject = 'math' AND task_number = 9
    """)
    # тема уходит в № 12, если в ней и её подтемах задания только бывшего № 12
    op.execute("""
        WITH numbers AS (
            SELECT coalesce(p.id, tp.id) AS root_id, bool_and(t.task_number = 112) AS only_12
            FROM tasks t JOIN topics tp ON tp.id = t.topic_id LEFT JOIN topics p ON p.id = tp.parent_id
            WHERE t.subject = 'math' AND t.task_number IN (108, 112)
            GROUP BY 1
        )
        UPDATE topics SET task_number = CASE WHEN coalesce(
            (SELECT only_12 FROM numbers WHERE root_id = coalesce(topics.parent_id, topics.id)), false) THEN 112 ELSE 108 END
        WHERE subject = 'math' AND task_number = 9
    """)

    # Не вошедшие в КИМ задания — скрыть, финансовая задача — снова с развёрнутым ответом (демо-банк всегда был с кратким)
    op.execute("UPDATE tasks SET is_active = false WHERE subject = 'math' AND task_number IN (6, 17)")
    op.execute("""
        UPDATE tasks SET answer_type = 'detailed', is_active = true
        WHERE subject = 'math' AND task_number = 13 AND external_source IN ('fipi', 'bankgen')
    """)
    mapping = {**FROM_DRAFT, 108: 8, 112: 12}
    op.execute(f"UPDATE tasks SET task_number = {_case(mapping)} WHERE subject = 'math'")
    op.execute(f"UPDATE topics SET task_number = {_case(mapping)} WHERE subject = 'math'")

    # Варианты на 20 заданий — из каталога; если их ещё не решали, снятые задания убираем и build_variants дополнит их до 19
    op.execute("""
        UPDATE task_sets s SET is_public = false
        WHERE s.subject = 'math' AND s.kind = 'variant' AND s.is_standard AND EXISTS (
            SELECT 1 FROM task_set_items i JOIN tasks t ON t.id = i.task_id WHERE i.set_id = s.id AND t.task_number > 100)
    """)
    op.execute(f"""
        DELETE FROM task_set_items i USING tasks t
        WHERE t.id = i.task_id AND t.subject = 'math' AND t.task_number > 100 AND {NO_ATTEMPTS}
    """)
    _parts_and_scores()

    _scale(2027, 2026, SCALE_2026)
    op.execute("UPDATE achievements SET description = '10 верных задач с параметрами (№ 18)' WHERE code = 'param_guru'")


def downgrade() -> None:
    """Downgrade schema. Составы вариантов не восстанавливаются — их пересоберёт build_variants"""
    _scale(2026, 2027, SCALE_DRAFT)
    back = {b: a for a, b in FROM_DRAFT.items()} | {8: 9, 12: 9}
    op.execute(f"UPDATE tasks SET task_number = {_case(back)} WHERE subject = 'math'")
    op.execute(f"UPDATE topics SET task_number = {_case(back)} WHERE subject = 'math'")
    op.execute("UPDATE tasks SET is_active = true WHERE subject = 'math' AND task_number IN (6, 17)")
    op.execute(r"""
        UPDATE tasks SET is_active = false
        WHERE subject = 'math' AND task_number = 13 AND (
            jsonb_typeof(answer -> 'accepted') IS DISTINCT FROM 'array' OR jsonb_array_length(answer -> 'accepted') = 0)
    """)
    op.execute("UPDATE tasks SET answer_type = 'short' WHERE subject = 'math' AND task_number = 13")
    _numbers(NUMBERS_DRAFT)
    _parts_and_scores()
    op.execute("UPDATE achievements SET description = '10 верных задач с параметрами (№ 19)' WHERE code = 'param_guru'")
