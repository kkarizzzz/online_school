"""Вставляет визуал в заготовку ролика, не трогая фразы озвучки.

    py -3.12 video/engine/fill.py video/lessons/1.1.2/1-1-2-1-pravilnye.html visual.html

visual.html — блоки по сценам:
    <style> … </style>                      (необязательно: стили ролика, попадут в <head>)
    <!-- scene 1 data-tail="0.6" -->        атрибуты сцены (необязательно)
    … разметка сцены …
    <!-- scene 2 -->
    …
Фразы <p class="say"> остаются из заготовки (их текст — ключ кэша озвучки), всё остальное в сцене заменяется.
"""
import re
import sys
from pathlib import Path


def main():
    target, visual = Path(sys.argv[1]), Path(sys.argv[2]).read_text(encoding="utf-8")
    html = target.read_text(encoding="utf-8")

    style = re.search(r"<style>.*?</style>", visual, re.S)
    html = re.sub(r"\n<style>.*?</style>", "", html, flags=re.S)
    if style:
        html = html.replace("</head>", style.group(0) + "\n</head>", 1)

    blocks = {int(m.group(1)): (m.group(2).strip(), m.group(3).strip("\n"))
              for m in re.finditer(r"<!-- scene (\d+)([^>]*?)-->\n(.*?)(?=\n<!-- scene \d+|\Z)", visual, re.S)}
    scenes = list(re.finditer(r"<section class=\"scene\"([^>]*)>\n(.*?)\n  </section>", html, re.S))
    if len(scenes) != len(blocks):
        raise SystemExit(f"в заготовке {len(scenes)} сцен, в визуале {len(blocks)}")
    out, last = [], 0
    for k, m in enumerate(scenes, 1):
        attrs, body = m.group(1), m.group(2)
        says = "\n".join(re.findall(r"^ *<p class=\"say\".*?</p>$", body, re.M))
        extra, markup = blocks[k]
        poster = " data-poster" if "data-poster" in attrs else ""
        new_attrs = poster + (" " + extra if extra else "")
        out.append(html[last:m.start()])
        out.append(f'<section class="scene"{new_attrs}>\n{says}\n{markup}\n  </section>')
        last = m.end()
    out.append(html[last:])
    target.write_text("".join(out), encoding="utf-8", newline="\n")
    print(f"{target.name}: сцен {len(scenes)}")


if __name__ == "__main__":
    main()
