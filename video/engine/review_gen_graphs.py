"""№11 ЕГЭ «Графики функций»: по точкам графика найти коэффициент, формулу, значение или точку пересечения.

Семейство (line, parabola, …) возвращает функцию с выбранными коэффициентами и узлы сетки, по которым она
восстанавливается однозначно; рисунок строится по этой же функции. Из каждого семейства получается несколько
шаблонов: найти каждый коэффициент, значение, формулу. Темы 3.2–3.4 в программе без номера ЕГЭ, поэтому номер (11)
указан у самих шаблонов.
"""
import math
from dataclasses import dataclass, field
from fractions import Fraction as F
from typing import Callable

import review_draw  # noqa: F401 — добавляет путь к app
from review_gen import dec, gen

from app.bankgen.figures import Figure, axes, sample_curve

N = 5            # полуширина окна в клетках
H = F(1, 2)
T = F(1, 3)


# ------------------------------ запись чисел и формул ------------------------------

def finite(x) -> bool:
    d = F(x).denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1


def tn(x) -> str:
    """Число в TeX"""
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    if finite(x) and x.denominator <= 20:
        return dec(x).replace("−", "-").replace(",", "{,}")
    return f"{'-' if x < 0 else ''}\\dfrac{{{abs(x.numerator)}}}{{{x.denominator}}}"


def show(x) -> str:
    """Число вариантом ответа"""
    x = F(x)
    return dec(x) if finite(x) else f"${tn(x)}$"


def pt(p) -> str:
    return f"({dec(F(p[0]))}; {dec(F(p[1]))})"


def co(k, tail) -> str:
    """Коэффициент перед tail: 1 не пишем"""
    return tail if k == 1 else f"-{tail}" if k == -1 else f"{tn(k)}{tail}"


def plus(b) -> str:
    return "" if b == 0 else f" {'+' if b > 0 else '-'} {tn(abs(F(b)))}"


def base(a) -> str:
    return tn(a) if F(a).denominator == 1 else f"\\tfrac{{{F(a).numerator}}}{{{F(a).denominator}}}"


def power(a, x="x") -> str:
    return f"{a}^{{{x}}}" if F(a).denominator == 1 else f"\\left({base(a)}\\right)^{{{x}}}"


def root_of(x) -> F | None:
    x = F(x)
    if x < 0:
        return None
    p, q = math.isqrt(x.numerator), math.isqrt(x.denominator)
    return F(p, q) if p * p == x.numerator and q * q == x.denominator else None


@dataclass
class Fn:
    form: str                         # f(x) = kx + b
    ps: dict                          # коэффициенты
    f: Callable                       # точное значение (Fraction) или None, если оно не рациональное
    plot: Callable                    # для рисунка
    tex: Callable                     # формула по словарю коэффициентов
    make: Callable                    # коэффициенты -> точная функция (проверка неверных формул)
    marks: list
    why: dict                         # пояснение к каждому коэффициенту
    ranges: list = field(default_factory=lambda: [(-N, N)])
    asym: list = field(default_factory=list)     # пунктир: ("x", c) или ("y", c)
    trig: bool = False


def ok_marks(marks, m=N - 0.5):
    return len(set(marks)) == len(marks) and all(abs(x) <= m and abs(y) <= m for x, y in marks)


def draw(fn: Fn, extra=(), dots=True) -> str:
    f = Figure(width=290, height=290, pad=14)
    axes(f, -N, N, -N, N, ticks=not fn.trig)
    if fn.trig:     # клетка по x — π/2
        f.text((2, -0.5), "π", 14)
        f.text((-2, -0.5), "−π", 14)
        f.text((-0.35, -0.45), "0", 14)
        f.text((-0.35, 1), "1", 14)
    for axis, c in fn.asym:
        a, b = ((c, -N), (c, N)) if axis == "x" else ((-N, c), (N, c))
        f.items.append(("seg", tuple(map(float, a)), tuple(map(float, b)), True, 1.4))
    for g in (fn, *extra):
        for lo, hi in g.ranges:
            f.curve(sample_curve(g.plot, float(lo), float(hi), 500), ylim=(-N, N))
    if dots:
        for p in dict.fromkeys((float(x), float(y)) for g in (fn, *extra) for x, y in g.marks):
            f.items.append(("dot", p))
    return f.svg()


def numbers(right, wrong, r, integer=False):
    """Ответ и три неверных: типичные ошибки, затем соседние числа"""
    right, out = F(right), []
    pool = [F(w) for w in dict.fromkeys(wrong) if w is not None and F(w) != right and F(w).denominator <= 20]
    r.shuffle(pool)
    step = max(1, abs(round(right / 8)))
    for w in pool[:3] + [right + step, right - step, right + 2 * step, right - 2 * step, right + 3 * step]:
        if w not in out and w != right and len(out) < 3:
            out.append(w)
    return [show(right), *map(show, out)]


def points(fn) -> str:
    return ("точку " if len(fn.marks) == 1 else "точки ") + ", ".join(pt(p) for p in fn.marks)


# ------------------------------ семейства функций ------------------------------

def line(r):
    k = r.choice([1, -1, 2, -2, 3, -3, H, -H, F(3, 2), -F(3, 2), T, -T, F(2, 3), -F(2, 3), F(1, 4), -F(3, 4)])
    b = F(r.randint(-4, 4)) if r.random() < 0.7 else F(r.choice([-7, -5, -3, -1, 1, 3, 5, 7]), 2)
    make = lambda p: lambda x: p["k"] * x + p["b"]   # noqa: E731
    f = make({"k": F(k), "b": b})
    xs = [x for x in range(-4, 5) if f(F(x)).denominator == 1 and abs(f(F(x))) <= 4]
    if len(xs) < 2:
        return None
    i = r.randrange(len(xs) - 1)
    p, q = [(x, f(F(x))) for x in xs[i:i + 2]]
    return Fn("kx + b", {"k": F(k), "b": b}, f, lambda x: float(k) * x + float(b), lambda c: co(c["k"], "x") + plus(c["b"]), make, [p, q],
              {"k": f"Прямая проходит через {pt(p)} и {pt(q)}: k = ({dec(q[1])} − ({dec(p[1])})) : ({q[0]} − ({p[0]})) = {show(k)}.".replace("(-", "(−"),
               "b": f"По точкам {pt(p)} и {pt(q)} k = {show(k)}. Подставляем точку: b = y − kx = {show(b)}."})


def parabola(r):
    a = r.choice([1, -1, 2, -2, 3, -3, H, -H])
    m, n = r.randint(-3, 3), r.randint(-4, 4)
    s = 2 if F(a).denominator == 2 else 1
    v, side = (m, F(n)), r.choice([1, -1])
    q = (m + side * s, F(n + a * s * s))
    o = (m - side * s, q[1])
    if m == 0 and r.random() < 0.7 or not ok_marks([v, q, o]):
        return None
    ps = {"a": F(a), "b": F(-2 * a * m), "c": F(a * m * m + n)}
    make = lambda p: lambda x: p["a"] * x * x + p["b"] * x + p["c"]   # noqa: E731
    first = f"Вершина {pt(v)}, на {s} в сторону от неё y меняется на {dec(F(a * s * s))}: a = {show(a)}."

    def tex(p):
        return co(p["a"], "x^2") + (f" {'+' if p['b'] > 0 else '-'} {co(abs(p['b']), 'x')}" if p["b"] else "") + plus(p["c"])

    return Fn("ax^2 + bx + c", ps, make(ps), lambda x: float(a) * (x - m) ** 2 + n, tex, make, [v, q, o],
              {"a": first, "b": f"{first} Абсцисса вершины −b/(2a) = {dec(F(m))}, поэтому b = {show(ps['b'])}.",
               "c": f"{first} f(x) = ${co(a, sq(m))}{plus(n)}$, c = f(0) = {show(ps['c'])}."})


def sq(m) -> str:
    return "x^2" if m == 0 else f"(x{plus(-m)})^2"


def vertex(r):
    g = parabola(r)
    if g is None:
        return None
    a, m, n = g.ps["a"], F(g.marks[0][0]), F(g.marks[0][1])
    make = lambda p: lambda x: p["a"] * (x - p["m"]) ** 2 + p["n"]   # noqa: E731
    top = f"Вершина параболы ${co(1, 'a(x - m)^2 + n')}$ — точка (m; n). На рисунке это {pt(g.marks[0])}"
    return Fn("a(x - m)^2 + n", {"a": a, "m": m, "n": n}, g.f, g.plot, lambda p: co(p["a"], sq(p["m"])) + plus(p["n"]), make, g.marks,
              {"a": g.why["a"], "m": f"{top}: m = {show(m)}.", "n": f"{top}: n = {show(n)}."})


HYP = [(-N, -0.02), (0.02, N)]


def branches(c):
    return [(-N, c - 0.02), (c + 0.02, N)]


def lattice(f, xs):
    return [(x, f(F(x))) for x in xs if f(F(x)) is not None and f(F(x)).denominator == 1]


def hyperbola(r):
    k = F(r.choice([1, 2, 3, 4, 5, 6, 8, -1, -2, -3, -4, -5, -6, -8]))
    make = lambda p: lambda x: p["k"] / x if x else None   # noqa: E731
    f = make({"k": k})
    P = [p for p in lattice(f, range(-4, 5)) if abs(p[1]) <= 4]
    if not P:
        return None
    p = r.choice(P)
    return Fn("\\dfrac{k}{x}", {"k": k}, f, lambda x: float(k) / x, lambda c: f"{'-' if c['k'] < 0 else ''}\\dfrac{{{tn(abs(c['k']))}}}{{x}}", make, [p],
              {"k": f"График проходит через {pt(p)}: k = x · y = {show(k)}."}, HYP)


def hyp_up(r):
    k, a = F(r.choice([1, 2, 3, 4, 6, -1, -2, -3, -4, -6])), F(r.choice([-3, -2, -1, 1, 2, 3]))
    make = lambda p: lambda x: p["k"] / x + p["a"] if x else None   # noqa: E731
    f = make({"k": k, "a": a})
    P = [p for p in lattice(f, range(-4, 5)) if abs(p[1]) <= 4]
    if len(P) < 2:
        return None
    p, q = sorted(r.sample(P, 2))
    s = f"График проходит через {pt(p)} и {pt(q)}"
    return Fn("\\dfrac{k}{x} + a", {"k": k, "a": a}, f, lambda x: float(k) / x + float(a),
              lambda c: f"{'-' if c['k'] < 0 else ''}\\dfrac{{{tn(abs(c['k']))}}}{{x}}{plus(c['a'])}", make, [p, q],
              {"k": f"{s}. Горизонтальная асимптота y = {show(a)}, значит, k = x · (y − a) = {show(k)}.",
               "a": f"Ветви прижимаются к прямой y = {show(a)}, она и даёт a = {show(a)}. {s} — всё сходится."}, HYP, [("y", a)])


def hyp_side(r):
    k, a = F(r.choice([1, 2, 3, 4, 6, -1, -2, -3, -4, -6])), F(r.choice([-3, -2, -1, 1, 2, 3]))
    make = lambda p: lambda x: p["k"] / (x + p["a"]) if x + p["a"] else None   # noqa: E731
    f = make({"k": k, "a": a})
    P = [p for p in lattice(f, range(-4, 5)) if abs(p[1]) <= 4]
    if len(P) < 2:
        return None
    p, q = sorted(r.sample(P, 2))
    c = int(-a)
    return Fn("\\dfrac{k}{x + a}", {"k": k, "a": a}, f, lambda x: float(k) / (x + float(a)),
              lambda c: f"{'-' if c['k'] < 0 else ''}\\dfrac{{{tn(abs(c['k']))}}}{{x{plus(c['a'])}}}", make, [p, q],
              {"k": f"Вертикальная асимптота x = {show(-a)}, поэтому a = {show(a)}. Точка {pt(p)}: k = y · (x + a) = {show(k)}.",
               "a": f"Знаменатель равен нулю на вертикальной асимптоте x = {show(-a)}, значит, a = {show(a)}."}, branches(c), [("x", c)])


def hyp_full(r):
    """(kx + a)/(x + b) = k + (a − kb)/(x + b)"""
    k, b = F(r.choice([-3, -2, -1, 1, 2, 3])), F(r.choice([-3, -2, -1, 1, 2, 3]))
    d = F(r.choice([1, 2, 3, 4, -1, -2, -3, -4]))
    a = d + k * b
    make = lambda p: lambda x: (p["k"] * x + p["a"]) / (x + p["b"]) if x + p["b"] else None   # noqa: E731
    f = make({"k": k, "a": a, "b": b})
    P = [p for p in lattice(f, range(-4, 5)) if abs(p[1]) <= 4]
    if not P or a == 0:
        return None
    p = r.choice(P)
    c = int(-b)
    asy = f"Асимптоты: x = {show(-b)} и y = {show(k)}"
    return Fn("\\dfrac{kx + a}{x + b}", {"k": k, "a": a, "b": b}, f, lambda x: float(k) + float(d) / (x + float(b)),
              lambda q: f"\\dfrac{{{co(q['k'], 'x')}{plus(q['a'])}}}{{x{plus(q['b'])}}}", make, [p],
              {"k": f"{asy}. Горизонтальная асимптота y = k, поэтому k = {show(k)}.",
               "b": f"{asy}. Знаменатель равен нулю при x = {show(-b)}, поэтому b = {show(b)}.",
               "a": f"{asy}, поэтому k = {show(k)}, b = {show(b)}. Подставляем {pt(p)}: kx + a = y(x + b), a = {show(a)}."}, branches(c), [("x", c), ("y", k)])


def root(r):
    k = r.choice([1, 2, 3, -1, -2, H, -H, F(3, 2), -F(3, 2)])
    make = lambda p: lambda x: None if root_of(x) is None else p["k"] * root_of(x)   # noqa: E731
    f = make({"k": F(k)})
    P = [p for p in lattice(f, [1, 4]) if abs(p[1]) <= 4]
    if not P:
        return None
    p = r.choice(P)
    return Fn("k\\sqrt{x}", {"k": F(k)}, f, lambda x: float(k) * math.sqrt(x), lambda c: co(c["k"], "\\sqrt{x}"), make, [p],
              {"k": f"График проходит через {pt(p)}: {dec(p[1])} = k · √{p[0]}, k = {show(k)}."}, [(0, N)])


def root_shift(r):
    a, b = F(r.randint(-3, 4)), F(r.randint(-3, 3))
    s = r.choice([1, -1])
    if a == 0 or b == 0:
        return None
    make = lambda p: lambda x: None if root_of(x + p["a"]) is None else s * root_of(x + p["a"]) + p["b"]   # noqa: E731
    f = make({"a": a, "b": b})
    marks = [(int(-a), b), (int(1 - a), b + s)]
    if 4 - a <= 4:
        marks.append((int(4 - a), b + 2 * s))
    if not ok_marks(marks):
        return None
    sg = "-" if s < 0 else ""
    st = f"График начинается в точке {pt(marks[0])}: это {'−' if s < 0 else ''}√x, сдвинутый на {abs(a)} {'влево' if a > 0 else 'вправо'} и на {abs(b)} {'вверх' if b > 0 else 'вниз'}."
    return Fn(f"{sg}\\sqrt{{x + a}} + b", {"a": a, "b": b}, f, lambda x: s * math.sqrt(max(0, x + float(a))) + float(b),
              lambda c: f"{sg}\\sqrt{{x{plus(c['a'])}}}{plus(c['b'])}", make, marks,
              {"a": f"{st} Подкоренное выражение равно нулю при x = {show(-a)}: a = {show(a)}.", "b": f"{st} В начале корень равен нулю, поэтому b = {show(b)}."}, [(-a, N)])


def modulus(r):
    a, m, n = F(r.choice([1, -1, 2, -2, 3, -3, H, -H])), F(r.randint(-3, 3)), F(r.randint(-4, 4))
    s = 2 if a.denominator == 2 else 1
    make = lambda p: lambda x: p["a"] * abs(x - p["m"]) + p["n"]   # noqa: E731
    f = make({"a": a, "m": m, "n": n})
    marks = [(int(m), n), (int(m) + s, n + a * s), (int(m) - s, n + a * s)]
    if (m == 0 and n == 0) or not ok_marks(marks):
        return None
    top = f"Вершина угла — точка (m; n), на рисунке это {pt(marks[0])}"
    return Fn("a|x - m| + n", {"a": a, "m": m, "n": n}, f, lambda x: float(a) * abs(x - float(m)) + float(n),
              lambda c: co(c["a"], f"|x{plus(-c['m'])}|") + plus(c["n"]), make, marks,
              {"a": f"{top}. На {s} вправо от неё y меняется на {show(a * s)}: a = {show(a)}.", "m": f"{top}: m = {show(m)}.", "n": f"{top}: n = {show(n)}."})


BASE = [F(2), F(3), H, T, F(4), F(1, 4), F(3, 2)]


def pw(a, x):
    return a ** int(x) if F(x).denominator == 1 and abs(x) < 60 else None


def exp(r):
    a = r.choice(BASE)
    make = lambda p: lambda x: pw(p["a"], x) if p["a"] > 0 else None   # noqa: E731
    f = make({"a": a})
    P = [(x, f(F(x))) for x in (-2, -1, 1, 2) if f(F(x)).denominator in (1, 2) and f(F(x)) <= 4 and f(F(x)) >= 1]
    if not P:
        return None
    p = r.choice(P)
    how = f"$a^{{{p[0]}}} = {tn(p[1])}$"
    return Fn("a^x", {"a": a}, f, lambda x: float(a) ** x, lambda c: power(c["a"]), make, [p],
              {"a": f"График проходит через {pt(p)}: {how}, a = {show(a)}."})


def exp_up(r):
    a, b = r.choice(BASE[:6]), F(r.choice([-4, -3, -2, -1, 1, 2]))
    make = lambda p: lambda x: None if p["a"] <= 0 or pw(p["a"], x) is None else pw(p["a"], x) + p["b"]   # noqa: E731
    s = 1 if a > 1 else -1
    marks = [(0, 1 + b), (s, max(a, 1 / a) + b)]
    if not ok_marks(marks):
        return None
    return Fn("a^x + b", {"a": a, "b": b}, make({"a": a, "b": b}), lambda x: float(a) ** x + float(b), lambda c: power(c["a"]) + plus(c["b"]), make, marks,
              {"a": f"f(0) = 1 + b = {show(1 + b)}, b = {show(b)}. Точка {pt(marks[1])}: $a^{{{s}}} = {tn(marks[1][1] - b)}$, a = {show(a)}.",
               "b": f"При x = 0 степень равна 1: f(0) = 1 + b = {show(1 + b)}, поэтому b = {show(b)}."}, asym=[("y", b)])


def exp_side(r):
    a, b = r.choice(BASE[:4]), F(r.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
    make = lambda p: lambda x: pw(p["a"], x + p["b"]) if p["a"] > 0 else None   # noqa: E731
    s = 1 if a > 1 else -1
    marks = [(int(-b), F(1)), (int(-b) + s, max(a, 1 / a))]
    if not ok_marks(marks):
        return None
    st = f"Значение 1 функция принимает при нулевом показателе, это точка {pt(marks[0])}"
    return Fn("a^{x + b}", {"a": a, "b": b}, make({"a": a, "b": b}), lambda x: float(a) ** (x + float(b)), lambda c: power(c["a"], f"x{plus(c['b'])}"), make, marks,
              {"a": f"{st}. В соседней точке {pt(marks[1])} показатель равен {dec(F(s))}: a = {show(a)}.", "b": f"{st}: {dec(-b)} + b = 0, b = {show(b)}."})


def lg(a, x):
    """Логарифм, если он целый"""
    if a <= 0 or a == 1 or x is None or x <= 0:
        return None
    k = round(math.log(x) / math.log(a))
    return F(k) if F(a) ** k == x else None


def log(r):
    a = r.choice([F(2), F(3), F(4), H, T, F(1, 4)])
    make = lambda p: lambda x: lg(p["a"], x)   # noqa: E731
    f = make({"a": a})
    P = [(x, f(F(x))) for x in (2, 3, 4) if f(F(x)) is not None]
    p = r.choice(P)
    return Fn("\\log_a x", {"a": a}, f, lambda x: math.log(x) / math.log(a), lambda c: f"\\log_{{{base(c['a'])}}} x", make, [p],
              {"a": f"График проходит через {pt(p)}: $a^{{{tn(p[1])}}} = {p[0]}$, a = {show(a)}."}, [(0.004, N)])


def log_up(r):
    a, b = r.choice([F(2), F(3), F(4), H, T]), F(r.choice([-3, -2, -1, 1, 2, 3]))
    make = lambda p: lambda x: None if lg(p["a"], x) is None else lg(p["a"], x) + p["b"]   # noqa: E731
    s = 1 if a > 1 else -1
    marks = [(1, b), (int(max(a, 1 / a)), b + s)]
    return Fn("\\log_a x + b", {"a": a, "b": b}, make({"a": a, "b": b}), lambda x: math.log(x) / math.log(a) + float(b),
              lambda c: f"\\log_{{{base(c['a'])}}} x{plus(c['b'])}", make, marks,
              {"a": f"f(1) = b = {show(b)}. Точка {pt(marks[1])}: $\\log_a {marks[1][0]} = {s}$, a = {show(a)}.",
               "b": f"Логарифм единицы равен нулю, поэтому b = f(1) = {show(b)}."}, [(0.004, N)])


def log_side(r):
    a, b = r.choice([F(2), F(3), F(4), H, T]), F(r.choice([-3, -2, -1, 1, 2, 3, 4]))
    make = lambda p: lambda x: lg(p["a"], x + p["b"])   # noqa: E731
    s, g = (1 if a > 1 else -1), int(max(a, 1 / a))
    marks = [(int(1 - b), F(0)), (int(g - b), F(s))]
    if not ok_marks(marks):
        return None
    st = f"Логарифм равен нулю, когда под ним 1: это точка {pt(marks[0])}. Значит, {dec(F(1 - b))} + b = 1, b = {show(b)}."
    return Fn("\\log_a (x + b)", {"a": a, "b": b}, make({"a": a, "b": b}), lambda x: math.log(max(x + float(b), 1e-9)) / math.log(a),
              lambda c: f"\\log_{{{base(c['a'])}}} (x{plus(c['b'])})", make, marks,
              {"a": f"{st} Точка {pt(marks[1])}: $\\log_a {g} = {s}$, a = {show(a)}.", "b": st}, [(-b + F(1, 250), N)], [("x", int(-b))])


def wave(r):
    fn = r.choice(["sin", "cos"])
    a, b = F(r.choice([1, 2, 3, -1, -2, -3, F(3, 2), -F(3, 2), F(5, 2)])), F(r.choice([-2, -1, 0, 1, 2, F(1, 2), -F(1, 2), F(3, 2)]))
    if abs(a) + abs(b) > 4.5:
        return None
    table = {"sin": [0, 1, 0, -1], "cos": [1, 0, -1, 0]}[fn]
    make = lambda p: lambda x: p["a"] * table[int(x) % 4] + p["b"]   # noqa: E731 — x в клетках по π/2
    f = make({"a": a, "b": b})
    marks = [(0, f(0)), (1, f(1))]
    name = f"\\{fn} x"
    hi, lo = b + abs(a), b - abs(a)
    zero = f"f(0) = {'b' if fn == 'sin' else 'a + b'} = {show(f(0))}, $f\\left(\\dfrac{{\\pi}}{{2}}\\right)$ = {'a + b' if fn == 'sin' else 'b'} = {show(f(1))}"
    return Fn(f"a{name} + b", {"a": a, "b": b}, f, lambda x: float(a) * getattr(math, fn)(x * math.pi / 2) + float(b), lambda c: co(c["a"], name) + plus(c["b"]), make, marks,
              {"a": f"{zero}. Отсюда a = {show(a)}.", "b": f"{zero}. Проверка: b — середина между {show(lo)} и {show(hi)}, то есть {show(b)}."}, trig=True)


def tangent(r):
    a, b = F(r.choice([1, 2, 3, -1, -2, -3, H, -H, F(3, 2)])), F(r.choice([-2, -1, 1, 2, F(1, 2), -F(3, 2)]))
    if abs(a) + abs(b) > 4.4:
        return None
    make = lambda p: lambda x: p["b"] + p["a"] * {0: 0, H: 1, -H: -1}[x] if x in (0, H, -H) else None   # noqa: E731
    marks = [(0, b), (H, a + b)]
    return Fn("a\\tg x + b", {"a": a, "b": b}, make({"a": a, "b": b}), lambda x: float(a) * math.tan(x * math.pi / 2) + float(b),
              lambda c: co(c["a"], "\\tg x") + plus(c["b"]), make, marks,
              {"a": f"f(0) = b = {show(b)}, $f\\left(\\dfrac{{\\pi}}{{4}}\\right)$ = a + b = {show(a + b)}. Отсюда a = {show(a)}.", "b": f"Тангенс нуля равен нулю: b = f(0) = {show(b)}."},
              [(-N, -3.01), (-2.99, -1.01), (-0.99, 0.99), (1.01, 2.99), (3.01, N)], [("x", c) for c in (-3, -1, 1, 3)], trig=True)


# ------------------------------ шаблоны ------------------------------

NOTE = " (Клетка по оси x — $\\dfrac{\\pi}{2}$.)"
CLOSED = {"3.2", "3.3", "3.4"}       # темы без номера ЕГЭ


def template(name, lesson, count, kind="calc"):
    def wrap(fn):
        @gen(name, lesson, count=count, kind=kind, tasks=[11] if lesson[:3] in CLOSED else None)
        def make(r):
            got = fn(r)
            return got if got else (None, [], "")
        return fn
    return wrap


def confusions(fn, who):
    """Типичные ошибки: не тот знак, перепутанные коэффициенты, обратное число"""
    v = fn.ps[who]
    out = [-v, *(x for k, x in fn.ps.items() if k != who), *(-x for k, x in fn.ps.items() if k != who), v + 1, v - 1]
    if who in ("k", "a") and v:
        out.append(1 / v)
    if fn.form.startswith(("a^", "\\log")) and who == "a":
        out = [1 / v, v + 1, v * 2, 1 / (v + 1), *(x for x in (v - 1,) if x > 0 and x != 1)]
    return out


def coefficient(name, lesson, family, who, count=60):
    @template(name, lesson, count)
    def _(r):
        g = family(r)
        if g is None or g.ps[who] == 0 and r.random() < 0.8:
            return None
        wrong = confusions(g, who)
        if g.form.startswith(("a^", "\\log")) and who == "a":
            wrong = [w for w in wrong if w > 0 and w != 1]
            r.shuffle(wrong)
            opts = [show(g.ps[who])] + [show(w) for w in dict.fromkeys(wrong) if w != g.ps[who]][:3]
        else:
            opts = numbers(g.ps[who], wrong, r)
        return f"На рисунке график функции $f(x) = {g.form}$. Найдите {who}.{NOTE if g.trig else ''}", opts, g.why[who], draw(g)


def value(name, lesson, family, ats, count=60, back=False):
    """Значение функции вне рисунка; back — ещё и обратный вопрос: при каком x значение равно …"""
    @template(name, lesson, count)
    def _(r):
        g = family(r)
        if g is None:
            return None
        at = F(r.choice(ats))
        y = g.f(at)
        if y is None or y.denominator not in (1, 2, 4, 5) or abs(y) > 1100:
            return None
        found = f"График проходит через {points(g)}, поэтому $f(x) = {g.tex(g.ps)}$."
        if back and r.random() < 0.4:
            return (f"На рисунке график функции $f(x) = {g.form}$. При каком x значение f(x) равно {show(y)}?", numbers(at, [-at, y, at + 1, at - 1, at + 2], r),
                    f"{found} Уравнение f(x) = {show(y)} даёт x = {show(at)}.", draw(g))
        return (f"На рисунке график функции $f(x) = {g.form}$. Найдите f({show(at)}).", numbers(y, [-y, y + 1, y - 1, y + 2, *(y + v for v in g.ps.values() if v)], r),
                f"{found} f({show(at)}) = {show(y)}.", draw(g))


def formula(name, lesson, family, count=60):
    @template(name, lesson, count, kind="theory")
    def _(r):
        g = family(r)
        if g is None:
            return None
        bad = []
        for k, v in g.ps.items():
            alts = [-v, v + 1, v - 1]
            if k == "a" and g.form.startswith(("a^", "\\log")):
                alts = [1 / v, v + 1 if v > 1 else 1 / (1 / v + 1)]
            bad += [{**g.ps, k: a} for a in alts if a != v]
        if len(g.ps) > 1:       # перепутаны знаки двух коэффициентов сразу
            ks = list(g.ps)[-2:]
            if not g.form.startswith(("a^", "\\log")):
                bad.append({**g.ps, ks[0]: -g.ps[ks[0]], ks[1]: -g.ps[ks[1]]})
        lead = next(iter(g.ps))
        texts = []
        for p in bad:
            if p == g.ps or p[lead] == 0 or "a^" in g.form and p["a"] <= 0:
                continue
            f2 = g.make(p)
            if all(f2(F(x)) == y for x, y in g.marks):
                raise AssertionError((g.form, g.ps, p))        # неверная формула проходит через те же точки
            t = f"$y = {g.tex(p)}$"
            if t not in texts and t != f"$y = {g.tex(g.ps)}$":
                texts.append(t)
        r.shuffle(texts)
        if len(texts) < 3:
            return None
        return (f"График какой функции изображён на рисунке?{NOTE if g.trig else ''}", [f"$y = {g.tex(g.ps)}$", *texts[:3]],
                " ".join(dict.fromkeys(g.why.values())) if len(g.ps) < 3 else f"Подходит только формула, которой удовлетворяют все отмеченные точки: {', '.join(pt(p) for p in g.marks)}.",
                draw(g))


coefficient("gr-line-k", "3.2.1", line, "k", 70)
coefficient("gr-line-b", "3.2.2", line, "b", 60)
value("gr-line-value", "3.2.4", line, [6, 7, 8, 9, 10, 12, 15, 20, -6, -7, -8, -10, -12], 70, back=True)
formula("gr-line-formula", "3.2.1", line, 60)

coefficient("gr-parabola-a", "3.3.1", parabola, "a", 60)
coefficient("gr-parabola-b", "3.3.2", parabola, "b", 60)
coefficient("gr-parabola-c", "3.3.3", parabola, "c", 60)
coefficient("gr-vertex-m", "3.3.4", vertex, "m", 40)
coefficient("gr-vertex-n", "3.3.4", vertex, "n", 40)
value("gr-parabola-value", "3.3.4", parabola, [5, 6, 7, 8, -5, -6, -7, -8, 10], 70)
formula("gr-parabola-formula", "3.3.4", parabola, 60)
formula("gr-vertex-formula", "3.3.4", vertex, 50)

coefficient("gr-hyperbola-k", "3.4.1", hyperbola, "k", 45)
coefficient("gr-hyperbola-up-a", "3.5.1", hyp_up, "a", 50)
coefficient("gr-hyperbola-up-k", "3.5.1", hyp_up, "k", 50)
coefficient("gr-hyperbola-side-a", "3.5.1", hyp_side, "a", 50)
coefficient("gr-hyperbola-side-k", "3.5.1", hyp_side, "k", 50)
coefficient("gr-hyperbola-full-k", "3.5.1", hyp_full, "k", 50)
coefficient("gr-hyperbola-full-b", "3.5.1", hyp_full, "b", 50)
coefficient("gr-hyperbola-full-a", "3.5.1", hyp_full, "a", 50)
value("gr-hyperbola-value", "3.4.1", hyperbola, [10, 20, 40, 50, -10, -20, F(1, 10), F(1, 5), F(1, 2), -F(1, 2), F(1, 4), 5, 8, 16], 60, back=True)
value("gr-hyperbola-shift-value", "3.5.1", hyp_up, [10, 20, -10, -20, F(1, 2), -F(1, 2), F(1, 4), F(1, 5)], 50)
formula("gr-hyperbola-formula", "3.5.1", lambda r: r.choice([hyp_up, hyp_side])(r), 60)

coefficient("gr-root-k", "3.4.2", root, "k", 14)
coefficient("gr-root-a", "3.5.1", root_shift, "a", 40)
coefficient("gr-root-b", "3.5.1", root_shift, "b", 40)
value("gr-root-value", "3.4.2", root, [9, 16, 25, 36, 49, 64, 81, 100, 144, F(9, 4), F(25, 4)], 50, back=True)
formula("gr-root-formula", "3.5.1", root_shift, 40)

coefficient("gr-modulus-a", "3.4.3", modulus, "a", 50)
coefficient("gr-modulus-m", "3.5.4", modulus, "m", 40)
coefficient("gr-modulus-n", "3.5.4", modulus, "n", 40)
value("gr-modulus-value", "3.5.4", modulus, [6, 7, 8, 10, 12, 15, -6, -7, -8, -10], 50)
formula("gr-modulus-formula", "3.5.4", modulus, 50)

coefficient("gr-exp-a", "3.6.1", exp, "a", 12)
coefficient("gr-exp-up-b", "3.6.1", exp_up, "b", 30)
coefficient("gr-exp-up-a", "3.6.1", exp_up, "a", 30)
coefficient("gr-exp-side-b", "3.6.1", exp_side, "b", 28)
coefficient("gr-exp-side-a", "3.6.1", exp_side, "a", 28)
value("gr-exp-value", "3.6.1", exp, [3, 4, 5, 6, -2, -3, -4, -5, 0], 50, back=True)
value("gr-exp-shift-value", "3.6.1", lambda r: r.choice([exp_up, exp_side])(r), [3, 4, 5, 6, -3, -4, -5, -6], 60)
formula("gr-exp-formula", "3.6.1", lambda r: r.choice([exp_up, exp_side])(r), 50)

coefficient("gr-log-a", "3.6.2", log, "a", 10)
coefficient("gr-log-up-b", "3.6.2", log_up, "b", 28)
coefficient("gr-log-up-a", "3.6.2", log_up, "a", 28)
coefficient("gr-log-side-b", "3.6.2", log_side, "b", 28)
coefficient("gr-log-side-a", "3.6.2", log_side, "a", 28)
value("gr-log-value", "3.6.2", log, [8, 9, 16, 27, 32, 64, 81, 128, 243, 256, H, T, F(1, 4), F(1, 8), F(1, 9)], 45, back=True)
value("gr-log-shift-value", "3.6.2", lambda r: r.choice([log_up, log_side])(r), [8, 9, 16, 27, 32, 64, 81, 6, 7, 15, 17, 25, 28, 30, 31, 33, 34, 61, 62, 66, F(1, 4)], 60)
formula("gr-log-formula", "3.6.2", lambda r: r.choice([log_up, log_side])(r), 50)

coefficient("gr-wave-a", "3.6.3", wave, "a", 60)
coefficient("gr-wave-b", "3.6.3", wave, "b", 60)
coefficient("gr-tangent-a", "3.6.3", tangent, "a", 36)
coefficient("gr-tangent-b", "3.6.3", tangent, "b", 36)
formula("gr-wave-formula", "3.6.3", wave, 60)


# ------------------------------ знаки коэффициентов ------------------------------

def bare(func, ranges=((-N, N),)) -> str:
    """График без сетки и чисел: важны только знаки"""
    f = Figure(width=270, height=250, pad=14)
    f.items.append(("seg", (-N, 0), (N + 0.4, 0), False, 1.4))
    f.items.append(("seg", (0, -N), (0, N + 0.4), False, 1.4))
    f.items += [("axisarrow", (N + 0.4, 0), "x"), ("axisarrow", (0, N + 0.4), "y")]
    f.extra_bounds += [(-N, -N), (N + 0.8, N + 0.8)]
    f.text((N + 0.35, -0.6), "x", 16, italic=True)
    f.text((-0.5, N + 0.3), "y", 16, italic=True)
    f.text((-0.35, -0.5), "0", 14)
    for lo, hi in ranges:
        f.curve(sample_curve(func, lo, hi, 400), ylim=(-N, N))
    return f.svg()


def signs(a, b):
    s = lambda n, v: f"{n} {'>' if v > 0 else '<'} 0"   # noqa: E731
    names = lambda x, y: f"{s(a[0], x)}, {s(b[0], y)}"   # noqa: E731
    x, y = a[1], b[1]
    return [names(x, y), names(-x, y), names(x, -y), names(-x, -y)]


@template("gr-line-signs", "3.2.2", 40, "theory")
def _(r):
    k, b = r.choice([1, -1]) * r.uniform(0.5, 1.6), r.choice([1, -1]) * r.uniform(1, 3)
    return ("На рисунке график функции $y = kx + b$. Какие знаки у k и b?", signs(("k", k), ("b", b)),
            f"Прямая {'возрастает' if k > 0 else 'убывает'}: k {'>' if k > 0 else '<'} 0. Ось y она пересекает {'выше' if b > 0 else 'ниже'} нуля: b {'>' if b > 0 else '<'} 0.",
            bare(lambda x: k * x + b))


def free_parabola(r):
    a = r.choice([1, -1]) * r.uniform(0.35, 0.9)
    m, n = r.choice([1, -1]) * r.uniform(1, 2.6), r.uniform(-3.5, 3.5)
    c = a * m * m + n
    if abs(n) < 0.8 or abs(c) < 0.8 or abs(c) > 4.4:
        return None
    return a, m, n, c


@template("gr-parabola-ac", "3.3.3", 40, "theory")
def _(r):
    g = free_parabola(r)
    if not g:
        return None
    a, m, n, c = g
    return ("На рисунке график функции $y = ax^2 + bx + c$. Какие знаки у a и c?", signs(("a", a), ("c", c)),
            f"Ветви {'вверх: a > 0' if a > 0 else 'вниз: a < 0'}. Ось y парабола пересекает {'выше нуля: c > 0' if c > 0 else 'ниже нуля: c < 0'}.", bare(lambda x: a * (x - m) ** 2 + n))


@template("gr-parabola-ab", "3.3.2", 40, "theory")
def _(r):
    g = free_parabola(r)
    if not g:
        return None
    a, m, n, c = g
    b = -2 * a * m
    return ("На рисунке график функции $y = ax^2 + bx + c$. Какие знаки у a и b?", signs(("a", a), ("b", b)),
            f"Ветви {'вверх: a > 0' if a > 0 else 'вниз: a < 0'}. Абсцисса вершины −b/(2a) {'положительна, знаки a и b разные' if m > 0 else 'отрицательна, знаки a и b одинаковые'}: b {'>' if b > 0 else '<'} 0.",
            bare(lambda x: a * (x - m) ** 2 + n))


@template("gr-parabola-aD", "3.3.3", 40, "theory")
def _(r):
    g = free_parabola(r)
    if not g:
        return None
    a, m, n, c = g
    D = -a * n
    return ("На рисунке график функции $y = ax^2 + bx + c$. Какие знаки у a и дискриминанта D?", signs(("a", a), ("D", D)),
            f"Ветви {'вверх: a > 0' if a > 0 else 'вниз: a < 0'}. Ось x парабола {'пересекает в двух точках: D > 0' if D > 0 else 'не пересекает: D < 0'}.", bare(lambda x: a * (x - m) ** 2 + n))


# ------------------------------ две функции на одном рисунке ------------------------------

def through(p, q) -> Fn:
    """Прямая через две точки"""
    k = F(q[1] - p[1]) / F(q[0] - p[0])
    b = p[1] - k * p[0]
    make = lambda c: lambda x: c["k"] * x + c["b"]   # noqa: E731
    return Fn("kx + b", {"k": k, "b": b}, make({"k": k, "b": b}), lambda x: float(k) * x + float(b), lambda c: co(c["k"], "x") + plus(c["b"]) if c["k"] else tn(c["b"]), make, [p, q], {})


@template("gr-two-lines", "3.2.3", 60)
def _(r):
    g, h = line(r), line(r)
    if g is None or h is None or g.ps["k"] == h.ps["k"]:
        return None
    x = (h.ps["b"] - g.ps["b"]) / (g.ps["k"] - h.ps["k"])
    y = g.f(x)
    if not 6 <= abs(x) <= 30 or not finite(x) or not finite(y) or x.denominator > 2 or y.denominator > 2:
        return None
    ask = r.choice(["абсциссу", "ординату"])
    v = x if ask == "абсциссу" else y
    return (f"На рисунке графики двух линейных функций. Найдите {ask} точки их пересечения.", numbers(v, [-v, y if ask == "абсциссу" else x, v + 1, v - 1, v + 2], r),
            f"По отмеченным точкам: $y = {g.tex(g.ps)}$ и $y = {h.tex(h.ps)}$. Приравниваем: x = {show(x)}, y = {show(y)}.", draw(g, [h]))


def second_point(r, k, b, x0):
    """Ещё один узел сетки на прямой, кроме точки x0"""
    xs = [x for x in range(-4, 5) if x != x0 and (k * x + b).denominator == 1 and abs(k * x + b) <= 4]
    return r.choice(xs) if xs else None


def cross(name, lesson, family, count):
    """Прямая пересекает кривую в точке A (узел на рисунке) и в точке B за его краем"""
    @template(name, lesson, count)
    def _(r):
        g = family(r)
        if g is None:
            return None
        P = [(x, g.f(F(x))) for x in range(-4, 5) if g.f(F(x)) is not None and g.f(F(x)).denominator == 1 and abs(g.f(F(x))) <= 4]
        far = [F(x) for x in (-12, -10, -9, -8, -7, -6, 6, 7, 8, 9, 10, 12, 16) if g.f(F(x)) is not None and g.f(F(x)).denominator in (1, 2, 4)]
        if not P or not far:
            return None
        A, xb = r.choice(P), r.choice(far)
        yb = g.f(xb)
        k = (yb - A[1]) / (xb - A[0])
        b = A[1] - k * A[0]
        x2 = second_point(r, k, b, A[0])
        if x2 is None or k == 0 or k.denominator > 4:
            return None
        h = through(A, (x2, k * x2 + b))
        ask = r.choice(["абсциссу", "абсциссу", "ординату"])
        v = xb if ask == "абсциссу" else yb
        lab = [(A[0] + dx, float(A[1]) + dy) for dx, dy in ((0.45, 0.45), (-0.45, 0.45), (0.45, -0.5), (-0.45, -0.5))]
        room = lambda p: min([math.dist(p, (x / 20, y)) for x in range(-100, 101) for y in [h.plot(x / 20)] if abs(y) < 6]   # noqa: E731
                             + [math.dist(p, (x / 20, g.plot(x / 20))) for x in range(-100, 101) if any(lo <= x / 20 <= hi for lo, hi in g.ranges) and abs(g.plot(x / 20)) < 7]
                             + [abs(p[0]) + 0.1, abs(p[1]) + 0.1])
        at = max(lab, key=room)
        if room(at) < 0.3:
            return None
        f = Figure(width=290, height=290, pad=14)
        axes(f, -N, N, -N, N)
        for q in (g, h):
            for lo, hi in q.ranges:
                f.curve(sample_curve(q.plot, float(lo), float(hi), 500), ylim=(-N, N))
        for p in dict.fromkeys((float(x), float(y)) for q in (g, h) for x, y in q.marks):
            f.items.append(("dot", p))
        f.text(at, "A", 18, True)
        return (f"На рисунке графики функций $f(x) = {g.form}$ и $g(x) = {'mx + n' if 'k' in g.ps or 'b' in g.ps else 'kx + b'}$. Они пересекаются в точках A и B. Найдите {ask} точки B.",
                numbers(v, [-v, A[0], yb if ask == "абсциссу" else xb, v + 1, v - 1], r),
                f"По отмеченным точкам: $f(x) = {g.tex(g.ps)}$, $g(x) = {h.tex(h.ps)}$. Уравнение f(x) = g(x) имеет корни {show(A[0])} (точка A) и {show(xb)}. B{pt((xb, yb))}.", f.svg())


cross("gr-hyperbola-line", "3.4.1", hyperbola, 50)
cross("gr-parabola-line", "3.3.4", lambda r: (lambda g: g if g and abs(g.ps["a"]) <= 1 else None)(parabola(r)), 50)
cross("gr-root-line", "3.4.2", root, 40)
