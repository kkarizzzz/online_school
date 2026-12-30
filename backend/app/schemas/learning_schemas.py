from datetime import datetime

from pydantic import BaseModel, Field

from app.db.enums import ReviewQuestionKind


class ExamTaskOut(BaseModel):
    number: int
    part: int
    title: str


class CurriculumOut(BaseModel):
    curriculum: dict                # темы дороги и их уроки — как в CurriculumDto фронтенда
    completed_lesson_ids: list[str]
    exam_tasks: list[ExamTaskOut]   # номера ЕГЭ: вехи на дороге открываются после их последней темы


class LessonOut(BaseModel):
    id: str
    summary: dict | None            # конспект, написанный вручную; None — фронтенд соберёт из плана
    content: dict | None            # ролики, вопросы, практика
    is_demo: bool                   # своего содержимого нет — отдан демо-урок
    status: str | None              # in_progress | done | None — не начат
    percent: int


class LessonCompleteRequest(BaseModel):
    percent: int = Field(default=100, ge=0, le=100)


class ReviewQuestionOut(BaseModel):
    """options[0] — правильный ответ, формулы — LaTeX в $...$"""
    id: int
    topic: str
    kind: ReviewQuestionKind
    q: str
    options: list[str]
    explain: str
    level: int | None = Field(default=None, description='Уровень программы: 0 — База … 3 — Профиль; None — общий вопрос')
    lesson: str | None = Field(default=None, description='Урок, из сценария которого взят вопрос')
    easy: bool = Field(default=False, description='Лёгкий вопрос для режима «Разминка»')
    figure: str | None = Field(default=None, description='Чертёж: URL SVG в хранилище')


class ReviewSessionIn(BaseModel):
    mode: str = Field(pattern='^(warmup|theory|calc|mix)$')
    started: int = Field(description='Начало, мс с эпохи')
    answers: int = Field(ge=0)
    correct: int = Field(ge=0)
    best_streak: int = Field(ge=0)


class ReviewSessionOut(ReviewSessionIn):
    id: int
    updated_at: datetime
