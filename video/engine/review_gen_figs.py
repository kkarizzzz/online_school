"""Разминка по заданиям ЕГЭ: чертежи и простые шаги из второй части.

Вопросы с картинкой («Отрезок CH на рисунке — это…», «Как расположены прямые AB и C₁D₁?»,
«Какой знак у производной в точке x₀?») рисуются тем же модулем, что и чертежи банка заданий
(backend/app/bankgen/figures.py), поэтому выглядят как в ЕГЭ. Шаблон возвращает SVG четвёртым элементом.

Шаги второй части — одно действие из большой задачи (номера КИМ 2027): какую замену сделать в №14, какое ОДЗ
у логарифма в №16, во сколько раз растёт долг в финансовой задаче №13, где центр окружности в №18.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.bankgen.figures import (  # noqa: E402
    Figure, axes, bisector_foot, box, foot, hermite, mid, polar, proj, sample_curve, tri_from_angles,
)

from review_gen import flashcards, frac_tex, gen, num, tex  # noqa: E402

T = dict(kind="theory")


def pick(right, pool, r, n=3):
    """Правильный ответ первым и до n других из pool"""
    others = [x for x in dict.fromkeys(pool) if x != right]
    r.shuffle(others)
    return [right, *others[:n]]


def signed(x, first=False) -> str:
    """Слагаемое со знаком для TeX: «+ 3», «- 5»; первое слагаемое без плюса"""
    if first:
        return f"-{-x}" if x < 0 else f"{x}"
    return f"- {-x}" if x < 0 else f"+ {x}"


def coef(a, var) -> str:
    """Коэффициент перед переменной: 1·x → x, −1·x → −x, 3·9ˣ → 3·9^x"""
    dot = "\\cdot " if var[0].isdigit() else ""
    return var if a == 1 else f"-{var}" if a == -1 else f"{a}{dot}{var}"


def term(a, var) -> str:
    """Слагаемое со знаком: «+ 3 sin x», «- sin x»"""
    body = coef(abs(a), var)
    return f"- {body}" if a < 0 else f"+ {body}"


# ====================================== планиметрия ======================================

TRI_NAMES = ["ABC", "KLM", "MNP", "DEF", "PQR", "ABD", "KMN", "SRT"]
FOOT_NAMES = "HDKEMLT"


@gen("fig-tri-element", "4.2.4", count=320, **T)
def _(r):
    a, b = r.randint(40, 80), r.randint(40, 80)
    if abs(a - b) < 12:
        b = a + 15 if a < 65 else a - 15
    A, B, C = tri_from_angles(a, b)
    n1, n2, n3 = r.choice(TRI_NAMES)
    free = [c for c in FOOT_NAMES if c not in (n1, n2, n3)]
    x, y = r.sample(free, 2)
    kind = r.choice(["высота", "медиана", "биссектриса", "средняя линия"])
    f = Figure(width=300, height=210)
    for n, p in ((n1, A), (n2, B), (n3, C)):
        f.point(n, p)
    f.polygon(n1, n2, n3)
    if kind == "средняя линия":
        f.point(x, mid(C, A))
        f.point(y, mid(C, B))
        f.segment(x, y)
        f.tick(n3, x)
        f.tick(x, n1)
        f.tick(n3, y, 2)
        f.tick(y, n2, 2)
        seg, labels = x + y, (n1, n2, n3, x, y)
        why = "Отрезок соединяет середины двух сторон."
    else:
        P = {"высота": foot(C, A, B), "медиана": mid(A, B), "биссектриса": bisector_foot(C, A, B)}[kind]
        f.point(x, P)
        f.segment(n3, x)
        if kind == "высота":
            f.right_angle(x, n2, n3)
            why = "Отрезок перпендикулярен стороне — отмечен прямой угол."
        elif kind == "медиана":
            f.tick(n1, x)
            f.tick(x, n2)
            why = "Отрезок делит противолежащую сторону пополам — отмечены равные части."
        else:
            f.angle_arc(n3, n1, x)
            f.angle_arc(n3, x, n2)
            why = "Отрезок делит угол пополам — отмечены равные углы."
        seg, labels = n3 + x, (n1, n2, n3, x)
    for n in labels:
        f.label(n)
    return (f"Отрезок {seg} на рисунке — это:", pick(kind, ["высота", "медиана", "биссектриса", "средняя линия"], r), why, f.svg())


CIRCLE_NAMES = ["ABC", "MNK", "PQR", "DEF", "KLM"]


@gen("fig-circle-angle", "4.5.2", count=200, **T)
def _(r):
    kind = r.choice(["вписанный", "центральный", "между касательной и хордой"])
    n1, v, n2 = r.choice(CIRCLE_NAMES)
    f = Figure(width=260, height=240)
    f.point("O", (0, 0))
    f.circle("O", 1)
    f.dot("O")
    f.label("O")
    t1, t2 = r.randint(195, 240), r.randint(300, 345)
    if kind == "вписанный":
        f.point(n1, polar((0, 0), 1, t1))
        f.point(n2, polar((0, 0), 1, t2))
        f.point(v, polar((0, 0), 1, r.randint(60, 120)))
        f.segment(v, n1)
        f.segment(v, n2)
        why = "Вершина лежит на окружности, стороны пересекают её."
    elif kind == "центральный":
        f.point(n1, polar((0, 0), 1, t1))
        f.point(n2, polar((0, 0), 1, t2))
        v = "O"
        f.segment(v, n1)
        f.segment(v, n2)
        why = "Вершина угла — центр окружности."
    else:
        tv = r.randint(250, 290)
        V = f.point(v, polar((0, 0), 1, tv))
        f.point(n1, polar((0, 0), 1, tv + r.randint(100, 150)))
        d = (-math.sin(math.radians(tv)), math.cos(math.radians(tv)))
        f.point(n2, (V[0] + 1.1 * d[0], V[1] + 1.1 * d[1]))
        f.segment(v, n1)
        f.segment((V[0] - 0.6 * d[0], V[1] - 0.6 * d[1]), n2)
        why = "Одна сторона — хорда, другая — касательная в её конце."
    for n in (n1, v, n2):
        if n != "O":
            f.label(n)
    return (f"Угол {n1}{v}{n2} на рисунке — какой?", pick(kind, ["вписанный", "центральный", "между касательной и хордой"], r), why, f.svg())


@gen("fig-line-circle", "4.5.3", count=90, **T)
def _(r):
    kind = r.choice(["касается окружности", "пересекает окружность в двух точках", "не имеет с окружностью общих точек"])
    d = {"касается окружности": 1.0, "пересекает окружность в двух точках": r.uniform(0.15, 0.8),
         "не имеет с окружностью общих точек": r.uniform(1.25, 1.6)}[kind]
    phi = math.radians(r.randint(0, 359))
    n = (math.cos(phi), math.sin(phi))
    t = (-n[1], n[0])
    base = (n[0] * d, n[1] * d)
    f = Figure(width=260, height=240)
    f.point("O", (0, 0))
    f.circle("O", 1)
    f.dot("O")
    f.label("O")
    p1 = (base[0] - 1.7 * t[0], base[1] - 1.7 * t[1])
    p2 = (base[0] + 1.7 * t[0], base[1] + 1.7 * t[1])
    f.segment(p1, p2)
    f.text((p2[0] + 0.15 * n[0] + 0.12 * t[0], p2[1] + 0.15 * n[1] + 0.12 * t[1]), "a", 17, italic=True)
    f.extra_bounds += [p1, p2]
    why = {"касается окружности": "Расстояние от центра до прямой равно радиусу.",
           "пересекает окружность в двух точках": "Расстояние от центра до прямой меньше радиуса.",
           "не имеет с окружностью общих точек": "Расстояние от центра до прямой больше радиуса."}[kind]
    return "Как прямая a расположена относительно окружности?", pick(kind, ["касается окружности", "пересекает окружность в двух точках", "не имеет с окружностью общих точек"], r), why, f.svg()


QUAD_NAMES = ["ABCD", "KLMN", "MNPQ", "PQRS", "EFGH"]


@gen("fig-quad-type", "4.4.1", count=200, **T)
def _(r):
    kind = r.choice(["квадрат", "прямоугольник", "ромб", "параллелограмм", "трапеция"])
    w, h = r.uniform(1.4, 2.2), r.uniform(0.8, 1.3)
    s = r.uniform(0.4, 0.8)
    if kind == "квадрат":
        pts = [(0, 0), (1.3, 0), (1.3, 1.3), (0, 1.3)]
    elif kind == "прямоугольник":
        pts = [(0, 0), (w, 0), (w, h), (0, h)]
    elif kind == "ромб":
        ang = math.radians(r.randint(55, 70))
        pts = [(0, 0), (1.3, 0), (1.3 + 1.3 * math.cos(ang), 1.3 * math.sin(ang)), (1.3 * math.cos(ang), 1.3 * math.sin(ang))]
    elif kind == "параллелограмм":
        pts = [(0, 0), (w, 0), (w + s, h), (s, h)]
    else:
        top = r.uniform(0.5, 1.1)
        left = r.uniform(0.1, w - top - 0.1)
        pts = [(0, 0), (w, 0), (left + top, h), (left, h)]
    rot = math.radians(r.choice([0, 0, r.randint(-15, 15)]))
    pts = [(x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)) for x, y in pts]
    names = r.choice(QUAD_NAMES)
    f = Figure(width=280, height=200)
    for n, p in zip(names, pts):
        f.point(n, p)
    f.polygon(*names)
    a, b, c, d = names
    if kind in ("квадрат", "ромб"):
        for u, v in ((a, b), (b, c), (c, d), (d, a)):
            f.tick(u, v)
    if kind in ("прямоугольник", "параллелограмм"):
        f.tick(a, b)
        f.tick(c, d)
        f.tick(b, c, 2)
        f.tick(d, a, 2)
    if kind in ("квадрат", "прямоугольник"):
        f.right_angle(a, b, d)
    for n in names:
        f.label(n)
    why = {"квадрат": "Все стороны равны и угол прямой.", "прямоугольник": "Противоположные стороны равны, угол прямой.",
           "ромб": "Все стороны равны, углы не прямые.", "параллелограмм": "Противоположные стороны попарно равны, углы не прямые.",
           "трапеция": "Параллельна только одна пара сторон — основания."}[kind]
    return "Какая фигура изображена на рисунке?", pick(kind, ["квадрат", "прямоугольник", "ромб", "параллелограмм", "трапеция"], r), why, f.svg()


# ====================================== графики ======================================

def plot(func, x0=-5, x1=5, y0=-5, y1=5, ticks=True):
    f = Figure(width=270, height=270, pad=18)
    axes(f, x0, x1, y0, y1, ticks=ticks)
    f.curve(sample_curve(func, x0, x1, 300), ylim=(y0, y1))
    return f


@gen("fig-parabola", "3.3.1", count=260, **T)
def _(r):
    a = r.choice([1, -1, 0.5, -0.5, 2, -2])
    h, k = r.randint(-3, 3), r.randint(-4, 2) if a > 0 else r.randint(-2, 4)
    c = a * h * h + k
    f = plot(lambda x: a * (x - h) ** 2 + k)
    q = r.choice(["a", "roots", "c"])
    if q == "a":
        return ("На рисунке график y = ax² + bx + c. Какой знак у a?", ["a > 0" if a > 0 else "a < 0", "a < 0" if a > 0 else "a > 0", "a = 0"],
                f"Ветви направлены {'вверх' if a > 0 else 'вниз'}.", f.svg())
    if q == "roots":
        n = 1 if k == 0 else 2 if (k > 0) != (a > 0) else 0
        if n == 2 and h + math.sqrt(-k / a) > 5 or n == 2 and h - math.sqrt(-k / a) < -5:
            return None, [], ""
        return ("На рисунке график y = f(x). Сколько корней у уравнения f(x) = 0?", pick(str(n), ["0", "1", "2", "3"], r),
                "Корни — точки пересечения графика с осью Ox.", f.svg())
    if c == 0 or abs(c) > 5:
        return None, [], ""
    return ("На рисунке график y = ax² + bx + c. Какой знак у c?", ["c > 0" if c > 0 else "c < 0", "c < 0" if c > 0 else "c > 0", "c = 0"],
            "c — ордината точки пересечения с осью Oy.", f.svg())


@gen("fig-line", "3.2.1", count=150, **T)
def _(r):
    k = r.choice([0.5, 1, 2, 3, -0.5, -1, -2, -3])
    b = r.randint(-4, 4)
    f = plot(lambda x: k * x + b)
    if r.random() < 0.5 or b == 0:
        return ("На рисунке график y = kx + b. Какой знак у k?", ["k > 0" if k > 0 else "k < 0", "k < 0" if k > 0 else "k > 0", "k = 0"],
                f"Прямая {'возрастает' if k > 0 else 'убывает'}.", f.svg())
    return ("На рисунке график y = kx + b. Какой знак у b?", ["b > 0" if b > 0 else "b < 0", "b < 0" if b > 0 else "b > 0", "b = 0"],
            "b — ордината точки пересечения с осью Oy.", f.svg())


@gen("fig-hyperbola", "3.4.1", count=16, **T)
def _(r):
    k = r.choice([1, 2, 3, 4, 6, -1, -2, -3, -4, -6])
    f = Figure(width=270, height=270, pad=18)
    axes(f, -5, 5, -5, 5)
    for x0, x1 in ((-5, -0.15), (0.15, 5)):
        f.curve(sample_curve(lambda x: k / x, x0, x1, 200), ylim=(-5, 5))
    return ("На рисунке график y = k/x. Какой знак у k?", ["k > 0" if k > 0 else "k < 0", "k < 0" if k > 0 else "k > 0", "k = 0"],
            f"Ветви в {'I и III' if k > 0 else 'II и IV'} четвертях.", f.svg())


@gen("fig-derivative", "3.7.3", count=260, **T)
def _(r):
    xs = sorted(r.sample([-3, -2, -1, 0, 1, 2, 3], 3))
    if xs[1] - xs[0] < 2 or xs[2] - xs[1] < 2:
        xs = [-3, 0, 3]
    up = r.random() < 0.5
    ys, y = [], r.uniform(-1, 1)
    knots = [(-5.5, y, 0)]
    for x in xs:
        y = r.uniform(1.5, 3.5) if up else r.uniform(-3.5, -1.5)
        knots.append((x, y, 0))
        up = not up
    knots.append((5.5, r.uniform(1, 3) if up else r.uniform(-3, -1), 0))
    func = hermite(knots)
    f = Figure(width=300, height=230, pad=18)
    f.items.append(("seg", (-5.6, 0), (5.9, 0), False, 1.4))
    f.items.append(("seg", (0, -4.2), (0, 4.3), False, 1.4))
    f.items.append(("axisarrow", (5.9, 0), "x"))
    f.items.append(("axisarrow", (0, 4.3), "y"))
    f.text((5.8, -0.55), "x", 16, italic=True)
    f.text((-0.4, 4.2), "y", 16, italic=True)
    f.extra_bounds += [(-5.6, -4.3), (6.1, 4.5)]
    f.curve(sample_curve(func, -5.5, 5.5, 300))
    if r.random() < 0.4:
        x0 = r.choice(xs)
        sign = "f′(x₀) = 0"
    else:
        seg = r.randint(0, len(knots) - 2)
        a, b = knots[seg][0], knots[seg + 1][0]
        x0 = round(a + (b - a) * r.uniform(0.35, 0.65), 1)
        sign = "f′(x₀) > 0" if knots[seg + 1][1] > knots[seg][1] else "f′(x₀) < 0"
    y0 = func(x0)
    f.point("P", (x0, y0))
    f.dot("P")
    f.segment((x0, 0), (x0, y0), dashed=True, width=1.1)
    f.text((x0, -0.6 if y0 > 0 else 0.6), "x₀", 16, italic=True)
    why = {"f′(x₀) = 0": "В точке экстремума касательная горизонтальна.",
           "f′(x₀) > 0": "В точке x₀ функция возрастает.", "f′(x₀) < 0": "В точке x₀ функция убывает."}[sign]
    return ("На рисунке график функции y = f(x). Какой знак у производной в точке x₀?", pick(sign, ["f′(x₀) > 0", "f′(x₀) < 0", "f′(x₀) = 0"], r), why, f.svg())


@gen("fig-unit-circle", "1.11.3", count=220, **T)
def _(r):
    t = r.choice([d for d in range(10, 360, 5) if d % 90])
    q = r.choice(["quarter", "sin", "cos"])
    f = Figure(width=240, height=240, pad=18)
    f.items.append(("seg", (-1.35, 0), (1.45, 0), False, 1.2))
    f.items.append(("seg", (0, -1.35), (0, 1.45), False, 1.2))
    f.items.append(("axisarrow", (1.45, 0), "x"))
    f.items.append(("axisarrow", (0, 1.45), "y"))
    f.text((1.4, -0.15), "x", 15, italic=True)
    f.text((-0.13, 1.42), "y", 15, italic=True)
    f.point("O", (0, 0))
    f.circle("O", 1)
    P = f.point("P", polar((0, 0), 1, t))
    f.dot("P")
    f.label("P")
    f.segment("O", "P", dashed=True, width=1.1)
    f.text((1.1, 0.1), "1", 13)
    quarter = ["I", "II", "III", "IV"][t // 90]
    if q == "quarter":
        return ("Точка P на единичной окружности соответствует углу α. В какой четверти α?", pick(quarter, ["I", "II", "III", "IV"], r),
                "Четверти считают против часовой стрелки от положительного луча Ox.", f.svg())
    v = P[1] if q == "sin" else P[0]
    name = "sin α" if q == "sin" else "cos α"
    return (f"Точка P на единичной окружности соответствует углу α. Какой знак у {name}?",
            [f"{name} > 0" if v > 0 else f"{name} < 0", f"{name} < 0" if v > 0 else f"{name} > 0", f"{name} = 0"],
            f"{name} — {'ордината' if q == 'sin' else 'абсцисса'} точки P.", f.svg())


# ====================================== стереометрия ======================================

CUBE = {"A": (0, 0, 0), "B": (1, 0, 0), "C": (1, 1, 0), "D": (0, 1, 0)}
CUBE.update({k + "1": (x, y, 1) for k, (x, y, _) in list(CUBE.items())})
EDGES = [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A1", "B1"), ("B1", "C1"), ("C1", "D1"), ("D1", "A1"),
         ("A", "A1"), ("B", "B1"), ("C", "C1"), ("D", "D1")]
DIAGS = [("A", "C"), ("B", "D"), ("A1", "C1"), ("B1", "D1"), ("A", "B1"), ("A1", "B"), ("C", "D1"), ("C1", "D"),
         ("A", "D1"), ("A1", "D"), ("B", "C1"), ("B1", "C")]
HIDDEN_FACES = [lambda p: p[0] == 0, lambda p: p[1] == 1, lambda p: p[2] == 0]   # левая, задняя, нижняя


def _sub(v: tuple, w: tuple) -> tuple:
    return tuple(a - b for a, b in zip(v, w))


def _cross(v, w):
    return (v[1] * w[2] - v[2] * w[1], v[2] * w[0] - v[0] * w[2], v[0] * w[1] - v[1] * w[0])


def _dot(v, w):
    return sum(a * b for a, b in zip(v, w))


def _vname(n: str) -> str:
    return n[0] + "₁" if n.endswith("1") else n


@gen("fig-cube-lines", "4.8.2", count=260, **T)
def _(r):
    l1, l2 = r.sample(EDGES + DIAGS, 2)
    p, q = CUBE[l1[0]], CUBE[l1[1]]
    s, t = CUBE[l2[0]], CUBE[l2[1]]
    d1, d2 = _sub(q, p), _sub(t, s)
    cr = _cross(d1, d2)
    if cr == (0, 0, 0):
        if _cross(d1, _sub(s, p)) == (0, 0, 0):
            return None, [], ""
        kind, why = "параллельны", "Прямые лежат в одной плоскости и не пересекаются."
    elif _dot(_sub(s, p), cr) == 0:
        kind, why = "пересекаются", "Прямые лежат в одной плоскости и не параллельны."
    else:
        kind, why = "скрещиваются", "Прямые не лежат в одной плоскости."
    f = Figure(width=270, height=240)
    box(f, 1, 1, 1)
    for u, v in (l1, l2):
        if (u, v) in EDGES or (v, u) in EDGES:
            hidden = (u, v) in (("C", "D"), ("D", "A"), ("D", "D1"))
        else:
            hidden = any(face(CUBE[u]) and face(CUBE[v]) for face in HIDDEN_FACES)
        f.segment(u, v, dashed=hidden, width=3.4)
    name = lambda l: _vname(l[0]) + _vname(l[1])  # noqa: E731
    return (f"Как расположены прямые {name(l1)} и {name(l2)} в кубе?", pick(kind, ["параллельны", "пересекаются", "скрещиваются"], r),
            why, f.svg())


PYR_NAMES = ["SABCD", "MABCD", "SKLMN", "PABCD"]


@gen("fig-pyramid", "4.9.2", count=40, **T)
def _(r):
    names = r.choice(PYR_NAMES)
    S, A, B, C, D = names
    base = {A: (-1, -1, 0), B: (1, -1, 0), C: (1, 1, 0), D: (-1, 1, 0)}
    f = Figure(width=260, height=250)
    for n, (x, y, z) in base.items():
        f.point(n, proj(x, y, z, k=0.5))
    f.point(S, proj(0, 0, 2.3, k=0.5))
    f.point("O", proj(0, 0, 0, k=0.5))
    for u, v in ((A, B), (B, C), (S, A), (S, B), (S, C)):
        f.segment(u, v)
    for u, v in ((C, D), (D, A), (S, D)):
        f.segment(u, v, dashed=True)
    kind = r.choice(["высота пирамиды", "апофема", "боковое ребро", "диагональ основания"])
    if kind == "высота пирамиды":
        f.segment(S, "O", dashed=True, width=3)
        seg, why = S + "O", "Перпендикуляр из вершины к плоскости основания, O — центр основания."
        f.label("O")
    elif kind == "апофема":
        u, v = r.choice([(A, B), (B, C)])
        f.point("M", mid(f.points[u], f.points[v]))
        f.segment(S, "M", width=3)
        f.right_angle("M", v, S)
        f.label("M")
        seg, why = S + "M", "Высота боковой грани, проведённая из вершины пирамиды."
    elif kind == "боковое ребро":
        u = r.choice([A, B, C])
        f.segment(S, u, width=3)
        seg, why = S + u, "Отрезок от вершины пирамиды до вершины основания."
    else:
        u, v = r.choice([(A, C), (B, D)])
        f.segment(u, v, dashed=True, width=3)
        seg, why = u + v, "Соединяет противоположные вершины основания."
    for n in (S, A, B, C, D):
        f.label(n)
    return (f"{names} — правильная четырёхугольная пирамида. Отрезок {seg} на рисунке — это:",
            pick(kind, ["высота пирамиды", "апофема", "боковое ребро", "диагональ основания"], r), why, f.svg())


@gen("fig-solid", "4.9.3", count=12, **T)
def _(r):
    kind = r.choice(["цилиндр", "конус", "шар", "призма"])
    f = Figure(width=200, height=220)
    R, H = r.uniform(0.8, 1.1), r.uniform(1.4, 2.0)
    if kind == "цилиндр":
        f.ellipse((0, 0), R, 0.3 * R)
        f.ellipse((0, H), R, 0.3 * R, back="solid")
        f.segment((-R, 0), (-R, H))
        f.segment((R, 0), (R, H))
    elif kind == "конус":
        f.ellipse((0, 0), R, 0.3 * R)
        f.segment((-R, 0), (0, H))
        f.segment((R, 0), (0, H))
        f.extra_bounds.append((0, H))
    elif kind == "шар":
        f.circle((0, 0), R)
        f.ellipse((0, 0), R, 0.3 * R)
    else:
        top = []
        for i, ang in enumerate((200, 330, 80)):
            p = polar((0, 0), R, ang)
            p = (p[0], 0.35 * p[1])
            top.append(p)
        for i in range(3):
            a, b = top[i], top[(i + 1) % 3]
            f.segment(a, b, dashed=i == 2)
            f.segment((a[0], a[1] + H), (b[0], b[1] + H))
            f.segment(a, (a[0], a[1] + H), dashed=i == 2)
        f.extra_bounds += [(p[0], p[1] + H) for p in top] + top
    return "Какое тело изображено на рисунке?", pick(kind, ["цилиндр", "конус", "шар", "призма", "пирамида"], r), "", f.svg()


# ====================================== числовая прямая ======================================

def _interval(a, b, left_closed, right_closed) -> str:
    lo = "(−∞" if a is None else ("[" if left_closed else "(") + num(a)
    hi = "+∞)" if b is None else num(b) + ("]" if right_closed else ")")
    return f"{lo}; {hi}"


@gen("fig-number-line", "2.8.3", count=220, **T)
def _(r):
    a, b = sorted(r.sample(range(-5, 6), 2))
    kind = r.choice(["segment", "segment", "left", "right"])
    lc, rc = r.random() < 0.5, r.random() < 0.5
    f = Figure(width=320, height=90, pad=14)
    f.items.append(("seg", (-6.5, 0), (6.6, 0), False, 1.4))
    f.items.append(("axisarrow", (6.6, 0), "x"))
    f.text((6.5, -0.7), "x", 15, italic=True)
    f.extra_bounds += [(-6.5, -1), (6.8, 1)]
    if min(abs(a), abs(b)) >= 2:
        f.segment((0, -0.18), (0, 0.18), width=1.4)
        f.text((0, -0.75), "0", 15)
    if kind == "segment":
        lo, hi, right = a, b, _interval(a, b, lc, rc)
        f.segment((a, 0), (b, 0), width=5)
        ends = [(a, lc), (b, rc)]
    elif kind == "left":
        lo, hi, right = None, b, _interval(None, b, False, rc)
        f.segment((-6.4, 0), (b, 0), width=5)
        ends = [(b, rc)]
    else:
        lo, hi, right = a, None, _interval(a, None, lc, False)
        f.segment((a, 0), (6.4, 0), width=5)
        ends = [(a, lc)]
    for x, closed in ends:
        f.point(f"p{x}", (x, 0))
        if closed:
            f.items.append(("dot", (x, 0)))
        else:
            f.hollow((x, 0))
        f.text((x, -0.75), num(x), 15)
    pool = [_interval(lo, hi, not lc, rc), _interval(lo, hi, lc, not rc), _interval(lo, hi, not lc, not rc),
            _interval(None, lo, False, lc) if lo is not None else _interval(hi, None, not rc, False),
            _interval(hi, None, rc, False) if hi is not None else _interval(None, lo, False, not lc)]
    return ("Какой промежуток изображён на числовой прямой?", pick(right, pool, r),
            "Закрашенная точка входит в промежуток — квадратная скобка, выколотая не входит — круглая.", f.svg())


# ====================================== шаги второй части ======================================

METHODS = {
    "t = sin x": "квадратное относительно sin x",
    "t = cos x": "квадратное относительно cos x",
    "cos²x = 1 − sin²x, затем t = sin x": "есть и cos²x, и sin x",
    "t = 2ˣ": "4ˣ = (2ˣ)²",
    "t = 3ˣ": "9ˣ = (3ˣ)²",
    "t = log₂ x": "квадратное относительно log₂ x",
    "разделить обе части на cos²x": "однородное уравнение второй степени",
    "cos 2x = 1 − 2sin²x, затем t = sin x": "формула двойного угла сводит к sin x",
    "sin 2x = 2 sin x cos x и вынести cos x": "общий множитель cos x",
}


@gen("p2-substitution", "2.14.1", count=320, **T)
def _(r):
    a, b, c = r.choice([1, 2, 3, 4, -2, 6]), r.choice([-7, -5, -3, -1, 1, 3, 5, 7]), r.choice([-4, -3, -2, -1, 1, 2, 3])
    m = r.choice(list(METHODS))
    eq = {
        "t = sin x": f"{coef(a, '\\sin^2 x')} {term(b, '\\sin x')} {signed(c)} = 0",
        "t = cos x": f"{coef(a, '\\cos^2 x')} {term(b, '\\cos x')} {signed(c)} = 0",
        "cos²x = 1 − sin²x, затем t = sin x": f"{coef(a, '\\cos^2 x')} {term(b, '\\sin x')} {signed(c)} = 0",
        "t = 2ˣ": f"{coef(a, '4^x')} {term(b, '2^x')} {signed(c)} = 0",
        "t = 3ˣ": f"{coef(a, '9^x')} {term(b, '3^x')} {signed(c)} = 0",
        "t = log₂ x": f"{coef(a, '\\log_2^2 x')} {term(b, '\\log_2 x')} {signed(c)} = 0",
        "разделить обе части на cos²x": f"{coef(a, '\\sin^2 x')} {term(b, '\\sin x\\cos x')} {term(c, '\\cos^2 x')} = 0",
        "cos 2x = 1 − 2sin²x, затем t = sin x": f"\\cos 2x {term(b, '\\sin x')} {signed(c)} = 0",
        "sin 2x = 2 sin x cos x и вынести cos x": f"\\sin 2x = {coef(b, '\\cos x')}",
    }[m]
    return (f"С чего начать решение уравнения {tex(eq)}?", pick(m, TRAPS[m], r), f"Здесь {METHODS[m]}.")


# Неверные шаги — из того же типа уравнений, чтобы ответ не угадывался по «чужим» буквам
TRAPS = {
    "t = sin x": ["t = cos x", "t = sin 2x", "разделить обе части на cos²x", "t = sin x + cos x"],
    "t = cos x": ["t = sin x", "t = cos 2x", "разделить обе части на sin x", "cos²x = 1 − sin²x, затем t = sin x"],
    "cos²x = 1 − sin²x, затем t = sin x": ["t = cos x", "t = sin x cos x", "разделить обе части на cos²x", "t = cos²x + sin x"],
    "t = 2ˣ": ["t = 4ˣ", "t = x²", "прологарифмировать обе части по основанию 4", "t = 2x"],
    "t = 3ˣ": ["t = 9ˣ", "t = x²", "прологарифмировать обе части по основанию 9", "t = 3x"],
    "t = log₂ x": ["t = x²", "t = 2ˣ", "перейти к десятичным логарифмам", "t = logₓ 2"],
    "разделить обе части на cos²x": ["t = sin x", "t = cos x", "cos²x = 1 − sin²x, затем t = sin x", "разделить обе части на sin x"],
    "cos 2x = 1 − 2sin²x, затем t = sin x": ["t = cos 2x", "t = cos x", "разделить обе части на cos x", "cos 2x = 2 sin x cos x"],
    "sin 2x = 2 sin x cos x и вынести cos x": ["разделить обе части на cos x", "t = sin x", "t = cos 2x", "возвести обе части в квадрат"],
}


def _pi(fr) -> str:
    """Дробь π в TeX: 7π/6 → \\dfrac{7\\pi}{6}"""
    p, q = fr
    if p == 0:
        return "0"
    g = math.gcd(abs(p), q)
    p, q = p // g, q // g
    s = "-" if p < 0 else ""
    p = abs(p)
    top = "\\pi" if p == 1 else f"{p}\\pi"
    return s + (top if q == 1 else f"\\dfrac{{{top}}}{{{q}}}")


@gen("p2-root-select", "2.14.5", count=220, **T)
def _(r):
    q = r.choice([2, 3, 4, 6])
    p = r.randint(-2 * q, 4 * q)
    lo = r.randint(-2, 3)
    hi = lo + r.choice([1, 2])
    x = p / q
    g = math.gcd(abs(p), q) or 1
    ok = lo / 2 <= x <= hi / 2
    seg = f"\\left[{_pi((lo, 2))};\\ {_pi((hi, 2))}\\right]"
    return (f"Принадлежит ли число {tex(_pi((p // g, q // g)))} отрезку {tex(seg)}?", ["да", "нет"] if ok else ["нет", "да"],
            f"Сравниваем коэффициенты при π: {num(round(x, 3))} и концы {num(lo / 2)}, {num(hi / 2)}.")


@gen("p2-domain", "2.17.3", count=220, **T)
def _(r):
    c = r.randint(-9, 9)
    kind = r.randint(0, 5)
    xc = f"x {signed(-c)}" if c else "x"
    cx = f"{c} - x" if c else "-x"
    if kind == 0:
        expr, right, pool = f"\\log_{{{r.choice([2, 3, 5, 7])}}}({xc})", f"x > {num(c)}", [f"x ≥ {num(c)}", f"x < {num(c)}", f"x > {num(-c)}", f"x ≠ {num(c)}"]
    elif kind == 1:
        expr, right, pool = f"\\log_{{{r.choice([2, 3, 5])}}}({cx})", f"x < {num(c)}", [f"x > {num(c)}", f"x ≤ {num(c)}", f"x < {num(-c)}", f"x ≠ {num(c)}"]
    elif kind == 2:
        expr, right, pool = f"\\sqrt{{{xc}}}", f"x ≥ {num(c)}", [f"x > {num(c)}", f"x ≤ {num(c)}", f"x ≥ {num(-c)}", "любое x"]
    elif kind == 3:
        expr, right, pool = f"\\sqrt{{{cx}}}", f"x ≤ {num(c)}", [f"x ≥ {num(c)}", f"x < {num(c)}", f"x ≤ {num(-c)}", "любое x"]
    elif kind == 4:
        expr, right, pool = f"\\dfrac{{1}}{{{xc}}}", f"x ≠ {num(c)}", [f"x > {num(c)}", f"x ≠ {num(-c)}", f"x ≥ {num(c)}", "любое x"]
    else:
        n = r.choice([2, 3, 5, 7, 10])
        expr, right, pool = f"\\log_x {n}", "x > 0, x ≠ 1", ["x > 0", "x ≠ 0", "x > 1", "любое x"]
        if c % 3:
            return None, [], ""
    return (f"Область допустимых значений выражения {tex(expr)}:", pick(right, pool, r),
            "Под логарифмом — положительное число, под корнем — неотрицательное, в знаменателе — не ноль.")


@gen("p2-ineq-sign", "2.15.2", count=60, **T)
def _(r):
    base = r.choice(["2", "3", "5", "10", "e", "0{,}5", "\\tfrac13", "0{,}2", "\\tfrac23", "7", "\\tfrac{1}{4}", "1{,}5"])
    big = base in ("2", "3", "5", "10", "e", "7", "1{,}5")
    sign = r.choice([">", "<", "\\ge", "\\le"])
    flip = {">": "<", "<": ">", "\\ge": "\\le", "\\le": "\\ge"}
    form = r.choice(["log", "exp"])
    lhs = f"\\log_{{{base}}} f(x) {sign} \\log_{{{base}}} g(x)" if form == "log" else f"{base}^{{f(x)}} {sign} {base}^{{g(x)}}"
    keep = tex(f"f(x) {sign} g(x)")
    rev = tex(f"f(x) {flip[sign]} g(x)")
    return (f"Неравенство {tex(lhs)} равносильно (с учётом ОДЗ) неравенству:", [keep, rev] if big else [rev, keep],
            "Основание больше 1 — знак сохраняется, меньше 1 — меняется." )


@gen("p2-credit-step", "5.11.1", count=120)
def _(r):
    s = r.choice([100, 200, 300, 400, 500, 600, 800, 1000, 1200, 1500])
    p = r.choice([10, 20, 25, 50])
    right = s * (100 + p) // 100
    return (f"Долг {s} тыс. р. Банк начислил {p}% годовых. Каким стал долг (тыс. р.)?",
            pick(str(right), [str(s + p), str(s * p // 100), str(s * (100 - p) // 100), str(right + s * p // 100)], r),
            f"Долг умножается на {num((100 + p) / 100)}: {s} · {num((100 + p) / 100)} = {right}.")


flashcards("p2-credit-terms", "5.12.1", [
    ("При дифференцированном платеже долг каждый год уменьшается:", "на одну и ту же сумму", ["в одно и то же число раз", "на один и тот же процент", "не меняется"], "Тело долга гасится равными частями."),
    ("При аннуитетном платеже одинаковыми остаются:", "платежи", ["остатки долга", "начисленные проценты", "части тела долга"], "Аннуитет — равные выплаты."),
    ("Ставка r% годовых: долг после начисления процентов умножается на:", tex("1 + \\dfrac{r}{100}"), [tex("\\dfrac{r}{100}"), tex("1 - \\dfrac{r}{100}"), tex("r")], "k = 1 + r/100."),
    ("Переплата по кредиту — это:", "сумма всех выплат минус сумма кредита", ["сумма всех выплат", "первый платёж", "проценты за первый год"], "Сколько отдали сверх взятого."),
    ("При дифференцированных платежах проценты за год начисляются:", "на остаток долга", ["на исходную сумму кредита", "на платёж", "не начисляются"], "Каждый год — на текущий долг."),
    ("Сумма геометрической прогрессии " + tex("1 + k + k^2 + \\dots + k^{n-1}") + ":", tex("\\dfrac{k^n - 1}{k - 1}"), [tex("\\dfrac{k^n}{k - 1}"), tex("nk"), tex("\\dfrac{k - 1}{k^n - 1}")], "Формула суммы n членов."),
])


@gen("p2-param-circle", "3.11.2", count=180, **T)
def _(r):
    a, b = r.randint(-6, 6), r.randint(-6, 6)
    rad = r.randint(1, 6)
    xa = f"x {signed(-a)}" if a else "x"
    yb = f"y {signed(-b)}" if b else "y"
    right = f"центр ({num(a)}; {num(b)}), радиус {rad}"
    pool = [f"центр ({num(-a)}; {num(-b)}), радиус {rad}", f"центр ({num(a)}; {num(b)}), радиус {rad * rad}",
            f"центр ({num(b)}; {num(a)}), радиус {rad}", f"центр ({num(-a)}; {num(-b)}), радиус {rad * rad}"]
    lhs = f"({xa})^2 + ({yb})^2" if a and b else (f"x^2 + ({yb})^2" if not a and b else (f"({xa})^2 + y^2" if a else "x^2 + y^2"))
    return (f"Что задаёт уравнение {tex(f'{lhs} = {rad * rad}')}?", pick(right, pool, r), "(x − a)² + (y − b)² = R² — окружность с центром (a; b) и радиусом R.")


@gen("p2-param-corner", "3.11.2", count=160, **T)
def _(r):
    a, b = r.randint(-6, 6), r.randint(-6, 6)
    xa = f"x {signed(-a)}" if a else "x"
    expr = f"y = |{xa}|" + (f" {signed(b)}" if b else "")
    right = f"({num(a)}; {num(b)})"
    pool = [f"({num(-a)}; {num(b)})", f"({num(a)}; {num(-b)})", f"({num(-a)}; {num(-b)})", f"({num(b)}; {num(a)})"]
    return (f"Где вершина «уголка» — графика {tex(expr)}?", pick(right, pool, r), "y = |x − a| + b — уголок с вершиной (a; b).")


@gen("p2-param-pencil", "3.11.2", count=120, **T)
def _(r):
    x0, y0 = r.randint(-6, 6), r.randint(-6, 6)
    xa = f"x {signed(-x0)}" if x0 else "x"
    expr = f"y = a({xa})" + (f" {signed(y0)}" if y0 else "")
    right = f"({num(x0)}; {num(y0)})"
    pool = [f"({num(-x0)}; {num(y0)})", f"({num(x0)}; {num(-y0)})", f"({num(y0)}; {num(x0)})", f"({num(-x0)}; {num(-y0)})"]
    return (f"Через какую точку проходят все прямые {tex(expr)} при любом a?", pick(right, pool, r),
            f"При x = {num(x0)} слагаемое с a обнуляется, остаётся y = {num(y0)}.")
