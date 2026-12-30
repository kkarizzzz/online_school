"""№3 ЕГЭ «Стереометрия» по чертежу: взаимное расположение прямых и плоскостей, объёмы, площади, комбинации тел.

Каждый вопрос со своим рисунком: фигуру не нужно представлять в уме, данные подписаны на чертеже. Ответы по
многогранникам сверяются с расчётом по координатам (geo3) — ошибка в формуле останавливает сборку.
"""
import math
from fractions import Fraction as F
from itertools import combinations

from review_draw import Clash
from review_gen import gen, options
from review_gen_plane import opts, say
from review_solid import (BOX, FLAT, Round, Solid, ball, box, box_of, box_points, cone, cone_on, cylinder, cylinder_on, fit, prism3, pyramid4,
                          ring, round_points, slab)

from app.bankgen import geo3

SUB = str.maketrans("12", "₁₂")
TRIPLES = [(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13), (9, 12, 15), (12, 9, 15), (8, 15, 17), (15, 8, 17),
           (12, 16, 20), (16, 12, 20), (15, 20, 25), (20, 15, 25), (7, 24, 25), (24, 7, 25), (10, 24, 26), (24, 10, 26), (20, 21, 29), (21, 20, 29)]
QUADS = [(1, 2, 2, 3), (2, 3, 6, 7), (1, 4, 8, 9), (2, 6, 9, 11), (4, 4, 7, 9), (6, 6, 7, 11), (3, 4, 12, 13), (2, 10, 11, 15), (2, 4, 4, 6), (4, 6, 12, 14)]


def stereo(name, lesson, count=40, kind="calc", easy=True):
    def wrap(fn):
        @gen(name, lesson, count=count, kind=kind, easy=easy)
        def make(r):
            try:
                got = fn(r)
                return (*got[:3], got[3].svg()) if got else (None, [], "")
            except Clash:
                return None, [], ""
        return fn
    return wrap


def v(*names) -> str:
    """A1 B1 → A₁B₁"""
    return "".join(names).translate(SUB)


def same(measured, right):
    assert math.isclose(measured, float(right), rel_tol=1e-6, abs_tol=1e-6), f"по координатам {measured}, ответ {right}"


# ------------------------------ 4.8: куб, прямые и плоскости ------------------------------

CUBE = box_points(1, 1, 1)
PAIRS = list(combinations(BOX, 2))
EDGES = [p for p in PAIRS if math.isclose(geo3.dist(CUBE[p[0]], CUBE[p[1]]), 1)]
FACE_DIAGS = [p for p in PAIRS if math.isclose(geo3.dist(CUBE[p[0]], CUBE[p[1]]), math.sqrt(2))]
LONG = [p for p in PAIRS if math.isclose(geo3.dist(CUBE[p[0]], CUBE[p[1]]), math.sqrt(3))]
FACES = {"ABC": "A B C D", "A1B1C1": "A1 B1 C1 D1", "ABB1": "A B B1 A1", "BCC1": "B C C1 B1", "CDD1": "C D D1 C1", "ADD1": "A D D1 A1"}
DIAG_PLANES = {"ACC1": "A C C1 A1", "BDD1": "B D D1 B1", "ABC1": "A B C1 D1", "A1B1C": "A1 B1 C D", "BCD1": "B C D1 A1", "ADC1": "A D C1 B1"}
PLANES = {k: s.split() for k, s in {**FACES, **DIAG_PLANES}.items()}


def normal(name):
    a, b, c = (CUBE[x] for x in PLANES[name][:3])
    return geo3.plane(a, b, c)


def along(p):
    return geo3.sub(CUBE[p[1]], CUBE[p[0]])


def paint(d, name):
    vs = PLANES[name]
    d.face(vs)
    for a, b in zip(vs, vs[1:] + vs[:1]):
        d.line(a, b, 2.4)


def cube(planes=(), lines=(), dots=()) -> Solid:
    d = box()
    for p in planes:
        paint(d, p)
    for a, b in lines:
        d.line(a, b)
    d.dots += list(dots)
    return d


@stereo("st-fourth-point", "4.8.1", 48, "theory")
def _(r):
    name = r.choice(list(PLANES))
    vs = PLANES[name]
    last = r.choice(vs)
    three = sorted(x for x in vs if x != last)
    return (f"Закрашенная плоскость проходит через вершины {v(three[0])}, {v(three[1])} и {v(three[2])} куба. Какая ещё вершина лежит в этой плоскости?",
            say(v(last), [v(x) for x in BOX if x not in three], r), f"Плоскость проходит через вершины {', '.join(map(v, vs))}.", cube([name], dots=three))


@stereo("st-common-line", "4.8.1", 48, "theory")
def _(r):
    p, q = r.sample(list(PLANES), 2)
    both = sorted(set(PLANES[p]) & set(PLANES[q]))
    if len(both) != 2:
        return None
    wrong = [v(*x) for x in EDGES + FACE_DIAGS if set(x) != set(both) and (set(x) <= set(PLANES[p]) or set(x) <= set(PLANES[q]))]
    return (f"По какой прямой пересекаются закрашенные плоскости {v(p)} и {v(q)}?", say(v(*both), wrong, r),
            f"Точки {v(both[0])} и {v(both[1])} лежат в обеих плоскостях, значит, плоскости пересекаются по прямой {v(*both)}.", cube([p, q], dots=both))


@stereo("st-lines-angle", "4.8.2", 60)
def _(r):
    want = r.choice([45, 60, 90])
    a, b = r.sample(EDGES + FACE_DIAGS, 2)
    ang = math.degrees(geo3.angle_lines(along(a), along(b)))
    if not math.isclose(ang, want):
        return None
    why = {45: "Один отрезок параллелен стороне грани, другой — диагональ грани: угол 45°.", 60: "Перенесём одну диагональ параллельно: получится равносторонний треугольник из диагоналей граней, угол 60°.",
           90: "После параллельного переноса прямые образуют прямой угол."}[want]
    if want == 45 and a in FACE_DIAGS and b in FACE_DIAGS:
        return None
    return f"Найдите угол между прямыми {v(*a)} и {v(*b)} куба.", say(f"{want}°", ["30°", "45°", "60°", "90°"], r), why, cube(lines=[a, b])


@stereo("st-line-plane", "4.8.3", 60, "theory")
def _(r):
    want = r.choice(["лежит в плоскости", "параллельна плоскости", "пересекает плоскость"])
    name, ln = r.choice(list(PLANES)), r.choice(EDGES + FACE_DIAGS)
    pl = normal(name)
    if abs(geo3.dot(pl[0], along(ln))) > 1e-9:
        got, why = "пересекает плоскость", "Прямая имеет с плоскостью ровно одну общую точку."
    elif geo3.on_plane(pl, CUBE[ln[0]]):
        got, why = "лежит в плоскости", "Две точки прямой лежат в плоскости, значит, и вся прямая лежит в ней."
    else:
        got, why = "параллельна плоскости", "Прямая параллельна прямой этой плоскости и сама в ней не лежит."
    if got != want:
        return None
    return (f"Как расположена прямая {v(*ln)} относительно закрашенной плоскости {v(name)}?", say(got, ["лежит в плоскости", "параллельна плоскости", "пересекает плоскость"], r), why,
            cube([name], [ln]))


@stereo("st-line-plane-angle", "4.8.3", 40)
def _(r):
    name, ln = r.choice(list(FACES)), r.choice(EDGES + FACE_DIAGS)
    ang = round(math.degrees(geo3.angle_line_plane(along(ln), normal(name))))
    if ang not in (45, 90):
        return None
    return (f"Найдите угол между прямой {v(*ln)} и закрашенной плоскостью {v(name)} куба.", say(f"{ang}°", ["30°", "45°", "60°", "90°"], r),
            "Ребро перпендикулярно грани: угол 90°." if ang == 90 else "Проекция диагонали грани на эту плоскость — ребро куба. Между диагональю квадрата и его стороной 45°.", cube([name], [ln]))


@stereo("st-projection", "4.8.3", 40, "theory")
def _(r):
    name, ln = r.choice(list(FACES)), r.choice(FACE_DIAGS + LONG)
    pl = normal(name)
    ps = [geo3.sub(CUBE[x], geo3.mul(pl[0], geo3.side(pl, CUBE[x]))) for x in ln]
    im = [next(n for n in BOX if geo3.dist(CUBE[n], p) < 1e-9) for p in ps]
    if im[0] == im[1] or set(im) == set(ln) or not set(im) & set(ln):
        return None
    im = sorted(im)
    wrong = [v(*x) for x in combinations(sorted(PLANES[name]), 2) if set(x) != set(im)] + [v(*ln)]
    return (f"Какой отрезок — проекция отрезка {v(*ln)} на закрашенную плоскость {v(name)}?", say(v(*im), wrong, r),
            f"Из концов отрезка опускаем перпендикуляры на плоскость. Их основания — точки {v(im[0])} и {v(im[1])}.", cube([name], [ln]))


def plane_alpha(more, k=1.0):
    """Плоскость α параллелограммом; k — половина ширины"""
    pts = {"_1": (-0.5 * k, -1.15, 0), "_2": (1.7 * k, -1.15, 0), "_3": (1.7 * k, 1.15, 0), "_4": (-0.5 * k, 1.15, 0), **more}
    d = Solid(pts)
    d.poly(["_1", "_2", "_3", "_4"])
    x, y = d.p["_1"]
    rect = (x + 0.2, y + 0.1, 0.06, 0.07)
    d.boxes.append(rect)
    d.items.append(("text", rect[:2], "α", 17, True))
    return d


def slant(h, m, labels=(), line=False) -> Solid:
    """AH — перпендикуляр к α, AM — наклонная, HM — проекция; line — ещё и прямая a через M, перпендикулярная HM"""
    s = 1.35 / max(h, m)
    h, m = h * s, m * s
    more = {"H": (0, 0, 0), "A": (0, 0, h), "M": (m, 0, 0)}
    if line:
        more |= {"_a": (m, -0.95, 0), "_b": (m, 0.95, 0)}
    d = plane_alpha(more, max(m / 1.25, 0.8))
    d.seg("A", "H").seg("H", "M").seg("A", "M", width=2.2).right("H", "A", "M")
    if line:
        d.seg("_a", "_b", width=2.2).right("M", "H", "_a")
        x, y = d.p["_b"]
        d.boxes.append((x + 0.12, y - 0.04, 0.05, 0.06))
        d.items.append(("text", (x + 0.12, y - 0.04), "a", 18, True))
    for (a, b), t in labels:
        d.len(a, b, t)
    return d


@stereo("st-slant", "4.8.3", 60)
def _(r):
    h, m, a = r.choice(TRIPLES)
    if max(h, m) / min(h, m) > 2.5:
        return None
    ask = r.choice(["AM", "AH", "HM"])
    val = {"AH": h, "HM": m, "AM": a}
    names = {"AM": "длину наклонной AM", "AH": "расстояние от точки A до плоскости α", "HM": "длину проекции HM"}
    x, y = [k for k in ("AH", "HM", "AM") if k != ask]
    why = f"Треугольник AHM прямоугольный: AM = √({h}² + {m}²) = {a}." if ask == "AM" else f"Треугольник AHM прямоугольный: {ask} = √({a}² − {val[x if x != 'AM' else y]}²) = {val[ask]}."
    return (f"AH — перпендикуляр к плоскости α. Найдите {names[ask]}.", opts(val[ask], [val[x] + val[y], abs(val[x] - val[y])], r), why,
            slant(h, m, [(x, val[x]), (y, val[y])]))


@stereo("st-slant-angle", "4.8.3", 40)
def _(r):
    k, t = r.randint(2, 15), r.choice([30, 45, 60])
    m, h = math.cos(math.radians(t)), math.sin(math.radians(t))
    if t == 30:
        lab, why = [("AH", k), ("AM", 2 * k)], f"sin M = AH : AM = {k} : {2 * k} = 0,5."
    elif t == 60:
        lab, why = [("HM", k), ("AM", 2 * k)], f"cos M = HM : AM = {k} : {2 * k} = 0,5."
    else:
        lab, why = [("AH", k), ("HM", k)], "AH = HM, треугольник равнобедренный прямоугольный."
    return ("AH — перпендикуляр к плоскости α. Найдите угол между прямой AM и плоскостью α.", say(f"{t}°", ["30°", "45°", "60°", "90°"], r), f"Нужен угол AMH. {why} Угол равен {t}°.", slant(h, m, lab))


@stereo("st-planes-angle", "4.8.4", 24)
def _(r):
    p, q = r.sample(list(PLANES), 2)
    ang = math.degrees(geo3.angle_planes(normal(p), normal(q)))
    if round(ang) not in (45, 90) or p in DIAG_PLANES and q in DIAG_PLANES and round(ang) != 90:
        return None
    return (f"Найдите угол между закрашенными плоскостями {v(p)} и {v(q)} куба.", say(f"{round(ang)}°", ["30°", "45°", "60°", "90°"], r),
            "Плоскости перпендикулярны." if round(ang) == 90 else "Линейный угол — угол между диагональю грани и ребром, он равен 45°.", cube([p, q]))


@stereo("st-planes-kind", "4.8.4", 30, "theory")
def _(r):
    want = r.choice(["параллельны", "перпендикулярны", "пересекаются под углом 45°"])
    p, q = r.sample(list(PLANES), 2)
    ang = round(math.degrees(geo3.angle_planes(normal(p), normal(q))))
    got = {0: "параллельны", 90: "перпендикулярны", 45: "пересекаются под углом 45°"}.get(ang)
    if got != want:
        return None
    return (f"Как расположены закрашенные плоскости {v(p)} и {v(q)} куба?", say(got, ["параллельны", "перпендикулярны", "пересекаются под углом 45°"], r),
            {0: "Это противоположные грани, общих точек у них нет.", 90: "Угол между плоскостями прямой.", 45: "Диагональная плоскость делит прямой угол между гранями пополам."}[ang], cube([p, q]))


@stereo("st-dihedral", "4.8.4", 40)
def _(r):
    k, t = r.randint(2, 14), r.choice([30, 45, 60])
    half, h = math.cos(math.radians(t)), math.sin(math.radians(t))
    if t == 45:
        lab, why = [("SO", k), ("OM", k)], "SO = OM"
    elif t == 60:
        lab, why = [("OM", k), ("SM", 2 * k)], f"cos M = OM : SM = {k} : {2 * k} = 0,5"
    else:
        lab, why = [("SO", k), ("SM", 2 * k)], f"sin M = SO : SM = {k} : {2 * k} = 0,5"
    d = pyramid4(half, h, ["SO", "OM", "SM"], lab).right("O", "S", "M")
    return ("SABCD — правильная пирамида, SO — высота, M — середина BC. Найдите угол между боковой гранью и основанием.", say(f"{t}°", ["30°", "45°", "60°", "90°"], r),
            f"SM ⊥ BC и OM ⊥ BC, нужен угол SMO. {why}, угол равен {t}°.", d)


@stereo("st-ttp", "4.8.5", 60)
def _(r):
    h, m, a = r.choice(TRIPLES)
    if max(h, m) / min(h, m) > 2.5:
        return None
    ask = r.choice(["AM", "AM", "AH", "HM"])
    val = {"AH": h, "HM": m, "AM": a}
    x, y = [k for k in ("AH", "HM", "AM") if k != ask]
    q = {"AM": "расстояние от точки A до прямой a", "AH": "расстояние от точки A до плоскости α", "HM": "расстояние от точки H до прямой a"}[ask]
    why = f"√({h}² + {m}²)" if ask == "AM" else f"√({a}² − {m if ask == 'AH' else h}²)"
    return (f"AH ⊥ α, прямая a лежит в плоскости α, HM ⊥ a. Найдите {q}.", opts(val[ask], [val[x] + val[y], abs(val[x] - val[y])], r),
            f"По теореме о трёх перпендикулярах AM ⊥ a. Из треугольника AHM {ask} = {why} = {val[ask]}.", slant(h, m, [(x, val[x]), (y, val[y])], line=True))


def over_corner(s, a, b, to, labels) -> Solid:
    """Прямоугольник ABCD и перпендикуляр AS к нему; labels — подписи SA, AB, BC"""
    x, y, z = fit(a, b, s)
    d = Solid({"A": (0, 0, 0), "B": (x, 0, 0), "C": (x, 1.5 * y, 0), "D": (0, 1.5 * y, 0), "S": (0, 0, z)}).body("SABCD")
    d.line("S", to, 3.2)
    for p, t in zip(("SA", "AB", "BC"), labels):
        if t is not None:
            d.len(p[0], p[1], t)
    return d


@stereo("st-ttp-rect", "4.8.5", 60)
def _(r):
    s, a, c = r.choice(TRIPLES)
    b = r.randint(3, 20)
    ask = r.choice(["B", "D"])
    d = over_corner(s, a if ask == "B" else b, b if ask == "B" else a, ask, (s, a if ask == "B" else b, b if ask == "B" else a))
    side = "BC" if ask == "B" else "CD"
    leg = "AB" if ask == "B" else "AD"
    return (f"ABCD — прямоугольник, SA ⊥ ABC. Найдите расстояние от точки S до прямой {side}.", opts(c, [s + a, b, s, a, abs(s - a)], r),
            f"{leg} ⊥ {side}, по теореме о трёх перпендикулярах S{ask} ⊥ {side}. S{ask} = √({s}² + {a}²) = {c}.", d)


# ------------------------------ 4.9.1 призмы ------------------------------

@stereo("st-count", "4.9.1", 24)
def _(r):
    m, pyr = r.randint(3, 6), r.random() < 0.5
    what = r.choice(["вершин", "рёбер", "граней"])
    low = ring(m, 1, 0, {3: -1.9, 4: -2.0, 5: -1.75, 6: -1.8}[m])
    pts = {f"_{i}": p for i, p in enumerate(low)}
    if pyr:
        pts["_s"] = (0, 0, 1.9)
        num = {"вершин": m + 1, "рёбер": 2 * m, "граней": m + 1}
    else:
        pts |= {f"_t{i}": (x, y, 1.6) for i, (x, y, _) in enumerate(low)}
        num = {"вершин": 2 * m, "рёбер": 3 * m, "граней": m + 2}
    ps = list(pts.values())
    same({"вершин": len(ps), "рёбер": len(geo3.hull_edges(ps)), "граней": len(geo3.hull_faces(ps))}[what], num[what])
    return (f"Сколько {what} у многогранника на рисунке?", opts(num[what], [*num.values(), num[what] + 1, num[what] - 1, num[what] + 2], r),
            f"Это {'пирамида' if pyr else 'призма'}, в основании { {3: 'треугольник', 4: 'четырёхугольник', 5: 'пятиугольник', 6: 'шестиугольник'}[m]}: вершин {num['вершин']}, рёбер {num['рёбер']}, граней {num['граней']}.", Solid(pts).body(pts))


@stereo("st-cube", "4.9.1", 40)
def _(r):
    a = r.randint(2, 10)
    t = r.choice(["V", "S", "aV", "aS", "SV"])
    V, S = a ** 3, 6 * a * a
    q, right, wrong, why = {
        "V": ("Найдите объём куба по рисунку.", V, [a * a, S, 3 * a], f"V = {a}³ = {V}."),
        "S": ("Найдите площадь поверхности куба по рисунку.", S, [V, 4 * a * a, a * a], f"S = 6 · {a}² = {S}."),
        "aV": (f"Объём куба равен {V}. Найдите его ребро x.", a, [a * a, a + 1, 2 * a], f"x³ = {V}, x = {a}."),
        "aS": (f"Площадь поверхности куба равна {S}. Найдите его ребро x.", a, [a * a, a + 1, 2 * a], f"6x² = {S}, x² = {a * a}, x = {a}."),
        "SV": (f"Площадь поверхности куба равна {S}. Найдите его объём.", V, [S, a * a, a ** 3 * 2], f"6x² = {S}, ребро x = {a}, V = {a}³ = {V}.")}[t]
    return q, opts(right, wrong, r), why, box().len("A", "B", a if t in "VS" else "x")


@stereo("volume", "4.9.1", 120)
def _(r):
    """Прежний шаблон с теми же вопросами и ключами; рисунок случайных чисел не тратит"""
    t = r.randint(0, 4)
    a, b, h = r.randint(2, 6), r.randint(2, 6), r.randint(2, 6)
    if t == 0:
        return f"Найдите объём прямоугольного параллелепипеда {a} × {b} × {h}.", options(a * b * h, [a + b + h, 2 * (a * b + b * h + a * h), a * b], r), "V = abc.", box_of(a, b, h, (a, b, h))
    if t == 1:
        return f"Ребро куба {a}. Найдите его объём.", options(a ** 3, [a * a, 6 * a * a, 3 * a], r), "V = a³.", box().len("A", "B", a)
    if t == 2:
        return f"Ребро куба {a}. Найдите площадь его поверхности.", options(6 * a * a, [a ** 3, 4 * a * a, a * a], r), "S = 6a².", box().len("A", "B", a)
    if t == 3:
        h = 3 * r.randint(1, 4)
        return (f"Объём пирамиды с площадью основания {a * b} и высотой {h}.", options(a * b * h // 3, [a * b * h, a * b * h // 2 if a * b * h % 2 == 0 else None, a * b + h], r), "V = ⅓ S h.",
                pyr3(more=lambda p: {"H": (0.85, 0.8, 0)}).seg("S", "H", dashed=True, width=1.8).len("S", "H", h))
    return (f"Радиус основания цилиндра {a}, высота {h}. Найдите объём, делённый на π.", options(a * a * h, [2 * a * h, a * h, a * a * h // 3 if a * a * h % 3 == 0 else None], r), "V = πR²h.",
            cylinder(a, h, a, h))


@stereo("st-box-find", "4.9.1", 60, easy=False)
def _(r):
    a, b, c = (r.randint(2, 9) for _ in range(3))
    V, S = a * b * c, 2 * (a * b + b * c + a * c)
    t = r.choice(["edge", "S", "edgeS"])
    if t == "S":
        return ("Найдите площадь поверхности прямоугольного параллелепипеда по рисунку.", opts(S, [V, S // 2, 4 * (a + b + c)], r), f"S = 2({a} · {b} + {b} · {c} + {a} · {c}) = {S}.",
                box_of(a, b, c, (a, b, c)))
    lab = [a, b, c]
    i = r.randrange(3)
    x = lab[i]
    u, w = lab[:i] + lab[i + 1:]
    lab[i] = "x"
    if t == "edge":
        return (f"Объём прямоугольного параллелепипеда равен {V}. Найдите ребро x.", opts(x, [u * w, V // (u + w), u + w], r), f"x = {V} : ({u} · {w}) = {x}.", box_of(a, b, c, lab))
    return (f"Площадь поверхности прямоугольного параллелепипеда равна {S}. Найдите ребро x.", opts(x, [u + w, x + 1, x + 2], r),
            f"2({u} · {w} + {u}x + {w}x) = {S}, {u + w}x = {S // 2 - u * w}, x = {x}.", box_of(a, b, c, lab))


@stereo("st-box-part", "4.9.1", 100, easy=False)
def _(r):
    k = r.choice([4, 4, 5, 6])
    vs = sorted(r.sample(BOX, k), key=lambda x: (len(x), x))
    ps = [CUBE[x] for x in vs]
    try:
        vol = geo3.volume(ps)
        faces = geo3.hull_faces(ps)
    except (ValueError, IndexError):
        return None
    part = F(round(vol * 6), 6)
    if not part or not math.isclose(vol, float(part)) or len({i for _, f in faces for i in f}) != k:
        return None
    big = max(len(f) for _, f in faces)
    if k == 5 and (part != F(1, 3) or big != 4) or k == 6 and part != F(1, 2):
        return None
    a, b, c = (r.randint(2, 9) for _ in range(3))
    right = part * a * b * c
    if right.denominator != 1:
        return None
    same(geo3.volume([(x * a, y * b, z * c) for x, y, z in ps]), right)
    d = box_of(a, b, c, (a, b, c))
    for i, j in sorted(geo3.hull_edges(ps)):
        d.line(vs[i], vs[j], 3)
    why = {4: "Это треугольная пирамида", 5: "Это четырёхугольная пирамида", 6: "Это треугольная призма"}[k]
    return (f"Дан прямоугольный параллелепипед. Найдите объём многогранника с вершинами {', '.join(map(v, vs))}.", opts(right, [F(a * b * c, x) for x in (1, 2, 3, 6)], r),
            f"{why}, её объём — $\\dfrac{{{part.numerator}}}{{{part.denominator}}}$ объёма параллелепипеда: {a} · {b} · {c} : {part.denominator // part.numerator} = {right}.", d)


@stereo("st-prism", "4.9.1", 60)
def _(r):
    a, b, c = r.choice(TRIPLES[:12])
    h = r.randint(3, 15)
    V, P = a * b * h // 2, a + b + c
    x, y, z = fit(a, b, h)
    d = prism3(x, 1.6 * y, z)
    t = r.choice(["V", "S", "h"])
    d.len("C", "A", a).len("C", "C1", "h" if t == "h" else h)
    d.len("C", "B", b)
    d.right("C", "A", "B")
    if t == "S":
        d.len("A", "B", c)
        return ("Основание прямой призмы — прямоугольный треугольник. Найдите площадь боковой поверхности.", opts(P * h, [V, (a + b) * h, P * h + a * b], r), f"S = P · h = ({a} + {b} + {c}) · {h} = {P * h}.", d)
    if t == "V":
        return ("Основание прямой призмы — прямоугольный треугольник. Найдите объём призмы.", opts(V, [2 * V, a * b * h, (a + b) * h], r), f"V = ½ · {a} · {b} · {h} = {V}.", d)
    return (f"Основание прямой призмы — прямоугольный треугольник. Объём призмы равен {V}. Найдите её высоту h.", opts(h, [2 * h, h + 1, h - 1], r),
            f"Площадь основания ½ · {a} · {b} = {a * b // 2}, h = {V} : {a * b // 2} = {h}.", d)


@stereo("st-prism-cut", "4.9.1", 40, easy=False)
def _(r):
    x, y, z = 1.9, 2.6, 1.6
    pts = {"M": (x / 2, 0, 0), "N": (0, y / 2, 0), "M1": (x / 2, 0, z), "N1": (0, y / 2, z)}
    d = prism3(x, y, z, pts)
    d.face(["M", "N", "N1", "M1"])
    for s in (("M", "N"), ("N", "N1"), ("M1", "N1"), ("M", "M1")):
        d.line(*s, 2.4)
    big, small = [d.q[k] for k in ("A", "B", "C", "A1", "B1", "C1")], [d.q[k] for k in ("M", "N", "C", "M1", "N1", "C1")]
    same(geo3.volume(big), 4 * geo3.volume(small))
    k = r.randint(2, 30)
    head = "Плоскость проходит через среднюю линию MN основания призмы параллельно боковому ребру. "
    t = r.choice(["v", "V", "s", "S"])
    if t == "v":
        return head + f"Объём призмы ABCA₁B₁C₁ равен {4 * k}. Найдите объём отсечённой призмы CMNC₁M₁N₁.", opts(k, [2 * k, 3 * k, 4 * k], r), f"Площадь основания меньше в 4 раза, высота та же: {4 * k} : 4 = {k}.", d
    if t == "V":
        return head + f"Объём отсечённой призмы CMNC₁M₁N₁ равен {k}. Найдите объём призмы ABCA₁B₁C₁.", opts(4 * k, [2 * k, 3 * k, 8 * k], r), f"Площадь основания больше в 4 раза, высота та же: {k} · 4 = {4 * k}.", d
    if t == "s":
        return head + f"Площадь боковой поверхности призмы ABCA₁B₁C₁ равна {2 * k}. Найдите площадь боковой поверхности призмы CMNC₁M₁N₁.", opts(k, [2 * k, 4 * k, 3 * k], r), f"Стороны основания меньше в 2 раза, высота та же: {2 * k} : 2 = {k}.", d
    return head + f"Площадь боковой поверхности призмы CMNC₁M₁N₁ равна {k}. Найдите площадь боковой поверхности призмы ABCA₁B₁C₁.", opts(2 * k, [k, 4 * k, 3 * k], r), f"Стороны основания больше в 2 раза, высота та же: {k} · 2 = {2 * k}.", d


@stereo("st-steps", "4.9.1", 90, easy=False)
def _(r):
    """Тело с прямыми двугранными углами: уголок, ступенька посередине, вырез"""
    W, H, D = r.randint(3, 8), r.randint(2, 7), r.randint(1, 5)
    kind = r.choice(["corner", "hill", "gap"])
    z = r.randint(1, H - 1)
    if kind == "corner":
        x = r.randint(1, W - 1)
        prof, blocks = [(0, 0), (W, 0), (W, z), (x, z), (x, H), (0, H)], [(0, 0, W, z), (0, 0, x, H)]
        lab = [(0, 1, W), (1, 2, z), (4, 5, x), (5, 0, H)]
        S = W * H - (W - x) * (H - z)
        extra = 0
    else:
        x = r.randint(1, W - 2)
        y = r.randint(x + 1, W - 1)
        if kind == "hill":
            prof, blocks = [(0, 0), (W, 0), (W, z), (y, z), (y, H), (x, H), (x, z), (0, z)], [(0, 0, W, z), (x, 0, y, H)]
            lab = [(0, 1, W), (1, 2, z), (4, 5, y - x), (3, 4, H - z)]
            S, extra = W * z + (y - x) * (H - z), 0
        else:
            prof, blocks = [(0, 0), (W, 0), (W, H), (y, H), (y, z), (x, z), (x, H), (0, H)], [(0, 0, W, z), (0, 0, x, H), (y, 0, W, H)]
            lab = [(0, 1, W), (7, 0, H), (4, 5, y - x), (5, 6, H - z)]
            S, extra = W * H - (y - x) * (H - z), 2 * (H - z)
    per = sum(abs(p[0] - q[0]) + abs(p[1] - q[1]) for p, q in zip(prof, prof[1:] + prof[:1]))
    assert per == 2 * (W + H) + extra and 2 * S == abs(sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(prof, prof[1:] + prof[:1])))
    V, A = S * D, 2 * S + per * D
    d = slab(prof, max(D * 1.4, 1.2), blocks)
    for i, j, t in lab:
        d.len(f"_f{i}", f"_f{j}", t)
    d.len("_f1", "_b1", D)
    if r.random() < 0.6:
        return ("Найдите объём многогранника на рисунке. Все двугранные углы прямые.", opts(V, [W * H * D, V + D, V - D, S], r),
                f"Площадь передней грани {S}, глубина {D}: V = {S} · {D} = {V}.", d)
    return ("Найдите площадь поверхности многогранника на рисунке. Все двугранные углы прямые.", opts(A, [V, A - 2 * S, A + 2 * D, A - 2 * D, 2 * (W * H + W * D + H * D)], r),
            f"Передняя и задняя грани: 2 · {S}. Остальные грани: периметр передней грани {per} умножить на глубину {D}. Всего {A}.", d)


HEX = "ABCDEF"


@stereo("st-hex-prism", "4.9.1", 40, easy=False)
def _(r):
    low = ring(6, 1, 0, math.radians(-105))
    pts = {**dict(zip(HEX, low)), **{k + "1": (x, y, 1.5) for k, (x, y, _) in zip(HEX, low)}}
    d = Solid(pts, size=(2.7, 2.2)).body(pts)
    i = r.randrange(3)
    t = r.choice(["long", "diag", "side"])
    if t == "side":
        a, h = r.randint(2, 9), r.randint(2, 12)
        d.len("A", "B", a).len("B", "B1", h)
        return "Найдите площадь боковой поверхности правильной шестиугольной призмы.", opts(6 * a * h, [a * h, 4 * a * h, 3 * a * h], r), f"Шесть граней {a} × {h}: S = 6 · {a} · {h} = {6 * a * h}.", d
    p, q = HEX[i], HEX[i + 3]
    if t == "long":
        a = r.randint(2, 20)
        d.line(p, q).len("A", "B", a)
        same(geo3.dist(pts[p], pts[q]), 2)
        return f"Призма правильная шестиугольная. Найдите расстояние между точками {p} и {q}.", opts(2 * a, [a, 3 * a, a + 1], r), f"Большая диагональ правильного шестиугольника вдвое больше стороны: 2 · {a} = {2 * a}.", d
    x, h, l = r.choice([x for x in TRIPLES if x[0] % 2 == 0])
    d.line(p, q, 1.8).line(p, q + "1").len("A", "B", x // 2).len("B", "B1", h)
    return (f"Призма правильная шестиугольная. Найдите расстояние между точками {p} и {v(q + '1')}.", opts(l, [x // 2 + h, x + h, h, x], r),
            f"{p}{q} = 2 · {x // 2} = {x}. {v(p, q + '1')} = √({x}² + {h}²) = {l}.", d)


# ------------------------------ 4.9.2 пирамиды ------------------------------

@stereo("st-pyramid", "4.9.2", 90, easy=False)
def _(r):
    m, h, s = r.choice([x for x in TRIPLES if x[1] / x[0] >= 0.7 and x[2] <= 20])
    a = 2 * m
    t = r.choice(["V", "side", "full", "apo", "h"])
    d = pyramid4(1, h / m, ["SO", "OM", "SM"], [("AB", a)] + ([("SO", h)] if t in ("V", "apo") else []) + ([("SM", s)] if t in ("side", "full", "h") else [])).right("O", "S", "M")
    V, L = a * a * h // 3, 2 * a * s
    head = "SABCD — правильная пирамида, SO — высота, SM — апофема. "
    q, right, wrong, why = {
        "V": ("Найдите объём пирамиды.", V, [a * a * h, V // 2, V * 2], f"V = ⅓ · {a}² · {h} = {V}."),
        "side": ("Найдите площадь боковой поверхности.", L, [2 * L, L // 2, L + a * a], f"Четыре треугольника: 4 · ½ · {a} · {s} = {L}."),
        "full": ("Найдите площадь полной поверхности.", L + a * a, [L, 2 * L, L + 2 * a * a], f"Боковая 4 · ½ · {a} · {s} = {L}, основание {a}² = {a * a}. Всего {L + a * a}."),
        "apo": ("Найдите апофему SM.", s, [a + h, h, abs(a - h), m], f"OM = {a} : 2 = {m}, SM = √({h}² + {m}²) = {s}."),
        "h": ("Найдите высоту SO.", h, [s - m, a, m, s], f"OM = {a} : 2 = {m}, SO = √({s}² − {m}²) = {h}.")}[t]
    if V * 3 != a * a * h:
        return None
    return head + q, opts(right, wrong, r), why, d


@stereo("st-pyramid-edge", "4.9.2", 50, easy=False)
def _(r):
    m, h, s = r.choice([x for x in TRIPLES if 0.7 <= x[1] / x[0] <= 2.5])
    t = r.choice(["SA", "SO", "AC"])
    lab = [("SO", h)] if t != "SO" else []
    if t != "SA":
        lab.append(("SB", s))
    d = pyramid4(1, h / m * math.sqrt(2), ["AC", "SO"] if t != "AC" else ["AC", "SO", "OB"], lab, ("O",))
    head = "SABCD — правильная пирамида, O — центр основания. "
    if t == "SA":
        return head + f"AC = {2 * m}. Найдите боковое ребро SA.", opts(s, [2 * m + h, m + h, h], r), f"AO = {2 * m} : 2 = {m}, SA = √({h}² + {m}²) = {s}.", d
    if t == "SO":
        return head + f"AC = {2 * m}. Найдите высоту SO.", opts(h, [s - m, m, 2 * h], r), f"AO = {2 * m} : 2 = {m}, SA = SB = {s}, SO = √({s}² − {m}²) = {h}.", d
    return head + "Найдите диагональ основания AC.", opts(2 * m, [m, s + h, 4 * m], r), f"OB = √({s}² − {h}²) = {m}, AC = BD = 2 · {m} = {2 * m}.", d


def pyr3(lines=(), more=None) -> Solid:
    p = {"A": (0, 0, 0), "B": (2.1, 0.2, 0), "C": (0.5, 2.2, 0), "S": (0.85, 0.8, 1.9)}
    d = Solid({**p, **(more(p) if more else {})}).body("SABC")
    return d


@stereo("st-pyramid3", "4.9.2", 45)
def _(r):
    S, h = r.randint(2, 20), r.randint(2, 15)
    if S * h % 3:
        return None
    V = S * h // 3
    d = pyr3(more=lambda p: {"H": (0.85, 0.8, 0)}).seg("S", "H", dashed=True, width=1.8)
    t = r.choice(["V", "h", "S"])
    if t != "h":
        d.len("S", "H", h)
    if t == "V":
        return f"SH — высота пирамиды, площадь основания ABC равна {S}. Найдите объём.", opts(V, [S * h, S * h // 2, S + h], r), f"V = ⅓ · {S} · {h} = {V}.", d
    if t == "h":
        return f"Площадь основания ABC равна {S}, объём пирамиды равен {V}. Найдите высоту SH.", opts(h, [F(V, S), 3 * h, h + 1], r), f"SH = 3V : S = {3 * V} : {S} = {h}.", d
    return f"SH — высота пирамиды, объём равен {V}. Найдите площадь основания ABC.", opts(S, [F(V, h), 3 * S, S + 1], r), f"S = 3V : SH = {3 * V} : {h} = {S}.", d


@stereo("st-pyramid-mid", "4.9.2", 40, easy=False)
def _(r):
    k, t = r.randint(2, 25), r.choice(["base", "base2", "top", "top2"])
    half = lambda a, b: tuple((x + y) / 2 for x, y in zip(a, b))   # noqa: E731
    if t.startswith("base"):
        d = pyr3(more=lambda p: {"M": half(p["A"], p["C"]), "N": half(p["B"], p["C"])})
        d.face("SMN")
        for s in ("MN", "SM", "SN"):
            d.line(s[0], s[1], 2.4)
        same(geo3.volume([d.q[c] for c in "SABC"]), 4 * geo3.volume([d.q[c] for c in "SMNC"]))
        head, n, why = "M и N — середины рёбер AC и BC. ", 4, "Высота общая, площадь основания CMN меньше площади ABC в 4 раза"
        small = "SMNC"
    else:
        d = pyr3(more=lambda p: {"K": half(p["S"], p["A"]), "L": half(p["S"], p["B"]), "M": half(p["S"], p["C"])})
        d.face("KLM")
        for s in ("KL", "LM", "KM"):
            d.line(s[0], s[1], 2.4)
        same(geo3.volume([d.q[c] for c in "SABC"]), 8 * geo3.volume([d.q[c] for c in "SKLM"]))
        head, n, why = "K, L, M — середины боковых рёбер. ", 8, "Пирамиды подобны с коэффициентом 2, объёмы отличаются в 2³ = 8 раз"
        small = "SKLM"
    if t.endswith("2"):
        return head + f"Объём пирамиды {small} равен {k}. Найдите объём пирамиды SABC.", opts(n * k, [2 * k, 4 * k, 8 * k, 6 * k], r), f"{why}: {k} · {n} = {n * k}.", d
    return head + f"Объём пирамиды SABC равен {n * k}. Найдите объём пирамиды {small}.", opts(k, [F(n * k, 2), 2 * k, F(n * k, 3) if n * k % 3 == 0 else None, 3 * k], r), f"{why}: {n * k} : {n} = {k}.", d


# ------------------------------ 4.9.3 цилиндр и конус ------------------------------

PI = " В ответе укажите число, делённое на π."


@stereo("st-cone", "4.9.3", 80, easy=False)
def _(r):
    R, h, l = r.choice([x for x in TRIPLES if 0.7 <= x[1] / x[0] <= 2.6 and x[2] < 27])
    t = r.choice(["l", "h", "R", "side", "side2", "full", "V"])
    if t == "V" and R * R * h % 3:
        return None
    show = {"l": "Rh", "h": "Rl", "R": "hl", "side": "Rl", "side2": "Rh", "full": "Rl", "V": "Rl"}[t]
    d = cone(R, h, R if "R" in show else None, h if "h" in show else None, l if "l" in show else None)
    V = R * R * h // 3
    q, right, wrong, why = {
        "l": ("Найдите образующую конуса.", l, [R + h, h, R], f"l = √({R}² + {h}²) = {l}."),
        "h": ("Найдите высоту конуса.", h, [l - R, l, R], f"h = √({l}² − {R}²) = {h}."),
        "R": ("Найдите радиус основания конуса.", R, [l - h, h, 2 * R], f"r = √({l}² − {h}²) = {R}."),
        "side": ("Найдите площадь боковой поверхности конуса." + PI, R * l, [2 * R * l, R * R, R * l * 2 + R], f"S = πrl = π · {R} · {l} = {R * l}π."),
        "side2": ("Найдите площадь боковой поверхности конуса." + PI, R * l, [R * h, 2 * R * l, R * R], f"l = √({R}² + {h}²) = {l}, S = πrl = {R * l}π."),
        "full": ("Найдите площадь полной поверхности конуса." + PI, R * (R + l), [R * l, 2 * R * l, R * (R + 2 * l)], f"S = πr(r + l) = π · {R} · {R + l} = {R * (R + l)}π."),
        "V": ("Найдите объём конуса." + PI, V, [3 * V, F(R * R * l, 3) if R * R * l % 3 == 0 else None, R * h], f"h = √({l}² − {R}²) = {h}, V = ⅓πr²h = {V}π.")}[t]
    return q, opts(right, wrong, r), why, d


@stereo("st-cylinder", "4.9.3", 70)
def _(r):
    R, h = r.randint(1, 9), r.randint(2, 14)
    if not 0.7 <= h / R <= 4:
        return None
    t = r.choice(["axial", "full", "h", "hs", "R"])
    d = cylinder(R, h, "r" if t == "R" else R, "h" if t in ("h", "hs") else h)
    if t == "axial":
        d.fill([d.raw[x] for x in ("_l", "_r", "_w", "_v")])
        d.seg("_l", "_r", dashed=True).seg("_v", "_w")
    q, right, wrong, why = {
        "axial": ("Найдите площадь закрашенного осевого сечения цилиндра.", 2 * R * h, [R * h, R * R * h, 4 * R * h], f"Это прямоугольник со сторонами {2 * R} и {h}: S = {2 * R * h}."),
        "full": ("Найдите площадь полной поверхности цилиндра." + PI, 2 * R * (R + h), [2 * R * h, R * (R + h), R * R * h], f"S = 2πr(r + h) = 2π · {R} · {R + h} = {2 * R * (R + h)}π."),
        "h": (f"Объём цилиндра равен {R * R * h}π. Найдите высоту h.", h, [R * h, h + 1, 2 * h], f"h = {R * R * h} : {R}² = {h}."),
        "hs": (f"Площадь боковой поверхности цилиндра равна {2 * R * h}π. Найдите высоту h.", h, [2 * h, h + 1, R * h], f"2 · {R} · h = {2 * R * h}, h = {h}."),
        "R": (f"Объём цилиндра равен {R * R * h}π. Найдите радиус основания r.", R, [R * R, 2 * R, R + 1], f"r² = {R * R * h} : {h} = {R * R}, r = {R}.")}[t]
    return q, opts(right, wrong, r), why, d


def cone_in_cylinder(h) -> Round:
    d = cylinder_on(Round(round_points(1, h)), 1).seg("_l", "_u").seg("_r", "_u")
    d.dots.append("_u")
    return d


@stereo("st-cylinder-cone", "4.9.3", 40)
def _(r):
    k = r.randint(2, 40)
    d = cone_in_cylinder(r.uniform(1.2, 2.2))
    head = "Цилиндр и конус имеют общее основание и общую высоту. "
    t = r.choice(["cone", "cyl", "rest"])
    if t == "cone":
        return head + f"Объём цилиндра равен {3 * k}. Найдите объём конуса.", opts(k, [3 * k, 2 * k, F(3 * k, 2)], r), f"Объём конуса втрое меньше: {3 * k} : 3 = {k}.", d
    if t == "cyl":
        return head + f"Объём конуса равен {k}. Найдите объём цилиндра.", opts(3 * k, [2 * k, F(k, 3) if k % 3 == 0 else 4 * k, k], r), f"Объём цилиндра втрое больше: {k} · 3 = {3 * k}.", d
    return head + f"Объём цилиндра равен {3 * k}. Найдите объём части цилиндра вне конуса.", opts(2 * k, [k, 3 * k, F(3 * k, 2)], r), f"Конус занимает треть: {k}. Остаётся {3 * k} − {k} = {2 * k}.", d


def half_cone(up=True) -> Round:
    """Конус и сечение, параллельное основанию, посередине высоты; up=False — сосуд вершиной вниз с жидкостью"""
    s, h = (1, 2.1) if up else (-1, 2.1)
    p = {"_o": (0, 0), "_l": (-1, 0), "_r": (1, 0), "_u": (0, s * h), "_m": (0, s * h / 2), "_ml": (-0.5, s * h / 2), "_mr": (0.5, s * h / 2), "_n": (0, -FLAT), "_t": (0, FLAT)}
    d = Round(p)
    if not up:
        rim = [(0.5 * math.cos(math.pi * i / 20), s * h / 2 + 0.5 * FLAT * math.sin(math.pi * i / 20)) for i in range(41)]
        d.fill(rim).fill([(-0.5, s * h / 2), (0.5, s * h / 2), (0, s * h)])
    d.ell("_o", 1, back="dashed" if up else "solid").ell("_m", 0.5)
    d.seg("_l", "_u").seg("_r", "_u").seg("_o", "_u", dashed=True, width=1.2)
    d.dots.append("_m")
    return d


@stereo("st-cone-cut", "4.9.3", 40, easy=False)
def _(r):
    k = r.randint(1, 30)
    d = half_cone().tick("_o", "_m", 2).tick("_m", "_u", 2)
    head = "Плоскость, параллельная основанию, проходит через середину высоты конуса. "
    t = r.choice(["small", "big", "rest"])
    if t == "small":
        return head + f"Объём большого конуса равен {8 * k}. Найдите объём меньшего конуса.", opts(k, [4 * k, 2 * k, 7 * k], r), f"Размеры меньше в 2 раза, объём — в 8 раз: {8 * k} : 8 = {k}.", d
    if t == "big":
        return head + f"Объём меньшего конуса равен {k}. Найдите объём большого конуса.", opts(8 * k, [4 * k, 2 * k, 6 * k], r), f"Размеры больше в 2 раза, объём — в 8 раз: {k} · 8 = {8 * k}.", d
    return head + f"Объём большого конуса равен {8 * k}. Найдите объём нижней части.", opts(7 * k, [4 * k, k, 6 * k], r), f"Меньший конус: {8 * k} : 8 = {k}. Нижняя часть: {8 * k} − {k} = {7 * k}.", d


@stereo("st-cone-glass", "4.9.3", 36, easy=False)
def _(r):
    k = r.randint(5, 90)
    d = half_cone(False).tick("_o", "_m", 2).tick("_m", "_u", 2)
    head = "В сосуде в форме конуса уровень жидкости достигает половины высоты. "
    if r.random() < 0.5:
        return head + f"Объём жидкости равен {k} мл. Сколько миллилитров нужно долить, чтобы наполнить сосуд доверху?", opts(7 * k, [k, 8 * k, 3 * k], r), f"Весь сосуд вмещает {k} · 2³ = {8 * k}. Долить нужно {8 * k} − {k} = {7 * k}.", d
    return head + f"Объём сосуда равен {8 * k} мл. Найдите объём жидкости в миллилитрах.", opts(k, [4 * k, 2 * k, 7 * k], r), f"Размеры меньше в 2 раза, объём — в 8 раз: {8 * k} : 8 = {k}.", d


def two_cylinders(R1, H1, R2, H2, level1=None, level2=None) -> Round:
    x2 = R1 + R2 + 0.7
    d = Round({**round_points(R1, H1), **round_points(R2, H2, x2, "2"), **({"_a": (0, level1), "_al": (-R1, level1)} if level1 else {}), **({"_b": (x2, level2), "_br": (x2 + R2, level2)} if level2 else {})}, size=(2.9, 1.9))
    for x, R, lv, c in ((0, R1, level1, "_a"), (x2, R2, level2, "_b")):
        if lv:
            low = [(x + R * math.cos(math.pi * (1 + i / 20)), R * FLAT * math.sin(math.pi * (1 + i / 20))) for i in range(21)]
            top = [(x + R * math.cos(math.pi * i / 20), lv + R * FLAT * math.sin(math.pi * i / 20)) for i in range(21)]
            d.fill(low + top)
            d.ell(c, R)
    cylinder_on(d, R1)
    return cylinder_on(d, R2, "2")


@stereo("st-pour", "4.9.3", 36, easy=False)
def _(r):
    k, h = r.choice([2, 3]), r.randint(1, 12)
    H = h * k * k
    d = two_cylinders(0.5, 1.9, 0.5 * (1.7 if k == 2 else 2.2), 1.9, 1.5, 0.36 if k == 2 else 0.2)
    d.len("_l", "_al", H)
    times = {2: "2 раза", 3: "3 раза"}[k]
    return (f"Жидкость перелили из первого цилиндрического сосуда во второй, диаметр которого в {times} больше. На какой высоте будет уровень во втором сосуде?", opts(h, [k * h, H, F(H, k + 1) if H % (k + 1) == 0 else h + 1], r),
            f"Площадь основания больше в {k}² = {k * k} раз, значит, уровень ниже в {k * k} раз: {H} : {k * k} = {h}.", d)


@stereo("st-detail", "4.9.3", 40, easy=False)
def _(r):
    h, up = r.randint(4, 20), r.randint(1, 6)
    S = r.randint(5, 100) * 10
    if h / up < 2:
        return None
    a = 1.1
    d = two_cylinders(0.7, 1.9, 0.7, 1.9, a, a * (1 + max(0.18, up / h)))
    d.len("_l", "_al", h).len("_r2", "_br", h + up)
    return (f"В цилиндрический сосуд с водой опустили деталь, и уровень поднялся, как на рисунке. Объём воды был {S * h} см³. Найдите объём детали в см³.", opts(S * up, [S * (h + up), S * h, S * (up + 1), S * h // 2], r),
            f"На 1 см высоты приходится {S * h} : {h} = {S} см³. Уровень поднялся на {up} см: {S} · {up} = {S * up}.", d)


@stereo("st-two-cylinders", "4.9.3", 50, easy=False)
def _(r):
    R1, h1, R2, h2 = r.randint(1, 6), r.randint(2, 12), r.randint(1, 6), r.randint(2, 12)
    q = F(R2 * R2 * h2, R1 * R1 * h1)
    if R1 == R2 or q.denominator != 1 or not 2 <= q <= 30 or h1 > 3 * h2 or h2 > 3 * h1:
        return None
    m = max(h1, h2)
    k = 0.75 / max(R1, R2)
    a, b = max(0.32, R1 * k), max(0.32, R2 * k)
    d = two_cylinders(a, max(0.6, 1.8 * h1 / m), b, max(0.6, 1.8 * h2 / m))
    d.seg("_o", "_r", dashed=True, width=1.4).seg("_o2", "_r2", dashed=True, width=1.4)
    d.dots += ["_o", "_o2"]
    d.len("_l", "_v", h1).len("_r2", "_w2", h2).len("_o", "_r", R1).len("_o2", "_r2", R2)
    return ("Во сколько раз объём второго цилиндра больше объёма первого?", opts(q, [F(R2 * h2, R1 * h1), F(R2, R1) ** 2, F(h2, h1), q + 1], r),
            f"{R2}² · {h2} : ({R1}² · {h1}) = {R2 * R2 * h2} : {R1 * R1 * h1} = {q}.", d)


# ------------------------------ 4.9.4 шар ------------------------------

@stereo("st-ball", "4.9.4", 40)
def _(r):
    R = r.randint(1, 12)
    t = r.choice(["S", "V", "R", "RV"])
    if t in ("V", "RV") and R % 3:
        return None
    S, V = 4 * R * R, 4 * R ** 3 // 3
    q, right, wrong, why = {
        "S": ("Найдите площадь поверхности шара." + PI, S, [R * R, 2 * R * R, 4 * R], f"S = 4πR² = 4π · {R}² = {S}π."),
        "V": ("Найдите объём шара." + PI, V, [S, 3 * V, R ** 3], f"V = 4/3 · πR³ = 4/3 · π · {R}³ = {V}π."),
        "R": (f"Площадь поверхности шара равна {S}π. Найдите его радиус R.", R, [2 * R, R * R, 4 * R], f"4R² = {S}, R² = {R * R}, R = {R}."),
        "RV": (f"Объём шара равен {V}π. Найдите его радиус R.", R, [3 * R, R * R, 2 * R], f"R³ = {V} · 3 : 4 = {R ** 3}, R = {R}.")}[t]
    return q, opts(right, wrong, r), why, ball(R if t in "SV" else "R")


def ball_cut(m, h, R, labels) -> Round:
    """Шар с центром O и сечение радиуса m на расстоянии h от центра"""
    y, x = h / R, m / R
    d = Round({"O": (0, 0), "K": (0, y), "A": (x, y)}, circles=[((0, 0), 1)]).ell("O", 1).ell("K", x, flat=0.25)
    d.seg("O", "K", dashed=True).seg("K", "A", dashed=True).seg("O", "A", dashed=True).right("K", "O", "A")
    for p, z in labels:
        d.len(p[0], p[1], z)
    return d


@stereo("st-ball-section", "4.9.4", 50, easy=False)
def _(r):
    m, h, R = r.choice([x for x in TRIPLES if 0.6 <= x[1] / x[0] <= 2])
    t = r.choice(["r", "h", "R"])
    d = ball_cut(m, h, R, [(p, z) for p, z, w in (("KA", m, "r"), ("OK", h, "h"), ("OA", R, "R")) if t != w])
    q = {"r": "Найдите радиус сечения KA.", "h": "Найдите расстояние OK от центра шара до сечения.", "R": "Найдите радиус шара OA."}[t]
    right = {"r": m, "h": h, "R": R}[t]
    why = f"√({m}² + {h}²)" if t == "R" else f"√({R}² − {h if t == 'r' else m}²)"
    return "Плоскость пересекает шар с центром O по кругу с центром K. " + q, opts(right, [m + h, R - m, R - h, 2 * right], r), f"Треугольник OKA прямоугольный: {why} = {right}.", d


@stereo("st-ball-cylinder", "4.9.4", 50, easy=False)
def _(r):
    d = Round({**round_points(1, 2), "_c": (0, 1)}, circles=[((0, 1), 1)])
    cylinder_on(d, 1).ell("_c", 1)
    d.dots.append("_c")
    k = r.randint(2, 40)
    t = r.choice(["V", "v", "S", "s", "r"])
    head = "Цилиндр описан около шара. "
    if t == "V":
        return head + f"Объём шара равен {2 * k}. Найдите объём цилиндра.", opts(3 * k, [2 * k, 4 * k, 6 * k], r), f"Высота цилиндра 2R: V = 2πR³, а у шара 4/3 · πR³. Объём цилиндра в 1,5 раза больше: {3 * k}.", d
    if t == "v":
        return head + f"Объём цилиндра равен {3 * k}. Найдите объём шара.", opts(2 * k, [k, 3 * k, F(9 * k, 2)], r), f"Объём шара в 1,5 раза меньше: {3 * k} : 1,5 = {2 * k}.", d
    if t == "S":
        return head + f"Площадь поверхности шара равна {2 * k}. Найдите площадь полной поверхности цилиндра.", opts(3 * k, [2 * k, 4 * k, 6 * k], r), f"У цилиндра 2πR(R + 2R) = 6πR², у шара 4πR². В 1,5 раза больше: {3 * k}.", d
    if t == "s":
        return head + f"Площадь полной поверхности цилиндра равна {3 * k}. Найдите площадь поверхности шара.", opts(2 * k, [k, 3 * k, F(9 * k, 2)], r), f"У шара 4πR², у цилиндра 6πR². В 1,5 раза меньше: {2 * k}.", d
    d.len("_r", "_w", "h")
    return head + f"Радиус шара равен {k}. Найдите высоту h цилиндра.", opts(2 * k, [k, 3 * k, 4 * k], r), f"Высота равна диаметру шара: 2 · {k} = {2 * k}.", d


@stereo("st-ball-cone", "4.9.4", 30, easy=False)
def _(r):
    k = r.randint(2, 30)
    d = Round({"_o": (0, 0), "_l": (-1, 0), "_r": (1, 0), "_u": (0, 1)}, circles=[((0, 0), 1)])
    cone_on(d, 1).seg("_o", "_u", dashed=True, width=1.2)
    d.dots.append("_o")
    head = "Конус вписан в шар, радиус основания конуса равен радиусу шара. "
    if r.random() < 0.5:
        return head + f"Объём шара равен {4 * k}. Найдите объём конуса.", opts(k, [2 * k, 3 * k, F(4 * k, 3) if k % 3 == 0 else None], r), f"Высота конуса тоже R: V = 1/3 · πR³, это в 4 раза меньше объёма шара: {k}.", d
    return head + f"Объём конуса равен {k}. Найдите объём шара.", opts(4 * k, [2 * k, 3 * k, 8 * k], r), f"Высота конуса тоже R: V = 1/3 · πR³, у шара 4/3 · πR³ — в 4 раза больше: {4 * k}.", d


# ------------------------------ 4.9.5 комбинации и подобие ------------------------------

def ball_in_cube() -> Solid:
    d = box(1, 1, 1, {"_c": (0.5, 0.5, 0.5)})
    c, rad = d.p["_c"], math.dist(d.p["A"], d.p["B"]) / 2
    d.rings.append((c, rad))
    d.items.append(("ellipse", c, rad, rad * FLAT, "dashed", "solid"))
    d.dots.append("_c")
    return d


@stereo("st-ball-cube", "4.9.5", 36)
def _(r):
    R = r.randint(1, 12)
    d = ball_in_cube()
    t = r.choice(["a", "V", "R", "S"])
    head = "Шар вписан в куб. "
    if t == "R":
        d.len("A", "B", 2 * R)
        return head + "Найдите радиус шара.", opts(R, [2 * R, R + 1, 4 * R], r), f"Диаметр шара равен ребру куба: {2 * R} : 2 = {R}.", d
    a = 2 * R
    d.len("A", "B", "a")
    q, right, wrong, why = {"a": ("ребро a куба", a, [R, 3 * R, 4 * R], ""), "V": ("объём куба", a ** 3, [R ** 3, 4 * R ** 3, 6 * a * a], f" V = {a}³ = {a ** 3}."),
                            "S": ("площадь поверхности куба", 6 * a * a, [6 * R * R, 4 * a * a, a * a], f" S = 6 · {a}² = {6 * a * a}.")}[t]
    return head + f"Радиус шара равен {R}. Найдите {q}.", opts(right, wrong, r), f"Ребро куба равно диаметру шара: 2 · {R} = {a}.{why}", d


@stereo("st-cylinder-box", "4.9.5", 40, easy=False)
def _(r):
    R, h = r.randint(1, 8), r.randint(2, 14)
    if not 0.7 <= h / R <= 4:
        return None
    H = min(2.2, max(0.8, h / R))
    p = box_points(2, 2, H)
    circ = lambda z: [f"_{'t' if z else 'b'}{i}" for i in range(24)]   # noqa: E731
    pts = {"_" + k: q for k, q in p.items()}
    for z in (0, H):
        pts |= dict(zip(circ(z), [(1 + x, 1 + y, z) for x, y, _ in ring(24)]))
    d = Solid({**pts, "_o": (1, 1, H), "_e": (2, 1, H)}).body(["_" + k for k in BOX])
    for z in (0, H):
        c = circ(z)
        for a, b in zip(c, c[1:] + c[:1]):
            d.seg(a, b, dashed=not z, width=1.4)
    xs = sorted(circ(H), key=lambda n: d.p[n][0])
    for n in (xs[0], xs[-1]):
        d.seg(n, n.replace("t", "b"), dashed=True, width=1.4)
    d.dots.append("_o")
    d.seg("_o", "_e", width=1.4).len("_o", "_e", R).len("_A", "_A1", h)
    V = 4 * R * R * h
    if r.random() < 0.6:
        return "Прямоугольный параллелепипед описан около цилиндра. Найдите объём параллелепипеда.", opts(V, [R * R * h, 2 * R * R * h, 2 * R * h], r), f"Основание — квадрат со стороной 2 · {R} = {2 * R}. V = {2 * R}² · {h} = {V}.", d
    return ("Прямоугольный параллелепипед описан около цилиндра. Найдите площадь боковой поверхности параллелепипеда.", opts(8 * R * h, [4 * R * h, 2 * R * h, V], r),
            f"Основание — квадрат со стороной {2 * R}, его периметр {8 * R}. S = {8 * R} · {h} = {8 * R * h}.", d)


def pair_of(kind, k) -> Round:
    """Два подобных тела рядом, второе в k раз больше (на чертеже — не больше чем в 2,2 раза); подписываемые отрезки _p–_q и _p2–_q2"""
    s = min(k, 2.2)
    a, b = 0.85 / s, 0.85
    x2 = a + b + 0.5
    if kind == "шара":
        d = Round({"_p": (0, 0), "_q": (a, 0), "_p2": (x2, 0), "_q2": (x2 + b, 0)}, circles=[((0, 0), a), ((x2, 0), b)], size=(2.9, 1.8))
        d.ell("_p", a).ell("_p2", b).seg("_p", "_q", dashed=True, width=1.4).seg("_p2", "_q2", dashed=True, width=1.4)
        d.dots += ["_p", "_p2"]
        return d
    if kind == "куба":
        e = {}
        for s_, x, w in (("", 0, 2 * a), ("2", 2 * a + 0.9, 2 * b)):
            e |= {f"_{n}{s_}": (x + X * w, Y * w, Z * w) for n, (X, Y, Z) in CUBE.items()}
        d = Solid(e, size=(2.9, 1.8))
        for s_ in ("", "2"):
            d.body([f"_{n}{s_}" for n in BOX])
            for z, n in (("_p", "A"), ("_q", "B")):
                d.p[z + s_] = d.p[f"_{n}{s_}"]
        return d
    d = Round({**round_points(a, 2 * a), **round_points(b, 2 * b, x2, "2")}, size=(2.9, 1.8))
    for s_, w in (("", a), ("2", b)):
        (cylinder_on if kind == "цилиндра" else cone_on)(d, w, s_)
        d.seg(f"_o{s_}", f"_r{s_}", dashed=True, width=1.4)
        d.dots.append(f"_o{s_}")
        d.p["_p" + s_], d.p["_q" + s_] = d.p[f"_o{s_}"], d.p[f"_r{s_}"]
    return d


@stereo("st-similar", "4.9.5", 90, easy=False)
def _(r):
    kind = r.choice(["шара", "куба", "цилиндра", "конуса"])
    k, u = r.choice([2, 2, 3, 3, 4, 5]), r.randint(1, 6)
    d = pair_of(kind, k).len("_p", "_q", u).len("_p2", "_q2", u * k)
    head = "На рисунке два " + ("подобных " if kind in ("цилиндра", "конуса") else "") + kind + ". "
    t = r.choice(["V", "S", "v", "s"])
    if t == "V":
        return head + "Во сколько раз объём второго тела больше объёма первого?", opts(k ** 3, [k, k * k, 3 * k], r), f"Размеры больше в {u * k} : {u} = {k} раза, объём — в {k}³ = {k ** 3}.".replace("5 раза", "5 раз"), d
    if t == "S":
        return head + "Во сколько раз площадь поверхности второго тела больше, чем первого?", opts(k * k, [k, k ** 3, 2 * k], r), f"Размеры больше в {u * k} : {u} = {k} раза, площадь — в {k}² = {k * k}.".replace("5 раза", "5 раз"), d
    m = r.randint(2, 12)
    p = 3 if t == "v" else 2
    what = "Объём" if p == 3 else "Площадь поверхности"
    return (head + f"{what} первого тела {'равен' if p == 3 else 'равна'} {m}. Найдите {'объём' if p == 3 else 'площадь поверхности'} второго.", opts(m * k ** p, [m * k, m * k ** (5 - p), m * k ** p // 2], r),
            f"Размеры больше в {k} раза, {'объём' if p == 3 else 'площадь'} — в {k}{'³' if p == 3 else '²'} = {k ** p}: {m} · {k ** p} = {m * k ** p}.".replace("5 раза", "5 раз"), d)


# ------------------------------ формулы на рисунке ------------------------------

T = lambda s: f"${s}$"   # noqa: E731
FORMULAS = [
    ("4.9.3", "объём цилиндра", "\\pi r^2 h", ["\\dfrac13\\pi r^2 h", "2\\pi r h", "\\pi r h"], lambda: cylinder(1, 1.7, "r", "h")),
    ("4.9.3", "площадь боковой поверхности цилиндра", "2\\pi r h", ["\\pi r^2 h", "\\pi r h", "2\\pi r^2"], lambda: cylinder(1, 1.5, "r", "h")),
    ("4.9.3", "объём конуса", "\\dfrac13\\pi r^2 h", ["\\pi r^2 h", "\\dfrac12\\pi r^2 h", "\\pi r l"], lambda: cone(1, 1.7, "r", "h", "l")),
    ("4.9.3", "площадь боковой поверхности конуса", "\\pi r l", ["2\\pi r l", "\\pi r h", "\\dfrac13\\pi r^2 h"], lambda: cone(1, 1.5, "r", "h", "l")),
    ("4.9.4", "объём шара", "\\dfrac43\\pi R^3", ["4\\pi R^2", "\\pi R^3", "\\dfrac23\\pi R^3"], lambda: ball("R")),
    ("4.9.4", "площадь поверхности шара", "4\\pi R^2", ["\\dfrac43\\pi R^3", "2\\pi R^2", "\\pi R^2"], lambda: ball("R")),
    ("4.9.1", "объём прямоугольного параллелепипеда", "abc", ["2(ab + bc + ac)", "a + b + c", "\\dfrac13 abc"], lambda: box_of(5, 3, 4, "abc")),
    ("4.9.1", "площадь поверхности прямоугольного параллелепипеда", "2(ab + bc + ac)", ["abc", "ab + bc + ac", "4(a + b + c)"], lambda: box_of(4, 3, 5, "abc")),
    ("4.9.2", "объём правильной четырёхугольной пирамиды", "\\dfrac13 a^2 h", ["a^2 h", "\\dfrac12 a^2 h", "\\dfrac13 a h"], lambda: pyramid4(1, 1.9, ["SO"], [("AB", "a"), ("SO", "h")], ("O",))),
    ("4.9.2", "площадь боковой поверхности правильной четырёхугольной пирамиды", "2am", ["4am", "am", "\\dfrac13 a^2 m"], lambda: pyramid4(1, 1.9, ["SM"], [("AB", "a"), ("SM", "m")], ("M",))),
]


def formulas(name, lesson):
    cards = [c for c in FORMULAS if c[0] == lesson]
    state = {"i": 0}

    @stereo(name, lesson, len(cards), "theory")
    def _(r):
        _, what, right, wrong, pic = cards[state["i"] % len(cards)]
        state["i"] += 1
        return f"По какой формуле найти {what} на рисунке?", [T(right), *r.sample([T(w) for w in wrong], 3)], f"Формула: {T(right)}.", pic()


for _name, _lesson in (("st-formula-prism", "4.9.1"), ("st-formula-pyramid", "4.9.2"), ("st-formula-round", "4.9.3"), ("st-formula-ball", "4.9.4")):
    formulas(_name, _lesson)
