"""Планиметрия по чертежу: треугольники, четырёхугольники, окружность — свойства, которые нужны в №1 и №17 ЕГЭ.

Вопросы короткие, на одно свойство. Каждый чертёж построен в истинных пропорциях, и ответ сверяется измерением
по точкам (Draw.ok): ошибка в формуле останавливает сборку. Темы 4.1–4.5 в программе без номера ЕГЭ,
поэтому номер (1) указан у самих шаблонов.
"""
import math
from fractions import Fraction as F

from review_draw import Clash, Draw, angle, area, cross_lines
from review_gen import dec, gen, num

from app.bankgen.figures import bisector_foot, foot, lerp, mid, polar, tri_from_angles  # путь добавляет review_draw

R2, R3 = math.sqrt(2), math.sqrt(3)


def plane(name, lesson, count=40, kind="calc"):
    def wrap(fn):
        @gen(name, lesson, count=count, kind=kind, tasks=None if lesson.startswith(("4.6.", "4.10.")) else [1],
             easy=lesson not in ("4.10.2", "4.10.3", "4.10.4", "4.10.5"))
        def make(r):
            try:
                got = fn(r)
                if got is None:
                    return None, [], ""
                q, opts, why, d = got
                return q, opts, why, d.svg()
            except Clash:
                return None, [], ""
        return fn
    return wrap


def opts(right, wrong, r, fmt=None, top=None):
    """Правильный и три неверных: сначала типичные ошибки, потом соседние числа. Все положительные"""
    fmt = fmt or (lambda x: dec(F(x)) if F(x).denominator in (1, 2, 4, 5, 10, 20) else num(F(x)))
    right = F(right)
    seen, out = {fmt(right)}, []
    typical = [F(w) for w in wrong if w is not None]
    r.shuffle(typical)
    step = max(1, round(right / 8))
    for w in typical + [right + step, right - step, right + 2 * step, right - 2 * step, right + 3 * step, right + 4 * step]:
        if w > 0 and (top is None or w < top) and fmt(w) not in seen and len(out) < 3:
            seen.add(fmt(w))
            out.append(fmt(w))
    return [fmt(right), *out]


def degs(right, wrong, r, top=180):
    return opts(right, [*wrong, right + 10, right - 10, right + 20, right - 20], r, lambda x: f"{dec(x)}°", top)


def say(right, pool, r):
    rest = [x for x in dict.fromkeys(pool) if x != right]
    r.shuffle(rest)
    return [right, *rest[:3]]


def n(x) -> str:
    return dec(F(x))


def tri(al, be, base=1.0):
    a, b, c = tri_from_angles(al, be, base)
    return dict(A=a, B=b, C=c)


def sides(a, b, c):
    """Треугольник по сторонам: a = BC, b = CA, c = AB, сторона AB на оси"""
    x = (b * b + c * c - a * a) / (2 * c)
    return dict(A=(0, 0), B=(c, 0), C=(x, math.sqrt(b * b - x * x)))


def on(R, t):
    return polar((0, 0), R, t)


# треугольники с целой площадью: (a, b, c, площадь)
def _heron():
    out = []
    for c in range(6, 31):
        for a in range(5, 31):
            for b in range(5, 31):
                q = (a + b + c) * (a + b - c) * (a - b + c) * (b + c - a)
                if q > 0 and math.isqrt(q) ** 2 == q and math.isqrt(q) % 4 == 0 and a * a + b * b > c * c and b * b + c * c > a * a and a * a + c * c > b * b:
                    if 0.45 < math.isqrt(q) / 2 / c / c < 1.1:     # не слишком плоский и не слишком высокий
                        out.append((a, b, c, math.isqrt(q) // 4))
    return out


HERON = _heron()
TRIPLES = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20), (7, 24, 25), (15, 20, 25), (10, 24, 26)]


# ====================================== углы и треугольник ======================================

@plane("pl-adjacent", "4.1.2", 40)
def _(r):
    a = r.randrange(35, 146, 5)
    if abs(a - 90) < 10:
        return None
    pts = dict(A=(-1.3, 0), B=(1.3, 0), O=(0, 0), C=polar((0, 0), 1.2, a))
    if r.random() < 0.5:
        d = Draw(r, pts).segs("AB", "OC").ang("B", "O", "C", f"{a}°").ang("A", "O", "C", "?", 2)
        return ("Углы AOC и COB смежные. Найдите ∠AOC.", degs(180 - a, [a, abs(90 - a), 180 - a // 2], r),
                f"Сумма смежных углов 180°: 180° − {a}° = {180 - a}°.", d.ok(d.angle("AOC"), 180 - a))
    pts["K"] = polar((0, 0), 1.1, a + (180 - a) / 2)
    half = F(180 - a, 2)
    d = Draw(r, pts).segs("AB", "OC", "OK").ang("B", "O", "C", f"{a}°").ang("A", "O", "K", count=2).ang("K", "O", "C", count=2)
    return ("OK — биссектриса угла AOC. Найдите ∠KOC.", degs(half, [180 - a, F(a, 2), a], r),
            f"∠AOC = 180° − {a}° = {180 - a}°, биссектриса делит его пополам: {n(half)}°.", d.ok(d.angle("KOC"), half))


@plane("pl-tri-exterior", "4.2.1", 50)
def _(r):
    al, be = r.randrange(35, 80, 3), r.randrange(30, 75, 3)
    t = tri(al, be)
    t["D"] = (t["B"][0] + 0.45, 0)
    d = Draw(r, t).poly("ABC").segs("BD").ang("C", "B", "D", "?" if r.random() < 0.5 else None, 2)
    ga, ext = 180 - al - be, 180 - be
    if d.req:
        d.ang("B", "A", "C", f"{al}°").ang("A", "C", "B", f"{ga}°")
        return ("Найдите внешний угол CBD треугольника ABC.", degs(ext, [be, ga, abs(ga - al), 180 - al], r),
                f"Внешний угол равен сумме двух внутренних, не смежных с ним: {al}° + {ga}° = {ext}°.", d.ok(d.angle("CBD"), ext))
    d.req.append(("ang", "B", "C", "D", f"{ext}°"))
    d.ang("B", "A", "C", f"{al}°").ang("A", "C", "B", "?")
    return ("CBD — внешний угол треугольника ABC. Найдите ∠C.", degs(ga, [be, ext, 180 - ext + al, 180 - al], r),
            f"Внешний угол равен сумме углов A и C: ∠C = {ext}° − {al}° = {ga}°.", d.ok(d.angle("ACB"), ga))


@plane("pl-side-angle", "4.2.4", 36, "theory")
def _(r):
    s = r.sample(range(5, 14), 3)
    a, b, c = s
    if a + b <= c + 1 or b + c <= a + 1 or a + c <= b + 1 or min(abs(a - b), abs(b - c), abs(a - c)) < 2:
        return None
    d = Draw(r, sides(a, b, c)).poly("ABC").len("B", "C", a).len("C", "A", b).len("A", "B", c)
    big = r.random() < 0.5
    pick = (max if big else min)(("∠A", a), ("∠B", b), ("∠C", c), key=lambda x: x[1])
    return (f"Какой угол треугольника ABC {'наибольший' if big else 'наименьший'}?", say(pick[0], ["∠A", "∠B", "∠C"], r),
            f"Против {'большей' if big else 'меньшей'} стороны лежит {'больший' if big else 'меньший'} угол: сторона {pick[1]} — против {pick[0]}.", d)


@plane("pl-congruent", "4.2.2", 24, "theory")
def _(r):
    kind = r.choice(["two", "side", "three"])
    t = tri(r.randrange(48, 75), r.randrange(40, 62))
    shift = 1.45
    pts = {**t, **{k + "1": (p[0] + shift, p[1]) for k, p in t.items()}}
    d = Draw(r, pts, size=(3.0, 1.9)).poly("ABC").poly(["A1", "B1", "C1"])
    for s in ("", "1"):
        A, B, C = "A" + s, "B" + s, "C" + s
        if kind == "three":
            d.tick(A, B, 1).tick(B, C, 2).tick(A, C, 3)
        elif kind == "two":
            d.tick(A, B, 1).tick(A, C, 2).ang(B, A, C)
        else:
            d.tick(A, B, 1).ang(B, A, C).ang(A, B, C, count=2)
    names = {"two": "по двум сторонам и углу между ними", "side": "по стороне и двум прилежащим углам", "three": "по трём сторонам"}
    return ("Равные элементы отмечены на рисунке. По какому признаку равны треугольники?",
            say(names[kind], [*names.values(), "по трём углам"], r),
            {"two": "Отмечены две стороны и угол между ними — первый признак.", "side": "Отмечены сторона и два угла при ней — второй признак.",
             "three": "Отмечены все три стороны — третий признак."}[kind], d)


@plane("pl-iso-angles", "4.2.3", 40)
def _(r):
    be = r.randrange(35, 76)
    top = 180 - 2 * be
    d = Draw(r, tri(be, be)).poly("ABC").tick("A", "C").tick("B", "C")
    if r.random() < 0.5:
        d.ang("A", "C", "B", f"{top}°").ang("B", "A", "C", "?")
        return ("AC = BC. Найдите ∠A.", degs(be, [180 - top, top, F(top, 2)], r),
                f"Углы при основании равны: (180° − {top}°) : 2 = {be}°.", d.ok(d.angle("BAC"), be))
    d.ang("B", "A", "C", f"{be}°").ang("A", "C", "B", "?")
    return ("AC = BC. Найдите ∠C.", degs(top, [180 - be, be, 90 - be], r),
            f"Углы при основании равны: 180° − 2 · {be}° = {top}°.", d.ok(d.angle("ACB"), top))


@plane("pl-iso-height", "4.2.3", 36)
def _(r):
    h, half, side = r.choice([(a, b, c) for t in TRIPLES[:7] for a, b, c in (t, (t[1], t[0], t[2])) if 0.6 < a / b < 2])
    t = dict(A=(0, 0), B=(2 * half, 0), C=(half, h), H=(half, 0))
    d = Draw(r, t).poly("ABC").segs("CH").right("H", "C", "B").tick("A", "C").tick("B", "C")
    if r.random() < 0.6:
        d.len("A", "C", side).len("A", "B", 2 * half).len("C", "H", "?")
        return (f"AC = BC = {side}, AB = {2 * half}. Найдите высоту CH.", opts(h, [half, side - half, 2 * half, F(side + half, 2)], r),
                f"Высота к основанию — ещё и медиана: AH = {half}, CH = √({side}² − {half}²) = {h}.", d.ok(d.dist("C", "H"), h))
    d.len("A", "C", side).len("C", "H", h).len("A", "B", "?")
    return (f"AC = BC = {side}, высота CH = {h}. Найдите AB.", opts(2 * half, [half, side, h + half, 2 * h], r),
            f"AH = √({side}² − {h}²) = {half}, H — середина AB: AB = {2 * half}.", d.ok(d.dist("A", "B"), 2 * half))


@plane("pl-equilateral", "4.2.3", 30)
def _(r):
    a = 2 * r.randint(2, 12)
    d = Draw(r, dict(A=(0, 0), B=(a, 0), C=(a / 2, a * R3 / 2), H=(a / 2, 0))).poly("ABC").segs("CH").right("H", "C", "B")
    k = a // 2
    s = lambda x: f"{'' if x == 1 else x}√3"   # noqa: E731
    if r.random() < 0.5:
        d.len("A", "C", a).len("C", "H", "?").ok(d.dist("C", "H"), k * R3)
        return (f"Сторона равностороннего треугольника равна {a}. Найдите высоту.", [s(k), s(a), n(k), s(2 * a)],
                f"Высота равностороннего треугольника — a√3/2: {s(k)}.", d)
    d.len("C", "H", s(k)).len("A", "C", "?").ok(d.dist("A", "C"), a)
    return (f"Высота равностороннего треугольника равна {s(k)}. Найдите сторону.", [n(a), n(k), n(3 * k), s(a)],
            f"h = a√3/2, поэтому a = 2h : √3 = {a}.", d)


# ---- биссектриса

@plane("pl-bisector-angle", "4.2.4", 50)
def _(r):
    half, be = r.randrange(20, 45), r.randrange(30, 75)
    if 180 - 2 * half - be < 30:
        return None
    t = tri(2 * half, be)
    t["D"] = bisector_foot(t["A"], t["B"], t["C"])
    d = Draw(r, t).poly("ABC").segs("AD").ang("B", "A", "D", f"{half}°").ang("D", "A", "C")
    if r.random() < 0.5:
        d.ang("A", "B", "C", f"{be}°", 2).ang("A", "C", "B", "?")
        ga = 180 - 2 * half - be
        return ("AD — биссектриса треугольника ABC. Найдите ∠C.", degs(ga, [180 - half - be, 2 * half, half + be], r),
                f"∠A = 2 · {half}° = {2 * half}°, ∠C = 180° − {2 * half}° − {be}° = {ga}°.", d.ok(d.angle("ACB"), ga))
    d.ang("A", "B", "C", f"{be}°", 2).ang("A", "D", "C", "?")
    return ("AD — биссектриса треугольника ABC. Найдите ∠ADC.", degs(half + be, [180 - half - be, 2 * half + be, be], r),
            f"∠ADC — внешний для треугольника ABD: {half}° + {be}° = {half + be}°.", d.ok(d.angle("ADC"), half + be))


@plane("pl-bisectors-cross", "4.2.4", 40)
def _(r):
    al, be = r.randrange(40, 80, 2), r.randrange(40, 80, 2)
    ga = 180 - al - be
    t = tri(al, be)
    A1, B1 = bisector_foot(t["A"], t["B"], t["C"]), bisector_foot(t["B"], t["A"], t["C"])
    t.update(_A=A1, _B=B1, I=cross_lines(t["A"], A1, t["B"], B1))
    right = 90 + F(ga, 2)
    d = Draw(r, t).poly("ABC").seg("A", "_A").seg("B", "_B").ang("A", "C", "B", f"{ga}°").ang("A", "I", "B", "?", 2)
    return ("Биссектрисы углов A и B пересекаются в точке I. Найдите ∠AIB.", degs(right, [180 - ga, 90 + ga, F(180 - ga, 2)], r),
            f"Полусумма углов A и B: (180° − {ga}°) : 2 = {n(F(180 - ga, 2))}°. ∠AIB = 180° − {n(F(180 - ga, 2))}° = {n(right)}°.",
            d.ok(d.angle("AIB"), right))


@plane("pl-bisector-ratio", "4.10.1", 60)
def _(r):
    x, y = r.sample(range(2, 10), 2)
    k = r.choice([F(3, 2), 2, F(5, 2), 3])
    c, b = x * k, y * k
    if F(c).denominator != 1 or F(b).denominator != 1 or c + b < (x + y) * 1.25 or abs(c - b) > 0.8 * (x + y):
        return None
    t = sides(float(b), float(c), x + y)       # основание BC рисуем горизонтально
    t = dict(B=t["A"], C=t["B"], A=t["C"], L=(x, 0))
    d = Draw(r, t).poly("ABC").segs("AL").ang("B", "A", "L").ang("L", "A", "C")
    d.ok(d.angle("BAL"), d.angle("LAC"))
    ask = r.choice(["LC", "AC", "BL"])
    val = {"AB": c, "AC": b, "BL": x, "LC": y}
    for s, v in val.items():
        d.len(s[0], s[1], "?" if s == ask else v)
    given = ", ".join(f"{s} = {v}" for s, v in val.items() if s != ask)
    right = val[ask]
    return (f"AL — биссектриса треугольника ABC, {given}. Найдите {ask}.", opts(right, [v for v in val.values()] + [b + x - y, x + y], r),
            f"Биссектриса делит сторону в отношении прилежащих сторон: BL : LC = AB : AC. Отсюда {ask} = {right}.", d)


# ---- медиана

@plane("pl-median-area", "4.2.4", 40)
def _(r):
    t = tri(r.randrange(45, 80), r.randrange(35, 65))
    t["M"] = mid(t["A"], t["B"])
    s = 2 * r.randint(4, 40)
    k = s / area(t["A"], t["B"], t["C"])
    d = Draw(r, t).poly("ABC").segs("CM").tick("A", "M").tick("M", "B")
    if r.random() < 0.5:
        d.fill([t["A"], t["M"], t["C"]]).ok(d.area("AMC") * k, s // 2)
        return (f"CM — медиана, площадь треугольника ABC равна {s}. Найдите площадь треугольника AMC.", opts(s // 2, [s, F(s, 3), F(s, 4)], r),
                f"Медиана делит треугольник на два равных по площади: {s} : 2 = {s // 2}.", d)
    d.fill([t["M"], t["B"], t["C"]]).ok(d.area("ABC") * k, s)
    return (f"CM — медиана, площадь закрашенного треугольника равна {s // 2}. Найдите площадь треугольника ABC.",
            opts(s, [s // 2, F(3 * s, 2), 2 * s], r), f"Медиана делит треугольник на два равных по площади: 2 · {s // 2} = {s}.", d)


@plane("pl-centroid", "4.10.1", 50)
def _(r):
    t = tri(r.randrange(45, 78), r.randrange(40, 70))
    t.update(M=mid(t["B"], t["C"]), N=mid(t["A"], t["C"]))
    t["O"] = cross_lines(t["A"], t["M"], t["B"], t["N"])
    x = r.randint(2, 14)
    val = {"AO": 2 * x, "OM": x, "AM": 3 * x}
    give, ask = r.sample(list(val), 2)
    d = Draw(r, t).poly("ABC").segs("AM", "BN").tick("B", "M").tick("M", "C").tick("A", "N", 2).tick("N", "C", 2)
    k = val["AM"] / d.dist("A", "M")
    d.ok(d.dist(*ask) * k, val[ask])
    return (f"Медианы AM и BN пересекаются в точке O, {give} = {val[give]}. Найдите {ask}.",
            opts(val[ask], [*(v for v in val.values()), F(val[give], 2), 2 * val[give], F(3 * val[give], 2)], r),
            "Медианы делятся точкой пересечения 2 : 1, считая от вершины: AO = 2 · OM, AM = 3 · OM.", d)


@plane("pl-right-median", "4.3.4", 50)
def _(r):
    al = r.randrange(25, 66)
    c = r.randint(3, 20) * 2
    A, B = (0, 0), (1, 0)
    C = polar(A, math.cos(math.radians(al)), al)
    d = Draw(r, dict(A=A, B=B, C=C, M=(0.5, 0))).poly("ABC").segs("CM").right("C", "A", "B").tick("A", "M").tick("M", "B")
    d.ok(d.dist("C", "M"), 0.5)
    v = r.randrange(3)
    if v == 0:
        d.len("A", "B", c)
        return (f"∠C = 90°, CM — медиана, AB = {c}. Найдите CM.", opts(c // 2, [c, F(c, 4), 2 * c], r),
                f"Медиана к гипотенузе равна её половине: {c} : 2 = {c // 2}.", d)
    if v == 1:
        d.len("C", "M", c // 2)
        return (f"∠C = 90°, CM — медиана, CM = {c // 2}. Найдите AB.", opts(c, [c // 2, F(3 * c, 2), F(c, 4)], r),
                f"Гипотенуза вдвое больше медианы к ней: 2 · {c // 2} = {c}.", d)
    d.ang("M", "A", "C", f"{al}°").ang("B", "M", "C", "?", 2)
    return ("∠C = 90°, CM — медиана. Найдите ∠BMC.", degs(2 * al, [180 - 2 * al, al, 90 - al, 90 + al], r),
            f"CM = AM, поэтому ∠ACM = {al}°. ∠BMC — внешний для треугольника AMC: 2 · {al}° = {2 * al}°.", d.ok(d.angle("BMC"), 2 * al))


# ---- высота

@plane("pl-altitude-angle", "4.2.4", 40)
def _(r):
    al, be = r.randrange(35, 75), r.randrange(30, 70)
    t = tri(al, be)
    t["H"] = foot(t["C"], t["A"], t["B"])
    d = Draw(r, t).poly("ABC").segs("CH").right("H", "C", "B").ang("B", "A", "C", f"{al}°").ang("A", "C", "H", "?", 2)
    return ("CH — высота треугольника ABC. Найдите ∠ACH.", degs(90 - al, [al, 180 - al, 90 + al], r),
            f"В прямоугольном треугольнике ACH острые углы дают 90°: 90° − {al}° = {90 - al}°.", d.ok(d.angle("ACH"), 90 - al))


@plane("pl-altitudes-cross", "4.2.4", 40)
def _(r):
    al, be = r.randrange(48, 80), r.randrange(48, 80)
    ga = 180 - al - be
    if ga > 78:
        return None
    t = tri(al, be)
    K, L = foot(t["A"], t["B"], t["C"]), foot(t["B"], t["A"], t["C"])
    t.update(K=K, L=L, H=cross_lines(t["A"], K, t["B"], L))
    d = Draw(r, t).poly("ABC").segs("AK", "BL").right("K", "A", "B").right("L", "B", "A").ang("A", "C", "B", f"{ga}°").ang("A", "H", "B", "?", 2)
    return ("Высоты AK и BL пересекаются в точке H. Найдите ∠AHB.", degs(180 - ga, [ga, 90 + ga, 90 + F(ga, 2)], r),
            f"В четырёхугольнике CLHK два угла прямые, поэтому ∠LHK = 180° − {ga}° = {180 - ga}°, а ∠AHB ему вертикальный.",
            d.ok(d.angle("AHB"), 180 - ga))


@plane("pl-right-bis-alt", "4.3.5", 36)
def _(r):
    be = r.randrange(16, 38)
    C = (0, 0)
    A, B = (math.sin(math.radians(be)), 0), (0, math.cos(math.radians(be)))
    H, L = foot(C, A, B), bisector_foot(C, A, B)
    d = Draw(r, dict(A=A, B=B, C=C, H=H, L=L), size=(2.7, 2.3)).poly("ABC").segs("CH", "CL").right("H", "C", "B").ang("C", "B", "A", f"{be}°")
    x = 45 - be
    return ("∠C = 90°, CH — высота, CL — биссектриса. Найдите ∠HCL.", degs(x, [be, 45, 90 - be, 90 - 2 * be], r),
            f"∠ACH = ∠B = {be}°, ∠ACL = 45°. Разность: 45° − {be}° = {x}°.", d.ok(d.angle("HCL"), x))


@plane("pl-right-height", "4.3.5", 50)
def _(r):
    m, k = r.choice([(1, 2), (1, 3), (2, 3), (3, 4), (1, 1), (3, 2), (2, 1), (4, 3)])
    s = r.randint(1, 4)
    p, q, h = m * m * s, k * k * s, m * k * s
    c = p + q
    d = Draw(r, dict(A=(0, 0), B=(c, 0), C=(p, h), H=(p, 0))).poly("ABC").segs("CH").right("H", "C", "B").right("C", "A", "B")
    if r.random() < 0.5:
        d.len("A", "H", p).len("H", "B", q).len("C", "H", "?")
        return (f"∠C = 90°, CH — высота, AH = {p}, HB = {q}. Найдите CH.", opts(h, [F(c, 2), p * q, c, abs(q - p)], r),
                f"Квадрат высоты равен произведению отрезков гипотенузы: CH² = {p} · {q} = {h * h}, CH = {h}.", d.ok(d.dist("C", "H"), h))
    d.len("A", "H", p).len("C", "H", h).len("H", "B", "?")
    return (f"∠C = 90°, CH — высота, AH = {p}, CH = {h}. Найдите HB.", opts(q, [h - p, 2 * h, h, p + h], r),
            f"CH² = AH · HB: HB = {h * h} : {p} = {q}.", d.ok(d.dist("H", "B"), q))


@plane("pl-right-leg", "4.3.5", 40)
def _(r):
    m, k = r.choice([(1, 2), (2, 3), (1, 3), (3, 4), (3, 5), (4, 5), (2, 5)])
    s = r.randint(1, 4)
    p, a, c = m * m * s, m * k * s, k * k * s
    if not 0.35 < m / k < 0.9:
        return None
    C = (p, math.sqrt(p * (c - p)))
    d = Draw(r, dict(A=(0, 0), B=(c, 0), C=C, H=(p, 0))).poly("ABC").segs("CH").right("H", "C", "B").right("C", "A", "B")
    if r.random() < 0.5:
        d.len("A", "H", p).len("A", "C", "?")
        return (f"∠C = 90°, CH — высота, AH = {p}, AB = {c}. Найдите AC.", opts(a, [c - p, F(c, 2), p * 2, c - a], r),
                f"Квадрат катета равен гипотенузе, умноженной на его проекцию: AC² = {c} · {p} = {a * a}, AC = {a}.", d.ok(d.dist("A", "C"), a))
    d.len("A", "C", a).len("A", "H", "?")
    return (f"∠C = 90°, CH — высота, AC = {a}, AB = {c}. Найдите AH.", opts(p, [c - a, F(a, 2), c - p, F(c, 2)], r),
            f"AC² = AB · AH: AH = {a * a} : {c} = {p}.", d.ok(d.dist("A", "H"), p))


@plane("pl-right-30", "4.3.3", 40)
def _(r):
    a = r.randint(2, 20)
    d = Draw(r, dict(A=(0, 0), C=(a * R3, 0), B=(a * R3, a))).poly("ABC").right("C", "A", "B").ang("C", "A", "B", "30°")
    if r.random() < 0.5:
        d.len("A", "B", 2 * a).len("B", "C", "?")
        return (f"∠C = 90°, ∠A = 30°, AB = {2 * a}. Найдите BC.", opts(a, [2 * a, F(2 * a, 3), 4 * a], r),
                f"Катет против угла 30° равен половине гипотенузы: {2 * a} : 2 = {a}.", d.ok(d.dist("B", "C"), a))
    d.len("B", "C", a).len("A", "B", "?")
    return (f"∠C = 90°, ∠A = 30°, BC = {a}. Найдите AB.", opts(2 * a, [a, 3 * a, F(a, 2)], r),
            f"Гипотенуза вдвое больше катета против угла 30°: 2 · {a} = {2 * a}.", d.ok(d.dist("A", "B"), 2 * a))


@plane("pl-right-45", "4.3.2", 24)
def _(r):
    a = r.randint(2, 15)
    d = Draw(r, dict(C=(0, 0), A=(a, 0), B=(0, a))).poly("ABC").right("C", "A", "B").ang("C", "A", "B", "45°")
    if r.random() < 0.5:
        d.len("A", "C", a).len("A", "B", "?").ok(d.dist("A", "B"), a * R2)
        return (f"∠C = 90°, ∠A = 45°, AC = {a}. Найдите AB.", [f"{a}√2", n(2 * a), f"{a}√3", n(a)],
                f"Катеты равны, гипотенуза в √2 раз больше катета: {a}√2.", d)
    d.len("A", "B", f"{a}√2").len("A", "C", "?").ok(d.dist("A", "C"), a)
    return (f"∠C = 90°, ∠A = 45°, AB = {a}√2. Найдите AC.", [n(a), n(2 * a), f"{2 * a}√2", f"{a}√3"],
            f"Катет в √2 раз меньше гипотенузы: {a}.", d)


# ---- средняя линия, подобие, площадь

@plane("pl-midline", "4.2.5", 50)
def _(r):
    t = tri(r.randrange(45, 78), r.randrange(38, 70))
    t.update(M=mid(t["A"], t["C"]), N=mid(t["B"], t["C"]))
    d = Draw(r, t).poly("ABC").segs("MN").tick("A", "M").tick("M", "C").tick("B", "N", 2).tick("N", "C", 2)
    v, x = r.randrange(3), r.randint(3, 20)
    d.ok(d.dist("M", "N") * 2, d.dist("A", "B"))
    if v == 0:
        d.len("A", "B", 2 * x).len("M", "N", "?")
        return (f"MN — средняя линия треугольника ABC, AB = {2 * x}. Найдите MN.", opts(x, [2 * x, 4 * x, F(2 * x, 3)], r),
                f"Средняя линия равна половине стороны, которой параллельна: {2 * x} : 2 = {x}.", d)
    if v == 1:
        d.len("M", "N", x).len("A", "B", "?")
        return (f"MN — средняя линия треугольника ABC, MN = {x}. Найдите AB.", opts(2 * x, [x, 3 * x, F(x, 2)], r),
                f"Сторона вдвое больше средней линии: 2 · {x} = {2 * x}.", d)
    d.fill([t["M"], t["N"], t["C"]]).ok(d.area("MNC") * 4, d.area("ABC"))
    return (f"MN — средняя линия, площадь треугольника ABC равна {4 * x}. Найдите площадь треугольника MNC.", opts(x, [2 * x, F(4 * x, 3), 3 * x], r),
            f"Стороны вдвое меньше, площадь — в 4 раза: {4 * x} : 4 = {x}.", d)


@plane("pl-similar", "4.2.5", 60)
def _(r):
    p, q = r.choice([(1, 1), (1, 2), (2, 1), (2, 3), (3, 2), (3, 1), (1, 3)])
    s, z = r.randint(1, 5), r.randint(1, 4)
    t = tri(r.randrange(48, 78), r.randrange(40, 70))
    k = p / (p + q)
    t.update(M=lerp(t["C"], t["A"], k), N=lerp(t["C"], t["B"], k))
    CM, MA, AB, MN = p * s, q * s, (p + q) * z * 2, p * z * 2
    if p == q or CM < 2 and MA < 2:
        return None
    d = Draw(r, t).poly("ABC").segs("MN").len("C", "M", CM).len("M", "A", MA)
    d.ok(d.dist("M", "N") / d.dist("A", "B"), F(MN, AB))
    if r.random() < 0.5:
        d.len("A", "B", AB).len("M", "N", "?")
        return (f"MN ∥ AB, CM = {CM}, MA = {MA}, AB = {AB}. Найдите MN.", opts(MN, [AB - MN, F(AB * p, q), F(AB, 2)], r),
                f"Треугольники CMN и CAB подобны: MN : AB = CM : CA = {CM} : {CM + MA}. MN = {MN}.", d)
    d.len("M", "N", MN).len("A", "B", "?")
    return (f"MN ∥ AB, CM = {CM}, MA = {MA}, MN = {MN}. Найдите AB.", opts(AB, [F(MN * q, p), 2 * MN, MN + MA], r),
            f"Треугольники CMN и CAB подобны: AB : MN = CA : CM = {CM + MA} : {CM}. AB = {AB}.", d)


@plane("pl-similar-area", "4.2.5", 40)
def _(r):
    p, q = r.choice([(1, 2), (2, 1), (2, 3), (3, 2), (3, 1), (1, 3), (1, 1)])
    s = r.randint(1, 5)
    t = tri(r.randrange(48, 78), r.randrange(40, 70))
    t.update(M=lerp(t["C"], t["A"], p / (p + q)), N=lerp(t["C"], t["B"], p / (p + q)))
    small, big = p * p * s, (p + q) ** 2 * s
    d = Draw(r, t).poly("ABC").segs("MN").fill([t["M"], t["N"], t["C"]])
    d.ok(d.area("MNC") / d.area("ABC"), F(small, big))
    return (f"MN ∥ AB, CM : MA = {p} : {q}, площадь треугольника CMN равна {small}. Найдите площадь треугольника ABC.",
            opts(big, [small * (p + q) / p if small * (p + q) % p == 0 else 2 * small, big - small, F(small * q * q, p * p)], r),
            f"CA : CM = {p + q} : {p}, площади относятся как квадраты: {small} · {(p + q) ** 2} : {p * p} = {big}.", d)


@plane("pl-thales", "4.10.1", 40)
def _(r):
    a, b, k = r.randint(2, 9), r.randint(2, 9), r.choice([F(1, 2), F(3, 2), 2, 3, F(4, 3)])
    c, e = a * k, b * k
    if a == b or F(c).denominator != 1 or F(e).denominator != 1 or not 0.35 < a / b < 2.9 or not 0.5 <= k <= 2:
        return None
    w = r.randrange(35, 56)
    O = (0, 0)
    pts = dict(O=O, A=(a, 0), B=(a + b, 0), C=polar(O, float(c), w), D=polar(O, float(c + e), w))
    pts.update(_P=(a + b + 1.0, 0), _Q=polar(O, float(c + e) + 1.0, w))
    d = Draw(r, pts).seg("O", "_P").seg("O", "_Q").segs("AC", "BD").len("O", "A", a).len("A", "B", b).len("O", "C", c).len("C", "D", "?")
    return (f"AC ∥ BD, OA = {a}, AB = {b}, OC = {c}. Найдите CD.", opts(e, [b + c - a, a + b, F(a * c, b), b], r),
            f"Параллельные прямые отсекают пропорциональные отрезки: OA : AB = OC : CD. CD = {b} · {c} : {a} = {e}.", d.ok(d.dist("C", "D"), e))


@plane("pl-tri-area-height", "4.2.4", 50)
def _(r):
    a, b, c, S = r.choice(HERON)
    t = sides(a, b, c)
    h = F(2 * S, c)
    if h.denominator != 1:
        return None
    t["H"] = foot(t["C"], t["A"], t["B"])
    d = Draw(r, t).poly("ABC").segs("CH").right("H", "C", "B")
    if r.random() < 0.5:
        d.len("A", "B", c).len("C", "H", h)
        return (f"AB = {c}, высота CH = {h}. Найдите площадь треугольника ABC.", opts(S, [2 * S, c + h, F(S, 2)], r),
                f"Половина произведения стороны на высоту к ней: {c} · {h} : 2 = {S}.", d.ok(d.area("ABC"), S))
    d.len("A", "B", c).len("C", "H", "?")
    return (f"Площадь треугольника ABC равна {S}, AB = {c}. Найдите высоту CH.", opts(h, [F(S, c), 2 * h, h + 2], r),
            f"S = AB · CH : 2, поэтому CH = 2 · {S} : {c} = {h}.", d.ok(d.dist("C", "H"), h))


@plane("pl-two-heights", "4.2.4", 40)
def _(r):
    a, b, c, S = r.choice(HERON)
    ha, hc = F(2 * S, a), F(2 * S, c)
    t = sides(a, b, c)
    t.update(H=foot(t["C"], t["A"], t["B"]), K=foot(t["A"], t["B"], t["C"]))
    if a == c or hc.denominator != 1 or ha.denominator not in (1, 2, 5) or not 0 < t["H"][0] < c or a * a + b * b < c * c + 5 or b * b + a * a - c * c < 5:
        return None
    d = Draw(r, t).poly("ABC").segs("CH", "AK").right("H", "C", "B").right("K", "A", "B")
    return (f"CH и AK — высоты треугольника ABC, AB = {c}, BC = {a}, CH = {n(hc)}. Найдите AK.", opts(ha, [hc, F(a * hc, c), hc + abs(a - c)], r),
            f"Площадь одна и та же: AB · CH = BC · AK. AK = {c} · {n(hc)} : {a} = {n(ha)}.", d.ok(d.dist("A", "K"), ha))


@plane("pl-tri-area-sin", "4.2.4", 40)
def _(r):
    al = r.choice([30, 150])
    b, c = r.randint(3, 14), r.randint(4, 16)
    if b * c % 4 or not 0.5 < b / c < 1.7:
        return None
    S = F(b * c, 4)
    d = Draw(r, dict(A=(0, 0), B=(c, 0), C=polar((0, 0), b, al))).poly("ABC").len("A", "B", c).len("A", "C", b).ang("B", "A", "C", f"{al}°")
    return ("Найдите площадь треугольника ABC.", opts(S, [2 * S, 4 * S, b + c], r),
            f"S = ½ · AB · AC · sin A = ½ · {c} · {b} · ½ = {n(S)}. sin {al}° = ½.", d.ok(d.area("ABC"), S))


@plane("pl-perp-bisector", "4.2.4", 30)
def _(r):
    m, h, e = r.choice([(a, b, c) for t in TRIPLES[:6] for a, b, c in (t, (t[1], t[0], t[2])) if 0.45 < b / a < 1.5])
    pts = dict(A=(-m, 0), B=(m, 0), M=(0, 0), P=(0, h), _T=(0, h * 1.25), _S=(0, -h * 0.35))
    d = Draw(r, pts).segs("AB", "PA", "PB").seg("_S", "_T").tick("A", "M").tick("M", "B").right("M", "P", "B").len("P", "A", e).len("P", "B", "?")
    return (f"PM — серединный перпендикуляр к отрезку AB, PA = {e}. Найдите PB.", opts(e, [2 * e, F(e, 2), m], r),
            "Любая точка серединного перпендикуляра равноудалена от концов отрезка.", d.ok(d.dist("P", "B"), e))


# ====================================== четырёхугольники ======================================

def para(al, a, b):
    """Параллелограмм ABCD: AD = a на оси, AB = b, угол A"""
    B = polar((0, 0), b, al)
    return dict(A=(0, 0), B=B, C=(B[0] + a, B[1]), D=(a, 0))


@plane("pl-par-angles", "4.4.2", 40)
def _(r):
    al = r.randrange(40, 80)
    d = Draw(r, para(al, 1.7, 1)).poly("ABCD").ang("B", "A", "D", f"{al}°")
    ask = r.choice("BCD")
    v = al if ask == "C" else 180 - al
    trip = {"B": "ABC", "C": "BCD", "D": "CDA"}[ask]
    d.ang(trip[0], ask, trip[2], "?", 2)
    return (f"ABCD — параллелограмм. Найдите ∠{ask}.", degs(v, [180 - v, 90 - al, 90 + F(al, 2)], r),
            "Противоположные углы параллелограмма равны." if ask == "C" else f"Углы при одной стороне дают 180°: 180° − {al}° = {180 - al}°.",
            d.ok(d.angle(trip), v))


@plane("pl-par-diag-angles", "4.4.2", 40)
def _(r):
    x, y = r.randrange(20, 50), r.randrange(25, 60)
    if x + y > 105 or x + y < 55 or abs(x + y - 90) < 5:
        return None
    A, C = (0.0, 0.0), (1.8, 0.0)
    B, D = cross_lines(A, polar(A, 1, x), C, polar(C, 1, 180 - y)), None
    D = (A[0] + C[0] - B[0], A[1] + C[1] - B[1])
    d = Draw(r, dict(A=A, B=B, C=C, D=D)).poly("ABCD").segs("AC").ang("B", "A", "C", f"{x}°").ang("C", "A", "D", f"{y}°", 2)
    d.ang("A", "B", "C", "?")
    v = 180 - x - y
    return ("ABCD — параллелограмм, AC — диагональ. Найдите ∠B.", degs(v, [x + y, 180 - x, 180 - y], r),
            f"∠A = {x}° + {y}° = {x + y}°, углы A и B дают 180°: ∠B = {v}°.", d.ok(d.angle("ABC"), v))


@plane("pl-par-diagonals", "4.4.2", 50)
def _(r):
    p, q = r.randint(3, 10), r.randint(3, 10)
    w = r.randrange(50, 85)
    lo, hi = min(p, q), max(p, q)
    if hi / lo > 2.1:
        return None
    O = (0, 0)
    A, C, B, D = polar(O, p, 180), polar(O, p, 0), polar(O, q, w), polar(O, q, w + 180)
    d = Draw(r, dict(A=A, B=B, C=C, D=D, O=O)).poly("ABCD").segs("AC", "BD")
    if r.random() < 0.5:
        d.len("A", "O", p)
        return (f"ABCD — параллелограмм, AO = {p}. Найдите диагональ AC.", opts(2 * p, [p, 3 * p, 4 * p], r),
                f"Диагонали делятся точкой пересечения пополам: AC = 2 · {p} = {2 * p}.", d.ok(d.dist("A", "C"), 2 * p))
    s = r.randint(max(3, abs(p - q) + 1), p + q - 1)
    # строим по стороне: треугольник AOB со сторонами p, q, s
    t = sides(q, p, s)
    A, B, O = t["A"], t["B"], t["C"]
    o = lambda P: (2 * O[0] - P[0], 2 * O[1] - P[1])   # noqa: E731
    if not 50 < angle(A, O, B) < 135:
        return None
    d = Draw(r, dict(A=A, B=B, C=o(A), D=o(B), O=O)).poly("ABCD").segs("AC", "BD").len("A", "B", s)
    P = p + q + s
    return (f"ABCD — параллелограмм, AC = {2 * p}, BD = {2 * q}, AB = {s}. Найдите периметр треугольника AOB.",
            opts(P, [2 * p + 2 * q + s, 2 * P, p + q], r),
            f"Диагонали делятся пополам: AO = {p}, BO = {q}. Периметр {p} + {q} + {s} = {P}.",
            d.ok(d.dist("A", "O") + d.dist("B", "O") + d.dist("A", "B"), P))


@plane("pl-par-bisector", "4.4.2", 50)
def _(r):
    b, k = r.randint(3, 10), r.randint(2, 8)
    al = r.randrange(50, 80)
    if not 0.35 < k / b < 1.4:
        return None
    pts = para(al, b + k, b)
    pts["K"] = (pts["B"][0] + b, pts["B"][1])
    d = Draw(r, pts).poly("ABCD").segs("AK").ang("B", "A", "K").ang("K", "A", "D").len("B", "K", b).len("K", "C", k)
    d.ok(d.angle("BAK"), d.angle("KAD")).ok(d.dist("A", "B"), b)
    if r.random() < 0.5:
        return (f"AK — биссектриса угла A параллелограмма ABCD, BK = {b}, KC = {k}. Найдите AB.", opts(b, [k, b + k, F(b + k, 2)], r),
                "Биссектриса отсекает равнобедренный треугольник: ∠BAK = ∠KAD = ∠BKA, поэтому AB = BK.", d)
    P = 2 * (2 * b + k)
    return (f"AK — биссектриса угла A параллелограмма ABCD, BK = {b}, KC = {k}. Найдите периметр параллелограмма.",
            opts(P, [2 * (b + k), 2 * b + k, 2 * (b + 2 * k)], r), f"AB = BK = {b}, BC = {b + k}. Периметр 2 · ({b} + {b + k}) = {P}.", d)


@plane("pl-par-area", "4.4.2", 50)
def _(r):
    a, h = r.randint(5, 16), r.randint(3, 10)
    if not 1.2 < a / h < 2.8:
        return None
    x = r.uniform(0.25, 0.55) * h
    pts = dict(A=(0, 0), B=(x, h), C=(x + a, h), D=(a, 0))
    v = r.randrange(3)
    S = a * h
    if v == 0:
        pts["H"] = (x, 0)
        d = Draw(r, pts).poly("ABCD").segs("BH").right("H", "B", "D").len("B", "H", h).len("B", "C", a)
        return (f"ABCD — параллелограмм, BC = {a}, высота BH = {h}. Найдите площадь.", opts(S, [F(S, 2), 2 * (a + h), a + h], r),
                f"Площадь — сторона на высоту к ней: {a} · {h} = {S}.", d.ok(d.area("ABCD"), S))
    if v == 1:
        pts["O"] = mid(pts["A"], pts["C"])
        S4 = 4 * r.randint(3, 25)
        d = Draw(r, pts).poly("ABCD").segs("AC", "BD").fill([pts["A"], pts["B"], pts["O"]])
        return (f"Площадь параллелограмма ABCD равна {S4}. Найдите площадь треугольника AOB.", opts(S4 // 4, [S4 // 2, F(S4, 3), F(S4, 8)], r),
                f"Диагонали делят параллелограмм на 4 равных по площади треугольника: {S4} : 4 = {S4 // 4}.",
                d.ok(d.area("AOB") * 4, d.area("ABCD")))
    pts["E"] = lerp(pts["A"], pts["D"], r.uniform(0.35, 0.7))
    S2 = 2 * r.randint(6, 45)
    d = Draw(r, pts).poly("ABCD").segs("BE", "CE").fill([pts["B"], pts["C"], pts["E"]])
    return (f"Площадь параллелограмма ABCD равна {S2}, E — точка на стороне AD. Найдите площадь треугольника BEC.", opts(S2 // 2, [F(S2, 4), F(S2, 3), S2], r),
            f"У треугольника и параллелограмма общие сторона BC и высота: {S2} : 2 = {S2 // 2}.", d.ok(d.area("BEC") * 2, d.area("ABCD")))


@plane("pl-par-two-heights", "4.4.2", 40)
def _(r):
    a, b = r.randint(5, 18), r.randint(4, 14)
    h = r.randint(3, 12)
    g = F(a * h, b)      # высота к стороне AB
    if not 1.15 < a / b < 2 or g.denominator not in (1, 2, 5) or not 0.7 < h / b < 0.95:
        return None
    x = math.sqrt(b * b - h * h)
    pts = dict(A=(0, 0), B=(x, h), C=(x + a, h), D=(a, 0), H=(x, 0))
    K = foot(pts["D"], pts["A"], pts["B"])
    if not 0 < K[0] < x:
        return None
    pts["K"] = K
    d = Draw(r, pts).poly("ABCD").segs("BH", "DK").right("H", "B", "D").right("K", "D", "A")
    return (f"ABCD — параллелограмм, AD = {a}, AB = {b}, высота BH = {h}. Найдите высоту DK.", opts(g, [h, F(b * h, a), h + a - b], r),
            f"Площадь одна и та же: AD · BH = AB · DK. DK = {a} · {h} : {b} = {n(g)}.", d.ok(d.dist("D", "K"), g))


@plane("pl-rhombus-angles", "4.4.3", 40)
def _(r):
    x = r.randrange(20, 41)
    O = (0, 0)
    p, q = math.cos(math.radians(x)), math.sin(math.radians(x))
    d = Draw(r, dict(A=(-p, 0), B=(0, q), C=(p, 0), D=(0, -q), O=O)).poly("ABCD").segs("AC", "BD").ang("B", "A", "O", f"{x}°")
    if r.random() < 0.5:
        d.ang("A", "B", "O", "?", 2)
        return ("ABCD — ромб. Найдите ∠ABD.", degs(90 - x, [x, 180 - 2 * x, 2 * x], r),
                f"Диагонали ромба перпендикулярны: в треугольнике AOB ∠ABO = 90° − {x}° = {90 - x}°.", d.ok(d.angle("ABD"), 90 - x))
    return ("ABCD — ромб. Найдите ∠ABC.", degs(180 - 2 * x, [90 - x, 2 * x, 180 - x], r),
            f"Диагональ ромба — биссектриса: ∠A = 2 · {x}° = {2 * x}°, ∠B = 180° − {2 * x}° = {180 - 2 * x}°.", d.ok(d.angle("ABC"), 180 - 2 * x))


@plane("pl-rhombus-diag", "4.4.3", 40)
def _(r):
    p, q, s = r.choice([(b, a, c) for a, b, c in TRIPLES if b / a < 2.5])
    d = Draw(r, dict(A=(-p, 0), B=(0, q), C=(p, 0), D=(0, -q), O=(0, 0))).poly("ABCD").segs("AC", "BD").right("O", "B", "C")
    v = r.randrange(3)
    if v == 0:
        return (f"Диагонали ромба ABCD равны {2 * p} и {2 * q}. Найдите сторону.", opts(s, [p + q, 2 * s, F(p + q, 2)], r),
                f"Половины диагоналей — катеты {p} и {q}: √({p}² + {q}²) = {s}.", d.ok(d.dist("A", "B"), s))
    if v == 1:
        return (f"Диагонали ромба ABCD равны {2 * p} и {2 * q}. Найдите площадь.", opts(2 * p * q, [4 * p * q, p * q, 4 * s], r),
                f"Половина произведения диагоналей: {2 * p} · {2 * q} : 2 = {2 * p * q}.", d.ok(d.area("ABCD"), 2 * p * q))
    d.len("A", "B", s)
    return (f"Сторона ромба ABCD равна {s}, диагональ AC = {2 * p}. Найдите диагональ BD.", opts(2 * q, [q, s, 2 * s - 2 * p], r),
            f"AO = {p}, BO = √({s}² − {p}²) = {q}, BD = {2 * q}.", d.ok(d.dist("B", "D"), 2 * q))


@plane("pl-square", "4.4.3", 36)
def _(r):
    a = r.randint(2, 14)
    d = Draw(r, dict(A=(0, 0), B=(0, a), C=(a, a), D=(a, 0))).poly("ABCD").segs("AC").right("D", "A", "C")
    v = r.randrange(3)
    if v == 0:
        d.len("A", "D", a).ok(d.dist("A", "C"), a * R2)
        return (f"Сторона квадрата равна {a}. Найдите диагональ.", [f"{a}√2", n(2 * a), f"{a}√3", n(a * a)], f"Диагональ квадрата в √2 раз больше стороны: {a}√2.", d)
    if v == 1:
        d.len("A", "C", f"{a}√2").ok(d.dist("A", "D"), a)
        return (f"Диагональ квадрата равна {a}√2. Найдите сторону.", [n(a), n(2 * a), f"{a}√3", n(F(a, 2))], f"Сторона в √2 раз меньше диагонали: {a}.", d)
    c = 2 * a
    k = c / d.dist("A", "C")
    return (f"Диагональ квадрата равна {c}. Найдите его площадь.", opts(F(c * c, 2), [c * c, F(c * c, 4), 4 * c], r),
            f"Половина квадрата диагонали: {c}² : 2 = {c * c // 2}.", d.ok(d.area("ABCD") * k * k, F(c * c, 2)))


@plane("pl-rect-diag", "4.4.4", 50)
def _(r):
    x = r.randrange(22, 42)
    p, q = math.cos(math.radians(x)), math.sin(math.radians(x))
    pts = dict(A=(-p, -q), B=(-p, q), C=(p, q), D=(p, -q), O=(0, 0))
    v = r.randrange(3)
    if v == 0:
        d = Draw(r, pts).poly("ABCD").segs("AC", "BD").ang("C", "A", "D", f"{x}°").ang("A", "O", "B", "?", 2)
        return ("ABCD — прямоугольник. Найдите ∠AOB.", degs(2 * x, [180 - 2 * x, 90 - x, x], r),
                f"AO = OD, поэтому ∠ODA = {x}°. ∠AOB — внешний для треугольника AOD: 2 · {x}° = {2 * x}°.", d.ok(d.angle("AOB"), 2 * x))
    if v == 1:
        k = r.randint(3, 15)
        d = Draw(r, pts).poly("ABCD").segs("AC", "BD").len("B", "O", k)
        return (f"ABCD — прямоугольник, BO = {k}. Найдите AC.", opts(2 * k, [k, 4 * k, 3 * k], r),
                f"Диагонали прямоугольника равны и делятся пополам: AC = BD = 2 · {k} = {2 * k}.", d.ok(d.dist("A", "C") / d.dist("B", "O"), 2))
    a, b, c = r.choice(TRIPLES[:6])
    if b / a > 2.5:
        return None
    d = Draw(r, dict(A=(0, 0), B=(0, a), C=(b, a), D=(b, 0))).poly("ABCD").segs("AC").right("D", "A", "C").len("A", "B", a)
    if r.random() < 0.5:
        d.len("A", "D", b).len("A", "C", "?")
        return (f"ABCD — прямоугольник, AB = {a}, AD = {b}. Найдите AC.", opts(c, [a + b, F(a + b, 2), c + 2], r),
                f"По теореме Пифагора: √({a}² + {b}²) = {c}.", d.ok(d.dist("A", "C"), c))
    d.len("A", "C", c)
    return (f"ABCD — прямоугольник, AB = {a}, AC = {c}. Найдите площадь.", opts(a * b, [a * c, F(a * b, 2), 2 * (a + b)], r),
            f"AD = √({c}² − {a}²) = {b}, площадь {a} · {b} = {a * b}.", d.ok(d.area("ABCD"), a * b))


@plane("pl-quad-property", "4.4.4", 20, "theory")
def _(r):
    shape = r.choice(["прямоугольника", "ромба", "параллелограмма", "квадрата"])
    q, right, wrong = {
        "прямоугольника": ("Какое свойство есть у прямоугольника, но не у любого параллелограмма?", "диагонали равны",
                           ["диагонали перпендикулярны", "диагонали делятся пополам", "противоположные стороны равны"]),
        "ромба": ("Какое свойство есть у ромба, но не у любого параллелограмма?", "диагонали перпендикулярны",
                  ["диагонали равны", "диагонали делятся пополам", "противоположные углы равны"]),
        "параллелограмма": ("Какое свойство есть у любого параллелограмма?", "диагонали делятся пополам",
                            ["диагонали равны", "диагонали перпендикулярны", "диагонали — биссектрисы углов"]),
        "квадрата": ("Каким свойством обладают диагонали квадрата?", "равны и перпендикулярны",
                     ["равны, но не перпендикулярны", "перпендикулярны, но не равны", "вдвое больше стороны"])}[shape]
    a, b = r.uniform(1.5, 1.9), 1.0
    if shape == "прямоугольника":
        pts = para(90, a, b)
    elif shape == "квадрата":
        pts = para(90, 1, 1)
    elif shape == "ромба":
        pts = para(r.randrange(55, 72), 1.2, 1.2)
    else:
        pts = para(r.randrange(55, 72), a, b)
    pts["O"] = mid(pts["A"], pts["C"])
    d = Draw(r, pts).poly("ABCD").segs("AC", "BD")
    return q, [right, *wrong], {"прямоугольника": "Равные диагонали — признак прямоугольника.", "ромба": "Перпендикулярные диагонали — признак ромба.",
                                "параллелограмма": "Диагонали любого параллелограмма делятся точкой пересечения пополам.",
                                "квадрата": "Квадрат — и прямоугольник, и ромб: диагонали равны и перпендикулярны."}[shape], d


# ---- трапеция

def trap(a, b, h, left):
    """Трапеция ABCD: нижнее основание AD = a, верхнее BC = b, левый выступ left"""
    return dict(A=(0, 0), B=(left, h), C=(left + b, h), D=(a, 0))


@plane("pl-trap-angles", "4.4.5", 40)
def _(r):
    al, de = r.randrange(48, 82), r.randrange(45, 80)
    h = 1.0
    x, y = h / math.tan(math.radians(al)), h / math.tan(math.radians(de))
    iso = r.random() < 0.4
    if iso:
        y = x
    d = Draw(r, trap(x + y + 1.1, 1.1, h, x)).poly("ABCD").ang("B", "A", "D", f"{al}°")
    if iso:
        d.tick("A", "B").tick("C", "D").ang("B", "C", "D", "?", 2)
        return ("ABCD — равнобедренная трапеция. Найдите ∠C.", degs(180 - al, [al, 90 + F(al, 2), 90 - al], r),
                f"Углы при основании равны: ∠D = {al}°. ∠C = 180° − {al}° = {180 - al}°.", d.ok(d.angle("BCD"), 180 - al))
    d.ang("A", "B", "C", "?", 2)
    return ("ABCD — трапеция с основаниями AD и BC. Найдите ∠B.", degs(180 - al, [al, 90 - al, 360 - 2 * al], r),
            f"Углы при боковой стороне дают 180°: 180° − {al}° = {180 - al}°.", d.ok(d.angle("ABC"), 180 - al))


@plane("pl-trap-midline", "4.4.5", 50)
def _(r):
    b, a = sorted(r.sample(range(3, 22), 2))
    if not 0.3 < b / a < 0.8:
        return None
    h = a * 0.55
    t = trap(a, b, h, r.uniform(0.25, 0.7) * (a - b))
    t.update(M=mid(t["A"], t["B"]), N=mid(t["C"], t["D"]))
    v = r.randrange(3)
    d = Draw(r, t).poly("ABCD").segs("MN").tick("A", "M").tick("M", "B").tick("C", "N", 2).tick("N", "D", 2)
    m = F(a + b, 2)
    d.ok(d.dist("M", "N"), m)
    if v == 0:
        d.len("A", "D", a).len("B", "C", b).len("M", "N", "?")
        return (f"Основания трапеции {b} и {a}. Найдите среднюю линию MN.", opts(m, [a + b, F(a - b, 2), a - b], r),
                f"Средняя линия — полусумма оснований: ({b} + {a}) : 2 = {n(m)}.", d)
    if v == 1:
        d.len("M", "N", n(m)).len("B", "C", b).len("A", "D", "?")
        return (f"Средняя линия трапеции {n(m)}, меньшее основание {b}. Найдите большее основание.", opts(a, [2 * m, m + F(a - b, 4), m - b, 2 * a], r),
                f"Сумма оснований 2 · {n(m)} = {a + b}, второе основание {a + b} − {b} = {a}.", d)
    t["K"] = mid(t["A"], t["C"])
    d = Draw(r, t).poly("ABCD").segs("MN", "AC").tick("A", "M").tick("M", "B").len("A", "D", a).len("B", "C", b)
    return (f"MN — средняя линия трапеции, BC = {b}, AD = {a}. Найдите отрезок KN.", opts(F(a, 2), [F(b, 2), m, F(a - b, 2)], r),
            f"KN — средняя линия треугольника ACD: AD : 2 = {n(F(a, 2))}.", d.ok(d.dist("K", "N"), F(a, 2)))


@plane("pl-trap-iso", "4.4.5", 50)
def _(r):
    x, h, s = r.choice([(a, b, c) for t in TRIPLES[:6] for a, b, c in (t, (t[1], t[0], t[2])) if 0.6 < b / a])
    b = r.randint(3, 16)
    a = b + 2 * x
    if not 0.4 < h / a < 0.9:
        return None
    t = trap(a, b, h, x)
    t["H"] = (x, 0)
    d = Draw(r, t).poly("ABCD").segs("BH").right("H", "B", "D").tick("A", "B").tick("C", "D").len("B", "C", b).len("A", "D", a)
    v = r.randrange(3)
    if v == 0:
        return (f"Основания равнобедренной трапеции {b} и {a}, BH — высота. Найдите AH.", opts(x, [a - b, F(a + b, 2), 2 * b], r),
                f"AH — полуразность оснований: ({a} − {b}) : 2 = {x}.", d.ok(d.dist("A", "H"), x))
    if v == 1:
        return (f"Основания равнобедренной трапеции {b} и {a}, BH — высота. Найдите HD.", opts(F(a + b, 2), [x, a - b, b], r),
                f"HD — полусумма оснований: ({a} + {b}) : 2 = {n(F(a + b, 2))}.", d.ok(d.dist("H", "D"), F(a + b, 2)))
    return (f"Основания равнобедренной трапеции {b} и {a}, боковая сторона {s}. Найдите высоту BH.", opts(h, [s - x, x, 2 * h], r),
            f"AH = ({a} − {b}) : 2 = {x}, BH = √({s}² − {x}²) = {h}.", d.ok(d.dist("B", "H"), h))


@plane("pl-trap-area", "4.4.5", 40)
def _(r):
    b, a, h = r.randint(3, 12), r.randint(6, 20), r.randint(3, 10)
    if (a + b) * h % 2 or not 0.35 < b / a < 0.8 or not 0.35 < h / a < 0.75:
        return None
    x = r.uniform(0.25, 0.6) * (a - b)
    t = trap(a, b, h, x)
    t["H"] = (x, 0)
    d = Draw(r, t).poly("ABCD").segs("BH").right("H", "B", "D").len("B", "C", b).len("A", "D", a).len("B", "H", h)
    S = (a + b) * h // 2
    return ("Найдите площадь трапеции ABCD.", opts(S, [2 * S, a * h, b * h], r), f"Полусумма оснований на высоту: ({b} + {a}) : 2 · {h} = {S}.", d.ok(d.area("ABCD"), S))


@plane("pl-trap-diagonals", "4.4.5", 50)
def _(r):
    p, q = r.choice([(1, 2), (2, 3), (1, 3), (3, 4), (3, 5)])
    k, z = r.randint(1, 5), r.randint(1, 4)
    a = 1.8
    t = trap(a, a * p / q, r.uniform(0.95, 1.15), r.uniform(0.2, 0.6) * a * (1 - p / q))
    t["O"] = cross_lines(t["A"], t["C"], t["B"], t["D"])
    b0, a0 = p * z * 2, q * z * 2
    d = Draw(r, t).poly("ABCD").segs("AC", "BD")
    d.ok(d.dist("O", "C") / d.dist("A", "O"), F(p, q))
    if r.random() < 0.6:
        co, ao = p * k, q * k
        d.len("B", "C", b0).len("A", "D", a0).len("C", "O", co).len("A", "O", "?")
        return (f"ABCD — трапеция, BC = {b0}, AD = {a0}, CO = {co}. Найдите AO.", opts(ao, [co, co + a0 - b0, F(co * p, q), ao + co], r),
                f"Треугольники BOC и DOA подобны: AO : CO = AD : BC = {q} : {p}. AO = {ao}.", d)
    s = p * p * k
    d.fill([t["B"], t["O"], t["C"]])
    return (f"ABCD — трапеция, BC : AD = {p} : {q}, площадь треугольника BOC равна {s}. Найдите площадь треугольника AOD.",
            opts(q * q * k, [F(s * q, p), p * q * k, s * 2], r),
            f"Треугольники подобны, площади относятся как квадраты: {s} · {q * q} : {p * p} = {q * q * k}.",
            d.ok(d.area("AOD") / d.area("BOC"), F(q * q, p * p)))


@plane("pl-trap-equal-areas", "4.4.5", 24)
def _(r):
    a = 1.8
    t = trap(a, a * r.uniform(0.45, 0.7), r.uniform(1.0, 1.2), r.uniform(0.05, 0.35))
    t["O"] = cross_lines(t["A"], t["C"], t["B"], t["D"])
    s = r.randint(4, 40)
    d = Draw(r, t).poly("ABCD").segs("AC", "BD").fill([t["A"], t["B"], t["O"]])
    return (f"ABCD — трапеция с основаниями AD и BC, площадь треугольника AOB равна {s}. Найдите площадь треугольника COD.",
            opts(s, [2 * s, F(s, 2), 4 * s], r),
            "Треугольники ABD и ACD равны по площади (общее основание и высота). Отнимаем общий AOD — остаются равные AOB и COD.",
            d.ok(d.area("AOB"), d.area("COD")))


@plane("pl-quad-sum", "4.4.1", 30)
def _(r):
    A, B, C, D = (0, 0), (r.uniform(0.1, 0.4), r.uniform(0.9, 1.2)), (r.uniform(1.4, 1.7), r.uniform(1.1, 1.4)), (r.uniform(1.6, 2.0), r.uniform(-0.2, 0.1))
    # подгоняем углы к целым: A, B и D задаём, C получается
    a, b, dd = r.randrange(65, 95), r.randrange(85, 120), r.randrange(60, 85)
    if abs(a - 90) < 3 or abs(b - 90) < 3:
        return None
    B = polar(A, 1.0, a)
    D = (r.uniform(1.5, 1.8), 0)
    C = cross_lines(B, polar(B, 1, a - 180 + b), D, polar(D, 1, 180 - dd))
    c = 360 - a - b - dd
    if not (60 < c < 150 and C[1] > 0.5 and C[0] > B[0] + 0.5) or abs(c - 90) < 3:
        return None
    d = Draw(r, dict(A=A, B=B, C=C, D=D)).poly("ABCD").ang("B", "A", "D", f"{a}°").ang("A", "B", "C", f"{b}°").ang("C", "D", "A", f"{dd}°").ang("B", "C", "D", "?", 2)
    return ("Найдите угол C четырёхугольника ABCD.", degs(c, [180 - dd, 180 - b, 180 - a], r),
            f"Сумма углов четырёхугольника 360°: 360° − {a}° − {b}° − {dd}° = {c}°.", d.ok(d.angle("BCD"), c))


@plane("pl-varignon", "4.4.1", 30)
def _(r):
    A, B, C, D = (0, 0), (r.uniform(0.2, 0.5), r.uniform(1.0, 1.3)), (r.uniform(1.5, 1.8), r.uniform(1.0, 1.4)), (r.uniform(1.9, 2.2), r.uniform(-0.1, 0.2))
    t = dict(A=A, B=B, C=C, D=D, K=mid(A, B), L=mid(B, C), M=mid(C, D), N=mid(D, A))
    p, q = r.randint(5, 20), r.randint(5, 20)
    if p == q:
        return None
    d = Draw(r, t).poly("ABCD").poly("KLMN").seg("A", "C", dashed=True).seg("B", "D", dashed=True)
    d.ok(2 * (d.dist("K", "L") + d.dist("L", "M")), d.dist("A", "C") + d.dist("B", "D"))
    return (f"K, L, M, N — середины сторон четырёхугольника ABCD, AC = {p}, BD = {q}. Найдите периметр KLMN.",
            opts(p + q, [2 * (p + q), F(p + q, 2), p * 2], r),
            f"Стороны KLMN — средние линии, они равны половинам диагоналей: 2 · ({n(F(p, 2))} + {n(F(q, 2))}) = {p + q}.", d)


@plane("pl-quad-area-diag", "4.4.1", 30)
def _(r):
    p, q = r.randint(3, 14) * 2, r.randint(3, 14)
    w = r.choice([90, 30, 150])
    if not 0.5 < p / q < 2:
        return None
    u, v = r.uniform(0.35, 0.6), r.uniform(0.35, 0.6)
    O = (0, 0)
    t = dict(A=polar(O, p * u, 180), C=polar(O, p * (1 - u), 0), B=polar(O, q * v, w), D=polar(O, q * (1 - v), w + 180), O=O)
    if w != 90:
        t = {**t}
    S = F(p * q, 2) if w == 90 else F(p * q, 4)
    d = Draw(r, t).poly("ABCD").segs("AC", "BD")
    if w == 90:
        d.right("O", "B", "C")
        return (f"Диагонали четырёхугольника перпендикулярны и равны {p} и {q}. Найдите площадь.", opts(S, [p * q, F(p * q, 4), p + q], r),
                f"Половина произведения перпендикулярных диагоналей: {p} · {q} : 2 = {n(S)}.", d.ok(d.area("ABCD"), S))
    d.ang("B", "O", "C", f"{w}°")
    return (f"Диагонали четырёхугольника ABCD равны {p} и {q}. Найдите площадь.", opts(S, [2 * S, 4 * S, p + q], r),
            f"S = ½ · {p} · {q} · sin {w}° = {n(S)}.", d.ok(d.area("ABCD"), S))


# ====================================== окружность ======================================

def arc_pts(R, a, b, k=48):
    return [on(R, a + (b - a) * i / k) for i in range(k + 1)]


@plane("pl-circle-parts", "4.5.1", 42, "theory")
def _(r):
    what = r.choice(["радиус", "диаметр", "хорда", "касательная", "секущая", "дуга", "сектор", "сегмент"])
    t = r.randrange(0, 360, 15)
    w = r.randrange(70, 130, 10)
    O = (0, 0)
    pts = dict(O=O, _a=on(1, t), _b=on(1, t + w), _c=on(1, t + 180))
    if what == "касательная":
        T = on(1, t)
        pts.update(_d=polar(T, 1.1, t + 90), _e=polar(T, 1.1, t - 90))
    if what == "секущая":
        a, b = on(1, t), on(1, t + w)
        pts.update(_d=lerp(a, b, -0.45), _e=lerp(a, b, 1.45))
    d = Draw(r, pts, [("O", 1)], size=(2.3, 2.1)).dot("O")
    W = dict(width=3.6)
    if what == "радиус":
        d.seg("O", "_a", **W)
    elif what == "диаметр":
        d.seg("_a", "_c", **W)
    elif what == "хорда":
        d.seg("_a", "_b", **W)
    elif what in ("касательная", "секущая"):
        d.seg("_d", "_e", **W)
    elif what == "дуга":
        d.curve(arc_pts(1, t, t + w), 4.5)
    elif what == "сектор":
        d.fill([O, *arc_pts(1, t, t + w)]).seg("O", "_a").seg("O", "_b")
    else:
        d.fill(arc_pts(1, t, t + w)).seg("_a", "_b")
    area_kind = what in ("сектор", "сегмент")
    near = {"сектор": ["сегмент", "дуга", "хорда"], "сегмент": ["сектор", "дуга", "хорда"], "дуга": ["хорда", "сектор", "касательная"],
            "радиус": ["диаметр", "хорда", "касательная"], "диаметр": ["радиус", "секущая", "касательная"], "хорда": ["диаметр", "секущая", "радиус"],
            "касательная": ["секущая", "хорда", "диаметр"], "секущая": ["касательная", "хорда", "диаметр"]}[what]
    why = {"радиус": "Радиус соединяет центр с точкой окружности.", "диаметр": "Диаметр — хорда через центр.", "хорда": "Хорда соединяет две точки окружности.",
           "касательная": "Касательная имеет с окружностью одну общую точку.", "секущая": "Секущая — прямая, которая пересекает окружность в двух точках.",
           "дуга": "Дуга — часть окружности между двумя точками.", "сектор": "Сектор ограничен двумя радиусами и дугой.",
           "сегмент": "Сегмент ограничен хордой и дугой."}[what]
    return (f"Как называется {'закрашенная часть круга' if area_kind else 'то, что выделено жирной линией'}?", [what, *near], why, d)


@plane("pl-arc-inscribed", "4.5.2", 50)
def _(r):
    arc = 2 * r.randrange(25, 75)
    t = 270 - arc / 2 + r.randrange(-15, 16)
    c = t + arc + (360 - arc) * r.uniform(0.35, 0.65)
    d = Draw(r, dict(A=on(1, t), B=on(1, t + arc), C=on(1, c)), [((0, 0), 1)]).segs("CA", "CB").curve(arc_pts(1, t, t + arc), 3.6)
    if r.random() < 0.5:
        d.ang("A", "C", "B", "?")
        return (f"Выделенная дуга AB равна {arc}°. Найдите ∠ACB.", degs(arc // 2, [arc, 180 - arc, 90 - arc // 2], r),
                f"Вписанный угол равен половине дуги, на которую опирается: {arc}° : 2 = {arc // 2}°.", d.ok(d.angle("ACB"), arc // 2))
    d.ang("A", "C", "B", f"{arc // 2}°")
    return ("Найдите градусную меру выделенной дуги AB.", degs(arc, [arc // 2, 180 - arc, 360 - arc if arc > 90 else 180 - arc // 2], r, 360),
            f"Дуга вдвое больше вписанного угла: 2 · {arc // 2}° = {arc}°.", d.ok(2 * d.angle("ACB"), arc))


@plane("pl-arc-same", "4.5.2", 36)
def _(r):
    arc = 2 * r.randrange(25, 62)
    t = 270 - arc / 2
    free = 360 - arc
    pts = dict(A=on(1, t), B=on(1, t + arc), C=on(1, t + arc + free * r.uniform(0.28, 0.42)), D=on(1, t + arc + free * r.uniform(0.58, 0.72)))
    d = Draw(r, pts, [((0, 0), 1)]).segs("CA", "CB", "DA", "DB").ang("A", "C", "B", f"{arc // 2}°").ang("A", "D", "B", "?", 2)
    return ("Найдите ∠ADB.", degs(arc // 2, [arc, 180 - arc // 2, 90 - arc // 2], r),
            "Вписанные углы, которые опираются на одну дугу, равны.", d.ok(d.angle("ADB"), arc // 2))


@plane("pl-diameter-angle", "4.5.2", 40)
def _(r):
    al = r.randrange(22, 69)
    pts = dict(A=on(1, 180), B=on(1, 0), C=on(1, 2 * al), O=(0, 0))
    v = r.random() < 0.5
    d = Draw(r, pts, [("O", 1)]).segs("AB", "AC", "BC").dot("O").ang("B", "A", "C", f"{al}°")
    if v:
        d.ang("A", "B", "C", "?", 2)
        return ("AB — диаметр окружности. Найдите ∠ABC.", degs(90 - al, [al, 180 - al, 2 * al], r),
                f"Угол, опирающийся на диаметр, прямой: ∠C = 90°, ∠B = 90° − {al}° = {90 - al}°.", d.ok(d.angle("ABC"), 90 - al))
    d.seg("O", "C").ang("B", "O", "C", "?", 2)
    return ("AB — диаметр, O — центр окружности. Найдите ∠BOC.", degs(2 * al, [al, 90 - al, 180 - 2 * al], r),
            f"Центральный угол вдвое больше вписанного, опирающегося на ту же дугу: 2 · {al}° = {2 * al}°.", d.ok(d.angle("BOC"), 2 * al))


@plane("pl-chords-angle", "4.5.2", 40)
def _(r):
    x, y = r.randrange(40, 111, 2), r.randrange(40, 111, 2)
    g = (360 - x - y) * r.uniform(0.42, 0.58)
    t = 90 - x / 2
    A, C, B, D = on(1, t), on(1, t + x), on(1, t + x + g), on(1, t + x + g + y)
    # хорды AB и CD: дуги AC = x и BD = y
    pts = dict(A=A, B=B, C=C, D=D, E=cross_lines(A, B, C, D))
    d = Draw(r, pts, [((0, 0), 1)]).segs("AB", "CD").ang("A", "E", "C", "?", 2).curve(arc_pts(1, t, t + x), 3.6).curve(arc_pts(1, t + x + g, t + x + g + y), 3.6)
    v = F(x + y, 2)
    return (f"Хорды AB и CD пересекаются в точке E. Дуга AC равна {x}°, дуга BD равна {y}°. Найдите ∠AEC.", degs(v, [x + y, F(abs(x - y), 2), F(x, 2), F(y, 2)], r),
            f"Угол между хордами — полусумма дуг: ({x}° + {y}°) : 2 = {n(v)}°.", d.ok(d.angle("AEC"), v))


def pencil(x, y):
    """Точки на окружности: из внешней точки P две секущие; дуги между ними x (дальняя) и y (ближняя), рисунок симметричен"""
    return on(1, 180 - y / 2), on(1, 180 + y / 2), on(1, x / 2), on(1, -x / 2)


@plane("pl-secants-angle", "4.5.3", 40)
def _(r):
    x, y = r.randrange(90, 151, 2), r.randrange(24, 71, 2)
    if not 25 <= (x - y) / 2 <= 55:
        return None
    A, C, B, D = pencil(x, y)
    P = cross_lines(A, B, C, D)
    d = Draw(r, dict(P=P, A=A, B=B, C=C, D=D), [((0, 0), 1)], size=(3.0, 1.95)).segs("PB", "PD").ang("B", "P", "D", "?", 2)
    d.curve(arc_pts(1, -x / 2, x / 2), 3.6).curve(arc_pts(1, 180 - y / 2, 180 + y / 2), 3.6)
    v = F(x - y, 2)
    return (f"Дуга BD равна {x}°, дуга AC равна {y}°. Найдите угол P между секущими.", degs(v, [F(x + y, 2), x - y, F(x, 2)], r),
            f"Угол между секущими — полуразность дуг: ({x}° − {y}°) : 2 = {n(v)}°.", d.ok(d.angle("BPD"), v))


@plane("pl-tangent-chord", "4.5.3", 40)
def _(r):
    arc = 2 * r.randrange(25, 81)
    A = on(1, 270)
    pts = dict(A=A, B=on(1, 270 + arc), O=(0, 0), _T=(1.25, -1), _S=(-1.25, -1))
    d = Draw(r, pts, [("O", 1)]).seg("_S", "_T").segs("AB", "OA", "OB").dot("O")
    if r.random() < 0.5:
        d.ang("A", "O", "B", f"{arc}°").ang("_T", "A", "B", "?", 2)
        return ("Прямая касается окружности в точке A. Найдите отмеченный угол между касательной и хордой AB.", degs(arc // 2, [arc, 90 - arc // 2, 180 - arc], r),
                f"Угол между касательной и хордой — половина дуги AB: {arc}° : 2 = {arc // 2}°.", d.ok(angle(d.raw["_T"], d.raw["A"], d.raw["B"]), arc // 2))
    d.ang("_T", "A", "B", f"{arc // 2}°").ang("A", "O", "B", "?", 2)
    return ("Прямая касается окружности в точке A, O — центр. Найдите ∠AOB.", degs(arc, [arc // 2, 180 - arc, 90 - arc // 2], r),
            f"Дуга AB вдвое больше угла между касательной и хордой: 2 · {arc // 2}° = {arc}°.", d.ok(d.angle("AOB"), arc))


@plane("pl-tangents-angle", "4.5.3", 50)
def _(r):
    p = r.randrange(36, 86, 2)
    c = 180 - p          # центральный угол AOB
    P = (1 / math.sin(math.radians(p / 2)), 0)
    pts = dict(O=(0, 0), P=P, A=on(1, c / 2), B=on(1, -c / 2))
    d = Draw(r, pts, [("O", 1)], size=(3.0, 1.95)).segs("PA", "PB").dot("O")
    v = r.randrange(3)
    if v == 0:
        d.segs("OA", "OB").ang("A", "P", "B", f"{p}°").ang("A", "O", "B", "?", 2)
        return ("PA и PB — касательные, O — центр. Найдите ∠AOB.", degs(c, [p, 90 + p, 2 * p], r),
                f"Радиусы перпендикулярны касательным, поэтому ∠AOB = 180° − {p}° = {c}°.", d.ok(d.angle("AOB"), c))
    if v == 1:
        d.segs("AB").ang("A", "P", "B", f"{p}°").ang("P", "A", "B", "?", 2)
        x = 90 - p // 2
        return ("PA и PB — касательные к окружности. Найдите ∠PAB.", degs(x, [p, 180 - p, p // 2], r),
                f"PA = PB, треугольник равнобедренный: (180° − {p}°) : 2 = {x}°.", d.ok(d.angle("PAB"), x))
    d.segs("OA", "OP").ang("O", "P", "A", f"{p // 2}°").ang("P", "O", "A", "?", 2).right("A", "O", "P")
    return ("PA и PB — касательные, O — центр. Найдите ∠POA.", degs(c // 2, [p // 2, p, 90 + p // 2], r),
            f"OA ⊥ PA, поэтому ∠POA = 90° − {p // 2}° = {c // 2}°.", d.ok(d.angle("POA"), c // 2))


@plane("pl-tangent-length", "4.5.3", 40)
def _(r):
    R, t, o = r.choice([(a, b, c) for x in TRIPLES for a, b, c in (x, (x[1], x[0], x[2])) if 0.5 < b / a < 2.5])
    w = math.degrees(math.atan2(t, R))
    pts = dict(O=(0, 0), P=(o, 0), A=on(R, w))
    d = Draw(r, pts, [("O", R)], size=(3.0, 1.95)).segs("OA", "OP", "PA").right("A", "O", "P").dot("O")
    v = r.randrange(3)
    if v == 0:
        d.len("O", "A", R).len("O", "P", o).len("P", "A", "?")
        return (f"PA — касательная, OA = {R}, OP = {o}. Найдите PA.", opts(t, [o - R, F(o, 2), o + R], r),
                f"Радиус в точку касания перпендикулярен касательной: PA = √({o}² − {R}²) = {t}.", d.ok(d.dist("P", "A"), t))
    if v == 1:
        d.len("P", "A", t).len("O", "P", o).len("O", "A", "?")
        return (f"PA — касательная, PA = {t}, OP = {o}. Найдите радиус.", opts(R, [o - t, F(o, 2), t], r),
                f"OA ⊥ PA: OA = √({o}² − {t}²) = {R}.", d.ok(d.dist("O", "A"), R))
    d.len("O", "A", R).len("P", "A", t).len("O", "P", "?")
    return (f"PA — касательная, OA = {R}, PA = {t}. Найдите OP.", opts(o, [R + t, F(R + t, 2), 2 * R], r),
            f"OA ⊥ PA: OP = √({R}² + {t}²) = {o}.", d.ok(d.dist("O", "P"), o))


@plane("pl-chord-distance", "4.5.1", 40)
def _(r):
    h, m, R = r.choice([(a, b, c) for x in TRIPLES for a, b, c in (x, (x[1], x[0], x[2])) if 0.4 < a / b < 1.8])
    w = math.degrees(math.atan2(m, h))
    pts = dict(O=(0, 0), A=on(R, 270 - w), B=on(R, 270 + w), H=(0, -h))
    d = Draw(r, pts, [("O", R)], size=(2.6, 2.2)).segs("AB", "OH", "OA").right("H", "O", "B").dot("O")
    v = r.randrange(3)
    if v == 0:
        d.len("O", "A", R).len("O", "H", h)
        return (f"Радиус окружности {R}, расстояние от центра до хорды AB равно {h}. Найдите AB.", opts(2 * m, [m, R + h, 2 * R], r),
                f"AH = √({R}² − {h}²) = {m}, H — середина хорды: AB = {2 * m}.", d.ok(d.dist("A", "B"), 2 * m))
    if v == 1:
        d.len("O", "A", R).len("O", "H", "?")
        return (f"Радиус окружности {R}, хорда AB = {2 * m}. Найдите расстояние от центра до хорды.", opts(h, [m, R - m, abs(2 * m - R)], r),
                f"Перпендикуляр из центра делит хорду пополам: OH = √({R}² − {m}²) = {h}.", d.ok(d.dist("O", "H"), h))
    d.len("O", "H", h).len("O", "A", "?")
    return (f"Хорда AB = {2 * m}, расстояние от центра до неё {h}. Найдите радиус.", opts(R, [m + h, 2 * m, F(2 * m + h, 2)], r),
            f"AH = {m}, OA = √({h}² + {m}²) = {R}.", d.ok(d.dist("O", "A"), R))


# ---- отрезки хорд, секущих, касательных

@plane("pl-chords-product", "4.5.3", 60)
def _(r):
    a, b, c = (r.randint(2, 12) for _ in range(3))
    e = F(a * b, c)
    if e.denominator != 1 or e < 2 or e > 16 or len({a, b, c, int(e)}) < 3 or max(a, b, c, e) / min(a, b, c, e) > 4.5:
        return None
    e = int(e)
    w = math.radians(r.randrange(62, 95))
    # E в начале, AB вдоль Ox: A(-a, 0), B(b, 0), C под углом w на расстоянии c, D напротив на e
    A, B, C = (-a, 0), (b, 0), (c * math.cos(w), c * math.sin(w))
    D = (-e * math.cos(w), -e * math.sin(w))
    ox = (b - a) / 2
    oy = (c * c - 2 * ox * C[0] - a * b) / (2 * C[1])
    R = math.hypot(ox + a, oy)
    if abs(math.dist(D, (ox, oy)) - R) > 1e-6:
        return None
    ask = r.choice(["ED", "AE"])
    d = Draw(r, dict(A=A, B=B, C=C, D=D, E=(0, 0)), [((ox, oy), R)], size=(2.6, 2.2)).segs("AB", "CD")
    val = {"AE": a, "EB": b, "CE": c, "ED": e}
    for s, v in val.items():
        d.len(s[0], s[1], "?" if s == ask else v)
    given = ", ".join(f"{s} = {v}" for s, v in val.items() if s != ask)
    d.ok(d.dist(*ask), val[ask])
    p, q, z = (c, e, a * b) if ask == "ED" else (b, a, c * e)
    return (f"Хорды AB и CD пересекаются в точке E, {given}. Найдите {ask}.", opts(val[ask], [abs(a + b - c), F(b * c, a), F(a * c, b)], r),
            f"Произведения отрезков хорд равны: AE · EB = CE · ED. {ask} = {z} : {p} = {q}.", d)


@plane("pl-tangent-secant", "4.5.3", 50)
def _(r):
    m, k, s = r.choice([(1, 2, 1), (1, 2, 2), (1, 2, 3), (1, 2, 4), (2, 3, 1), (2, 3, 2), (1, 3, 1), (1, 3, 2), (3, 4, 1), (3, 5, 1), (1, 2, 5), (2, 3, 3)])
    pa, pb, t = m * m * s, k * k * s, m * k * s
    # окружность через A(pa, 0), B(pb, 0); касательная из P(0, 0) длины t; центр выбираем пониже прямой
    ox, half = (pa + pb) / 2, (pb - pa) / 2
    oy = -r.uniform(0.25, 0.8) * half
    R = math.hypot(half, oy)
    dist = math.hypot(ox, oy)
    w = math.atan2(oy, ox) - math.asin(R / dist)
    T = (t * math.cos(w), t * math.sin(w))
    d = Draw(r, dict(P=(0, 0), A=(pa, 0), B=(pb, 0), C=T), [((ox, oy), R)], size=(3.0, 2.1)).segs("PB", "PC")
    v = r.randrange(3)
    d.ok(d.dist("P", "C"), t).ok(math.dist(T, (ox, oy)), R)
    if v == 0:
        d.len("P", "A", pa).len("A", "B", pb - pa).len("P", "C", "?")
        return (f"PC — касательная, PA = {pa}, AB = {pb - pa}. Найдите PC.", opts(t, [F(pa + pb, 2), pb - pa, pa + 1], r),
                f"Квадрат касательной равен произведению секущей на её внешнюю часть: PC² = PA · PB = {pa} · {pb} = {t * t}, PC = {t}.", d)
    if v == 1:
        d.len("P", "A", pa).len("P", "C", t)
        return (f"PC — касательная, PC = {t}, PA = {pa}. Найдите PB.", opts(pb, [pb - pa, 2 * t, t + pa], r),
                f"PC² = PA · PB: PB = {t * t} : {pa} = {pb}.", d.ok(d.dist("P", "B"), pb))
    d.len("P", "A", pa).len("P", "C", t).len("A", "B", "?")
    return (f"PC — касательная, PC = {t}, внешняя часть секущей PA = {pa}. Найдите внутреннюю часть AB.", opts(pb - pa, [pb, t, t - pa], r),
            f"PB = {t * t} : {pa} = {pb}, AB = {pb} − {pa} = {pb - pa}.", d.ok(d.dist("A", "B"), pb - pa))


@plane("pl-two-secants", "4.5.3", 50)
def _(r):
    pa, pc = r.randint(3, 9), r.randint(3, 9)
    pb = r.randint(pa + 3, pa * 3)
    pd = F(pa * pb, pc)
    if pa == pc or pd.denominator != 1 or pd < pc + 3 or pd > pc * 3.2:
        return None
    pd = int(pd)
    w = math.radians(r.randrange(28, 46))
    C, D = (pc * math.cos(w), pc * math.sin(w)), (pd * math.cos(w), pd * math.sin(w))
    ox = (pa + pb) / 2
    # центр: середина AB по x и на серединном перпендикуляре CD
    M = mid(C, D)
    oy = M[1] + (M[0] - ox) * math.cos(w) / math.sin(w)
    R = math.dist((ox, oy), (pa, 0))
    if R > 1.6 * pb or abs(math.dist((ox, oy), D) - R) > 1e-6:
        return None
    d = Draw(r, dict(P=(0, 0), A=(pa, 0), B=(pb, 0), C=C, D=D), [((ox, oy), R)], size=(3.0, 2.2)).segs("PB", "PD")
    d.len("P", "A", pa).len("A", "B", pb - pa).len("P", "C", pc)
    if r.random() < 0.5:
        return (f"PA = {pa}, AB = {pb - pa}, PC = {pc}. Найдите PD.", opts(pd, [pd - pc, pb - pa + pc, F(pa * (pb - pa), pc)], r),
                f"PA · PB = PC · PD: PB = {pb}, PD = {pa} · {pb} : {pc} = {pd}.", d.ok(d.dist("P", "D"), pd))
    d.len("C", "D", "?")
    return (f"PA = {pa}, AB = {pb - pa}, PC = {pc}. Найдите CD.", opts(pd - pc, [pd, pb - pa, F(pa * (pb - pa), pc)], r),
            f"PA · PB = PC · PD: PD = {pa} · {pb} : {pc} = {pd}, CD = {pd} − {pc} = {pd - pc}.", d.ok(d.dist("C", "D"), pd - pc))


@plane("pl-arc-length", "4.5.4", 50)
def _(r):
    R, w = r.randint(2, 18), r.choice([30, 40, 45, 60, 72, 80, 90, 120, 135, 150])
    length, S = F(R * w, 180), F(R * R * w, 360)
    t = r.randrange(0, 360, 20)
    d = Draw(r, dict(O=(0, 0), A=on(1, t), B=on(1, t + w)), [("O", 1)], size=(2.4, 2.1)).segs("OA", "OB").dot("O").ang("A", "O", "B", f"{w}°").len("O", "A", R)
    if r.random() < 0.5:
        if length.denominator > 2:
            return None
        d.curve(arc_pts(1, t, t + w), 4.5)
        return ("Найдите длину выделенной дуги, делённую на π.", opts(length, [2 * length, S, F(length, 2), 2 * R], r),
                f"Дуга — часть окружности: 2πR · {w}/360 = 2π · {R} · {w}/360 = {n(length)}π.", d.ok(math.radians(d.angle("AOB")) * R / math.pi, length))
    if S.denominator > 2:
        return None
    d.fill([(0, 0), *arc_pts(1, t, t + w)])
    return ("Найдите площадь закрашенного сектора, делённую на π.", opts(S, [2 * S, length, R * R], r),
            f"Сектор — часть круга: πR² · {w}/360 = π · {R * R} · {w}/360 = {n(S)}π.", d.ok(math.radians(d.angle("AOB")) * R * R / 2 / math.pi, S))


@plane("pl-ring", "4.5.4", 30)
def _(r):
    a, b = sorted(r.sample(range(2, 14), 2))
    if not 0.4 < a / b < 0.75:
        return None
    pts = dict(O=(0, 0), _a=on(a, 200), _b=on(b, 330))
    d = Draw(r, pts, [("O", b), ("O", a)], size=(2.2, 2.1), flip=False).dot("O").seg("O", "_a").seg("O", "_b").len("O", "_a", a).len("O", "_b", b)
    ring = arc_pts(b, 0, 360, 72) + arc_pts(a, 360, 0, 72)
    d.fill(ring)
    S = b * b - a * a
    return ("Найдите площадь кольца, делённую на π.", opts(S, [(b - a) ** 2, b * b, b * b + a * a, 2 * (b - a)], r),
            f"Из площади большого круга вычитаем площадь малого: {b}² − {a}² = {S}.", d.ok(d.dist("O", "_b") ** 2 - d.dist("O", "_a") ** 2, S))


# ====================================== вписанные и описанные ======================================

@plane("pl-cyclic-quad", "4.6.4", 50)
def _(r):
    arcs = [2 * r.randrange(30, 65) for _ in range(3)]
    last = 360 - sum(arcs)
    if not 50 <= last <= 130:
        return None
    t = [200]
    for x in arcs:
        t.append(t[-1] - x)
    A, B, C, D = (on(1, x) for x in t)
    d = Draw(r, dict(A=A, B=B, C=C, D=D), [((0, 0), 1)], size=(2.4, 2.1)).poly("ABCD")
    al = round(angle(B, A, D))
    if abs(al - 90) < 4:
        return None
    if r.random() < 0.6:
        d.ang("B", "A", "D", f"{al}°").ang("B", "C", "D", "?", 2)
        return ("Четырёхугольник ABCD вписан в окружность. Найдите ∠C.", degs(180 - al, [al, 90 - al, 360 - 2 * al], r),
                f"Противоположные углы вписанного четырёхугольника дают 180°: 180° − {al}° = {180 - al}°.", d.ok(d.angle("BCD"), 180 - al))
    x, y = round(angle(A, B, D)), round(angle(A, D, B))
    d.segs("BD").ang("A", "B", "D", f"{x}°").ang("A", "D", "B", f"{y}°").ang("B", "C", "D", "?", 2)
    return ("Четырёхугольник ABCD вписан в окружность. Найдите ∠C.", degs(x + y, [180 - x - y, 180 - x, 180 - y], r),
            f"∠A = 180° − {x}° − {y}° = {al}°, ∠C = 180° − {al}° = {x + y}°.", d.ok(d.angle("BCD"), x + y))


@plane("pl-cyclic-diagonals", "4.6.4", 36)
def _(r):
    arcs = [2 * r.randrange(28, 60) for _ in range(3)]
    if not 60 <= 360 - sum(arcs) <= 130:
        return None
    t = [205]
    for x in arcs:
        t.append(t[-1] - x)
    A, B, C, D = (on(1, x) for x in t)
    x, y = arcs[1] // 2, arcs[2] // 2      # ∠BAC, ∠CAD
    d = Draw(r, dict(A=A, B=B, C=C, D=D), [((0, 0), 1)], size=(2.5, 2.2)).poly("ABCD").segs("AC", "BD").ang("B", "A", "D", count=2).ang("C", "B", "D", f"{y}°")
    d.ang("B", "A", "C", "?")
    return (f"ABCD вписан в окружность, ∠BAD = {x + y}°, ∠CBD = {y}°. Найдите ∠BAC.", degs(x, [y, x + y, 180 - x - y], r),
            f"∠CAD = ∠CBD = {y}° — опираются на одну дугу. ∠BAC = {x + y}° − {y}° = {x}°.", d.ok(d.angle("BAC"), x))


@plane("pl-tangential-quad", "4.6.3", 40)
def _(r):
    # касательные в точках с углами t: вершины — пересечения соседних касательных
    t = [r.randrange(75, 105), r.randrange(160, 200), r.randrange(255, 285), r.randrange(340, 380)]

    def vertex(a, b):
        m, h = (a + b) / 2, (b - a) / 2
        return on(1 / math.cos(math.radians(h)), m)

    P = [vertex(t[0], t[1]), vertex(t[1], t[2]), vertex(t[2], t[3]), vertex(t[3], t[0] + 360)]
    B, A, D, C = P
    a, b, c = r.randint(4, 15), r.randint(4, 15), r.randint(4, 15)
    e = a + c - b
    d = Draw(r, dict(A=A, B=B, C=C, D=D), [((0, 0), 1)], size=(2.6, 2.1)).poly("ABCD")
    d.ok(d.dist("A", "B") + d.dist("C", "D"), d.dist("B", "C") + d.dist("A", "D"))
    if r.random() < 0.6:
        if e < 3 or len({a, b, c, e}) < 3:
            return None
        return (f"В четырёхугольник ABCD вписана окружность, AB = {a}, BC = {b}, CD = {c}. Найдите AD.", opts(e, [a + b - c, b, b + c - a, a + c], r),
                f"Суммы противоположных сторон равны: AB + CD = BC + AD. AD = {a} + {c} − {b} = {e}.", d)
    return (f"В четырёхугольник ABCD вписана окружность, AB = {a}, CD = {c}. Найдите периметр.", opts(2 * (a + c), [a + c, 4 * a, a * c], r),
            f"BC + AD = AB + CD = {a + c}, периметр 2 · {a + c} = {2 * (a + c)}.", d)


@plane("pl-tangent-segments", "4.6.3", 50)
def _(r):
    x, y, z = (r.randint(2, 9) for _ in range(3))
    if len({x, y, z}) < 2 or max(x, y, z) / min(x, y, z) > 3:
        return None
    t = sides(y + z, x + z, x + y)
    S = area(*t.values())
    p = x + y + z
    rad = S / p
    I = (x, rad)
    t.update(K=(x, 0), L=lerp(t["B"], t["C"], y / (y + z)), M=lerp(t["A"], t["C"], x / (x + z)))
    d = Draw(r, t, [(I, rad)], size=(2.7, 2.1)).poly("ABC").dot("K", "L", "M")
    if r.random() < 0.5:
        d.len("A", "K", x).len("K", "B", y).len("C", "L", z)
        return (f"Окружность вписана в треугольник ABC. AK = {x}, KB = {y}, CL = {z}. Найдите периметр.", opts(2 * p, [p, x + y + 2 * z, 3 * p], r),
                f"Отрезки касательных из одной вершины равны, каждый входит дважды: 2 · ({x} + {y} + {z}) = {2 * p}.",
                d.ok(d.dist("A", "B") + d.dist("B", "C") + d.dist("A", "C"), 2 * p))
    d.len("A", "K", "?")
    return (f"Окружность вписана в треугольник ABC, AB = {x + y}, BC = {y + z}, AC = {x + z}. Найдите AK.", opts(x, [y, z, F(x + y, 2)], r),
            f"AK = (AB + AC − BC) : 2 = ({x + y} + {x + z} − {y + z}) : 2 = {x}.", d.ok(d.dist("A", "K"), x))


@plane("pl-incircle-area", "4.6.3", 30)
def _(r):
    a, b, c, S = r.choice([*HERON, (3, 4, 5, 6), (6, 8, 10, 24), (5, 12, 13, 30), (8, 15, 17, 60), (9, 12, 15, 54)])
    P, rad = a + b + c, F(2 * S, a + b + c)
    if rad.denominator not in (1, 2):
        return None
    t = sides(a, b, c)
    x = (P - 2 * a) / 2
    I = (x, float(rad))
    t.update(O=I, K=(x, 0))
    d = Draw(r, t, [("O", float(rad))], size=(2.7, 2.1)).poly("ABC").segs("OK").right("K", "O", "B").dot("O")
    v = r.randrange(2)
    if v:
        return (f"Периметр треугольника равен {P}, радиус вписанной окружности {n(rad)}. Найдите площадь.", opts(S, [2 * S, P + rad, F(S, 2)], r),
                f"Площадь — полупериметр на радиус: {n(F(P, 2))} · {n(rad)} = {S}.", d.ok(d.area("ABC"), S))
    return (f"Площадь треугольника равна {S}, периметр {P}. Найдите радиус вписанной окружности.", opts(rad, [F(S, P), 2 * rad, rad + 1], r),
            f"S = p · r, где p — полупериметр {n(F(P, 2))}: r = {S} : {n(F(P, 2))} = {n(rad)}.", d.ok(d.dist("O", "K"), rad))


@plane("pl-trap-incircle", "4.6.3", 30)
def _(r):
    if r.random() < 0.5:
        b, a = r.choice([(4, 9), (2, 8), (8, 18), (4, 16), (9, 16), (18, 32), (9, 25), (3, 12)])
        h = 2 * math.isqrt(a * b) // 2 * 1
        h = math.isqrt(a * b)
        t = trap(a, b, h, (a - b) / 2)
        d = Draw(r, t, [((a / 2, h / 2), h / 2)]).poly("ABCD").tick("A", "B").tick("C", "D").len("A", "D", a).len("B", "C", b)
        s = F(a + b, 2)
        return (f"В равнобедренную трапецию с основаниями {b} и {a} вписана окружность. Найдите боковую сторону.", opts(s, [a - b, a + b, F(a - b, 2)], r),
                f"Сумма боковых сторон равна сумме оснований {a + b}, каждая — {n(s)}.", d.ok(d.dist("A", "B"), s))
    R = r.randint(2, 15)
    t = trap(3.1, 1.3, 2.0, 0.9)
    # касательная трапеция: окружность радиуса 1 между основаниями y = 0 и y = 2, боковые — касательные под углами
    al, de = r.randrange(52, 80), r.randrange(52, 80)
    lx = lambda y, w: -1 / math.sin(math.radians(w)) + (y - 1) / math.tan(math.radians(w))   # noqa: E731
    t = dict(A=(lx(0, al), 0), B=(lx(2, al), 2), C=(-lx(2, de), 2), D=(-lx(0, de), 0), H=(lx(2, al), 0))
    if t["C"][0] - t["B"][0] < 0.7:
        return None
    d = Draw(r, t, [((0, 1), 1)]).poly("ABCD").segs("BH").right("H", "B", "D")
    return (f"В трапецию вписана окружность радиуса {R}. Найдите высоту трапеции BH.", opts(2 * R, [R, 3 * R, 4 * R], r),
            f"Высота равна диаметру вписанной окружности: 2 · {R} = {2 * R}.", d.ok(d.dist("B", "H"), 2))


@plane("pl-sine-radius", "4.6.1", 40)
def _(r):
    ga = r.choice([30, 150])
    R = r.randint(3, 16)
    c = R          # AB = 2R sin 30° = R
    t = 90 if ga == 150 else 270
    A, B = on(1, 270 - 30), on(1, 270 + 30)
    C = on(1, r.randrange(60, 121)) if ga == 30 else on(1, r.choice([264, 276, 270]))
    if ga == 150:
        A, B = on(1, 240), on(1, 300)
        C = on(1, r.randrange(262, 279))
    d = Draw(r, dict(A=A, B=B, C=C, O=(0, 0)), [("O", 1)], size=(2.4, 2.2)).poly("ABC").dot("O").ang("A", "C", "B", f"{ga}°")
    d.ok(d.dist("A", "B"), 1)
    if r.random() < 0.5:
        return (f"AB = {c}, ∠C = {ga}°. Найдите радиус описанной окружности.", opts(R, [2 * R, F(R, 2), 3 * R], r),
                f"AB = 2R · sin C, sin {ga}° = 1/2: 2R = {c} : 1/2 = {2 * R}, R = {R}.", d)
    return (f"Радиус описанной окружности {R}, ∠C = {ga}°. Найдите AB.", opts(c, [2 * R, F(R, 2), 3 * R], r),
            f"AB = 2R · sin C = 2 · {R} · 1/2 = {c}.", d)


@plane("pl-equilateral-circles", "4.6.4", 36)
def _(r):
    a = r.randint(1, 9)       # высота 3a, R = 2a, r = a, сторона 2a√3
    pts = dict(A=on(2, 210), B=on(2, 330), C=on(2, 90), O=(0, 0), H=(0, -1))
    circ = r.random() < 0.5
    d = Draw(r, pts, [("O", 2 if circ else 1)], size=(2.5, 2.2)).poly("ABC").dot("O")
    v = r.randrange(3)
    if circ:
        d.segs("OA").ok(d.dist("O", "A") / d.dist("A", "B"), 1 / R3)
        if v < 2:
            return (f"Сторона правильного треугольника {2 * a}√3. Найдите радиус описанной окружности.", opts(2 * a, [a, 3 * a, 4 * a], r),
                    f"R = a/√3 = {2 * a}√3 : √3 = {2 * a}.", d)
        return (f"Высота правильного треугольника {3 * a}. Найдите радиус описанной окружности.", opts(2 * a, [a, F(3 * a, 2), 3 * a], r),
                f"Центр делит высоту 2 : 1, радиус — 2/3 высоты: {2 * a}.", d)
    d.segs("CH").right("H", "C", "B").ok(d.dist("C", "H"), 3 * d.dist("O", "H"))
    if v < 2:
        return (f"Высота правильного треугольника CH = {3 * a}. Найдите радиус вписанной окружности.", opts(a, [2 * a, F(3 * a, 2), 3 * a], r),
                f"Радиус вписанной окружности — треть высоты: {3 * a} : 3 = {a}.", d)
    return (f"Радиус вписанной в правильный треугольник окружности равен {a}. Найдите высоту CH.", opts(3 * a, [2 * a, 4 * a, F(3 * a, 2)], r),
            f"Высота втрое больше радиуса вписанной окружности: 3 · {a} = {3 * a}.", d)


@plane("pl-regular", "4.6.5", 50)
def _(r):
    k = r.choice([5, 6, 6, 6, 8, 9, 10, 12])
    names = "ABCDEF" if k == 6 else None
    pts = {(names[i] if names else f"_{i}"): on(1, 90 + 180 / k + 360 * i / k) for i in range(k)}
    ring = list(pts)
    pts["O"] = (0, 0)
    v = r.randrange(3)
    a = r.randint(2, 16)
    if k == 6 and v == 0:
        d = Draw(r, pts, size=(2.3, 2.2)).poly(ring).segs("OA", "OB").dot("O").len("A", "B", a).ok(1.0, math.dist(pts["A"], pts["B"]))
        return (f"Сторона правильного шестиугольника {a}. Найдите радиус описанной окружности.", opts(a, [2 * a, F(a, 2), 3 * a], r),
                "Треугольник AOB равносторонний, поэтому радиус равен стороне.", d)
    if k == 6 and v == 1:
        long = r.random() < 0.5
        d = Draw(r, pts, size=(2.3, 2.2)).poly(ring).segs("AD" if long else "AC").len("A", "B", a)
        if long:
            return (f"Сторона правильного шестиугольника {a}. Найдите большую диагональ AD.", opts(2 * a, [a, 3 * a, F(3 * a, 2)], r),
                    f"Большая диагональ — диаметр описанной окружности: 2 · {a} = {2 * a}.", d.ok(d.dist("A", "D"), 2))
        d.ok(d.dist("A", "C"), R3)
        return (f"Сторона правильного шестиугольника {a}. Найдите меньшую диагональ AC.", [f"{a}√3", f"{a}√2", n(2 * a), n(a)],
                f"В треугольнике ABC стороны {a}, угол B = 120°: AC = {a}√3.", d)
    d = Draw(r, pts, size=(2.3, 2.2)).poly(ring).ang(ring[-1], ring[0], ring[1], "?")
    x = F(180 * (k - 2), k)
    name = {5: "пятиугольника", 6: "шестиугольника", 8: "восьмиугольника", 9: "девятиугольника", 10: "десятиугольника", 12: "двенадцатиугольника"}[k]
    if v == 2:
        d = Draw(r, pts, size=(2.3, 2.2)).poly(ring).seg("O", ring[0]).seg("O", ring[1]).dot("O").ang(ring[0], "O", ring[1], "?")
        y = F(360, k)
        return (f"Найдите центральный угол правильного {name}.", degs(y, [x, y * 2, y / 2], r), f"Полный угол делится на {k} равных частей: 360° : {k} = {n(y)}°.",
                d.ok(angle(pts[ring[0]], (0, 0), pts[ring[1]]), y))
    return (f"Найдите угол правильного {name}.", degs(x, [180 - x, x - 12, F(360, k) * 2], r), f"180° · ({k} − 2) : {k} = {n(x)}°.",
            d.ok(angle(pts[ring[-1]], pts[ring[0]], pts[ring[1]]), x))


# ====================================== продвинутая планиметрия ======================================

@plane("pl-common-tangent", "4.10.4", 30)
def _(r):
    m, k, s = r.choice([(1, 2, 1), (1, 2, 2), (2, 3, 1), (1, 3, 1), (3, 4, 1), (1, 2, 3), (2, 3, 2), (3, 5, 1), (4, 5, 1), (1, 3, 2), (1, 2, 4)])
    a, b = m * m * s, k * k * s
    L = 2 * m * k * s
    d = Draw(r, dict(O=(0, b), Q=(L, a), A=(0, 0), B=(L, 0)), [("O", b), ("Q", a)], size=(3.0, 2.1)).segs("AB", "OA", "QB", "OQ").dot("O", "Q")
    d.right("A", "O", "B").right("B", "Q", "A")
    return (f"Окружности с радиусами {b} и {a} касаются внешне, AB — общая касательная. Найдите AB.", opts(L, [a + b, b - a, 2 * a + b], r),
            f"AB = √((R + r)² − (R − r)²) = 2√(Rr) = 2√({b} · {a}) = {L}.", d.ok(d.dist("A", "B"), L).ok(d.dist("O", "Q"), a + b))


@plane("pl-median-length", "4.10.5", 30)
def _(r):
    found = [(a, b, c, m) for a in range(4, 15) for b in range(4, 15) for c in range(a, 15) for m in range(3, 13)
             if 4 * m * m == 2 * a * a + 2 * c * c - b * b and a + c > b * 1.1 and abs(a - c) < b * 0.8 and a != c]
    a, b, c, m = r.choice(found)
    t = sides(a, c, b)       # основание AC = b: точки A, C на оси, B сверху
    t = dict(A=t["A"], C=t["B"], B=t["C"])
    t["M"] = (b / 2, 0)
    d = Draw(r, t).poly("ABC").segs("BM").tick("A", "M").tick("M", "C").len("A", "B", c).len("B", "C", a)
    return (f"AB = {c}, BC = {a}, AC = {b}. Найдите медиану BM.", opts(m, [F(a + c, 2), F(b, 2), m + 2], r),
            f"4 · BM² = 2 · AB² + 2 · BC² − AC² = {2 * c * c} + {2 * a * a} − {b * b} = {4 * m * m}, BM = {m}.", d.ok(d.dist("B", "M"), m))


@plane("pl-orthocenter", "4.10.2", 30)
def _(r):
    al, be = r.randrange(50, 78), r.randrange(50, 78)
    ga = 180 - al - be
    if ga > 75:
        return None
    t = tri(al, be)
    K, L = foot(t["A"], t["B"], t["C"]), foot(t["B"], t["A"], t["C"])
    t.update(K=K, L=L, H=cross_lines(t["A"], K, t["B"], L))
    d = Draw(r, t).poly("ABC").segs("AK", "BL", "KL").right("K", "A", "B").right("L", "B", "A").ang("A", "B", "C", f"{be}°").ang("C", "L", "K", "?", 2)
    return ("AK и BL — высоты треугольника ABC. Найдите ∠CLK.", degs(be, [al, ga, 90 - be, 180 - be], r),
            "Точки A, B, K, L лежат на окружности с диаметром AB. Поэтому ∠CLK = ∠B, а треугольник CLK подобен CBA.", d.ok(d.angle("CLK"), be))


@plane("pl-excircle", "4.10.3", 30)
def _(r):
    a, b, c, S = r.choice([(7, 8, 9, 0), (5, 6, 7, 0), (6, 7, 9, 0), (8, 9, 11, 0), (6, 6, 8, 0), (5, 7, 8, 0), (9, 10, 11, 0), (4, 5, 7, 0), (7, 7, 10, 0), (6, 8, 10, 0)])
    if r.random() < 0.5:
        b, c = c, b
    # вневписанная окружность касается BC и продолжений AB, AC
    t = sides(a, b, c)
    p = F(a + b + c, 2)
    S = area(*t.values())
    ra = S / float(p - a)
    I = (float(p), ra)
    t.update(K=(float(p), 0), M=lerp(t["A"], t["C"], float(p) / b))
    d = Draw(r, t, [(I, ra)], size=(2.7, 2.4)).segs("AK", "AM", "BC").dot("K", "M")
    return (f"Окружность касается стороны BC и продолжений сторон AB и AC. AB = {c}, BC = {a}, AC = {b}. Найдите AK.", opts(p, [2 * p, p - a, c + b - a, c + F(a, 2)], r),
            f"AK = AM, вместе они равны периметру: AK = ({c} + {a} + {b}) : 2 = {n(p)}.", d.ok(d.dist("A", "K"), p).ok(d.dist("A", "M"), p))


@plane("pl-ptolemy", "4.10.5", 24)
def _(r):
    # точка на описанной окружности правильного треугольника: PC = PA + PB
    found = [(x, y, s) for x in range(3, 17) for y in range(3, 17) for s in range(3, 30) if x * x + y * y + x * y == s * s]
    x, y, s = r.choice(found)
    R = s / R3
    # P на дуге AB: хорда PA = x
    w = 2 * math.degrees(math.asin(x / (2 * R)))
    pts = dict(A=on(R, 210), B=on(R, 330), C=on(R, 90), P=on(R, 210 + w))
    d = Draw(r, pts, [((0, 0), R)], size=(2.5, 2.3)).poly("ABC").segs("PA", "PB", "PC").len("P", "A", x).len("P", "B", y)
    return (f"Правильный треугольник ABC вписан в окружность, PA = {x}, PB = {y}. Найдите PC.", opts(x + y, [s, abs(x - y), F(x + y, 2)], r),
            f"По теореме Птолемея PA · BC + PB · AC = PC · AB. Стороны равны, поэтому PC = {x} + {y} = {x + y}.", d.ok(d.dist("P", "C"), x + y))
