"""
Проверка диагностики на виртуальных учениках: у каждого известен настоящий набор тем,
он отвечает на вопросы с ошибками и угадыванием, а мы сравниваем итог теста с правдой.

    python -m app.diagnostics.simulate --students 200
    python -m app.diagnostics.simulate --students 200 --truth holes   # ученики с «дырами» вне графа
"""
import argparse
import json
import random
import statistics
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from app.diagnostics import DiagnosticSession, ModelParams, Outcome, Question, StopRule, TopicGraph, TopicVerdict
from app.diagnostics.model import KnowledgeModel

CONTENT = Path(__file__).resolve().parents[1] / 'scripts' / 'content'


def load_questions() -> list[Question]:
    bank = json.loads((CONTENT / 'review_bank.json').read_text(encoding='utf-8'))
    return [Question(q['key'], q['lesson'].rsplit('.', 1)[0], q['lesson'], len(q['options']))
            for q in bank if q.get('lesson')]


def make_student(graph: TopicGraph, truth: str, rng: random.Random) -> int:
    """Настоящий набор тем ученика: из априорной модели, при truth=holes — с дырами и знаниями «через голову»"""
    params = ModelParams(particles=1, theta_sd=1.5, branch_sd=0.9)
    state = KnowledgeModel(graph, params, seed=rng.randrange(1 << 30)).particles[0].state
    if truth == 'holes':
        for n in graph.nodes:
            bit = 1 << n.index
            if state & bit and rng.random() < 0.08:
                state ^= bit           # забыл тему, хотя знает то, что на ней стоит
            elif not state & bit and state & n.parents == n.parents and rng.random() < 0.05:
                state |= bit           # знает тему, хотя ему её «рано» знать
    return state


def respond(knows: bool, options: int, rng: random.Random, slip: float = 0.12, honest: float = 0.3) -> Outcome:
    if knows:
        return Outcome.wrong if rng.random() < slip else Outcome.correct
    if rng.random() < honest:
        return Outcome.skip
    return Outcome.correct if rng.random() < 1 / options else Outcome.wrong


def _simulate_one(args: tuple) -> dict:
    """Один ученик: настоящий набор тем, тест до остановки и сравнение итога с правдой"""
    s, truth, seed, rule, params = args
    graph, questions = _context()
    rng = random.Random(seed * 7919 + s)
    state = make_student(graph, truth, rng)
    session = DiagnosticSession(graph, questions, params, rule, seed=s)
    t0 = time.perf_counter()
    while (q := session.next_question()) is not None:
        knows = bool(state >> graph.by_id[q.topic_id].index & 1)
        session.answer(q, respond(knows, q.options, rng))
    pairs = [(v, bool(state >> graph.by_id[t].index & 1)) for t, v in session.verdicts().items()]
    return {'asked': len(session.asked), 'size': state.bit_count(), 'pairs': pairs,
            'sec': (time.perf_counter() - t0) / max(len(session.asked), 1)}


_CACHE: dict = {}


def _context() -> tuple[TopicGraph, list[Question]]:
    if not _CACHE:
        curriculum = json.loads((CONTENT / 'curriculum.json').read_text(encoding='utf-8'))
        _CACHE['ctx'] = (TopicGraph.load(curriculum), load_questions())
    return _CACHE['ctx']


def run(students: int, truth: str, seed: int, rule: StopRule, params: ModelParams, workers: int) -> None:
    jobs = [(s, truth, seed, rule, params) for s in range(students)]
    with ProcessPoolExecutor(workers) as pool:
        results = list(pool.map(_simulate_one, jobs))

    asked = [r['asked'] for r in results]
    pairs = [p for r in results for p in r['pairs']]
    total = len(pairs)
    share = {v: sum(1 for x, _ in pairs if x is v) / total for v in TopicVerdict}
    known = [k for v, k in pairs if v is TopicVerdict.known]
    learn = [not k for v, k in pairs if v is TopicVerdict.learn]
    print(f'учеников: {students}, правда: {truth}, тем у ученика в среднем: '
          f'{statistics.mean(r["size"] for r in results):.1f} из {len(results[0]["pairs"])}; {rule}')
    print(f'вопросов: в среднем {statistics.mean(asked):.1f}, медиана {statistics.median(asked)}, '
          f'от {min(asked)} до {max(asked)}; {statistics.mean(r["sec"] for r in results) * 1000:.0f} мс на ответ')
    print(f'итог по темам: знает {share[TopicVerdict.known]:.0%}, проверить {share[TopicVerdict.check]:.0%}, '
          f'учить {share[TopicVerdict.learn]:.0%}')
    print(f'«знает» верно: {statistics.mean(known):.1%}  (пропустит нужную тему: {known.count(False) / total:.1%} тем)')
    print(f'«учить» верно: {statistics.mean(learn):.1%}  (лишняя тема в плане: {learn.count(False) / total:.1%} тем)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--students', type=int, default=100)
    ap.add_argument('--truth', choices=['prior', 'holes'], default='prior')
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--particles', type=int, default=ModelParams.particles)
    ap.add_argument('--max-questions', type=int, default=StopRule.max_questions)
    ap.add_argument('--min-gain', type=float, default=StopRule.min_gain)
    ap.add_argument('--workers', type=int, default=8)
    a = ap.parse_args()
    run(a.students, a.truth, a.seed, StopRule(max_questions=a.max_questions, min_gain=a.min_gain),
        ModelParams(particles=a.particles), a.workers)


if __name__ == '__main__':
    main()
