#!/usr/bin/env python3
"""Prepara la voz de un vídeo estilo serie: quita silencios, acelera a ~4 palabras/s y saca los tiempos por palabra.

Uso: python3 video/serie_voz.py voz_original.mp3 s02   → video/voz/serie/s02.wav + s02.words.json
"""
import json
import pathlib
import subprocess
import sys

import numpy as np

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ent, ide = sys.argv[1], sys.argv[2]
tempo = float(sys.argv[3]) if len(sys.argv) > 3 else 1.12
d = RAIZ / "video/voz/serie"
d.mkdir(parents=True, exist_ok=True)
wav = d / f"{ide}.wav"
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", ent, "-af",
                "silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,"
                f"silenceremove=stop_periods=-1:stop_duration=0.18:stop_threshold=-40dB:stop_silence=0.12,"
                f"rubberband=tempo={tempo}:pitchq=quality:window=short:formant=preserved",  # atempo dejaba la voz doblada (eco)
                "-ar", "44100", "-ac", "1", str(wav)], check=True)
raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(wav), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                     check=True, capture_output=True).stdout
from faster_whisper import WhisperModel  # noqa: E402
m = WhisperModel("small", compute_type="int8", cpu_threads=4)
segs, _ = m.transcribe(np.frombuffer(raw, dtype=np.float32), language="es", word_timestamps=True)
w = [{"w": x.word.strip(), "s": round(x.start, 2), "e": round(x.end, 2)} for s in segs for x in s.words]
(d / f"{ide}.words.json").write_text(json.dumps(w, ensure_ascii=False), encoding="utf-8")
print(" ".join(f"{x['w']}@{x['s']}" for x in w))
print("duración", round(w[-1]["e"], 2))
