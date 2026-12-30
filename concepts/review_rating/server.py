"""Локальный сервер страницы оценки вопросов «Быстрого повторения».

Только стандартная библиотека, слушает только 127.0.0.1. Раздаёт лишь папки из MOUNTS (в корне репозитория
лежит .env, поэтому корень наружу не отдаётся) и пишет оценки в concepts/review_rating/ratings.json.

Запуск из корня репозитория:  python concepts/review_rating/server.py [--port 8215]
"""
import argparse
import json
import mimetypes
import os
import random
import re
import sys
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONTENT = ROOT / 'backend' / 'app' / 'scripts' / 'content'
BANK = CONTENT / 'review_bank.json'
CURRICULUM = CONTENT / 'curriculum.json'
# Темы были в проекте ЕГЭ, но в утверждённый экзамен (ФИПИ, 13.11.2026) не вошли: «Случайные величины и распределения»
# и «Математическое моделирование». Пока в curriculum.json у них остаются номера заданий, скрываем их здесь
NOT_IN_EXAM = {'5.15', '3.14'}
CONCEPT = ROOT / 'concepts' / 'review_page2' / 'static' / 'questions.js'
ENGINE = ROOT / 'video' / 'engine'
FIGURES_URL = '/backend/data/review/figures/'
START_URL = '/concepts/review_rating/static/index.html'

# Что отдаётся по HTTP: папка целиком или отдельный файл. Пути — как в репозитории, чтобы работали относительные ссылки
MOUNTS = [
    'concepts/review_rating/static/',
    'concepts/theory_page/static/shell.css',
    'concepts/review_page2/static/mathtext.js',
    'frontend/public/fonts/',
    'frontend/src/shared/assets/icons/',
    'backend/data/review/figures/',
]
MIME = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
        '.svg': 'image/svg+xml', '.woff2': 'font/woff2'}

VERDICTS = ('keep', 'fix', 'remove')
REASONS = ('error', 'unclear', 'easy', 'hard', 'figure', 'offtopic')
MAX_BODY = 64 * 1024
MAX_COMMENT = 4000


class ApiError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


# ------------------------------ данные ------------------------------

def norm(s: str) -> str:
    """Текст для поиска: без разметки формул и тегов, е = ё, один вид минуса"""
    s = re.sub(r'\\d?frac\{([^{}]*)\}\{([^{}]*)\}', r'\1/\2', s)
    s = re.sub(r'</?(?:sub|sup|b|i)>', '', s)
    s = s.replace('$', '').replace('−', '-').casefold().replace('ё', 'е')
    return re.sub(r'\s+', ' ', s).strip()


def varied(examples: list[dict], seed: str) -> list[dict]:
    """Примеры шаблона в порядке «сначала непохожие»: по кругу из групп с разной формулировкой.

    Порядок постоянный, поэтому «ещё примеры» всегда продолжает с того же места.
    """
    groups: dict[str, list[dict]] = {}
    for e in examples:
        shape = re.sub(r'\d+(?:,\d+)?|\b[A-Z]{1,4}\b', '#', e['q'])
        groups.setdefault(shape, []).append(e)
    rng = random.Random(seed)
    queues = list(groups.values())
    for q in queues:
        rng.shuffle(q)
    result = []
    while queues:
        result += [q.pop() for q in queues]
        queues = [q for q in queues if q]
    return result


def example(key: str, item: dict) -> dict:
    e = {'key': key, 'q': item['q'], 'options': item['options'], 'explain': item.get('explain', ''),
         'hint': item.get('hint', ''), 'figure': FIGURES_URL + item['figure'] if item.get('figure') else None}
    e['_text'] = norm(' '.join([key, e['q'], *e['options'], e['explain'], e['hint']]))
    return e


def generator_places() -> dict[str, str]:
    """Имя шаблона -> «файл:строка» в video/engine"""
    places = {}
    for path in sorted(ENGINE.glob('review_gen_*.py')):
        for n, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            m = re.match(r'@?\w+\(\s*["\']([\w-]+)["\']', line)
            if m:
                places.setdefault(m[1], f'video/engine/{path.name}:{n}')
    return places


def exam_files() -> list[Path]:
    """Описания экзамена (exam_<год>.json), свежее — последним"""
    return sorted(CONTENT.glob('exam*.json'), key=lambda p: p.stat().st_mtime_ns)


def task_titles(topics: list[dict]) -> dict[int, str]:
    """Названия номеров ЕГЭ. Если описание экзамена от другой структуры, лучше без названий, чем с чужими"""
    used = {n for t in topics for n in t['tasks']}
    for path in reversed(exam_files()):
        try:
            titles = {x['number']: x['title'] for x in json.loads(path.read_text(encoding='utf-8'))['numbers']}
        except (ValueError, KeyError, TypeError):
            continue
        if used and max(used) == max(titles, default=0):
            return titles
    return {}


class Data:
    """Оба набора в памяти. Перечитываются, если исходные файлы изменились"""

    def __init__(self):
        self.lock = threading.Lock()
        self.stamp = None
        self.snapshot = None
        self.error = ''  # почему не удалось перечитать изменившиеся файлы

    def get(self) -> dict:
        with self.lock:
            try:
                stamp = tuple((str(p), p.stat().st_mtime_ns) for p in (BANK, CURRICULUM, CONCEPT, *exam_files()))
                if stamp != self.stamp:
                    self.snapshot = self.load()
                    self.stamp = stamp
                self.error = ''
            except (OSError, ValueError, KeyError, TypeError) as e:
                # файл как раз переписывают или в нём ошибка: работаем на прежних данных и пробуем снова при следующем запросе
                if self.snapshot is None:
                    raise
                self.error = f'{type(e).__name__}: {e}'
            return self.snapshot

    def load(self) -> dict:
        curriculum = json.loads(CURRICULUM.read_text(encoding='utf-8'))
        topics, lesson_topic, lesson_pos = [], {}, {}
        for t in curriculum['topics']:
            topics.append({'id': t['id'], 'name': t['name'], 'level': t['l'], 'branch': t['b'],
                           'tasks': [] if t['id'] in NOT_IN_EXAM else t.get('tasks') or [],
                           'lessons': [{'id': x['id'], 'name': x['name']} for x in t['lessons']]})
            for x in t['lessons']:
                lesson_topic[x['id']] = topics[-1]
                lesson_pos[x['id']] = len(lesson_pos)
        lesson_name = {x['id']: x['name'] for t in topics for x in t['lessons']}

        extra: dict[str, dict] = {}  # темы вне программы: устный счёт, ОГЭ

        def topic_of(item):
            if item['lesson'] in lesson_topic:
                return lesson_topic[item['lesson']]
            name = item['topic']
            if name not in extra:
                extra[name] = {'id': name, 'name': name, 'level': item['level'], 'branch': None, 'tasks': [], 'lessons': []}
            return extra[name]

        def unit(set_, key, type_, item, source):
            t = topic_of(item)
            lesson = item['lesson'] if item['lesson'] in lesson_topic else None
            return {'key': key, 'type': type_, 'set': set_, 'topic': t['id'], 'topicName': t['name'], 'lesson': lesson,
                    'lessonName': lesson_name.get(lesson), 'level': t['level'],
                    # у планиметрии 4.1–4.5 номера нет у темы, но есть у самих шаблонов
                    'tasks': item.get('tasks') or t['tasks'], 'kind': item.get('kind'), 'easy': item.get('easy'), 'source': source, 'examples': []}

        # --- банк сайта: вопросы уроков по одному, сгенерированные — по шаблонам
        places = generator_places()
        bank: dict[str, dict] = {}
        for item in json.loads(BANK.read_text(encoding='utf-8')):
            key = item['key']
            if key.startswith('gen/'):
                ukey = key.rsplit('/', 1)[0]
                if ukey not in bank:
                    bank[ukey] = unit('bank', ukey, 'prototype', item, places.get(ukey[4:], 'video/engine'))
            else:
                ukey = key
                lesson, section, n = key.split('/')
                path = f"video/scripts/{lesson.rsplit('.', 1)[0]}/{lesson}.md"
                where = f'практика, раздел {section[1:]}' if re.fullmatch(r'p\d+', section) else f'ролик {section}'
                bank[ukey] = unit('bank', ukey, 'question', item, f'{path} · {where}, вопрос {n}')
            bank[ukey]['examples'].append(example(key, item))
        for u in bank.values():
            if u['type'] == 'prototype':
                u['examples'] = varied(u['examples'], u['key'])

        # --- концепт: questions.js — это присваивание JSON-объекта
        text = CONCEPT.read_text(encoding='utf-8')
        raw = json.loads(text[text.index('{', text.index('window.REVIEW_DATA')):text.rindex('}') + 1])
        concept = {}
        for item in raw['questions']:
            level = lesson_topic[item['lesson']]['level'] if item['lesson'] in lesson_topic else 0
            path = f"video/scripts/{item['topic']}/{item['lesson']}.md"
            u = unit('concept', item['id'], 'question', {**item, 'level': level}, path)
            u['examples'].append(example(item['id'], item))
            concept[item['id']] = u

        order = {t['id']: i for i, t in enumerate([*topics, *extra.values()])}

        def ordered(units):
            # сортировка устойчивая: внутри урока сначала вопросы сценария, потом шаблоны, порядок — как в файле
            return sorted(units, key=lambda u: (order[u['topic']], lesson_pos.get(u['lesson'], 0), u['type'] == 'prototype'))

        # один и тот же вопрос урока есть в обоих наборах — показываем, если во втором его уже оценили
        same = {(u['lesson'], norm(u['examples'][0]['q'])): u['key'] for u in bank.values() if u['type'] == 'question'}
        for u in concept.values():
            twin = same.get((u['lesson'], norm(u['examples'][0]['q'])))
            if twin and 'twin' not in bank[twin]:
                u['twin'], bank[twin]['twin'] = twin, u['key']

        sets = {'bank': ordered(bank.values()), 'concept': ordered(concept.values())}
        entries = {}  # всё, что можно оценить: ключ -> (вид, единица, пример)
        for units in sets.values():
            for u in units:
                entries[u['key']] = (u['type'], u, u['examples'][0])
                if u['type'] == 'prototype':
                    for e in u['examples']:
                        entries[e['key']] = ('example', u, e)
        return {'topics': topics, 'extra': list(extra.values()), 'taskTitles': task_titles(topics), 'levels': [x['name'] for x in curriculum['levels']],
                'sets': sets, 'entries': entries}


DATA = Data()


# ------------------------------ оценки ------------------------------

class Ratings:
    """ratings.json. Файл перечитывается, если его поменяли снаружи; пишется целиком через временный файл"""

    def __init__(self, path: Path):
        self.path = path
        self.lock = threading.Lock()
        self.stamp = None
        self.items: dict[str, dict] = {}

    def _sync(self):
        try:
            st = self.path.stat()
        except FileNotFoundError:
            self.items, self.stamp = {}, None
            return
        stamp = (st.st_mtime_ns, st.st_size)
        if stamp == self.stamp:
            return
        try:
            items = json.loads(self.path.read_text(encoding='utf-8'))['ratings']
            if not isinstance(items, dict):
                raise ValueError('ratings — не объект')
        except (ValueError, KeyError, TypeError) as e:
            # испорченный файл не затираем: в нём может быть чужая правка
            raise ApiError(500, f'ratings.json не читается ({e}). Исправьте или уберите файл — поверх него ничего не пишется')
        self.items, self.stamp = items, stamp

    def all(self) -> dict[str, dict]:
        with self.lock:
            self._sync()
            return dict(self.items)

    def put(self, key: str, value: dict | None):
        with self.lock:
            self._sync()
            items = dict(self.items)
            if value is None:
                items.pop(key, None)
            else:
                items[key] = value
            body = {'version': 1, 'updated': now(), 'ratings': dict(sorted(items.items()))}
            tmp = self.path.with_name(self.path.name + '.tmp')
            with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(body, f, ensure_ascii=False, indent=1)
                f.write('\n')
                f.flush()
                os.fsync(f.fileno())
            for attempt in range(6):  # на Windows замена срывается, пока файл открыт у другой программы
                try:
                    os.replace(tmp, self.path)
                    break
                except PermissionError:
                    if attempt == 5:
                        raise ApiError(500, 'ratings.json занят другой программой')
                    time.sleep(0.05 * 2 ** attempt)
            st = self.path.stat()
            self.items, self.stamp = items, (st.st_mtime_ns, st.st_size)


RATINGS = Ratings(HERE / 'ratings.json')


def now() -> str:
    return datetime.now().astimezone().isoformat(timespec='seconds')


def rating_view(ratings: dict, key: str, ex: dict) -> dict | None:
    """Оценка для страницы; changed — текст вопроса поменялся после оценки"""
    r = ratings.get(key)
    if r is None:
        return None
    return {'verdict': r.get('verdict'), 'reasons': r.get('reasons', []), 'comment': r.get('comment', ''),
            'changed': r.get('q') is not None and (r['q'], r.get('answer')) != (ex['q'], ex['options'][0])}


# ------------------------------ запросы ------------------------------

def one(params: dict, name: str, default: str = '') -> str:
    return params.get(name, [default])[0]


def get_set(data: dict, params: dict) -> list[dict]:
    units = data['sets'].get(one(params, 'set', 'bank'))
    if units is None:
        raise ApiError(400, 'Неизвестный набор')
    return [u for u in units if in_scope(u, params)]


def in_scope(item: dict, params: dict) -> bool:
    """Оцениваем только темы ЕГЭ: у темы в curriculum.json есть номера заданий. all=1 — показать и базовые"""
    return bool(item['tasks']) or one(params, 'all') == '1'


def int_param(params: dict, name: str, default: int, top: int) -> int:
    try:
        return max(0, min(top, int(one(params, name, str(default)))))
    except ValueError:
        raise ApiError(400, f'{name}: нужно число')


def verdict_of(ratings: dict, key: str) -> str | None:
    return ratings.get(key, {}).get('verdict')


def tally(units: list[dict], ratings: dict, flagged: dict) -> dict:
    """Числа для обзора. rated считается в карточках: шаблон — одна карточка, вопрос урока — одна"""
    out = {'questions': 0, 'fromLessons': 0, 'generated': 0, 'prototypes': 0, 'figures': 0, 'units': len(units),
           'rated': 0, 'keep': 0, 'fix': 0, 'remove': 0, 'flagged': 0}
    for u in units:
        n = len(u['examples'])
        out['questions'] += n
        out['figures'] += sum(1 for e in u['examples'] if e['figure'])
        if u['type'] == 'prototype':
            out['prototypes'] += 1
            out['generated'] += n
        else:
            out['fromLessons'] += n
        v = verdict_of(ratings, u['key'])
        if v:
            out['rated'] += 1
            out[v] += 1
        out['flagged'] += flagged.get(u['key'], 0)
    return out


def flagged_examples(ratings: dict) -> dict[str, int]:
    out: dict[str, int] = {}
    for r in ratings.values():
        if r.get('type') == 'example' and r.get('verdict'):
            out[r.get('prototype')] = out.get(r.get('prototype'), 0) + 1
    return out


def api_overview(params):
    data, ratings = DATA.get(), RATINGS.all()
    units = get_set(data, params)
    flagged = flagged_examples(ratings)
    by_topic: dict[str, list] = {}
    for u in units:
        by_topic.setdefault(u['topic'], []).append(u)

    def numbers(t):
        return sorted({*t['tasks'], *(n for u in by_topic.get(t['id'], []) for n in u['tasks'])})

    def row(t):
        own = by_topic.get(t['id'], [])
        by_lesson: dict[str, list] = {}
        for u in own:
            by_lesson.setdefault(u['lesson'], []).append(u)
        return {'id': t['id'], 'name': t['name'], 'level': t['level'], 'tasks': numbers(t), **tally(own, ratings, flagged),
                'lessons': [{**x, **tally(by_lesson.get(x['id'], []), ratings, flagged)} for x in t['lessons']
                            if in_scope(t, params) or x['id'] in by_lesson]}

    shown = {u['key'] for u in units}
    outside = 0  # оценки базовых тем: лежат в файле, но в прогресс не идут
    for key, r in ratings.items():
        entry = data['entries'].get(key)
        if entry and r.get('verdict') and entry[1]['set'] == one(params, 'set', 'bank') and entry[1]['key'] not in shown:
            outside += 1
    topics = [t for t in data['topics'] if in_scope(t, params) or t['id'] in by_topic]
    return {'levels': data['levels'], 'total': tally(units, ratings, flagged), 'outside': outside,
            'stale': DATA.error,
            'tasks': [{'number': n, 'title': data['taskTitles'].get(n, '')} for n in sorted({n for t in topics for n in numbers(t)})],
            'topics': [row(t) for t in topics],
            'extra': [row(t) for t in data['extra'] if t['id'] in by_topic],
            'orphans': sorted(k for k in ratings if k not in data['entries'])}


def select(data, ratings, params) -> list[tuple[dict, list[dict]]]:
    """Карточки под фильтры и их подходящие примеры"""
    topic, lesson, level, figure = (one(params, k) for k in ('topic', 'lesson', 'level', 'figure'))
    task = one(params, 'task')
    source, rating, words = one(params, 'source'), one(params, 'rating'), norm(one(params, 'q')).split()
    flagged = flagged_examples(ratings) if rating == 'flagged' else {}
    out = []
    for u in get_set(data, params):
        if topic and u['topic'] != topic or lesson and u['lesson'] != lesson or level and str(u['level']) != level:
            continue
        if task and task not in map(str, u['tasks']):
            continue
        if source and u['type'] != source:
            continue
        if rating:
            v = verdict_of(ratings, u['key'])
            ok = (v is None if rating == 'none' else v is not None if rating == 'any'
                  else u['key'] in flagged if rating == 'flagged'
                  else bool(ratings.get(u['key'], {}).get('comment')) if rating == 'comment' else v == rating)
            if not ok:
                continue
        examples = u['examples']
        if figure:
            examples = [e for e in examples if bool(e['figure']) == (figure == 'yes')]
        if words:
            examples = [e for e in examples if all(w in e['_text'] for w in words)]
        if rating == 'flagged' and u['type'] == 'prototype':
            examples = [e for e in examples if verdict_of(ratings, e['key'])]
        if examples:
            out.append((u, examples))
    return out


def example_view(ratings, u, e) -> dict:
    v = {k: x for k, x in e.items() if k != '_text'}
    v['rating'] = rating_view(ratings, e['key'], e) if u['type'] == 'prototype' else None
    return v


def unit_view(ratings, u, examples, shown) -> dict:
    v = {k: x for k, x in u.items() if k != 'examples'}
    v['count'] = len(u['examples'])
    v['matched'] = len(examples)
    v['rating'] = rating_view(ratings, u['key'], u['examples'][0])
    v['twinVerdict'] = verdict_of(ratings, u['twin']) if 'twin' in u else None
    v['examples'] = [example_view(ratings, u, e) for e in examples[:shown]]
    return v


def api_units(params):
    """Страница списка. after — ключ последней показанной карточки: оценки по ходу дела не сдвигают список"""
    data, ratings = DATA.get(), RATINGS.all()
    found = select(data, ratings, params)
    after, limit = one(params, 'after'), int_param(params, 'limit', 20, 100)
    rest = found
    if after:
        pos = {u['key']: i for i, u in enumerate(get_set(data, params))}
        if after not in pos:
            raise ApiError(409, 'Вопросы изменились, обновите страницу')
        rest = [x for x in found if pos[x[0]['key']] > pos[after]]
    return {'total': len(found), 'questions': sum(len(ex) for _, ex in found),
            'rated': sum(1 for u, _ in found if verdict_of(ratings, u['key'])),
            'more': len(rest) > limit,
            'units': [unit_view(ratings, u, ex, 4) for u, ex in rest[:limit]]}


def api_queue(params):
    return {'keys': [u['key'] for u, _ in select(DATA.get(), RATINGS.all(), params)]}


def api_unit(params):
    """Одна карточка: для ленты и кнопки «ещё примеры» (offset, limit)"""
    data, ratings = DATA.get(), RATINGS.all()
    entry = data['entries'].get(one(params, 'key'))
    if entry is None or entry[0] == 'example':
        raise ApiError(404, 'Такого вопроса нет — возможно, набор пересобрали')
    u = entry[1]
    narrow = {k: params[k] for k in ('q', 'figure', 'rating') if k in params}
    found = dict((x['key'], ex) for x, ex in select(data, ratings, {'set': [u['set']], 'topic': [u['topic']], 'all': ['1'], **narrow}))
    examples = found.get(u['key'], u['examples'])
    offset, limit = int_param(params, 'offset', 0, 10 ** 6), int_param(params, 'limit', 4, 50)
    v = unit_view(ratings, u, examples, 0)
    v['examples'] = [example_view(ratings, u, e) for e in examples[offset:offset + limit]]
    return v


def api_rate(body: dict):
    data = DATA.get()
    key = body.get('key')
    entry = data['entries'].get(key) if isinstance(key, str) else None
    if entry is None:
        raise ApiError(404, 'Такого вопроса нет — возможно, набор пересобрали')
    type_, u, e = entry
    verdict, reasons, comment = body.get('verdict'), body.get('reasons') or [], body.get('comment') or ''
    if verdict is not None and verdict not in VERDICTS:
        raise ApiError(400, 'Неизвестная оценка')
    if not isinstance(reasons, list) or any(r not in REASONS for r in reasons):
        raise ApiError(400, 'Неизвестная причина')
    if not isinstance(comment, str) or len(comment) > MAX_COMMENT:
        raise ApiError(400, f'Комментарий длиннее {MAX_COMMENT} знаков')
    comment = comment.strip()
    if verdict is None and not reasons and not comment:
        RATINGS.put(key, None)
        return {'saved': True}
    value = {'set': u['set'], 'type': type_, 'verdict': verdict, 'reasons': [r for r in REASONS if r in reasons],
             'comment': comment, 'topic': u['topicName'], 'lesson': u['lesson'], 'source': u['source'],
             'q': e['q'], 'answer': e['options'][0], 'updated': now()}
    if type_ == 'example':
        value['prototype'] = u['key']
    RATINGS.put(key, value)
    return {'saved': True}


GET_API = {'/api/overview': api_overview, '/api/units': api_units, '/api/queue': api_queue, '/api/unit': api_unit,
           '/api/ping': lambda params: {'app': 'review-rating'}}


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    server_version = 'ReviewRating'

    def log_message(self, fmt, *args):
        if len(args) > 1 and str(args[1])[:1] in '45':  # в консоль — только ошибки
            super().log_message(fmt, *args)

    def send(self, status: int, body: bytes, mime: str, **headers):
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-cache')
        self.send_header('X-Content-Type-Options', 'nosniff')
        for k, v in headers.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def send_json(self, status: int, value):
        self.send(status, json.dumps(value, ensure_ascii=False).encode('utf-8'), 'application/json; charset=utf-8')

    def local(self) -> bool:
        """Чужой сайт в том же браузере не должен дотянуться до сервера: проверяем Host и Origin"""
        port = self.server.server_address[1]
        hosts = {f'127.0.0.1:{port}', f'localhost:{port}'}
        origin = self.headers.get('Origin')
        return self.headers.get('Host') in hosts and (origin is None or origin in {f'http://{h}' for h in hosts})

    def run(self, action):
        try:
            if not self.local():
                raise ApiError(403, 'Доступ только с этого компьютера')
            self.send_json(200, action())
        except ApiError as e:
            self.send_json(e.status, {'error': str(e)})
        except (ConnectionError, TimeoutError):
            self.close_connection = True
        except Exception as e:  # noqa: BLE001 — страница должна узнать, что запрос не выполнен
            self.log_error('%s: %s', type(e).__name__, e)
            self.send_json(500, {'error': f'{type(e).__name__}: {e}'})

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path in GET_API:
            return self.run(lambda: GET_API[url.path](parse_qs(url.query)))
        if url.path == '/':
            return self.send(302, b'', 'text/plain', Location=START_URL + ('?all=1' if one(parse_qs(url.query), 'all') == '1' else ''))
        path = self.static_path(unquote(url.path))
        if path is None:
            return self.send_json(404, {'error': 'Нет такого файла'})
        mime = MIME.get(path.suffix) or mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
        self.send(200, path.read_bytes(), mime)

    do_HEAD = do_GET

    @staticmethod
    def static_path(url_path: str) -> Path | None:
        rel = url_path.lstrip('/')
        if '\\' in rel or ':' in rel or '\0' in rel or '..' in rel.split('/'):
            return None
        for mount in MOUNTS:
            if rel == mount or mount.endswith('/') and rel.startswith(mount):
                path, base = (ROOT / rel).resolve(), (ROOT / mount).resolve()
                if path.is_file() and (path == base or base in path.parents):
                    return path
        return None

    def do_POST(self):
        # тело читаем до любых проверок, иначе оно останется в соединении
        try:
            size = int(self.headers.get('Content-Length', ''))
        except ValueError:
            size = -1
        if not 0 <= size <= MAX_BODY:
            self.close_connection = True
            return self.send_json(413, {'error': 'Неверный размер запроса'})
        raw = self.rfile.read(size)

        def action():
            if urlsplit(self.path).path != '/api/rate':
                raise ApiError(404, 'Нет такого адреса')
            if self.headers.get_content_type() != 'application/json':
                raise ApiError(415, 'Нужен application/json')
            try:
                body = json.loads(raw)
            except ValueError:
                raise ApiError(400, 'Не JSON')
            if not isinstance(body, dict):
                raise ApiError(400, 'Нужен объект')
            return api_rate(body)
        self.run(action)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    # на Windows с этим флагом второй сервер молча занял бы тот же порт
    allow_reuse_address = os.name != 'nt'


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
    parser = argparse.ArgumentParser(description='Оценка вопросов быстрого повторения')
    parser.add_argument('--port', type=int, default=8215)
    port = parser.parse_args().port
    try:
        server = Server(('127.0.0.1', port), Handler)
    except OSError as e:
        sys.exit(f'Порт {port} занят — возможно, сервер уже запущен: http://127.0.0.1:{port}/ ({e})')
    data = DATA.get()
    for name, units in data['sets'].items():
        print(f"{name}: вопросов {sum(len(u['examples']) for u in units)}, карточек {len(units)}")
    print(f'Открыть: http://127.0.0.1:{port}/   Оценки: {RATINGS.path}   Остановить: Ctrl+C')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
