"""Сборка роликов урока: HTML-сцены + озвучка -> mp4 с голосом, постер и обновлённый lesson_content.json.

    py -3.12 video/engine/build.py video/lessons/1.10.2               # все ролики урока
    py -3.12 video/engine/build.py video/lessons/1.10.2 --only log-1-definition
    py -3.12 video/engine/build.py video/lessons/1.10.2 --stills      # только контрольные кадры (быстро)
    py -3.12 video/engine/build.py video/lessons/1.10.2 --meta        # только duration/transcript, без рендера
    py -3.12 video/engine/build.py ... --voice ru_RU-dmitri-medium --speed 1.0 --music 0.05 [--no-music] [--no-sfx]

Каждый ролик — отдельный <stem>.html в папке урока; результат кладётся в
frontend/public/media/lessons/<stem>.mp4 и .jpg, а в lesson_content.json у шага-видео
с тем же src обновляются duration и transcript.

Озвучка: Docker-образ zth-tts (video/engine/tts, Piper). Готовые фразы кэшируются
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
    wavs = iter(tts(flat, args.voice, args.speed))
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
              music=0 if args.no_music else args.music, sfx=0 if args.no_sfx else 1)

    MEDIA.mkdir(parents=True, exist_ok=True)
    page.evaluate(f"__render({tl['poster']})")
    page.screenshot(path=str(MEDIA / f"{stem}.jpg"), type="jpeg", quality=82)

    ffmpeg = subprocess.Popen(
        [
            imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
            "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
            "-i", str(audio),
            "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "96k", "-shortest",
            "-movflags", "+faststart", str(MEDIA / f"{stem}.mp4"),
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
    CONTENT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"lesson_content.json: обновлён урок {lesson_id}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lesson_dir", type=Path)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--at", type=float, nargs="*", help="со --stills: ещё кадры в эти секунды")
    ap.add_argument("--meta", action="store_true", help="только duration и transcript в lesson_content.json, без рендера")
    ap.add_argument("--voice", default="ru_RU-ruslan-medium")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--music", type=float, default=0.07, help="громкость фонового пэда")
    ap.add_argument("--no-music", action="store_true")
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
    if results:
        update_content(lesson_dir.name, results)


if __name__ == "__main__":
    main()
