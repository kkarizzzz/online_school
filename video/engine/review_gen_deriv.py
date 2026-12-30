"""№8 ЕГЭ «Производная и первообразная» по графику: короткие вопросы в формулировках экзамена.

График — сплайн через узлы сетки: экстремумы функции или нули производной стоят в целых точках, поэтому ответ
известен точно. Рядом с кривой подписано, что изображено: y = f(x), y = f′(x) или y = F(x).
"""
from fractions import Fraction as F

import review_draw  # noqa: F401 — добавляет путь к app
from review_gen import dec, gen
from review_gen_graphs import co, numbers, plus, show
from review_gen_plane import opts, say

from app.bankgen.figures import Figure, axes, hermite, sample_curve

X, Y = 6, 5          # полуразмеры окна в клетках
E = 5                # график определён на (−E; E)
ON = f"определённой на интервале (−{E}; {E})"
WORDS = {3: "три точки", 4: "четыре точки", 5: "пять точек", 6: "шесть точек", 7: "семь точек", 8: "восемь точек"}


def deriv(name, lesson, count=50, kind="calc"):
    def wrap(fn):
        @gen(name, lesson, count=count, kind=kind)
        def make(r):
            got = fn(r)
            return (*got[:3], got[3].svg()) if got else (None, [], "")
        return fn
    return wrap


# ------------------------------ кривые ------------------------------

def gaps(r, n, lo=-E + 1, hi=E - 1):
    xs = sorted(r.sample(range(lo, hi + 1), n))
    return None if any(b - a < 2 for a, b in zip(xs, xs[1:])) else xs


def wavy(r, n):
    """Функция с n экстремумами в целых точках: (узлы, экстремумы, знаки производной на промежутках)"""
    xs = gaps(r, n)
    if xs is None:
        return None
    up = r.choice([1, -1])
    ys = [r.randint(1, 4) if (i % 2 == 0) == (up > 0) else r.randint(-4, 0) for i in range(n)]
    if any(abs(a - b) < 2 for a, b in zip(ys, ys[1:])):
        return None
    signs = [up * (-1) ** i for i in range(n + 1)]
    y0, y1 = ys[0] - signs[0] * r.randint(1, 3), ys[-1] + signs[-1] * r.randint(1, 3)
    if max(abs(y0), abs(y1)) > 4:
        return None
    s0, s1 = (ys[0] - y0) / (xs[0] + E), (y1 - ys[-1]) / (E - xs[-1])
    return [(-E, y0, s0)] + [(x, y, 0.0) for x, y in zip(xs, ys)] + [(E, y1, s1)], xs, signs


def slopes(r, n):
    """Производная с n нулями в целых точках: (узлы, нули, знаки на промежутках)"""
    zs = gaps(r, n)
    if zs is None:
        return None
    s = r.choice([1, -1])
    signs = [s * (-1) ** i for i in range(n + 1)]
    pts = [-E, *zs, E]
    tops = [((a + b) / 2, sg * r.choice([1.5, 2, 2.5, 3, 3.5])) for a, b, sg in zip(pts, pts[1:], signs)]
    knots = [(x, y, 0.0) for x, y in tops]
    for i, z in enumerate(zs):
        k = min(1.6, *(2 * abs(y) / abs(x - z) for x, y in tops[i:i + 2]))
        knots.append((z, 0.0, signs[i + 1] * k))
    knots += [(-E, tops[0][1] * 0.55, 0.0), (E, tops[-1][1] * 0.55, 0.0)]
    return sorted(knots), zs, signs


def between(edges, signs, x):
    """Знак на промежутке, где лежит x"""
    return signs[sum(e < x for e in edges)]


# ------------------------------ рисунок ------------------------------

def free_corner(f, fn, x0, x1, y0, y1, text):
    """Подпись кривой — там, где до неё дальше всего"""
    pts = sample_curve(fn, x0, x1, 200)
    half = 0.14 * len(text)
    spots = [(x, y) for y in (Y - 0.45, -Y + 0.45, Y - 1.4, -Y + 1.4) for x in (-X + half + 0.2, X - half - 0.2, -2.6, 2.8)]
    room = lambda p: min(max(abs(a - p[0]) - half, 0) + abs(b - p[1]) if abs(a - p[0]) > half else abs(b - p[1]) for a, b in pts)   # noqa: E731
    f.text(max(spots, key=lambda p: min(room(p), 1.5)), text, 16, True)


def plot(knots, name, marks=(), dots=()):
    fn = hermite(knots)
    f = Figure(width=330, height=290, pad=12)
    axes(f, -X, X, -Y, Y, ticks=not marks)
    if marks:
        f.text((-0.3, -0.45), "0", 14)
    f.curve(sample_curve(fn, -E, E, 300), ylim=(-Y, Y))
    for i, x in enumerate(marks, 1):
        y = fn(x)
        f.items.append(("seg", (x, 0), (x, y), True, 0.9))
        f.items.append(("seg", (x, -0.13), (x, 0.13), False, 1.6))
        f.text((x, 0.5 if y < 0 else -0.5), f"x<tspan baseline-shift='sub' font-size='11'>{i}</tspan>", 15, True)
    for p in dots:
        f.items.append(("dot", p))
    free_corner(f, fn, -E, E, -Y, Y, f"y = {name}")
    return f


DF = "f ′(x)"


def pick_marks(r, edges, n):
    """Точки для подписи x₁…: не ближе 0,5 к границам промежутков и 1 друг к другу"""
    cand = [i / 2 for i in range(-2 * E + 1, 2 * E) if i and all(abs(i / 2 - e) >= 0.5 for e in edges) and abs(i) > 1]
    xs = sorted(r.sample(cand, min(n, len(cand))))
    return xs if len(xs) == n and all(b - a >= 1 for a, b in zip(xs, xs[1:])) else None


def sub(i) -> str:
    return "x" + "₁₂₃₄₅₆₇₈"[i]


def count_opts(right, r, *typical):
    return opts(right, [t for t in typical if t != right], r)


def nodes(got):
    """Отметки в экстремумах или нулях: абсциссы читаются без догадок"""
    fn = hermite(got[0])
    return [(x, fn(x)) for x in got[1]]


def ints(right, wrong, r):
    return numbers(right, wrong, r)


def iv(a, b) -> str:
    return f"({dec(F(a))}; {dec(F(b))})"


# ------------------------------ 3.7.1–3.7.2 касательная ------------------------------

def touching(r, k, x0, y0, marks, a=None):
    """Кривая, которую прямая с наклоном k касается в (x0, y0), и сама прямая"""
    a = a or r.choice([-0.35, -0.25, 0.25, 0.35])
    line = lambda x: y0 + k * (x - x0)   # noqa: E731
    f = Figure(width=330, height=290, pad=12)
    axes(f, -X, X, -Y, Y)
    f.curve(sample_curve(lambda x: line(x) + a * (x - x0) ** 2, -X, X, 400), ylim=(-Y, Y))
    f.curve(sample_curve(line, -X, X, 300), width=1.4, ylim=(-Y, Y))
    f.items.append(("seg", (x0, 0), (x0, y0), True, 1.0))
    if abs(y0) > 0.6 and min(abs(x0), abs(x0 - 1)) > 0.6:
        f.text((x0, -0.5 if y0 > 0 else 0.5), "x<tspan baseline-shift='sub' font-size='11'>0</tspan>", 15, True)
    else:
        return None
    for p in marks:
        f.items.append(("dot", p))
    return f


@deriv("dv-tangent-origin", "3.7.1", 50)
def _(r):
    x0, y0 = r.choice([-4, -3, -2, 2, 3, 4]), r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    k = F(y0, x0)
    if k.denominator == 3:
        return None
    f = touching(r, float(k), x0, y0, [(0, 0), (x0, y0)])
    if f is None:
        return None
    return ("На рисунке график функции y = f(x) и касательная к нему в точке x₀. Касательная проходит через начало координат. Найдите f′(x₀).", ints(k, [-k, 1 / k, y0, x0], r),
            f"f′(x₀) — угловой коэффициент касательной. Она проходит через (0; 0) и ({dec(F(x0))}; {dec(F(y0))}): k = {show(k)}.", f)


@deriv("dv-tangent-equation", "3.7.2", 60, "theory")
def _(r):
    k, b = r.choice([F(1), F(-1), F(2), F(-2), F(1, 2), F(-1, 2), F(3), F(-3)]), r.randint(-3, 3)
    xs = [x for x in range(-4, 5) if (k * x + b).denominator == 1 and abs(k * x + b) <= 4]
    if len(xs) < 3 or b == 0:
        return None
    x0 = r.choice(xs)
    p = [(x, float(k * x + b)) for x in (0, r.choice([x for x in xs if x]))]
    f = touching(r, float(k), x0, float(k * x0 + b), p)
    if f is None:
        return None
    e = lambda k, b: f"$y = {co(k, 'x')}{plus(F(b))}$"   # noqa: E731
    q = (p[1][0], int(p[1][1]))
    if r.random() < 0.5:
        return ("Какое уравнение у касательной на рисунке?", say(e(k, b), [e(-k, b), e(k, -b), e(k, b + 1), e(k + 1 if k != -1 else k - 1, b)], r),
                f"Касательная пересекает ось y в точке (0; {dec(F(b))}) и проходит через ({dec(F(q[0]))}; {dec(F(q[1]))}): k = {show(k)}, b = {dec(F(b))}.", f)
    return (f"Прямая {e(k, b)} — касательная к графику функции y = f(x) в точке x₀. Найдите f′(x₀).", ints(k, [-k, b, 1 / k, k + 1], r),
            f"Производная в точке касания равна угловому коэффициенту касательной: f′(x₀) = {show(k)}.", f)


@deriv("dv-horizontal-tangent", "3.7.1", 50)
def _(r):
    n = r.randint(1, 4)
    got = wavy(r, n)
    if not got:
        return None
    c = r.choice([-6, 6, 7, 8, 10, 12, -8, 15, 20])
    return (f"На рисунке график функции y = f(x), {ON}. В скольких точках касательная к графику параллельна прямой y = {dec(F(c))}?", count_opts(n, r, n + 1, n - 1, n + 2),
            f"Прямая y = {dec(F(c))} горизонтальна. Горизонтальная касательная — в точках максимума и минимума, их {n}.", plot(got[0], "f(x)"))


@deriv("dv-parallel-tangent", "3.7.1", 50)
def _(r):
    got = slopes(r, r.randint(1, 3))
    if not got:
        return None
    k, b = r.choice([-2, -1, 1, 2]), r.choice([-7, -5, -3, 2, 4, 6, 8, 11])
    fn = hermite(got[0])
    vals = [y for _, y in sample_curve(fn, -E, E, 1000)]
    cross = lambda c: sum((u < c) != (w < c) for u, w in zip(vals, vals[1:]))   # noqa: E731
    n = cross(k)
    if n == 0 or cross(k - 0.35) != n or cross(k + 0.35) != n:
        return None
    return (f"На рисунке график производной y = f′(x). В скольких точках касательная к графику функции f(x) параллельна прямой $y = {co(k, 'x')}{plus(F(b))}$ или совпадает с ней?",
            count_opts(n, r, len(got[1]), n + 1, n - 1, n + 2), f"Угловой коэффициент прямой {dec(F(k))}, значит, нужно f′(x) = {dec(F(k))}. График производной проходит через этот уровень {n} раз{'а' if 2 <= n <= 4 else ''}.", plot(got[0], DF))


# ------------------------------ 3.7.3 функция и производная ------------------------------

def list_marks(ids) -> str:
    return ", ".join(sub(i) for i in ids)


def marked(kind, graph, name, lesson, count, ask, sign_text, why):
    """В скольких отмеченных точках …: graph — wavy (рисунок функции) или slopes (рисунок производной)"""
    @deriv(name, lesson, count)
    def _(r):
        got = graph(r, r.randint(2, 4))
        n = r.randint(5, 8)
        xs = got and pick_marks(r, got[1], n)
        if not xs:
            return None
        want = r.choice([1, -1])
        good = [i for i, x in enumerate(xs) if between(got[1], got[2], x) == want]
        k = len(good)
        if not k:
            return None
        return (ask.format(points=WORDS[n], what=sign_text[want]), count_opts(k, r, n - k, k + 1, k - 1, k + 2),
                f"{why[want]} Это {'точка' if k == 1 else 'точки'} {list_marks(good)}, всего {k}.", plot(got[0], kind, xs))


marked("f(x)", wavy, "dv-marked-function", "3.7.3", 70,
          "На рисунке график функции y = f(x). На оси x отмечены {points}. В скольких из них производная f′(x) {what}?", {1: "положительна", -1: "отрицательна"},
          {1: "Производная положительна там, где функция возрастает.", -1: "Производная отрицательна там, где функция убывает."})
marked(DF, slopes, "dv-marked-derivative", "3.7.3", 70,
          "На рисунке график производной y = f′(x). На оси x отмечены {points}. Сколько из них лежит на промежутках {what} функции f(x)?", {1: "возрастания", -1: "убывания"},
          {1: "Функция возрастает там, где график производной выше оси x.", -1: "Функция убывает там, где график производной ниже оси x."})
marked("F(x)", wavy, "dv-marked-primitive", "3.8.4", 60,
          "На рисунке график функции y = F(x) — одной из первообразных функции f(x). На оси x отмечены {points}. В скольких из них f(x) {what}?", {1: "положительна", -1: "отрицательна"},
          {1: "f(x) = F′(x), она положительна там, где F возрастает.", -1: "f(x) = F′(x), она отрицательна там, где F убывает."})


@deriv("dv-integer-points", "3.7.3", 60)
def _(r):
    got = wavy(r, r.randint(1, 3))
    if not got:
        return None
    want = r.choice([1, -1])
    good = [x for x in range(-E + 1, E) if x not in got[1] and between(got[1], got[2], x) == want]
    n = len(good)
    if not 1 <= n <= 6:
        return None
    return (f"На рисунке график функции y = f(x), {ON}. В скольких целых точках производная f′(x) {'положительна' if want > 0 else 'отрицательна'}?", count_opts(n, r, 9 - n - len(got[1]), n + 1, n - 1, n + 2),
            f"Функция {'возрастает' if want > 0 else 'убывает'} в целых точках {', '.join(dec(F(x)) for x in good)} — их {n}. В точках максимума и минимума производная равна нулю.", plot(got[0], "f(x)", dots=[(x, hermite(got[0])(x)) for x in range(-E + 1, E)]))


@deriv("dv-steepest", "3.7.3", 60)
def _(r):
    got = wavy(r, r.randint(2, 4))
    if not got:
        return None
    fn = hermite(got[0])
    cand = [i / 2 for i in range(-2 * E + 1, 2 * E) if abs(i) > 1]
    xs = sorted(r.sample(cand, 4))
    if any(b - a < 1 for a, b in zip(xs, xs[1:])):
        return None
    d = [(fn(x + 1e-4) - fn(x - 1e-4)) / 2e-4 for x in xs]
    big = r.random() < 0.5
    order = sorted(range(4), key=lambda i: -d[i] if big else d[i])
    if abs(d[order[0]] - d[order[1]]) < 0.8 or (d[order[0]] > 0.3) != big or abs(d[order[0]]) < 0.3:
        return None
    if sum((v > 0.2) == big and abs(v) > 0.2 for v in d) > 2:
        return None
    return (f"На рисунке график функции y = f(x). На оси x отмечены четыре точки. В какой из них значение производной {'наибольшее' if big else 'наименьшее'}?", say(sub(order[0]), [sub(i) for i in range(4)], r),
            f"Наибольшая производная там, где функция возрастает круче всего: {sub(order[0])}." if big else f"Наименьшая производная — отрицательная, там, где функция убывает круче всего: {sub(order[0])}.", plot(got[0], "f(x)", xs))


@deriv("dv-largest-value", "3.7.3", 70)
def _(r):
    got = slopes(r, r.randint(1, 3))
    if not got:
        return None
    pts = [-E, *got[1], E]
    i = r.randrange(len(pts) - 1)
    a, b = pts[i] + (i == 0), pts[i + 1] - (i == len(pts) - 2)
    if b - a < 3:
        return None
    if r.random() < 0.5:
        a, b = (a, b - 1) if r.random() < 0.5 else (a + 1, b)
    if b - a < 2:
        return None
    s, big = got[2][i], r.random() < 0.5
    right = b if (s > 0) == big else a
    return (f"На рисунке график производной y = f′(x). В какой точке отрезка [{dec(F(a))}; {dec(F(b))}] функция f(x) принимает {'наибольшее' if big else 'наименьшее'} значение?",
            ints(right, [a + b - right, a + 1, b - 1, 0], r),
            f"На этом отрезке график производной {'выше' if s > 0 else 'ниже'} оси x, функция {'возрастает' if s > 0 else 'убывает'}. {'Наибольшее' if big else 'Наименьшее'} значение — {'в правом' if right == b else 'в левом'} конце, x = {dec(F(right))}.", plot(got[0], DF, dots=nodes(got)))


@deriv("dv-interval", "3.7.3", 70, "theory")
def _(r):
    df = r.random() < 0.6
    got = (slopes if df else wavy)(r, r.randint(2, 3))
    if not got:
        return None
    pts = [-E, *got[1], E]
    i = r.randrange(len(pts) - 1)
    s = got[2][i]
    right = iv(pts[i], pts[i + 1])
    wrong = [iv(pts[j], pts[j + 1]) for j in range(len(pts) - 1) if got[2][j] != s]
    wrong += [iv(pts[j], pts[j + 2]) for j in range(len(pts) - 2)]
    if df:
        return (f"На рисунке график производной y = f′(x). На каком промежутке функция f(x) {'возрастает' if s > 0 else 'убывает'}?", say(right, wrong, r),
                f"Функция {'возрастает' if s > 0 else 'убывает'}, когда f′(x) {'> 0: график производной выше' if s > 0 else '< 0: график производной ниже'} оси x.", plot(got[0], DF, dots=nodes(got)))
    return (f"На рисунке график функции y = f(x). На каком промежутке f′(x) {'>' if s > 0 else '<'} 0?", say(right, wrong, r),
            f"Производная {'положительна там, где функция возрастает' if s > 0 else 'отрицательна там, где функция убывает'}.", plot(got[0], "f(x)", dots=nodes(got)))


@deriv("dv-longest", "3.7.3", 50)
def _(r):
    got = slopes(r, r.randint(2, 4))
    if not got:
        return None
    s = r.choice([1, -1])
    pts = [-E, *got[1], E]
    parts = [(b - a, a, b) for a, b, g in zip(pts, pts[1:], got[2]) if g == s]
    if len(parts) < 2 or len({p[0] for p in parts}) != len(parts):
        return None
    n, a, b = max(parts)
    return (f"На рисунке график производной y = f′(x), {ON}. Найдите длину наибольшего промежутка {'возрастания' if s > 0 else 'убывания'} функции f(x).", count_opts(n, r, *[p[0] for p in parts], n + 1, n - 1, sum(p[0] for p in parts)),
            f"График производной {'выше' if s > 0 else 'ниже'} оси x на {' и '.join(iv(p[1], p[2]) for p in parts)}. Самый длинный промежуток {iv(a, b)}, его длина {n}.", plot(got[0], DF, dots=nodes(got)))


# ------------------------------ 3.7.4 экстремумы ------------------------------

@deriv("dv-extremum-point", "3.7.4", 90)
def _(r):
    df = r.random() < 0.6
    got = (slopes if df else wavy)(r, r.randint(1, 3))
    if not got:
        return None
    top = r.random() < 0.5
    good = [x for i, x in enumerate(got[1]) if (got[2][i] > 0) == top]
    if len(good) != 1:
        return None
    x = good[0]
    fn = hermite(got[0])
    word = "максимума" if top else "минимума"
    if df:
        return (f"На рисунке график производной y = f′(x), {ON}. Найдите точку {word} функции f(x).", ints(x, [*got[1], -x, x + 1, x - 1], r),
                f"В точке {word} производная меняет знак с {'«+» на «−»' if top else '«−» на «+»'}: x = {dec(F(x))}.", plot(got[0], DF, dots=nodes(got)))
    return (f"На рисунке график функции y = f(x), {ON}. Найдите точку {word} функции f(x).", ints(x, [*got[1], round(fn(x)), -x, x + 1], r),
            f"В точке {word} {'рост сменяется убыванием' if top else 'убывание сменяется ростом'}: x = {dec(F(x))}. Точка {word} — это значение x, а не y.", plot(got[0], "f(x)", dots=nodes(got)))


@deriv("dv-extremum-sum", "3.7.4", 50)
def _(r):
    n = r.randint(2, 4)
    got = wavy(r, n)
    if not got:
        return None
    s = sum(got[1])
    return (f"На рисунке график функции y = f(x), {ON}. Найдите сумму точек экстремума функции.", ints(s, [n, -s, s + got[1][0], s - 1, s + 1], r),
            f"Экстремумы в точках {', '.join(dec(F(x)) for x in got[1])}. Их сумма {dec(F(s))}.", plot(got[0], "f(x)", dots=nodes(got)))


@deriv("dv-extremum-segment", "3.7.4", 60)
def _(r):
    n = r.randint(2, 4)
    got = slopes(r, n)
    if not got:
        return None
    a, b = r.randint(-4, 0), r.randint(1, 4)
    if a in got[1] or b in got[1] or b - a < 4:
        return None
    k = sum(a < x < b for x in got[1])
    if not k:
        return None
    return (f"На рисунке график производной y = f′(x). Сколько точек экстремума у функции f(x) на отрезке [{dec(F(a))}; {dec(F(b))}]?", count_opts(k, r, n, k + 1, k - 1, k + 2),
            f"Экстремум там, где производная меняет знак. На отрезке это {'точка' if k == 1 else 'точки'} {', '.join(dec(F(x)) for x in got[1] if a < x < b)}.", plot(got[0], DF, dots=nodes(got)))


# ------------------------------ 3.8 физический смысл и первообразная ------------------------------

def quarter(xmax, ymax, fn, y_name, lines=None, dots=(), shade=None, marks=(), x_name="t"):
    """График в первой четверти: движение (ось t) или неотрицательная функция"""
    f = Figure(width=320, height=250, pad=12)
    if shade:
        f.items.append(("fill", shade))
    axes(f, 0, xmax, 0, ymax, ticks=not marks, y_name=y_name)
    f.items = [("text", i[1], x_name, *i[3:]) if i[0] == "text" and i[2] == "x" else i for i in f.items]
    f.extra_bounds.append((-0.7, -0.8))
    if marks:
        f.text((-0.3, -0.45), "0", 14)
    if lines:
        f.items.append(("curve", [tuple(map(float, p)) for p in lines], 2.2, False))
    else:
        f.curve(sample_curve(fn, 0, xmax, 300), ylim=(0, ymax))
    for i, x in enumerate(marks, 1):
        f.items.append(("seg", (x, 0), (x, fn(x)), True, 0.9))
        f.text((x, -0.5), f"{x_name}<tspan baseline-shift='sub' font-size='11'>{i}</tspan>", 15, True)
    for p in dots:
        f.items.append(("dot", p))
    return f


def way(r, n):
    """Координата точки: n остановок в целые моменты"""
    ts = gaps(r, n, 1, 7)
    if ts is None:
        return None
    up = r.choice([1, -1])
    xs = [r.randint(4, 5) if (i % 2 == 0) == (up > 0) else r.randint(1, 2) for i in range(n)]
    signs = [up * (-1) ** i for i in range(n + 1)]
    a, b = xs[0] - signs[0] * r.randint(1, 3), xs[-1] + signs[-1] * r.randint(1, 3)
    if not (0 <= a <= 6 and 0 <= b <= 6):
        return None
    return sorted([(0, a, (xs[0] - a) / ts[0]), (8, b, (b - xs[-1]) / (8 - ts[-1])), *((t, x, 0.0) for t, x in zip(ts, xs))]), ts, signs


@deriv("dv-stops", "3.8.1", 50)
def _(r):
    n = r.randint(1, 3)
    got = way(r, n)
    if not got:
        return None
    fig = quarter(8, 6, hermite(got[0]), "x")
    head = "Точка движется по прямой. На рисунке график её координаты x(t), время в секундах. "
    fig.items += [("dot", p) for p in nodes(got)]
    if n == 1:
        return head + "В какой момент времени скорость точки равна нулю?", ints(got[1][0], [round(hermite(got[0])(got[1][0])), got[1][0] + 1, got[1][0] - 1, 8], r), f"Скорость — производная координаты. Она равна нулю в вершине графика: t = {got[1][0]}.", fig
    return head + "Сколько раз скорость точки обращалась в ноль?", count_opts(n, r, n + 1, n - 1, n + 2), f"Скорость — производная координаты. Она равна нулю в точках максимума и минимума: t = {', '.join(map(str, got[1]))}.", fig


@deriv("dv-fastest", "3.8.1", 50)
def _(r):
    """Возрастающий путь, четыре момента"""
    ts = sorted(r.sample(range(1, 8), 3))
    ys = sorted(r.sample([i / 2 for i in range(1, 12)], 3))
    pts = [(0, 0), *zip(ts, ys), (8, 6)]
    sec = [(q[1] - p[1]) / (q[0] - p[0]) for p, q in zip(pts, pts[1:])]
    if min(sec) < 0.15:
        return None
    ks = [sec[0], *(2 * a * b / (a + b) for a, b in zip(sec, sec[1:])), sec[-1]]
    fn = hermite([(x, y, k) for (x, y), k in zip(pts, ks)])
    xs = [(p[0] + q[0]) / 2 for p, q in zip(pts, pts[1:])]
    d = [(fn(x + 1e-4) - fn(x - 1e-4)) / 2e-4 for x in xs]
    big = r.random() < 0.6
    order = sorted(range(4), key=lambda i: -d[i] if big else d[i])
    if min(b - a for a, b in zip(xs, xs[1:])) < 1 or (d[order[0]] < 1.6 * d[order[1]] if big else d[order[0]] * 1.8 > d[order[1]]):
        return None
    t = lambda i: "t" + "₁₂₃₄"[i]   # noqa: E731
    return (f"На рисунке график пути s(t) автомобиля. В какой из отмеченных моментов скорость была {'наибольшей' if big else 'наименьшей'}?", say(t(order[0]), [t(i) for i in range(4)], r),
            f"Скорость — производная пути. Она {'больше всего там, где график идёт круче всего' if big else 'меньше всего там, где график самый пологий'}: {t(order[0])}.", quarter(8, 6, fn, "s", marks=xs))


def broken(r, xmax=8, ymax=5):
    """Неотрицательная ломаная с узлами на сетке"""
    n = r.randint(1, 3)
    xs = [0, *sorted(r.sample(range(1, xmax), n)), xmax]
    ys = [r.randint(0, ymax) for _ in xs]
    if any(b - a < 2 for a, b in zip(xs, xs[1:])) or any(a == b == 0 for a, b in zip(ys, ys[1:])) or n > 1 and len({F(d - c, b - a) for a, b, c, d in zip(xs, xs[1:], ys, ys[1:])}) < n + 1:
        return None
    return list(zip(xs, ys))


def value_at(line, x):
    for (a, u), (b, w) in zip(line, line[1:]):
        if a <= x <= b:
            return u + F(w - u, b - a) * (x - a)


def under(line, a, b):
    """Площадь под ломаной на [a; b] и вершины закраски"""
    top = [(a, value_at(line, a)), *[p for p in line if a < p[0] < b], (b, value_at(line, b))]
    s = sum((q[0] - p[0]) * F(p[1] + q[1]) / 2 for p, q in zip(top, top[1:]))
    return s, [(float(x), float(y)) for x, y in [(a, 0), *top, (b, 0)]]


@deriv("dv-acceleration", "3.8.1", 50)
def _(r):
    line = broken(r)
    if not line:
        return None
    i = r.randrange(len(line) - 1)
    p, q = line[i], line[i + 1]
    k = F(q[1] - p[1], q[0] - p[0])
    if k.denominator not in (1, 2, 4, 5) or k == 0:
        return None
    t = r.choice([x for x in range(p[0] + 1, q[0])])
    return (f"На рисунке график скорости v(t) точки: t в секундах, v в м/с. Найдите ускорение точки в момент t = {t} (в м/с²).", ints(k, [-k, value_at(line, t), 1 / k, k + 1], r),
            f"Ускорение — производная скорости, наклон отрезка от ({p[0]}; {p[1]}) до ({q[0]}; {q[1]}): ({q[1]} − {p[1]}) : {q[0] - p[0]} = {show(k)}.", quarter(8, 5, None, "v", lines=line, dots=line))


@deriv("dv-area", "3.8.3", 90)
def _(r):
    line = broken(r)
    if not line:
        return None
    a = r.randint(0, 5)
    b = r.randint(a + 2, 8)
    if value_at(line, a).denominator != 1 or value_at(line, b).denominator != 1:
        return None
    s, shade = under(line, a, b)
    t = r.choice(["diff", "diff", "area", "next", "path"])
    if s.denominator not in (1, 2) or s < 2:
        return None
    if t == "path":
        a, (s, shade) = 0, under(line, 0, b)
        if s.denominator not in (1, 2):
            return None
        return (f"На рисунке график скорости v(t) точки: t в секундах, v в м/с. Какой путь в метрах прошла точка за первые {b} с?", opts(s, [2 * s, s + 1, s - 1, b * max(y for _, y in line)], r),
                f"Путь равен площади под графиком скорости. Закрашенная фигура имеет площадь {dec(s)}.", quarter(8, 5, None, "v", lines=line, shade=shade, dots=line))
    fig = quarter(8, 5, None, "y", lines=line, shade=shade, dots=line, x_name="x")
    if t == "area":
        return "Найдите площадь закрашенной фигуры под графиком функции y = f(x).", opts(s, [2 * s, s + 1, s - 1, s + 2], r), f"Делим фигуру на треугольники, прямоугольники и трапеции: S = {dec(s)}.", fig
    if t == "diff":
        return (f"На рисунке график функции y = f(x). F(x) — одна из её первообразных. Найдите F({b}) − F({a}).", opts(s, [value_at(line, b) - value_at(line, a), 2 * s, s + 1, s - 1, b - a], r),
                f"F({b}) − F({a}) — площадь закрашенной фигуры под графиком f(x). Она равна {dec(s)}.", fig)
    c = r.randint(1, 9)
    return (f"На рисунке график функции y = f(x), F(x) — её первообразная, F({a}) = {c}. Найдите F({b}).", opts(s + c, [s, abs(s - c), s + c + 1, s + c - 1], r),
            f"F({b}) = F({a}) + S, где S — площадь закрашенной фигуры: {c} + {dec(s)} = {dec(s + c)}.", fig)


@deriv("dv-primitive-zeros", "3.8.4", 60)
def _(r):
    n = r.randint(2, 4)
    got = wavy(r, n)
    if not got:
        return None
    a, b = r.randint(-4, 0), r.randint(1, 4)
    if a in got[1] or b in got[1] or b - a < 4:
        return None
    k = sum(a < x < b for x in got[1])
    if not k:
        return None
    return (f"На рисунке график функции y = F(x) — одной из первообразных функции f(x). Сколько решений имеет уравнение f(x) = 0 на отрезке [{dec(F(a))}; {dec(F(b))}]?", count_opts(k, r, n, k + 1, k - 1, k + 2),
            f"f(x) = F′(x), она равна нулю в точках экстремума F. На отрезке это x = {', '.join(dec(F(x)) for x in got[1] if a < x < b)}.", plot(got[0], "F(x)", dots=nodes(got)))


@deriv("dv-primitive-sign", "3.8.4", 40, "theory")
def _(r):
    got = wavy(r, r.randint(2, 3))
    if not got:
        return None
    pts = [-E, *got[1], E]
    i = r.randrange(len(pts) - 1)
    s = got[2][i]
    wrong = [iv(pts[j], pts[j + 1]) for j in range(len(pts) - 1) if got[2][j] != s] + [iv(pts[j], pts[j + 2]) for j in range(len(pts) - 2)]
    return (f"На рисунке график первообразной y = F(x) функции f(x). На каком промежутке f(x) {'>' if s > 0 else '<'} 0?", say(iv(pts[i], pts[i + 1]), wrong, r),
            f"f(x) = F′(x). Она {'положительна там, где F возрастает' if s > 0 else 'отрицательна там, где F убывает'}.", plot(got[0], "F(x)", dots=nodes(got)))
