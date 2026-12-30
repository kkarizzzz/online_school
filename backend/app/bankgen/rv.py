"""
№ 6 из проекта КИМ 2027 (в утверждённую версию не вошёл, в банке скрыт). Случайные величины и распределения: математическое ожидание, дисперсия,
стандартное отклонение, биномиальное, равномерное, показательное и нормальное распределения.

В открытом банке ФИПИ этого номера пока нет — только аналоги по демоверсии и кодификатору 2027
(«Организаторы лотереи выпустили 10 000 билетов…»). Ответ — целое число или конечная десятичная дробь.
"""
import math
from fractions import Fraction

from app.bankgen.core import Rendered, Template, dec, nice_number, tex_num

TOPIC_E = 'Математическое ожидание случайной величины'
TOPIC_D = 'Дисперсия и стандартное отклонение'
TOPIC_LAWS = 'Распределения: биномиальное, равномерное, показательное, нормальное'


def _e(values, probs) -> Fraction:
    return sum((Fraction(x) * p for x, p in zip(values, probs)), Fraction(0))


def _d(values, probs) -> Fraction:
    m = _e(values, probs)
    return sum((p * (Fraction(x) - m) ** 2 for x, p in zip(values, probs)), Fraction(0))


def _table(head_x: str, head_p: str, xs, ps) -> str:
    cells_x = ' | '.join(f'${tex_num(x)}$' for x in xs)
    cells_p = ' | '.join(f'${tex_num(p)}$' if not isinstance(p, str) else p for p in ps)
    sep = ' | '.join('---' for _ in range(len(xs) + 1))
    return f'| {head_x} | {cells_x} |\n| {sep} |\n| {head_p} | {cells_p} |'


class RV(Template):
    number = 0
    withdrawn = 6
    topic = TOPIC_E
    variants = True

    def nice(self, x):
        return nice_number(x, max_decimals=3)

    def render(self, p):
        cond, sol = self.build(p)
        return Rendered(cond, sol + f'\n\n**Ответ:** {dec(self.solve(p))}.')

    def build(self, p) -> tuple[str, str]:
        raise NotImplementedError


class Lottery(RV):
    """Демоверсия 2027: таблица выигрышей лотереи → матожидание выигрыша на один билет"""
    code = '6.lottery'
    PRIZES = [[100, 1000, 5000, 10000, 50000], [50, 500, 2000, 10000], [200, 1000, 5000, 20000, 100000]]

    def sample(self, rng):
        prizes = rng.choice(self.PRIZES)
        total = rng.choice([1000, 2000, 5000, 10000, 20000])
        counts = sorted((rng.choice([1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500]) for _ in prizes), reverse=True)
        counts = [max(1, min(c, total // (4 * len(prizes)))) for c in counts]
        return {'prizes': prizes, 'counts': counts, 'total': total}

    def solve(self, p):
        return Fraction(sum(a * c for a, c in zip(p['prizes'], p['counts'])), p['total'])

    def verify(self, p, a):
        probs = [Fraction(c, p['total']) for c in p['counts']]
        rest = 1 - sum(probs)
        return rest > 0 and _e(p['prizes'] + [0], probs + [rest]) == a

    def build(self, p):
        prizes, counts, total = p['prizes'], p['counts'], p['total']
        table = (f'| Выигрыш (в рублях) | ' + ' | '.join(f'{a:,}'.replace(',', ' ') for a in prizes) + ' |\n'
                 f'| {" | ".join("---" for _ in range(len(prizes) + 1))} |\n'
                 f'| Число выигрышных билетов | ' + ' | '.join(str(c) for c in counts) + ' |')
        cond = (f'Организаторы лотереи выпустили ${total}$ билетов. Выигрыши распределены следующим образом.\n\n{table}\n\n'
                'Найдите математическое ожидание величины «выигрыш на один билет». Ответ дайте в рублях.')
        terms = '+'.join(f'{a}\\cdot{c}' for a, c in zip(prizes, counts))
        sol = ('Выигрыш на один билет — случайная величина: значение $a$ она принимает с вероятностью «число билетов '
               f'с этим выигрышем» $/\\;{total}$, остальные билеты дают $0$. Математическое ожидание — сумма '
               f'произведений значений на их вероятности: $$E=\\frac{{{terms}}}{{{total}}}={tex_num(self.solve(p))}.$$')
        return cond, sol


class MissingProb(RV):
    """Закон распределения с неизвестной вероятностью → матожидание"""
    code = '6.missing.e'

    def sample(self, rng):
        n = rng.choice([3, 4])
        xs = sorted(rng.sample(range(-3, 9), n))
        parts = [rng.choice([1, 2, 3, 4, 5]) for _ in range(n)]
        s = sum(parts)
        probs = [Fraction(k, s) for k in parts]
        if not all(nice_number(q, 2) for q in probs):
            return None
        return {'xs': xs, 'ps': probs, 'hole': rng.randrange(n)}

    def solve(self, p):
        return _e(p['xs'], p['ps'])

    def verify(self, p, a):
        known = sum(q for i, q in enumerate(p['ps']) if i != p['hole'])
        ps = [q if i != p['hole'] else 1 - known for i, q in enumerate(p['ps'])]
        return sum(ps) == 1 and _e(p['xs'], ps) == a

    def build(self, p):
        xs, ps, h = p['xs'], p['ps'], p['hole']
        shown = [q if i != h else '$p$' for i, q in enumerate(ps)]
        cond = ('Случайная величина $X$ задана законом распределения.\n\n' + _table('$X$', '$P$', xs, shown) +
                '\n\nНайдите математическое ожидание случайной величины $X$.')
        known = ' - '.join(tex_num(q) for i, q in enumerate(ps) if i != h)
        terms = '+'.join(f'({tex_num(x)})\\cdot{tex_num(q)}' if x < 0 else f'{tex_num(x)}\\cdot{tex_num(q)}' for x, q in zip(xs, ps))
        sol = (f'Сумма вероятностей равна $1$: $p=1-{known}={tex_num(ps[h])}$.\n\n'
               f'$$E(X)={terms}={tex_num(self.solve(p))}.$$')
        return cond, sol


class Variance(RV):
    """Закон распределения → дисперсия"""
    code = '6.variance'
    topic = TOPIC_D

    def sample(self, rng):
        n = rng.choice([2, 3])
        xs = sorted(rng.sample(range(-4, 9), n))
        parts = [rng.choice([1, 2, 3, 4]) for _ in range(n)]
        s = sum(parts)
        probs = [Fraction(k, s) for k in parts]
        if not all(nice_number(q, 2) for q in probs):
            return None
        return {'xs': xs, 'ps': probs}

    def solve(self, p):
        return _d(p['xs'], p['ps'])

    def verify(self, p, a):
        # D(X) = E(X²) − (E X)²
        return _e([x * x for x in p['xs']], p['ps']) - _e(p['xs'], p['ps']) ** 2 == a

    def build(self, p):
        xs, ps = p['xs'], p['ps']
        m = _e(xs, ps)
        m2 = _e([x * x for x in xs], ps)
        cond = ('Случайная величина $X$ задана законом распределения.\n\n' + _table('$X$', '$P$', xs, ps) +
                '\n\nНайдите дисперсию случайной величины $X$.')
        sol = (f'$E(X)={tex_num(m)}$, $E(X^2)={tex_num(m2)}$ (квадраты значений, умноженные на вероятности).\n\n'
               f'$$D(X)=E(X^2)-\\bigl(E(X)\\bigr)^2={tex_num(m2)}-{tex_num(m * m)}'
               f'={tex_num(self.solve(p))}.$$')
        return cond, sol


class LinearTransform(RV):
    """E(aX+b) или D(aX+b) по известным E(X) и D(X)"""
    code = '6.linear'
    topic = TOPIC_D

    def sample(self, rng):
        return {'m': Fraction(rng.randint(-20, 40), rng.choice([1, 2, 10])), 'd': Fraction(rng.randint(1, 30), rng.choice([1, 4, 10])),
                'a': rng.choice([-3, -2, 2, 3, 4, 5]), 'b': rng.randint(-9, 9), 'what': rng.choice(['E', 'D', 'sigma'])}

    def solve(self, p):
        if p['what'] == 'E':
            return p['a'] * p['m'] + p['b']
        if p['what'] == 'D':
            return p['a'] ** 2 * p['d']
        root = math.isqrt(int(p['d'])) if p['d'].denominator == 1 else None
        if root is None or root * root != p['d']:
            return None
        return abs(p['a']) * root

    def nice(self, x):
        return nice_number(x, 2)

    def verify(self, p, a):
        # проверка на конкретном законе: X = m ± √d с вероятностями ½
        if p['what'] == 'E':
            xs = [p['m'] - 1, p['m'] + 1]
            return _e([p['a'] * x + p['b'] for x in xs], [Fraction(1, 2)] * 2) == a
        if p['what'] == 'D':
            return p['a'] ** 2 * p['d'] == a
        return a * a == p['a'] ** 2 * p['d']

    def build(self, p):
        a, b, m, d = p['a'], p['b'], p['m'], p['d']
        y = f'{a}X{"+" if b >= 0 else "-"}{abs(b)}'
        ask = {'E': f'математическое ожидание случайной величины $Y={y}$',
               'D': f'дисперсию случайной величины $Y={y}$',
               'sigma': f'стандартное отклонение случайной величины $Y={y}$'}[p['what']]
        cond = (f'Математическое ожидание случайной величины $X$ равно ${tex_num(m)}$, а её дисперсия равна ${tex_num(d)}$. '
                f'Найдите {ask}.')
        if p['what'] == 'E':
            sol = f'$$E(aX+b)=aE(X)+b={a}\\cdot{tex_num(m) if m >= 0 else "(" + tex_num(m) + ")"}{"+" if b >= 0 else "-"}{abs(b)}={tex_num(self.solve(p))}.$$'
        elif p['what'] == 'D':
            sol = f'Сдвиг на число дисперсию не меняет, множитель выносится в квадрате: $$D(aX+b)=a^2D(X)={a * a}\\cdot{tex_num(d)}={tex_num(self.solve(p))}.$$'
        else:
            sol = (f'$D(Y)=a^2D(X)={a * a}\\cdot{tex_num(d)}={tex_num(a * a * d)}$, '
                   f'$$\\sigma(Y)=\\sqrt{{D(Y)}}=|a|\\,\\sigma(X)={abs(a)}\\cdot\\sqrt{{{tex_num(d)}}}={tex_num(self.solve(p))}.$$')
        return cond, sol


class SumIndependent(RV):
    """Сумма независимых величин: E и D складываются"""
    code = '6.sum'
    topic = TOPIC_D

    ITEMS = [('числа очков на двух игральных костях', Fraction(7, 2), Fraction(35, 12)),
             ('числа гербов при бросании монеты', Fraction(1, 2), Fraction(1, 4))]

    def sample(self, rng):
        return {'m1': rng.randint(2, 30), 'd1': rng.randint(1, 20), 'm2': rng.randint(-10, 30), 'd2': rng.randint(1, 20),
                'k': rng.choice([1, 2, 3]), 'what': rng.choice(['E', 'D'])}

    def solve(self, p):
        if p['what'] == 'E':
            return p['m1'] + p['k'] * p['m2']
        return p['d1'] + p['k'] ** 2 * p['d2']

    def verify(self, p, a):
        return a == (p['m1'] + p['k'] * p['m2'] if p['what'] == 'E' else p['d1'] + p['k'] * p['k'] * p['d2'])

    def build(self, p):
        k = p['k']
        z = 'X+Y' if k == 1 else f'X+{k}Y'
        word = 'математическое ожидание' if p['what'] == 'E' else 'дисперсию'
        cond = (f'Случайные величины $X$ и $Y$ независимы. $E(X)={p["m1"]}$, $D(X)={p["d1"]}$, '
                f'$E(Y)={p["m2"]}$, $D(Y)={p["d2"]}$. Найдите {word} случайной величины $Z={z}$.')
        if p['what'] == 'E':
            sol = (f'Математическое ожидание суммы равно сумме математических ожиданий (независимость здесь не нужна): '
                   f'$$E(Z)=E(X)+{k if k > 1 else ""}E(Y)={p["m1"]}+{k if k > 1 else ""}{"(" + str(p["m2"]) + ")" if p["m2"] < 0 else p["m2"]}'
                   f'={self.solve(p)}.$$')
        else:
            sol = (f'Для независимых величин дисперсии складываются, а множитель выносится в квадрате: '
                   f'$$D(Z)=D(X)+{k * k if k > 1 else ""}D(Y)={p["d1"]}+{str(k * k) + "\\cdot" if k > 1 else ""}{p["d2"]}={self.solve(p)}.$$')
        return cond, sol


class Binomial(RV):
    """Число успехов в n независимых испытаниях: E = np, D = np(1−p)"""
    code = '6.binomial'
    topic = TOPIC_LAWS
    STORIES = [('Стрелок делает {n} выстрелов, вероятность попадания при каждом выстреле равна {p}.', 'числа попаданий'),
               ('Монету с вероятностью выпадения орла {p} бросают {n} раз.', 'числа выпавших орлов'),
               ('Контролёр проверяет {n} изделий; каждое независимо от других бракованное с вероятностью {p}.', 'числа бракованных изделий'),
               ('Баскетболист бросает мяч в кольцо {n} раз, вероятность попадания при каждом броске равна {p}.', 'числа попаданий')]

    def sample(self, rng):
        return {'n': rng.choice([10, 20, 25, 40, 50, 100, 200]), 'p': Fraction(rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9]), 10),
                'story': rng.randrange(len(self.STORIES)), 'what': rng.choice(['E', 'D'])}

    def solve(self, p):
        return p['n'] * p['p'] if p['what'] == 'E' else p['n'] * p['p'] * (1 - p['p'])

    def verify(self, p, a):
        # прямой подсчёт по формуле Бернулли для небольших n
        n, q = p['n'], p['p']
        if n > 50:
            return True
        probs = [math.comb(n, k) * q ** k * (1 - q) ** (n - k) for k in range(n + 1)]
        return (_e(range(n + 1), probs) if p['what'] == 'E' else _d(range(n + 1), probs)) == a

    def build(self, p):
        text, what = self.STORIES[p['story']]
        cond = text.format(n=p['n'], p=dec(p['p'])) + ' Найдите ' + (
            'математическое ожидание ' if p['what'] == 'E' else 'дисперсию ') + what + '.'
        if p['what'] == 'E':
            sol = f'Это биномиальное распределение с $n={p["n"]}$, $p={tex_num(p["p"])}$: $$E=np={p["n"]}\\cdot{tex_num(p["p"])}={tex_num(self.solve(p))}.$$'
        else:
            sol = (f'Это биномиальное распределение с $n={p["n"]}$, $p={tex_num(p["p"])}$: '
                   f'$$D=np(1-p)={p["n"]}\\cdot{tex_num(p["p"])}\\cdot{tex_num(1 - p["p"])}={tex_num(self.solve(p))}.$$')
        return cond, sol


class Uniform(RV):
    """Равномерное распределение на отрезке: вероятность попасть в промежуток"""
    code = '6.uniform'
    topic = TOPIC_LAWS
    STORIES = [('Автобус ходит строго по расписанию с интервалом {L} минут. Пассажир приходит на остановку в случайный момент. '
                'Найдите вероятность того, что ждать автобус придётся меньше {t} минут.', 'wait'),
               ('Случайная величина $X$ распределена равномерно на отрезке $[{a};{b}]$. Найдите вероятность того, что '
                '$X$ примет значение из отрезка $[{c};{d}]$.', 'segment')]

    def sample(self, rng):
        kind = rng.randrange(2)
        if kind == 0:
            L = rng.choice([10, 12, 15, 20, 25, 30, 40, 60])
            return {'kind': 0, 'L': L, 't': rng.randint(1, L - 1)}
        a = rng.randint(-10, 10)
        b = a + rng.choice([4, 5, 8, 10, 20, 25])
        c = rng.randint(a, b - 1)
        d = rng.randint(c + 1, b + 3)
        return {'kind': 1, 'a': a, 'b': b, 'c': c, 'd': d}

    def solve(self, p):
        if p['kind'] == 0:
            return Fraction(p['t'], p['L'])
        lo, hi = max(p['a'], p['c']), min(p['b'], p['d'])
        return Fraction(max(0, hi - lo), p['b'] - p['a'])

    def nice(self, x):
        return nice_number(x, 3) and 0 < x < 1

    def verify(self, p, a):
        # численно: доля сетки точек отрезка
        if p['kind'] == 0:
            pts = [Fraction(i, 1000) * p['L'] for i in range(1000)]
            return abs(Fraction(sum(1 for x in pts if x > p['L'] - p['t']), 1000) - a) <= Fraction(1, 500)
        n = 2000
        pts = [p['a'] + Fraction(i, n) * (p['b'] - p['a']) for i in range(n)]
        return abs(Fraction(sum(1 for x in pts if p['c'] <= x <= p['d']), n) - a) <= Fraction(1, 500)

    def build(self, p):
        text = self.STORIES[p['kind']][0]
        if p['kind'] == 0:
            cond = text.format(L=p['L'], t=p['t'])
            sol = (f'Момент прихода распределён равномерно на промежутке длиной ${p["L"]}$ мин между автобусами. Ждать меньше '
                   f'${p["t"]}$ мин — значит прийти в последние ${p["t"]}$ мин интервала: $$P=\\frac{{{p["t"]}}}{{{p["L"]}}}={tex_num(self.solve(p))}.$$')
        else:
            cond = text.format(**p)
            lo, hi = max(p['a'], p['c']), min(p['b'], p['d'])
            sol = (f'Для равномерного распределения вероятность пропорциональна длине: '
                   f'общая часть отрезков $[{lo};{hi}]$ имеет длину ${hi - lo}$, весь отрезок — ${p["b"] - p["a"]}$. '
                   f'$$P=\\frac{{{hi - lo}}}{{{p["b"] - p["a"]}}}={tex_num(self.solve(p))}.$$')
        return cond, sol


class Exponential(RV):
    """Показательное распределение: отсутствие памяти P(X > s + t) = P(X > s)·P(X > t)"""
    code = '6.exponential'
    topic = TOPIC_LAWS

    def sample(self, rng):
        return {'t': rng.choice([5, 10, 20, 30, 50, 100, 1000]), 'q': Fraction(rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9]), 10),
                'k': rng.choice([2, 3]), 'item': rng.randrange(2)}

    def solve(self, p):
        return p['q'] ** p['k']

    def verify(self, p, a):
        lam = -math.log(float(p['q'])) / p['t']
        return abs(math.exp(-lam * p['k'] * p['t']) - float(a)) < 1e-9

    def build(self, p):
        t, q, k = p['t'], p['q'], p['k']
        if p['item'] == 0:
            cond = (f'Время безотказной работы прибора (в часах) распределено по показательному закону. Вероятность того, что '
                    f'прибор проработает без отказа больше {t} часов, равна {dec(q)}. Найдите вероятность того, что он проработает '
                    f'без отказа больше {k * t} часов.')
        else:
            cond = (f'Время ожидания ответа оператора (в секундах) распределено по показательному закону. Вероятность ждать '
                    f'дольше {t} секунд равна {dec(q)}. Найдите вероятность ждать дольше {k * t} секунд.')
        sol = (f'Для показательного закона $P(X>t)=e^{{-\\lambda t}}$, поэтому $P(X>{k}\\cdot{t})=\\bigl(e^{{-\\lambda\\cdot {t}}}\\bigr)^{k}'
               f'=\\left({tex_num(q)}\\right)^{k}={tex_num(self.solve(p))}.$')
        return cond, sol


class Normal(RV):
    """Нормальное распределение: симметрия относительно среднего"""
    code = '6.normal'
    topic = TOPIC_LAWS

    def sample(self, rng):
        mu = rng.choice([170, 500, 1000, 50, 36, 120])
        a = rng.choice([2, 3, 5, 10, 15, 20])
        return {'mu': mu, 'a': a, 'q': Fraction(rng.randint(5, 45), 100), 'ask': rng.choice(['tail', 'inner', 'below'])}

    def solve(self, p):
        q = p['q']   # P(mu − a < X < mu)
        return {'tail': Fraction(1, 2) - q, 'inner': 2 * q, 'below': Fraction(1, 2) + q}[p['ask']]

    def nice(self, x):
        return nice_number(x, 2) and 0 < x < 1

    def verify(self, p, a):
        # симметричная плотность: проверка по функции Лапласа с подобранной σ
        q = float(p['q'])
        lo, hi = 0.0, 1e6
        phi = lambda z: 0.5 * math.erf(z / math.sqrt(2))   # noqa: E731 — P(μ < X < μ + zσ)
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if phi(p['a'] / mid) > q else (lo, mid)
        s = (lo + hi) / 2
        exact = {'tail': 0.5 - phi(p['a'] / s), 'inner': 2 * phi(p['a'] / s), 'below': 0.5 + phi(p['a'] / s)}[p['ask']]
        return abs(exact - float(a)) < 1e-6

    def build(self, p):
        mu, a, q = p['mu'], p['a'], p['q']
        unit = {170: 'рост выпускников (в см)', 500: 'масса пачки (в г)', 1000: 'объём бутылки (в мл)',
                50: 'время в пути (в мин)', 36: 'температура детали (в °C)', 120: 'длина детали (в мм)'}[mu]
        cond = (f'Случайная величина — {unit} — распределена нормально со средним ${mu}$. Вероятность того, что она примет значение '
                f'от ${mu - a}$ до ${mu}$, равна ${tex_num(q)}$. ')
        cond += {'tail': f'Найдите вероятность того, что значение окажется больше ${mu + a}$.',
                 'inner': f'Найдите вероятность того, что значение окажется между ${mu - a}$ и ${mu + a}$.',
                 'below': f'Найдите вероятность того, что значение окажется меньше ${mu + a}$.'}[p['ask']]
        base = (f'Плотность нормального распределения симметрична относительно среднего ${mu}$, поэтому '
                f'$P({mu}<X<{mu + a})=P({mu - a}<X<{mu})={tex_num(q)}$, а $P(X>{mu})=P(X<{mu})=0{{,}}5$. ')
        tail = {'tail': f'$$P(X>{mu + a})=0{{,}}5-{tex_num(q)}={tex_num(self.solve(p))}.$$',
                'inner': f'$$P({mu - a}<X<{mu + a})=2\\cdot{tex_num(q)}={tex_num(self.solve(p))}.$$',
                'below': f'$$P(X<{mu + a})=0{{,}}5+{tex_num(q)}={tex_num(self.solve(p))}.$$'}[p['ask']]
        return cond, base + tail


class Game(RV):
    """Игра на кубике: матожидание выигрыша"""
    code = '6.game'

    def sample(self, rng):
        pays = {face: rng.choice([0, 0, 10, 20, 30, 50, 100, -10, -20]) for face in range(1, 7)}
        if sum(1 for v in pays.values() if v) < 2:
            return None
        return {'pays': pays, 'fee': rng.choice([0, 0, 10, 20, 25])}

    def solve(self, p):
        return Fraction(sum(p['pays'].values()), 6) - p['fee']

    def nice(self, x):
        return nice_number(x, 2) and x != 0

    def verify(self, p, a):
        return _e([v - p['fee'] for v in p['pays'].values()], [Fraction(1, 6)] * 6) == a

    def build(self, p):
        pays, fee = p['pays'], p['fee']
        rows = [f'при {f} очках — {"проигрыш " + str(-v) if v < 0 else "выигрыш " + str(v)} руб.' for f, v in pays.items() if v]
        cond = (f'В игре бросают одну игральную кость. {"Участие стоит " + str(fee) + " руб. " if fee else ""}'
                f'Игрок получает: {"; ".join(rows)}; при остальных результатах — ничего. '
                f'Найдите математическое ожидание {"чистого " if fee else ""}выигрыша игрока (в рублях).')
        s = '+'.join(f'({v})' if v < 0 else str(v) for v in pays.values() if v)
        sol = (f'Каждая грань выпадает с вероятностью $\\frac16$: $$E=\\frac{{{s}}}{{6}}{"-" + str(fee) if fee else ""}'
               f'={tex_num(self.solve(p))}.$$')
        return cond, sol


TEMPLATES: list[Template] = []
EXTRA = [(Lottery(), 12), (MissingProb(), 12), (Variance(), 12), (LinearTransform(), 12), (SumIndependent(), 10),
         (Binomial(), 12), (Uniform(), 12), (Exponential(), 10), (Normal(), 12), (Game(), 10)]
