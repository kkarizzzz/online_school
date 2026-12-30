"""Чертёж к задаче по планиметрии с автоматической расстановкой подписей.

Точки задаются в истинных размерах задачи, поэтому рисунок пропорционален условию, а ответ можно проверить измерением
по самим точкам (check). Подписи вершин, длин и углов ставятся туда, где не задевают линии и друг друга; если места
нет, чертёж не годится — Clash, и шаблон пробует другие числа.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.bankgen.figures import Figure  # noqa: E402

UNIT = 100   # пикселей в единице чертежа после приведения к рамке
PAD = 10


class Clash(Exception):
    """Подпись некуда поставить"""


def angle(p, v, q) -> float:
    a = math.atan2(p[1] - v[1], p[0] - v[0]) - math.atan2(q[1] - v[1], q[0] - v[0])
    a = abs(math.degrees(a)) % 360
    return min(a, 360 - a)


def area(*pts) -> float:
    return abs(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2


def cross_lines(a, b, c, d):
    """Точка пересечения прямых ab и cd"""
    k = (a[0] - b[0]) * (c[1] - d[1]) - (a[1] - b[1]) * (c[0] - d[0])
    m, n = a[0] * b[1] - a[1] * b[0], c[0] * d[1] - c[1] * d[0]
    return ((m * (c[0] - d[0]) - (a[0] - b[0]) * n) / k, (m * (c[1] - d[1]) - (a[1] - b[1]) * n) / k)


def _hits(rect, a, b, m) -> bool:
    """Отрезок ab задевает прямоугольник (cx, cy, hw, hh), расширенный на m"""
    x0, x1, y0, y1 = rect[0] - rect[2] - m, rect[0] + rect[2] + m, rect[1] - rect[3] - m, rect[1] + rect[3] + m
    t0, t1 = 0.0, 1.0
    dx, dy = b[0] - a[0], b[1] - a[1]
    for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
        if abs(p) < 1e-12:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
    return t0 <= t1


def _ring_hits(rect, c, r, m) -> bool:
    dx, dy = abs(rect[0] - c[0]), abs(rect[1] - c[1])
    near = math.hypot(max(dx - rect[2], 0), max(dy - rect[3], 0))
    far = math.hypot(dx + rect[2], dy + rect[3])
    return near - m <= r <= far + m


class Draw:
    reach = (0.14, 0.18)   # на каком расстоянии от точки может стоять её имя

    def __init__(self, r, pts: dict, circles=(), flip=True, size=(2.7, 1.95)):
        """pts: имя -> точка; имена с «_» не подписываются. circles: [(центр — имя или точка, радиус)]"""
        self.raw = dict(pts)
        at = [(self.raw[c] if isinstance(c, str) else c, rad) for c, rad in circles]
        box = list(pts.values()) + [(c[0] + i * rad, c[1] + j * rad) for c, rad in at for i in (-1, 1) for j in (-1, 1)]
        w = max(p[0] for p in box) - min(p[0] for p in box)
        h = max(p[1] for p in box) - min(p[1] for p in box)
        k = min(size[0] / max(w, 1e-9), size[1] / max(h, 1e-9))
        sx = -k if flip and r.random() < 0.5 else k
        self.tr = lambda p: (p[0] * sx, p[1] * k)
        self.p = {n: self.tr(p) for n, p in self.raw.items()}
        self.items, self.lines, self.boxes, self.req = [], [], [], []
        self.rings = [(self.tr(c), rad * k) for c, rad in at]
        self.dots: list[str] = []

    # ---- линии
    def seg(self, a, b, dashed=False, width=1.6):
        self.items.append(("seg", self.p[a], self.p[b], dashed, width))
        self.lines.append((self.p[a], self.p[b]))
        return self

    def vec(self, *pairs):
        """vec("AB", "AC") — векторы стрелками"""
        for s in pairs:
            self.items.append(("arrow", self.p[s[0]], self.p[s[1]], None))
            self.lines.append((self.p[s[0]], self.p[s[1]]))
        return self

    def segs(self, *pairs, **kw):
        """segs("AB", "BC") — концы однобуквенные"""
        for s in pairs:
            self.seg(s[0], s[1], **kw)
        return self

    def poly(self, names):
        for a, b in zip(names, names[1:] + names[:1]):
            self.seg(a, b)
        return self

    def curve(self, pts, width=3.6):
        q = [self.tr(p) for p in pts]
        self.items.append(("curve", q, width, False))
        return self

    def fill(self, pts):
        self.items.insert(0, ("fill", [self.tr(p) for p in pts]))
        return self

    def dot(self, *names):
        self.dots += names
        return self

    # ---- отметки
    def right(self, v, a, b):
        self.items.append(("right", v, a, b, 0.12))
        p, q, w = self.p[a], self.p[b], self.p[v]
        self._mark(w, p, q, 0.14)
        return self

    def _mark(self, v, a, b, rad):
        ua, ub = ([(x[i] - v[i]) / math.dist(x, v) for i in (0, 1)] for x in (a, b))
        s, e = ((v[0] + u[0] * rad, v[1] + u[1] * rad) for u in (ua, ub))
        m = (ua[0] + ub[0], ua[1] + ub[1])
        n = math.hypot(*m) or 1
        c = (v[0] + m[0] / n * rad, v[1] + m[1] / n * rad)
        self.lines += [(s, c), (c, e)]

    def ang(self, a, v, b, text=None, count=1):
        self.items.append(("arc", v, a, b, 0.18, count))
        self._mark(self.p[v], self.p[a], self.p[b], 0.16 + 0.05 * (count - 1))
        if text is not None:
            self.req.append(("ang", v, a, b, str(text)))
        return self

    def tick(self, a, b, count=1):
        self.items.append(("tick", a, b, count))
        p, q = self.p[a], self.p[b]
        m, d = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), math.dist(p, q)
        n = (-(q[1] - p[1]) / d * 0.07, (q[0] - p[0]) / d * 0.07)
        self.lines.append(((m[0] - n[0], m[1] - n[1]), (m[0] + n[0], m[1] + n[1])))
        return self

    def len(self, a, b, text):
        self.req.append(("len", a, b, str(text)))
        return self

    # ---- проверка ответа измерением
    def ok(self, measured, right):
        assert math.isclose(measured, float(right), rel_tol=1e-6, abs_tol=1e-6), f"по чертежу {measured}, ответ {right}"
        return self

    def dist(self, a, b):
        return math.dist(self.raw[a], self.raw[b])

    def angle(self, s):
        return angle(*(self.raw[c] for c in s))

    def area(self, names):
        return area(*(self.raw[c] for c in names))

    # ---- подписи
    def _free(self, rect, m) -> bool:
        return not (any(_hits(rect, a, b, m) for a, b in self.lines)
                    or any(_ring_hits(rect, c, rad, m) for c, rad in self.rings)
                    or any(abs(rect[0] - o[0]) < rect[2] + o[2] + m and abs(rect[1] - o[1]) < rect[3] + o[3] + m for o in self.boxes)
                    or any(abs(rect[0] - q[0]) < rect[2] + m + 0.02 and abs(rect[1] - q[1]) < rect[3] + m + 0.02
                           for q in (self.p[n] for n in self.dots)))

    @staticmethod
    def _size(text, px):
        return (sum(0.3 if c in ",.°" else 0.55 for c in text) * px / UNIT / 2, px * 0.36 / UNIT)

    def _put(self, options, text, px, italic, margins):
        for m in margins:
            for x, y in options:
                rect = (x, y, *self._size(text, px))
                if self._free(rect, m):
                    self.boxes.append(rect)
                    self.items.append(("text", (x, y), text, px, italic))
                    return
        raise Clash(text)

    def svg(self) -> str:
        named = [q for n, q in self.p.items() if not n.startswith("_")]
        if any(math.dist(p, q) < 0.16 for i, p in enumerate(named) for q in named[i + 1:]):
            raise Clash("точки слились")
        cx = sum(p[0] for p in self.p.values()) / len(self.p)
        cy = sum(p[1] for p in self.p.values()) / len(self.p)
        if self.rings:
            cx, cy = self.rings[0][0]
        for kind, v, a, b, text in [q for q in self.req if q[0] == "ang"]:
            o, p, q = self.p[v], self.p[a], self.p[b]
            t1, t2 = math.atan2(p[1] - o[1], p[0] - o[0]), math.atan2(q[1] - o[1], q[0] - o[0])
            d = (t2 - t1 + math.pi) % (2 * math.pi) - math.pi
            cand = [(o[0] + rad * math.cos(t1 + d * k), o[1] + rad * math.sin(t1 + d * k))
                    for rad in [0.26 + 0.04 * i for i in range(13)] for k in (0.5, 0.42, 0.58, 0.34, 0.66)]
            self._put(cand, text, 15, False, (0.03, 0.015))
        for n, o in self.p.items():
            if n.startswith("_"):
                continue
            base = math.atan2(o[1] - cy, o[0] - cx) if math.dist(o, (cx, cy)) > 1e-6 else -math.pi / 2
            turns = sorted(range(24), key=lambda i: min(i, 24 - i))
            cand = [(o[0] + rad * math.cos(base + i * math.pi / 12), o[1] + rad * math.sin(base + i * math.pi / 12))
                    for rad in self.reach for i in turns]
            self._put(cand, n[0] + "₁₂"[int(n[1]) - 1] if len(n) > 1 else n, 18, True, (0.05, 0.03, 0.012))
        for kind, a, b, text in [q for q in self.req if q[0] == "len"]:
            p, q = self.p[a], self.p[b]
            d = math.dist(p, q)
            nx, ny = -(q[1] - p[1]) / d, (q[0] - p[0]) / d
            hw, hh = self._size(text, 15)
            off = abs(nx) * hw + abs(ny) * hh + 0.045
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            side = 1 if (m[0] - cx) * nx + (m[1] - cy) * ny >= 0 else -1
            cand = [(p[0] + (q[0] - p[0]) * t + s * nx * (off + e), p[1] + (q[1] - p[1]) * t + s * ny * (off + e))
                    for e in (0, 0.04) for t in (0.5, 0.42, 0.58, 0.35, 0.65, 0.27, 0.73) for s in (side, -side)]
            self._put(cand, text, 15, False, (0.03, 0.015))

        box = list(self.p.values()) + [(c[0] + i * rad, c[1] + j * rad) for c, rad in self.rings for i in (-1, 1) for j in (-1, 1)]
        box += [(x + i * hw, y + j * (hh + 0.03)) for x, y, hw, hh in self.boxes for i in (-1, 1) for j in (-1, 1)]
        w = max(p[0] for p in box) - min(p[0] for p in box)
        h = max(p[1] for p in box) - min(p[1] for p in box)
        f = Figure(width=w * UNIT + 2 * PAD, height=h * UNIT + 2 * PAD, pad=PAD)
        f.points = dict(self.p)
        f.extra_bounds = box
        for c, rad in self.rings:
            f.items.append(("circle", c, rad, False))
        f.items += self.items
        for n in self.dots:
            f.items.append(("dot", self.p[n]))
        # заливка — под линиями
        f.items.sort(key=lambda i: i[0] != "fill")
        return f.svg()
