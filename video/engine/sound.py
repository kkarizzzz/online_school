"""Звуковой слой ролика: голос + короткие эффекты + тихий фоновый пэд.

Эффекты и музыка синтезируются здесь же (без сэмплов и лицензий), детерминированно.
Всё на чистом Python: моно, 22 050 Гц, float в [-1, 1].
"""
import math
import random
import wave
from array import array

RATE = 22050
TAU = 2 * math.pi


def _noise(n, seed):
    rnd = random.Random(seed)
    return [rnd.uniform(-1, 1) for _ in range(n)]


def _tick():
    n = int(0.06 * RATE)
    return [math.sin(TAU * 1700 * i / RATE) * math.exp(-i / RATE / 0.012) for i in range(n)], 0.07


def _chime():
    n = int(1.3 * RATE)
    out = [0.0] * n
    for delay, f, a in ((0.0, 1046.5, 1.0), (0.08, 1568.0, 0.8), (0.16, 2093.0, 0.45)):
        d = int(delay * RATE)
        for i in range(n - d):
            t = i / RATE
            out[d + i] += a * math.sin(TAU * f * t) * math.exp(-t / 0.38) * min(1, t / 0.004)
    return out, 0.11


def _filtered(n, seed, coef, env, mod=0.0):
    out, y = [], 0.0
    for i, x in enumerate(_noise(n, seed)):
        p = i / n
        y += coef(p) * (x - y)
        m = 1 - mod + mod * abs(math.sin(TAU * 14 * i / RATE)) if mod else 1
        out.append(y * env(p) * m)
    return out


def _whoosh():
    n = int(0.75 * RATE)
    return _filtered(n, 1, lambda p: 0.03 + 0.35 * math.sin(math.pi * p) ** 2,
                     lambda p: math.sin(math.pi * p) ** 2), 0.55


def _scratch():
    n = int(0.32 * RATE)
    return _filtered(n, 2, lambda p: 0.55, lambda p: math.sin(math.pi * p) ** 0.5, mod=0.6), 0.10


def _pen():
    n = int(0.7 * RATE)
    return _filtered(n, 3, lambda p: 0.22, lambda p: math.sin(math.pi * p), mod=0.5), 0.07


# эффект: (функция, сдвиг начала относительно события, с) — шорох шторки центрируется на смене сцены
SFX = {"tick": (_tick, 0.0), "chime": (_chime, 0.0),
       "whoosh": (_whoosh, -0.38), "scratch": (_scratch, 0.0), "pen": (_pen, 0.0)}

# Am – F – C – G, по 4 с на аккорд
CHORDS = [
    (110.00, [220.00, 261.63, 329.63]),
    (87.31, [220.00, 261.63, 349.23]),
    (130.81, [196.00, 261.63, 329.63]),
    (98.00, [196.00, 246.94, 293.66]),
]
CHORD_LEN = 4.0


def _pad_loop():
    """16-секундная бесшовная петля мягкого пэда (хвосты нот переходят через конец петли)."""
    n = int(CHORD_LEN * len(CHORDS) * RATE)
    out = [0.0] * n
    note_len, attack, release = CHORD_LEN + 1.6, 1.4, 1.8
    for c, (bass, notes) in enumerate(CHORDS):
        start = int(c * CHORD_LEN * RATE)
        voices = [(f, 0.22) for f in notes] + [(bass, 0.30)]
        for f, a in voices:
            for i in range(int(note_len * RATE)):
                t = i / RATE
                env = min(1, t / attack) * min(1, (note_len - t) / release)
                s = (math.sin(TAU * f * t) + 0.25 * math.sin(TAU * 2 * f * t)
                     + 0.5 * math.sin(TAU * f * 1.003 * t)) * env * a
                out[(start + i) % n] += s
    y = 0.0
    for i in range(n):  # мягкий фильтр
        y += 0.18 * (out[i] - y)
        out[i] = y
    peak = max(abs(x) for x in out)
    return [x / peak for x in out]


ARP_BPM = 84
# C – G – Am – F, по такту на аккорд; ноты арпеджио восьмыми
ARP_CHORDS = [
    (65.41, [261.63, 329.63, 392.00, 523.25]),
    (49.00, [246.94, 293.66, 392.00, 493.88]),
    (55.00, [261.63, 329.63, 440.00, 523.25]),
    (43.65, [261.63, 349.23, 440.00, 523.25]),
]
ARP_PATTERN = [0, 2, 1, 3, 2, 1, 3, 2]


def _arp_loop():
    """Петля лёгкого арпеджио (C–G–Am–F): «щипковые» ноты с затуханием и мягкий бас. Бесшовная — хвосты переходят через конец"""
    beat = 60 / ARP_BPM
    bar = 4 * beat
    n = int(bar * len(ARP_CHORDS) * RATE)
    out = [0.0] * n
    note_len = int(1.6 * RATE)
    for c, (bass, notes) in enumerate(ARP_CHORDS):
        bar0 = c * bar
        for k, idx in enumerate(ARP_PATTERN):
            f = notes[idx]
            start = int((bar0 + k * beat / 2) * RATE)
            amp = 0.30 if k % 2 == 0 else 0.22          # сильные доли чуть громче
            for i in range(note_len):
                t = i / RATE
                env = min(1, t / 0.006) * math.exp(-t / 0.42)
                s = (math.sin(TAU * f * t) + 0.35 * math.sin(TAU * 2 * f * t) * math.exp(-t / 0.15)
                     + 0.12 * math.sin(TAU * 3 * f * t) * math.exp(-t / 0.08))
                out[(start + i) % n] += s * env * amp
        # бас: мягкая атака, держится весь такт
        bstart, blen = int(bar0 * RATE), int((bar + 0.6) * RATE)
        for i in range(blen):
            t = i / RATE
            env = min(1, t / 0.25) * min(1, (blen / RATE - t) / 0.6)
            out[(bstart + i) % n] += 0.35 * math.sin(TAU * bass * t) * env
    y = 0.0
    for i in range(n):  # срезаем резкие верха
        y += 0.35 * (out[i] - y)
        out[i] = y
    peak = max(abs(x) for x in out)
    return [x / peak for x in out]


BEDS = {"pad": _pad_loop, "arp": _arp_loop}

_cache = {}


def _get(name):
    if name not in _cache:
        _cache[name] = BEDS[name]() if name in BEDS else SFX[name][0]()
    return _cache[name]


def mix(voice_clips, events, duration, out_path, music=0.07, sfx=1.0, bed="pad"):
    """voice_clips: [(старт, wav, длительность)], events: [{"t", "kind"}] из stage.js."""
    n = int(duration * RATE) + 1
    buf = [0.0] * n

    for start, path, _ in voice_clips:
        with wave.open(str(path)) as wf:
            assert wf.getframerate() == RATE and wf.getsampwidth() == 2 and wf.getnchannels() == 1
            pcm = array("h", wf.readframes(wf.getnframes()))
        i0 = int(start * RATE)
        for i, v in enumerate(pcm[: max(0, n - i0)]):
            buf[i0 + i] += v / 32768

    if sfx:
        for e in events:
            data, gain = _get(e["kind"])
            i0 = int((e["t"] + SFX[e["kind"]][1]) * RATE)
            for i, v in enumerate(data):
                if 0 <= i0 + i < n:
                    buf[i0 + i] += v * gain * sfx

    if music:
        # приглушаем музыку, пока звучит голос (плавно, 0,3 с)
        duck = [1.0] * n
        ramp = int(0.3 * RATE)
        for start, _, d in voice_clips:
            a, b = int(start * RATE), int((start + d) * RATE)
            for i in range(max(0, a - ramp), min(n, b + ramp)):
                k = 1.0 if a <= i <= b else (1 - (a - i) / ramp if i < a else 1 - (i - b) / ramp)
                duck[i] = min(duck[i], 1 - 0.45 * k)
        loop = _get(bed)
        fade_in, fade_out = 2.0 * RATE, 2.5 * RATE
        for i in range(n):
            g = music * duck[i] * min(1, i / fade_in) * min(1, (n - i) / fade_out)
            buf[i] += loop[i % len(loop)] * g

    peak = max(abs(x) for x in buf) or 1.0
    k = min(1.0, 0.89 / peak)  # пик не выше −1 дБ, без клиппинга на наложениях
    pcm = array("h", (int(max(-1.0, min(1.0, x * k)) * 32767) for x in buf))
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(RATE)
        wf.writeframes(pcm.tobytes())
