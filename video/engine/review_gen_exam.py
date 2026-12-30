"""Лёгкие шаблоны быстрого повторения уровня ЕГЭ: корни, логарифмы, тригонометрия, производная, стереометрия, профиль"""
from fractions import Fraction as F
from math import gcd

from review_gen import flashcards, frac_tex, gen, num, options, tex


# ------------------------------ 1.9 корни и рациональные степени ------------------------------

ROOTS = [(2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (2, 8), (2, 10), (3, 2), (3, 3), (3, 4), (3, 5), (4, 2), (4, 3), (5, 2), (5, 3),
         (6, 2), (6, 3), (7, 2), (10, 3), (10, 4), (10, 5)]


@gen("root-n", "1.9.1", count=60)
def _(r):
    a, n = r.choice(ROOTS)
    if r.random() < 0.3 and n % 2:
        return (tex(f"\\sqrt[{n}]{{-{a ** n}}}") + " = ?", options(-a, [a, -a ** (n - 1), None], r, allow_negative=True),
                "Корень нечётной степени из отрицательного числа отрицателен.")
    return tex(f"\\sqrt[{n}]{{{a ** n}}}") + " = ?", options(a, [a ** n // n if a ** n % n == 0 else None, a * n, a + 1], r), f"{a}^{n} = {a ** n}."


@gen("rational-power", "1.9.3", count=60, easy=False)
def _(r):
    a, n = r.choice([(2, 2), (3, 2), (4, 2), (5, 2), (2, 3), (3, 3), (2, 4), (10, 2), (6, 2), (7, 2), (9, 2), (2, 5)])
    m = r.choice([1, 2, 3]) if a ** 3 < 2000 else 1
    if m >= n:
        m = 1
    base = a ** n
    right = a ** m
    return (tex(f"{base}^{{{frac_tex(m, n).replace('dfrac', 'frac')}}}") + " = ?",
            options(right, [base * m // n if base * m % n == 0 else None, a ** (m + 1), a * m], r),
            f"Сначала корень {n}-й степени: {a}, затем в степень {m}.")


@gen("roots-rules", "1.9.2", count=80, easy=False)
def _(r):
    n = r.randint(2, 4)
    a = r.choice([2, 3, 5])
    k = r.randint(1, 3)
    b = a ** (n * k)
    return (tex(f"\\sqrt[{n}]{{{b}}}") + " = ?", options(a ** k, [a ** (n * k - 1), b // n if b % n == 0 else None, a ** (k + 1)], r),
            f"{b} = {a}^{n * k}, корень {n}-й степени даёт {a}^{k}.")


# ------------------------------ 1.10 логарифмы ------------------------------

LOGS = [(2, n) for n in range(-1, 7)] + [(3, n) for n in range(0, 5)] + [(5, n) for n in range(0, 4)] + \
       [(10, n) for n in range(-1, 5)] + [(4, n) for n in range(0, 4)] + [(7, n) for n in range(0, 3)] + [(6, n) for n in range(0, 3)]


@gen("log-value", "1.10.1", count=len(LOGS))
def _(r):
    a, n = r.choice(LOGS)
    x = F(a) ** n
    arg = num(x).strip("$") if x.denominator == 1 else frac_tex(x.numerator, x.denominator)
    return (tex(f"\\log_{{{a}}} {arg}") + " = ?", options(n, [F(x) / a if x.denominator == 1 and x > 1 else None, -n, n + 1, a * n], r, allow_negative=True),
            f"{a} в степени {num(n)} равно {num(x).strip('$')}." if x.denominator == 1 else f"{a}^({num(n)}) = 1/{x.denominator}.")


@gen("log-sum", "1.10.2", count=120, easy=False)
def _(r):
    a = r.choice([2, 3, 5, 6, 10])
    n = r.randint(1, 4)
    total = a ** n
    divs = [d for d in range(2, total) if total % d == 0]
    if not divs:
        return tex("\\log_6 2 + \\log_6 3") + " = ?", ["1", "5", "6", "0"], "log₆6 = 1."
    x = r.choice(divs)
    y = total // x
    if r.random() < 0.5:
        return (tex(f"\\log_{{{a}}} {x} + \\log_{{{a}}} {y}") + " = ?", options(n, [n + 1, x + y if x + y < 30 else None, n - 1 if n > 1 else None], r),
                f"Сумма логарифмов — логарифм произведения: log_{a} {total} = {n}.")
    big = total * x
    return (tex(f"\\log_{{{a}}} {big} - \\log_{{{a}}} {x}") + " = ?", options(n, [n + 1, n - 1 if n > 1 else None, big - x if big - x < 50 else None], r),
            f"Разность — логарифм частного: log_{a} {total} = {n}.")


@gen("log-power", "1.10.3", count=100, easy=False)
def _(r):
    a, n = r.choice([(2, 3), (3, 2), (5, 2), (2, 2), (10, 2), (2, 5), (3, 3)])
    k = r.randint(2, 9)
    return (tex(f"{k}\\log_{{{a}}} {a ** n}") + " = ?",
            options(k * n, [k + n, n, k], r), f"log_{a} {a ** n} = {n}, умножаем на {k}.")


@gen("log-identity", "1.10.1", count=60)
def _(r):
    a = r.choice([2, 3, 5, 7, 10])
    b = r.randint(2, 30)
    if r.random() < 0.5:
        return tex(f"{a}^{{\\log_{{{a}}} {b}}}") + " = ?", options(b, [a, a * b, b * b], r), "Основное логарифмическое тождество."
    return tex(f"\\log_{{{a}}} {a}^{{{b}}}") + " = ?", options(b, [a, a * b, 1], r), "Логарифм степени основания равен показателю."


flashcards("log-rules", "1.10.2", [
    (tex("\\log_a(xy) = ?"), tex("\\log_a x + \\log_a y"), [tex("\\log_a x \\cdot \\log_a y"), tex("\\log_a x - \\log_a y"), tex("x\\log_a y")], "Логарифм произведения."),
    (tex("\\log_a \\dfrac{x}{y} = ?"), tex("\\log_a x - \\log_a y"), [tex("\\dfrac{\\log_a x}{\\log_a y}"), tex("\\log_a x + \\log_a y"), tex("\\log_a (x-y)")], "Логарифм частного."),
    (tex("\\log_a x^k = ?"), tex("k\\log_a x"), [tex("(\\log_a x)^k"), tex("\\log_a k + \\log_a x"), tex("\\dfrac{\\log_a x}{k}")], "Показатель выносится множителем."),
    (tex("\\log_{a^k} x = ?"), tex("\\dfrac{1}{k}\\log_a x"), [tex("k\\log_a x"), tex("\\log_a x^k"), tex("\\log_a x - k")], "Показатель основания — делителем."),
    (tex("\\log_a b = ?"), tex("\\dfrac{\\log_c b}{\\log_c a}"), [tex("\\dfrac{\\log_c a}{\\log_c b}"), tex("\\log_c b - \\log_c a"), tex("\\log_c (b - a)")], "Переход к новому основанию."),
    (tex("\\log_a 1 = ?"), "0", ["1", "a", "не определён"], "a⁰ = 1."),
    (tex("\\log_a a = ?"), "1", ["0", "a", "не определён"], "a¹ = a."),
    ("При каких x определён " + tex("\\log_2 x") + "?", "x > 0", ["x ≥ 0", "x ≠ 0", "при любых x"], "Аргумент логарифма положителен."),
    ("Какие основания логарифма допустимы?", "a > 0, a ≠ 1", ["a > 0", "a ≠ 0", "любые a"], "Основание положительно и не равно 1."),
    (tex("\\lg 1000 = ?"), "3", ["2", "4", "100"], "lg — логарифм по основанию 10."),
    (tex("\\ln e^5 = ?"), "5", ["e", "1", tex("5e")], "ln — логарифм по основанию e."),
    (tex("\\log_a b \\cdot \\log_b a = ?"), "1", ["0", "ab", tex("\\log_a ab")], "Это взаимно обратные числа."),
])


@gen("log-compare", "1.10.5", count=80, easy=False)
def _(r):
    a = r.choice([2, 3, 5, 10])
    x, y = r.sample(range(2, 60), 2)
    if r.random() < 0.3:
        a = r.choice(["0{,}5", "\\tfrac13"])
        big = f"\\log_{{{a}}} {min(x, y)}"
        return (f"Что больше: {tex(f'\\log_{{{a}}} {x}')} или {tex(f'\\log_{{{a}}} {y}')}?", [tex(big), tex(f"\\log_{{{a}}} {max(x, y)}"), "они равны"],
                "Основание меньше 1 — логарифм убывает.")
    return (f"Что больше: {tex(f'\\log_{{{a}}} {x}')} или {tex(f'\\log_{{{a}}} {y}')}?",
            [tex(f"\\log_{{{a}}} {max(x, y)}"), tex(f"\\log_{{{a}}} {min(x, y)}"), "они равны"], "Основание больше 1 — логарифм возрастает.")


# ------------------------------ 1.11 тригонометрия ------------------------------

ANGLES = [(0, "0", "0", "1", "0"), (30, "\\dfrac{\\pi}{6}", "\\dfrac{1}{2}", "\\dfrac{\\sqrt3}{2}", "\\dfrac{\\sqrt3}{3}"),
          (45, "\\dfrac{\\pi}{4}", "\\dfrac{\\sqrt2}{2}", "\\dfrac{\\sqrt2}{2}", "1"), (60, "\\dfrac{\\pi}{3}", "\\dfrac{\\sqrt3}{2}", "\\dfrac{1}{2}", "\\sqrt3"),
          (90, "\\dfrac{\\pi}{2}", "1", "0", None), (180, "\\pi", "0", "-1", "0"), (270, "\\dfrac{3\\pi}{2}", "-1", "0", None), (360, "2\\pi", "0", "1", "0")]
VALUES = ["0", "\\dfrac{1}{2}", "\\dfrac{\\sqrt2}{2}", "\\dfrac{\\sqrt3}{2}", "1", "-1", "\\sqrt3", "\\dfrac{\\sqrt3}{3}", "-\\dfrac{1}{2}"]

cards = []
for deg, rad, s, c, t in ANGLES:
    for fn, v in (("sin", s), ("cos", c), ("tg", t)):
        if v is None:
            continue
        wrong = [tex(x) for x in VALUES if x != v][:8]
        name = "\\operatorname{tg}" if fn == "tg" else f"\\{fn}"
        for arg in ((f"{deg}^\\circ", rad) if deg else ("0",)):   # кортеж, а не set: порядок set меняется от запуска к запуску
            cards.append((tex(f"{name} {arg}") + " = ?", tex(v), wrong, f"Табличное значение: {fn} {deg}°."))
flashcards("trig-table", "1.11.4", cards, kind="calc")


@gen("deg-rad", "1.11.1", count=40)
def _(r):
    deg = r.choice([30, 45, 60, 90, 120, 135, 150, 180, 210, 225, 240, 270, 300, 315, 330, 360, 20, 36, 72, 540])
    fr = F(deg, 180)
    def rad(f):
        if f == 1:
            return tex("\\pi")
        if f.denominator == 1:
            return tex(f"{f.numerator}\\pi")
        p = "" if f.numerator == 1 else str(f.numerator)
        return tex(f"\\dfrac{{{p}\\pi}}{{{f.denominator}}}")
    if r.random() < 0.5:
        return f"Переведите {deg}° в радианы.", options(fr, [fr * 2, fr / 2, F(180, deg) if deg else None, fr + F(1, 6)], r, fmt=rad), "Умножаем на π/180."
    return f"Переведите {rad(fr)} в градусы.", options(deg, [deg // 2, deg * 2, 180 - deg if deg < 180 else deg - 180], r), "π = 180°."


@gen("trig-sign", "1.11.3", count=120)
def _(r):
    deg = r.choice([d for d in range(10, 360, 5) if d % 90])
    fn = r.choice(["sin", "cos", "tg"])
    q = (deg - 1) // 90 + 1
    pos = {"sin": q in (1, 2), "cos": q in (1, 4), "tg": q in (1, 3)}[fn]
    return (f"Какой знак у {tex(('\\operatorname{tg}' if fn == 'tg' else '\\' + fn) + f' {deg}^\\circ')}?", ["плюс" if pos else "минус", "минус" if pos else "плюс", "ноль"],
            f"{deg}° — {q}-я четверть.")


@gen("trig-identity", "1.11.6", count=60, easy=False)
def _(r):
    a, b, c = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)])
    if r.random() < 0.5:
        a, b = b, a
    fn, other = r.choice([("sin", "cos"), ("cos", "sin")])
    right = F(b, c)
    return (f"{tex(f'\\{fn} \\alpha = {frac_tex(a, c)}')}, α — острый угол. Найдите {tex(f'\\{other} \\alpha')}.",
            options(right, [F(c - a, c), F(a, b), F(b, a)], r), f"{other}²α = 1 − {fn}²α = {b * b}/{c * c}.")


flashcards("trig-formulas", "2.9.2", [
    (tex("\\sin^2\\alpha + \\cos^2\\alpha = ?"), "1", ["0", tex("2"), tex("\\sin 2\\alpha")], "Основное тригонометрическое тождество."),
    (tex("\\sin 2\\alpha = ?"), tex("2\\sin\\alpha\\cos\\alpha"), [tex("2\\sin\\alpha"), tex("\\sin^2\\alpha - \\cos^2\\alpha"), tex("\\sin\\alpha\\cos\\alpha")], "Синус двойного угла."),
    (tex("\\cos 2\\alpha = ?"), tex("\\cos^2\\alpha - \\sin^2\\alpha"), [tex("2\\cos\\alpha"), tex("2\\sin\\alpha\\cos\\alpha"), tex("\\cos^2\\alpha + \\sin^2\\alpha")], "Косинус двойного угла."),
    (tex("\\operatorname{tg}\\alpha = ?"), tex("\\dfrac{\\sin\\alpha}{\\cos\\alpha}"), [tex("\\dfrac{\\cos\\alpha}{\\sin\\alpha}"), tex("\\sin\\alpha\\cos\\alpha"), tex("\\sin\\alpha - \\cos\\alpha")], "Определение тангенса."),
    (tex("\\operatorname{tg}\\alpha \\cdot \\operatorname{ctg}\\alpha = ?"), "1", ["0", "−1", tex("\\operatorname{tg}^2\\alpha")], "Они взаимно обратны."),
    (tex("1 + \\operatorname{tg}^2\\alpha = ?"), tex("\\dfrac{1}{\\cos^2\\alpha}"), [tex("\\dfrac{1}{\\sin^2\\alpha}"), tex("\\cos^2\\alpha"), "1"], "Делим тождество на cos²α."),
    (tex("\\sin(-\\alpha) = ?"), tex("-\\sin\\alpha"), [tex("\\sin\\alpha"), tex("\\cos\\alpha"), tex("-\\cos\\alpha")], "Синус нечётный."),
    (tex("\\cos(-\\alpha) = ?"), tex("\\cos\\alpha"), [tex("-\\cos\\alpha"), tex("\\sin\\alpha"), tex("-\\sin\\alpha")], "Косинус чётный."),
    (tex("\\sin(\\pi - \\alpha) = ?"), tex("\\sin\\alpha"), [tex("-\\sin\\alpha"), tex("\\cos\\alpha"), tex("-\\cos\\alpha")], "Формула приведения."),
    (tex("\\cos(\\pi - \\alpha) = ?"), tex("-\\cos\\alpha"), [tex("\\cos\\alpha"), tex("\\sin\\alpha"), tex("-\\sin\\alpha")], "Формула приведения."),
    (tex("\\sin\\left(\\dfrac{\\pi}{2} - \\alpha\\right) = ?"), tex("\\cos\\alpha"), [tex("\\sin\\alpha"), tex("-\\cos\\alpha"), tex("-\\sin\\alpha")], "Формула приведения."),
    (tex("\\cos\\left(\\dfrac{\\pi}{2} + \\alpha\\right) = ?"), tex("-\\sin\\alpha"), [tex("\\sin\\alpha"), tex("\\cos\\alpha"), tex("-\\cos\\alpha")], "Формула приведения."),
    ("Период функции " + tex("y = \\sin x") + ":", tex("2\\pi"), [tex("\\pi"), tex("\\dfrac{\\pi}{2}"), tex("4\\pi")], "sin повторяется через 2π."),
    ("Период функции " + tex("y = \\operatorname{tg} x") + ":", tex("\\pi"), [tex("2\\pi"), tex("\\dfrac{\\pi}{2}"), "нет периода"], "tg повторяется через π."),
    (tex("\\sin(\\alpha + \\beta) = ?"), tex("\\sin\\alpha\\cos\\beta + \\cos\\alpha\\sin\\beta"),
     [tex("\\sin\\alpha + \\sin\\beta"), tex("\\sin\\alpha\\sin\\beta + \\cos\\alpha\\cos\\beta"), tex("\\cos\\alpha\\cos\\beta - \\sin\\alpha\\sin\\beta")], "Синус суммы."),
    (tex("\\cos^2\\alpha = ?"), tex("\\dfrac{1 + \\cos 2\\alpha}{2}"), [tex("\\dfrac{1 - \\cos 2\\alpha}{2}"), tex("2\\cos\\alpha"), tex("\\cos 2\\alpha")], "Понижение степени."),
])


@gen("trig-simple-eq", "2.13.1", count=12, kind="theory")
def _(r):
    eqs = [("\\sin x = 0", "x = \\pi k"), ("\\cos x = 0", "x = \\dfrac{\\pi}{2} + \\pi k"), ("\\sin x = 1", "x = \\dfrac{\\pi}{2} + 2\\pi k"),
           ("\\cos x = 1", "x = 2\\pi k"), ("\\sin x = -1", "x = -\\dfrac{\\pi}{2} + 2\\pi k"), ("\\cos x = -1", "x = \\pi + 2\\pi k"),
           ("\\operatorname{tg} x = 0", "x = \\pi k\\ "), ("\\operatorname{tg} x = 1", "x = \\dfrac{\\pi}{4} + \\pi k"),
           ("\\cos x = \\dfrac12", "x = \\pm\\dfrac{\\pi}{3} + 2\\pi k"), ("\\sin x = \\dfrac12", "x = (-1)^k\\dfrac{\\pi}{6} + \\pi k"),
           ("\\operatorname{tg} x = \\sqrt3", "x = \\dfrac{\\pi}{3} + \\pi k"), ("\\cos x = \\dfrac{\\sqrt2}{2}", "x = \\pm\\dfrac{\\pi}{4} + 2\\pi k")]
    e, a = r.choice(eqs)
    wrong = r.sample([x for _, x in eqs if x.strip() != a.strip()], 3)
    return f"Решите уравнение {tex(e)}.", [tex(a), *map(tex, wrong)], "Частный случай или общая формула, k ∈ ℤ."


# ------------------------------ 2.10–2.12 простейшие уравнения ------------------------------

@gen("exp-eq", "2.10.1", count=150, easy=False)
def _(r):
    a = r.choice([2, 3, 5, 7, 10, 4])
    x = r.randint(-2, 6)
    k = r.randint(1, 5)
    c = r.randint(-5, 5)
    n = k * x + c
    rhs = F(a) ** n
    rs = num(rhs).strip("$") if rhs.denominator == 1 else frac_tex(1, rhs.denominator)
    lhs = f"{a}^{{{'' if k == 1 else k}x{'+' if c > 0 else '-' if c < 0 else ''}{abs(c) if c else ''}}}"
    return (f"Решите уравнение {tex(f'{lhs} = {rs}')}.", options(x, [n, x + 1, -x, n - c], r, allow_negative=True),
            f"{rs} = {a}^{n}, значит {k}x {'+' if c >= 0 else '−'} {abs(c)} = {n}.")


@gen("log-eq", "2.11.1", count=150, easy=False)
def _(r):
    a = r.choice([2, 3, 5, 10, 4])
    b = r.randint(0, 3 if a > 3 else 5)
    k, x = r.randint(1, 4), None
    c = r.randint(-9, 9)
    val = a ** b
    if (val - c) % k:
        c = val - k * r.randint(-3, 8)
    x = (val - c) // k
    arg = f"{'' if k == 1 else k}x{'+' if c > 0 else '-' if c < 0 else ''}{abs(c) if c else ''}"
    return (f"Решите уравнение {tex(f'\\log_{{{a}}}({arg}) = {b}')}.", options(x, [(a * b - c) // k if (a * b - c) % k == 0 else None, x + 1, (b - c) // k if (b - c) % k == 0 else None], r, allow_negative=True),
            f"{arg} = {a}^{b} = {val}.")


@gen("sqrt-eq", "2.12.1", count=150, easy=False)
def _(r):
    b = r.randint(1, 9)
    k = r.randint(1, 3)
    c = r.randint(-10, 10)
    if (b * b - c) % k:
        c = b * b - k * r.randint(-5, 20)
    x = (b * b - c) // k
    arg = f"{'' if k == 1 else k}x{'+' if c > 0 else '-' if c < 0 else ''}{abs(c) if c else ''}"
    return (f"Решите уравнение {tex(f'\\sqrt{{{arg}}} = {b}')}.", options(x, [(b - c) // k if (b - c) % k == 0 else None, x + 1, (2 * b - c) // k if (2 * b - c) % k == 0 else None], r, allow_negative=True),
            f"Возводим в квадрат: {arg} = {b * b}.")


# ------------------------------ 3.7–3.9 производная ------------------------------

@gen("deriv-power", "3.9.1", count=120, easy=False)
def _(r):
    a, n = r.randint(1, 9), r.randint(2, 7)
    x0 = r.randint(-3, 3)
    right = a * n * x0 ** (n - 1)
    f = f"{'' if a == 1 else a}x^{{{n}}}"
    return (f"{tex(f'f(x) = {f}')}. Найдите {tex(f'f\'({x0})')}.", options(right, [a * x0 ** n, a * n * x0 ** n, a * (n - 1) * x0 ** (n - 1)], r, allow_negative=True),
            f"f'(x) = {a * n}x^{n - 1}.")


flashcards("deriv-table", "3.9.1", [
    (tex("(x^n)' = ?"), tex("nx^{n-1}"), [tex("x^{n-1}"), tex("nx^{n}"), tex("\\dfrac{x^{n+1}}{n+1}")], "Степенная функция."),
    (tex("(\\sin x)' = ?"), tex("\\cos x"), [tex("-\\cos x"), tex("\\sin x"), tex("-\\sin x")], "Производная синуса."),
    (tex("(\\cos x)' = ?"), tex("-\\sin x"), [tex("\\sin x"), tex("\\cos x"), tex("-\\cos x")], "Производная косинуса."),
    (tex("(e^x)' = ?"), tex("e^x"), [tex("xe^{x-1}"), tex("e"), tex("\\ln x")], "Экспонента не меняется."),
    (tex("(\\ln x)' = ?"), tex("\\dfrac{1}{x}"), [tex("\\ln x"), tex("e^x"), tex("x")], "Производная натурального логарифма."),
    (tex("(\\sqrt{x})' = ?"), tex("\\dfrac{1}{2\\sqrt{x}}"), [tex("\\dfrac{1}{\\sqrt{x}}"), tex("2\\sqrt{x}"), tex("\\sqrt{x}")], "Корень — степень 1/2."),
    (tex("(a^x)' = ?"), tex("a^x\\ln a"), [tex("xa^{x-1}"), tex("a^x"), tex("\\dfrac{a^x}{\\ln a}")], "Показательная функция."),
    (tex("(C)' = ?"), "0", ["1", "C", "x"], "Производная константы равна нулю."),
    (tex("(kx + b)' = ?"), tex("k"), [tex("b"), tex("kx"), tex("k + b")], "Угловой коэффициент."),
    (tex("\\left(\\dfrac{1}{x}\\right)' = ?"), tex("-\\dfrac{1}{x^2}"), [tex("\\dfrac{1}{x^2}"), tex("\\ln x"), tex("-\\dfrac{1}{x}")], "Степень −1."),
    (tex("(uv)' = ?"), tex("u'v + uv'"), [tex("u'v'"), tex("u'v - uv'"), tex("u' + v'")], "Производная произведения."),
    (tex("\\left(\\dfrac{u}{v}\\right)' = ?"), tex("\\dfrac{u'v - uv'}{v^2}"), [tex("\\dfrac{u'}{v'}"), tex("\\dfrac{u'v + uv'}{v^2}"), tex("\\dfrac{uv' - u'v}{v^2}")], "Производная частного."),
    ("Геометрический смысл f'(x₀):", "угловой коэффициент касательной", ["значение функции в x₀", "площадь под графиком", "длина касательной"], "f'(x₀) = tg α = k."),
    ("Если f'(x) > 0 на промежутке, функция на нём:", "возрастает", ["убывает", "постоянна", "положительна"], "Знак производной — монотонность."),
    ("В точке максимума производная меняет знак:", "с плюса на минус", ["с минуса на плюс", "не меняет", "становится больше нуля"], "Рост сменяется спадом."),
    ("Скорость точки — это производная от:", "координаты по времени", ["ускорения", "времени по координате", "пути по скорости"], "v(t) = x'(t)."),
    ("Первообразная для " + tex("x^n") + ":", tex("\\dfrac{x^{n+1}}{n+1}"), [tex("nx^{n-1}"), tex("x^{n+1}"), tex("\\dfrac{x^{n}}{n}")], "F' = f."),
], kind="theory")


@gen("deriv-poly", "3.9.2", count=120, easy=False)
def _(r):
    a, b, c = r.randint(1, 5), r.randint(-9, 9), r.randint(-9, 9)
    x0 = r.randint(-3, 3)
    right = 2 * a * x0 + b
    f = f"{'' if a == 1 else a}x^2{'+' if b >= 0 else '-'}{abs(b)}x{'+' if c >= 0 else '-'}{abs(c)}"
    return (f"{tex(f'f(x) = {f}')}. Найдите {tex(f'f\'({x0})')}.", options(right, [a * x0 * x0 + b * x0 + c, 2 * a * x0, a * x0 + b], r, allow_negative=True),
            f"f'(x) = {2 * a}x {'+' if b >= 0 else '−'} {abs(b)}.")


@gen("kinematics", "3.8.1", count=100, easy=False)
def _(r):
    a, b = r.randint(1, 6), r.randint(-5, 10)
    t = r.randint(1, 6)
    v = 2 * a * t + b
    return (f"Точка движется по закону {tex(f'x(t) = {a if a > 1 else ''}t^2 {'+' if b >= 0 else '-'} {abs(b)}t')}. Найдите скорость при t = {t}.",
            options(v, [a * t * t + b * t, a * t + b, 2 * a * t], r, allow_negative=True), f"v = x' = {2 * a}t {'+' if b >= 0 else '−'} {abs(b)}.")


# ------------------------------ 4.6–4.9 геометрия ------------------------------

@gen("vector-len", "4.7.3", count=60)
def _(r):
    a, b, c = r.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (12, 16, 20), (7, 24, 25)])
    a, b = r.choice([-1, 1]) * a, r.choice([-1, 1]) * b
    if r.random() < 0.5:
        a, b = b, a
    return f"Найдите длину вектора {tex(f'\\vec a({a};\\ {b})')}.", options(c, [abs(a) + abs(b), abs(a + b), c * c], r), f"√({a}² + {b}²) = {c}."


@gen("vector-dot", "4.7.4", count=120, easy=False)
def _(r):
    a, b, c, d = (r.randint(-6, 6) for _ in range(4))
    right = a * c + b * d
    return (f"Найдите скалярное произведение {tex(f'\\vec a({a};\\ {b})')} и {tex(f'\\vec b({c};\\ {d})')}.",
            options(right, [a * b + c * d, a * d + b * c, -right if right else None, right + 1], r, allow_negative=True), f"{a} · {c} + {b} · {d}.")


@gen("vector-sum", "4.7.3", count=80)
def _(r):
    a, b, c, d = (r.randint(-8, 8) for _ in range(4))
    right = f"({a + c}; {b + d})"
    wrong = [f"({a - c}; {b - d})", f"({a + b}; {c + d})", f"({a * c}; {b * d})"]
    return (f"{tex(f'\\vec a({a};\\ {b}),\\ \\vec b({c};\\ {d})')}. Координаты {tex('\\vec a + \\vec b')}:", [right, *dict.fromkeys(w for w in wrong if w != right)],
            "Складываем соответствующие координаты.")


@gen("volume", "4.9.1", count=120)
def _(r):
    t = r.randint(0, 4)
    a, b, h = r.randint(2, 6), r.randint(2, 6), r.randint(2, 6)
    if t == 0:
        return f"Найдите объём прямоугольного параллелепипеда {a} × {b} × {h}.", options(a * b * h, [a + b + h, 2 * (a * b + b * h + a * h), a * b], r), "V = abc."
    if t == 1:
        return f"Ребро куба {a}. Найдите его объём.", options(a ** 3, [a * a, 6 * a * a, 3 * a], r), "V = a³."
    if t == 2:
        return f"Ребро куба {a}. Найдите площадь его поверхности.", options(6 * a * a, [a ** 3, 4 * a * a, a * a], r), "S = 6a²."
    if t == 3:
        h = 3 * r.randint(1, 4)
        return (f"Объём пирамиды с площадью основания {a * b} и высотой {h}.", options(a * b * h // 3, [a * b * h, a * b * h // 2 if a * b * h % 2 == 0 else None, a * b + h], r),
                "V = ⅓ S h.")
    return f"Радиус основания цилиндра {a}, высота {h}. Найдите объём, делённый на π.", options(a * a * h, [2 * a * h, a * h, a * a * h // 3 if a * a * h % 3 == 0 else None], r), "V = πR²h."


flashcards("stereo-facts", "4.9.4", [
    ("Объём шара радиуса R:", tex("\\dfrac43\\pi R^3"), [tex("4\\pi R^2"), tex("\\pi R^3"), tex("\\dfrac23\\pi R^3")], "V = 4/3 πR³."),
    ("Площадь сферы радиуса R:", tex("4\\pi R^2"), [tex("\\dfrac43\\pi R^3"), tex("2\\pi R^2"), tex("\\pi R^2")], "S = 4πR²."),
    ("Объём конуса:", tex("\\dfrac13\\pi R^2 h"), [tex("\\pi R^2 h"), tex("\\dfrac12\\pi R^2 h"), tex("\\pi R l")], "Треть объёма цилиндра."),
    ("Боковая поверхность цилиндра:", tex("2\\pi R h"), [tex("\\pi R^2 h"), tex("\\pi R h"), tex("2\\pi R^2")], "Развёртка — прямоугольник."),
    ("Боковая поверхность конуса:", tex("\\pi R l"), [tex("2\\pi R l"), tex("\\pi R^2"), tex("\\dfrac13\\pi R l")], "l — образующая."),
    ("Сколько рёбер у куба?", "12", ["8", "6", "24"], "4 сверху, 4 снизу, 4 вертикальных."),
    ("Сколько вершин у куба?", "8", ["6", "12", "4"], "4 сверху и 4 снизу."),
    ("Сколько граней у треугольной призмы?", "5", ["6", "3", "9"], "2 основания и 3 боковые."),
    ("Сколько рёбер у четырёхугольной пирамиды?", "8", ["5", "6", "12"], "4 в основании и 4 боковых."),
    ("Если все размеры тела увеличить в 2 раза, объём увеличится в:", "8 раз", ["2 раза", "4 раза", "6 раз"], "Объём — в k³ раз."),
    ("Если все размеры тела увеличить в 3 раза, площадь поверхности увеличится в:", "9 раз", ["3 раза", "27 раз", "6 раз"], "Площадь — в k² раз."),
    ("Диагональ куба с ребром a:", tex("a\\sqrt3"), [tex("a\\sqrt2"), tex("3a"), tex("2a")], "√(a² + a² + a²)."),
])


flashcards("plane-theorems", "4.6.2", [
    ("Теорема косинусов:", tex("c^2 = a^2 + b^2 - 2ab\\cos\\gamma"), [tex("c^2 = a^2 + b^2 + 2ab\\cos\\gamma"), tex("c^2 = a^2 + b^2"), tex("c = a\\cos\\gamma + b")], "Обобщение теоремы Пифагора."),
    ("Теорема синусов:", tex("\\dfrac{a}{\\sin\\alpha} = 2R"), [tex("\\dfrac{a}{\\sin\\alpha} = R"), tex("a\\sin\\alpha = 2R"), tex("\\dfrac{\\sin\\alpha}{a} = 2R")], "R — радиус описанной окружности."),
    ("Площадь треугольника через две стороны и угол:", tex("\\dfrac12 ab\\sin\\gamma"), [tex("ab\\sin\\gamma"), tex("\\dfrac12 ab\\cos\\gamma"), tex("\\dfrac12 ab")], "S = ½ab·sin γ."),
    ("Площадь треугольника через радиус вписанной окружности:", tex("pr"), [tex("2pr"), tex("\\dfrac{abc}{4r}"), tex("\\pi r^2")], "p — полупериметр."),
    ("Радиус описанной окружности прямоугольного треугольника:", "половина гипотенузы", ["катет", "половина катета", "гипотенуза"], "Центр — середина гипотенузы."),
    ("Сумма углов выпуклого n-угольника:", tex("180^\\circ(n-2)"), [tex("180^\\circ n"), tex("360^\\circ"), tex("90^\\circ(n-2)")], "Делим на n − 2 треугольника."),
    ("Угол правильного шестиугольника:", "120°", ["60°", "108°", "135°"], "720° / 6."),
    ("В четырёхугольник можно вписать окружность, если:", "суммы противоположных сторон равны", ["суммы противоположных углов 180°", "он ромб", "диагонали равны"], "a + c = b + d."),
    ("Около четырёхугольника можно описать окружность, если:", "суммы противоположных углов равны 180°", ["суммы противоположных сторон равны", "диагонали перпендикулярны", "он трапеция"], "α + γ = 180°."),
])


# ------------------------------ 5.7–5.10 прикладные и вероятность ------------------------------

@gen("prob-ops", "5.9.4", count=150, easy=False)
def _(r):
    p1, p2 = r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9]), r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9])
    a, b = F(p1, 10), F(p2, 10)
    if r.random() < 0.5:
        return (f"Независимые события: P(A) = {num(float(a))}, P(B) = {num(float(b))}. Найдите P(A и B).", options(float(a * b), [float(a + b), float((1 - a) * b), float(a * b * 10)], r),
                "Для независимых событий вероятности перемножаются.")
    if a + b > 1:
        a, b = F(p1 % 5 + 1, 10), F(p2 % 4 + 1, 10)
    return (f"Несовместные события: P(A) = {num(float(a))}, P(B) = {num(float(b))}. Найдите P(A или B).", options(float(a + b), [float(a * b), float(abs(a - b)), float(1 - a - b) if a + b != F(1, 2) else 0.0], r),
            "Для несовместных событий вероятности складываются.")


@gen("avg-speed", "5.8.4", count=100, easy=False)
def _(r):
    v1, v2 = r.choice([(40, 60), (30, 60), (60, 90), (20, 30), (36, 45), (10, 15), (60, 120), (45, 90), (70, 105), (24, 40), (12, 24), (30, 45)])
    k = r.choice([1, 2, 3])
    v1, v2 = v1 * 1, v2 * 1
    right = F(2 * v1 * v2, v1 + v2)
    if r.random() < 0.5 or right.denominator != 1:
        t = r.randint(1, 4)
        return (f"{t} ч ехали со скоростью {v1} км/ч и {t} ч — {v2} км/ч. Средняя скорость (км/ч)?",
                options(F(v1 + v2, 2), [right if right != F(v1 + v2, 2) else None, v1 + v2, v2 - v1], r, fmt=lambda x: num(x) if isinstance(x, int) else num(float(x))),
                "Время одинаковое — среднее арифметическое скоростей.")
    return (f"Половину пути ехали {v1} км/ч, половину — {v2} км/ч. Средняя скорость (км/ч)?" + " " * (k - 1),
            options(right, [F(v1 + v2, 2), v1 + v2, v2 - v1], r, fmt=lambda x: num(x) if isinstance(x, int) else num(float(x))),
            "Средняя скорость = весь путь / всё время = 2v₁v₂/(v₁ + v₂).")


@gen("formula-sub", "5.7.1", count=150, easy=False)
def _(r):
    t = r.randint(0, 3)
    if t == 0:
        m, v = r.randint(2, 10), r.choice([2, 4, 6, 10])
        e = m * v * v // 2
        return f"Кинетическая энергия E = mv²/2. Найдите E при m = {m} кг, v = {v} м/с (Дж).", options(e, [m * v * v, m * v // 2, m * v], r), f"{m} · {v * v} / 2 = {e}."
    if t == 1:
        u, i = r.randint(2, 24) * 5, r.choice([2, 4, 5, 10])
        return f"Закон Ома: I = U/R. Найдите R при U = {u} В, I = {i} А (Ом).", options(F(u, i), [u * i, u - i, F(i, u)], r), f"R = U/I = {u}/{i}."
    if t == 2:
        a, t0 = r.randint(1, 5), r.randint(2, 8)
        s = a * t0 * t0 // 2 if a * t0 * t0 % 2 == 0 else None
        if s is None:
            a = 2 * a
            s = a * t0 * t0 // 2
        return f"Путь при равноускоренном движении S = at²/2. Найдите S при a = {a}, t = {t0}.", options(s, [a * t0 * t0, a * t0 // 2 if a * t0 % 2 == 0 else None, a * t0], r), f"{a} · {t0 * t0} / 2."
    c = r.randint(-20, 40)
    return f"F = 1,8C + 32. Сколько градусов Фаренгейта при {num(c)} °C?", options(round(1.8 * c + 32, 1), [round(1.8 * c, 1), round(1.8 * (c + 32), 1), round(c + 32, 1)], r, allow_negative=True), "Подставляем C."


# ------------------------------ профиль: финансы, числа, прогрессии ------------------------------

@gen("bank-k", "5.11.1", count=40, kind="theory")
def _(r):
    p = r.randint(1, 40)
    return (f"Долг каждый год растёт на {p}%. На какое число он умножается за год?",
            options(1 + p / 100, [p / 100, 1 + p / 10, p], r, fmt=num), f"k = 1 + {p}/100.")


@gen("compound", "5.14.1", count=80, easy=False)
def _(r):
    s = r.choice([100, 200, 1000, 10000, 500])
    p = r.choice([10, 20, 50, 100])
    n = 2
    right = s * (100 + p) ** n // 100 ** n
    return (f"Вклад {s} р. под {p}% годовых с капитализацией. Сколько на счёте через 2 года?",
            options(right, [s + 2 * s * p // 100, s * (100 + p) // 100, right + s * p // 100], r), f"{s} · {num((100 + p) / 100)}².")


@gen("last-digit", "1.12.4", count=150, easy=False)
def _(r):
    a = r.choice([2, 3, 4, 7, 8, 9, 12, 13, 17, 19, 22, 23])
    n = r.randint(5, 2026)
    right = pow(a, n, 10)
    return (f"Последняя цифра числа {tex(f'{a}^{{{n}}}')}:", options(right, [a % 10, (a * n) % 10, n % 10], r),
            f"Последние цифры степеней {a % 10} повторяются с периодом; {a}^{n} оканчивается на {right}.")


@gen("divisor-count", "1.13.1", count=120, easy=False)
def _(r):
    p, q = r.sample([2, 3, 5, 7], 2)
    a, b = r.randint(1, 4), r.randint(1, 3)
    n = p ** a * q ** b
    right = (a + 1) * (b + 1)
    return f"Сколько натуральных делителей у числа {n}?", options(right, [a * b, a + b + 2, right - 1, a + b], r), f"{n} = {p}^{a} · {q}^{b}, делителей ({a} + 1)({b} + 1)."


@gen("ap-sum", "1.15.4", count=150, easy=False)
def _(r):
    a1, d, n = r.randint(-5, 10), r.randint(1, 6), r.randint(4, 12)
    an = a1 + (n - 1) * d
    if r.random() < 0.5:
        return f"Арифметическая прогрессия: a₁ = {num(a1)}, d = {d}. Найдите a{n if n < 10 else n}.".replace(f"a{n}", f"a<sub>{n}</sub>"), options(an, [a1 + n * d, a1 * n * d, an - d], r, allow_negative=True), "aₙ = a₁ + (n − 1)d."
    s = (a1 + an) * n // 2
    return (f"Сумма первых {n} членов прогрессии с a₁ = {num(a1)} и a<sub>{n}</sub> = {num(an)}:", options(s, [(a1 + an) * n, a1 + an, s + an], r, allow_negative=True),
            "Sₙ = (a₁ + aₙ)/2 · n.")


@gen("gp-term", "5.11.2", count=100, easy=False)
def _(r):
    b1, q, n = r.randint(1, 5), r.choice([2, 3, -2, 10]), r.randint(3, 6)
    bn = b1 * q ** (n - 1)
    return (f"Геометрическая прогрессия: b₁ = {b1}, q = {num(q)}. Найдите b<sub>{n}</sub>.", options(bn, [b1 * q ** n, b1 * q * (n - 1), -bn], r, allow_negative=True),
            "bₙ = b₁ · qⁿ⁻¹.")


@gen("mod-arith", "1.12.2", count=150, easy=False)
def _(r):
    m = r.randint(3, 9)
    a, b = r.randint(10, 99), r.randint(10, 99)
    op = r.choice(["+", "·"])
    right = (a + b) % m if op == "+" else (a * b) % m
    return (f"Остаток от деления {a} {op} {b} на {m}?", options(right, [(right + 1) % m, (a % m) * (b % m) if op == "+" else (a % m) + (b % m), (a + b) // m if op == "+" else None], r),
            f"{a} ≡ {a % m}, {b} ≡ {b % m} (mod {m}).")


@gen("log-ineq", "2.15.2", count=80, easy=False)
def _(r):
    a = r.choice([2, 3, 5])
    b = r.randint(1, 4)
    v = a ** b
    if r.random() < 0.5:
        return (f"Решите неравенство {tex(f'\\log_{{{a}}} x > {b}')}.", [tex(f"x > {v}"), tex(f"0 < x < {v}"), tex(f"x > {b * a}"), tex(f"x < {v}")],
                f"Основание {a} > 1: x > {a}^{b}.")
    return (f"Решите неравенство {tex(f'{a}^x \\le {v}')}.", [tex(f"x \\le {b}"), tex(f"x \\ge {b}"), tex(f"x \\le {v}"), tex(f"0 < x \\le {b}")],
            f"{v} = {a}^{b}, функция возрастает.")


@gen("parity", "1.15.3", count=10, kind="theory")
def _(r):
    facts = [("Сумма двух нечётных чисел:", "чётна", ["нечётна", "может быть любой", "делится на 4"]),
             ("Произведение чётного и нечётного:", "чётно", ["нечётно", "может быть любым", "делится на 4"]),
             ("Сумма чётного и нечётного:", "нечётна", ["чётна", "может быть любой", "делится на 3"]),
             ("Квадрат нечётного числа при делении на 4 даёт остаток:", "1", ["3", "0", "2"]),
             ("Квадрат целого числа при делении на 3 даёт остаток:", "0 или 1", ["только 0", "0, 1 или 2", "1 или 2"]),
             ("Произведение двух последовательных целых чисел:", "чётно", ["нечётно", "делится на 3", "квадрат"]),
             ("Произведение трёх последовательных целых чисел делится на:", "6", ["4", "9", "5"]),
             ("Число делится на 6, если делится:", "на 2 и на 3", ["на 2 или на 3", "на 3 дважды", "на 12"]),
             ("Сумма цифр числа даёт тот же остаток при делении на 9, что и:", "само число", ["последняя цифра", "первая цифра", "число цифр"]),
             ("Сколько натуральных чисел от 1 до 100 делятся на 7?", "14", ["15", "13", "7"])]
    q, a, w = r.choice(facts)
    return q, [a, *w], "Свойство чётности и делимости."


# ====================================== ЕГЭ 2027: № 6 и № 17 ======================================

@gen("rv-expect", "5.15.2", count=80)
def _(r):
    a, b = r.sample([-5, -2, 0, 1, 2, 3, 5, 10, 20, 50], 2)
    p = r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9]) / 10
    right = round(a * p + b * (1 - p), 4)
    return (f"X принимает значения {num(a)} и {num(b)} с вероятностями {num(p)} и {num(round(1 - p, 2))}. E(X) = ?",
            options(right, [round((a + b) / 2, 4), round(a * (1 - p) + b * p, 4), round(a + b, 4)], r, allow_negative=True),
            "Сумма произведений значений на их вероятности.")


@gen("rv-var-linear", "5.15.3", count=60)
def _(r):
    d = r.randint(1, 12)
    a = r.choice([-3, -2, 2, 3, 4])
    b = r.randint(-5, 5)
    sign = "+" if b >= 0 else "−"
    return (f"D(X) = {d}. Найдите D({a}X {sign} {abs(b)}).",
            options(a * a * d, [a * d, a * d + b, abs(a) * d], r),
            "Сдвиг не меняет дисперсию, множитель выносится в квадрате.")


@gen("rv-binom", "5.15.4", count=60)
def _(r):
    n = r.choice([10, 20, 25, 40, 50, 100])
    p = r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9]) / 10
    if r.random() < 0.5:
        return (f"{n} независимых испытаний, вероятность успеха {num(p)}. Ожидание числа успехов?",
                options(round(n * p, 4), [round(n * (1 - p), 4), round(n * p * (1 - p), 4), round(p, 4)], r), "E = np.")
    return (f"{n} независимых испытаний, вероятность успеха {num(p)}. Дисперсия числа успехов?",
            options(round(n * p * (1 - p), 4), [round(n * p, 4), round(n * (1 - p), 4), round(p * (1 - p), 4)], r), "D = np(1 − p).")


@gen("rv-uniform", "5.15.5", count=60)
def _(r):
    length = r.choice([10, 12, 15, 20, 30, 40, 60])
    t = r.randint(1, length - 1)
    right = round(t / length, 4)
    return (f"Автобус ходит каждые {length} мин. Вероятность ждать меньше {t} мин?",
            options(right, [round(1 - right, 4), round(t / 60, 4), round(1 / length, 4)], r),
            f"Равномерное распределение: {t}/{length}.")


@gen("model-fence", "3.14.1", count=40)
def _(r):
    length = r.choice([40, 60, 80, 100, 120, 160, 200])
    return (f"Участок у стены огораживают {length} м сетки (три стороны). Наибольшая площадь, м²?",
            options(length * length // 8, [length * length // 4, length * length // 16, length * length // 9], r),
            f"S(x) = x({length} − 2x), максимум при x = {length // 4}.")


@gen("model-generator", "3.14.2", count=40)
def _(r):
    e = r.choice([10, 20, 30, 40, 50, 60, 100])
    rr = r.choice([1, 2, 4, 5])
    right = e * e / (4 * rr)
    return (f"Генератор: ЭДС {e} В, внутреннее сопротивление {rr} Ом. Наибольшая мощность в нагрузке, Вт?",
            options(right, [e * e / rr, e * e / (2 * rr), e * e / 4], r),
            "Максимум при R = r: P = ε²/(4r).")


@gen("model-box", "3.14.3", count=30)
def _(r):
    a = r.choice([6, 12, 18, 24, 30, 36, 48, 60])
    return (f"Из квадратного листа {a} × {a} делают открытую коробку. Сторона вырезаемых квадратов при наибольшем объёме?",
            options(a // 6, [a // 4, a // 3, a // 2], r),
            "V′ = (a − 2x)(a − 6x), максимум при x = a/6.")
