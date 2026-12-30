"""Вопросы по чертежу для Базы и Фундамента: без рисунка их не решить.

Картинка здесь — часть условия: какая доля фигуры закрашена, какое число отмечено на прямой,
чему равен угол между параллельными прямыми и секущей, сколько нулей у функции на графике.
Чертежи рисует модуль банка заданий (backend/app/bankgen/figures.py), числа и ответы считает код.

Лёгкие шаблоны (easy=True) идут в разминку, задачи в несколько действий (easy=False) —
в «Теорию» и «Вычисления», чтобы чертежи попадались во всех режимах.
"""
import math
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.bankgen.figures import Figure, axes, hermite, mid, polar, sample_curve, tri_from_angles  # noqa: E402

from review_gen import dec, gen, num, options  # noqa: E402

HARD = dict(easy=False)


def pick(right, pool, r, n=3):
    """Правильный ответ первым и до n других из pool"""
    others = [x for x in dict.fromkeys(pool) if x != right]
    r.shuffle(others)
    return [right, *others[:n]]


def deg(x) -> str:
    return f"{num(x)}°"


def outside(f: Figure, p, q, s: str, center, off: float, size: int = 15):
    """Подпись у середины отрезка pq снаружи фигуры (от center)"""
    m = mid(p, q)
    dx, dy = m[0] - center[0], m[1] - center[1]
    n = math.hypot(dx, dy) or 1
    at = (m[0] + off * dx / n, m[1] + off * dy / n)
    f.text(at, s, size)
    f.extra_bounds.append(at)


def inside(f: Figure, v, a, b, s: str, off: float, size: int = 15):
    """Подпись угла avb внутри него, по биссектрисе"""
    ua = (a[0] - v[0], a[1] - v[1])
    ub = (b[0] - v[0], b[1] - v[1])
    na, nb = math.hypot(*ua), math.hypot(*ub)
    d = (ua[0] / na + ub[0] / nb, ua[1] / na + ub[1] / nb)
    nd = math.hypot(*d) or 1
    f.text((v[0] + off * d[0] / nd, v[1] + off * d[1] / nd), s, size)


def vertex_labels(f: Figure, names, off: float = 0.09):
    """Подписи вершин многоугольника строго снаружи — от центра фигуры (у тупого угла автоподпись уходит внутрь)"""
    pts = [f.points[n] for n in names]
    c = centroid(*pts)
    for n, p in zip(names, pts):
        d = math.hypot(p[0] - c[0], p[1] - c[1]) or 1
        at = (p[0] + off * (p[0] - c[0]) / d, p[1] + off * (p[1] - c[1]) / d - 0.03)
        f.label(n, at=at)
        f.extra_bounds += [(at[0] - 0.04, at[1] - 0.03), (at[0] + 0.04, at[1] + 0.07)]


def centroid(*pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def sector(c, r, a0, a1, n=24):
    """Многоугольник-сектор круга для заливки"""
    return [c] + [polar(c, r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]


# ====================================== База: дроби, прямая, проценты ======================================

@gen("draw-fraction-shade", "1.1.1", count=180)
def _(r):
    f = Figure(width=230, height=200, pad=12)
    if r.random() < 0.5:
        n = r.randint(3, 10)
        k = r.randint(1, n - 1)
        start = r.choice([0, 90, 90 - 180 / n])
        shaded = sorted(r.sample(range(n), k)) if r.random() < 0.4 else list(range(k))
        for i in shaded:
            f.items.append(("fill", sector((0, 0), 1, start + 360 * i / n, start + 360 * (i + 1) / n)))
        f.point("O", (0, 0))
        f.circle("O", 1)
        for i in range(n):
            f.segment((0, 0), polar((0, 0), 1, start + 360 * i / n), width=1.4)
        whole = "круг разделён"
    else:
        w, h = r.choice([(2, 3), (3, 3), (4, 2), (4, 3), (5, 2), (3, 2), (6, 2), (4, 4), (5, 3)])
        n = w * h
        k = r.randint(1, n - 1)
        cells = r.sample([(x, y) for x in range(w) for y in range(h)], k)
        for x, y in cells:
            f.items.append(("fill", [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]))
        for x in range(w + 1):
            f.segment((x, 0), (x, h), width=1.4)
        for y in range(h + 1):
            f.segment((0, y), (w, y), width=1.4)
        f.extra_bounds += [(0, 0), (w, h)]
        whole = "прямоугольник разделён"
    right = F(k, n)
    wrong = [w for w in (F(n - k, n), F(k, n + 1), F(k + 1, n), F(k - 1, n), F(1, n), F(k, 2 * n), F(k, n - k) if k < n - k else None)
             if w and 0 < w < 1]   # только правильные дроби: «3» или «1» за ответ не принять
    return ("Какая часть фигуры закрашена?", options(right, wrong, r),
            f"Фигура разделена на {n} равных частей, закрашено {k}: ${k}/{n}$"
            + (f" $= {right.numerator}/{right.denominator}$." if right.denominator != n else "."), f.svg())


@gen("draw-number-line-point", "1.3.1", count=110)
def _(r):
    d = r.choice([1, 2, 4, 5, 10])
    span = 2 if d == 10 else 3 if d in (4, 5) else 5
    m = r.choice([i for i in range(-span * d, span * d + 1) if i not in (0, d)])
    lo, hi = min(0, m / d, 1), max(0, m / d, 1)
    x0, x1 = math.floor(lo) - 0.5, math.ceil(hi) + 0.5
    f = Figure(width=330, height=95, pad=12)
    f.items.append(("seg", (x0, 0), (x1 + 0.2, 0), False, 1.4))
    f.items.append(("axisarrow", (x1 + 0.2, 0), "x"))
    f.extra_bounds += [(x0, -0.5), (x1 + 0.3, 0.5)]
    i = math.ceil(x0 * d)
    while i / d <= x1:
        big = i % d == 0
        f.segment((i / d, -0.09 if big else -0.06), (i / d, 0.09 if big else 0.06), width=1.4 if big else 1)
        i += 1
    f.text((0, -0.32), "0", 14)
    f.text((1, -0.32), "1", 14)
    f.items.append(("dot", (m / d, 0)))
    f.text((m / d, 0.3), "A", 16, italic=True)
    right = F(m, d)
    step = F(1, d)
    wrong = [right + step, right - step, -right, F(m, d + 1) if d > 1 else None, right + 1, right - 1]
    return ("Какое число соответствует точке A на координатной прямой?",
            options(right, wrong, r, fmt=dec, allow_negative=True),
            f"Единичный отрезок разделён на {d} частей, одна часть — {dec(step)}." if d > 1
            else "Считаем единичные отрезки от нуля.", f.svg())


@gen("draw-number-line-sign", "1.3.2", count=200)
def _(r):
    while True:
        a, b = (r.choice([-1, 1]) * r.uniform(0.6, 3.6) for _ in range(2))
        if abs(abs(a) - abs(b)) > 0.7 and abs(a - b) > 0.7:
            break
    f = Figure(width=330, height=80, pad=12)
    f.items.append(("seg", (-4.3, 0), (4.4, 0), False, 1.4))
    f.items.append(("axisarrow", (4.4, 0), "x"))
    f.extra_bounds += [(-4.3, -0.5), (4.5, 0.5)]
    f.segment((0, -0.1), (0, 0.1), width=1.4)
    f.text((0, -0.35), "0", 14)
    for name, x in (("a", a), ("b", b)):
        f.items.append(("dot", (x, 0)))
        f.text((x, 0.32), name, 16, italic=True)
    q = r.choice(["ab", "a+b", "a-b", "max"])
    if q == "max":
        vals = {"$a$": a, "$b$": b, "$-a$": -a, "$-b$": -b}
        right = max(vals, key=vals.get)
        return ("На координатной прямой отмечены числа a и b. Какое из чисел наибольшее?",
                pick(right, list(vals), r), "Числа −a и −b симметричны a и b относительно нуля: наибольшее — самое правое.", f.svg())
    value = {"ab": a * b, "a+b": a + b, "a-b": a - b}[q]
    expr = {"ab": "a \\cdot b", "a+b": "a + b", "a-b": "a - b"}[q]
    why = {"ab": "Произведение чисел одного знака положительно, разных знаков — отрицательно.",
           "a+b": "Знак суммы — как у числа, которое дальше от нуля.",
           "a-b": "Разность положительна, если уменьшаемое правее вычитаемого."}[q]
    right = "положительное" if value > 0 else "отрицательное"
    return (f"На координатной прямой отмечены числа a и b. Каким является число ${expr}$?",
            [right, "отрицательное" if value > 0 else "положительное", "равно нулю"], why, f.svg())


@gen("draw-map-scale", "5.1.4", count=150)
def _(r):
    cell = r.choice([50, 100, 200, 250, 500])
    f = Figure(width=300, height=220, pad=12)
    f.grid(0, 0, 10, 7)
    kind = r.choice(["row", "col", "diag"])
    if kind == "diag":
        dx, dy = r.choice([(3, 4), (4, 3), (8, 6)])
        length = math.hypot(dx, dy)
    elif kind == "row":
        dx, dy = r.randint(2, 9), 0
        length = dx
    else:
        dx, dy = 0, r.randint(2, 7)
        length = dy
    x0, y0 = r.randint(0, 10 - dx), r.randint(0, 7 - dy)
    if r.random() < 0.5 and dx:
        A, B = (x0, y0), (x0 + dx, y0 + dy)
    else:
        A, B = (x0 + dx, y0), (x0, y0 + dy)
    f.point("A", A)
    f.point("B", B)
    f.segment("A", "B", dashed=True, width=1.2)
    f.dot("A")
    f.dot("B")
    f.label("A")
    f.label("B")
    right = int(length * cell)
    cells = int(length)
    why = (f"По прямой {cells} клеток (треугольник со сторонами {abs(dx)}, {abs(dy)} и {cells} клеток)"
           if kind == "diag" else f"Между точками {cells} клеток") + f": {cells} · {cell} = {right} м."
    return (f"На плане одна клетка — {cell} м. Найдите расстояние от A до B по прямой (в метрах).",
            options(right, [(abs(dx) + abs(dy)) * cell, cells * 100 if cell != 100 else None, right + cell, right - cell,
                            cells * cell * 2], r), why, f.svg())


DAYS = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб"]
CHARTS = [("число посетителей выставки (в сотнях)", "сотен посетителей"), ("количество осадков (мм)", "мм"),
          ("число проданных билетов (в десятках)", "десятков билетов"), ("температура воздуха днём (°C)", "°C")]


@gen("draw-bar-chart", "1.5.1", count=200)
def _(r):
    n = r.randint(4, 6)
    tick = r.choice([1, 2, 5])
    top = r.randint(6, 8)
    vals = [r.randint(1, top) * tick for _ in range(n)]
    if len(set(vals)) < n - 1:
        return None, [], ""
    what, unit = r.choice(CHARTS)
    f = Figure(width=320, height=220, pad=14)
    for y in range(0, top + 1):
        f.segment((0, y), (n * 1.5 + 0.3, y), width=0.5)
        f.text((-0.45, y), num(y * tick), 13)
    f.items.append(("seg", (0, 0), (0, top + 0.5), False, 1.4))
    for i, v in enumerate(vals):
        x = 0.5 + i * 1.5
        pts = [(x, 0), (x + 1, 0), (x + 1, v / tick), (x, v / tick)]
        f.items.append(("fill", pts))
        f.items.append(("poly", pts, False))
        f.text((x + 0.5, -0.45), DAYS[i], 13)
    f.extra_bounds += [(-0.8, -0.8), (n * 1.5 + 0.4, top + 0.5)]
    i, j = r.sample(range(n), 2)
    q = r.choice(["max", "diff", "diff", "ratio"])
    head = f"На диаграмме — {what} по дням недели."
    if q == "max":
        best = max(vals)
        if vals.count(best) > 1:
            return None, [], ""
        right = DAYS[vals.index(best)]
        return (f"{head} В какой день значение было наибольшим?", pick(right, DAYS[:n], r),
                "Самый высокий столбец.", f.svg())
    if q == "ratio":
        if vals[i] <= vals[j] or vals[i] % vals[j]:
            return None, [], ""
        right = vals[i] // vals[j]
        return (f"{head} Во сколько раз значение в {DAYS[i]} больше, чем в {DAYS[j]}?",
                options(right, [vals[i] - vals[j], right + 1, right * 2], r),
                f"{vals[i]} : {vals[j]} = {right}.", f.svg())
    if vals[i] == vals[j]:
        return None, [], ""
    if vals[i] < vals[j]:
        i, j = j, i
    right = vals[i] - vals[j]
    return (f"{head} На сколько значение в {DAYS[i]} больше, чем в {DAYS[j]}?",
            options(right, [vals[i] + vals[j], vals[i], vals[j], right + tick, right - tick], r),
            f"{vals[i]} − {vals[j]} = {right} ({unit}).", f.svg())


@gen("draw-percent-circle", "1.5.3", count=100)
def _(r):
    n = r.choice([4, 5, 8, 10, 20])
    k = r.randint(1, n - 1)
    f = Figure(width=200, height=200, pad=12)
    start = r.choice([90, 0, 90 - 180 / n])
    shaded = sorted(r.sample(range(n), k)) if r.random() < 0.3 else list(range(k))
    for i in shaded:
        f.items.append(("fill", sector((0, 0), 1, start - 360 * (i + 1) / n, start - 360 * i / n)))
    f.point("O", (0, 0))
    f.circle("O", 1)
    for i in range(n):
        f.segment((0, 0), polar((0, 0), 1, start - 360 * i / n), width=1.2)
    right = F(100 * k, n)
    pct = lambda v: f"{dec(v)}%"  # noqa: E731
    return ("Круг разделён на равные части. Какой процент круга закрашен?",
            options(right, [w for w in (F(100 * (n - k), n), F(k * 10), F(k), right + F(100, n), right - F(100, n), F(100 * k, 2 * n))
                            if 0 < w < 100], r, fmt=pct),
            f"Одна часть — 100% : {n} = {dec(F(100, n))}%, закрашено {k}.", f.svg())


# ====================================== Фундамент: углы и треугольники ======================================

@gen("draw-parallel-angles", "4.1.3", count=220, kind="calc", **HARD)
def _(r):
    phi = r.choice([a for a in range(35, 146, 5) if abs(a - 90) >= 15])
    t = 1 / math.tan(math.radians(phi))
    P, Q = (t * 1.0, 1.0), (0.0, 0.0)
    f = Figure(width=300, height=220, pad=16)
    for name, y in (("a", 1.0), ("b", 0.0)):
        f.segment((-1.7, y), (1.9 + t, y))
        f.text((2.05 + t, y + 0.08), name, 17, italic=True)
    u = (math.cos(math.radians(phi)), math.sin(math.radians(phi)))
    f.segment((Q[0] - 0.75 * u[0], Q[1] - 0.75 * u[1]), (P[0] + 0.75 * u[0], P[1] + 0.75 * u[1]))
    dirs = [0, phi, 180, phi + 180]

    def region(at, idx):
        return polar(at, 0.5, dirs[idx]), polar(at, 0.5, dirs[(idx + 1) % 4])

    def value(idx):
        return phi if idx % 2 == 0 else 180 - phi

    i, j = r.randrange(4), r.randrange(4)
    at1, at2 = (P, Q) if r.random() < 0.5 else (Q, P)
    for name, at, idx in (("1", at1, i), ("2", at2, j)):
        a, b = region(at, idx)
        f.point(f"v{name}", at)
        f.point(f"a{name}", a)
        f.point(f"b{name}", b)
        f.angle_arc(f"v{name}", f"a{name}", f"b{name}", count=int(name))
        inside(f, at, a, b, name, 0.16, 15)
    v1, v2 = value(i), value(j)
    between = lambda at, idx: (idx in (2, 3)) if at == P else (idx in (0, 1))  # noqa: E731
    side = lambda idx: idx in (0, 3)  # noqa: E731
    if i == j:
        why = "Это соответственные углы: они равны."
    elif between(at1, i) and between(at2, j):
        why = ("Это накрест лежащие углы: они равны." if side(i) != side(j)
               else "Это односторонние углы: в сумме они дают 180°.")
    else:
        why = "Углы равны." if v1 == v2 else "Углы в сумме дают 180°: один из них смежный с углом, равным другому."
        why += " Перейдите к вертикальному углу и сравните его со вторым."
    return (f"Прямые a и b параллельны, ∠1 = {deg(v1)}. Найдите ∠2.",
            options(v2, [180 - v2, abs(90 - v2) or None, v2 + 10, v2 - 10, 2 * v2 if 2 * v2 < 180 else None], r, fmt=deg),
            why, f.svg())


@gen("draw-triangle-angle", "4.2.1", count=200, **HARD)
def _(r):
    a = r.randrange(35, 86, 5)
    b = r.randrange(35, 86, 5)
    c = 180 - a - b
    if c < 25 or c > 110:
        return None, [], ""
    A, B, C = tri_from_angles(a, b)
    names = r.choice(["ABC", "KLM", "MNP", "DEF"])
    f = Figure(width=300, height=210, pad=16)
    for n, p in zip(names, (A, B, C)):
        f.point(n, p)
    f.polygon(*names)
    f.angle_arc(names[0], names[1], names[2])
    inside(f, A, B, C, deg(a), 0.16, 14)
    if r.random() < 0.4:
        # x — внешний угол при B: сторона AB продолжена за вершину
        f.point("ext", (B[0] + 0.45, 0.0))   # продолжение стороны, без подписи: буква D бывает вершиной
        f.segment(names[1], "ext")
        f.angle_arc(names[2], names[0], names[1], count=2)
        inside(f, C, A, B, deg(c), 0.16, 14)
        f.angle_arc(names[1], "ext", names[2])
        inside(f, B, f.points["ext"], C, "x", 0.14, 16)
        right, why = a + c, f"Внешний угол равен сумме двух углов треугольника, не смежных с ним: {a}° + {c}° = {a + c}°."
    else:
        f.angle_arc(names[1], names[2], names[0], count=2)
        inside(f, B, A, C, deg(b), 0.16, 14)
        f.angle_arc(names[2], names[0], names[1])
        inside(f, C, A, B, "x", 0.16, 16)
        right, why = c, f"Сумма углов треугольника 180°: 180° − {a}° − {b}° = {c}°."
    vertex_labels(f, names)
    return ("Найдите угол x на рисунке.",
            options(right, [180 - right, a + b if right != a + b else c, abs(a - b) or None, 90 - right if right < 90 else None,
                            right + 10], r, fmt=deg), why, f.svg())


@gen("draw-isosceles", "4.2.3", count=150, **HARD)
def _(r):
    apex = r.randrange(30, 141, 4)
    base = (180 - apex) // 2
    A, B, C = tri_from_angles(base, base)
    names = r.choice(["ABC", "KLM", "MNP", "DEF"])
    f = Figure(width=280, height=210, pad=16)
    for n, p in zip(names, (A, B, C)):
        f.point(n, p)
    f.polygon(*names)
    f.tick(names[0], names[2])
    f.tick(names[1], names[2])
    if r.random() < 0.5:
        f.angle_arc(names[2], names[0], names[1])
        inside(f, C, A, B, deg(apex), 0.14, 14)
        f.angle_arc(names[0], names[1], names[2])
        inside(f, A, B, C, "x", 0.15, 16)
        right, why = base, f"Углы при основании равны: (180° − {apex}°) : 2 = {base}°."
        wrong = [apex, 180 - apex, 2 * base if 2 * base != apex else None, 90 - base, base + 10]
    else:
        f.angle_arc(names[0], names[1], names[2])
        inside(f, A, B, C, deg(base), 0.17, 14)
        f.angle_arc(names[2], names[0], names[1])
        inside(f, C, A, B, "x", 0.14, 16)
        right, why = apex, f"Углы при основании равны: 180° − 2 · {base}° = {apex}°."
        wrong = [base, 180 - base, 180 - apex, 2 * base, apex + 10]
    vertex_labels(f, names)
    return ("Треугольник на рисунке равнобедренный. Найдите угол x.", options(right, wrong, r, fmt=deg), why, f.svg())


TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (6, 8, 10), (9, 12, 15), (20, 21, 29), (12, 16, 20)]


def right_triangle(r, names):
    """Прямоугольный треугольник: катеты по сторонам прямого угла C, поворот случайный"""
    a, b, c = r.choice(TRIPLES)
    if r.random() < 0.5:
        a, b = b, a
    k = r.choice([1, 1, 2]) if c <= 15 else 1
    a, b, c = a * k, b * k, c * k
    rot = r.uniform(-20, 20)
    C = (0.0, 0.0)
    A = polar(C, b / c * 2, rot)
    B = polar(C, a / c * 2, rot + 90)
    f = Figure(width=280, height=220, pad=18)
    for n, p in zip(names, (A, B, C)):
        f.point(n, p)
    f.polygon(*names)
    f.right_angle(names[2], names[0], names[1])
    for n in names:
        f.label(n)
    return f, (A, B, C), (a, b, c)


@gen("draw-pythagoras", "4.3.1", count=200, **HARD)
def _(r):
    names = r.choice(["ABC", "KLM", "MNP", "DEF"])
    f, (A, B, C), (a, b, c) = right_triangle(r, names)
    center = centroid(A, B, C)
    hide = r.choice(["a", "b", "c", "c"])
    labels = {"a": (B, C, a), "b": (A, C, b), "c": (A, B, c)}
    for key, (p, q, v) in labels.items():
        outside(f, p, q, "x" if key == hide else str(v), center, 0.2, 15)
    right = {"a": a, "b": b, "c": c}[hide]
    if hide == "c":
        why = f"Гипотенуза: $\\sqrt{{{a}^2 + {b}^2}} = \\sqrt{{{a * a + b * b}}} = {c}$."
        wrong = [a + b, abs(b - a) or None, c + 1, c - 1, (a + b) // 2 + 1]
    else:
        other = b if hide == "a" else a
        why = f"Катет: $\\sqrt{{{c}^2 - {other}^2}} = \\sqrt{{{c * c - other * other}}} = {right}$."
        wrong = [c - other, c + other, right + 1, right - 1, (c + other) // 2]
    return "Найдите x.", options(right, wrong, r), why, f.svg()


@gen("draw-right-trig", "4.3.2", count=200, **HARD)
def _(r):
    names = r.choice(["ABC", "KLM", "MNP", "DEF"])
    f, (A, B, C), (a, b, c) = right_triangle(r, names)
    center = centroid(A, B, C)
    outside(f, B, C, str(a), center, 0.2, 15)
    outside(f, A, C, str(b), center, 0.2, 15)
    outside(f, A, B, str(c), center, 0.2, 15)
    fn = r.choice(["sin", "cos", "tg"])
    v = names[0]
    right = {"sin": F(a, c), "cos": F(b, c), "tg": F(a, b)}[fn]
    why = {"sin": "Синус — противолежащий катет к гипотенузе.", "cos": "Косинус — прилежащий катет к гипотенузе.",
           "tg": "Тангенс — противолежащий катет к прилежащему."}[fn]
    tex_fn = {"sin": "\\sin", "cos": "\\cos", "tg": "\\operatorname{tg}"}[fn]
    return (f"Найдите ${tex_fn}\\,{v}$ по рисунку.",
            options(right, [F(b, c), F(a, c), F(a, b), F(b, a), F(c, a)], r), why, f.svg())


@gen("draw-inscribed-calc", "4.5.2", count=200, **HARD)
def _(r):
    central = r.randrange(40, 161, 4)
    t1 = r.randint(200, 250)
    t2 = t1 + central
    tc = r.uniform(t2 + 30, t1 + 330)   # вершина вписанного угла — на большей дуге
    names = r.choice(["ABC", "MNK", "PQR", "KLM"])
    a, b, c = names
    f = Figure(width=250, height=240, pad=16)
    f.point("O", (0, 0))
    f.circle("O", 1)
    f.dot("O")
    f.point(a, polar((0, 0), 1, t1))
    f.point(b, polar((0, 0), 1, t2))
    f.point(c, polar((0, 0), 1, tc))
    for u, v in ((c, a), (c, b), ("O", a), ("O", b)):
        f.segment(u, v)
    for n in (a, b, c, "O"):
        f.label(n)
    f.angle_arc("O", a, b)
    f.angle_arc(c, a, b, count=2)
    if r.random() < 0.5:
        q, right = f"∠{a}O{b} = {central}°. Найдите ∠{a}{c}{b}.", central // 2
        why = f"Вписанный угол равен половине центрального, опирающегося на ту же дугу: {central}° : 2 = {right}°."
        wrong = [central, 180 - central, 2 * central if 2 * central < 360 else None, 90 - right]
    else:
        q, right = f"∠{a}{c}{b} = {central // 2}°. Найдите ∠{a}O{b}.", central
        why = f"Центральный угол вдвое больше вписанного, опирающегося на ту же дугу: 2 · {central // 2}° = {central}°."
        wrong = [central // 2, 180 - central // 2, 180 - central, central // 4 if central % 4 == 0 else None]
    return f"O — центр окружности. {q}", options(right, wrong, r, fmt=deg), why, f.svg()


@gen("draw-trapezoid", "4.4.5", count=150, **HARD)
def _(r):
    lo = r.randint(6, 20)
    hi = r.randint(2, lo - 2)
    if (lo + hi) % 2:
        hi += 1 if hi + 1 < lo else -1
    h = r.randint(3, 9)
    names = r.choice(["ABCD", "KLMN", "MNPQ", "PQRS"])
    s = 2.4 / lo
    left = r.uniform(0.15, 0.85) * (lo - hi)
    pts = [(0, 0), (lo * s, 0), ((left + hi) * s, max(h * s, 0.7)), (left * s, max(h * s, 0.7))]
    f = Figure(width=300, height=200, pad=16)
    for n, p in zip(names, pts):
        f.point(n, p)
    f.polygon(*names)
    for n in names:
        f.label(n)
    center = centroid(*pts)
    outside(f, pts[0], pts[1], str(lo), center, 0.14)
    outside(f, pts[2], pts[3], str(hi), center, 0.14)
    if r.random() < 0.5:
        M, N = mid(pts[0], pts[3]), mid(pts[1], pts[2])
        f.point("m", M)
        f.point("n", N)
        f.segment("m", "n", dashed=True)
        f.tick(names[0], "m")
        f.tick("m", names[3])
        f.tick(names[1], "n", 2)
        f.tick("n", names[2], 2)
        right = (lo + hi) // 2
        return ("На рисунке трапеция и её средняя линия (пунктир). Найдите длину средней линии.",
                options(right, [lo - hi, lo + hi, (lo - hi) // 2, right + 1], r),
                f"Средняя линия — полусумма оснований: ({lo} + {hi}) : 2 = {right}.", f.svg())
    H = (pts[3][0], 0)
    f.point("h", H)
    f.segment(names[3], "h", dashed=True)
    f.right_angle("h", names[1], names[3])
    f.text(((pts[3][0] + 0.12), pts[3][1] / 2), str(h), 15)
    right = (lo + hi) * h // 2
    return ("Найдите площадь трапеции на рисунке.",
            options(right, [(lo + hi) * h, lo * h, hi * h, right + h], r),
            f"S = (a + b) : 2 · h = ({lo} + {hi}) : 2 · {h} = {right}.", f.svg())


# ====================================== Фундамент: графики ======================================

def zigzag(r, x0=-5, x1=5):
    """Узлы графика: экстремумы в целых точках, значения целые и не нулевые, подъёмы и спуски чередуются"""
    xs = [x0]
    while xs[-1] + 2 <= x1:
        xs.append(xs[-1] + r.randint(2, 3))
    xs[-1] = x1   # последний узел ушёл за край или остался ближе 2 к нему — ставим ровно на край
    up = r.random() < 0.5
    ys = [r.choice([-3, -2, 2, 3])]
    for _ in xs[1:]:
        pool = [y for y in range(-4, 5) if y and (y > ys[-1] if up else y < ys[-1])]
        if not pool:
            return None
        ys.append(r.choice(pool))
        up = not up
    return list(zip(xs, ys))


def graph(knots, y_name="y", x0=-6, x1=6, y0=-5, y1=5):
    func = hermite([(x, y, 0) for x, y in knots])
    f = Figure(width=290, height=250, pad=16)
    axes(f, x0, x1, y0, y1, y_name=y_name)
    f.curve(sample_curve(func, knots[0][0], knots[-1][0], 300))
    for x, y in (knots[0], knots[-1]):
        f.items.append(("dot", (x, y)))
    return f


def interval(a, b) -> str:
    return f"[{num(a)}; {num(b)}]"


@gen("draw-graph-value", "3.1.2", count=150)
def _(r):
    knots = zigzag(r)
    if not knots:
        return None, [], ""
    f = graph(knots)
    x, y = r.choice(knots)
    return (f"На рисунке график функции y = f(x). Найдите f({num(x)}).",
            options(y, [x, -y, y + 1, y - 1, -x], r, allow_negative=True),
            f"Точка графика с абсциссой {num(x)} имеет ординату {num(y)}.", f.svg())


@gen("draw-graph-zeros", "3.1.5", count=150, **HARD)
def _(r):
    knots = zigzag(r)
    if not knots:
        return None, [], ""
    f = graph(knots)
    right = sum((a[1] > 0) != (b[1] > 0) for a, b in zip(knots, knots[1:]))
    extrema = len(knots) - 2
    return ("На рисунке график функции y = f(x). Сколько нулей у этой функции?",
            options(right, [extrema, right + 1, right - 1, len(knots)], r),
            "Нули — точки, где график пересекает ось Ox.", f.svg())


@gen("draw-graph-monotone", "3.1.7", count=150, kind="theory", **HARD)
def _(r):
    knots = zigzag(r)
    if not knots:
        return None, [], ""
    f = graph(knots)
    rising = [(a[0], b[0]) for a, b in zip(knots, knots[1:]) if b[1] > a[1]]
    falling = [(a[0], b[0]) for a, b in zip(knots, knots[1:]) if b[1] < a[1]]
    if not rising or not falling:
        return None, [], ""
    want_up = r.random() < 0.5
    good, bad = (rising, falling) if want_up else (falling, rising)
    a, b = r.choice(good)
    ys = [y for _, y in knots]
    wrong = [interval(*p) for p in bad] + [interval(min(ys), max(ys)), interval(knots[0][0], knots[-1][0])]
    return (f"На рисунке график функции y = f(x). На каком промежутке функция {'возрастает' if want_up else 'убывает'}?",
            pick(interval(a, b), wrong, r),
            f"На [{num(a)}; {num(b)}] график идёт {'вверх' if want_up else 'вниз'} слева направо.", f.svg())


@gen("draw-system-graph", "2.6.3", count=150)
def _(r):
    x0, y0 = r.randint(-3, 3), r.randint(-3, 3)
    k1, k2 = r.sample([-2, -1, F(-1, 2), F(1, 2), 1, 2, 0], 2)
    f = Figure(width=270, height=270, pad=16)
    axes(f, -5, 5, -5, 5)
    for k in (k1, k2):
        f.curve(sample_curve(lambda x, k=k: y0 + float(k) * (x - x0), -5, 5, 40), ylim=(-5, 5))
    f.items.append(("dot", (x0, y0)))
    pt = lambda x, y: f"({num(x)}; {num(y)})"  # noqa: E731
    right = pt(x0, y0)
    wrong = [pt(y0, x0), pt(-x0, y0), pt(x0, -y0), pt(x0 + 1, y0), pt(x0, y0 + 1)]
    return ("На рисунке графики двух линейных функций. Какое решение у системы из этих двух уравнений?",
            pick(right, wrong, r), "Решение системы — координаты точки пересечения прямых: сначала x, потом y.", f.svg())
