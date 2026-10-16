"""Синтез пачки фраз: /work/jobs.json = [{"text", "out"}] -> /work/<out>.wav (22 кГц, моно).

    docker run --rm -v <dir>:/work zth-tts [voice] [length_scale]
"""
import json
import sys
import wave
from pathlib import Path

from piper import PiperVoice

voice_name = sys.argv[1] if len(sys.argv) > 1 else "ru_RU-ruslan-medium"
length_scale = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0

voice = PiperVoice.load(f"/voices/{voice_name}.onnx")
work = Path("/work")
jobs = json.loads((work / "jobs.json").read_text(encoding="utf-8"))

try:
    from piper import SynthesisConfig
    cfg = SynthesisConfig(length_scale=length_scale)
except ImportError:
    cfg = None

for job in jobs:
    out = work / job["out"]
    with wave.open(str(out), "wb") as wf:
        if cfg is not None:
            voice.synthesize_wav(job["text"], wf, syn_config=cfg)
        else:
            voice.synthesize(job["text"], wf, length_scale=length_scale)
    print("tts", out.name, flush=True)
