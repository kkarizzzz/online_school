# Локальная озвучка-заглушка: Piper (офлайн, CPU). Финальный голос — клон преподавателя.
FROM python:3.12-slim

RUN pip install --no-cache-dir piper-tts==1.3.0

ARG VOICES="ru_RU-ruslan-medium ru_RU-dmitri-medium ru_RU-irina-medium ru_RU-denis-medium"
RUN mkdir /voices && cd /voices && python - <<EOF
import urllib.request
base = "https://huggingface.co/rhasspy/piper-voices/resolve/main/ru/ru_RU"
for v in "${VOICES}".split():
    _, name, q = v.split("-")
    for ext in (".onnx", ".onnx.json"):
        urllib.request.urlretrieve(f"{base}/{name}/{q}/{v}{ext}", v + ext)
        print("ok", v + ext)
EOF

COPY tts.py /tts.py
ENTRYPOINT ["python", "/tts.py"]
