"""Тригонометрическая окружность: по значению найти точку, по точке — угол, по точкам — уравнение.
В конце — формулы в общем виде с углами α и β: в обе стороны, раскрыть и свернуть.

Главный прототип — «выбери точку»: на окружности отмечены четыре точки, а в условии дан угол, число или значение
синуса, косинуса, тангенса. Имена точек перемешаны, поэтому по порядку букв ответ не угадать.
"""
import math
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.bankgen.figures import Figure, polar  # noqa: E402

from review_gen import flashcards, gen, tex  # noqa: E402

KEY = [0, 30, 45, 60, 90, 120, 135, 150, 180, 210, 225, 240, 270, 300, 315, 330]
INNER = [d for d in KEY if d % 90]
NAMES = "KLMN"
FN = {"sin": "\\sin", "cos": "\\cos", "tg": "\\operatorname{tg}"}
HALF, R2, R3 = "\\dfrac{1}{2}", "\\dfrac{\\sqrt{2}}{2}", "\\dfrac{\\sqrt{3}}{2}"
SIN = {0: "0", 30: HALF, 45: R2, 60: R3, 90: "1"}
TG = {0: "0", 30: "\\dfrac{\\sqrt{3}}{3}", 45: "1", 60: "\\sqrt{3}"}
QUARTER = ["I", "II", "III", "IV"]


def rad(deg: int) -> str:
    """Угол в радианах без знаков доллара: 150 -> 5π/6"""
    f = F(deg, 180)
    if f == 0:
        return "0"
    sign, n = "-" if f < 0 else "", abs(f.numerator)
    top = f"{'' if n == 1 else n}\\pi"
    return f"{sign}{top}" if f.denominator == 1 else f"{sign}\\dfrac{{{top}}}{{{f.denominator}}}"


def value(fn: str, deg: int) -> str | None:
    """Табличное значение: value('cos', 120) -> -1/2; у тангенса 90° значения нет"""
    if fn == "cos":
        fn, deg = "sin", deg + 90
    deg %= 360
    if fn == "sin":
        sign, base = ("-" if deg > 180 else ""), deg % 180
        s = SIN[min(base, 180 - base)]
    else:
        base = deg % 180
        if base == 90:
            return None
        sign, s = ("-" if base > 90 else ""), TG[min(base, 180 - base)]
    return s if s == "0" else sign + s


def place(deg: int) -> str:
    """Где на окружности стоит точка"""
    deg %= 360
    if deg % 90 == 0:
        return {0: "справа, на оси Ox", 90: "сверху, на оси Oy", 180: "слева, на оси Ox", 270: "снизу, на оси Oy"}[deg]
    return f"{'во' if deg // 90 == 1 else 'в'} {QUARTER[deg // 90]} четверти"


def unit_circle(points: dict[str, int], radii=False) -> Figure:
    f = Figure(width=270, height=270, pad=8)
    f.extra_bounds += [(-1.4, -1.4), (1.5, 1.5)]  # оси длиннее окружности: без этого стрелки и подписи обрежутся
    f.items.append(("seg", (-1.4, 0), (1.5, 0), False, 1.2))
    f.items.append(("seg", (0, -1.4), (0, 1.5), False, 1.2))
    f.items.append(("axisarrow", (1.5, 0), "x"))
    f.items.append(("axisarrow", (0, 1.5), "y"))
    f.text((1.46, -0.16), "x", 15, italic=True)
    f.text((-0.14, 1.46), "y", 15, italic=True)
    f.point("O", (0, 0))
    f.circle("O", 1)
    for n, d in points.items():
        f.point(n, polar((0, 0), 1, d))
        if radii:
            f.segment("O", n, width=1.1)
        f.dot(n)
        # подпись снаружи окружности; у точек на осях — чуть в стороне от оси
        f.text(polar((0, 0), 1.2, d + (10 if d % 90 == 0 else 0)), n, 17, italic=True)
    return f


def four(r, right: int, wrong):
    """Правильная точка и три другие: сначала типичные ошибки, потом любые. Возвращает варианты и {имя: угол}"""
    near = [d for d in dict.fromkeys(w % 360 for w in wrong) if d != right]
    r.shuffle(near)
    rest = [d for d in KEY if d != right and d not in near]
    r.shuffle(rest)
    angles = [right]
    for d in near + rest:
        # соседние точки (30° и 45°) на глаз не различить: держим расстояние
        if len(angles) < 4 and all(min((d - x) % 360, (x - d) % 360) >= 30 for x in angles):
            angles.append(d)
    names = list(NAMES)
    r.shuffle(names)
    pts = dict(zip(names, angles))
    return names, dict(sorted(pts.items()))


def mirrors(d: int) -> list[int]:
    return [180 - d, 180 + d, 360 - d, 90 - d]


# ------------------------------ выбери точку ------------------------------

@gen("trig-point-angle", "1.11.1", count=45)
def _(r):
    d = r.choice(KEY[1:])
    opts, pts = four(r, d, mirrors(d))
    return (f"Какая из точек единичной окружности соответствует углу {tex(rad(d))}?", opts,
            f"{tex(f'{rad(d)} = {d}^\\circ')}. Откладываем от точки (1; 0) против часовой стрелки: точка {place(d)}.", unit_circle(pts).svg())


@gen("trig-point-turn", "1.11.5", count=60)
def _(r):
    d = r.choice(KEY)
    k = r.choice([-2, -1, -1, 1, 1, 2])
    a = d + 360 * k
    opts, pts = four(r, d, mirrors(d))
    turn = f"{abs(k)} {'оборот' if abs(k) == 1 else 'оборота'}"
    shift = "2\\pi" if abs(k) == 1 else "4\\pi"
    way = "прибавляем" if k < 0 else "вычитаем"
    return (f"Какая из точек единичной окружности соответствует числу {tex(rad(a))}?", opts,
            f"Полный оборот точку не меняет: {way} {turn}, {tex(f'{rad(a)} {'+' if k < 0 else '-'} {shift} = {rad(d)}')}. "
            f"Точка {place(d)}.", unit_circle(pts).svg())


@gen("trig-point-value", "1.11.4", count=90)
def _(r):
    fn = r.choice(["sin", "cos", "tg"])
    d = r.choice(KEY)
    v = value(fn, d)
    if v is None:
        return None, [], ""
    # среди неверных точек не должно быть второй с тем же значением
    wrong = [x for x in KEY if value(fn, x) != v]
    near = [x % 360 for x in mirrors(d) if x % 360 in wrong]
    r.shuffle(near)
    r.shuffle(wrong)
    angles = [d]
    for x in near + wrong:
        if len(angles) < 4 and all(min((x - y) % 360, (y - x) % 360) >= 30 for y in angles):
            angles.append(x)
    if len(angles) < 4:
        return None, [], ""
    names = list(NAMES)
    r.shuffle(names)
    pts = dict(sorted(zip(names, angles)))
    why = {"sin": "Синус — ордината точки (высота над осью Ox)", "cos": "Косинус — абсцисса точки (сдвиг вдоль оси Ox)",
           "tg": "Тангенс — отношение ординаты точки к абсциссе"}[fn]
    return (f"Для какой из точек единичной окружности {tex(f'{FN[fn]}\\alpha = {v}')}?", names,
            f"{why}. Подходит угол {tex(rad(d))}: точка {place(d)}.", unit_circle(pts).svg())


@gen("trig-point-two", "1.11.3", count=60)
def _(r):
    """Два условия сразу: значение одной функции и знак другой"""
    d = r.choice(INNER)
    fn, other = r.choice([("sin", "cos"), ("cos", "sin")])
    v = value(fn, d)
    sign = "<" if value(other, d).startswith("-") else ">"
    twin = (180 - d) % 360 if fn == "sin" else 360 - d   # то же значение, но другой знак второй функции
    if min((d - twin) % 360, (twin - d) % 360) < 30:
        return None, [], ""
    opts, pts = four(r, d, [twin])
    if twin not in pts.values():
        return None, [], ""
    return (f"Для какой из точек единичной окружности {tex(f'{FN[fn]}\\alpha = {v}')} и {tex(f'{FN[other]}\\alpha {sign} 0')}?", opts,
            f"Такое значение дают углы {tex(rad(min(d, twin)))} и {tex(rad(max(d, twin)))}. "
            f"Знак второй функции оставляет {tex(rad(d))}: точка {place(d)}.", unit_circle(pts).svg())


# ------------------------------ точка → угол, координаты ------------------------------

@gen("trig-read-angle", "1.11.1", count=15)
def _(r):
    d = r.choice(KEY[1:])
    wrong = [w % 360 for w in mirrors(d)] + r.sample(KEY[1:], 4)
    wrong = [w for w in dict.fromkeys(wrong) if w not in (d, 0)][:3]
    return ("Какому углу из промежутка $[0; 2\\pi)$ соответствует точка P?", [tex(rad(x)) for x in (d, *wrong)],
            f"От точки (1; 0) против часовой стрелки до P — {d}°, это {tex(rad(d))}.", unit_circle({"P": d}, radii=True).svg())


@gen("trig-read-negative", "1.11.5", count=12)
def _(r):
    d = r.choice(KEY[1:])
    a = d - 360
    wrong = [w for w in dict.fromkeys([-d, a + 180, a - 180, a - 90, a + 90, -180 - d]) if -360 < w < 0 and (w - a) % 360]
    r.shuffle(wrong)
    if len(wrong) < 3:
        return None, [], ""
    return ("Какой отрицательный угол соответствует точке P?", [tex(rad(x)) for x in (a, *wrong[:3])],
            f"Отрицательный угол откладывают по часовой стрелке: до P — {-a}°, поэтому {tex(rad(a))}.", unit_circle({"P": d}, radii=True).svg())


def around(d: int, r) -> list[int]:
    """Неверные углы: зеркальные к d, затем любые; нулевой угол не предлагаем"""
    pool = [w % 360 for w in mirrors(d)]
    r.shuffle(pool)
    return [w for w in dict.fromkeys(pool + r.sample(KEY[1:], 6)) if w not in (d, 0)]


def arc(f: Figure, a: float, b: float, rad_: float = 0.24, width: float = 1.6):
    """Дуга от угла a до угла b (градусы) вокруг начала координат"""
    m = max(8, int(abs(b - a) / 5))
    f.curve([polar((0, 0), rad_, a + (b - a) * i / m) for i in range(m + 1)], width=width)


@gen("trig-parts", "1.11.1", count=17)
def _(r):
    """Окружность разделена на равные части: угол считается по делениям"""
    m = r.choice([8, 12])
    k = r.randrange(1, m)
    d = k * 360 // m
    f = unit_circle({"P": d}, radii=True)
    for i in range(m):
        f.items.append(("seg", polar((0, 0), 0.94, i * 360 / m), polar((0, 0), 1.06, i * 360 / m), False, 1.6))
    arc(f, 0, d)
    one = rad(360 // m)
    return (f"Окружность разделена на {m} равных частей. Какому углу из промежутка $[0; 2\\pi)$ соответствует точка P?", [tex(rad(x)) for x in (d, *around(d, r)[:3])],
            f"Одна часть — это {tex(f'2\\pi : {m} = {one}')}. До точки P против часовой стрелки частей: {k}. Получаем {tex(rad(d))}.", f.svg())


@gen("trig-degrees-radians", "1.11.1", count=15)
def _(r):
    d = r.choice(KEY[1:])
    f = unit_circle({"P": d}, radii=True)
    arc(f, 0, d)
    half_way = 60 if 65 < d / 2 < 115 else min(d / 2, 150)      # подпись внутри угла и не на оси
    f.text(polar((0, 0), {30: 0.74, 45: 0.64}.get(d, 0.5), half_way), f"{d}°", 15)
    return ("На рисунке отмечен угол поворота до точки P в градусах. Чему он равен в радианах?", [tex(rad(x)) for x in (d, *around(d, r)[:3])],
            f"{tex(f'180^\\circ = \\pi')}, поэтому {tex(f'{d}^\\circ = \\pi \\cdot \\dfrac{{{d}}}{{180}} = {rad(d)}')}.", f.svg())


TOP = {30: "1", 45: "√2", 60: "√3"}      # числитель табличного значения, знаменатель всегда 2


def half(f: Figure, at, deg: int, minus: bool):
    """Подпись-дробь на чертеже: чертой, а не косой"""
    x, y = at
    f.text((x, y + 0.095), TOP[deg], 14)
    f.text((x, y - 0.105), "2", 14)
    f.items.append(("seg", (x - 0.085, y), (x + 0.085, y), False, 1.2))
    if minus:
        f.items.append(("seg", (x - 0.18, y), (x - 0.115, y), False, 1.2))


@gen("trig-coordinate-angle", "1.11.4", count=24)
def _(r):
    """Точка с подписанной проекцией на ось: угол находится по значению синуса или косинуса"""
    d = r.choice(INNER)
    fn = r.choice(["sin", "cos"])
    f = unit_circle({"P": d}, radii=True)
    x, y = polar((0, 0), 1, d)
    acute = min(d % 180, 180 - d % 180)
    if fn == "sin":
        f.items.append(("seg", (x, y), (0, y), True, 1.2))
        half(f, (-0.16 if x > 0 else 0.24 if y < 0 else 0.16, y), acute, y < 0)
    else:
        f.items.append(("seg", (x, y), (x, 0), True, 1.2))
        half(f, (x, -0.24 if y > 0 else 0.24), 90 - acute, x < 0)
    f.items.append(("dot", (0, y) if fn == "sin" else (x, 0)))
    v = value(fn, d)
    return ("На оси отмечена координата точки P. Какому углу из промежутка $[0; 2\\pi)$ соответствует точка?", [tex(rad(x_)) for x_ in (d, *around(d, r)[:3])],
            f"На рисунке {tex(f'{FN[fn]}\\alpha = {v}')}, точка {place(d)}. Значит, {tex(f'\\alpha = {rad(d)}')}.", f.svg())


@gen("trig-which-angle", "1.11.1", count=70)
def _(r):
    """Четыре точки на окружности — назвать угол одной из них"""
    names, pts = four(r, r.choice(KEY[1:]), [])
    if 0 in pts.values():
        return None, [], ""
    n = r.choice(NAMES)
    d = pts[n]
    return (f"На окружности отмечены точки K, L, M и N. Какому углу соответствует точка {n}?", [tex(rad(x)) for x in (d, *(v for k, v in pts.items() if k != n))],
            f"Точка {n} стоит {place(d)}. От точки (1; 0) против часовой стрелки до неё {d}°, это {tex(rad(d))}.", unit_circle(pts).svg())


def segment(lo: int) -> str:
    """Промежуток длиной в оборот, начало lo — в четвертях"""
    return tex(f"\\left[{rad(lo * 90)};\\ {rad(lo * 90 + 360)}\\right)")


@gen("trig-point-segment", "2.14.5", count=90)
def _(r):
    """Отбор корней: число на заданном промежутке, которому соответствует точка"""
    d = r.choice(KEY)
    lo = r.choice([-8, -7, -6, -5, -4, -3, -2, 1, 2, 3, 4, 5, 6])
    a = d + 360 * math.ceil((lo * 90 - d) / 360)
    wrong = [a + 360, a - 360] + [w + 360 * math.ceil((lo * 90 - w) / 360) for w in around(d, r)[:3]]
    wrong = [w for w in dict.fromkeys(wrong) if w != a and w]
    r.shuffle(wrong)
    turns = (a - d) // 360
    step = f"{'+' if turns > 0 else '-'} {'' if abs(turns) == 1 else abs(turns)}{'2' if abs(turns) == 1 else ' \\cdot 2'}\\pi"
    how = f"Основной угол точки P — {tex(rad(d))}. " + (f"Сдвигаем его в нужный промежуток: {tex(f'{rad(d)} {step} = {rad(a)}')}." if turns else "Он уже лежит в нужном промежутке.")
    if a == 0:
        return None, [], ""
    return f"Какое число из промежутка {segment(lo)} соответствует точке P?", [tex(rad(x)) for x in (a, *wrong[:3])], how, unit_circle({"P": d}, radii=True).svg()


def family(d: int, step: str) -> str:
    return tex(f"{rad(d) + ' + ' if d else ''}{step}n,\\ n \\in \\mathbb{{Z}}")


@gen("trig-point-family", "2.14.5", count=30)
def _(r):
    """Запись всех чисел, которым соответствует точка или пара противоположных точек"""
    if r.random() < 0.5:
        d = r.choice(KEY)
        w = around(d, r)
        return ("Какой формулой записать все числа, которым соответствует точка P?", [family(d, "2\\pi "), family(d, "\\pi "), family(w[0], "2\\pi "), family(w[1], "2\\pi ")],
                f"Один из углов — {tex(rad(d))}, остальные отличаются на целое число полных оборотов {tex('2\\pi')}.", unit_circle({"P": d}, radii=True).svg())
    d = r.choice([x for x in KEY if x < 180])
    w = [x for x in dict.fromkeys(y % 180 for y in around(d, r)) if x not in (d, 0)]
    return ("Какой формулой записать все числа, которым соответствуют точки P и Q?", [family(d, "\\pi "), family(d, "2\\pi "), family(w[0], "\\pi "), family(d, "\\dfrac{\\pi}{2} ")],
            f"Точки P и Q стоят через пол-оборота: к {tex(rad(d))} прибавляем {tex('\\pi')} любое число раз.", unit_circle({"P": d, "Q": d + 180}, radii=True).svg())


@gen("trig-arc", "1.11.1", count=50)
def _(r):
    a, b = r.sample(KEY, 2)
    w = (b - a) % 360
    if w < 30 or w > 270 or w % 15 or w not in KEY:
        return None, [], ""
    f = unit_circle({"K": a, "L": b}, radii=True)
    arc(f, a, a + w, 1.0, 4.2)
    return ("Найдите радианную меру выделенной дуги KL.", [tex(rad(x)) for x in (w, *[x for x in dict.fromkeys([360 - w, *around(w, r)]) if x != w][:3])],
            f"Точке K соответствует угол {tex(rad(a))}, точке L — {tex(rad(b if b > a else b + 360))}. Разность — {tex(rad(w))}.", f.svg())


@gen("trig-coords", "1.11.2", count=12)
def _(r):
    d = r.choice(INNER)

    def xy(a):
        return tex(f"\\left({value('cos', a)};\\ {value('sin', a)}\\right)")

    wrong = [x for x in dict.fromkeys(xy(w) for w in mirrors(d) + [90 + d, 270 - d]) if x != xy(d)]
    r.shuffle(wrong)
    return (f"Точка P единичной окружности соответствует углу {tex(rad(d))}. Найдите её координаты.", [xy(d), *wrong[:3]],
            f"Координаты точки — {tex('(\\cos\\alpha;\\ \\sin\\alpha)')}, знаки — по четверти.", unit_circle({"P": d}, radii=True).svg())


# ------------------------------ уравнения на окружности ------------------------------

def solutions(fn: str, d: int) -> tuple[int, ...]:
    pair = {"sin": (d, 180 - d), "cos": (d, -d), "tg": (d, d + 180)}[fn]
    return tuple(sorted({x % 360 for x in pair}))


@gen("trig-circle-equation", "2.13.1", count=18)
def _(r):
    fn = r.choice(["sin", "cos", "tg"])
    d = r.choice(INNER)
    sol = solutions(fn, d)

    def eq(f, a):
        return f"{FN[f]} x = {value(f, a)}"

    pool = {eq(f, a): solutions(f, a) for f in FN for a in INNER}
    wrong = [e for e, s in pool.items() if s != sol]
    near = [e for e in wrong if set(pool[e]) & set(sol)]
    r.shuffle(near)
    right = eq(fn, d)
    why = {"sin": "У точек одна ордината, значит, одинаковый синус", "cos": "У точек одна абсцисса, значит, одинаковый косинус",
           "tg": "Точки лежат на одной прямой с центром, значит, одинаковый тангенс"}[fn]
    return ("На окружности отмечены все решения уравнения. Какого?", [tex(x) for x in (right, *near[:3])],
            f"{why}. Углы: {tex(rad(sol[0]))} и {tex(rad(sol[1]))}.", unit_circle(dict(zip("AB", sol))).svg())


# ------------------------------ формулы в общем виде ------------------------------

# эти два вопроса уже есть в шаблоне trig-formulas (review_gen_exam.py)
ASKED = {("1 + T^2A", "\\alpha"), ("\\sin(A +B)", "\\alpha")}


def formulas(name: str, lesson: str, rows, angles=("\\alpha", "\\beta")):
    """rows: (вопрос, выражение, ответ, [неверные], пояснение). A и B — углы; строка без B повторяется для α и для β"""
    cards = []
    for ask, expr, right, wrong, why in rows:
        two = "B" in expr + right
        for a, b in [angles] if two else [angles, angles[::-1]]:
            def put(s, a=a, b=b):
                return s.replace("T", "\\operatorname{tg}").replace("C", "\\operatorname{ctg}").replace("A", f" {a}").replace("B", f" {b}").replace("( ", "(")
            if (expr, a) in ASKED:
                continue
            q = tex(put(expr) + " = ?") if not ask else f"{ask} {tex(put(expr))}."
            cards.append((q, tex(put(right)), [tex(put(w)) for w in wrong], why.replace("x", "α" if a == "\\alpha" else "β")))
    flashcards(name, lesson, cards, kind="calc")


EASY = "Упростите"
FOLD = "Сверните по формуле"

formulas("trig-f-identity", "1.11.6", [
    (EASY, "1 - \\sin^2A", "\\cos^2A", ["\\cosA", "-\\cos^2A", "\\cos 2A"], "Из основного тождества: sin² + cos² = 1."),
    (EASY, "1 - \\cos^2A", "\\sin^2A", ["\\sinA", "-\\sin^2A", "\\cos 2A"], "Из основного тождества: sin² + cos² = 1."),
    (EASY, "\\sin^2A - 1", "-\\cos^2A", ["\\cos^2A", "-\\sin^2A", "\\cos 2A"], "sin² − 1 = −(1 − sin²) = −cos²."),
    (EASY, "\\cos^2A - 1", "-\\sin^2A", ["\\sin^2A", "-\\cos^2A", "\\cos 2A"], "cos² − 1 = −(1 − cos²) = −sin²."),
    (EASY, "(1 - \\sinA)(1 + \\sinA)", "\\cos^2A", ["\\sin^2A", "1", "-\\cos^2A"], "Разность квадратов: 1 − sin² = cos²."),
    (EASY, "(1 - \\cosA)(1 + \\cosA)", "\\sin^2A", ["\\cos^2A", "1", "-\\sin^2A"], "Разность квадратов: 1 − cos² = sin²."),
    (EASY, "5\\sin^2A + 5\\cos^2A", "5", ["1", "10", "25"], "Выносим 5 за скобку: в скобке остаётся 1."),
    (EASY, "\\sin^2A + \\cos^2A + 1", "2", ["1", "0", "2\\cos^2A"], "Сумма квадратов синуса и косинуса одного угла равна 1."),
    (EASY, "\\sin^2A + \\cos^2A + \\sin^2B + \\cos^2B", "2", ["1", "4", "0"], "Для каждого угла сумма квадратов равна 1: 1 + 1."),
])

formulas("trig-f-tg", "1.11.6", [
    ("", "1 + T^2A", "\\dfrac{1}{\\cos^2A}", ["\\dfrac{1}{\\sin^2A}", "\\cos^2A", "1"], "Делим основное тождество на cos²."),
    ("", "1 + C^2A", "\\dfrac{1}{\\sin^2A}", ["\\dfrac{1}{\\cos^2A}", "\\sin^2A", "1"], "Делим основное тождество на sin²."),
    ("", "\\dfrac{1}{\\cos^2A} - 1", "T^2A", ["C^2A", "\\sin^2A", "\\cos^2A"], "Из формулы 1 + tg² = 1/cos²."),
    ("", "\\dfrac{1}{\\sin^2A} - 1", "C^2A", ["T^2A", "\\sin^2A", "\\cos^2A"], "Из формулы 1 + ctg² = 1/sin²."),
    ("", "\\dfrac{1}{1 + T^2A}", "\\cos^2A", ["\\sin^2A", "C^2A", "\\dfrac{1}{\\cos^2A}"], "1 + tg² = 1/cos², переворачиваем дробь."),
    (EASY, "(1 + T^2A)\\cos^2A", "1", ["\\sin^2A", "T^2A", "\\cos^2A"], "1 + tg² = 1/cos², косинусы сокращаются."),
    (EASY, "TA \\cdot CA", "1", ["0", "\\sinA", "T^2A"], "Тангенс и котангенс — взаимно обратные."),
    (EASY, "TA \\cdot \\cosA", "\\sinA", ["\\cosA", "1", "CA"], "tg = sin/cos, косинус сокращается."),
    (EASY, "CA \\cdot \\sinA", "\\cosA", ["\\sinA", "1", "TA"], "ctg = cos/sin, синус сокращается."),
])

SUM_SIN = "Синус суммы и разности: sin·cos и cos·sin, знак сохраняется."
SUM_COS = "Косинус суммы и разности: cos·cos и sin·sin, знак меняется."
ss, sd = "\\sinA\\cosB + \\cosA\\sinB", "\\sinA\\cosB - \\cosA\\sinB"
cs, cd = "\\cosA\\cosB - \\sinA\\sinB", "\\cosA\\cosB + \\sinA\\sinB"
S1, S2, C1, C2 = "\\sin(A +B)", "\\sin(A -B)", "\\cos(A +B)", "\\cos(A -B)"

formulas("trig-f-sum", "2.9.3", [
    ("", S1, ss, [sd, cs, cd, "\\sinA + \\sinB"], SUM_SIN),
    ("", S2, sd, [ss, cs, cd, "\\sinA - \\sinB"], SUM_SIN),
    ("", C1, cs, [cd, ss, sd, "\\cosA + \\cosB"], SUM_COS),
    ("", C2, cd, [cs, ss, sd, "\\cosA - \\cosB"], SUM_COS),
    (FOLD, ss, S1, [S2, C1, C2], SUM_SIN),
    (FOLD, sd, S2, [S1, C1, C2], SUM_SIN),
    (FOLD, cs, C1, [C2, S1, S2], SUM_COS),
    (FOLD, cd, C2, [C1, S1, S2], SUM_COS),
    (EASY, f"{S1} + {S2}", "2\\sinA\\cosB", ["2\\cosA\\sinB", "2\\sinA", "\\sin 2A"], "Слагаемые cos·sin с разными знаками сокращаются."),
    (EASY, f"{S1} - {S2}", "2\\cosA\\sinB", ["2\\sinA\\cosB", "2\\sinB", "0"], "Слагаемые sin·cos сокращаются."),
    (EASY, f"{C2} + {C1}", "2\\cosA\\cosB", ["2\\sinA\\sinB", "2\\cosA", "\\cos 2A"], "Слагаемые sin·sin с разными знаками сокращаются."),
    (EASY, f"{C2} - {C1}", "2\\sinA\\sinB", ["2\\cosA\\cosB", "-2\\sinA\\sinB", "0"], "Слагаемые cos·cos сокращаются."),
])

DS = "Синус двойного угла: sin 2x = 2 sin x cos x."
DC = "Косинус двойного угла: cos 2x = cos² x − sin² x = 2cos² x − 1 = 1 − 2sin² x."

formulas("trig-f-double", "2.9.2", [
    ("", "\\sin 2B", "2\\sinB\\cosB", ["2\\sinB", "\\sinB\\cosB", "\\cos^2B - \\sin^2B"], DS),
    ("", "\\cos 2B", "\\cos^2B - \\sin^2B", ["2\\cosB", "\\sin^2B - \\cos^2B", "2\\sinB\\cosB"], DC),
    (FOLD, "2\\sinA\\cosA", "\\sin 2A", ["\\cos 2A", "\\sin^2A", "2\\sin 2A"], DS),
    (FOLD, "\\cos^2A - \\sin^2A", "\\cos 2A", ["\\sin 2A", "1", "-\\cos 2A"], DC),
    (FOLD, "\\sin^2A - \\cos^2A", "-\\cos 2A", ["\\cos 2A", "\\sin 2A", "-1"], DC),
    (FOLD, "2\\cos^2A - 1", "\\cos 2A", ["\\sin 2A", "-\\cos 2A", "\\cos^2A"], DC),
    (FOLD, "1 - 2\\sin^2A", "\\cos 2A", ["\\sin 2A", "-\\cos 2A", "\\sin^2A"], DC),
    (FOLD, "\\sinA\\cosA", "\\dfrac{1}{2}\\sin 2A", ["\\sin 2A", "2\\sin 2A", "\\dfrac{1}{2}\\cos 2A"], DS),
    (EASY, "\\dfrac{\\sin 2A}{\\cosA}", "2\\sinA", ["\\sinA", "2\\cosA", "TA"], "Раскрываем sin 2x = 2 sin x cos x и сокращаем."),
    (EASY, "\\dfrac{\\sin 2A}{2\\sinA}", "\\cosA", ["\\sinA", "2\\cosA", "1"], "Раскрываем sin 2x = 2 sin x cos x и сокращаем."),
    (EASY, "(\\sinA + \\cosA)^2", "1 + \\sin 2A", ["1", "1 + \\cos 2A", "1 - \\sin 2A"], "Сумма квадратов даёт 1, удвоенное произведение — sin 2x."),
    (EASY, "(\\sinA - \\cosA)^2", "1 - \\sin 2A", ["1", "1 - \\cos 2A", "1 + \\sin 2A"], "Сумма квадратов даёт 1, удвоенное произведение — sin 2x."),
    (EASY, "\\cos 2A + 2\\sin^2A", "1", ["0", "\\cos^2A", "2"], DC),
])
