"""
Отработка прототипов второй части (№ 14–20): адаптивный сценарий по самооценке ученика.

Задания второй части проверяет человек, поэтому после попытки ученик сверяется с решением и критериями
и отмечает результат: «решил», «есть ошибка», «не решил». Дальше сценарий выбирается так:

    решил с первой попытки или второй раз подряд → прототип освоен, следующий; через неделю — повторение
    решил после ошибок                         → ещё одна похожая для закрепления
    есть ошибка                                → разбор по критериям и похожая задача
    не решил                                   → похожая задача с подсказкой первого шага
    не решил дважды подряд                     → сначала теория номера, потом задача с подсказкой
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from app.db.enums import DrillResult, PrototypeStatus
from app.db.models import PrototypeProgressModel

REVIEW_AFTER = timedelta(days=7)
SEEN_LIMIT = 200


@dataclass
class NextStep:
    action: str          # next_prototype | similar | theory
    guided: bool         # следующая задача — с подсказкой первого шага
    message: str


def is_due(progress: PrototypeProgressModel | None, now: datetime | None = None) -> bool:
    """Освоенный прототип пора повторить"""
    now = now or datetime.now(timezone.utc)
    return bool(progress and progress.status == PrototypeStatus.mastered and progress.review_at and progress.review_at <= now)


def apply_result(progress: PrototypeProgressModel, task_id: int, result: DrillResult) -> NextStep:
    """Учесть попытку и выбрать следующий шаг сценария"""
    now = datetime.now(timezone.utc)
    reviewing = is_due(progress, now)
    progress.attempts += 1
    progress.seen = ([*progress.seen, task_id] if task_id not in progress.seen else progress.seen)[-SEEN_LIMIT:]

    if result == DrillResult.solved:
        progress.solved += 1
        progress.streak += 1
        progress.fails = 0
        if progress.attempts == 1 or progress.streak >= 2 or reviewing:
            progress.status = PrototypeStatus.mastered
            progress.review_at = now + REVIEW_AFTER
            return NextStep('next_prototype', False, 'Прототип освоен — переходим к следующему. Через неделю вернёмся к нему на повторение.')
        return NextStep('similar', False, 'Получилось! Закрепим: решите ещё одну задачу этого прототипа без подсказок.')

    progress.streak = 0
    progress.status = PrototypeStatus.learning
    progress.review_at = None
    if result == DrillResult.partial:
        progress.fails = 0
        return NextStep('similar', False, 'Сверьте решение с критериями: где именно потерян балл. Затем похожая задача.')

    progress.fails += 1
    if progress.fails >= 2:
        progress.fails = 0
        return NextStep('theory', True, 'Две задачи подряд не получились — повторите теорию этого номера, а потом решите задачу с подсказкой.')
    return NextStep('similar', True, 'Разберите решение по шагам. Следующую задачу начнём с подсказки первого шага.')
