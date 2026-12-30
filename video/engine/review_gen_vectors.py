"""Векторы по рисунку: на клетках, на координатной плоскости и в фигурах (№2 ЕГЭ, темы 4.7.1–4.7.4).

Имена векторов — всегда со стрелкой: в тексте \\vec и \\overrightarrow, на чертеже стрелка над буквой.
Ответы считаются по тем же координатам, по которым построен рисунок.
"""
import math
from fractions import Fraction as F

from review_draw import Clash, Draw, _hits
from review_gen import dec, gen

from app.bankgen.figures import Figure, axes, mid, polar  # путь добавляет review_draw

A, B, C = "$\\vec a$", "$\\vec b$", "$\\vec c$"
W, H = 9, 7
OFF = 0.55     # подпись стоит справа по ходу вектора, в долях клетки


def v(s: str) -> str:
    return f"$\\overrightarrow{{{s}}}$"


def pt(x, y) -> str:
    return f"({dec(F(x))}; {dec(F(y))})".replace("-", "−")


def n(x) -> str:
    return dec(F(x)).replace("-", "−")


def ints(right, wrong, r):
    """Числовые варианты: типичные ошибки, затем соседние числа"""
    right, out = F(right), []
    pool = [F(w) for w in dict.fromkeys(wrong)]
    r.shuffle(pool)
    step = max(1, abs(round(right / 8)))
    for w in pool + [right + step, right - step, right + 2 * step, right - 2 * step]:
        if n(w) not in (n(right), *out) and len(out) < 3 and not (right > 0 and w < 0 and w not in pool):
            out.append(n(w))
    return [n(right), *out]


def pairs(right, wrong, r):
    pool = [w for w in dict.fromkeys(wrong) if w != right]
    r.shuffle(pool)
    return [pt(*right), *[pt(*w) for w in pool[:3]]]


def cells(r, vecs: dict, same_start=False) -> str | None:
    """Векторы на клетках: положение случайное, векторы и подписи не задевают друг друга"""
    for _ in range(80):
        segs, labels = [], []
        if same_start:
            s0 = (r.randint(1, W - 1), r.randint(1, H - 1))
        for name, (dx, dy) in vecs.items():
            s = s0 if same_start else (r.randint(0, W), r.randint(0, H))
            e = (s[0] + dx, s[1] + dy)
            if not (0 <= e[0] <= W and 0 <= e[1] <= H):
                break
            d = math.hypot(dx, dy)
            segs.append((name, s, e))
            labels.append((name, ((s[0] + e[0]) / 2 + dy / d * OFF, (s[1] + e[1]) / 2 - dx / d * OFF + 0.05)))
        if len(segs) < len(vecs):
            continue
        ok = all(0.3 <= x <= W - 0.3 and 0.4 <= y <= H - 0.45 for _, (x, y) in labels)
        for name, (x, y) in labels:
            ok = ok and not any(k != name and _hits((x, y, 0.25, 0.36), s, e, 0.12) for k, s, e in segs)
        for i, (_, s, e) in enumerate(segs):
            for _, s2, e2 in segs[i + 1:]:
                if same_start:
                    continue
                pts = [(s[0] + (e[0] - s[0]) * t / 20, s[1] + (e[1] - s[1]) * t / 20) for t in range(21)]
                ok = ok and not any(_hits((*p, 0.3, 0.3), s2, e2, 0) for p in pts)
        pos = [p for _, p in labels]
        ok = ok and all(math.dist(p, q) > 0.9 for i, p in enumerate(pos) for q in pos[i + 1:])
        if not ok:
            continue
        f = Figure(width=290, height=240, pad=12)
        f.grid(0, 0, W, H)
        for name, s, e in segs:
            f.arrow(s, e, name)
        return f.svg()
    return None


def vectors(name, lesson, count=40, kind="calc"):
    def wrap(fn):
        @gen(name, lesson, count=count, kind=kind)
        def make(r):
            try:
                got = fn(r)
            except Clash:
                got = None
            if got is None:
                return None, [], ""
            q, opts, why, fig = got
            if fig is None:
                return None, [], ""
            return q, opts, why, fig if isinstance(fig, str) else fig.svg()
        return fn
    return wrap


def some(r, m=4, low=1):
    while True:
        x, y = r.randint(-m, m), r.randint(-m, m)
        if max(abs(x), abs(y)) > low and math.hypot(x, y) > 1.9:
            return x, y


def minus(k) -> str:
    return f"({n(k)})" if k < 0 else n(k)


# ====================================== на клетках ======================================

@vectors("vec-sum-grid", "4.7.2", 60)
def _(r):
    a, b = some(r), some(r)
    if a == b or a[0] * b[1] == a[1] * b[0]:
        return None
    plus = r.random() < 0.5
    s = (a[0] + b[0], a[1] + b[1])
    d = (a[0] - b[0], a[1] - b[1])
    right, other = (s, d) if plus else (d, s)
    if right == (0, 0):
        return None
    sign = "+" if plus else "-"
    o = "+" if plus else "−"
    return (f"Сторона клетки равна 1. Найдите координаты вектора $\\vec a {sign} \\vec b$.",
            pairs(right, [other, (right[1], right[0]), (-right[0], -right[1]), (right[0] + 1, right[1]), (right[0], right[1] - 1)], r),
            f"{A} = {pt(*a)}, {B} = {pt(*b)}. {'Складываем' if plus else 'Вычитаем'} координаты: "
            f"({n(a[0])} {o} {minus(b[0])}; {n(a[1])} {o} {minus(b[1])}) = {pt(*right)}.", cells(r, {"a": a, "b": b}))


@vectors("vec-sum-length", "4.7.2", 50)
def _(r):
    a, b = some(r), some(r)
    plus = r.random() < 0.5
    k = 1 if plus else -1
    s = (a[0] + k * b[0], a[1] + k * b[1])
    L = math.isqrt(s[0] ** 2 + s[1] ** 2)
    if L * L != s[0] ** 2 + s[1] ** 2 or L < 3 or a[0] * b[1] == a[1] * b[0] or (0 in s and r.random() < 0.6):
        return None
    sign = "+" if plus else "-"
    return (f"Сторона клетки равна 1. Найдите длину вектора $\\vec a {sign} \\vec b$.", ints(L, [abs(s[0]) + abs(s[1]), L * L, L + 1, L + 2], r),
            f"{A} = {pt(*a)}, {B} = {pt(*b)}, $\\vec a {sign} \\vec b$ = {pt(*s)}. Длина √({minus(s[0])}² + {minus(s[1])}²) = {L}.",
            cells(r, {"a": a, "b": b}))


@vectors("vec-combo-grid", "4.7.3", 50)
def _(r):
    a, b = some(r, 3), some(r, 3)
    p, q = r.choice([(2, 1), (1, 2), (2, -1), (1, -2), (3, 1), (3, -1), (2, 3)])
    if a[0] * b[1] == a[1] * b[0]:
        return None
    s = (p * a[0] + q * b[0], p * a[1] + q * b[1])
    k = lambda c, name: ("" if c == 1 else str(c)) + f"\\vec {name}"   # noqa: E731
    text = f"${k(p, 'a')} {'+' if q > 0 else '-'} {k(abs(q), 'b')}$"
    w = (p * a[0] - q * b[0], p * a[1] - q * b[1])
    return (f"Сторона клетки равна 1. Найдите координаты вектора {text}.",
            pairs(s, [w, (a[0] + b[0], a[1] + b[1]), (s[1], s[0]), (s[0] + 1, s[1]), (s[0], s[1] + 2)], r),
            f"{A} = {pt(*a)}, {B} = {pt(*b)}. Умножаем координаты на числа и складываем: {pt(*s)}.", cells(r, {"a": a, "b": b}))


@vectors("vec-multiple", "4.7.2", 50)
def _(r):
    a = r.choice([(1, 1), (2, 1), (1, 2), (2, 0), (0, 2), (1, 0), (0, 1), (2, 2), (4, 2), (2, 4), (4, 0), (0, 4), (3, 0), (0, 3)])
    a = (a[0] * r.choice([1, -1]), a[1] * r.choice([1, -1]))
    k = r.choice([2, 3, -1, -2, -3, F(1, 2), -F(1, 2)])
    b = (a[0] * k, a[1] * k)
    if any(F(x).denominator != 1 for x in b) or max(map(abs, b)) > 6 or math.hypot(*a) < 1.3 or math.hypot(*map(float, b)) < 1.3:
        return None
    b = (int(b[0]), int(b[1]))
    return ("На рисунке $\\vec b = k \\cdot \\vec a$. Найдите k.", ints(k, [-k, 1 / F(k), -1 / F(k), k + 1], r),
            f"Векторы {'направлены одинаково, k > 0' if k > 0 else 'направлены противоположно, k < 0'}. "
            f"Длина {B} — {n(abs(k))} длины {A}: k = {n(k)}.", cells(r, {"a": a, "b": b}))


@vectors("vec-relation", "4.7.1", 40, "theory")
def _(r):
    a = r.choice([(2, 1), (1, 2), (3, 1), (1, 3), (2, 2), (3, 0), (0, 3), (3, 2), (2, 3)])
    a = (a[0] * r.choice([1, -1]), a[1] * r.choice([1, -1]))
    what = r.choice(["равен", "противоположен", "перпендикулярен"])
    good = {"равен": a, "противоположен": (-a[0], -a[1]), "перпендикулярен": (-a[1], a[0])}[what]
    pool = [a, (-a[0], -a[1]), (a[0], -a[1]), (-a[0], a[1]), (a[1], a[0]), (a[0] + 1, a[1]), (-a[1], a[0]), (a[1], -a[0])]

    def fits(x):
        if what == "перпендикулярен":
            return x[0] * a[0] + x[1] * a[1] == 0
        return x == good

    wrong = [x for x in dict.fromkeys(pool) if not fits(x) and x != (0, 0)]
    wrong = r.sample(wrong, 2)
    names = ["b", "c", "d"]
    r.shuffle(names)
    vecs = {"a": a, **dict(sorted(zip(names, [good, *wrong])))}
    tex = lambda x: f"$\\vec {x}$"   # noqa: E731
    why = {"равен": "У равных векторов одинаковы и длина, и направление.", "противоположен": "Противоположный вектор той же длины, но направлен в другую сторону.",
           "перпендикулярен": "Скалярное произведение перпендикулярных векторов равно нулю."}[what]
    dat = {"равен": f"равен вектору {A}", "противоположен": f"противоположен вектору {A}", "перпендикулярен": f"перпендикулярен вектору {A}"}[what]
    coords = ", ".join(f"{tex(k)} = {pt(*x)}" for k, x in vecs.items())
    return f"Какой вектор {dat}?", [tex(names[0]), tex(names[1]), tex(names[2])], f"{why} {coords}.", cells(r, vecs)


@vectors("vec-decompose", "4.7.3", 40)
def _(r):
    a, b = some(r, 2, 0), some(r, 2, 0)
    det = a[0] * b[1] - a[1] * b[0]
    x, y = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, 3, -1, -2])
    c = (x * a[0] + y * b[0], x * a[1] + y * b[1])
    if det == 0 or max(map(abs, c)) > 5 or math.hypot(*c) < 1.5:
        return None
    return ("Вектор $\\vec c = x \\cdot \\vec a + y \\cdot \\vec b$. Найдите x + y.", ints(x + y, [x - y, x * y, -(x + y), x + y + 1, x + y - 1], r),
            f"{A} = {pt(*a)}, {B} = {pt(*b)}, {C} = {pt(*c)}. Подходят x = {n(x)}, y = {n(y)}, сумма {n(x + y)}.", cells(r, {"a": a, "b": b, "c": c}))


@vectors("vec-dot-grid", "4.7.4", 60)
def _(r):
    a, b = some(r), some(r)
    if a == b:
        return None
    s = a[0] * b[0] + a[1] * b[1]
    return ("Сторона клетки равна 1. Найдите скалярное произведение $\\vec a \\cdot \\vec b$.",
            ints(s, [-s, a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0], a[0] + b[0] + a[1] + b[1]], r),
            f"{A} = {pt(*a)}, {B} = {pt(*b)}. Произведение: {n(a[0])} · {minus(b[0])} + {minus(a[1])} · {minus(b[1])} = {n(s)}.",
            cells(r, {"a": a, "b": b}))


@vectors("vec-angle-grid", "4.7.4", 50)
def _(r):
    a, b = some(r), some(r)
    c = (a[0] * b[0] + a[1] * b[1]) / math.hypot(*a) / math.hypot(*b)
    w = math.degrees(math.acos(max(-1, min(1, c))))
    if round(w) not in (45, 90, 135) or abs(w - round(w)) > 1e-6:
        return None
    w = round(w)
    return (f"Найдите угол между векторами {A} и {B}.", [f"{w}°", *r.sample([f"{x}°" for x in (30, 45, 60, 90, 120, 135) if x != w], 3)],
            f"{A} = {pt(*a)}, {B} = {pt(*b)}. "
            + ("Скалярное произведение равно 0, векторы перпендикулярны." if w == 90 else
               f"$\\cos\\varphi = \\dfrac{{\\vec a \\cdot \\vec b}}{{|\\vec a| \\cdot |\\vec b|}} = {'-' if w > 90 else ''}\\dfrac{{\\sqrt2}}{{2}}$, угол {w}°."),
            cells(r, {"a": a, "b": b}, same_start=True))


@vectors("vec-cos-grid", "4.7.4", 40)
def _(r):
    a, b = r.choice([(3, 4), (4, 3), (4, 0), (0, 4), (3, 0), (0, 3)]), r.choice([(3, 4), (4, 3), (4, 0), (0, 4), (3, 0), (0, 3)])
    a = (a[0] * r.choice([1, -1]), a[1] * r.choice([1, -1]))
    b = (b[0] * r.choice([1, -1]), b[1] * r.choice([1, -1]))
    s, L = a[0] * b[0] + a[1] * b[1], round(math.hypot(*a) * math.hypot(*b))
    c = F(s, L)
    if c in (0, 1, -1):
        return None
    other = F(4, 5) if abs(c) == F(3, 5) else F(3, 5)
    return (f"Найдите косинус угла между векторами {A} и {B}.", [n(c), *r.sample([n(x) for x in dict.fromkeys((-c, other, -other, F(1, 2))) if x != c], 3)],
            f"{A} = {pt(*a)}, {B} = {pt(*b)}. $\\vec a \\cdot \\vec b$ = {n(s)}, произведение длин {L}: косинус {n(s)} : {L} = {n(c)}.",
            cells(r, {"a": a, "b": b}, same_start=True))


# ====================================== координатная плоскость ======================================

@vectors("vec-points", "4.7.3", 60)
def _(r):
    p, q = (r.randint(-4, 4), r.randint(-3, 3)), (r.randint(-4, 4), r.randint(-3, 3))
    d = (q[0] - p[0], q[1] - p[1])
    L = math.hypot(*d)
    if L < 2.5 or 0 in p or 0 in q:
        return None
    # подписи точек — на продолжении вектора; прямая не проходит через подписи осей
    f = Figure(width=310, height=260, pad=14)
    f.grid(-5, -4, 5, 4)
    axes(f, -5, 5, -4, 4)
    f.arrow(p, q)
    for name, o, s in (("A", p, -1), ("B", q, 1)):
        at = (o[0] + s * d[0] / L * 0.6, o[1] + s * d[1] / L * 0.6)
        if min(abs(at[0]), abs(at[1])) < 0.42 or abs(at[1]) > 3.6 or abs(at[0]) > 4.6 or (abs(at[0] - 1) < 0.5 and -0.9 < at[1] < 0) or (abs(at[1] - 1) < 0.5 and -0.8 < at[0] < 0):
            return None
        f.text(at, name, 18, True)
    f.items.append(("dot", p))
    whole = math.isqrt(d[0] ** 2 + d[1] ** 2)
    if whole ** 2 == d[0] ** 2 + d[1] ** 2 and r.random() < 0.7:
        return (f"Найдите длину вектора {v('AB')}.", ints(whole, [abs(d[0]) + abs(d[1]), whole ** 2, whole + 1, whole + 2], r),
                f"A{pt(*p)}, B{pt(*q)}, {v('AB')} = {pt(*d)}. Длина √({minus(d[0])}² + {minus(d[1])}²) = {whole}.", f.svg())
    return (f"Найдите координаты вектора {v('AB')}.", pairs(d, [(-d[0], -d[1]), (p[0] + q[0], p[1] + q[1]), (d[1], d[0]), (d[0], -d[1])], r),
            f"Из координат конца вычитаем координаты начала: B{pt(*q)}, A{pt(*p)}, {v('AB')} = {pt(*d)}.", f.svg())


# ====================================== в фигурах ======================================

def pic(r, right, wrong):
    pool = [w for w in dict.fromkeys(wrong) if w != right]
    r.shuffle(pool)
    return [v(right), *[v(w) for w in pool[:3]]]


@vectors("vec-triangle-rule", "4.7.2", 40, "theory")
def _(r):
    t = dict(A=(0, 0), B=(r.uniform(1.5, 2.2), 0), C=(r.uniform(0.4, 1.4), r.uniform(1.0, 1.4)))
    x, y, z = r.sample("ABC", 3)
    d = Draw(r, t)
    drawn = {x + y, y + z, x + z}
    if r.random() < 0.5:
        d.vec(x + y, y + z).seg(x, z)
        return (f"Чему равна сумма {v(x + y)} + {v(y + z)}?", pic(r, x + z, [z + x, z + y, y + x]),
                f"Правило треугольника: конец первого вектора — начало второго, сумма идёт из начала первого в конец второго: {v(x + z)}.", d)
    assert drawn
    d.vec(x + y, x + z).seg(y, z)
    return (f"Чему равна разность {v(x + y)} − {v(x + z)}?", pic(r, z + y, [y + z, x + z, z + x]),
            f"Разность векторов с общим началом идёт из конца вычитаемого в конец уменьшаемого: {v(z + y)}.", d)


@vectors("vec-parallelogram", "4.7.2", 50, "theory")
def _(r):
    al = r.randrange(52, 76)
    a, b = r.uniform(1.6, 2.0), 1.1
    Bp = polar((0, 0), b, al)
    t = dict(A=(0, 0), B=Bp, C=(Bp[0] + a, Bp[1]), D=(a, 0))
    ring = "ABCD"
    i = r.randrange(4)
    x, y, z, w = (ring[(i + k) % 4] for k in range(4))    # x — общее начало, y и w — соседи, z — напротив
    q = r.randrange(3)
    if q == 0:
        d = Draw(r, t).poly(ring).vec(x + y, x + w)
        return (f"ABCD — параллелограмм. Чему равна сумма {v(x + y)} + {v(x + w)}?", pic(r, x + z, [z + x, y + w, w + y]),
                f"Правило параллелограмма: сумма — диагональ из общего начала, {v(x + z)}.", d)
    if q == 1:
        d = Draw(r, t).poly(ring).vec(x + y, x + w)
        return (f"ABCD — параллелограмм. Чему равна разность {v(x + y)} − {v(x + w)}?", pic(r, w + y, [y + w, x + z, z + x]),
                f"Разность идёт из конца вычитаемого в конец уменьшаемого: {v(w + y)}.", d)
    d = Draw(r, t).poly(ring).vec(x + y)
    return (f"ABCD — параллелограмм. Какой вектор равен {v(x + y)}?", pic(r, w + z, [z + w, y + z, w + x]),
            f"Противоположные стороны равны и параллельны, направление то же: {v(w + z)}.", d)


@vectors("vec-sum-in-figure", "4.7.2", 50)
def _(r):
    a, b, c = r.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (12, 16, 20)])
    if r.random() < 0.5:
        a, b = b, a
    kind = r.randrange(3)
    if kind == 0:
        if not 0.38 < a / b < 1.4:
            return None
        plus = r.random() < 0.5
        d = Draw(r, dict(A=(0, 0), B=(0, a), C=(b, a), D=(b, 0))).poly("ABCD").vec("AB", "AD").len("A", "B", a).len("A", "D", b)
        q = f"{v('AB')} {'+' if plus else '−'} {v('AD')}"
        d.ok(d.dist("A", "C"), c)
        return (f"ABCD — прямоугольник, AB = {a}, AD = {b}. Найдите длину вектора {q}.", ints(c, [a + b, abs(a - b), c + 2, a * b], r),
                f"Это вектор {v('AC' if plus else 'DB')}, диагональ прямоугольника: √({a}² + {b}²) = {c}.", d)
    if kind == 1:
        s = r.randint(2, 15)
        d = Draw(r, dict(A=(0, 0), B=(s, 0), C=(s / 2, s * math.sqrt(3) / 2))).poly("ABC").vec("AB", "AC").len("A", "B", s)
        if r.random() < 0.5:
            d.ok(d.dist("C", "B"), s)
            return (f"ABC — равносторонний треугольник, AB = {s}. Найдите длину вектора {v('AB')} − {v('AC')}.", [n(s), n(2 * s), f"{s}√3", "0"],
                    f"Разность — вектор {v('CB')}, его длина равна стороне: {s}.", d)
        d.ok(math.dist((0, 0), (1.5 * s, s * math.sqrt(3) / 2)), s * math.sqrt(3))
        return (f"ABC — равносторонний треугольник, AB = {s}. Найдите длину вектора {v('AB')} + {v('AC')}.", [f"{s}√3", n(2 * s), n(s), f"{s}√2"],
                f"Сумма — две медианы из A: 2 · {s}√3/2 = {s}√3.", d)
    p, q, s = min(a, b), max(a, b), c
    if q / p > 2:
        return None
    d = Draw(r, dict(A=(-q, 0), B=(0, p), C=(q, 0), D=(0, -p), O=(0, 0))).poly("ABCD").segs("AC", "BD").vec("AO", "BO")
    d.ok(math.dist((0, 0), (q, -p)), s)
    return (f"Диагонали ромба ABCD равны AC = {2 * q} и BD = {2 * p}. Найдите длину вектора {v('AO')} + {v('BO')}.", ints(s, [p + q, 2 * s, 2 * q, abs(q - p)], r),
            f"Диагонали перпендикулярны, AO = {q}, BO = {p}. Длина суммы √({q}² + {p}²) = {s}.", d)


@vectors("vec-median", "4.7.2", 24, "theory")
def _(r):
    t = dict(A=(0, 0), B=(r.uniform(1.6, 2.2), 0), C=(r.uniform(0.5, 1.3), r.uniform(1.1, 1.4)))
    x, y, z = r.sample("ABC", 3)
    t["M"] = mid(t[y], t[z])
    d = Draw(r, t).poly("ABC").vec(x + "M").tick(y, "M").tick("M", z)
    a, b = f"\\overrightarrow{{{x}{y}}}", f"\\overrightarrow{{{x}{z}}}"
    return (f"M — середина {''.join(sorted(y + z))}. Чему равен {v(x + 'M')}?",
            [f"$\\dfrac{{1}}{{2}}({a} + {b})$", f"$\\dfrac{{1}}{{2}}({a} - {b})$", f"${a} + {b}$", f"$\\dfrac{{1}}{{3}}({a} + {b})$"],
            f"{v(x + y)} + {v(x + z)} — диагональ параллелограмма, медиана — её половина.", d)


@vectors("vec-dot-in-figure", "4.7.4", 50)
def _(r):
    kind = r.randrange(4)
    if kind == 0:
        s = 2 * r.randint(1, 7)
        d = Draw(r, dict(A=(0, 0), B=(s, 0), C=(s / 2, s * math.sqrt(3) / 2))).poly("ABC").vec("AB", "AC").len("A", "B", s)
        x = s * s // 2
        return (f"ABC — равносторонний треугольник, AB = {s}. Найдите {v('AB')} · {v('AC')}.", ints(x, [s * s, F(x, 2), 2 * s], r),
                f"Угол между векторами 60°: {s} · {s} · 1/2 = {x}.", d)
    if kind == 1:
        s = r.randint(2, 12)
        d = Draw(r, dict(A=(0, 0), B=(0, s), C=(s, s), D=(s, 0))).poly("ABCD").vec("AB", "AC").len("A", "D", s)
        return (f"ABCD — квадрат со стороной {s}. Найдите {v('AB')} · {v('AC')}.", ints(s * s, [0, 2 * s * s, F(s * s, 2), 2 * s], r),
                f"AC = {s}√2, угол 45°: {s} · {s}√2 · √2/2 = {s * s}.", d)
    if kind == 2:
        a, b, c = r.choice([(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (12, 9, 15)])
        d = Draw(r, dict(C=(0, 0), A=(a, 0), B=(0, b)), size=(2.4, 2.1)).poly("ABC").right("C", "A", "B").vec("AC", "AB").len("A", "C", a).len("A", "B", c)
        return (f"∠C = 90°, AC = {a}, AB = {c}. Найдите {v('AC')} · {v('AB')}.", ints(a * a, [a * c, 0, b * b, a * b], r),
                f"cos A = AC : AB, поэтому произведение равно AC² = {a}² = {a * a}.", d)
    p, q, w = r.randint(2, 10), r.randint(3, 12), r.choice([60, 120])
    if p * q % 2 or not 0.45 < p / q < 1.6:
        return None
    d = Draw(r, dict(A=(0, 0), B=(q, 0), C=polar((0, 0), p, w))).poly("ABC").vec("AB", "AC").len("A", "B", q).len("A", "C", p).ang("B", "A", "C", f"{w}°")
    x = p * q // 2 * (1 if w == 60 else -1)
    return (f"Найдите {v('AB')} · {v('AC')}.", ints(x, [-x, p * q, -p * q, p + q], r),
            f"Произведение длин на косинус угла: {q} · {p} · cos {w}° = {n(x)}.", d)
