"""
Данные публичных страниц.

Тексты, тарифы, отзывы, план подготовки и структура предметов, которых пока нет в банке, — в app/content/landing.json.
Структура и шкала математики — из базы (exam_numbers, score_scales): так главная не расходится с банком и вариантами
после перехода на КИМ 2027.
"""
import json
from functools import lru_cache
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.enums import Subject
from app.db.models import ExamNumberModel, ScoreScaleModel
from app.schemas.landing_schemas import (
    EasyStepOut, ExamFactOut, ExamNumberOut, ExamPartOut, LandingOut, SubjectExamOut,
)

CONTENT_PATH = Path(__file__).resolve().parent.parent / 'content' / 'landing.json'


@lru_cache
def _content() -> dict:
    return json.loads(CONTENT_PATH.read_text(encoding='utf-8'))


async def _db_exam(session: AsyncSession, subject: Subject) -> tuple[list[ExamNumberOut], int, list[int]] | None:
    """Номера и самая свежая шкала предмета из базы; None, если предмета в базе нет"""
    numbers = (await session.execute(
        select(ExamNumberModel).where(ExamNumberModel.subject == subject).order_by(ExamNumberModel.number)
    )).scalars().all()
    if not numbers:
        return None

    year = (await session.execute(
        select(func.max(ScoreScaleModel.year)).where(ScoreScaleModel.subject == subject)
    )).scalar_one_or_none()
    rows = (await session.execute(
        select(ScoreScaleModel.primary_score, ScoreScaleModel.secondary_score)
        .where(ScoreScaleModel.subject == subject, ScoreScaleModel.year == year)
    )).all() if year else []

    max_score = sum(n.max_score for n in numbers)
    by_primary = dict(rows)
    # В базе шкала может быть с пропусками — берём ближайший меньший первичный балл, как to_secondary
    scale, last = [], 0
    for primary in range(max_score + 1):
        last = by_primary.get(primary, last)
        scale.append(last)

    return (
        [ExamNumberOut(number=n.number, part=n.part, max_score=n.max_score, title=n.title or f'Задание {n.number}')
         for n in numbers],
        year or 0,
        scale,
    )


def _easy_order(order: list, numbers: list[ExamNumberOut]) -> list[EasyStepOut]:
    """Путь к баллам: номер — все оставшиеся баллы за него, [номер, k] — k баллов. Пропущенные номера — в конец"""
    max_of = {n.number: n.max_score for n in numbers}
    given: dict[int, int] = {}
    steps = []
    for step in order + list(max_of):
        number, cap = (step[0], step[1]) if isinstance(step, list) else (step, None)
        if number not in max_of:
            continue
        left = max_of[number] - given.get(number, 0)
        points = left if cap is None else min(cap, left)
        if points <= 0:
            continue
        given[number] = given.get(number, 0) + points
        steps.append(EasyStepOut(number=number, points=points))
    return steps


def _parts(meta: dict, numbers: list[ExamNumberOut]) -> list[ExamPartOut]:
    parts = []
    for part in sorted({n.part for n in numbers}):
        in_part = [n.number for n in numbers if n.part == part]
        info = meta['parts'].get(str(part), {'title': f'Часть {part}', 'caption': ''})
        parts.append(ExamPartOut(part=part, title=info['title'], caption=info['caption'],
                                 first=min(in_part), last=max(in_part)))
    return parts


def _duration(minutes: int) -> str:
    hours, rest = divmod(minutes, 60)
    return f'{hours} ч {rest} мин' if rest else f'{hours} ч'


def plural(n: int, one: str, few: str, many: str) -> str:
    """Склонение по числу: plural(5, 'балл', 'балла', 'баллов') → 'баллов'"""
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def _facts(meta: dict, numbers: list[ExamNumberOut], max_score: int) -> list[ExamFactOut]:
    if meta.get('format'):
        fmt = ExamFactOut(**meta['format'])
    else:
        counts = [sum(1 for n in numbers if n.part == p) for p in sorted({n.part for n in numbers})]
        fmt = ExamFactOut(value=' + '.join(map(str, counts)), label=' + '.join(f'часть {i + 1}' for i in range(len(counts))))
    return [
        ExamFactOut(value=str(len(numbers)), label=plural(len(numbers), 'задание', 'задания', 'заданий')),
        ExamFactOut(value=str(max_score), label=f"первичных {plural(max_score, 'балл', 'балла', 'баллов')}"),
        ExamFactOut(value=_duration(meta['duration_min']), label='на экзамен'),
        fmt,
    ]


async def _subject(session: AsyncSession, meta: dict) -> SubjectExamOut:
    subject = Subject(meta['id'])
    from_db = await _db_exam(session, subject)
    if from_db:
        numbers, scale_year, scale = from_db
    else:
        numbers = [ExamNumberOut(number=n, part=p, max_score=s, title=t) for n, p, s, t in meta['numbers']]
        scale_year, scale = meta['scale_year'], meta['scale']

    max_score = sum(n.max_score for n in numbers)
    return SubjectExamOut(
        id=subject,
        label=meta['label'],
        name_dative=meta['name_dative'],
        description=meta['description'],
        duration_min=meta['duration_min'],
        max_score=max_score,
        facts=_facts(meta, numbers, max_score),
        parts=_parts(meta, numbers),
        numbers=numbers,
        scale_year=scale_year,
        scale=scale,
        scale_note=meta['scale_note'],
        order=_easy_order(meta['order'], numbers),
        plan=meta['plan'],
    )


async def landing(session: AsyncSession) -> LandingOut:
    content = _content()
    return LandingOut(
        trial_days=content['trial_days'],
        exam_date=content['exam_date'],
        exam_date_note=content['exam_date_note'],
        subjects=[await _subject(session, meta) for meta in content['subjects']],
        plan_stages=content['plan_stages'],
        tariffs=content['tariffs'],
        year_discount=content['year_discount'],
        addon=content['addon'],
        results=content['results'],
        reviews=content['reviews'],
    )


def trial_days() -> int:
    return _content()['trial_days']
