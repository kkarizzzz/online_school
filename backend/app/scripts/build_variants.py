"""
Полные варианты по структуре ЕГЭ 2027: 20 заданий, по одному на номер, баллы из exam_numbers.

    python -m app.scripts.build_variants            # 5 вариантов (повторный запуск не дублирует)
    python -m app.scripts.build_variants --count 10

Задания берутся из импортированного банка (ФИПИ и аналоги), детерминированно по номеру варианта.
Стандартные варианты старой структуры (не 20 заданий) снимаются с публикации: попытки по ним сохраняются,
но новые ученики их в каталоге не видят.
"""
import argparse
import asyncio
import random
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select, update

from app.db.database import engine, new_session
from app.db.enums import Subject, TaskSetKind
from app.db.models import ExamNumberModel, TaskModel, TaskSetItemModel, TaskSetModel
from app.scripts.import_content import EXAM_SECONDS
from app.services.exam_structure import NUMBERS
from app.services.task_sets import create_task_set, replace_items

TITLE = 'Вариант ЕГЭ 2027 · №{:02d}'
PUBLISHER = 'Банк школы'


async def run(count: int) -> None:
    async with new_session() as session:
        scores = dict((await session.execute(
            select(ExamNumberModel.number, ExamNumberModel.max_score).where(ExamNumberModel.subject == Subject.math)
        )).all())
        pool: dict[int, list[int]] = {}
        for number, task_id in (await session.execute(
            select(TaskModel.task_number, TaskModel.id)
            .where(TaskModel.subject == Subject.math, TaskModel.is_active,
                   TaskModel.external_source.in_(['fipi', 'bankgen']))
            .order_by(TaskModel.id)
        )).all():
            pool.setdefault(number, []).append(task_id)
        missing = [n for n in NUMBERS if not pool.get(n)]
        if missing:
            raise SystemExit(f'в банке нет заданий номеров {missing} — сначала import_bank')

        # старые стандартные варианты (19 заданий) — из каталога
        sizes = select(TaskSetItemModel.set_id, func.count().label('n')).group_by(TaskSetItemModel.set_id).subquery()
        old = (await session.execute(
            update(TaskSetModel)
            .where(TaskSetModel.kind == TaskSetKind.variant, TaskSetModel.is_standard, TaskSetModel.is_public,
                   TaskSetModel.id.in_(select(sizes.c.set_id).where(sizes.c.n != len(NUMBERS))))
            .values(is_public=False)
        )).rowcount

        existing = set((await session.execute(
            select(TaskSetModel.title).where(TaskSetModel.publisher == PUBLISHER, TaskSetModel.kind == TaskSetKind.variant)
        )).scalars())
        now = datetime.now(timezone.utc)
        created = 0
        for k in range(1, count + 1):
            title = TITLE.format(k)
            if title in existing:
                continue
            rng = random.Random(f'variant-2027-{k}')
            task_ids = [rng.choice(pool[n]) for n in NUMBERS]
            task_set = await create_task_set(
                session, TaskSetKind.variant, Subject.math, title, task_ids,
                description='Полный вариант по структуре ЕГЭ 2027: 20 заданий, 33 первичных балла',
                publisher=PUBLISHER, difficulty=3, time_limit_sec=EXAM_SECONDS, is_public=True, is_standard=True,
                published_at=now - timedelta(minutes=k),
            )
            await replace_items(session, task_set.id, [(t, scores[n]) for n, t in zip(NUMBERS, task_ids)])
            created += 1
        await session.commit()
    print(f'варианты 2027: создано {created}, старых снято с публикации {old}')


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--count', type=int, default=5)
    await run(parser.parse_args().count)
    await engine.dispose()


if __name__ == '__main__':
    asyncio.run(main())
