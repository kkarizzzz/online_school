"""Вопросы по чертежу для Базы ЕГЭ и Профиля: векторы на клетках, касательная, графики функций,
многогранники и тела вращения, сечения куба, углы в кубе, замечательные точки, области на плоскости.

Как и в review_gen_draw.py, без рисунка вопрос не решить. Ответы считает код: сечение — честным
пересечением плоскости с рёбрами куба, угол между прямыми — через направляющие векторы.
"""
import math
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.bankgen.figures import (  # noqa: E402
    Figure, axes, bisector_foot, box, foot, mid, polar, proj, sample_curve, tri_from_angles,
)

from review_gen import dec, gen, num, options  # noqa: E402
from review_gen_draw import HARD, TRIPLES, deg, graph, outside, pick, zigzag  # noqa: E402
from review_gen_figs import CUBE, DIAGS, EDGES, HIDDEN_FACES, _cross, _dot, _sub, _vname  # noqa: E402


def pt(x, y) -> str:
    return f"({num(x)}; {num(y)})"


def finite(x: F) -> bool:
    """Конечная десятичная дробь: в знаменателе только двойки и пятёрки"""
    d = x.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1


def note(f: Figure, at, s: str, size: int = 15):
    """Число на чертеже с запасом места: подпись у края не обрезается"""
    f.text(at, s, size)
    f.extra_bounds += [(at[0] - 0.12, at[1] - 0.1), (at[0] + 0.12, at[1] + 0.1)]


def shifted(var: str, c: int) -> str:
    """x − c в TeX: «x», «x - 2», «x + 3»"""
    return var if c == 0 else f"{var} - {c}" if c > 0 else f"{var} + {-c}"


# ====================================== База ЕГЭ: векторы, графики, касательная ======================================

@gen("draw-vector-grid", "4.7.3", count=200)
def _(r):
    if r.random() < 0.6:
        dx, dy = r.choice([(x, y) for x in range(-4, 5) for y in range(-4, 5) if (x, y) != (0, 0)])
        q = "coords"
    else:
        dx, dy = r.choice([(3, 4), (4, 3), (6, 8), (8, 6)] + [(0, k) for k in range(2, 8)] + [(k, 0) for k in range(2, 9)])
        dx, dy = dx * r.choice([1, -1]), dy * r.choice([1, -1])
        q = "length"
    W, H = 10, 9
    x0 = r.randint(max(0, -dx), min(W, W - dx))
    y0 = r.randint(max(0, -dy), min(H, H - dy))
    f = Figure(width=290, height=270, pad=12)
    f.grid(0, 0, W, H)
    f.arrow((x0, y0), (x0 + dx, y0 + dy), "a")
    if q == "coords":
        return ("Сторона клетки равна 1. Найдите координаты вектора $\\vec a$.",
                pick(pt(dx, dy), [pt(dy, dx), pt(-dx, -dy), pt(dx, -dy), pt(-dx, dy), pt(dx + 1, dy)], r),
                "Из конца вычитаем начало: сколько клеток вправо (x) и вверх (y).", f.svg())
    length = int(math.hypot(dx, dy))
    return ("Сторона клетки равна 1. Найдите длину вектора $\\vec a$.",
            options(length, [abs(dx) + abs(dy), dx * dx + dy * dy, length + 1, length - 1], r),
            f"$|\\vec a| = \\sqrt{{{dx * dx} + {dy * dy}}} = {length}$.", f.svg())


@gen("draw-tangent-slope", "3.7.1", count=200, **HARD)
def _(r):
    q = r.choice([1, 2, 4])
    p = r.choice([v for v in range(-4, 5) if v])
    x0, y0 = r.randint(-2, 2), r.randint(-2, 2)
    s = 1 if x0 + q <= 5 and -5 <= y0 + p <= 5 else -1
    x1, y1 = x0 + s * q, y0 + s * p
    if not (-5 <= y1 <= 5 and -5 <= x1 <= 5):
        return None, [], ""
    k = F(p, q)
    c = r.choice([0.25, 0.35, 0.5]) * r.choice([1, -1])
    f = Figure(width=290, height=270, pad=16)
    axes(f, -6, 6, -5, 5)
    f.curve(sample_curve(lambda x: y0 + float(k) * (x - x0) + c * (x - x0) ** 2, -6, 6, 300), ylim=(-5, 5))
    f.curve(sample_curve(lambda x: y0 + float(k) * (x - x0), -6, 6, 20), width=1.5, ylim=(-5, 5))
    for x, y in ((x0, y0), (x1, y1)):
        f.items.append(("dot", (x, y)))
    f.segment((x0, 0), (x0, y0), dashed=True, width=1.1)
    f.text((x0 + 0.3, -0.5 if y0 > 0 else 0.5), "x₀", 15, italic=True)
    return ("На рисунке график функции y = f(x) и касательная к нему в точке с абсциссой x₀. Найдите f′(x₀).",
            options(k, [w for w in (-k, F(q, p), F(p), k + 1, k - 1, k * 2) if finite(w)], r, fmt=dec, allow_negative=True),
            f"f′(x₀) — угловой коэффициент касательной: по отмеченным точкам Δy : Δx = {num(s * p)} : {num(s * q)} = {dec(k)}.",
            f.svg())


@gen("draw-extremum-count", "3.7.4", count=220, **HARD)
def _(r):
    knots = zigzag(r)
    if not knots or len(knots) < 4:
        return None, [], ""
    pairs = list(zip(knots, knots[1:]))
    if r.random() < 0.5:
        f = graph(knots)
        peaks = sum(knots[i][1] > knots[i - 1][1] and knots[i][1] > knots[i + 1][1] for i in range(1, len(knots) - 1))
        dips = len(knots) - 2 - peaks
        want = r.choice(["максимума", "минимума"])
        right = peaks if want == "максимума" else dips
        return (f"На рисунке график функции y = f(x). Сколько точек {want} у функции?",
                options(right, [len(knots) - 2, peaks + dips + 1, dips if right == peaks else peaks, right + 1], r),
                "Точка максимума — где возрастание сменяется убыванием, минимума — наоборот. Концы отрезка не считаются.",
                f.svg())
    f = graph(knots)
    f.text((3.4, 5.6), "y = f′(x)", 15, italic=True)
    down = sum(a[1] > 0 > b[1] for a, b in pairs)
    up = sum(a[1] < 0 < b[1] for a, b in pairs)
    want = r.choice(["максимума", "минимума", "экстремума"])
    right = {"максимума": down, "минимума": up, "экстремума": up + down}[want]
    extrema = len(knots) - 2
    return (f"На рисунке график производной y = f′(x). Сколько точек {want} у функции f(x)?",
            options(right, [extrema, up if right != up else down, right + 1, up + down + 1], r),
            "Смотрим, где производная меняет знак: с «+» на «−» — максимум, с «−» на «+» — минимум. Вершины графика f′ ни при чём.",
            f.svg())


@gen("draw-trig-graph", "3.6.3", count=40, kind="theory")
def _(r):
    fn = r.choice(["sin", "cos"])
    A, B, D = r.choice([1, 2, 3]), r.choice([F(1), F(2), F(1, 2)]), r.choice([-1, 0, 1])
    if A + abs(D) > 3:
        D = 0

    def name(fn, A, B, D):
        arg = "x" if B == 1 else "2x" if B == 2 else "\\dfrac{x}{2}"
        s = ("" if A == 1 else str(A)) + f"\\{fn} {arg}" + ("" if D == 0 else f" {'+' if D > 0 else '-'} {abs(D)}")
        return f"$y = {s}$"

    func = (lambda x: A * math.sin(float(B) * x) + D) if fn == "sin" else (lambda x: A * math.cos(float(B) * x) + D)
    f = Figure(width=320, height=230, pad=16)
    axes(f, -6, 6, -4, 4, ticks=False)
    unit = math.pi / 2   # клетка по x — π/2
    f.curve(sample_curve(lambda X: func(X * unit), -6, 6, 400), ylim=(-4, 4))
    f.text((2, -0.5), "π", 14)
    f.text((-2, -0.5), "−π", 14)
    f.text((-0.35, -0.45), "0", 14)
    f.text((-0.35, 1), "1", 14)
    other = "cos" if fn == "sin" else "sin"
    right = name(fn, A, B, D)
    wrong = [name(other, A, B, D), name(fn, A % 3 + 1, B, D), name(fn, A, F(2) if B != 2 else F(1), D),
             name(fn, A, B, -D) if D else name(fn, A, B, 1)]
    period = "π" if B == 2 else f"{num(F(2) / B)}π"
    why = (f"{'В нуле синус равен нулю' if fn == 'sin' else 'В нуле косинус максимален'}; "
           f"размах колебаний — {A} вверх и вниз от прямой y = {D}, период — {period}.")
    return "Какая функция изображена на рисунке? (Одна клетка по оси x — $\\dfrac{\\pi}{2}$.)", pick(right, wrong, r), why, f.svg()


BASES = {F(2): "2", F(3): "3", F(1, 2): "\\tfrac12", F(1, 3): "\\tfrac13"}


@gen("draw-exp-log-graph", "3.6.2", count=40, kind="theory")
def _(r):
    a = r.choice(list(BASES))
    kind = r.choice(["exp", "log"])
    d = r.randint(-2, 2)

    def name(kind, a, d):
        b = BASES[a]
        body = f"\\left({b}\\right)^x" if kind == "exp" and a < 1 else f"{b}^x" if kind == "exp" else f"\\log_{{{b}}} x"
        return f"$y = {body}" + ("" if d == 0 else f" {'+' if d > 0 else '-'} {abs(d)}") + "$"

    fa = float(a)
    f = Figure(width=270, height=270, pad=16)
    axes(f, -5, 5, -5, 5)
    if kind == "exp":
        f.curve(sample_curve(lambda x: fa ** x + d, -5, 5, 300), ylim=(-5, 5))
        mark = (1, fa + d) if a > 1 else (-1, 1 / fa + d)
    else:
        f.curve(sample_curve(lambda x: math.log(x, fa) + d, 0.02, 5, 400), ylim=(-5, 5))
        mark = (float(a), 1 + d) if a > 1 else (float(1 / a), -1 + d)   # log_a a = 1, log_a (1/a) = −1
    f.items.append(("dot", mark))
    mark_why = f"проходит через {pt(round(mark[0], 6), round(mark[1], 6))}"
    right = name(kind, a, d)
    swap = {F(2): F(3), F(3): F(2), F(1, 2): F(1, 3), F(1, 3): F(1, 2)}[a]
    wrong = [name(kind, swap, d), name(kind, 1 / a, d), name("log" if kind == "exp" else "exp", a, d),
             name(kind, a, -d) if d else name(kind, a, 1)]
    why = (f"{'Показательная' if kind == 'exp' else 'Логарифмическая'} функция "
           f"{'возрастает' if a > 1 else 'убывает'} — основание {'больше' if a > 1 else 'меньше'} 1; график {mark_why}.")
    return "Какая функция изображена на рисунке?", pick(right, wrong, r), why, f.svg()


def right_triangle_axes(r):
    """Прямоугольный треугольник с катетами по осям; tr поворачивает и отражает чертёж целиком"""
    a, b, c = r.choice(TRIPLES)
    s = 2.2 / max(a, b)
    rot, mirror = math.radians(r.uniform(-25, 25)), r.choice([1, -1])

    def tr(p):
        x, y = p[0] * mirror, p[1]
        return (x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot))

    C, A, B = tr((0, 0)), tr((b * s, 0)), tr((0, a * s))
    f = Figure(width=260, height=240, pad=18)
    for n, p in zip("ABC", (A, B, C)):
        f.point(n, p)
    f.polygon("A", "B", "C")
    f.right_angle("C", "A", "B")
    return f, (A, B, C), (a, b, c), s, tr


@gen("draw-circumcircle-right", "4.6.4", count=60, **HARD)
def _(r):
    f, (A, B, C), (a, b, c), s, tr = right_triangle_axes(r)
    O = mid(A, B)
    f.circle(O, c * s / 2)
    center = tr((b * s / 3, a * s / 3))
    outside(f, B, C, str(a), center, 0.18)
    outside(f, A, C, str(b), center, 0.18)
    for n in "ABC":
        f.label(n)
    right = F(c, 2)
    return ("Окружность описана около прямоугольного треугольника ABC. Найдите её радиус.",
            options(right, [F(c), F(a + b, 2), F(a + b - c, 2), F(max(a, b), 2)], r, fmt=dec),
            f"Центр описанной окружности — середина гипотенузы: AB = √({a}² + {b}²) = {c}, R = {c} : 2 = {dec(right)}.", f.svg())


@gen("draw-incircle-right", "4.6.3", count=60, **HARD)
def _(r):
    f, (A, B, C), (a, b, c), s, tr = right_triangle_axes(r)
    rad = (a + b - c) // 2
    f.circle(tr((rad * s, rad * s)), rad * s)
    center = tr((b * s / 3, a * s / 3))
    outside(f, B, C, str(a), center, 0.18)
    outside(f, A, C, str(b), center, 0.18)
    outside(f, A, B, str(c), center, 0.18)
    for n in "ABC":
        f.label(n)
    return ("Окружность вписана в прямоугольный треугольник ABC. Найдите её радиус.",
            options(rad, [F(c, 2), a + b - c, 2 * rad, rad + 1], r, fmt=dec),
            f"В прямоугольном треугольнике r = (a + b − c) : 2 = ({a} + {b} − {c}) : 2 = {rad}.", f.svg())


@gen("draw-unit-circle-value", "1.11.4", count=24)
def _(r):
    t = r.choice([30, 45, 60, 120, 135, 150, 210, 225, 240, 300, 315, 330])
    fn = r.choice(["sin", "cos"])
    rad = {30: (1, 6), 45: (1, 4), 60: (1, 3), 120: (2, 3), 135: (3, 4), 150: (5, 6), 210: (7, 6), 225: (5, 4),
           240: (4, 3), 300: (5, 3), 315: (7, 4), 330: (11, 6)}[t]
    angle = f"\\dfrac{{{'' if rad[0] == 1 else rad[0]}\\pi}}{{{rad[1]}}}"
    f = Figure(width=240, height=240, pad=16)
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
    f.segment("O", "P", width=1.1)
    f.segment(P, (P[0], 0), dashed=True, width=1)
    f.segment(P, (0, P[1]), dashed=True, width=1)
    value = math.sin(math.radians(t)) if fn == "sin" else math.cos(math.radians(t))
    tex_of = {0.5: "\\dfrac{1}{2}", round(math.sqrt(2) / 2, 6): "\\dfrac{\\sqrt{2}}{2}", round(math.sqrt(3) / 2, 6): "\\dfrac{\\sqrt{3}}{2}"}

    def show(v):
        return f"${'-' if v < 0 else ''}{tex_of[round(abs(v), 6)]}$"

    pool = [show(s * v) for v in tex_of for s in (1, -1)]
    return (f"Точка P единичной окружности соответствует углу $\\alpha = {angle}$. Чему равен $\\{fn}\\alpha$?",
            pick(show(value), pool, r),
            f"$\\{fn}\\alpha$ — {'ордината' if fn == 'sin' else 'абсцисса'} точки P: по модулю как у угла из первой четверти, "
            f"знак — по четверти.", f.svg())


# ====================================== База ЕГЭ: стереометрия ======================================

DIAG_BOXES = [(1, 2, 2, 3), (2, 3, 6, 7), (1, 4, 8, 9), (2, 6, 9, 11), (4, 4, 7, 9), (6, 6, 7, 11), (3, 4, 12, 13), (2, 10, 11, 15)]


@gen("draw-box", "4.9.1", count=150, **HARD)
def _(r):
    if r.random() < 0.5:
        a, b, c, diag = r.choice(DIAG_BOXES)
        a, b, c = r.sample([a, b, c], 3)
    else:
        a, b, c, diag = r.randint(2, 9), r.randint(2, 9), r.randint(2, 9), None
    m = max(a, b, c)
    da, db, dc = (0.7 + 1.3 * v / m for v in (a, b, c))
    f = Figure(width=280, height=240, pad=18)
    box(f, da, db * 1.6, dc)
    A, B, A1 = f.points["A"], f.points["B"], f.points["A1"]
    C = f.points["C"]
    note(f, (mid(A, B)[0], A[1] - 0.2), str(a))
    note(f, (mid(B, C)[0] + 0.22, mid(B, C)[1] - 0.06), str(b))
    note(f, (A[0] - 0.2, mid(A, A1)[1]), str(c))
    if diag:
        f.segment("A", "C1", dashed=True, width=2.6)
        return ("Найдите диагональ $AC_1$ прямоугольного параллелепипеда по рисунку.",
                options(diag, [a + b + c, diag * diag, diag + 1, diag - 1], r),
                f"$AC_1 = \\sqrt{{{a}^2 + {b}^2 + {c}^2}} = \\sqrt{{{diag * diag}}} = {diag}$.", f.svg())
    right = a * b * c
    return ("Найдите объём прямоугольного параллелепипеда по рисунку.",
            options(right, [a + b + c, 2 * (a * b + b * c + a * c), a * b * c // 2 if right % 2 == 0 else None, a * b + c], r),
            f"V = {a} · {b} · {c} = {right}.", f.svg())


@gen("draw-solid-volume", "4.9.3", count=120, **HARD)
def _(r):
    kind = r.choice(["cyl", "cone", "side"])
    R = r.randint(1, 6)
    H = r.randint(1, 9) * (3 if kind == "cone" else 1)
    if kind == "cone" and H > 12:
        H = r.choice([3, 6, 9, 12])
    dr, dh = 1.0, 0.6 + 1.6 * H / max(H, 2 * R)
    f = Figure(width=220, height=240, pad=16)
    f.ellipse((0, 0), dr, 0.3 * dr)
    if kind == "cone":
        f.segment((-dr, 0), (0, dh))
        f.segment((dr, 0), (0, dh))
        f.segment((0, 0), (0, dh), dashed=True, width=1.2)
        f.extra_bounds.append((0, dh))
    else:
        f.ellipse((0, dh), dr, 0.3 * dr, back="solid")
        f.segment((-dr, 0), (-dr, dh))
        f.segment((dr, 0), (dr, dh))
        f.segment((0, 0), (0, dh), dashed=True, width=1.2)
    f.segment((0, 0), (dr, 0), width=1.4)
    f.items.append(("dot", (0, 0)))
    f.text((dr / 2, 0.12), str(R), 15)
    f.text((0.14 if kind == "cone" else -dr - 0.16, dh / 2), str(H), 15)
    if kind == "cyl":
        right = R * R * H
        q, why = "объём цилиндра", f"V = πr²h = π · {R}² · {H} = {right}π."
        wrong = [2 * R * H, R * H, 2 * R * R * H, R * R * H // 3 if right % 3 == 0 else None]
    elif kind == "cone":
        right = R * R * H // 3
        q, why = "объём конуса", f"V = ⅓πr²h = ⅓ · π · {R}² · {H} = {right}π."
        wrong = [R * R * H, R * H, 2 * R * H // 3 if (2 * R * H) % 3 == 0 else None, right * 2]
    else:
        right = 2 * R * H
        q, why = "площадь боковой поверхности цилиндра", f"S = 2πrh = 2π · {R} · {H} = {right}π."
        wrong = [R * R * H, R * H, 2 * R * (R + H), 4 * R * H]
    return (f"По рисунку найдите {q}. В ответе укажите число, делённое на π.", options(right, wrong, r), why, f.svg())


# ====================================== Профиль ======================================

SHAPES = {3: "треугольник", 4: "четырёхугольник", 5: "пятиугольник", 6: "шестиугольник"}
MIDS = "MNK"


def _section(points):
    """Многоугольник сечения куба плоскостью через три точки: вершины — пересечения плоскости с рёбрами"""
    p, q, s = points
    n = _cross(_sub(q, p), _sub(s, p))
    if n == (0, 0, 0):
        return None
    out = set()
    for u, v in EDGES:
        U, V = CUBE[u], CUBE[v]
        du, dv = _dot(n, _sub(U, p)), _dot(n, _sub(V, p))
        if du == 0:
            out.add(U)
        if dv == 0:
            out.add(V)
        if du * dv < 0:
            t = F(du, du - dv)
            out.add(tuple(F(a) + t * (b - a) for a, b in zip(U, V)))
    return {tuple(F(c) for c in x) for x in out}


@gen("draw-cube-section", "4.11.1", count=200, kind="theory", **HARD)
def _(r):
    mids = {(u, v): tuple(F(a + b, 2) for a, b in zip(CUBE[u], CUBE[v])) for u, v in EDGES}
    n_mid = r.choice([2, 3, 3])
    chosen_mids = r.sample(EDGES, n_mid)
    chosen_vertices = r.sample(sorted(CUBE), 3 - n_mid)
    pts = [mids[m] for m in chosen_mids] + [tuple(F(c) for c in CUBE[v]) for v in chosen_vertices]
    if any(all(p[i] == pts[0][i] and p[i] in (0, 1) for p in pts) for i in range(3)):
        return None, [], ""   # все точки на одной грани — сечение и есть грань
    sec = _section(pts)
    if not sec or len(sec) < 3:
        return None, [], ""
    f = Figure(width=270, height=240)
    box(f, 1, 1, 1)
    names = []
    for i, m in enumerate(chosen_mids):
        name = MIDS[i]
        f.point(name, proj(*map(float, mids[m])))
        f.dot(name)
        f.label(name)
        names.append(name)
    for v in chosen_vertices:
        f.dot(v)
        names.append(_vname(v))
    edges = ", ".join(_vname(u) + _vname(v) for u, v in chosen_mids)
    mid_names = ", ".join(MIDS[:n_mid])
    k = len(sec)
    return (f"{mid_names} — середины рёбер {edges} куба. Какой многоугольник получится в сечении куба плоскостью {''.join(names)}?",
            pick(SHAPES[k], list(SHAPES.values()), r),
            f"Плоскость пересекает {k} граней куба — у сечения {k} сторон.", f.svg())


@gen("draw-cube-angle", "4.12.1", count=200, **HARD)
def _(r):
    l1, l2 = r.sample(EDGES + DIAGS, 2)
    d1, d2 = _sub(CUBE[l1[1]], CUBE[l1[0]]), _sub(CUBE[l2[1]], CUBE[l2[0]])
    if _cross(d1, d2) == (0, 0, 0):
        return None, [], ""
    cos = abs(_dot(d1, d2)) / math.sqrt(_dot(d1, d1) * _dot(d2, d2))
    angle = round(math.degrees(math.acos(cos)))
    f = Figure(width=270, height=240)
    box(f, 1, 1, 1)
    for u, v in (l1, l2):
        if (u, v) in EDGES or (v, u) in EDGES:
            hidden = (u, v) in (("C", "D"), ("D", "A"), ("D", "D1"))
        else:
            hidden = any(face(CUBE[u]) and face(CUBE[v]) for face in HIDDEN_FACES)
        f.segment(u, v, dashed=hidden, width=3.4)
    name = lambda l: _vname(l[0]) + _vname(l[1])  # noqa: E731
    why = {90: "Направляющие векторы перпендикулярны: их скалярное произведение равно нулю.",
           60: "Сдвиньте одну прямую параллельно: получится равносторонний треугольник из диагоналей граней.",
           45: "Сдвиньте одну прямую параллельно в ту же грань: диагональ грани образует с её стороной 45°."}[angle]
    return (f"Найдите угол между прямыми {name(l1)} и {name(l2)} в кубе.",
            pick(deg(angle), [deg(v) for v in (30, 45, 60, 90)], r), why, f.svg())


def _meet(p1, d1, p2, d2):
    """Пересечение прямых p1 + t·d1 и p2 + s·d2"""
    det = d1[0] * (-d2[1]) - d1[1] * (-d2[0])
    t = ((p2[0] - p1[0]) * (-d2[1]) - (p2[1] - p1[1]) * (-d2[0])) / det
    return (p1[0] + t * d1[0], p1[1] + t * d1[1])


CENTERS = {"heights": "ортоцентр", "medians": "точка пересечения медиан (центроид)",
           "bisectors": "центр вписанной окружности", "perp": "центр описанной окружности"}


@gen("draw-triangle-centers", "4.10.2", count=160, kind="theory", **HARD)
def _(r):
    a, b = r.randint(50, 75), r.randint(50, 75)
    if 180 - a - b < 45 or 180 - a - b > 78:
        return None, [], ""
    A, B, C = tri_from_angles(a, b)
    f = Figure(width=290, height=230, pad=18)
    for n, p in zip("ABC", (A, B, C)):
        f.point(n, p)
    f.polygon("A", "B", "C")
    kind = r.choice(list(CENTERS))
    verts = {"A": A, "B": B, "C": C}
    opp = {"A": ("B", "C"), "B": ("C", "A"), "C": ("A", "B")}
    feet = {}
    for i, v in enumerate("ABC"):
        u, w = opp[v]
        if kind == "heights":
            feet[v] = foot(verts[v], verts[u], verts[w])
        elif kind == "medians":
            feet[v] = mid(verts[u], verts[w])
        elif kind == "bisectors":
            feet[v] = bisector_foot(verts[v], verts[u], verts[w])
        else:
            feet[v] = mid(verts[u], verts[w])
    if kind == "perp":
        mu, mv = feet["A"], feet["B"]
        nu = (-(C[1] - B[1]), C[0] - B[0])
        nv = (-(A[1] - C[1]), A[0] - C[0])
        O = _meet(mu, nu, mv, nv)
    else:
        O = _meet(A, _sub(feet["A"], A), B, _sub(feet["B"], B))
    f.point("O", O)
    marks = [1, 2, 3]
    for i, v in enumerate("ABC"):
        u, w = opp[v]
        fn = f"h{v}"
        f.point(fn, feet[v])
        if kind == "perp":
            f.segment(fn, "O", width=1.3)
            f.right_angle(fn, w, "O")
            f.tick(u, fn, marks[i])
            f.tick(fn, w, marks[i])
        else:
            f.segment(v, fn, width=1.3)
            if kind == "heights":
                f.right_angle(fn, w, v)
            elif kind == "medians":
                f.tick(u, fn, marks[i])
                f.tick(fn, w, marks[i])
            else:
                f.angle_arc(v, u, fn, count=marks[i])
                f.angle_arc(v, fn, w, count=marks[i])
    f.dot("O")
    f.label("O")
    for n in "ABC":
        f.label(n)
    why = {"heights": "Отрезки перпендикулярны сторонам и выходят из вершин — это высоты.",
           "medians": "Отрезки делят стороны пополам и выходят из вершин — это медианы.",
           "bisectors": "Отрезки делят углы пополам — это биссектрисы.",
           "perp": "Перпендикуляры к сторонам через их середины — серединные перпендикуляры."}[kind]
    return ("Отрезки на рисунке пересекаются в точке O. Что это за точка треугольника?",
            pick(CENTERS[kind], list(CENTERS.values()), r), why, f.svg())


@gen("draw-two-circles", "4.10.4", count=160, kind="theory", **HARD)
def _(r):
    R1 = r.randint(2, 6)
    R2 = r.randint(1, R1)
    case = r.choice([4, 3, 2, 1, 0] if R1 > R2 else [4, 3, 2])
    d = {4: R1 + R2 + r.randint(1, 3), 3: R1 + R2, 2: r.randint(R1 - R2 + 1, R1 + R2 - 1) if R1 + R2 - 1 >= R1 - R2 + 1 else None,
         1: R1 - R2, 0: r.randint(0, R1 - R2 - 1) if R1 - R2 >= 1 else None}[case]
    if d is None or d == 0 and case != 0:
        return None, [], ""
    f = Figure(width=300, height=200, pad=16)
    f.point("O1", (0, 0))
    f.point("O2", (d, 0))
    f.circle("O1", R1)
    f.circle("O2", R2)
    for n in ("O1", "O2"):
        f.dot(n)
    f.label("O1", text="O<tspan baseline-shift='sub' font-size='12'>1</tspan>")
    if d:
        f.label("O2", text="O<tspan baseline-shift='sub' font-size='12'>2</tspan>")
        f.segment("O1", "O2", dashed=True, width=1.1)
    why = {4: "Окружности лежат одна вне другой (d > R₁ + R₂): две внешние и две внутренние касательные.",
           3: "Окружности касаются внешним образом (d = R₁ + R₂): две внешние и одна в точке касания.",
           2: "Окружности пересекаются (|R₁ − R₂| < d < R₁ + R₂): только две внешние касательные.",
           1: "Окружности касаются внутренним образом (d = R₁ − R₂): одна касательная в точке касания.",
           0: "Одна окружность внутри другой (d < R₁ − R₂): общих касательных нет."}[case]
    return (f"Радиусы окружностей {R1} и {R2}, расстояние между центрами {d}. Сколько у окружностей общих касательных?",
            pick(str(case), [str(v) for v in range(5)], r), why, f.svg())


@gen("draw-region", "3.11.3", count=150, kind="theory", **HARD)
def _(r):
    h, k, a = r.randint(-2, 2), r.randint(-2, 2), r.randint(1, 3)
    shape = r.choice(["rhomb", "square", "circle"])
    f = Figure(width=270, height=270, pad=16)
    axes(f, -5, 5, -5, 5)
    if shape == "rhomb":
        pts = [(h + a, k), (h, k + a), (h - a, k), (h, k - a)]
    elif shape == "square":
        pts = [(h + a, k + a), (h - a, k + a), (h - a, k - a), (h + a, k - a)]
    else:
        pts = [polar((h, k), a, 360 * i / 72) for i in range(72)]
    f.items.append(("fill", pts))
    f.curve(pts + pts[:1], width=2)

    def name(shape, h, k, a):
        x, y = shifted("x", h), shifted("y", k)
        if shape == "rhomb":
            return f"$|{x}| + |{y}| \\le {a}$"
        if shape == "square":
            return f"$|{x}| \\le {a}$ и $|{y}| \\le {a}$"
        sq = lambda v: v if v in "xy" else f"({v})"  # noqa: E731
        return f"${sq(x)}^2 + {sq(y)}^2 \\le {a * a}$"

    right = name(shape, h, k, a)
    others = [name(s, h, k, a) for s in ("rhomb", "square", "circle") if s != shape]
    wrong = others + [name(shape, -h, -k, a) if (h, k) != (0, 0) else name(shape, h, k, a + 1)]
    why = {"rhomb": "|x − h| + |y − k| ≤ a — квадрат-«ромб» с вершинами на прямых x = h и y = k.",
           "square": "Оба модуля не больше a — квадрат со сторонами, параллельными осям.",
           "circle": "(x − h)² + (y − k)² ≤ a² — круг радиуса a."}[shape]
    return ("Какое условие задаёт закрашенную фигуру?", pick(right, wrong, r),
            why + f" Центр — {pt(h, k)}.", f.svg())


@gen("draw-param-count", "3.12.3", count=150, **HARD)
def _(r):
    knots = zigzag(r)
    if not knots:
        return None, [], ""
    ys = [y for _, y in knots]
    inner = [v for v in range(min(ys) + 1, max(ys)) if v not in ys]
    a0 = r.choice(inner if inner and r.random() < 0.85 else [v for v in range(-5, 6) if v not in ys])
    right = sum(min(p[1], q[1]) < a0 < max(p[1], q[1]) for p, q in zip(knots, knots[1:]))
    f = graph(knots, y_name="a")
    return (f"На рисунке график a = f(x) на отрезке [−5; 5]. Сколько решений имеет уравнение f(x) = a при a = {num(a0)}?",
            options(right, [right + 1, right - 1, len(knots) - 1, right + 2], r),
            f"Проводим горизонталь a = {num(a0)} и считаем точки пересечения с графиком.", f.svg())
