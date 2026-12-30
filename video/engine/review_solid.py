"""Чертежи тел для №3: многогранники, цилиндр, конус, шар и их комбинации.

Solid строится по координатам в пространстве: невидимые линии находятся расчётом (точка закрыта, если луч к зрителю
идёт сквозь тело) и рисуются пунктиром. Round — плоский чертёж тела вращения. Подписи расставляет Draw.
"""
import math

from review_draw import Draw

from app.bankgen.figures import proj
from app.bankgen.geo3 import dot, hull_edges, hull_faces

K, DEG = 0.45, 35
EYE = (K * math.cos(math.radians(DEG)), -1.0, K * math.sin(math.radians(DEG)))   # направление на зрителя
FLAT = 0.3      # сжатие оснований тел вращения


class Solid(Draw):
    def __init__(self, pts: dict, size=(2.7, 2.1)):
        self.q = dict(pts)
        super().__init__(None, {n: proj(*p, k=K, deg=DEG) for n, p in pts.items()}, flip=False, size=size)
        self.planes, self.blocks = [], []

    def body(self, names):
        """Выпуклый многогранник с вершинами names и все его рёбра"""
        names = list(names)
        ps = [self.q[n] for n in names]
        self.planes = [pl for pl, _ in hull_faces(ps)]
        for i, j in sorted(hull_edges(ps)):
            self.line(names[i], names[j], 1.6)
        return self

    def covered(self, p) -> bool:
        if self.planes:
            s = tuple(a + 0.004 * e for a, e in zip(p, EYE))
            return all(dot(n, s) < d - 1e-6 for n, d in self.planes)
        for lo, hi in self.blocks:      # луч к зрителю проходит сквозь параллелепипед
            t0, t1 = 0.0, 1e9
            for a, e, l, h in zip(p, EYE, lo, hi):
                x, y = sorted(((l - a) / e, (h - a) / e))
                t0, t1 = max(t0, x), min(t1, y)
            if t1 - t0 > 1e-4:
                return True
        return False

    def line(self, a, b, width=3.4):
        mid = tuple((x + y) / 2 for x, y in zip(self.q[a], self.q[b]))
        return self.seg(a, b, dashed=self.covered(mid), width=width)

    def broken(self, a, b, m=60):
        """Ребро, закрытое телом только частично"""
        A, B = self.q[a], self.q[b]
        at = lambda t: tuple(x + (y - x) * t for x, y in zip(A, B))   # noqa: E731
        state = [self.covered(at((i + 0.5) / m)) for i in range(m)]
        start = 0
        for i in range(1, m + 1):
            if i == m or state[i] != state[start]:
                p, q = (self.tr(proj(*at(t), k=K, deg=DEG)) for t in (start / m, i / m))
                self.items.append(("seg", p, q, state[start], 1.6))
                self.lines.append((p, q))
                start = i
        return self

    def face(self, names):
        self.fill([self.raw[n] for n in names])
        return self


class Round(Draw):
    def __init__(self, pts, circles=(), size=(2.4, 2.0)):
        super().__init__(None, pts, circles=circles, flip=False, size=size)

    def ell(self, c, rx, back="dashed", front="solid", flat=FLAT):
        o = self.p[c]
        a, b = self.tr((rx, 0))[0], self.tr((0, rx * flat))[1]
        self.items.append(("ellipse", o, a, b, back, front))
        ring = [(o[0] + a * math.cos(math.pi * i / 12), o[1] + b * math.sin(math.pi * i / 12)) for i in range(25)]
        self.lines += list(zip(ring, ring[1:]))
        return self


# ------------------------------ многогранники ------------------------------

def fit(*v):
    """Размеры для чертежа: порядок сохраняется, но слишком тонких тел не бывает"""
    m = max(v)
    return [0.7 + 1.3 * x / m for x in v]


def box_points(a, b, c) -> dict:
    p = {"A": (0, 0, 0), "B": (a, 0, 0), "C": (a, b, 0), "D": (0, b, 0)}
    return {**p, **{k + "1": (x, y, c) for k, (x, y, _) in p.items()}}


BOX = ["A", "B", "C", "D", "A1", "B1", "C1", "D1"]


def box(a=1, b=1, c=1, extra=None) -> Solid:
    return Solid({**box_points(a, b, c), **(extra or {})}).body(BOX)


def box_of(a, b, c, labels=(), extra=None) -> Solid:
    """Параллелепипед с размерами a (AB), b (AD), c (AA₁); labels — подписи этих рёбер"""
    x, y, z = fit(a, b, c)
    d = box(x, 1.5 * y, z, extra(x, 1.5 * y, z) if extra else None)
    for (u, v), t in zip((("A", "B"), ("B", "C"), ("A", "A1")), labels):
        if t is not None:
            d.len(u, v, t)
    return d


def pyramid4(half, h, lines=(), labels=(), names=("O", "M")) -> Solid:
    """Правильная SABCD: half — половина стороны, O — центр, M — середина BC. Пропорции настоящие"""
    p = {"S": (0, 0, h), "A": (-half, -half, 0), "B": (half, -half, 0), "C": (half, half, 0), "D": (-half, half, 0)}
    more = {"O": (0, 0, 0), "M": (half, 0, 0)}
    d = Solid({**p, **{n: more[n] for n in names}}).body("SABCD")
    for s in lines:
        d.line(s[0], s[1], 1.8)
    for s, t in labels:
        d.len(s[0], s[1], t)
    return d


def prism3(a, b, h, extra=None) -> Solid:
    """Прямая призма, в основании прямоугольный треугольник: C — прямой угол, CA вдоль x, CB вглубь"""
    p = {"C": (0, 0, 0), "A": (a, 0, 0), "B": (0, b, 0)}
    p.update({k + "1": (x, y, h) for k, (x, y, _) in list(p.items())})
    return Solid({**p, **(extra or {})}).body(["A", "B", "C", "A1", "B1", "C1"])


def ring(n, R=1.0, z=0.0, turn=0.0):
    return [(R * math.cos(2 * math.pi * i / n + turn), R * math.sin(2 * math.pi * i / n + turn), z) for i in range(n)]


def slab(profile, depth, blocks) -> Solid:
    """Тело с прямыми углами: профиль (ломаная в плоскости x, z), вытянутый вглубь на depth; blocks — его части-прямоугольники"""
    pts = {}
    for i, (x, z) in enumerate(profile):
        pts[f"_f{i}"], pts[f"_b{i}"] = (x, 0, z), (x, depth, z)
    d = Solid(pts)
    d.blocks = [((x0, 0, z0), (x1, depth, z1)) for x0, z0, x1, z1 in blocks]
    m = len(profile)
    for i in range(m):
        for u, v in ((f"_f{i}", f"_f{(i + 1) % m}"), (f"_b{i}", f"_b{(i + 1) % m}"), (f"_f{i}", f"_b{i}")):
            d.broken(u, v)
    return d


# ------------------------------ тела вращения ------------------------------

def round_points(R, H, x=0.0, s="") -> dict:
    """Точки цилиндра с центром нижнего основания (x, 0); s — отметка, чтобы на чертеже уместились два тела"""
    return {f"_o{s}": (x, 0), f"_l{s}": (x - R, 0), f"_r{s}": (x + R, 0), f"_u{s}": (x, H), f"_v{s}": (x - R, H), f"_w{s}": (x + R, H),
            f"_n{s}": (x, -R * FLAT), f"_t{s}": (x, H + R * FLAT)}


def cylinder_on(d, R, s="", axis=False):
    d.ell(f"_o{s}", R).ell(f"_u{s}", R, back="solid")
    d.seg(f"_l{s}", f"_v{s}").seg(f"_r{s}", f"_w{s}")
    if axis:
        d.seg(f"_o{s}", f"_u{s}", dashed=True, width=1.2)
    return d


def cone_on(d, R, s=""):
    d.ell(f"_o{s}", R)
    return d.seg(f"_l{s}", f"_u{s}").seg(f"_r{s}", f"_u{s}")


def tall(R, H, lo=0.7, hi=2.6):
    """Высота на чертеже при радиусе 1"""
    return min(hi, max(lo, H / R))


def cylinder(R, H, r_text=None, h_text=None) -> Round:
    h = tall(R, H)
    d = cylinder_on(Round(round_points(1, h)), 1, axis=True)
    d.dots.append("_o")
    if r_text is not None:
        d.seg("_o", "_r", dashed=True, width=1.4).len("_o", "_r", r_text)
    if h_text is not None:
        d.len("_l", "_v", h_text)
    return d


def cone(R, H, r_text=None, h_text=None, l_text=None) -> Round:
    h = tall(R, H, 0.8)
    p = round_points(1, h)
    del p["_t"], p["_v"], p["_w"]
    d = cone_on(Round(p), 1)
    d.seg("_o", "_u", dashed=True, width=1.4).seg("_o", "_r", dashed=True, width=1.4).right("_o", "_u", "_r")
    for (a, b), t in ((("_o", "_r"), r_text), (("_o", "_u"), h_text), (("_r", "_u"), l_text)):
        if t is not None:
            d.len(a, b, t)
    return d


def ball(r_text=None) -> Round:
    d = Round({"O": (0, 0), "_r": (1, 0)}, circles=[((0, 0), 1)]).ell("O", 1)
    d.dots.append("O")
    if r_text is not None:
        d.seg("O", "_r", dashed=True, width=1.4).len("O", "_r", r_text)
    return d
