"""Генераторы лёгких вопросов быстрого повторения («Разминка»).

Каждый генератор — шаблон по одной теме: случайные числа подставляются в условие,
ответ вычисляется, а неверные варианты строятся из типичных ошибок. Вопросы короткие,
решаются в уме и освежают старые темы без напряжения.

Генераторы детерминированы (свой random.Random на генератор), поэтому при повторной
сборке получаются те же вопросы с теми же ключами gen/<имя>/<номер> — прогресс учеников
сохраняется. Если шаблон изменится, изменятся и его вопросы.

Сами шаблоны — в review_gen_basic.py (База и Фундамент) и review_gen_exam.py (ЕГЭ).
"""
import random
from dataclasses import dataclass
from pathlib import Path
from fractions import Fraction
from typing import Callable


# ------------------------------ форматирование ------------------------------

def num(x) -> str:
    """Число для варианта: целое, десятичная дробь с запятой или обыкновенная дробь формулой"""
    if isinstance(x, Fraction):
        if x.denominator == 1:
            x = x.numerator
        else:
            sign = "−" if x < 0 else ""
            return f"${sign}\\dfrac{{{abs(x.numerator)}}}{{{x.denominator}}}$"
    if isinstance(x, float):
        s = f"{x:.6f}".rstrip("0").rstrip(".").replace(".", ",")
        return "−" + s[1:] if s.startswith("-") else s
    return f"−{-x}" if x < 0 else str(x)


def dec(x: Fraction) -> str:
    """Конечная десятичная дробь из Fraction"""
    return num(float(x)) if x.denominator != 1 else num(x.numerator)


def tex(s: str) -> str:
    return f"${s}$"


def frac_tex(p, q) -> str:
    return f"\\dfrac{{{p}}}{{{q}}}"


# ------------------------------ варианты ответа ------------------------------

def options(right, wrong, rng, fmt=num, n=3, allow_negative=None):
    """Правильный ответ первым и n неверных: сначала типичные ошибки из wrong, потом соседние числа"""
    if allow_negative is None:
        allow_negative = not (isinstance(right, (int, float, Fraction)) and right >= 0)
    right_s = fmt(right)
    seen, out = {right_s}, []
    plausible = [w for w in wrong if w is not None]
    rng.shuffle(plausible)
    for w in plausible:
        if isinstance(w, (int, float, Fraction)) and w < 0 and not allow_negative:
            continue
        s = fmt(w)
        if s not in seen:
            seen.add(s)
            out.append(s)
        if len(out) == n:
            break
    k = 1
    while len(out) < n and isinstance(right, (int, Fraction)) and k < 50:
        for c in (right + k, right - k):
            if c < 0 and not allow_negative:
                continue
            s = fmt(c)
            if s not in seen and len(out) < n:
                seen.add(s)
                out.append(s)
        k += 1
    return [right_s, *out]


# ------------------------------ реестр ------------------------------

@dataclass
class Gen:
    name: str
    lesson: str | None      # урок программы: даёт тему и уровень
    count: int              # сколько разных вопросов нужно
    kind: str               # theory | calc
    func: Callable
    topic: str | None = None  # своя подпись, если урока нет (устный счёт)
    level: int | None = None
    by_options: bool = False  # одно условие, разные наборы вариантов («Какое число простое?»)
    easy: bool = True         # False — задача в несколько действий: идёт в «Вычисления», а не в разминку
    tasks: list[int] | None = None  # номера ЕГЭ самого вопроса, если у темы их нет (планиметрия 4.1–4.5 → №1)


GENERATORS: list[Gen] = []


def gen(name, lesson=None, count=100, kind="calc", topic=None, level=None, by_options=False, easy=True, tasks=None):
    """Декоратор шаблона: func(rng) -> (вопрос, [правильный, неверные…], пояснение)"""
    def wrap(func):
        GENERATORS.append(Gen(name, lesson, count, kind, func, topic, level, by_options, easy, tasks))
        return func
    return wrap


def flashcards(name, lesson, cards, kind="theory", topic=None, level=None):
    """Набор фиксированных карточек: [(вопрос, правильный, [неверные], пояснение)]"""
    def make(rng, i=[0]):
        q, right, wrong, explain = cards[make.i % len(cards)]
        make.i += 1
        wrong = list(wrong)
        rng.shuffle(wrong)
        return q, [right, *wrong[:3]], explain
    make.i = 0
    GENERATORS.append(Gen(name, lesson, len(cards), kind, make, topic, level))


# Чертежи к вопросам — как у банка заданий: файлы рядом с данными бэкенда, import_content кладёт их
# в хранилище (storage://review/<файл>), а в базе у вопроса остаётся ссылка
FIGURES = Path(__file__).resolve().parents[2] / "backend" / "data" / "review" / "figures"


def build(curriculum):
    """Все шаблоны → вопросы. Шаблон может вернуть четвёртым элементом SVG-чертёж: он пишется в FIGURES, у вопроса — имя файла"""
    import review_gen_basic  # noqa: F401 — регистрирует шаблоны
    import review_gen_exam  # noqa: F401
    import review_gen_theory  # noqa: F401
    import review_gen_figs  # noqa: F401
    import review_gen_oge  # noqa: F401
    import review_gen_draw  # noqa: F401
    import review_gen_draw_exam  # noqa: F401
    import review_gen_trig  # noqa: F401
    import review_gen_plane  # noqa: F401
    import review_gen_vectors  # noqa: F401
    import review_gen_graphs  # noqa: F401
    import review_gen_stereo  # noqa: F401
    import review_gen_deriv  # noqa: F401
    import review_gen_stereo2  # noqa: F401
    import review_gen_plane2  # noqa: F401

    topics = {l["id"]: t for t in curriculum["topics"] for l in t["lessons"]}
    FIGURES.mkdir(parents=True, exist_ok=True)
    for old in FIGURES.glob("*.svg"):
        old.unlink()
    bank, seen_q = [], set()
    for g in GENERATORS:
        if g.lesson:
            topic = topics[g.lesson]
            level, label = topic["l"], topic["name"]
        else:
            level, label = g.level, g.topic
        rng = random.Random(f"review:{g.name}")
        made, attempts = 0, 0
        while made < g.count and attempts < g.count * 40:
            attempts += 1
            q, opts, explain, *fig = g.func(rng)
            svg = fig[0] if fig else None
            uniq = (q, frozenset(opts)) if g.by_options else (q, svg)
            if q is None or uniq in seen_q or len(opts) < 2 or len(set(opts)) != len(opts):
                continue
            seen_q.add(uniq)
            made += 1
            item = {
                "key": f"gen/{g.name}/{made}", "level": level, "lesson": g.lesson, "topic": label,
                "kind": g.kind, "easy": g.easy, "q": q, "options": opts, "explain": explain,
            }
            if g.tasks:
                item["tasks"] = g.tasks
            if svg:
                name = f"{g.name}-{made}.svg"
                (FIGURES / name).write_text(svg, encoding="utf-8", newline="\n")
                item["figure"] = name
            bank.append(item)
    return bank
