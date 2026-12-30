"""Сессия диагностики: подбирает вопросы по модели знаний, решает, когда остановиться, и подводит итог"""
from dataclasses import dataclass, field
from enum import Enum

from app.diagnostics.graph import TopicGraph
from app.diagnostics.model import KnowledgeModel, ModelParams, Outcome


@dataclass(frozen=True)
class Question:
    id: int | str
    topic_id: str       # «2.5»
    lesson_id: str
    options: int        # число вариантов ответа — от него зависит шанс угадать


@dataclass(frozen=True)
class StopRule:
    min_questions: int = 8
    max_questions: int = 45
    min_gain: float = 0.5        # бит: следующий вопрос почти ничего не прояснит
    max_per_topic: int = 3


class TopicVerdict(str, Enum):
    known = 'known'   # знает — дорога обходит тему
    check = 'check'   # не уверены — короткая проверка в начале темы
    learn = 'learn'   # учить


@dataclass
class DiagnosticSession:
    graph: TopicGraph
    questions: list[Question]
    params: ModelParams = field(default_factory=ModelParams)
    rule: StopRule = field(default_factory=StopRule)
    seed: int = 0
    known_threshold: float = 0.8
    learn_threshold: float = 0.35
    asked: list[tuple[Question, Outcome]] = field(default_factory=list)

    def __post_init__(self):
        self.model = KnowledgeModel(self.graph, self.params, seed=self.seed)
        self._pool: dict[str, list[Question]] = {}
        for q in self.questions:
            if q.topic_id in self.graph.by_id:
                self._pool.setdefault(q.topic_id, []).append(q)
        for qs in self._pool.values():
            qs.sort(key=lambda q: -q.options)  # больше вариантов — меньше угадывания

    def _candidates(self, topic_id: str) -> list[Question]:
        used = {q.id for q, _ in self.asked}
        lessons = [q.lesson_id for q, _ in self.asked if q.topic_id == topic_id]
        free = [q for q in self._pool.get(topic_id, []) if q.id not in used]
        # не повторяем урок, пока в теме есть другие — проверяем тему шире
        return sorted(free, key=lambda q: (lessons.count(q.lesson_id), -q.options))

    def next_question(self) -> Question | None:
        """Вопрос с наибольшим ожидаемым приростом информации; None — тест окончен"""
        n = len(self.asked)
        if n >= self.rule.max_questions:
            return None
        per_topic: dict[str, int] = {}
        for q, _ in self.asked:
            per_topic[q.topic_id] = per_topic.get(q.topic_id, 0) + 1
        best, best_gain = None, 0.0
        for topic_id in self._pool:
            if per_topic.get(topic_id, 0) >= self.rule.max_per_topic:
                continue
            cands = self._candidates(topic_id)
            if not cands:
                continue
            gain = self.model.expected_gain(topic_id, cands[0].options)
            if gain > best_gain:
                best, best_gain = cands[0], gain
        if best is None or (n >= self.rule.min_questions and best_gain < self.rule.min_gain):
            return None
        return best

    def answer(self, question: Question, outcome: Outcome) -> None:
        self.asked.append((question, outcome))
        self.model.observe(question.topic_id, outcome, question.options)

    def verdicts(self) -> dict[str, TopicVerdict]:
        out = {}
        for topic_id, p in self.model.topic_probabilities().items():
            out[topic_id] = (TopicVerdict.known if p >= self.known_threshold
                             else TopicVerdict.learn if p <= self.learn_threshold else TopicVerdict.check)
        return out
