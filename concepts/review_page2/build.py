"""Собирает банк «Быстрого повторения по урокам» из сценариев уроков.

Берёт вопросы с выбором ответа (`? …` с вариантами `+`/`-`) из video/scripts/<тема>/<урок>.md —
по 1–2 на урок: первый вопрос первого ролика и вопрос из последнего блока, где они есть (обычно другой ролик
или практика). Вопросы, которые без ролика непонятны («на рисунке», «в ролике»), пропускаются.
Темы и уроки — в порядке дороги теории (backend/app/scripts/content/curriculum.json).

Запуск из корня репозитория:  python concepts/review_page2/build.py
Результат: concepts/review_page2/static/questions.js
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / 'video' / 'scripts'
CURRICULUM = ROOT / 'backend' / 'app' / 'scripts' / 'content' / 'curriculum.json'
OUT = Path(__file__).resolve().parent / 'static' / 'questions.js'

PER_LESSON = 2
# Вопрос ссылается на картинку из ролика — без видео его не понять
NEEDS_VIDEO = re.compile(r'рисун|ролик|видео|в кадре|на экране|на чертеже|на картинке|изображ|показан', re.I)


def parse_lesson(text: str) -> list[list[dict]]:
    """Блоки урока (ролики и практика) -> вопросы с выбором ответа в каждом"""
    blocks: list[list[dict]] = []
    cur: dict | None = None
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith('## '):
            blocks.append([])
            cur = None
        elif line.startswith('? '):
            cur = {'q': line[2:].strip(), 'right': [], 'wrong': [], 'hint': '', 'explain': ''}
            if blocks:
                blocks[-1].append(cur)
        elif line.startswith(('?=', '?:')) or not line.strip():
            cur = None
        elif cur is not None:
            mark, body = line[:2], line[2:].strip()
            if mark == '+ ':
                cur['right'].append(body)
            elif mark == '- ':
                cur['wrong'].append(body)
            elif mark == '~ ':
                cur['hint'] = body
            elif mark == '= ':
                cur['explain'] = body
    return [[q for q in b if len(q['right']) == 1 and q['wrong'] and not NEEDS_VIDEO.search(q['q'])] for b in blocks]


def pick(blocks: list[list[dict]]) -> list[dict]:
    filled = [b for b in blocks if b]
    if not filled:
        return []
    chosen = [filled[0][0]]
    if PER_LESSON > 1:
        last = filled[-1]
        second = last[-1] if len(filled) > 1 else (last[1] if len(last) > 1 else None)
        if second is not None and second is not chosen[0]:
            chosen.append(second)
    return chosen


def main() -> None:
    curriculum = json.loads(CURRICULUM.read_text(encoding='utf-8'))
    topics, questions, skipped = [], [], []
    for t in curriculum['topics']:
        if t.get('hidden'):     # темы, не вошедшие в КИМ 2027
            continue
        lessons = []
        for lesson in t['lessons']:
            path = SCRIPTS / t['id'] / f"{lesson['id']}.md"
            if not path.exists():
                continue
            picked = pick(parse_lesson(path.read_text(encoding='utf-8')))
            if not picked:
                skipped.append(lesson['id'])
                continue
            lessons.append({'id': lesson['id'], 'name': lesson['name']})
            for n, q in enumerate(picked, 1):
                questions.append({
                    'id': f"{lesson['id']}#{n}", 'topic': t['id'], 'lesson': lesson['id'],
                    'q': q['q'], 'options': q['right'] + q['wrong'],
                    'hint': q['hint'], 'explain': q['explain'],
                })
        if lessons:
            topics.append({'id': t['id'], 'name': t['name'], 'branch': t['b'], 'lessons': lessons})

    data = {'branches': curriculum['branches'], 'topics': topics, 'questions': questions}
    OUT.write_text(
        '// Сгенерировано concepts/review_page2/build.py из video/scripts — руками не править.\n'
        '// options[0] — правильный ответ, на странице варианты перемешиваются.\n'
        f'window.REVIEW_DATA = {json.dumps(data, ensure_ascii=False, indent=1)};\n',
        encoding='utf-8')
    n_lessons = sum(len(t['lessons']) for t in topics)
    print(f'тем: {len(topics)}, уроков: {n_lessons}, вопросов: {len(questions)} -> {OUT.relative_to(ROOT)}')
    if skipped:
        print('без подходящих вопросов:', ', '.join(skipped), file=sys.stderr)


if __name__ == '__main__':
    main()
