from pydantic import BaseModel

from app.db.enums import DrillResult, PrototypeStatus


class PrototypeOut(BaseModel):
    topic_id: int
    name: str
    task_count: int
    status: PrototypeStatus | None      # None — не начат
    attempts: int
    solved: int
    review_due: bool                    # освоен, но пора повторить


class TheoryLinkOut(BaseModel):
    topic_id: str
    name: str
    lesson_id: str                      # первый урок темы


class DrillNumberOut(BaseModel):
    number: int
    title: str
    max_score: int
    prototypes: list[PrototypeOut]
    theory: list[TheoryLinkOut]         # темы дороги, которые готовят к номеру


class DrillTaskOut(BaseModel):
    task_id: int
    guided: bool                        # показать подсказку первого шага до решения


class DrillResultIn(BaseModel):
    task_id: int
    result: DrillResult


class DrillStepOut(BaseModel):
    action: str                         # next_prototype | similar | theory
    guided: bool
    message: str
    prototype: PrototypeOut
