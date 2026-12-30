"""Публичные страницы: главная, «Выпускникам», «Родителям», «Тарифы»"""
from datetime import datetime

from pydantic import BaseModel

from app.db.enums import Subject


class ExamNumberOut(BaseModel):
    number: int
    part: int
    max_score: int
    title: str


class ExamPartOut(BaseModel):
    part: int
    title: str
    caption: str
    first: int   # номера части — с какого по какой
    last: int


class ExamFactOut(BaseModel):
    value: str
    label: str


class PlanStepOut(BaseModel):
    title: str
    text: str
    tabs: list[str]   # вкладки кабинета, на которых держится шаг


class PlanStageOut(BaseModel):
    months: list[int]   # 1 — январь
    label: str


class EasyStepOut(BaseModel):
    """Шаг «самого дешёвого» пути к баллам: номер и сколько баллов взять за него на этом шаге"""
    number: int
    points: int


class SubjectExamOut(BaseModel):
    id: Subject
    label: str
    name_dative: str       # «по профильной математике»
    description: str
    duration_min: int
    max_score: int
    facts: list[ExamFactOut]
    parts: list[ExamPartOut]
    numbers: list[ExamNumberOut]
    scale_year: int
    scale: list[int]       # тестовый балл, индекс — первичный балл
    scale_note: str
    order: list[EasyStepOut]
    plan: list[PlanStepOut]


class TariffOut(BaseModel):
    id: str
    eyebrow: str
    name: str
    badge: str | None
    featured: bool
    price_month: int
    price_year: int        # в месяц при оплате до экзамена
    old_price: int | None  # столько стоили бы предметы по отдельности
    features: list[str]


class AddonOut(BaseModel):
    title: str
    text: str
    price_one: int
    price_pack: int
    pack_size: int


class ResultsOut(BaseModel):
    year: int
    avg_score: int
    share_90: int          # доля сдавших на 90+, %
    growth: int            # средний рост от первого пробника, тестовых баллов


class ReviewOut(BaseModel):
    name: str
    subject: Subject
    score: int
    before: int
    university: str
    text: str


class LandingOut(BaseModel):
    trial_days: int
    exam_date: datetime
    exam_date_note: str
    subjects: list[SubjectExamOut]
    plan_stages: list[PlanStageOut]
    tariffs: list[TariffOut]
    year_discount: int
    addon: AddonOut
    results: ResultsOut
    reviews: list[ReviewOut]
