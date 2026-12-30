"""Отработка прототипов второй части: номера № 13–19, их прототипы и адаптивный сценарий"""
from fastapi import APIRouter
from sqlalchemy import func, select

from app.core.dependencies import StudentDep
from app.db.database import SessionDep
from app.db.enums import Subject
from app.db.models import CurriculumModel, ExamNumberModel, PrototypeProgressModel, TaskModel, TopicModel
from app.repositories.tasks import active_tasks, in_topics, random_task, root_topic, topics_map
from app.schemas.drill_schemas import (
    DrillNumberOut, DrillResultIn, DrillStepOut, DrillTaskOut, PrototypeOut, TheoryLinkOut,
)
from app.services.drill import apply_result, is_due
from app.services.errors import NotFoundError
from app.services.exam_structure import is_withdrawn, part_of

router = APIRouter(prefix='/drill', tags=['Отработка прототипов'])

# прототипы — темы банка: задания ФИПИ и их аналоги (демо-задания нарешки сюда не входят)
BANK_SOURCES = ['fipi', 'bankgen']


def _bank_tasks(subject: Subject, topic_id: int):
    return active_tasks(subject).where(in_topics([topic_id]), TaskModel.external_source.in_(BANK_SOURCES))


def _prototype_out(topic: TopicModel, count: int, progress: PrototypeProgressModel | None) -> PrototypeOut:
    return PrototypeOut(
        topic_id=topic.id, name=topic.name, task_count=count,
        status=progress.status if progress else None,
        attempts=progress.attempts if progress else 0, solved=progress.solved if progress else 0,
        review_due=is_due(progress),
    )


async def _prototype(session, topic_id: int) -> TopicModel:
    """Прототип — тема верхнего уровня второй части с активными заданиями"""
    topic = await session.get(TopicModel, topic_id)
    if topic is None or topic.parent_id is not None or part_of(topic.task_number) != 2 or is_withdrawn(topic.task_number):
        raise NotFoundError('Прототип не найден')
    return topic


@router.get('/numbers', response_model=list[DrillNumberOut], summary='Номера второй части, их прототипы и прогресс')
async def drill_numbers(session: SessionDep, student: StudentDep, subject: Subject = Subject.math):
    numbers = (await session.execute(
        select(ExamNumberModel).where(ExamNumberModel.subject == subject, ExamNumberModel.part == 2).order_by(ExamNumberModel.number)
    )).scalars().all()
    topics = await topics_map(session, {subject})
    counts: dict[int, int] = {}
    for topic_id, count in (await session.execute(
        select(TaskModel.topic_id, func.count())
        .where(TaskModel.is_active, TaskModel.subject == subject, TaskModel.part == 2, TaskModel.topic_id.is_not(None),
               TaskModel.external_source.in_(BANK_SOURCES))
        .group_by(TaskModel.topic_id)
    )).all():
        root = root_topic(topics[topic_id], topics)
        counts[root.id] = counts.get(root.id, 0) + count
    progress = {p.topic_id: p for p in (await session.execute(
        select(PrototypeProgressModel).where(PrototypeProgressModel.student_id == student.id)
    )).scalars()}

    curriculum = await session.get(CurriculumModel, subject)
    road = curriculum.data['topics'] if curriculum else []

    result = []
    for n in numbers:
        roots = sorted((topics[i] for i in counts if topics[i].task_number == n.number), key=lambda t: (t.position, t.id))
        result.append(DrillNumberOut(
            number=n.number, title=n.title or f'Задание {n.number}', max_score=n.max_score,
            prototypes=[_prototype_out(t, counts[t.id], progress.get(t.id)) for t in roots],
            theory=[TheoryLinkOut(topic_id=t['id'], name=t['name'], lesson_id=t['lessons'][0]['id'])
                    for t in road if n.number in t['tasks'] and t['lessons']],
        ))
    return result


@router.get('/prototypes/{topic_id}/task', response_model=DrillTaskOut, summary='Следующая задача прототипа')
async def drill_task(topic_id: int, session: SessionDep, student: StudentDep):
    """Без повторов, пока в прототипе есть новые задачи; потом — по кругу"""
    topic = await _prototype(session, topic_id)
    progress = await session.get(PrototypeProgressModel, (student.id, topic.id))
    query = _bank_tasks(topic.subject, topic.id)
    task = await random_task(session, query, progress.seen if progress else [])
    if task is None:
        raise NotFoundError('В прототипе нет заданий')
    return DrillTaskOut(task_id=task.id, guided=bool(progress and progress.fails > 0))


@router.post('/prototypes/{topic_id}/result', response_model=DrillStepOut, summary='Самооценка попытки и следующий шаг')
async def drill_result(topic_id: int, data: DrillResultIn, session: SessionDep, student: StudentDep):
    topic = await _prototype(session, topic_id)
    progress = await session.get(PrototypeProgressModel, (student.id, topic.id))
    if progress is None:
        progress = PrototypeProgressModel(student_id=student.id, topic_id=topic.id)
        session.add(progress)
    step = apply_result(progress, data.task_id, data.result)
    await session.commit()
    count = (await session.execute(
        select(func.count()).select_from(_bank_tasks(topic.subject, topic.id).subquery())
    )).scalar_one()
    return DrillStepOut(action=step.action, guided=step.guided, message=step.message,
                        prototype=_prototype_out(topic, count, progress))
