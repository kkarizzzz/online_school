"""Банк быстрого повторения из сценариев уроков.

Источники — вопросы после роликов и задачи практики:
- вопрос с вариантами переносится как есть, правильный вариант становится первым (так хранит сайт);
- задача с ответом-числом превращается в выбор из четырёх: ответ и три правдоподобные ошибки
  (±1, знак, удвоение, перевёрнутая дробь, сдвиг запятой…);
- задачи с выражением (?:), с ответом-кодом («введите 1, если да») и ссылками на соседние задачи пропускаются.

Ключ вопроса — урок, раздел и номер: при повторном импорте вопрос обновляется на месте,
и прогресс интервального повторения у учеников сохраняется.
"""
import hashlib
import random
import re
from fractions import Fraction

# задача опирается на соседнюю или кодирует ответ числом — вне урока она непонятна
SKIP_Q = re.compile(r"той же|предыдущ|выше|введите 1|введите 0|Введите номер|номер четверти|на рисунке|по таблице", re.I)
CALC_Q = re.compile(r"^(Вычислите|Найдите|Решите|Сколько|Чему рав|Упростите|Сократите|Переведите|Сравните|"
                    r"Разложите|Раскройте|Выделите|Приведите|Запишите|Округлите|Определите значение)", re.I)
INT = re.compile(r"-?\d+")
DEC = re.compile(r"-?\d+[.,]\d+")
FRAC = re.compile(r"-?\d+/\d+")
NUMERIC_OPTION = re.compile(r"[−-]?\d+(?:[.,]\d+)?(?:/\d+)?")


def _fmt_frac(v: Fraction) -> str:
    if v.denominator == 1:
        return _fmt_int(v.numerator)
    sign = "-" if v < 0 else ""
    return f"${sign}\\dfrac{{{abs(v.numerator)}}}{{{v.denominator}}}$"


def _fmt_int(n: int) -> str:
    return f"−{-n}" if n < 0 else str(n)


def _fmt_dec(v: Fraction, places: int) -> str:
    s = f"{float(v):.{places}f}".rstrip("0").rstrip(".") if places else str(round(float(v)))
    s = s.replace(".", ",")
    return "−" + s[1:] if s.startswith("-") else s


def option_text(raw: str) -> str:
    """Числовой вариант ответа из сценария → вид для карточки (дроби — формулой)"""
    s = raw.strip()
    if NUMERIC_OPTION.fullmatch(s):
        s = s.replace("−", "-")
        if "/" in s:
            try:
                return _fmt_frac(Fraction(s.replace(",", ".")))
            except (ValueError, ZeroDivisionError):  # «6/0» — намеренно неверный вариант
                return raw
        return "−" + s[1:] if s.startswith("-") else s
    return raw


def _decimal_places(s: str) -> int:
    return len(s.replace(",", ".").split(".")[1]) if re.search(r"[.,]", s) else 0


def _is_terminating(v: Fraction) -> bool:
    d = v.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1


def distractors(answer: str, seed: str, count: int = 3):
    """Ответ задачи-числа → (правильный вариант, ошибочные варианты) или None, если ответ не простое число"""
    a = answer.strip().replace("−", "-")
    rng = random.Random(int(hashlib.sha1(seed.encode()).hexdigest()[:8], 16))
    if INT.fullmatch(a):
        v = int(a)
        if abs(v) >= 100:  # у больших чисел ошибаются в разрядах, а не на единицу
            step = 10 ** (len(str(abs(v))) - 2)
            near = [v + step, v - step, v + 2 * step, v - 2 * step, v * 10, v + 10 * step]
            if v % 10 == 0:
                near.append(v // 10)
        else:
            near = [v + 1, v - 1, v + 2, v - 2, 2 * v, v + 10, v * 10]
        if v % 2 == 0 and v:
            near.append(v // 2)
        if v:
            near.append(-v)
        if v > 0:  # к положительному ответу отрицательные ошибки неправдоподобны (кроме смены знака)
            near = [x for x in near if x > 0 or x == -v]
        fmt = _fmt_int
        right = _fmt_int(v)
        pool = list(dict.fromkeys(x for x in near if x != v))
    elif DEC.fullmatch(a):
        v = Fraction(a.replace(",", "."))
        places = _decimal_places(a)
        step = Fraction(1, 10 ** places)
        near = [v * 10, v / 10, v + step, v - step, v + 1, v * 2, v / 2, -v]
        if v > 0:
            near = [x for x in near if x > 0 or x == -v]
        near = [x for x in near if _is_terminating(x)]
        fmt = lambda x: _fmt_dec(x, max(places, _decimal_places(_fmt_dec(x, 6))))
        right = _fmt_dec(v, places)
        pool = [x for x in dict.fromkeys(near) if x != v and fmt(x) != right]
    elif FRAC.fullmatch(a):
        v = Fraction(a)
        p, q = v.numerator, v.denominator
        near = [Fraction(q, p) if p else None, Fraction(p + 1, q), Fraction(p, q + 1), Fraction(p - 1, q) if abs(p) > 1 else None,
                Fraction(2 * p, q), Fraction(p, 2 * q), -v, v + 1]
        if v > 0:
            near = [x for x in near if x is not None and (x > 0 or x == -v)]
        near = [x for x in near if x is not None]
        fmt = _fmt_frac
        right = _fmt_frac(v)
        pool = [x for x in dict.fromkeys(near) if x != v]
    else:
        return None
    # самые правдоподобные — первые шесть кандидатов, из них случайные три
    head = pool[:6]
    rng.shuffle(head)
    chosen = list(dict.fromkeys(fmt(x) for x in head + pool[6:]))
    chosen = [c for c in chosen if c != right][:count]
    return (right, chosen) if len(chosen) == count else None


def classify(q: str, options: list[str]) -> str:
    """theory — про правило и смысл, calc — посчитать"""
    if CALC_Q.match(q.strip()):
        return "calc"
    numeric = sum(bool(NUMERIC_OPTION.fullmatch(o.strip())) for o in options)
    return "calc" if numeric >= len(options) - 1 else "theory"


def build(lessons, curriculum):
    """lessons — разобранные сценарии (scripts.parse), curriculum — curriculum.json"""
    topics = {l["id"]: t for t in curriculum["topics"] for l in t["lessons"]}
    bank = []
    for lesson in lessons:
        topic = topics.get(lesson["id"])
        if topic is None:
            continue
        base = {"level": topic["l"], "lesson": lesson["id"], "topic": topic["name"]}
        for si, step in enumerate(lesson["steps"], 1):
            items = step.get("questions", []) + step.get("tasks", [])
            section = step["stem"] if step["kind"] == "video" else f"p{si}"
            for ii, it in enumerate(items, 1):
                key = f"{lesson['id']}/{section}/{ii}"
                if SKIP_Q.search(it["q"]) or "explain" not in it:
                    continue
                if it["type"] == "choice":
                    if "correct" not in it or len(it["options"]) < 2:
                        continue
                    opts = [option_text(o) for o in it["options"]]
                    opts.insert(0, opts.pop(it["correct"]))
                    kind = classify(it["q"], it["options"])
                elif it["type"] == "input":
                    made = distractors(it["answer"][0], key)
                    if made is None:
                        continue
                    right, wrong = made
                    opts = [right, *wrong]
                    kind = "calc"
                else:
                    continue
                if len(set(opts)) != len(opts):
                    continue
                bank.append({"key": key, **base, "kind": kind, "q": it["q"], "options": opts, "explain": it["explain"]})
    return bank
