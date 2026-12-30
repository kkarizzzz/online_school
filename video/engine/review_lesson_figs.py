"""Рисунки к вопросам уроков в быстром повторении: №3 и №14 (стереометрия), №17 (планиметрия), №8 (производная и первообразная).

Сами вопросы живут в сценариях уроков и остаются без изменений. Здесь к вопросу по его ключу добавляется чертёж с теми же
данными, чтобы фигуру или график не приходилось представлять в уме. DROP — вопросы, которые в повторение не берём: при
оценке они отмечены «удалить», а те же навыки есть в шаблонах st-* и dv-* с рисунками.
"""
import math
import random

import review_gen
from review_gen_deriv import DF, touching
from review_gen_stereo import (ball_cut, ball_in_cube, cone_in_cylinder, cube, half_cone, over_corner, pair_of, plane_alpha, prism3, pyr3, slant, two_cylinders)
from review_gen_stereo2 import BOX, CUBE, HEXA, PRI, SCENES, axes3, drawing, mid, pri, pyr
from review_draw import Draw
from review_gen_plane import on, sides
from review_gen_plane2 import T, center, circum, crossing as two_crossing, heights, pic, second, touching as two_touching
from review_solid import Solid, ball, box_of, box_points, cone, cylinder, pyramid4

from app.bankgen import geo3
from app.bankgen.figures import Figure, axes, foot, hermite, lerp, sample_curve
from app.bankgen.figures import mid as mid2

DROP = {
    "4.8.1/p2/1", "4.8.2/p2/4", "4.8.3/p2/3", "4.8.5/4-8-5-1-ttp/1", "4.8.5/p2/1", "3.8.1/p2/4", "3.8.2/p2/3",
    "3.7.2/p2/2", "3.7.2/p2/3", "3.7.4/p2/4", "3.8.1/3-8-1-1-skorost/1",
    "3.8.1/3-8-1-1-skorost/2", "3.8.1/p2/1", "3.8.1/p2/2", "3.8.1/p2/3",
    "3.8.2/p2/1", "3.8.2/p2/2", "3.8.2/p2/4", "3.8.3/3-8-3-1-ploshchad/1",
    "3.8.3/3-8-3-1-ploshchad/2", "3.8.3/p2/1", "3.8.3/p2/2", "3.8.3/p2/3",
    "3.8.3/p2/4", "3.8.4/3-8-4-1-grafik-pervoobraznoi/1", "3.8.4/3-8-4-1-grafik-pervoobraznoi/2", "3.8.4/p2/1",
    "3.8.4/p2/2", "3.8.4/p2/3",
}


# ------------------------------ №3 ------------------------------

def two_planes(points=()):
    """Две плоскости, пересекающиеся по прямой, на прямой — отмеченные точки"""
    p = {"_a": (0, -0.2, 0), "_b": (0, 1.9, 0), "_c": (1.7, -0.2, 0.35), "_d": (1.7, 1.9, 0.35), "_e": (-1.5, -0.2, 0.75), "_f": (-1.5, 1.9, 0.75)}
    p |= {n: (0, t, 0) for n, t in points}
    d = Solid(p)
    for u, w in (("_c", "_d"), ("_e", "_f")):
        d.face(["_a", "_b", w, u]).poly(["_a", "_b", w, u])
    d.seg("_a", "_b", width=2.6)
    d.dots += [n for n, _ in points]
    return d


def on_plane(points, lines=(), up=()):
    d = plane_alpha({n: (x, y, 0) for n, x, y in points} | dict(up))
    for a, b in lines:
        d.seg(a, b, width=2.2)
    d.dots += [n for n, *_ in points if n[0] != "_"]
    return d


def normal_line():
    d = on_plane([("H", 0.6, 0), ("_p", -0.1, -0.7), ("_q", 1.3, 0.7)], [("_p", "_q")], {"A": (0.6, 0, 1.2)})
    return d.seg("A", "H", width=2.2).right("H", "A", "_q")


def slope30():
    return slant(5, 75 ** 0.5, [("AM", 10)]).ang("A", "M", "H", "30°")


def diagonal_box():
    d = box_of(2, 3, 6, (2, 3, 6))
    return d.line("A", "C1", 2.6)


def cube_in_ball():
    d = cube()
    c = tuple((a + b) / 2 for a, b in zip(d.p["A"], d.p["C1"]))
    d.rings.append((c, max(((x - c[0]) ** 2 + (y - c[1]) ** 2) ** 0.5 for x, y in d.p.values())))
    return d


def prism(labels=()):
    d = prism3(1.4, 2.2, 1.8)
    for p, t in labels:
        d.len(p[0], p[1:], t)
    return d.right("C", "A", "B")


SOLIDS = {
    "4.8.1/4-8-1-1-aksiomy/1": lambda: two_planes([("A", 0.2), ("B", 0.85), ("C", 1.5)]),
    "4.8.1/4-8-1-1-aksiomy/2": lambda: on_plane([("A", 0, -0.5), ("B", 1.2, -0.3), ("C", 0.7, 0.7)]),
    "4.8.1/p2/2": lambda: two_planes([("M", 0.85)]),
    "4.8.1/p2/3": lambda: on_plane([("A", 0.1, -0.4), ("B", 1.1, 0.4), ("_p", -0.3, -0.72), ("_q", 1.45, 0.68)], [("_p", "_q")]),
    "4.8.2/4-8-2-1-pryamye/1": lambda: cube(lines=[("A", "D"), ("B1", "C1")]),
    "4.8.2/4-8-2-1-pryamye/2": lambda: cube(lines=[("A1", "B1"), ("C", "C1")]),
    "4.8.2/p2/1": lambda: cube(lines=[("A", "A1"), ("B", "C")]),
    "4.8.2/p2/2": lambda: cube(lines=[("A", "B"), ("B1", "C1")]),
    "4.8.2/p2/3": lambda: cube(lines=[("A", "C"), ("A1", "B1")]),
    "4.8.3/4-8-3-1-pryamaya-ploskost/1": normal_line,
    "4.8.3/4-8-3-1-pryamaya-ploskost/2": lambda: slant(1, 1.3),
    "4.8.3/p2/1": slope30,
    "4.8.3/p2/2": lambda: slant(6, 108 ** 0.5, [("AH", 6), ("AM", 12)]),
    "4.8.4/4-8-4-1-ploskosti/1": lambda: pyramid4(1, 1.5, ["SO", "OM", "SM"]).right("O", "S", "M"),
    "4.8.4/4-8-4-1-ploskosti/2": lambda: cube(["ABC", "ABB1"], [("B", "B1")]),
    "4.8.4/p2/1": lambda: cube(["ABB1", "BCC1"]),
    "4.8.4/p2/2": lambda: pyramid4(3, 3, ["SO", "OM", "SM"], [("AB", 6), ("SO", 3)]).right("O", "S", "M"),
    "4.8.4/p2/3": lambda: cube(),
    "4.8.5/4-8-5-1-ttp/2": lambda: slant(1, 1.2, line=True),
    "4.8.5/p2/2": lambda: pyramid4(3, 4, ["SO", "OM", "SM"], [("SO", 4), ("OM", 3)]).right("O", "S", "M"),
    "4.8.5/p2/3": lambda: over_corner(5, 12, 9, "B", (5, 12)),
    "4.9.1/4-9-1-1-prizma/1": diagonal_box,
    "4.9.1/4-9-1-1-prizma/2": lambda: prism([("CC1", "h")]),
    "4.9.1/p2/1": lambda: cube(),
    "4.9.1/p2/2": lambda: prism([("CA", 6), ("CB", 8), ("CC1", 10)]),
    "4.9.1/p2/3": lambda: box_of(5, 5, 7, (5, 5, 7)),
    "4.9.1/p2/4": lambda: cube(),
    "4.9.1/p2/5": lambda: pair_of("куба", 2),
    "4.9.2/4-9-2-1-piramida/1": lambda: pyr3(more=lambda p: {"H": (0.85, 0.8, 0)}).seg("S", "H", dashed=True, width=1.8).len("S", "H", 5),
    "4.9.2/4-9-2-1-piramida/2": lambda: pyramid4(1, 1.7, ["SM"], names=("M",)),
    "4.9.2/p2/1": lambda: pyramid4(3, 4, ["SO", "OM", "SM"], [("AB", 6), ("SO", 4)]).right("O", "S", "M"),
    "4.9.2/p2/2": lambda: pyramid4(1.5, 4, ["SO"], [("AB", 3), ("SO", 4)], ("O",)),
    "4.9.2/p2/3": lambda: pyramid4(4, 7, ["SO", "OB"], [("AB", 8), ("SB", 9)], ("O",)),
    "4.9.2/p2/4": lambda: pyramid4(3, 4, ["SM"], [("AB", 6), ("SM", 5)], ("M",)),
    "4.9.3/4-9-3-1-cilindr-konus/1": lambda: cone_in_cylinder(1.6),
    "4.9.3/4-9-3-1-cilindr-konus/2": lambda: cone(1, 1.6, "R", "h", "l"),
    "4.9.3/p2/1": lambda: cylinder(3, 5, 3, 5),
    "4.9.3/p2/2": lambda: cone(6, 8, 6, 8),
    "4.9.3/p2/3": lambda: cone(3, 4, 3, None, 5),
    "4.9.3/p2/4": lambda: two_cylinders(0.8, 0.95, 0.4, 1.9),
    "4.9.4/4-9-4-1-shar/1": lambda: ball(3),
    "4.9.4/4-9-4-1-shar/2": lambda: pair_of("шара", 2),
    "4.9.4/p2/1": lambda: ball(3),
    "4.9.4/p2/2": lambda: ball("R"),
    "4.9.4/p2/3": lambda: pair_of("шара", 3),
    "4.9.4/p2/4": lambda: ball_cut(10, 8, 13, [("OK", 5), ("OA", 13)]),
    "4.9.5/4-9-5-1-podobie/1": lambda: pair_of("куба", 3).len("_p", "_q", 1).len("_p2", "_q2", 3),
    "4.9.5/4-9-5-1-podobie/2": lambda: pair_of("куба", 2),
    "4.9.5/p2/1": lambda: half_cone().tick("_o", "_m", 2).tick("_m", "_u", 2),
    "4.9.5/p2/2": lambda: ball_in_cube().len("A", "B", 6),
    "4.9.5/p2/3": lambda: pair_of("шара", 2),
    "4.9.5/p2/4": cube_in_ball,
}


# ------------------------------ №8 ------------------------------

def graph(fn, name, x, y, span=None, area=None, dots=(), ends=()):
    """Кривая в окне x × y; area — закрасить под ней отрезок [a; b]; ends — точки на оси x с подписями"""
    f = Figure(width=320, height=290, pad=12)
    lo, hi = span or x
    if area:
        a, b = area
        f.items.append(("fill", [(a, 0), *sample_curve(fn, a, b, 80), (b, 0)]))
    axes(f, *x, *y)
    f.extra_bounds.append((min(x[0], -0.7), min(y[0], -0.8)))
    f.curve(sample_curve(fn, lo, hi, 400), ylim=y)
    for p in [*(area or ()), *ends]:
        f.items.append(("seg", (p, 0), (p, fn(p)), True, 1.0))
    for p, t in (ends.items() if isinstance(ends, dict) else ()):
        f.text((p, -0.5 if fn(p) >= 0 else 0.5), t, 15, True)
    f.items += [("dot", (d, fn(d))) for d in dots]
    if name:
        x0, x1 = x
        pts = sample_curve(fn, lo, hi, 200)
        half = 0.09 * len(name) * (x1 - x0) / 10 + 0.5
        spots = [(px, py) for py in (y[1] - 0.5, y[0] + 0.5, y[1] - 1.5) for px in (x0 + half + 0.2, x1 - half - 0.3, (x0 + x1) / 2)]
        room = lambda s: min([max(abs(a - s[0]) - half, 0) + abs(b - s[1]) for a, b in pts] + [abs(s[1]) + 0.2, max(abs(s[0]) - half, 0) + 0.2])   # noqa: E731
        f.text(max(spots, key=lambda s: min(room(s), 1.5)), f"y = {name}", 15, True)
    return f


def bumps(xs, ys):
    """Гладкая кривая с вершинами в узлах; на концах наклон ненулевой"""
    ks = [0.0] * len(xs)
    ks[0], ks[-1] = (ys[1] - ys[0]) / (xs[1] - xs[0]), (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
    return hermite(list(zip(map(float, xs), map(float, ys), ks)))


def through(zeros, first, lo, hi, h=2.5):
    """Производная с нулями zeros; first — знак до первого нуля"""
    pts = [lo, *zeros, hi]
    kn = [((a + b) / 2, first * (-1) ** i * h, 0.0) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    kn += [(z, 0.0, first * (-1) ** (i + 1) * 1.4) for i, z in enumerate(zeros)]
    kn += [(lo, kn[0][1] * 0.6, 0.0), (hi, first * (-1) ** len(zeros) * h * 0.6, 0.0)]
    return hermite(kn)


W, V = (-6, 6), (-5, 5)
DERIVATIVES = {
    "3.7.1/3-7-1-1-kasatelnaya/1": lambda: touching(None, 1, 2, 3, [], a=0.3),
    "3.7.1/3-7-1-1-kasatelnaya/2": lambda: touching(None, 0, 2, 3, [], a=-0.35),
    "3.7.1/p2/1": lambda: secant(lambda x: 2 * x, (1, 5), 3, 0.35, (-2, 7), (-2, 11)),
    "3.7.1/p2/2": lambda: secant(lambda x: 4 - 3 * x, (0, 2), 1, 0.8, (-3, 5), (-4, 6)),
    "3.7.1/p2/4": lambda: touching(None, 0, -2, 2, [], a=0.3),
    "3.7.2/3-7-2-1-uravnenie/1": lambda: secant(lambda x: 2 * x - 1, (1,), 1, 1.0, (-4, 5), (-4, 6)),
    "3.7.2/p2/4": lambda: secant(lambda x: -9, (3,), 3, 1.0, (-2, 8), (-10, 4)),
    "3.7.3/3-7-3-1-chtenie/1": lambda: graph(bumps([-5, -2, 1, 5], [1, 3, 1, 4]), DF, W, V, (-5, 5)),
    "3.7.3/3-7-3-1-chtenie/2": lambda: graph(through([2, 6], 1, -1, 8), DF, (-1, 8), (-4, 4), dots=(2, 6)),
    "3.7.3/p2/1": lambda: graph(through([2], -1, -4, 6), DF, (-4, 7), (-4, 4), (-4, 6), dots=(2,)),
    "3.7.3/p2/2": lambda: graph(bumps([1, 2.5, 4], [-1, -3, -1.5]), DF, (-1, 6), (-4, 3), (1, 4), dots=(1, 4)),
    "3.7.3/p2/3": lambda: graph(through([-2, 1, 3, 6], 1, -4, 8, 2), DF, (-5, 9), (-4, 4), (-4, 8), dots=(-2, 1, 3, 6)),
    "3.7.3/p2/4": lambda: graph(lambda x: 0.55 * x + 0.008 * x ** 3, "f(x)", W, V, (-5, 5)),
    "3.7.4/3-7-4-1-ekstremumy/1": lambda: graph(lambda x: (x - 5) ** 2, DF, (-1, 9), (-1, 6), dots=(5,)),
    "3.7.4/3-7-4-1-ekstremumy/2": lambda: graph(bumps([-5, 1, 5], [-2, 3, -1]), "f(x)", W, V, (-5, 5), dots=(1,)),
    "3.7.4/p2/1": lambda: graph(lambda x: (x + 2) * (x - 3), DF, (-5, 6), (-7, 5), dots=(-2, 3)),
    "3.7.4/p2/2": lambda: graph(lambda x: (2 - x) * (x + 1), DF, (-5, 6), (-5, 4), dots=(-1, 2)),
    "3.7.4/p2/3": lambda: graph(lambda x: x * x * (x - 4), DF, (-3, 7), (-10, 3), dots=(0, 4)),
}


def secant(line, pts, x0, a, x, y):
    """Кривая и касательная line в точке x0; на касательной отмечены точки с абсциссами pts"""
    f = graph(line, None, x, y)
    f.curve(sample_curve(lambda t: line(t) + a * (t - x0) ** 2, *x, 400), ylim=y)
    f.items += [("dot", (p, line(p))) for p in pts]
    return f


# ------------------------------ №14 ------------------------------

def solid(points, body, lines=(), section=(), dots=(), labels=()):
    d = drawing(points, body, lines, section, dots)
    for a, b, t in labels:
        d.len(a, b, t)
    return d


def kub(lines=(), section=(), dots=(), edge=None, **extra):
    return solid({**CUBE, **extra}, BOX, lines, section, dots, [("A", "B", edge)] if edge else [])


def hexagon():
    """Сечение куба через середины шести рёбер"""
    p = [(0.5, 0, 0), (1, 0.5, 0), (1, 1, 0.5), (0.5, 1, 1), (0, 0.5, 1), (0, 0, 0.5)]
    return kub(section=[f"_{i}" for i in range(6)], **{f"_{i}": x for i, x in enumerate(p)})


def pentagon():
    """Сечение треугольной призмы, задевающее все пять граней"""
    p = pri()
    pl = geo3.plane(mid(p["A"], p["B"], 0.6), mid(p["A"], p["C"], 0.3), mid(p["B1"], p["C1"], 0.4))
    sec = geo3.section(list(p.values()), pl)
    assert len(sec) == 5
    return solid({**p, **{f"_{i}": x for i, x in enumerate(sec)}}, PRI, section=[f"_{i}" for i in range(5)])


def pyramid(lines=(), h=2.0, labels=(), section=(), dots=(), drop="O", **extra):
    return solid({k: x for k, x in {**pyr(h), **extra}.items() if k not in drop}, "SABCD", lines, section, dots, labels)


def hexa(top=True):
    p = {**HEXA, "O": (0, 0, 0)}
    if top:
        d = solid({**p, "S": (0, 0, 1.6)}, ["S", *"ABCDEF"], [("S", "O"), ("O", "B")], labels=[("S", "B", 5), ("A", "B", 4)])
        return d
    d = Draw(None, {**{n: (x[0], x[1]) for n, x in HEXA.items()}, "_o": (0, 0)}, flip=False)
    d.poly(list("ABCDEF"))
    for n in "ABCDEF":
        d.seg("_o", n)
    return d


def regular_triangle():
    d = Draw(None, {"A": (0, 0), "B": (1, 3 ** 0.5), "C": (2, 0), "H": (1, 0)}, flip=False)
    return d.poly(list("ABC")).seg("B", "H").right("H", "B", "C").len("A", "B", "a")


def parallel_planes():
    d = Solid({"_a": (0, 0, 0), "_b": (2, 0, 0), "_c": (2, 1.6, 0), "_d": (0, 1.6, 0), "_e": (0, 0, 1.1), "_f": (2, 0, 1.1), "_g": (2, 1.6, 1.1), "_h": (0, 1.6, 1.1),
               "_p": (0.8, 0, 0), "_q": (0.8, 1.6, 0), "_r": (1.3, 0, 1.1), "_s": (1.3, 1.6, 1.1)})
    d.face(["_p", "_q", "_s", "_r"]).poly(["_a", "_b", "_c", "_d"]).poly(["_e", "_f", "_g", "_h"])
    return d.seg("_p", "_q", width=3.2).seg("_r", "_s", width=3.2).seg("_p", "_r").seg("_q", "_s")


def shadow(angle="φ"):
    """Треугольник и его проекция на плоскость; угол между плоскостями отмечен"""
    d = on_plane([("_a", -0.1, -1), ("_b", -0.1, 1), ("_h", 1.2, 0), ("_m", -0.1, 0)], [("_a", "_b"), ("_a", "_h"), ("_b", "_h"), ("_m", "_h")], {"_c": (1.2, 0, 1.1)})
    d.face(["_a", "_b", "_c"])
    return d.seg("_a", "_c", width=2.2).seg("_b", "_c", width=2.2).seg("_m", "_c").seg("_c", "_h", dashed=True).ang("_c", "_m", "_h", angle)


def crossing():
    d = on_plane([("O", 0.9, 0), ("H", -0.3, 0), ("K", 1.5, 0)], [("H", "K")], {"A": (-0.3, 0, 0.9), "B": (1.5, 0, -0.45)})
    return d.seg("A", "O", width=2.4).seg("O", "B", dashed=True, width=2.4).seg("A", "H").seg("B", "K", dashed=True).len("A", "H", 3).len("B", "K", 1)


def normal_and_line():
    d = on_plane([("O", 0.6, 0)], (), {"_n": (0.6, 0, 1.2), "_l": (1.5, 0, 0.9)})
    d.items += [("arrow", d.p["O"], d.p["_n"], None)]
    d.lines.append((d.p["O"], d.p["_n"]))
    return d.seg("O", "_l", width=2.4)


def intercepts(a, b, c):
    """Плоскость, отсекающая на осях отрезки a, b, c: ось x к зрителю, y вправо, z вверх"""
    x, y, z = (0.7 + 0.8 * t / max(a, b, c) for t in (a, b, c))
    p = {"O": (0, 0, 0), "_1": (0, -1.6 * x, 0), "_2": (y, 0, 0), "_3": (0, 0, z), "_x": (0, -1.6 * x - 0.9, 0), "_y": (y + 0.6, 0, 0), "_z": (0, 0, z + 0.5)}
    d = Solid(p).face(["_1", "_2", "_3"]).poly(["_1", "_2", "_3"])
    for e, t, (dx, dy), n, at in (("_x", "x", (-0.13, 0), a, "_1"), ("_y", "y", (0, -0.13), b, "_2"), ("_z", "z", (-0.13, 0), c, "_3")):
        d.items.append(("arrow", d.p["O"], d.p[e], None))
        d.lines.append((d.p["O"], d.p[e]))
        q = (d.p[e][0] + dx, d.p[e][1] + dy)
        d.boxes.append((*q, 0.06, 0.07))
        d.items.append(("text", q, t, 16, True))
        d.len("O", at, n)
    return d


CENTER = (0.5, 0.5, 0)
PROOFS = {
    "4.11.1/4-11-1-1-secheniya/1": hexagon,
    "4.11.1/4-11-1-1-secheniya/2": SCENES[0].draw,
    "4.11.1/p2/1": lambda: kub(section="MNK", dots="MNK", M=(0.5, 0, 1), N=(1, 0.5, 1), K=(1, 0, 0.5)),
    "4.11.1/p2/2": lambda: kub(section=["A", "B", "C1", "D1"], edge=2),
    "4.11.1/p2/3": pentagon,
    "4.11.2/4-11-2-1-parallelnost/1": parallel_planes,
    "4.11.2/4-11-2-1-parallelnost/2": lambda: kub(section=["M", "N", "K", "P"], dots="MNKP", M=(0.3, 0, 0), N=(0.7, 1, 0), K=(0.7, 1, 1), P=(0.3, 0, 1)),
    "4.11.2/p2/1": lambda: pyramid(section="ABMN", dots="MN", labels=[("A", "B", 8)], M=(0.5, 0.5, 1.0), N=(-0.5, 0.5, 1.0)),
    "4.11.2/p2/2": lambda: kub(section="MNKP", dots="MNKP", edge=6, M=(0, 0, 0.5), N=(1, 0, 0.5), K=(1, 1, 0.5), P=(0, 1, 0.5)),
    "4.11.2/p2/3": hexagon,
    "4.11.3/4-11-3-1-perpendikulyarnost/1": lambda: on_plane([("O", 0.6, 0), ("_p", -0.1, -0.6), ("_q", 1.3, 0.6), ("_r", 0.1, 0.7), ("_s", 1.1, -0.7)],
                                                             [("_p", "_q"), ("_r", "_s")], {"_t": (0.6, 0, 1.2)}).seg("_t", "O", width=2.6),
    "4.11.3/4-11-3-1-perpendikulyarnost/2": lambda: kub([("B1", "D"), ("B", "D"), ("A", "C")]),
    "4.11.3/p2/1": lambda: kub([("B1", "D"), ("B", "D"), ("A", "C")]),
    "4.11.3/p2/2": lambda: pyramid([("S", "O"), ("A", "C")], drop="", dots="O"),
    "4.11.3/p2/3": lambda: drawing(box_points(1.6, 1.3, 1.1), BOX, [("A", "A1")], section="ABCD"),
    "4.11.4/4-11-4-1-karkasy/1": lambda: hexa(False),
    "4.11.4/4-11-4-1-karkasy/2": regular_triangle,
    "4.11.4/p2/1": lambda: kub([("A", "C"), ("A", "B1"), ("A", "D1"), ("C", "B1"), ("C", "D1"), ("B1", "D1")], edge=2),
    "4.11.4/p2/2": lambda: kub([("A", "C"), ("A", "B1"), ("A", "D1"), ("C", "B1"), ("C", "D1"), ("B1", "D1")], edge=3),
    "4.11.4/p2/3": hexa,
    "4.12.1/4-12-1-1-ugol/1": lambda: kub([("A", "A1"), ("B", "C")]),
    "4.12.1/p2/1": lambda: kub([("A", "B1"), ("B", "C1")]),
    "4.12.1/p2/2": lambda: kub([("A", "C"), ("B1", "D1")]),
    "4.12.1/p2/3": lambda: solid(pri(), PRI, [("A", "B"), ("A1", "C1")]),
    "4.12.2/4-12-2-1-rasstoyanie/1": lambda: pyr3(more=None),
    "4.12.2/4-12-2-1-rasstoyanie/2": lambda: on_plane([("H", 0.1, 0), ("K", 1.1, 0)], (), {"A": (0.1, 0, 0.9), "B": (1.1, 0, 0.9)}).seg("A", "B", width=2.4).seg("A", "H").seg("B", "K")
        .right("H", "A", "K").right("K", "B", "H"),
    "4.12.2/p2/1": lambda: kub(section=["A1", "B", "D"], dots="A", edge="√3"),
    "4.12.2/p2/3": lambda: pyramid([("S", "O"), ("A", "C")], h=2 ** 0.5, drop="", labels=[("A", "B", 2), ("S", "B", 2)]),
    "4.12.3/4-12-3-1-proekciya/1": lambda: slant(5, 75 ** 0.5, [("AM", 10), ("AH", 5)]),
    "4.12.3/4-12-3-1-proekciya/2": lambda: slant(5, 7, [("AM", "l"), ("AH", "ρ")]),
    "4.12.3/p2/1": lambda: kub([("A", "C1"), ("A", "C")], section="ABCD"),
    "4.12.3/p2/2": lambda: pyramid([("S", "O"), ("A", "C"), ("S", "C")], h=2 ** 0.5, drop="", dots="O"),
    "4.12.3/p2/3": crossing,
    "4.12.4/4-12-4-1-dvugrannyi/1": shadow,
    "4.12.4/4-12-4-1-dvugrannyi/2": shadow,
    "4.12.4/p2/2": lambda: shadow("60°"),
    "4.12.4/p2/1": lambda: pyramid([("S", "O"), ("O", "M"), ("S", "M")], h=3 ** 0.5, drop="", dots="M", labels=[("A", "B", 6), ("S", "O", "3√3")], M=(1, 0, 0)),
    "4.12.4/p2/3": lambda: kub(section=["A1", "B", "D"]),
    "4.12.5/4-12-5-1-skreshchivayushchiesya/1": lambda: kub([("A", "B"), ("C", "C1")], edge=5),
    "4.12.5/4-12-5-1-skreshchivayushchiesya/2": lambda: kub([("A", "A1"), ("B", "D"), ("A", "O")], dots="AO", O=CENTER),
    "4.12.5/p2/1": lambda: kub([("A", "A1"), ("B", "D")], edge=4),
    "4.12.5/p2/2": lambda: kub([("A", "A1"), ("C", "D")], edge=6),
    "4.12.5/p2/3": lambda: kub([("B", "D"), ("A1", "C1")], edge=2),
    "4.13.1/4-13-1-1-koordinaty/1": lambda: axes3(4, 4, 4).dot("C1"),
    "4.13.1/p2/1": lambda: axes3(6, 6, 6, {"M": (6, 3, 6)}),
    "4.13.1/p2/2": lambda: axes3(2, 3, 4).dot("C1"),
    "4.13.1/p2/3": lambda: pyramid([("S", "O"), ("A", "O"), ("S", "A")], h=1.5, drop="", dots="O", labels=[("A", "B", 4), ("S", "O", 3)]),
    "4.13.2/p2/3": lambda: kub([("A", "C1"), ("B", "D1")]),
    "4.13.3/p2/1": lambda: intercepts(2, 3, 6),
    "4.13.3/p2/3": lambda: intercepts(1, 1, 1),
    "4.13.4/4-13-4-1-normali/1": normal_and_line,
}


# ------------------------------ №17 ------------------------------

def flat(p, **kw):
    """Чертёж без зеркального отражения: он у вопроса один"""
    return pic(p, **kw)(random.Random(0), flip=False)


def by_sides(a, b, c):
    """Треугольник со сторонами BC = a, AC = b, AB = c, сторона BC горизонтальна"""
    t = sides(c, b, a)
    x, y = t["C"]
    return dict(B=(0, 0), C=(a, 0), A=(a - x, y))


def thales():
    u, w = on(1, 8), on(1, 48)
    p = {"O": (0, 0)} | {n: (u[0] * k, u[1] * k) for n, k in (("A", 2), ("B", 5))} | {n: (w[0] * k, w[1] * k) for n, k in (("C", 4), ("D", 10))}
    p |= {"_a": (u[0] * 5.8, u[1] * 5.8), "_b": (w[0] * 11, w[1] * 11)}
    return flat(p, segs="O_a O_b", bold="AC BD", lens=[("OA", "2"), ("AB", "3"), ("OC", "4"), ("CD", "?")])


def bisector(a, b, c, **kw):
    p = by_sides(a, b, c)
    p["L"] = lerp(p["B"], p["C"], c / (b + c))
    return flat(p, poly="ABC", segs="AL", angs="BAL LAC", **kw)


def medians():
    p = T(62, 50)
    p |= {"M": mid2(p["B"], p["C"]), "N": mid2(p["A"], p["C"]), "O": tuple(sum(p[k][i] for k in "ABC") / 3 for i in (0, 1))}
    return flat(p, poly="ABC", segs="AM BN", dots="O", tick="BM MC AN:2 NC:2")


def cevians():
    p = T(63, 51)
    o = tuple(p["A"][i] * 0.35 + p["B"][i] * 0.36 + p["C"][i] * 0.29 for i in (0, 1))
    p |= {"O": o, "L": lerp(p["B"], p["C"], 0.29 / 0.65), "M": lerp(p["C"], p["A"], 0.35 / 0.64), "K": lerp(p["A"], p["B"], 0.36 / 0.71)}
    return flat(p, poly="ABC", segs="AL BM CK", dots="O")


def menelaus():
    p = T(62, 50)
    p |= {"K": lerp(p["A"], p["B"], 1 / 3), "M": mid2(p["B"], p["C"])}
    p["O"] = lerp(p["C"], p["K"], 0.75)
    return flat(p, poly="ABC", segs="AM CK", dots="O", tick="BM MC", lens=[("AK", "x"), ("KB", "2x")])


def right_heights():
    p = dict(C=(0, 0), A=(0, 3), B=(4, 0))
    p["K"] = foot(p["C"], p["A"], p["B"])
    return flat(p, poly="ABC", segs="CK", right="CAB KCB")


def ortho(be, ga, circle=True, **kw):
    p = heights(be, ga)
    o, rad = circum(p["A"], p["B"], p["C"])
    p["O"] = o
    return flat(p, **{"poly": "ABC", "segs": "AA1 BB1 CC1", "right": "A1AC B1BC C1CB", "dots": "H", **({"circles": [(o, rad)]} if circle else {}), **kw})


def nine_points():
    p = heights(74, 42)
    o, rad = circum(p["A"], p["B"], p["C"])
    p |= {"M": mid2(p["B"], p["C"]), "N": mid2(p["A"], p["C"]), "K": mid2(p["A"], p["B"])}
    c, half = circum(p["M"], p["N"], p["K"])
    assert abs(half - rad / 2) < 1e-9
    return flat(p, poly="ABC", segs="AA1 BB1 CC1", dots="A1B1C1MNK", circles=[(o, rad), (c, half)])


def outer(a, b, c, lens=(), radius=False):
    p = by_sides(a, b, c)
    j, rad = center(p["A"], p["B"], p["C"], -1)
    p |= {"J": j, "L": foot(j, p["B"], p["C"]), "N": foot(j, p["A"], p["B"]), "M": foot(j, p["A"], p["C"])}
    more = {"dash": "JL", "right": "LJB"} if radius else {}
    return flat(p, segs="AN AM BC", dots="NLMJ" if radius else "NLM", circles=[(j, rad)], lens=lens, **more)


def two(big, small, dist, chord=False, **kw):
    """Две окружности с заданным расстоянием между центрами"""
    p = dict(O=(0, 0), Q=(dist, 0))
    return flat(p, segs="OQ", dots="OQ", circles=[((0, 0), big), ((dist, 0), small)], **kw)


def common_tangent():
    p = two_touching(9, 4)
    return flat(p, segs="OQ OA QB", bold="AB", dots="OQ", right="AOB BQA", circles=[(p["O"], 9), (p["Q"], 4)], lens=[("OA", "9"), ("QB", "4")])


def common_chord():
    p = two_crossing(17, 10, 8)
    return flat(p, segs="OQ OA QA", bold="AB", dots="OQ", circles=[(p["O"], 17), (p["Q"], 10)], lens=[("OA", "17"), ("QA", "10")])


def median_of(a, b, c, lens):
    p = by_sides(a, b, c)
    p["M"] = mid2(p["B"], p["C"])
    return flat(p, poly="ABC", bold="AM", tick="BM MC", lens=lens)


def inscribed(points, **kw):
    return flat(points, poly="ABCD", segs="AC BD", circles=[((0, 0), 1)], **kw)


def trident(**kw):
    p = T(66, 48)
    o, rad = circum(p["A"], p["B"], p["C"])
    p["I"] = center(p["A"], p["B"], p["C"])[0]
    p["W"] = second(p["A"], p["I"], o)
    return flat(p, poly="ABC", segs="AW", angs="BAI IAC", circles=[(o, rad)], **kw)


PLANIMETRY = {
    "4.10.1/4-10-1-1-falez/1": thales,
    "4.10.1/4-10-1-1-falez/2": lambda: bisector(6, 6, 4.4),
    "4.10.1/4-10-1-2-menelai/1": medians,
    "4.10.1/4-10-1-2-menelai/2": cevians,
    "4.10.1/p3/1": lambda: bisector(20, 15, 10, lens=[("AB", "10"), ("AC", "15")]),
    "4.10.1/p3/2": medians,
    "4.10.1/p3/3": menelaus,
    "4.10.2/4-10-2-1-ortocentr/1": right_heights,
    "4.10.2/4-10-2-1-ortocentr/2": lambda: ortho(64, 52, circle=False),
    "4.10.2/p2/1": lambda: ortho(68, 52, segs="AO", bold="AH", right="", dots="HO", lens=[("AO", "5")]).ang("B", "A", "C", None),
    "4.10.2/p2/2": nine_points,
    "4.10.2/p2/3": lambda: ortho(60, 60, circle=False),
    "4.10.3/4-10-3-1-vnevpisannaya/1": lambda: outer(7, 8, 6.4),
    "4.10.3/4-10-3-1-vnevpisannaya/2": lambda: outer(7, 8, 6.4, radius=True),
    "4.10.3/p2/1": lambda: outer(13, 12, 5, radius=True, lens=[("AB", "5"), ("AC", "12")]),
    "4.10.3/p2/2": lambda: outer(3, 5, 4, radius=True, lens=[("AB", "4"), ("AC", "5")]),
    "4.10.3/p2/3": lambda: outer(7, 9, 8),
    "4.10.4/4-10-4-1-okruzhnosti/1": lambda: two(5, 3, 8),
    "4.10.4/4-10-4-1-okruzhnosti/2": lambda: two(7, 2, 5),
    "4.10.4/p2/1": common_tangent,
    "4.10.4/p2/2": common_chord,
    "4.10.4/p2/3": lambda: two(8, 3, 5),
    "4.10.5/4-10-5-1-ptolemei/1": lambda: median_of(8, 5, 5, [("AB", "5"), ("AC", "5")]),
    "4.10.5/4-10-5-1-ptolemei/2": lambda: inscribed(dict(A=on(1, 205), B=on(1, 125), C=on(1, 35), D=on(1, 320))),
    "4.10.5/4-10-5-2-trezubec/1": lambda: trident(dots="IW"),
    "4.10.5/4-10-5-2-trezubec/2": lambda: trident(dots="IW", bold="WB WC"),
    "4.10.5/p3/1": lambda: median_of(8, 9, 7, [("AB", "7"), ("AC", "9")]),
    "4.10.5/p3/2": lambda: inscribed({k: (x, y) for k, x, y in (("A", -.8, -.6), ("B", -.8, .6), ("C", .8, .6), ("D", .8, -.6))}, lens=[("AD", "8"), ("AB", "6")]),
    "4.10.5/p3/3": lambda: inscribed({k: on(1, t) for k, t in zip("ABCD", (225, 135, 45, 315))}, lens=[("AD", "a"), ("AB", "a")]),
}

FIGS = {**SOLIDS, **DERIVATIVES, **PROOFS, **PLANIMETRY}


def file_name(key) -> str:
    return "lesson-" + key.replace("/", "-").replace(".", "-") + ".svg"


def apply(bank):
    """Рисунки к вопросам уроков и отсев DROP. Файлы пишутся в review_gen.FIGURES"""
    bank = [x for x in bank if x["key"] not in DROP]
    by_key = {x["key"]: x for x in bank}
    missing = [k for k in FIGS if k not in by_key]
    assert not missing, f"нет вопросов для рисунков: {missing}"
    for key, make in FIGS.items():
        name = file_name(key)
        (review_gen.FIGURES / name).write_text(make().svg(), encoding="utf-8", newline="\n")
        by_key[key]["figure"] = name
    return bank
