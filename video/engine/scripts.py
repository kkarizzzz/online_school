"""Сценарии уроков (video/scripts/<тема>/<урок>.md): проверка и выгрузки.

    python video/engine/scripts.py check [1.1.1 1.2 ...]     # разбор и проверка (без аргументов — все)
    python video/engine/scripts.py voice [ids]               # текст для ElevenLabs -> video/voice/elevenlabs/
    python video/engine/scripts.py stub  <id> [--force]      # HTML-заготовки роликов -> video/lessons/<id>/
    python video/engine/scripts.py content <id> [--force]    # шаги урока -> lesson_content.json
    python video/engine/scripts.py review                    # банк быстрого повторения -> review_bank.json
    python video/engine/scripts.py stats                     # сколько уроков, роликов и минут озвучки готово

id — урок (1.1.1) или тема (1.1). Формат сценария описан в video/scripts/README.md.
Работает на голом Python, без зависимостей.
"""
import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

import mathexpr
import review_bank
import review_gen

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "video" / "scripts"
LESSONS = ROOT / "video" / "lessons"
VOICE = ROOT / "video" / "voice" / "elevenlabs"
MEDIA = ROOT / "frontend" / "public" / "media" / "lessons"
CONTENT = ROOT / "backend" / "app" / "scripts" / "content" / "lesson_content.json"
REVIEW_BANK = ROOT / "backend" / "app" / "scripts" / "content" / "review_bank.json"
CURRICULUM = ROOT / "backend" / "app" / "scripts" / "content" / "curriculum.json"
WORDS_PER_SEC = 2.3  # темп озвучки, по пилотному уроку 1.10.2

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


class ScriptError(Exception):
    pass


def parse(path):
    """Разбирает сценарий в словарь той же формы, что шаги lesson_content.json, плюс сцены роликов."""
    lesson = {"id": None, "title": None, "goal": "", "steps": []}
    step = scene = item = None

    def fail(n, msg):
        raise ScriptError(f"{path.relative_to(ROOT)}:{n}: {msg}")

    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("<!--"):
            continue
        if line.startswith("# "):
            m = re.match(r"#\s+(\S+)\s+·\s+(.+)", line)
            if not m:
                fail(n, "заголовок урока: «# 1.1.1 · Название»")
            lesson["id"], lesson["title"] = m.groups()
        elif line.startswith("Цель:"):
            lesson["goal"] = line[5:].strip()
        elif line.startswith("## "):
            item = scene = None
            m = re.match(r"##\s+Видео\s+(\S+)\s+·\s+(.+)", line)
            if m:
                step = {"kind": "video", "stem": m[1], "title": m[2], "scenes": [], "questions": []}
            else:
                m = re.match(r"##\s+Практика\s+·\s+(.+)", line)
                if not m:
                    fail(n, "раздел: «## Видео <stem> · Название» или «## Практика · Название»")
                step = {"kind": "practice", "title": m[1], "intro": "", "tasks": []}
            lesson["steps"].append(step)
        elif line.startswith("### "):
            if not step or step["kind"] != "video":
                fail(n, "сцена вне раздела «## Видео»")
            item = None
            scene = {"name": line[4:].strip(), "visual": [], "lines": []}
            step["scenes"].append(scene)
        elif line.startswith("Вступление:"):
            if not step or step["kind"] != "practice":
                fail(n, "«Вступление:» бывает только у практики")
            step["intro"] = line[11:].strip()
        elif line.startswith("@"):
            if not scene or item:
                fail(n, "описание кадра «@» должно стоять внутри сцены")
            scene["visual"].append(line[1:].strip())
        elif line.startswith(">"):
            if not scene or item:
                fail(n, "фраза «>» должна стоять внутри сцены")
            say, _, sub = line[1:].partition("||")
            scene["lines"].append({"say": say.strip(), "sub": sub.strip() or None})
        elif line.startswith("?"):
            if not step:
                fail(n, "вопрос вне раздела")
            scene = None
            if line.startswith("?=") or line.startswith("?:"):
                # ?= ответ-число, ?: ответ-выражение с буквами
                item = {"type": "input" if line[1] == "=" else "expr", "q": line[2:].strip(), "answer": []}
            else:
                item = {"type": "choice", "q": line[1:].strip(), "options": []}
            (step["questions"] if step["kind"] == "video" else step["tasks"]).append(item)
        elif line[0] in "-+~=≡%" and item is not None:
            mark, text = line[0], line[1:].strip()
            if mark == "%":
                forms = {"раскрыть": "expanded", "разложить": "factored"}
                if item["type"] != "expr" or text not in forms:
                    fail(n, "«% раскрыть» или «% разложить» бывает только у задач «?:»")
                item["form"] = forms[text]
            elif mark == "≡":
                if item["type"] == "choice":
                    fail(n, "«≡ выражение» бывает только у задач с вводом")
                item["source"] = text
            elif mark == "~":
                item["hint"] = text
            elif mark == "=":
                item["explain"] = text
            elif item["type"] in ("input", "expr"):
                if mark != "+":
                    fail(n, "у задачи с вводом ответ задаётся строкой «+ ответ ; вариант записи»")
                item["answer"] += [a.strip() for a in text.split(";") if a.strip()]
            else:
                if mark == "+":
                    if "correct" in item:
                        fail(n, "в вопросе два правильных варианта")
                    item["correct"] = len(item["options"])
                item["options"].append(text)
        else:
            fail(n, f"не понимаю строку: {line[:60]}")
    if not lesson["id"]:
        raise ScriptError(f"{path.relative_to(ROOT)}: нет заголовка урока")
    return lesson


# ---------- проверка ----------

DRAFT = re.compile(r"\.\.\.")  # следы черновика в тексте
def answer_problems(where, it):
    """Ответы задач с вводом: читаются ли сайтом (MathAnswer.ts), число ли у ?=, равносильны ли «≡ исходному»"""
    out, nodes = [], []
    for a in it["answer"]:
        try:
            node = mathexpr.parse(a)
        except mathexpr.MathError as e:
            out.append(f"{where}: ответ «{a}» не читается ({e})")
            continue
        if it["type"] == "input" and mathexpr.variables(node):
            out.append(f"{where}: в ответе-числе «{a}» есть буквы — нужна задача «?:»")
        nodes.append((a, node))
    if it.get("source"):
        try:
            src = mathexpr.parse(it["source"])
            for a, node in nodes:
                if not mathexpr.equivalent(src, node):
                    out.append(f"{where}: ответ «{a}» не равен исходному «{it['source']}»")
            if it["type"] == "expr" and nodes and mathexpr.accepted(src, [n for _, n in nodes], it.get("form")):
                out.append(f"{where}: условие «{it['source']}» засчитается как ответ — нужна «% раскрыть» или «% разложить»")
        except mathexpr.MathError as e:
            out.append(f"{where}: «≡ {it['source']}» не читается ({e})")
    form = it.get("form")
    for a, node in nodes:
        if form == "expanded" and not mathexpr.is_expanded(node):
            out.append(f"{where}: ответ «{a}» не в раскрытом виде, а задача требует «% раскрыть»")
        if form == "factored" and not mathexpr.is_factored(node):
            out.append(f"{where}: ответ «{a}» не разложен на множители, а задача требует «% разложить»")
    for a, node in nodes[1:]:
        if not mathexpr.equivalent(nodes[0][1], node):
            out.append(f"{where}: варианты ответа «{nodes[0][0]}» и «{a}» не равны")
    return out
VOICE_BAD =re.compile(r"[0-9A-Za-z=+^/×·<>≤≥≠√∞πα-ω_{}\[\]%№]")


def problems(lesson):
    out = []
    stems = set()
    for step in lesson["steps"]:
        where = f"{step['kind']} «{step['title']}»"
        if step["kind"] == "video":
            if step["stem"] in stems:
                out.append(f"{where}: stem {step['stem']} повторяется")
            stems.add(step["stem"])
            if not re.fullmatch(r"[a-z0-9-]+", step["stem"]):
                out.append(f"{where}: stem только из a-z, 0-9 и дефиса")
            for scene in step["scenes"]:
                if not scene["lines"]:
                    out.append(f"{where} / {scene['name']}: нет фраз")
                if not scene["visual"]:
                    out.append(f"{where} / {scene['name']}: нет описания кадра")
                if DRAFT.search(" ".join(scene["visual"] + [ln["say"] for ln in scene["lines"]])):
                    out.append(f"{where} / {scene['name']}: черновая пометка в сцене")
                for ln in scene["lines"]:
                    bad = set(VOICE_BAD.findall(ln["say"]))
                    if bad:
                        out.append(f"{where}: в озвучке символы {''.join(sorted(bad))} — пишите словами: {ln['say'][:50]}…")
                    if len(ln["say"].split()) > 36:
                        out.append(f"{where}: длинная фраза ({len(ln['say'].split())} слов): {ln['say'][:50]}…")
            secs = video_seconds(step)
            if not 20 <= secs <= 120:
                out.append(f"{where}: ~{secs:.0f} с озвучки (норма 30–90)")
        items = step.get("questions", []) + step.get("tasks", [])
        for it in items:
            text = " ".join([it["q"], it.get("explain", ""), it.get("hint", "")] + it.get("options", []))
            if DRAFT.search(text):
                out.append(f"{where}: черновая пометка в задаче: {it['q'][:50]}")
            if it["type"] == "choice":
                if len(it["options"]) < 2 or "correct" not in it:
                    out.append(f"{where}: у вопроса нет вариантов или правильного ответа: {it['q'][:50]}")
            elif not it["answer"]:
                out.append(f"{where}: у задачи нет ответа: {it['q'][:50]}")
            else:
                out += answer_problems(where, it)
            if "explain" not in it:
                out.append(f"{where}: нет объяснения «=»: {it['q'][:50]}")
    return out


def video_seconds(step):
    words = sum(len(ln["say"].split()) for sc in step["scenes"] for ln in sc["lines"])
    return words / WORDS_PER_SEC + 0.6 * len(step["scenes"])


# ---------- выгрузки ----------

def export_voice(lesson):
    """Две формы: .txt — ролик целиком для вставки в ElevenLabs, .jsonl — по фразам с ключом кэша build.py."""
    VOICE.mkdir(parents=True, exist_ok=True)
    txt, rows = [f"# {lesson['id']} · {lesson['title']}\n"], []
    for step in lesson["steps"]:
        if step["kind"] != "video":
            continue
        txt.append(f"\n## {step['stem']} · {step['title']}  (~{video_seconds(step):.0f} с)\n")
        phrases = [ln["say"] for sc in step["scenes"] for ln in sc["lines"]]
        txt.append(' <break time="0.6s" />\n'.join(phrases) + "\n")
        for i, p in enumerate(phrases, 1):
            rows.append({"stem": step["stem"], "n": i, "text": p,
                         "key": hashlib.sha1(p.encode("utf-8")).hexdigest()[:16]})
    (VOICE / f"{lesson['id']}.txt").write_text("".join(txt), encoding="utf-8", newline="\n")
    (VOICE / f"{lesson['id']}.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")


def export_stub(lesson, force):
    """HTML-заготовка ролика: сцены, фразы и описание кадра. Визуал дописывается по описанию."""
    out = LESSONS / lesson["id"]
    out.mkdir(parents=True, exist_ok=True)
    for step in lesson["steps"]:
        if step["kind"] != "video":
            continue
        path = out / f"{step['stem']}.html"
        if path.exists() and not force:
            print(f"  {path.relative_to(ROOT)} уже есть — пропускаю (--force перезапишет)")
            continue
        parts = []
        for i, sc in enumerate(step["scenes"], 1):
            says = []
            for ln in sc["lines"]:
                sub = f' data-sub="{html.escape(ln["sub"])}"' if ln["sub"] else ""
                says.append(f'    <p class="say"{sub}>{html.escape(ln["say"], quote=False)}</p>')
            visual = "\n".join(f"         {v}" for v in sc["visual"])
            head = f'    <div class="eyebrow" data-at="0">Урок {lesson["id"]} · {html.escape(lesson["title"])}</div>' if i == 1 \
                else f'    <div class="eyebrow" data-at="0">Шаг {i - 1:02d}</div>'
            parts.append(
                f"  <!-- {i}. {sc['name']}\n       КАДР:\n{visual}\n  -->\n"
                f'  <section class="scene"{" data-poster" if i == 2 else ""}>\n'
                + "\n".join(says) + "\n" + head + "\n"
                f'    <div class="h" data-at="0+0.2">{html.escape(sc["name"])}</div>\n'
                f"    <!-- TODO: визуал по описанию КАДР, привязка data-at / data-hl к фразам -->\n"
                f"  </section>\n")
        path.write_text(
            '<!doctype html>\n<html lang="ru">\n<head>\n<meta charset="utf-8">\n'
            f"<title>{html.escape(step['title'])}</title>\n"
            '<link rel="stylesheet" href="../../engine/stage.css">\n</head>\n'
            f'<body data-brand="ЕГЭ · Математика">\n<div id="stage">\n\n' + "\n".join(parts)
            + '\n</div>\n<script src="../../engine/stage.js"></script>\n</body>\n</html>\n',
            encoding="utf-8", newline="\n")
        print(f"  {path.relative_to(ROOT)}")


def public(item):
    """Задача без служебных полей сценария (≡ source)"""
    return {k: v for k, v in item.items() if k != "source"}


def export_content(lesson, force, data):
    """Шаги урока в словарь lesson_content (data). Ролик без mp4 помечается ready: false —
    сайт покажет вместо плеера текст сценария. У смонтированных роликов сохраняется
    длительность, которую записал build.py."""
    if lesson["id"] in data and not force:
        print(f"  {lesson['id']} уже есть в lesson_content.json — пропускаю (--force перезапишет)")
        return
    built = {s["src"]: s for s in data.get(lesson["id"], {}).get("steps", []) if s["kind"] == "video"}
    steps = []
    for step in lesson["steps"]:
        if step["kind"] == "video":
            src = f"/media/lessons/{step['stem']}.mp4"
            ready = (MEDIA / f"{step['stem']}.mp4").exists()
            duration = built[src]["duration"] if ready and src in built else round(video_seconds(step))
            item = {
                "kind": "video", "title": step["title"],
                "src": src, "poster": f"/media/lessons/{step['stem']}.jpg",
                "duration": duration,
                "transcript": [ln["sub"] or ln["say"] for sc in step["scenes"] for ln in sc["lines"]],
                "questions": [public(q) for q in step["questions"]],
            }
            if not ready:
                item["ready"] = False
            steps.append(item)
        else:
            steps.append({"kind": "practice", "title": step["title"], "intro": step["intro"], "tasks": [public(q) for q in step["tasks"]]})
    data[lesson["id"]] = {"title": lesson["title"], "goal": lesson["goal"], "steps": steps}


# ---------- выбор файлов ----------

def files(ids):
    allf = sorted(SCRIPTS.glob("*/*.md"), key=lambda p: [int(x) for x in p.stem.split(".")])
    if not ids:
        return allf
    return [p for p in allf if any(p.stem == i or p.stem.startswith(i + ".") for i in ids)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "voice", "stub", "content", "review", "stats"])
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    paths = files(args.ids)
    if args.cmd == "review":
        cur = json.loads(CURRICULUM.read_text(encoding="utf-8"))
        bank = review_bank.build([parse(p) for p in paths], cur) + review_gen.build(cur)
        # по вопросу на строку: файл большой, а так диффы остаются читаемыми
        lines = ",\n".join(json.dumps(q, ensure_ascii=False) for q in bank)
        REVIEW_BANK.write_text(f"[\n{lines}\n]\n", encoding="utf-8", newline="\n")
        kinds = {k: sum(q["kind"] == k for q in bank) for k in ("theory", "calc")}
        levels = [sum(q["level"] == lv for q in bank) for lv in range(4)]
        easy = sum(q.get("easy", False) for q in bank)
        print(f"review_bank.json: {len(bank)} вопросов, из них лёгких {easy} "
              f"(теория {kinds['theory']}, вычисления {kinds['calc']}; по уровням {levels})")
        return
    if args.cmd == "stats":
        cur = json.loads(CURRICULUM.read_text(encoding="utf-8"))
        total = sum(len(t["lessons"]) for t in cur["topics"])
        lessons = [parse(p) for p in paths]
        vids = [s for l in lessons for s in l["steps"] if s["kind"] == "video"]
        secs = sum(video_seconds(v) for v in vids)
        print(f"уроков со сценарием: {len(lessons)} из {total}; роликов: {len(vids)}; озвучки ~{secs / 60:.0f} мин")
        done = {l["id"] for l in lessons}
        for t in cur["topics"]:
            have = sum(l["id"] in done for l in t["lessons"])
            mark = "✓" if have == len(t["lessons"]) else ("…" if have else " ")
            print(f"  {mark} {t['id']:5} {have}/{len(t['lessons'])}  {t['name']}")
        return

    bad = 0
    content = json.loads(CONTENT.read_text(encoding="utf-8")) if args.cmd == "content" else None
    for p in paths:
        try:
            lesson = parse(p)
        except ScriptError as e:
            print(f"✗ {e}")
            bad += 1
            continue
        if lesson["id"] != p.stem:
            print(f"✗ {p.name}: в заголовке id {lesson['id']}")
            bad += 1
        if args.cmd == "check":
            errs = problems(lesson)
            vids = [s for s in lesson["steps"] if s["kind"] == "video"]
            secs = sum(video_seconds(v) for v in vids)
            print(f"{'✗' if errs else '✓'} {lesson['id']:8} {len(vids)} видео, ~{secs:.0f} с  {lesson['title']}")
            for e in errs:
                print(f"    {e}")
            bad += bool(errs)
        elif args.cmd == "voice":
            export_voice(lesson)
            print(f"  {lesson['id']} -> video/voice/elevenlabs/{lesson['id']}.txt")
        elif args.cmd == "stub":
            export_stub(lesson, args.force)
        elif args.cmd == "content":
            export_content(lesson, args.force, content)
    if content is not None and not bad:
        CONTENT.write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"lesson_content.json: {len(content)} уроков")
    if not paths:
        print("сценариев не найдено")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
