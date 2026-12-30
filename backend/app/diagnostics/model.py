"""
Модель знаний ученика для адаптивной диагностики.

Состояние знаний — набор тем, которые ученик знает. Набор замкнут вниз по графу пререквизитов:
нельзя знать «Сложные уравнения», не зная «Квадратных». Модель держит облако правдоподобных состояний
(частицы) и после каждого ответа пересчитывает его: неверный ответ по квадратным уравнениям убирает
из облака все состояния с квадратными уравнениями — а с ними и все, где ученик знает темы выше.

Априорное распределение порождающее: у ученика общая сила θ и поправки по веткам программы.
Идём по дороге; тему, все пререквизиты которой ученик знает, он знает с вероятностью σ(θ + δ_ветки − d_уровня),
иначе не знает её точно. Граф — не догма: тему из набора ученик может не знать («дыра», hole),
а тему вне набора — знать («через голову», leak). Это учитывается для каждой темы целиком, а не для отдельного
ответа: два неверных ответа по одной теме говорят о дыре, а не о двух случайных ошибках. После ответа: перевзвешивание частиц по правдоподобию ответа, ресэмплинг и
несколько проходов Метрополиса по полному апостериорному распределению, чтобы облако не выродилось.

Следующий вопрос — по теме с наибольшим ожидаемым приростом информации: насколько в среднем уменьшится
суммарная неопределённость по всем темам после ответа на неё. Связи тем уже сидят в облаке частиц,
поэтому вопрос по ключевой теме, от которой зависит полдороги, выигрывает сам.
"""
import math
import random
from dataclasses import dataclass, field
from enum import Enum

from app.diagnostics.graph import TopicGraph, _bits


class Outcome(str, Enum):
    correct = 'correct'
    wrong = 'wrong'
    skip = 'skip'  # «Не знаю»


@dataclass(frozen=True)
class ModelParams:
    particles: int = 300
    theta_sd: float = 1.3                 # разброс общей силы учеников
    branch_sd: float = 0.7                # разброс поправок по веткам
    level_difficulty: tuple[float, ...] = (-3.2, -1.8, -0.6, 1.0)  # порог уровня при условии, что база известна
    slip: float = 0.1                     # знает тему, но ошибся
    skip_if_known: float = 0.03           # знает, но нажал «Не знаю»
    skip_if_unknown: float = 0.35         # не знает и честно нажал «Не знаю»
    guess_bonus: float = 0.05             # к 1/n: часть вариантов отбрасывается здравым смыслом
    hole: float = 0.08                    # тема в наборе, но выпала
    leak: float = 0.04                    # тема вне набора, но знает
    sweeps: int = 3                       # проходов Метрополиса после каждого ответа
    theta_step: float = 0.35
    theta_shift: float = 0.0              # сдвиг априорной силы: класс, самооценка, прошлые результаты


@dataclass
class Particle:
    state: int
    theta: float
    offsets: list[float]


def _log_sigmoid(z: float) -> float:
    return -math.log1p(math.exp(-z)) if z > -30 else z


def _log_one_minus_sigmoid(z: float) -> float:
    return _log_sigmoid(-z)


def _sigmoid(z: float) -> float:
    return 1 / (1 + math.exp(-z)) if z > -30 else 0.0


def _log_mix(wa: float, la: float, wb: float, lb: float) -> float:
    """log(wa·e^la + wb·e^lb) без переполнения"""
    top = max(la, lb)
    return top + math.log(wa * math.exp(la - top) + wb * math.exp(lb - top))


def _entropy(p: float) -> float:
    if p <= 1e-9 or p >= 1 - 1e-9:
        return 0.0
    return -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


@dataclass
class KnowledgeModel:
    graph: TopicGraph
    params: ModelParams = field(default_factory=ModelParams)
    seed: int = 0
    answers: int = 0
    # лог-правдоподобие ответов по теме: raw — если на самом деле знает / не знает,
    # ll — если тема в наборе / вне набора (с учётом дыр и знаний через голову)
    raw_in: list[float] = field(init=False)
    raw_out: list[float] = field(init=False)
    ll_in: list[float] = field(init=False)
    ll_out: list[float] = field(init=False)
    particles: list[Particle] = field(init=False)

    def __post_init__(self):
        self.raw_in = [0.0] * self.graph.size
        self.raw_out = [0.0] * self.graph.size
        self.ll_in = [0.0] * self.graph.size
        self.ll_out = [0.0] * self.graph.size
        rng = random.Random(self.seed)
        self.particles = [self._sample_prior(rng) for _ in range(self.params.particles)]
        self._refresh()

    # ── вероятностная модель ───────────────────────────────────────────

    def _z(self, p: Particle, i: int) -> float:
        n = self.graph.nodes[i]
        return p.theta + p.offsets[n.branch] - self.params.level_difficulty[n.level]

    def _sample_prior(self, rng: random.Random) -> Particle:
        p = Particle(0, rng.gauss(self.params.theta_shift, self.params.theta_sd),
                     [rng.gauss(0, self.params.branch_sd) for _ in range(self.graph.branches)])
        for n in self.graph.nodes:  # порядок дороги — топологический
            if p.state & n.parents == n.parents:
                if rng.random() < 1 / (1 + math.exp(-self._z(p, n.index))):
                    p.state |= 1 << n.index
        return p

    def answer_probs(self, guess: float) -> tuple[dict[Outcome, float], dict[Outcome, float]]:
        """Вероятности исходов, если знает и если не знает тему; guess — шанс угадать среди вариантов"""
        pr = self.params
        known = {Outcome.correct: 1 - pr.slip - pr.skip_if_known, Outcome.wrong: pr.slip,
                 Outcome.skip: pr.skip_if_known}
        unknown = {Outcome.correct: (1 - pr.skip_if_unknown) * guess,
                   Outcome.wrong: (1 - pr.skip_if_unknown) * (1 - guess), Outcome.skip: pr.skip_if_unknown}
        return known, unknown

    def _knows_given(self, i: int) -> tuple[float, float]:
        """Вероятность, что ученик на самом деле знает тему i: если она в наборе и если вне набора"""
        pr = self.params
        r = _sigmoid(math.log(1 - pr.hole) + self.raw_in[i] - math.log(pr.hole) - self.raw_out[i])
        q = _sigmoid(math.log(pr.leak) + self.raw_in[i] - math.log(1 - pr.leak) - self.raw_out[i])
        return r, q

    def guess_rate(self, options: int) -> float:
        return min(0.6, 1 / max(options, 2) + self.params.guess_bonus)

    def _theta_terms(self, p: Particle, state_mask: int | None = None) -> float:
        """Лог-априор состояния при данных θ и поправках: сумма по темам, чьи пререквизиты известны"""
        total = 0.0
        for n in self.graph.nodes:
            if state_mask is not None and not (state_mask >> n.index & 1):
                continue
            if p.state & n.parents == n.parents:
                z = self._z(p, n.index)
                total += _log_sigmoid(z) if p.state >> n.index & 1 else _log_one_minus_sigmoid(z)
        return total

    # ── обновление ──────────────────────────────────────────────────────

    def observe(self, topic_id: str, outcome: Outcome, options: int = 4) -> None:
        """Ответ на вопрос по теме: перевзвесить, ресэмплировать и перемешать облако"""
        i = self.graph.by_id[topic_id].index
        known, unknown = self.answer_probs(self.guess_rate(options))
        self.raw_in[i] += math.log(known[outcome])
        self.raw_out[i] += math.log(unknown[outcome])
        old_in, old_out = self.ll_in[i], self.ll_out[i]
        pr = self.params
        self.ll_in[i] = _log_mix(1 - pr.hole, self.raw_in[i], pr.hole, self.raw_out[i])
        self.ll_out[i] = _log_mix(1 - pr.leak, self.raw_out[i], pr.leak, self.raw_in[i])
        self.answers += 1

        rng = random.Random(self.seed * 1_000_003 + self.answers)
        w_in, w_out = math.exp(self.ll_in[i] - old_in), math.exp(self.ll_out[i] - old_out)
        weights = [w_in if p.state >> i & 1 else w_out for p in self.particles]
        self.particles = self._resample(weights, rng)
        for _ in range(self.params.sweeps):
            for p in self.particles:
                self._mcmc_sweep(p, rng)
        self._refresh()

    def _resample(self, weights: list[float], rng: random.Random) -> list[Particle]:
        """Систематический ресэмплинг: копии частиц пропорционально весам"""
        n, total = len(weights), sum(weights)
        step, pos = total / n, rng.random() * total / n
        out, acc, j = [], weights[0], 0
        for _ in range(n):
            while pos > acc and j < n - 1:
                j += 1
                acc += weights[j]
            src = self.particles[j]
            out.append(Particle(src.state, src.theta, list(src.offsets)))
            pos += step
        return out

    def _mcmc_sweep(self, p: Particle, rng: random.Random) -> None:
        g = self.graph
        # переключения тем: по одной попытке на тему в случайном порядке
        for _ in range(g.size):
            i = rng.randrange(g.size)
            n = g.nodes[i]
            bit = 1 << i
            z = self._z(p, i)
            if p.state & bit:
                if p.state & n.children:
                    continue  # нельзя забыть тему, на которой стоит известная
                after = p.state ^ bit
                delta = _log_one_minus_sigmoid(z) - _log_sigmoid(z) + self.ll_out[i] - self.ll_in[i]
                # дети, которые были «доступны», перестают ими быть — их вклад log(1−σ) уходит
                for c in _bits(n.children):
                    if p.state & g.nodes[c].parents == g.nodes[c].parents:
                        delta -= _log_one_minus_sigmoid(self._z(p, c))
            else:
                if p.state & n.parents != n.parents:
                    continue  # нельзя знать тему без её базы
                after = p.state | bit
                delta = _log_sigmoid(z) - _log_one_minus_sigmoid(z) + self.ll_in[i] - self.ll_out[i]
                for c in _bits(n.children):
                    if after & g.nodes[c].parents == g.nodes[c].parents:
                        delta += _log_one_minus_sigmoid(self._z(p, c))
            if delta >= 0 or rng.random() < math.exp(delta):
                p.state = after

        # общая сила и одна поправка ветки
        pr = self.params
        old = self._theta_terms(p)
        prev = p.theta
        p.theta += rng.gauss(0, pr.theta_step)
        delta = self._theta_terms(p) - old + ((prev - pr.theta_shift) ** 2 - (p.theta - pr.theta_shift) ** 2) / (2 * pr.theta_sd ** 2)
        if not (delta >= 0 or rng.random() < math.exp(delta)):
            p.theta = prev

        b = rng.randrange(g.branches)
        mask = sum(1 << n.index for n in g.nodes if n.branch == b)
        old = self._theta_terms(p, mask)
        prev = p.offsets[b]
        p.offsets[b] += rng.gauss(0, pr.theta_step)
        delta = self._theta_terms(p, mask) - old + (prev ** 2 - p.offsets[b] ** 2) / (2 * pr.branch_sd ** 2)
        if not (delta >= 0 or rng.random() < math.exp(delta)):
            p.offsets[b] = prev

    def _refresh(self) -> None:
        """Столбцы облака: бит j в columns[i] — частица j знает тему i; по ним считаются совместные частоты"""
        cols = [0] * self.graph.size
        for j, p in enumerate(self.particles):
            for i in _bits(p.state):
                cols[i] |= 1 << j
        self._columns = cols
        n = len(self.particles)
        self.marginals = [c.bit_count() / n for c in cols]

    # ── выбор вопроса ───────────────────────────────────────────────────

    def uncertainty(self) -> float:
        """Суммарная неопределённость по всем темам, бит"""
        return sum(_entropy(m) for m in self.marginals)

    def expected_gain(self, topic_id: str, options: int = 4) -> float:
        """На сколько бит в среднем уменьшится неопределённость по всем темам после вопроса по теме"""
        i = self.graph.by_id[topic_id].index
        n = len(self.particles)
        m = self.marginals
        mi = m[i]
        joint = [(self._columns[i] & c).bit_count() / n for c in self._columns]  # P(знает i и u)
        known, unknown = self.answer_probs(self.guess_rate(options))
        r, q = self._knows_given(i)
        expected = 0.0
        for o in Outcome:
            a = r * known[o] + (1 - r) * unknown[o]  # исход, если тема в наборе
            b = q * known[o] + (1 - q) * unknown[o]  # и если вне набора
            po = a * mi + b * (1 - mi)
            expected += po * sum(_entropy((a * joint[u] + b * (m[u] - joint[u])) / po) for u in range(len(m)))
        return self.uncertainty() - expected

    # ── итог ────────────────────────────────────────────────────────────

    def topic_probabilities(self) -> dict[str, float]:
        """Тема → вероятность, что ученик её знает (с учётом дыр и знаний через голову)"""
        out = {}
        for n in self.graph.nodes:
            m = self.marginals[n.index]
            r, q = self._knows_given(n.index)
            out[n.id] = m * r + (1 - m) * q
        return out

    def exam_readiness(self) -> dict[int, float]:
        """Номер ЕГЭ → вероятность, что ученик знает все темы, нужные для него"""
        n = len(self.particles)
        return {k: sum(1 for p in self.particles if p.state & mask == mask) / n
                for k, mask in self.graph.exam_masks().items()}

    def ability(self) -> float:
        return sum(p.theta for p in self.particles) / len(self.particles)
