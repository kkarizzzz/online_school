"""Сборка роликов урока: HTML-сцены + озвучка -> mp4 с голосом, постер и обновлённый lesson_content.json.

    py -3.12 video/engine/build.py video/lessons/1.10.2               # все ролики урока
    py -3.12 video/engine/build.py video/lessons/1.10.2 --only log-1-definition
    py -3.12 video/engine/build.py video/lessons/1.10.2 --stills      # только контрольные кадры (быстро)
    py -3.12 video/engine/build.py video/lessons/1.10.2 --meta        # только duration/transcript, без рендера
    py -3.12 video/engine/build.py ... --music 0.06 --bed arp      # с тихой фоновой музыкой (по умолчанию без фона)
    py -3.12 video/engine/build.py ... --engine piper               # черновой голос Piper вместо ElevenLabs
    По умолчанию: ElevenLabs, модель eleven_v4, голос из .env, стабильность 0.7, без фоновой музыки.

Каждый ролик — отдельный <stem>.html в папке урока; результат кладётся в
frontend/public/media/lessons/<stem>.mp4 и .jpg, а в lesson_content.json у шага-видео
с тем же src обновляются duration и transcript.

Озвучка: Docker-образ zth-tts (video/engine/tts, Piper) или ElevenLabs (--engine eleven [--model ...],
ключ и голос — в .env корня проекта). Готовые фразы кэшируются
в video/build/tts/<голос>/ по хэшу текста, так что правка одной фразы переозвучивает только её.
"""
import argparse
import hashlib
import json
import math
import subprocess
import wave
from pathlib import Path

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

import sound

ROOT = Path(__file__).resolve().parents[2]
MEDIA = ROOT / "frontend" / "public" / "media" / "lessons"
CONTENT = ROOT / "backend" / "app" / "scripts" / "content" / "lesson_content.json"
CACHE = ROOT / "video" / "build"
FPS = 30
W, H = 1920, 1080


def tts(texts, voice, speed):
    """Озвучивает фразы (с кэшем) и возвращает пути к wav в том же порядке."""
    cache = CACHE / "tts" / f"{voice}@{speed}"
    cache.mkdir(parents=True, exist_ok=True)
    paths, jobs = [], []
    for text in texts:
        name = hashlib.sha1(text.encode("utf-8")).hexdigest()[:16] + ".wav"
        paths.append(cache / name)
        if not (cache / name).exists() and all(j["out"] != name for j in jobs):
            jobs.append({"text": text, "out": name})
    if jobs:
        (cache / "jobs.json").write_text(json.dumps(jobs, ensure_ascii=False), encoding="utf-8")
        print(f"  озвучка: {len(jobs)} фраз", flush=True)
        subprocess.run(
            ["docker", "run", "--rm", "-v", f"{cache}:/work", "zth-tts", voice, str(1 / speed)],
            check=True, stdout=subprocess.DEVNULL,
        )
    return paths


ELEVEN_API = "https://api.elevenlabs.io/v1/text-to-speech"


def read_env():
    """Ключи из .env в корне проекта (ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID); в git файл не попадает"""
    env = {}
    path = ROOT / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip("\"'")
    return env


# Паузы внутри фразы, чтобы слова не слипались: модели v2 и turbo/flash понимают метку <break time="…"/>
BREAK_MODELS = ("eleven_multilingual_v2", "eleven_turbo_v2", "eleven_turbo_v2_5", "eleven_flash_v2", "eleven_flash_v2_5")
BREAKS = [(" — ", 0.3), (": ", 0.3), ("; ", 0.3), ("… ", 0.5), ("... ", 0.5)]


def with_breaks(text, model):
    if model not in BREAK_MODELS:
        return text
    for mark, sec in BREAKS:
        text = text.replace(mark, f'{mark.rstrip()} <break time="{sec}s" /> ')
    return text


def tts_eleven(texts, model, speed, stability=0.5, similarity=0.8, context=True):
    """Озвучка ElevenLabs (с кэшем по тексту). Соседние фразы передаются как контекст — интонация связнее.
    Формат pcm_22050 совпадает с частотой микшера sound.py, поэтому пересэмплировать не нужно"""
    import time
    import urllib.error
    import urllib.request

    env = read_env()
    key, voice = env.get("ELEVENLABS_API_KEY", ""), env.get("ELEVENLABS_VOICE_ID", "")
    if not key.startswith("sk_") or not voice:
        raise SystemExit("В .env нужны ELEVENLABS_API_KEY (начинается с sk_) и ELEVENLABS_VOICE_ID")
    tag = "" if (stability, similarity, context) == (0.5, 0.8, True) else f"-st{stability}-si{similarity}{"" if context else "-noctx"}"
    # ELEVENLABS_CACHE_VOICE — тот же голос на другом аккаунте: кэш остаётся общим
    cache = CACHE / "tts" / f"eleven-{env.get('ELEVENLABS_CACHE_VOICE') or voice}-{model}@{speed}{tag}"
    cache.mkdir(parents=True, exist_ok=True)
    # системный прокси Windows ломает запросы — ходим напрямую
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    paths, todo = [], 0
    texts = [with_breaks(t, model) for t in texts]
    for i, text in enumerate(texts):
        path = cache / (hashlib.sha1(text.encode("utf-8")).hexdigest()[:16] + ".wav")
        paths.append(path)
        if path.exists():
            continue
        todo += 1
        body = {
            "text": text, "model_id": model,
            "voice_settings": {"stability": stability, "similarity_boost": similarity, "style": 0.0,
                               "use_speaker_boost": True, "speed": speed},
            "previous_text": texts[i - 1] if context and i else None,
            "next_text": texts[i + 1] if context and i + 1 < len(texts) else None,
        }
        req = urllib.request.Request(
            f"{ELEVEN_API}/{voice}?output_format=pcm_22050", data=json.dumps(body).encode("utf-8"),
            headers={"xi-api-key": key, "Content-Type": "application/json"},
        )
        for attempt in range(5):
            try:
                with opener.open(req, timeout=120) as r:
                    pcm = r.read()
                    kind = r.headers.get("Content-Type", "")
                # из некоторых стран ElevenLabs отвечает 200 и HTML-страницей «Access restricted» вместо звука
                if pcm.lstrip()[:1] == b"<" or "html" in kind or "json" in kind:
                    raise SystemExit("ElevenLabs вернул страницу вместо звука (похоже, «Access restricted» по региону) — "
                                     "включите VPN и запустите сборку снова; готовые фразы уже в кэше")
                break
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 4:  # лимит одновременных запросов — ждём и повторяем
                    time.sleep(2 + 3 * attempt)
                    continue
                raise SystemExit(f"ElevenLabs {e.code}: {e.read().decode('utf-8', 'replace')[:400]}")
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                if attempt == 4:  # сеть так и не ответила — готовые фразы уже в кэше, перезапуск продолжит
                    raise SystemExit(f"ElevenLabs недоступен: {e}")
                time.sleep(3 + 5 * attempt)
        with wave.open(str(path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sound.RATE)
            wf.writeframes(pcm)
    if todo:
        print(f"  озвучка ElevenLabs ({model}): {todo} фраз", flush=True)
    return paths


def wav_seconds(path):
    with wave.open(str(path)) as wf:
        return wf.getnframes() / wf.getframerate()


def build(page, html, args):
    stem = html.stem
    print(f"[{stem}]", flush=True)
    page.goto(html.as_uri() + "?capture")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(300)
    beats = page.evaluate("__beats()")
    flat = [b["text"] for scene in beats for b in scene]
    wavs = iter(tts_eleven(flat, args.model, args.speed, args.stability, args.similarity, args.context) if args.engine == "eleven" else tts(flat, args.voice, args.speed))
    paths = [[next(wavs) for _ in scene] for scene in beats]
    durs = [[wav_seconds(p) for p in scene] for scene in paths]
    tl = page.evaluate("(d) => __setVoice(d)", durs)
    duration = tl["duration"]

    if args.meta:
        return meta(stem, duration, beats)

    if args.stills:
        out = CACHE / "stills" / stem
        out.mkdir(parents=True, exist_ok=True)
        ends = page.evaluate("[...document.querySelectorAll('.scene')].map(s => s._start + s._dur - 0.7)")
        for i, t in enumerate(ends, 1):
            page.evaluate(f"__render({t})")
            page.screenshot(path=str(out / f"scene{i:02d}.png"))
        starts = page.evaluate("[...document.querySelectorAll('.scene')].map(s => s._start)")
        for i, t in enumerate(starts[1:], 2):  # середина шторки
            page.evaluate(f"__render({t})")
            page.screenshot(path=str(out / f"wipe{i:02d}.png"))
        for t in args.at or []:
            page.evaluate(f"__render({t})")
            page.screenshot(path=str(out / f"t{t:05.1f}.png"))
        print(f"  кадры -> {out}  ({duration:.1f} с)")
        return

    CACHE.mkdir(exist_ok=True)
    audio = CACHE / f"{stem}.wav"
    clips = [(t, p, d) for ts, ps, ds in zip(tl["starts"], paths, durs) for t, p, d in zip(ts, ps, ds)]
    sound.mix(clips, tl["events"], duration, audio,
              music=0 if args.no_music else args.music, sfx=0 if args.no_sfx else 1, bed=args.bed)

    media = args.out or MEDIA
    media.mkdir(parents=True, exist_ok=True)
    page.evaluate(f"__render({tl['poster']})")
    page.screenshot(path=str(media / f"{stem}.jpg"), type="jpeg", quality=82)

    ffmpeg = subprocess.Popen(
        [
            imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
            "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
            "-i", str(audio),
            "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "96k", "-shortest",
            "-movflags", "+faststart", str(media / f"{stem}.mp4"),
        ],
        stdin=subprocess.PIPE,
    )
    frames = int(duration * FPS)
    for f in range(frames + 1):
        page.evaluate(f"__render({f / FPS})")
        ffmpeg.stdin.write(page.screenshot(type="jpeg", quality=92))
        if f % (FPS * 15) == 0:
            print(f"  {f / FPS:5.1f} / {duration:.1f} с", flush=True)
    ffmpeg.stdin.close()
    if ffmpeg.wait():
        raise SystemExit("ffmpeg упал")

    return meta(stem, duration, beats)


def meta(stem, duration, beats):
    return stem, math.ceil(duration), [b["sub"] or b["text"] for scene in beats for b in scene]


def update_content(lesson_id, results):
    data = json.loads(CONTENT.read_text(encoding="utf-8"))
    steps = data[lesson_id]["steps"]
    for stem, duration, transcript in results:
        step = next((s for s in steps if s["kind"] == "video" and s["src"].endswith(f"/{stem}.mp4")), None)
        if step is None:
            print(f"  ! в {lesson_id} нет видео-шага с {stem}.mp4 — lesson_content не тронут")
            continue
        step["duration"] = duration
        step["transcript"] = transcript
        step.pop("ready", None)  # ролик смонтирован — сайт покажет плеер вместо текста сценария
    CONTENT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"lesson_content.json: обновлён урок {lesson_id}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lesson_dir", type=Path)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--at", type=float, nargs="*", help="со --stills: ещё кадры в эти секунды")
    ap.add_argument("--meta", action="store_true", help="только duration и transcript в lesson_content.json, без рендера")
    ap.add_argument("--engine", choices=["piper", "eleven"], default="eleven", help="eleven — голос из .env через ElevenLabs, piper — локальный черновой")
    ap.add_argument("--model", default="eleven_v4", help="модель ElevenLabs")
    ap.add_argument("--stability", type=float, default=0.7, help="ElevenLabs: выше — ровнее и спокойнее, ниже — эмоциональнее")
    ap.add_argument("--similarity", type=float, default=0.75, help="ElevenLabs: близость к образцу голоса")
    ap.add_argument("--context", action="store_true", help="ElevenLabs: передавать соседние фразы (интонация связнее, но «игривее»)")
    ap.add_argument("--out", type=Path, help="куда класть mp4 (по умолчанию — в статику сайта)")
    ap.add_argument("--voice", default="ru_RU-ruslan-medium")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--music", type=float, default=0.0, help="громкость фоновой музыки (0 — без фона, например 0.06)")
    ap.add_argument("--no-music", action="store_true")
    ap.add_argument("--bed", choices=["pad", "arp"], default="pad", help="фоновая музыка: pad — тянущиеся аккорды, arp — лёгкое арпеджио")
    ap.add_argument("--no-sfx", action="store_true")
    args = ap.parse_args()

    lesson_dir = args.lesson_dir.resolve()
    htmls = sorted(lesson_dir.glob("*.html"))
    if args.only:
        htmls = [h for h in htmls if h.stem in args.only]
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H})
        results = [r for h in htmls if (r := build(page, h, args))]
        browser.close()
    if results and not args.out:  # пробная сборка в другую папку сайт не трогает
        update_content(lesson_dir.name, results)


if __name__ == "__main__":
    main()
