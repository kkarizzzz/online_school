"""Ищет полупустые кадры в контрольных кадрах (video/build/stills), без открытия картинок.

    py -3.12 video/engine/sparse.py                  # все ролики
    py -3.12 video/engine/sparse.py 5-3 2-6-1        # только ролики с такими префиксами
    py -3.12 video/engine/sparse.py --limit 0.35     # другой порог

Для каждого кадра конца сцены считается, какую долю экрана занимает прямоугольник вокруг всего «чернила»
(пикселей заметно темнее фона). Если меньше порога (по умолчанию 0,3) — сцена занимает угол кадра и её стоит дорисовать.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

STILLS = Path(__file__).resolve().parents[1] / "build" / "stills"
W, H, EDGE = 192, 108, 5  # кадр уменьшается до 192×108; полоса прогресса внизу не считается

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def ink_area(png):
    raw = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", str(png),
         "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
        capture_output=True, check=True).stdout
    xs, ys = [], []
    for y in range(EDGE, H - EDGE):
        row = raw[y * W:(y + 1) * W]
        for x, v in enumerate(row):
            if v < 200:
                xs.append(x)
                ys.append(y)
    if not xs:
        return 0.0
    return (max(xs) - min(xs) + 1) * (max(ys) - min(ys) + 1) / (W * (H - 2 * EDGE))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prefixes", nargs="*")
    ap.add_argument("--limit", type=float, default=0.3)
    args = ap.parse_args()

    bad = 0
    for d in sorted(p for p in STILLS.iterdir() if p.is_dir()):
        if args.prefixes and not any(d.name.startswith(p + "-") or d.name == p for p in args.prefixes):
            continue
        for png in sorted(d.glob("scene*.png")):
            area = ink_area(png)
            if area < args.limit:
                bad += 1
                print(f"{area:.2f}  {d.name}/{png.name}")
    print(f"полупустых кадров: {bad}")


if __name__ == "__main__":
    main()
