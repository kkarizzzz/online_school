"""Граф тем: порядок дороги, уровни, ветки и пререквизиты в виде битовых масок"""
import json
from dataclasses import dataclass
from pathlib import Path

PREREQUISITES_PATH = Path(__file__).with_name('prerequisites.json')


@dataclass(frozen=True)
class TopicNode:
    index: int            # место на дороге; бит в маске состояния
    id: str               # «2.5»
    name: str
    branch: int           # 0…4 — ветка программы
    level: int            # 0 — База … 3 — Профиль
    exam_tasks: tuple[int, ...]
    parents: int          # маска прямых пререквизитов
    children: int         # маска тем, для которых эта — прямой пререквизит
    ancestors: int        # маска всех пререквизитов, включая транзитивные


class TopicGraph:
    """
    Темы программы в порядке дороги. Состояние знаний — int-маска: бит i — знает тему i.
    Допустимое состояние замкнуто вниз: знаешь тему — знаешь и всё, на чём она стоит.
    """

    def __init__(self, topics: list[dict], prerequisites: dict[str, list[str]]):
        index = {t['id']: i for i, t in enumerate(topics)}
        parents = [0] * len(topics)
        for t in topics:
            i = index[t['id']]
            for p in prerequisites[t['id']] if t['id'] in prerequisites else _fallback(topics, i):
                if p not in index:
                    raise ValueError(f'Тема {t["id"]}: неизвестный пререквизит {p}')
                if index[p] >= i:
                    raise ValueError(f'Тема {t["id"]}: пререквизит {p} стоит на дороге позже')
                parents[i] |= 1 << index[p]
        children = [0] * len(topics)
        ancestors = [0] * len(topics)
        for i in range(len(topics)):
            for j in _bits(parents[i]):
                children[j] |= 1 << i
                ancestors[i] |= (1 << j) | ancestors[j]  # j < i — уже посчитан

        self.nodes = [
            TopicNode(i, t['id'], t['name'], t['b'], t['l'], tuple(t.get('tasks') or ()),
                      parents[i], children[i], ancestors[i])
            for i, t in enumerate(topics)
        ]
        self.by_id = {n.id: n for n in self.nodes}
        self.size = len(self.nodes)
        self.full = (1 << self.size) - 1
        self.branches = 1 + max(n.branch for n in self.nodes)

    @classmethod
    def load(cls, curriculum: dict, prerequisites_path: Path = PREREQUISITES_PATH) -> 'TopicGraph':
        prerequisites = json.loads(prerequisites_path.read_text(encoding='utf-8'))
        prerequisites.pop('_comment', None)
        # скрытые темы (не вошли в КИМ) не диагностируем
        return cls([t for t in curriculum['topics'] if not t.get('hidden')], prerequisites)

    def is_closed(self, state: int) -> bool:
        """Каждая известная тема опирается только на известные"""
        return all(state & n.parents == n.parents for n in self.nodes if state >> n.index & 1)

    def exam_masks(self) -> dict[int, int]:
        """Номер ЕГЭ → маска тем, нужных для него (темы номера вместе с их пререквизитами)"""
        masks: dict[int, int] = {}
        for n in self.nodes:
            for k in n.exam_tasks:
                masks[k] = masks.get(k, 0) | (1 << n.index) | n.ancestors
        return dict(sorted(masks.items()))


def _fallback(topics: list[dict], i: int) -> list[str]:
    """Новая тема, которой ещё нет в prerequisites.json, опирается на предыдущую тему своей ветки"""
    for j in range(i - 1, -1, -1):
        if topics[j]['b'] == topics[i]['b']:
            return [topics[j]['id']]
    return []


def _bits(mask: int):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low
