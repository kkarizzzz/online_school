"""Массовая озвучка уроков ElevenLabs по сценариям — заранее, до того как готовы видеосцены.

    py -3.12 video/engine/voice_all.py              # все уроки по порядку программы, пока хватает символов
    py -3.12 video/engine/voice_all.py --dry-run    # только посчитать, сколько символов нужно
    py -3.12 video/engine/voice_all.py 1.1 2.3.1    # только эти темы / уроки

Фразы кэшируются там же и так же, как в build.py (по тексту), поэтому при сборке ролика
из заготовки (scripts.py stub) озвучка берётся из кэша и второй раз не оплачивается.
Озвучка идёт, пока ElevenLabs не ответит, что кредиты кончились; после пополнения запустите скрипт снова —
он продолжит с этого места (готовые фразы в кэше).
"""
import argparse
import hashlib
import json
import re
import sys
import urllib.request

import build
import scripts

MODEL, SPEED, STABILITY, SIMILARITY, CONTEXT = "eleven_v4", 1.0, 0.7, 0.75, False


def clean(text):
    """Как stage.js: текст фразы из HTML со схлопнутыми пробелами"""
    return re.sub(r"\s+", " ", text).strip()


def cache_dir():
    env = build.read_env()
    voice = env.get("ELEVENLABS_CACHE_VOICE") or env.get("ELEVENLABS_VOICE_ID", "")
    tag = f"-st{STABILITY}-si{SIMILARITY}{'' if CONTEXT else '-noctx'}"
    return build.CACHE / "tts" / f"eleven-{voice}-{MODEL}@{SPEED}{tag}"


def remaining_chars():
    key = build.read_env().get("ELEVENLABS_API_KEY", "")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": key})
    with opener.open(req, timeout=30) as r:
        body = r.read()
    if body.lstrip()[:1] == b"<":
        raise SystemExit("ElevenLabs вернул страницу вместо ответа (похоже, «Access restricted») — включите VPN")
    sub = json.loads(body)
    return sub["character_limit"] - sub["character_count"]


def lessons_in_order(only):
    cur = json.loads(scripts.CURRICULUM.read_text(encoding="utf-8"))
    order = [l["id"] for t in cur["topics"] for l in t["lessons"]]
    parsed = {}
    for path in scripts.files([]):
        lesson = scripts.parse(path)
        parsed[lesson["id"]] = lesson
    ids = [i for i in order if i in parsed]
    if only:
        ids = [i for i in ids if any(i == o or i.startswith(o + ".") for o in only)]
    return [parsed[i] for i in ids]


def phrases(lesson):
    """Фразы роликов урока в порядке звучания: [[фразы ролика 1], [ролика 2], …]"""
    return [[clean(ln["say"]) for sc in step["scenes"] for ln in sc["lines"]]
            for step in lesson["steps"] if step["kind"] == "video"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cache = cache_dir()
    done_lessons, todo_total = 0, 0

    for lesson in lessons_in_order(args.ids):
        if any((build.ROOT / "video" / "lessons" / lesson["id"]).glob("*.html")):
            continue  # у урока уже есть сцены — его озвучка идёт через build.py
        videos = phrases(lesson)
        todo = [p for v in videos for p in v
                if not (cache / (hashlib.sha1(p.encode("utf-8")).hexdigest()[:16] + ".wav")).exists()]
        chars = sum(len(p) for p in todo)
        if not todo:
            continue
        todo_total += chars
        if args.dry_run:
            continue
        print(f"{lesson['id']:>8}  {lesson['title'][:50]:50}  {len(todo):3} фраз, {chars:5} симв.", flush=True)
        try:
            for video in videos:
                build.tts_eleven(video, MODEL, SPEED, STABILITY, SIMILARITY, CONTEXT)
        except SystemExit as e:
            # кредиты считаются не по символам (у v4 дешевле), поэтому заранее не гадаем — останавливаемся по ответу API
            print(f"\nСтоп на уроке {lesson['id']}: {str(e)[:220]}\nГотовые фразы в кэше — после пополнения запустите снова.")
            break
        done_lessons += 1
    if args.dry_run:
        print(f"Нужно озвучить: {todo_total} символов")
    else:
        print(f"\nОзвучено уроков: {done_lessons}")


if __name__ == "__main__":
    sys.exit(main())
