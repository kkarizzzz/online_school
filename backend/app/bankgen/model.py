"""
№ 17 из проекта КИМ 2027 (в утверждённую версию не вошёл, в банке скрыт). Математическое моделирование: составить модель по условию (часто из физики или экономики),
исследовать её с помощью производной и интерпретировать результат. Развёрнутый ответ, 2 балла.

В открытом банке ФИПИ номера нет — аналоги по демоверсии 2027 (генератор и закон Джоуля — Ленца,
резонанс при качке корабля) и по типовым задачам на оптимизацию.
Каждое решение оформлено как в критериях: модель → производная → знаки → наибольшее/наименьшее значение.
"""
import math
from fractions import Fraction

from app.bankgen.core import Rendered, Template, dec, nice_number, tex_num

TOPIC_PHYS = 'Модели из физики'
TOPIC_GEOM = 'Оптимизация размеров'
TOPIC_ECON = 'Модели из экономики'


def _argmax(f, lo: float, hi: float, steps: int = 20000) -> float:
    """Точка наибольшего значения на сетке — независимая проверка ответа"""
    best_x, best = lo, f(lo)
    for i in range(1, steps + 1):
        x = lo + (hi - lo) * i / steps
        v = f(x)
        if v > best:
            best_x, best = x, v
    return best_x


class Model(Template):
    number = 0
    withdrawn = 17
    detailed = True
    difficulty = 2

    def nice(self, x):
        return nice_number(x, 2)

    def render(self, p):
        cond, sol = self.build(p)
        return Rendered(cond, sol + f'\n\n**Ответ:** {self.answer_text(p)}.')

    def answer_text(self, p) -> str:
        return dec(self.solve(p))

    def build(self, p) -> tuple[str, str]:
        raise NotImplementedError


class Generator(Model):
    """Демоверсия 2027: наибольшая мощность в нагрузке P = ε²R/(r+R)², максимум при R = r"""
    code = '17.generator'
    topic = TOPIC_PHYS

    def sample(self, rng):
        return {'e': rng.choice([10, 12, 20, 24, 30, 36, 40, 48, 50, 60, 100, 120]), 'r': Fraction(rng.choice([1, 2, 4, 5, 10]), rng.choice([1, 2])),
                'ask': rng.choice(['P', 'R'])}

    def solve(self, p):
        return p['r'] if p['ask'] == 'R' else Fraction(p['e'] ** 2) / (4 * p['r'])

    def answer_text(self, p):
        return dec(self.solve(p)) + (' Ом' if p['ask'] == 'R' else ' Вт')

    def verify(self, p, a):
        e, r = p['e'], float(p['r'])
        f = lambda R: e * e * R / (r + R) ** 2   # noqa: E731
        x = _argmax(f, 0, 20 * r)
        return abs((x if p['ask'] == 'R' else f(x)) - float(a)) < 1e-2 * max(1, float(a))

    def build(self, p):
        e, r = p['e'], tex_num(p['r'])
        ask = ('Какова максимальная тепловая мощность $P$ (в ваттах), которая может быть выделена нагрузкой?' if p['ask'] == 'P'
               else 'При каком сопротивлении нагрузки $R$ (в омах) в ней выделяется наибольшая тепловая мощность?')
        cond = (f'На заводе имеется генератор с ЭДС $\\varepsilon={e}$ В и внутренним сопротивлением $r={r}$ Ом. '
                'Инженер подключает к генератору нагрузку, используя реостат, чтобы установить сопротивление нагрузки $R$ (в омах). '
                'Сила тока в цепи (в амперах) определяется законом Ома: $I=\\dfrac{\\varepsilon}{r+R}$. Тепловая мощность (в ваттах), '
                'выделяемая в нагрузке, рассчитывается по формуле Джоуля — Ленца: $P=I^2R$. ' + ask)
        sol = (f'Выразим мощность через сопротивление нагрузки: $$P(R)=\\frac{{\\varepsilon^2R}}{{(r+R)^2}}=\\frac{{{e * e}R}}{{(R+{r})^2}},\\quad R\\ge0.$$'
               f'Производная: $$P\'(R)={e * e}\\cdot\\frac{{(R+{r})^2-2R(R+{r})}}{{(R+{r})^4}}={e * e}\\cdot\\frac{{{r}-R}}{{(R+{r})^3}}.$$'
               f'При $0\\le R<{r}$ производная положительна, при $R>{r}$ — отрицательна: функция возрастает на $[0;{r}]$ и убывает на $[{r};+\\infty)$. '
               f'Значит, наибольшая мощность выделяется при $R=r={r}$ Ом и равна $$P({r})=\\frac{{{e * e}\\cdot{r}}}{{(2\\cdot{r})^2}}=\\frac{{\\varepsilon^2}}{{4r}}='
               f'{tex_num(Fraction(e * e) / (4 * p["r"]))}\\text{{ Вт}}.$$')
        return cond, sol


class Resonance(Model):
    """Резонанс (по мотивам задачи о качке корабля): A = F/√((ω₀²−ω²)²+γ²ω²) наибольшая при ω² = ω₀² − γ²/2"""
    code = '17.resonance'
    topic = TOPIC_PHYS
    difficulty = 3

    def sample(self, rng):
        k = rng.randint(2, 12)            # искомая частота
        m = rng.randint(1, 30)            # γ² = 2m
        return {'w': k, 'w02': k * k + m, 'g2': 2 * m, 'F': rng.choice([2, 5, 10, 12, 20])}

    def solve(self, p):
        return p['w']

    def verify(self, p, a):
        f = lambda w: p['F'] / math.sqrt((p['w02'] - w * w) ** 2 + p['g2'] * w * w)   # noqa: E731
        return abs(_argmax(f, 0.01, 3 * math.sqrt(p['w02'])) - float(a)) < 1e-2

    def answer_text(self, p):
        return f'{p["w"]} рад/с'

    def build(self, p):
        w02, g2, F = p['w02'], p['g2'], p['F']
        cond = ('Амплитуда установившихся вынужденных колебаний груза на пружине при действии периодической силы с частотой $\\omega$ '
                f'(в рад/с) выражается формулой $$A(\\omega)=\\frac{{F}}{{\\sqrt{{\\left(\\omega_0^2-\\omega^2\\right)^2+\\gamma^2\\omega^2}}}},$$ '
                f'где $F={F}$ — коэффициент, зависящий от силы и массы груза, $\\omega_0^2={w02}$ — квадрат собственной частоты, '
                f'$\\gamma^2={g2}$ — характеристика затухания. При какой частоте $\\omega$ амплитуда колебаний будет наибольшей? '
                'Ответ дайте в рад/с.')
        sol = ('Так как $A>0$, а числитель постоянен, амплитуда наибольшая там, где наименьшее значение принимает подкоренное '
               'выражение. Положим $x=\\omega^2$, $x>0$, и исследуем функцию '
               f'$$g(x)=({w02}-x)^2+{g2}x.$$'
               f'$$g\'(x)=-2({w02}-x)+{g2}=2x-{2 * w02 - g2}.$$'
               f'$g\'(x)<0$ при $0<x<{w02 - g2 // 2}$ и $g\'(x)>0$ при $x>{w02 - g2 // 2}$, значит, $x={w02 - g2 // 2}$ — точка минимума $g$ '
               f'и точка максимума $A$. Тогда $\\omega=\\sqrt{{{w02 - g2 // 2}}}={p["w"]}$.')
        return cond, sol


class Fence(Model):
    """Участок у стены: забор длиной L на три стороны, площадь x(L − 2x) наибольшая при x = L/4"""
    code = '17.fence'
    topic = TOPIC_GEOM
    difficulty = 1

    def sample(self, rng):
        return {'L': rng.choice([40, 60, 80, 100, 120, 160, 200, 240, 400]), 'ask': rng.choice(['S', 'x'])}

    def solve(self, p):
        return Fraction(p['L'] ** 2, 8) if p['ask'] == 'S' else Fraction(p['L'], 4)

    def verify(self, p, a):
        L = p['L']
        f = lambda x: x * (L - 2 * x)   # noqa: E731
        x = _argmax(f, 0, L / 2)
        return abs((f(x) if p['ask'] == 'S' else x) - float(a)) < 1e-2 * max(1, float(a))

    def answer_text(self, p):
        return dec(self.solve(p)) + (' м²' if p['ask'] == 'S' else ' м')

    def build(self, p):
        L = p['L']
        ask = ('Какую наибольшую площадь (в м²) можно огородить?' if p['ask'] == 'S'
               else 'Какой должна быть длина каждой из сторон, перпендикулярных стене (в метрах), чтобы площадь участка была наибольшей?')
        cond = (f'Фермер огораживает прямоугольный участок, примыкающий к длинной стене сарая. Вдоль стены забор не нужен, '
                f'на остальные три стороны есть {L} м сетки. ' + ask)
        sol = (f'Пусть стороны, перпендикулярные стене, равны $x$ м, тогда сторона, параллельная стене, равна ${L}-2x$ м, $0<x<{L // 2}$. '
               f'Площадь $$S(x)=x({L}-2x)={L}x-2x^2,\\qquad S\'(x)={L}-4x.$$'
               f'$S\'(x)>0$ при $x<{tex_num(Fraction(L, 4))}$ и $S\'(x)<0$ при $x>{tex_num(Fraction(L, 4))}$, поэтому наибольшая площадь '
               f'достигается при $x={tex_num(Fraction(L, 4))}$ и равна $S={tex_num(Fraction(L, 4))}\\cdot{tex_num(Fraction(L, 2))}={tex_num(Fraction(L * L, 8))}$ м².')
        return cond, sol


class Box(Model):
    """Коробка из квадратного листа: V = x(a − 2x)², наибольший объём при x = a/6"""
    code = '17.box'
    topic = TOPIC_GEOM

    def sample(self, rng):
        return {'a': rng.choice([6, 12, 18, 24, 30, 36, 42, 48, 60]), 'ask': rng.choice(['V', 'x'])}

    def solve(self, p):
        a = p['a']
        return Fraction(2 * a ** 3, 27) if p['ask'] == 'V' else Fraction(a, 6)

    def verify(self, p, a_):
        a = p['a']
        f = lambda x: x * (a - 2 * x) ** 2   # noqa: E731
        x = _argmax(f, 0, a / 2)
        return abs((f(x) if p['ask'] == 'V' else x) - float(a_)) < 1e-2 * max(1, float(a_))

    def answer_text(self, p):
        return dec(self.solve(p)) + (' см³' if p['ask'] == 'V' else ' см')

    def build(self, p):
        a = p['a']
        ask = ('Найдите наибольший возможный объём коробки (в см³).' if p['ask'] == 'V'
               else 'При какой стороне вырезаемых квадратов (в см) объём коробки будет наибольшим?')
        cond = (f'Из квадратного листа картона со стороной {a} см делают открытую коробку: по углам вырезают одинаковые квадраты '
                'и загибают края вверх. ' + ask)
        x0 = Fraction(a, 6)
        sol = (f'Пусть сторона вырезаемого квадрата равна $x$ см, $0<x<{tex_num(Fraction(a, 2))}$. Тогда дно — квадрат со стороной ${a}-2x$, '
               f'высота равна $x$: $$V(x)=x({a}-2x)^2.$$'
               f'$$V\'(x)=({a}-2x)^2-4x({a}-2x)=({a}-2x)({a}-6x).$$'
               f'На промежутке $(0;{tex_num(Fraction(a, 2))})$ множитель ${a}-2x$ положителен, а ${a}-6x$ меняет знак с плюса на минус в точке '
               f'$x={tex_num(x0)}$ — это точка максимума. $$V({tex_num(x0)})={tex_num(x0)}\\cdot{tex_num(a - 2 * x0)}^2={tex_num(Fraction(2 * a ** 3, 27))}\\text{{ см}}^3.$$')
        return cond, sol


class FuelCost(Model):
    """Расход топлива в час a + bv², путь S: затраты (a + bv²)·S/v наименьшие при v = √(a/b)"""
    code = '17.fuel'
    topic = TOPIC_ECON

    def sample(self, rng):
        v = rng.choice([40, 50, 60, 70, 80, 90, 100])
        b = Fraction(1, rng.choice([100, 200, 400, 500, 1000]))
        return {'v': v, 'b': b, 'a': b * v * v, 'S': rng.choice([120, 200, 300, 400, 600])}

    def solve(self, p):
        return p['v']

    def verify(self, p, a):
        f = lambda v: -(float(p['a']) + float(p['b']) * v * v) * p['S'] / v   # noqa: E731
        return abs(_argmax(f, 1, 300) - float(a)) < 0.05

    def answer_text(self, p):
        return f'{p["v"]} км/ч'

    def build(self, p):
        a, b, S = p['a'], p['b'], p['S']
        cond = (f'Расход топлива катера (в литрах в час) при скорости $v$ км/ч описывается формулой $q(v)={tex_num(a)}+{tex_num(b)}v^2$. '
                f'Катеру нужно пройти {S} км. При какой скорости (в км/ч) на весь путь будет израсходовано наименьшее количество топлива?')
        sol = (f'Время в пути $\\dfrac{{{S}}}{{v}}$ ч, поэтому расход на весь путь $$Q(v)=\\left({tex_num(a)}+{tex_num(b)}v^2\\right)\\cdot\\frac{{{S}}}{{v}}'
               f'={S}\\left(\\frac{{{tex_num(a)}}}{{v}}+{tex_num(b)}v\\right),\\quad v>0.$$'
               f'$$Q\'(v)={S}\\left({tex_num(b)}-\\frac{{{tex_num(a)}}}{{v^2}}\\right)={S}\\cdot\\frac{{{tex_num(b)}\\left(v^2-{p["v"] ** 2}\\right)}}{{v^2}}.$$'
               f'$Q\'(v)<0$ при $0<v<{p["v"]}$ и $Q\'(v)>0$ при $v>{p["v"]}$, поэтому наименьший расход — при $v={p["v"]}$ км/ч.')
        return cond, sol


class Channel(Model):
    """Открытый канал прямоугольного сечения площади S: смачиваемый периметр S/h + 2h наименьший при h = √(S/2)"""
    code = '17.channel'
    topic = TOPIC_GEOM

    def sample(self, rng):
        k = Fraction(rng.choice([1, 2, 3, 4, 5, 6, 8, 10]), rng.choice([1, 2]))
        return {'k': k, 'S': 2 * k * k, 'ask': rng.choice(['h', 'P'])}

    def solve(self, p):
        return p['k'] if p['ask'] == 'h' else 4 * p['k']

    def verify(self, p, a):
        S = float(p['S'])
        f = lambda h: -(S / h + 2 * h)   # noqa: E731
        h = _argmax(f, 0.01, 50)
        return abs((h if p['ask'] == 'h' else -f(h)) - float(a)) < 1e-2

    def answer_text(self, p):
        return dec(self.solve(p)) + ' м'

    def build(self, p):
        S, k = p['S'], p['k']
        ask = ('Найдите глубину канала (в метрах), при которой периметр смачиваемой части наименьший.' if p['ask'] == 'h'
               else 'Найдите наименьшее возможное значение периметра смачиваемой части (в метрах).')
        cond = (f'Оросительный канал имеет прямоугольное поперечное сечение площадью ${tex_num(S)}$ м². Чтобы уменьшить потери воды '
                'на трение, стремятся сделать наименьшей длину смачиваемой части сечения — сумму ширины дна и двух глубин. ' + ask)
        sol = (f'Пусть глубина канала $h$ м, тогда ширина дна $\\dfrac{{{tex_num(S)}}}{{h}}$ м. Смачиваемый периметр '
               f'$$P(h)=\\frac{{{tex_num(S)}}}{{h}}+2h,\\quad h>0,\\qquad P\'(h)=2-\\frac{{{tex_num(S)}}}{{h^2}}=\\frac{{2\\left(h^2-{tex_num(k * k)}\\right)}}{{h^2}}.$$'
               f'$P\'(h)<0$ при $0<h<{tex_num(k)}$ и $P\'(h)>0$ при $h>{tex_num(k)}$, поэтому наименьший периметр — при $h={tex_num(k)}$: '
               f'$$P({tex_num(k)})={tex_num(2 * k)}+{tex_num(2 * k)}={tex_num(4 * k)}.$$')
        return cond, sol


class Price(Model):
    """Спрос q = a − bp, себестоимость c: прибыль (p − c)(a − bp) наибольшая при p = (a/b + c)/2"""
    code = '17.price'
    topic = TOPIC_ECON
    difficulty = 1

    def sample(self, rng):
        b = rng.choice([1, 2, 4, 5, 10])
        top = rng.choice([200, 300, 400, 500, 600, 1000])     # цена, при которой спрос нулевой
        c = rng.choice([50, 80, 100, 120, 150, 200])
        if c >= top:
            return None
        return {'b': b, 'a': b * top, 'c': c, 'top': top}

    def solve(self, p):
        return Fraction(p['top'] + p['c'], 2)

    def verify(self, p, a):
        f = lambda x: (x - p['c']) * (p['a'] - p['b'] * x)   # noqa: E731
        return abs(_argmax(f, p['c'], p['top']) - float(a)) < 0.05

    def answer_text(self, p):
        return dec(self.solve(p)) + ' руб.'

    def build(self, p):
        a, b, c = p['a'], p['b'], p['c']
        x0 = self.solve(p)
        cond = (f'Предприятие выпускает товар с себестоимостью {c} руб. за штуку. Исследование рынка показало, что при цене $x$ руб. '
                f'за штуку в месяц удаётся продать $q(x)={a}-{b if b > 1 else ""}x$ штук. По какой цене (в рублях) нужно продавать товар, '
                'чтобы месячная прибыль была наибольшей?')
        sol = (f'Прибыль с одной штуки $x-{c}$, поэтому месячная прибыль $$\\Pi(x)=(x-{c})({a}-{b if b > 1 else ""}x),\\quad {c}<x<{p["top"]}.$$'
               f'$$\\Pi\'(x)=({a}-{b if b > 1 else ""}x)-{b if b > 1 else ""}(x-{c})={a + b * c}-{2 * b}x.$$'
               f'Производная положительна при $x<{tex_num(x0)}$ и отрицательна при $x>{tex_num(x0)}$, значит, $x={tex_num(x0)}$ — точка максимума.')
        return cond, sol


TEMPLATES: list[Template] = []
EXTRA = [(Generator(), 10), (Resonance(), 10), (Fence(), 8), (Box(), 8), (FuelCost(), 8), (Channel(), 8), (Price(), 8)]
