"""Собирает road.js для концепта «Тропа» из backend/app/scripts/content/curriculum.json.

Порядок тем — дорога подготовки (порядок массива topics). Прогресс демонстрационный:
пройдены первые 19 тем, в 20-й — 3 урока, и несколько уроков впереди (фиксированный seed).

    python concepts/theory_page1/build.py
"""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'backend' / 'app' / 'scripts' / 'content' / 'curriculum.json'
OUT = [ROOT / 'concepts' / 'theory_page1' / 'static' / 'road.js']

EXAM = {
    1: 'Планиметрия', 2: 'Векторы', 3: 'Стереометрия', 4: 'Вероятность', 5: 'Сложная вероятность',
    6: 'Простейшие уравнения', 7: 'Вычисления', 8: 'Производная', 9: 'Прикладная задача',
    10: 'Текстовая задача', 11: 'Графики функций', 12: 'Наиб. и наим. значение', 13: 'Уравнение',
    14: 'Стереометрия', 15: 'Неравенство', 16: 'Экономическая задача', 17: 'Планиметрия',
    18: 'Параметр', 19: 'Теория чисел',
}


def leaves(nodes):
    return sum(leaves(n['c']) if n.get('c') else 1 for n in nodes)


cur = json.loads(SRC.read_text(encoding='utf-8'))
topics = [{
    'id': t['id'],
    'name': t['name'],
    'tasks': t['tasks'],
    'lessons': [{'id': l['id'], 'name': l['name'], 'note': l['note'],
                 'min': 12 + 3 * min(leaves(l['outline']), 8)} for l in t['lessons']],
} for t in cur['topics'] if not t.get('hidden')]

rnd = random.Random(17)
done = [l['id'] for t in topics[:19] for l in t['lessons']]
done += [l['id'] for l in topics[19]['lessons'][:3]]
ahead = [l['id'] for t in topics[20:31] for l in t['lessons']]
done += rnd.sample(ahead, 6)

data = {'topics': topics, 'exam': EXAM, 'done': done}
js = '// Сгенерировано build.py — руками не править\nwindow.ROAD = ' + json.dumps(data, ensure_ascii=False) + ';\n'
for p in OUT:
    p.write_text(js, encoding='utf-8', newline='\n')
print(f'road.js: {len(topics)} тем, {sum(len(t["lessons"]) for t in topics)} уроков, пройдено {len(done)}')
