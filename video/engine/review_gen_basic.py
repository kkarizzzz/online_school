"""Лёгкие шаблоны быстрого повторения: устный счёт, База (1–6 класс) и Фундамент (7–9 класс)"""
from fractions import Fraction as F
from math import gcd

from review_gen import flashcards, frac_tex, gen, num, options, tex

ARITH = dict(topic="Устный счёт", level=0)


def lcm(a, b):
    return a * b // gcd(a, b)


# ------------------------------ устный счёт ------------------------------

@gen("mul-table", count=200, **ARITH)
def _(r):
    a, b = r.randint(2, 9), r.randint(2, 10)
    p = a * b
    return f"Вычислите {a} · {b}.", options(p, [p + a, p - a, p + b, p - b, a * (b + 1), p + 10], r), f"{a} · {b} = {p}."


@gen("add-2digit", count=200, **ARITH)
def _(r):
    a = r.randint(11, 79)
    b = r.choice([r.randint(2, 9), 10 * r.randint(1, 5)])
    s = a + b
    return f"Вычислите {a} + {b}.", options(s, [s + 10, s - 10, s + 1, s - 1, s + 2], r), f"{a} + {b} = {s}."


@gen("sub-2digit", count=200, **ARITH)
def _(r):
    a = r.randint(21, 99)
    b = r.choice([r.randint(2, 9), 10 * r.randint(1, a // 10 - 1 or 1)])
    d = a - b
    return f"Вычислите {a} − {b}.", options(d, [d + 10, d - 10, d + 2, d - 2, a + b], r), f"{a} − {b} = {d}."


@gen("div-exact", count=180, **ARITH)
def _(r):
    b, q = r.randint(2, 9), r.randint(2, 10)
    a = b * q
    return f"Вычислите {a} : {b}.", options(q, [q + 1, q - 1, q + 2, b, q * 2], r), f"{b} · {q} = {a}, поэтому {a} : {b} = {q}."


@gen("order-ops", count=150, **ARITH, easy=False)
def _(r):
    a, b, c = r.randint(2, 20), r.randint(2, 9), r.randint(2, 9)
    right = a + b * c
    return (f"Вычислите {a} + {b} · {c}.", options(right, [(a + b) * c, right + c, right - b], r),
            f"Сначала умножение: {b} · {c} = {b * c}, затем {a} + {b * c} = {right}.")


@gen("square-small", count=11, **ARITH)
def _(r):
    a = r.randint(2, 12)
    return f"Вычислите {a}².", options(a * a, [2 * a, a * a + a, a * a - a, (a + 1) ** 2], r), f"{a} · {a} = {a * a}."


# ------------------------------ 1.1 обыкновенные дроби ------------------------------

@gen("frac-reduce", "1.1.4", count=150)
def _(r):
    p, q = r.randint(1, 9), r.randint(2, 12)
    if gcd(p, q) != 1 or p >= q:
        p, q = 1, q
    k = r.randint(2, 9)
    right = F(p, q)
    return (f"Сократите дробь {tex(frac_tex(p * k, q * k))}.", options(right, [F(p + 1, q) if p + 1 < q else None, F(p, q + 1), F(q, p) if p else None, F(p * k, q)], r),
            f"Числитель и знаменатель делятся на {k}.")


@gen("frac-add-same", "1.1.6", count=150)
def _(r):
    q = r.randint(3, 15)
    a, b = r.randint(1, q - 1), r.randint(1, q - 1)
    right = F(a + b, q)
    return (f"Вычислите {tex(frac_tex(a, q) + ' + ' + frac_tex(b, q))}.",
            options(right, [F(a + b, 2 * q), F(a * b, q), F(a + b + 1, q)], r),
            "Знаменатели одинаковые — складываем числители.")


@gen("frac-sub-same", "1.1.6", count=120)
def _(r):
    q = r.randint(4, 15)
    a = r.randint(2, q)
    b = r.randint(1, a - 1)
    right = F(a - b, q)
    return (f"Вычислите {tex(frac_tex(a, q) + ' - ' + frac_tex(b, q))}.",
            options(right, [F(a + b, q), F(a - b, 2 * q) if a != b else None, F(a - b + 1, q)], r),
            "Знаменатели одинаковые — вычитаем числители.")


@gen("frac-compare", "1.1.5", count=120)
def _(r):
    q = r.randint(3, 20)
    a, b = r.sample(range(1, q), 2)
    big = max(a, b)
    return (f"Какая дробь больше: {tex(frac_tex(a, q))} или {tex(frac_tex(b, q))}?",
            [num(F(big, q)) if F(big, q).denominator == q else tex(frac_tex(big, q)), tex(frac_tex(min(a, b), q)), "Они равны"],
            "При равных знаменателях больше та дробь, у которой больше числитель.")


@gen("frac-of-number", "1.1.7", count=150)
def _(r):
    q = r.randint(2, 5)
    p = r.choice([1, 1, r.randint(1, q - 1)])
    n = q * r.randint(2, 10)
    right = n // q * p
    return (f"Найдите {tex(frac_tex(p, q))} от {n}.", options(right, [n // q, n * p, right + p, n - right], r),
            f"{n} : {q} = {n // q}, затем · {p} = {right}.")


@gen("frac-mul", "1.1.7", count=120, easy=False)
def _(r):
    a, b, c, d = r.randint(1, 7), r.randint(2, 9), r.randint(1, 7), r.randint(2, 9)
    right = F(a * c, b * d)
    return (f"Вычислите {tex(frac_tex(a, b) + ' \\cdot ' + frac_tex(c, d))}.",
            options(right, [F(a + c, b + d), F(a * d, b * c), F(a * c, b + d)], r),
            "Числитель на числитель, знаменатель на знаменатель.")


@gen("mixed-to-improper", "1.1.3", count=120, easy=False)
def _(r):
    w, q = r.randint(1, 9), r.randint(2, 9)
    p = r.randint(1, q - 1)
    right = F(w * q + p, q)
    return (f"Запишите неправильной дробью: {tex(f'{w}' + frac_tex(p, q))}.",
            [tex(frac_tex(w * q + p, q)), tex(frac_tex(w + p, q)), tex(frac_tex(w * p + q, q)), tex(frac_tex(w * q, p))],
            f"{w} · {q} + {p} = {w * q + p}.")


# ------------------------------ 1.2 десятичные дроби ------------------------------

TABLE = [(1, 2, "0,5"), (1, 4, "0,25"), (3, 4, "0,75"), (1, 5, "0,2"), (2, 5, "0,4"), (3, 5, "0,6"), (4, 5, "0,8"),
         (1, 8, "0,125"), (3, 8, "0,375"), (5, 8, "0,625"), (7, 8, "0,875"), (1, 10, "0,1"), (1, 20, "0,05"),
         (1, 25, "0,04"), (1, 50, "0,02")]
flashcards("dec-table", "1.2.2", [
    (f"Переведите в десятичную дробь: {tex(frac_tex(p, q))}.", d, [x for _, _, x in TABLE if x != d][:6], f"{p} : {q} = {d}.")
    for p, q, d in TABLE
] + [
    (f"Переведите в обыкновенную дробь: {d}.", tex(frac_tex(p, q)), [tex(frac_tex(a, b)) for a, b, x in TABLE if x != d][:6],
     f"{d} = {tex(frac_tex(p, q))}.")
    for p, q, d in TABLE
], kind="calc")


@gen("dec-add", "1.2.3", count=81)
def _(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    right = (a + b) / 10
    return (f"Вычислите {num(a / 10)} + {num(b / 10)}.", options(right, [(a + b) / 100, right + 1, right - 0.1, (a + b) / 1.0], r),
            "Запятая под запятой.")


@gen("dec-mul10", "1.2.4", count=150)
def _(r):
    a = r.randint(11, 99) / 10
    k = r.choice([10, 100])
    right = round(a * k, 6)
    return (f"Вычислите {num(a)} · {k}.", options(right, [round(a * k / 10, 6), round(a * k * 10, 6), round(a / k, 6)], r),
            f"Умножить на {k} — сдвинуть запятую вправо на {len(str(k)) - 1}.")


@gen("dec-mul-small", "1.2.4", count=150, easy=False)
def _(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    right = a * b / 100
    return (f"Вычислите {num(a / 10)} · {num(b / 10)}.", options(right, [a * b / 10, a * b / 1000, (a + b) / 10], r),
            f"{a} · {b} = {a * b}, знаков после запятой два.")


# ------------------------------ 1.3 отрицательные числа ------------------------------

@gen("neg-add", "1.3.3", count=200)
def _(r):
    a, b = r.randint(-10, 10), r.randint(-10, 10)
    if a >= 0 and b >= 0:
        a = -a - 1
    s = a + b
    return f"Вычислите {num(a)} + {'(' + num(b) + ')' if b < 0 else b}.", options(s, [-s, a - b, s + 2, s - 2], r, allow_negative=True), f"Ответ: {num(s)}."


@gen("neg-mul", "1.3.4", count=120)
def _(r):
    a, b = r.randint(-9, -2), r.choice([r.randint(-9, -2), r.randint(2, 9)])
    p = a * b
    return f"Вычислите ({num(a)}) · ({num(b)}).", options(p, [-p, a + b, p + a], r, allow_negative=True), "Одинаковые знаки — плюс, разные — минус."


@gen("abs-value", "1.3.6", count=30)
def _(r):
    a = r.randint(-30, -1)
    return f"Чему равен |{num(a)}|?", options(-a, [a, 0, -a + 1], r, allow_negative=True), "Модуль — расстояние до нуля, он неотрицателен."


@gen("neg-square", "1.3.5", count=8)
def _(r):
    a = r.randint(2, 9)
    return (f"Вычислите −{a}².", options(-a * a, [a * a, -2 * a, 2 * a], r, allow_negative=True),
            f"Сначала степень: {a}² = {a * a}, затем минус.")


# ------------------------------ 1.4 делимость ------------------------------

@gen("gcd-small", "1.4.6", count=150, easy=False)
def _(r):
    g = r.randint(2, 12)
    a, b = r.sample(range(2, 10), 2)
    if gcd(a, b) != 1:
        a, b = 2, 3
    right = g
    return f"Найдите НОД({g * a}, {g * b}).", options(right, [g * a, g * b, g * a * b, 1, g // 2 if g > 3 else None], r), f"{g * a} = {g} · {a}, {g * b} = {g} · {b}."


@gen("lcm-small", "1.4.7", count=150, easy=False)
def _(r):
    a, b = r.sample(range(2, 16), 2)
    right = lcm(a, b)
    return f"Найдите НОК({a}, {b}).", options(right, [a * b if a * b != right else a * b * 2, gcd(a, b), a + b, max(a, b)], r), f"Наименьшее число, которое делится и на {a}, и на {b}."


@gen("div-by-3", "1.4.2", count=150, by_options=True)
def _(r):
    k = r.choice([3, 9, 5, 2, 4])
    right = k * r.randint(30, 333)
    wrong = []
    while len(wrong) < 3:
        x = r.randint(100, 999)
        if x % k and x not in wrong:
            wrong.append(x)
    return f"Какое число делится на {k}?", [str(right), *map(str, wrong)], f"Признак делимости на {k}."


PRIMES = [p for p in range(2, 100) if all(p % d for d in range(2, int(p ** 0.5) + 1))]


@gen("prime-pick", "1.4.3", count=120, by_options=True)
def _(r):
    p = r.choice(PRIMES[3:])
    comps = r.sample([n for n in range(10, 100) if n not in PRIMES and n % 2], 3)
    return "Какое число простое?", [str(p), *map(str, comps)], f"У {p} нет делителей, кроме 1 и самого числа."


@gen("remainder", "1.4.8", count=150, easy=False)
def _(r):
    b = r.randint(3, 9)
    a = r.randint(20, 99)
    rem = a % b
    return f"Найдите остаток от деления {a} на {b}.", options(rem, [a // b, b - rem if b - rem != rem else None, (rem + 1) % b], r), f"{a} = {b} · {a // b} + {rem}."


# ------------------------------ 1.5 проценты и пропорции ------------------------------

@gen("percent-of", "1.5.3", count=70)
def _(r):
    p = r.choice([10, 50, 25, 100, 20, 1])
    n = r.choice([20, 40, 60, 80, 100, 200, 300, 400, 500, 600, 800, 1000])
    right = n * p // 100 if n * p % 100 == 0 else n * p / 100
    return (f"Найдите {p}% от {n}.", options(right, [n / p if n % p == 0 else None, right * 10, right / 10 if right >= 10 else None, n - right], r),
            f"{p}% — это {p}/100: {n} · {p}/100 = {num(right)}.")


@gen("percent-fraction", "1.5.3", count=12, kind="theory")
def _(r):
    pairs = [(50, 1, 2), (25, 1, 4), (75, 3, 4), (20, 1, 5), (10, 1, 10), (40, 2, 5), (60, 3, 5), (80, 4, 5),
             (5, 1, 20), (4, 1, 25), (2, 1, 50), (1, 1, 100)]
    p, a, b = r.choice(pairs)
    others = [tex(frac_tex(x, y)) for _, x, y in pairs if (x, y) != (a, b)]
    return f"Какой дроби равны {p}%?", [tex(frac_tex(a, b)), *r.sample(others, 3)], f"{p}% = {p}/100 = {a}/{b}."


@gen("proportion", "1.5.2", count=150, easy=False)
def _(r):
    a, b, k = r.randint(2, 9), r.randint(2, 9), r.randint(2, 6)
    c = a * k
    right = b * k
    return (f"Найдите x: {tex(frac_tex(a, b) + ' = ' + frac_tex(c, 'x'))}.", options(right, [c * a // b if c * a % b == 0 else None, a * b, right + k], r),
            f"Числитель увеличился в {k} раз — знаменатель тоже: x = {b} · {k}.")


@gen("increase-percent", "1.5.4", count=150, easy=False)
def _(r):
    p = r.choice([10, 20, 25, 50])
    n = r.choice([100, 200, 400, 600, 800, 1000, 1200])
    right = n * (100 + p) // 100
    return (f"Цену {n} р. повысили на {p}%. Какой она стала?", options(right, [n + p, n * p // 100, n * (100 - p) // 100], r),
            f"Умножаем на {num((100 + p) / 100)}.")


# ------------------------------ 2.1–2.2 выражения и уравнения ------------------------------

@gen("expr-value", "2.1.1", count=150)
def _(r):
    a, b, x = r.randint(2, 5), r.randint(0, 9), r.randint(-2, 5)
    right = a * x + b
    sign = f"+ {b}" if b >= 0 else f"− {-b}"
    return (f"Найдите значение {a}x {sign} при x = {num(x)}.", options(right, [a * (x + b), a + x + b, right + a, -right], r, allow_negative=True),
            f"{a} · ({num(x)}) {sign} = {num(right)}.")


@gen("like-terms", "2.1.4", count=150)
def _(r):
    a, b = r.randint(2, 9), r.choice([r.randint(1, 9), r.randint(1, 9), -r.randint(1, 5)])
    if b == 0:
        b = 3
    v = r.choice("abcxyk")
    right = a + b
    return (f"Приведите подобные: {a}{v} {'+' if b > 0 else '−'} {abs(b)}{v}. Чему равен коэффициент?",
            options(right, [a * b, a - b, right + 1], r, allow_negative=True), f"{a} {'+' if b > 0 else '−'} {abs(b)} = {right}.")


@gen("eq-add", "2.2.2", count=150)
def _(r):
    a, x = r.randint(2, 20), r.randint(1, 20)
    b = x + a
    return f"Решите уравнение x + {a} = {b}.", options(x, [b + a, x + 1, -x], r, allow_negative=True), f"x = {b} − {a} = {num(x)}."


@gen("eq-mul", "2.2.3", count=90)
def _(r):
    a, x = r.randint(2, 9), r.randint(1, 10)
    if x == 0:
        x = 4
    return f"Решите уравнение {a}x = {a * x}.", options(x, [a * x - a, a * a * x, x + a], r, allow_negative=True), f"x = {a * x} : {a} = {num(x)}."


@gen("eq-two-step", "2.2.2", count=200, easy=False)
def _(r):
    a, x, b = r.randint(2, 9), r.randint(-6, 10), r.randint(1, 20)
    c = a * x + b
    return f"Решите уравнение {a}x + {b} = {c}.", options(x, [(c + b) // a if (c + b) % a == 0 else None, c - b, x + 1], r, allow_negative=True), f"{a}x = {c - b}, x = {num(x)}."


# ------------------------------ 5.1–5.2 движение и части ------------------------------

@gen("path-svt", "5.1.1", count=100)
def _(r):
    v, t = r.choice([4, 5, 10, 20, 30, 40, 50, 60]), r.randint(2, 5)
    s = v * t
    kind = r.randint(0, 2)
    if kind == 0:
        return f"Скорость {v} км/ч, время {t} ч. Найдите путь (км).", options(s, [v + t, s + v, s - v], r), "S = v · t."
    if kind == 1:
        return f"Путь {s} км пройден за {t} ч. Найдите скорость (км/ч).", options(v, [s - t, s * t, v + t], r), "v = S / t."
    return f"Путь {s} км со скоростью {v} км/ч. Сколько часов в пути?", options(t, [s // 10, t + 1, v // 10 if v >= 20 else None], r), "t = S / v."


flashcards("kmh-ms", "5.1.2", [
    (f"{k} км/ч — это сколько м/с?", str(m), [str(m + 1), str(k // 10), str(round(k * 3.6))], f"{k} : 3,6 = {m}.")
    for k, m in [(18, 5), (36, 10), (54, 15), (72, 20), (90, 25), (108, 30), (126, 35), (144, 40)]
] + [
    (f"{m} минут — это какая часть часа?", tex(frac_tex(a, b)), [tex(frac_tex(m, 100)), tex(frac_tex(1, m // 5)), num(m / 10)], f"{m}/60 = {a}/{b}.")
    for m, a, b in [(15, 1, 4), (20, 1, 3), (30, 1, 2), (40, 2, 3), (45, 3, 4), (12, 1, 5), (6, 1, 10), (10, 1, 6)]
], kind="calc")


@gen("parts-split", "5.2.2", count=150, easy=False)
def _(r):
    a, b, k = r.randint(1, 5), r.randint(2, 7), r.randint(2, 15)
    if a == b:
        b += 1
    total = (a + b) * k
    return (f"{total} разделили в отношении {a} : {b}. Найдите меньшую часть.", options(min(a, b) * k, [total // b if total % b == 0 else None, max(a, b) * k, k], r),
            f"Всего {a + b} частей по {k}.")


# ------------------------------ 1.6–1.8 степени и корни ------------------------------

@gen("power-small", "1.6.1", count=17)
def _(r):
    a, n = r.choice([(2, r.randint(2, 6)), (3, r.randint(2, 3)), (5, 2), (5, 3), (10, r.randint(2, 4)), (4, 2), (4, 3), (6, 2), (7, 2), (1, 7), (0, 5)])
    right = a ** n
    return tex(f"{a}^{{{n}}}") + " = ?", options(right, [a * n, a ** (n - 1), a ** (n + 1)], r), f"{a} умножить само на себя {n} раз."


@gen("power-rules", "1.6.2", count=120)
def _(r):
    m, n = r.randint(2, 6), r.randint(2, 6)
    op = r.randint(0, 2)
    v = r.choice("abxy")
    if op == 0:
        return tex(f"{v}^{{{m}}} \\cdot {v}^{{{n}}} = {v}^{{?}}"), options(m + n, [m * n, abs(m - n)], r), "При умножении показатели складываются."
    if op == 1:
        return tex(f"({v}^{{{m}}})^{{{n}}} = {v}^{{?}}"), options(m * n, [m + n, m ** n if m ** n < 200 else None], r), "Степень в степень — показатели перемножаются."
    big, small = max(m, n) + 2, min(m, n)
    return tex(f"{v}^{{{big}}} : {v}^{{{small}}} = {v}^{{?}}"), options(big - small, [big + small, big // small if big % small == 0 else None], r), "При делении показатели вычитаются."


@gen("power-negative", "1.6.4", count=40)
def _(r):
    a, n = r.choice([(2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (5, 1), (5, 2), (10, 1), (10, 2), (10, 3), (4, 1), (4, 2)])
    right = F(1, a ** n)
    return tex(f"{a}^{{-{n}}}") + " = ?", options(right, [-a ** n, F(-1, a ** n), F(1, a * n)], r, allow_negative=True), tex(f"a^{{-n}} = \\dfrac{{1}}{{a^n}}") + "."


flashcards("power-zero", "1.6.4", [
    (tex(f"{a}^0") + " = ?", "1", ["0", a if a not in ("1", "0") else "2", "не определено"], "Любое ненулевое число в нулевой степени равно 1.")
    for a in ["7", "100", "(-3)", "\\pi", "0{,}5", "2026", "x^2+1", "(-1)"]
], kind="calc")


@gen("sqrt-perfect", "1.7.1", count=29)
def _(r):
    a = r.randint(2, 30)
    return tex(f"\\sqrt{{{a * a}}}") + " = ?", options(a, [a * a // 2, a + 1, a - 1, -a], r), f"{a}² = {a * a}."


@gen("sqrt-mul", "1.7.3", count=80, easy=False)
def _(r):
    a = r.choice([2, 3, 5, 6, 7, 8, 10, 11, 12])
    k = r.choice([2, 8, 18, 32, 50]) if a == 2 else a * r.choice([1, 4, 9])
    right = (a * k) ** 0.5
    if right != int(right):
        return tex("\\sqrt{2}\\cdot\\sqrt{8}") + " = ?", ["4", "16", "10", "√10"], "√16 = 4."
    right = int(right)
    return tex(f"\\sqrt{{{a}}}\\cdot\\sqrt{{{k}}}") + " = ?", options(right, [a * k, a + k, right + 1], r), f"√({a} · {k}) = √{a * k} = {right}."


@gen("sqrt-between", "1.8.3", count=120, easy=False)
def _(r):
    n = r.randint(2, 15)
    a = r.randint(n * n + 1, (n + 1) ** 2 - 1)
    return (f"Между какими целыми числами лежит {tex(f'\\sqrt{{{a}}}')}?",
            [f"{n} и {n + 1}", f"{n - 1} и {n}", f"{n + 1} и {n + 2}", f"{a // 2} и {a // 2 + 1}"],
            f"{n}² = {n * n} < {a} < {(n + 1) ** 2} = {n + 1}².")


@gen("standard-form", "1.6.5", count=100, easy=False)
def _(r):
    m, k = r.randint(11, 99), r.randint(3, 7)
    n = m * 10 ** (k - 1)
    mant = num(m / 10)
    return (f"Запишите {n:,}".replace(",", " ") + " в стандартном виде.",
            [tex(f"{mant.replace(',', '{,}')} \\cdot 10^{{{k}}}"), tex(f"{m} \\cdot 10^{{{k - 1}}}"), tex(f"{mant.replace(',', '{,}')} \\cdot 10^{{{k - 1}}}"),
             tex(f"{mant.replace(',', '{,}')} \\cdot 10^{{{k + 1}}}")],
            "Мантисса от 1 до 10, порядок — сдвиг запятой.")


# ------------------------------ 2.3–2.5 алгебра ------------------------------

@gen("fsu-numbers", "2.3.3", count=150, easy=False)
def _(r):
    a = r.choice([20, 30, 40, 50, 60, 70, 80, 90, 100])
    b = r.randint(1, 5)
    right = a * a - b * b
    return (f"Вычислите {a + b} · {a - b} с помощью разности квадратов.", options(right, [a * a + b * b, a * a, right - 2 * a * b], r),
            f"({a} + {b})({a} − {b}) = {a}² − {b}² = {right}.")


@gen("fsu-square-num", "2.3.2", count=120, easy=False)
def _(r):
    a, b = r.choice([20, 30, 40, 50, 60, 70, 80, 90, 100]), r.choice([1, 2, -1, -2])
    n = a + b
    right = n * n
    return (f"Вычислите {n}² по формуле квадрата суммы или разности.", options(right, [a * a + b * b, a * a + 2 * a * b, right + 10], r),
            f"({a} {'+' if b > 0 else '−'} {abs(b)})² = {a * a} {'+' if b > 0 else '−'} {2 * a * abs(b)} + {b * b} = {right}.")


flashcards("fsu-formulas", "2.3.2", [
    (tex("(a+b)^2 = ?"), tex("a^2+2ab+b^2"), [tex("a^2+b^2"), tex("a^2+ab+b^2"), tex("2a+2b")], "Квадрат суммы."),
    (tex("(a-b)^2 = ?"), tex("a^2-2ab+b^2"), [tex("a^2-b^2"), tex("a^2+2ab-b^2"), tex("a^2+b^2")], "Квадрат разности."),
    (tex("a^2-b^2 = ?"), tex("(a-b)(a+b)"), [tex("(a-b)^2"), tex("(a+b)^2"), tex("a(a-b)")], "Разность квадратов."),
    (tex("a^3-b^3 = ?"), tex("(a-b)(a^2+ab+b^2)"), [tex("(a-b)^3"), tex("(a-b)(a^2-ab+b^2)"), tex("(a+b)(a^2+ab+b^2)")], "Разность кубов."),
    (tex("a^3+b^3 = ?"), tex("(a+b)(a^2-ab+b^2)"), [tex("(a+b)^3"), tex("(a+b)(a^2+ab+b^2)"), tex("(a-b)(a^2-ab+b^2)")], "Сумма кубов."),
    (tex("(a+b)^3 = ?"), tex("a^3+3a^2b+3ab^2+b^3"), [tex("a^3+b^3"), tex("a^3+3ab+b^3"), tex("a^3+2a^2b+2ab^2+b^3")], "Куб суммы."),
    ("Формула дискриминанта квадратного уравнения:", tex("D=b^2-4ac"), [tex("D=b^2+4ac"), tex("D=4ac-b^2"), tex("D=b-4ac")], "D = b² − 4ac."),
    ("Формула корней квадратного уравнения:", tex("x=\\dfrac{-b\\pm\\sqrt{D}}{2a}"), [tex("x=\\dfrac{b\\pm\\sqrt{D}}{2a}"), tex("x=\\dfrac{-b\\pm D}{2a}"), tex("x=-b\\pm\\sqrt{D}")], "Минус b плюс-минус корень из D, делённое на 2a."),
    ("Теорема Виета для x² + px + q = 0: x₁ + x₂ = ?", tex("-p"), [tex("p"), tex("q"), tex("-q")], "Сумма корней — второй коэффициент с обратным знаком."),
    ("Теорема Виета для x² + px + q = 0: x₁ · x₂ = ?", tex("q"), [tex("-q"), tex("p"), tex("-p")], "Произведение корней — свободный член."),
])


@gen("vieta-pick", "2.5.3", count=200, easy=False)
def _(r):
    x1, x2 = r.randint(-9, 9), r.randint(-9, 9)
    if x1 == x2:
        x2 += 3
    p, q = -(x1 + x2), x1 * x2
    eq = "x^2" + (f"{'+' if p > 0 else '-'}{abs(p)}x" if p else "") + (f"{'+' if q > 0 else '-'}{abs(q)}" if q else "") + "=0"
    right = f"{num(min(x1, x2))} и {num(max(x1, x2))}"
    wrong = [f"{num(-max(x1, x2))} и {num(-min(x1, x2))}", f"{num(min(x1, x2) + 1)} и {num(max(x1, x2) + 1)}", f"{num(x1 + x2)} и {num(q)}"]
    wrong = [w for w in dict.fromkeys(wrong) if w != right]
    return f"Найдите корни уравнения {tex(eq)}.", [right, *wrong], f"Сумма корней {num(x1 + x2)}, произведение {num(q)}."


@gen("discriminant", "2.5.2", count=150, easy=False)
def _(r):
    a, b, c = r.randint(1, 3), r.randint(-8, 8), r.randint(-6, 6)
    d = b * b - 4 * a * c
    eq = f"{'' if a == 1 else a}x^2" + (f"{'+' if b > 0 else '-'}{abs(b)}x" if b else "") + (f"{'+' if c > 0 else '-'}{abs(c)}" if c else "") + "=0"
    return f"Найдите дискриминант уравнения {tex(eq)}.", options(d, [b * b + 4 * a * c, b - 4 * a * c, d + 4], r, allow_negative=True), f"D = {b}² − 4 · {a} · ({num(c)}) = {num(d)}."


@gen("roots-count", "2.5.2", count=120, easy=False)
def _(r):
    a, b, c = r.randint(1, 3), r.randint(-6, 6), r.randint(-5, 9)
    d = b * b - 4 * a * c
    right = "2" if d > 0 else "1" if d == 0 else "0"
    eq = f"{'' if a == 1 else a}x^2" + (f"{'+' if b > 0 else '-'}{abs(b)}x" if b else "") + (f"{'+' if c > 0 else '-'}{abs(c)}" if c else "") + "=0"
    return f"Сколько корней у уравнения {tex(eq)}?", [right, *[x for x in ("0", "1", "2") if x != right]], f"D = {d}."


@gen("linear-ineq", "2.7.2", count=150, easy=False)
def _(r):
    a, x0 = r.choice([-5, -4, -3, -2, 2, 3, 4, 5]), r.randint(-6, 6)
    sign = r.choice(["<", ">"])
    rhs = a * x0
    flip = {"<": ">", ">": "<"}
    res = sign if a > 0 else flip[sign]
    right = f"x {res} {num(x0)}"
    wrong = [f"x {flip[res]} {num(x0)}", f"x {res} {num(-x0)}" if x0 else f"x {res} 1", f"x {flip[res]} {num(-x0)}" if x0 else f"x {flip[res]} 1"]
    return f"Решите неравенство {tex(f'{a}x {sign} {rhs}')}.", [right, *dict.fromkeys(w for w in wrong if w != right)], "При делении на отрицательное число знак меняется." if a < 0 else "Делим на положительное — знак сохраняется."


# ------------------------------ 3.1–3.4 функции ------------------------------

@gen("linear-k-b", "3.2.1", count=150)
def _(r):
    k, b = r.randint(-9, 9), r.randint(-9, 9)
    if k == 0:
        k = 2
    f = f"y = {num(k)}x {'+' if b >= 0 else '−'} {abs(b)}"
    if r.random() < 0.5:
        return f"Чему равен угловой коэффициент прямой {f}?", options(k, [b, -k, k + b], r, allow_negative=True), "k — число перед x."
    return f"В какой точке прямая {f} пересекает ось Oy? Введите ординату.", options(b, [k, -b, k + b], r, allow_negative=True), "При x = 0 y = b."


@gen("func-value", "3.1.2", count=150, easy=False)
def _(r):
    a, b, x = r.randint(1, 4), r.randint(-6, 6), r.randint(-4, 4)
    right = a * x * x + b
    return (f"f(x) = {a if a > 1 else ''}x² {'+' if b >= 0 else '−'} {abs(b)}. Найдите f({num(x)}).", options(right, [-a * x * x + b, a * 2 * x + b, right + 1], r, allow_negative=True),
            f"{a} · ({num(x)})² {'+' if b >= 0 else '−'} {abs(b)} = {num(right)}.")


@gen("vertex-x", "3.3.2", count=150, easy=False)
def _(r):
    a = r.choice([1, 1, 2, -1])
    xv = r.randint(-6, 6)
    b = -2 * a * xv
    c = r.randint(-5, 5)
    eq = f"y = {'' if a == 1 else '-' if a == -1 else a}x^2" + (f"{'+' if b > 0 else '-'}{abs(b)}x" if b else "") + (f"{'+' if c > 0 else '-'}{abs(c)}" if c else "")
    return f"Найдите абсциссу вершины параболы {tex(eq)}.", options(xv, [-xv, b, xv * 2], r, allow_negative=True), "x₀ = −b / (2a)."


flashcards("graph-facts", "3.4.1", [
    ("Где лежат ветви гиперболы y = 5/x?", "в I и III четвертях", ["во II и IV четвертях", "в I и II четвертях", "в III и IV четвертях"], "k > 0."),
    ("Где лежат ветви гиперболы y = −2/x?", "во II и IV четвертях", ["в I и III четвертях", "в I и II четвертях", "в III и IV четвертях"], "k < 0."),
    ("Куда направлены ветви параболы y = −3x² + x?", "вниз", ["вверх", "влево", "вправо"], "a < 0."),
    ("Куда направлены ветви параболы y = 0,5x² − 7?", "вверх", ["вниз", "влево", "вправо"], "a > 0."),
    ("Возрастает или убывает y = −4x + 1?", "убывает", ["возрастает", "постоянна", "не определена"], "k < 0."),
    ("Возрастает или убывает y = 3x − 8?", "возрастает", ["убывает", "постоянна", "не определена"], "k > 0."),
    ("Область определения y = √x:", "x ≥ 0", ["x > 0", "все x", "x ≠ 0"], "Под корнем неотрицательное."),
    ("Область определения y = 1/x:", "x ≠ 0", ["x > 0", "x ≥ 0", "все x"], "На ноль делить нельзя."),
    ("Наименьшее значение y = |x|:", "0", ["1", "−1", "нет"], "Модуль неотрицателен."),
    ("Параллельны ли прямые y = 2x + 1 и y = 2x − 5?", "да", ["нет", "они совпадают", "они перпендикулярны"], "Одинаковые k, разные b."),
    ("Прямые y = 3x и y = −x/3:", "перпендикулярны", ["параллельны", "совпадают", "пересекаются под 45°"], "k₁ · k₂ = −1."),
])


# ------------------------------ 4.1–4.5 геометрия ------------------------------

@gen("triangle-angle", "4.2.1", count=40)
def _(r):
    a, b = 10 * r.randint(3, 10), 10 * r.randint(2, 6)
    if a + b >= 170:
        b = 30
    c = 180 - a - b
    return f"Два угла треугольника {a}° и {b}°. Найдите третий угол (в градусах).", options(c, [360 - a - b, 90 - b if b < 90 else None, a + b], r), "Сумма углов треугольника 180°."


@gen("adjacent-angle", "4.1.2", count=33)
def _(r):
    a = 5 * r.randint(2, 34)
    return f"Один из смежных углов {a}°. Найдите другой (в градусах).", options(180 - a, [90 - a if a < 90 else a - 90, a, 360 - a], r), "Сумма смежных углов 180°."


TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (6, 8, 10), (9, 12, 15), (12, 16, 20), (15, 20, 25), (20, 21, 29), (9, 40, 41), (10, 24, 26), (12, 35, 37)]


@gen("pythagoras", "4.3.1", count=8)
def _(r):
    a, b, c = r.choice(TRIPLES[:2] + TRIPLES[4:5])
    if r.random() < 0.5:
        return f"Катеты {a} и {b}. Найдите гипотенузу.", options(c, [a + b, c + 1, c - 1], r), f"√({a}² + {b}²) = {c}."
    return f"Гипотенуза {c}, катет {a}. Найдите другой катет.", options(b, [c - a, c + a, b + 1], r), f"√({c}² − {a}²) = {b}."


@gen("area-simple", "4.4.2", count=150)
def _(r):
    a, b = r.randint(2, 10), r.randint(2, 10)
    t = r.randint(0, 2)
    if t == 0:
        return f"Найдите площадь прямоугольника со сторонами {a} и {b}.", options(a * b, [2 * (a + b), a + b, a * b * 2], r), "S = ab."
    if t == 1:
        return f"Найдите площадь прямоугольного треугольника с катетами {a} и {2 * b}.", options(a * b, [2 * a * b, a + 2 * b, a * b // 2 if a * b % 2 == 0 else None], r), "S = ½ab."
    if t == 2:
        return f"Сторона квадрата {a}. Найдите его площадь.", options(a * a, [4 * a, 2 * a, a * a * 2], r), "S = a²."
    return f"Основания трапеции {a} и {a + 2 * b}, высота {b}. Найдите площадь.", options((a + b) * b, [(2 * a + 2 * b) * b, a * b, (a + b) * b * 2], r), "S = (a + b)/2 · h."


@gen("isosceles", "4.2.3", count=120)
def _(r):
    base = r.randint(20, 85)
    return f"Угол при основании равнобедренного треугольника {base}°. Найдите угол при вершине.", options(180 - 2 * base, [180 - base, base, 90 - base], r), f"180° − 2 · {base}°."


@gen("inscribed-angle", "4.5.2", count=120)
def _(r):
    c = 2 * r.randint(10, 85)
    if r.random() < 0.5:
        return f"Центральный угол {c}°. Найдите вписанный угол, опирающийся на ту же дугу.", options(c // 2, [c, 2 * c, 180 - c], r), "Вписанный угол — половина центрального."
    return f"Вписанный угол {c // 2}°. Найдите центральный угол на ту же дугу.", options(c, [c // 2, c // 4 if c % 4 == 0 else None, 180 - c // 2], r), "Центральный угол вдвое больше."


flashcards("geom-facts", "4.4.3", [
    ("Сумма углов четырёхугольника:", "360°", ["180°", "540°", "720°"], "Две диагонали дают два треугольника."),
    ("Диагонали ромба пересекаются под углом:", "90°", ["60°", "45°", "180°"], "Диагонали ромба перпендикулярны."),
    ("Средняя линия треугольника равна … стороны, которой параллельна:", "половине", ["трети", "двум третям", "удвоенной"], "Средняя линия — половина стороны."),
    ("Средняя линия трапеции равна:", "полусумме оснований", ["сумме оснований", "разности оснований", "большему основанию"], "(a + b)/2."),
    ("Вписанный угол, опирающийся на диаметр:", "90°", ["180°", "45°", "60°"], "Половина от 180°."),
    ("Касательная и радиус в точке касания образуют угол:", "90°", ["45°", "60°", "180°"], "Касательная перпендикулярна радиусу."),
    ("Медиана к гипотенузе равна:", "половине гипотенузы", ["гипотенузе", "катету", "трети гипотенузы"], "Это радиус описанной окружности."),
    ("Катет против угла 30° равен:", "половине гипотенузы", ["гипотенузе", "другому катету", "трети гипотенузы"], "Свойство угла 30°."),
    ("Длина окружности радиуса R:", tex("2\\pi R"), [tex("\\pi R^2"), tex("\\pi R"), tex("4\\pi R")], "C = 2πR."),
    ("Площадь круга радиуса R:", tex("\\pi R^2"), [tex("2\\pi R"), tex("2\\pi R^2"), tex("\\pi R")], "S = πR²."),
    ("Сумма односторонних углов при параллельных прямых и секущей:", "180°", ["90°", "360°", "они равны"], "Свойство параллельных прямых."),
    ("Вертикальные углы:", "равны", ["в сумме 180°", "в сумме 90°", "разные всегда"], "Свойство вертикальных углов."),
    ("Площадь параллелограмма со стороной a и высотой h к ней:", tex("ah"), [tex("\\tfrac12 ah"), tex("2ah"), tex("a+h")], "S = a · h."),
    ("Площадь ромба через диагонали:", tex("\\tfrac12 d_1 d_2"), [tex("d_1 d_2"), tex("2 d_1 d_2"), tex("d_1 + d_2")], "Половина произведения диагоналей."),
])


@gen("circle-len", "4.5.4", count=40)
def _(r):
    rad = r.randint(2, 20)
    if r.random() < 0.5:
        return f"Радиус окружности {rad}. Найдите её длину, делённую на π.", options(2 * rad, [rad, rad * rad, 4 * rad], r), "C = 2πR."
    return f"Радиус круга {rad}. Найдите площадь, делённую на π.", options(rad * rad, [2 * rad, rad, 2 * rad * rad], r), "S = πR²."


# ------------------------------ 5.3–5.6 текстовые задачи и статистика ------------------------------

@gen("meeting", "5.3.1", count=150, easy=False)
def _(r):
    v1, v2, t = r.randint(3, 20) * 5, r.randint(3, 20) * 5, r.randint(1, 5)
    s = (v1 + v2) * t
    return (f"Расстояние {s} км, навстречу едут со скоростями {v1} и {v2} км/ч. Через сколько часов встреча?",
            options(t, [s // v1 if s % v1 == 0 else None, t + 1, s // 100 if s >= 200 else None], r), f"Скорость сближения {v1 + v2} км/ч.")


@gen("work-together", "5.4.2", count=120, easy=False)
def _(r):
    p1, p2, t = r.randint(2, 12), r.randint(2, 12), r.randint(2, 8)
    a = (p1 + p2) * t
    return (f"Два рабочих делают {p1} и {p2} деталей в час. За сколько часов вместе они сделают {a} деталей?",
            options(t, [a // p1 if a % p1 == 0 else None, t + 2, t * 2], r), "Производительности складываются.")


@gen("concentration", "5.5.1", count=120, easy=False)
def _(r):
    m = r.choice([100, 200, 250, 400, 500, 1000])
    p = r.choice([5, 10, 20, 25, 40, 50])
    s = m * p // 100
    return f"В {m} г раствора {s} г соли. Какова концентрация (%)?", options(p, [s, m // s if m % s == 0 else None, p * 2], r), f"{s}/{m} = {p}%."


@gen("mean", "5.6.3", count=200, easy=False)
def _(r):
    n = r.randint(3, 5)
    vals = [r.randint(1, 20) for _ in range(n)]
    total = sum(vals)
    vals[-1] += (-total) % n
    m = sum(vals) // n
    return (f"Найдите среднее арифметическое: {', '.join(map(str, vals))}.", options(m, [sum(vals), sorted(vals)[n // 2], m + 1], r),
            f"Сумма {sum(vals)}, делим на {n}.")


@gen("factorial", "5.6.2", count=4)
def _(r):
    n = r.randint(2, 5)
    f = 1
    for i in range(2, n + 1):
        f *= i
    return f"Вычислите {n}!.", options(f, [n * n, f // n, f * (n + 1) if f < 1000 else None, 2 * n], r), f"Произведение чисел от 1 до {n}."


@gen("choose2", "5.6.2", count=8)
def _(r):
    n = r.randint(3, 10)
    right = n * (n - 1) // 2
    return f"Сколькими способами можно выбрать 2 человек из {n}?", options(right, [n * (n - 1), 2 * n, n], r), f"{n} · {n - 1} / 2."


@gen("prob-simple", "5.9.1", count=120)
def _(r):
    n = r.randint(4, 20)
    m = r.randint(1, n - 1)
    right = F(m, n)
    item = r.choice(["билетов", "шаров", "пирожков", "вопросов", "карточек"])
    return (f"Из {n} {item} {m} — «удачные». Какова вероятность вытянуть удачный?", options(right, [F(n - m, n), F(m, n - m) if n - m and F(m, n - m) < 1 else None, F(1, n)], r),
            f"P = {m}/{n}.")


flashcards("dice-coin", "5.9.2", [
    ("Бросаем кубик. Вероятность, что выпадет чётное:", tex(frac_tex(1, 2)), [tex(frac_tex(1, 3)), tex(frac_tex(1, 6)), tex(frac_tex(2, 3))], "3 из 6."),
    ("Бросаем кубик. Вероятность, что выпадет 6:", tex(frac_tex(1, 6)), [tex(frac_tex(1, 2)), tex(frac_tex(1, 3)), tex(frac_tex(5, 6))], "1 из 6."),
    ("Бросаем кубик. Вероятность, что выпадет больше 4:", tex(frac_tex(1, 3)), [tex(frac_tex(1, 2)), tex(frac_tex(2, 3)), tex(frac_tex(1, 6))], "5 и 6 — 2 из 6."),
    ("Монету бросили дважды. Вероятность двух орлов:", tex(frac_tex(1, 4)), [tex(frac_tex(1, 2)), tex(frac_tex(1, 3)), tex(frac_tex(3, 4))], "1 из 4 исходов."),
    ("Монету бросили дважды. Вероятность хотя бы одного орла:", tex(frac_tex(3, 4)), [tex(frac_tex(1, 2)), tex(frac_tex(1, 4)), tex(frac_tex(2, 3))], "1 − 1/4."),
    ("Монету бросили трижды. Сколько всего исходов?", "8", ["6", "9", "3"], "2³."),
    ("Бросают два кубика. Сколько всего исходов?", "36", ["12", "6", "18"], "6 · 6."),
    ("P(A) = 0,3. Чему равна вероятность противоположного события?", "0,7", ["0,3", "0,03", "1,3"], "1 − 0,3."),
])
