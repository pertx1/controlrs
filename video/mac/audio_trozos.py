"""Mezcla del vídeo m03: voz + música (baja sola bajo la voz) + efectos sincronizados con los golpes de trozos.html.
Uso: python3 video/mac/audio_trozos.py voz.wav musica.mp3 salida.wav duracion"""
import subprocess, sys, wave
import numpy as np
SR = 44100
voz_f, mus_f, sal, dur = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
N = int(dur * SR); rng = np.random.default_rng(7)
def lee(f):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(r, dtype=np.float32).astype(float)
def largo(x): return np.pad(x, (0, max(0, N - len(x))))[:N]
def filtra(x, lo=0, hi=22050):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F *= 1 / (1 + (f / hi) ** 6); F *= 1 - 1 / (1 + (f / max(lo, 1)) ** 4); return np.fft.irfft(F, len(x))
def T(d): return np.arange(int(d * SR)) / SR
def golpe(): t = T(.4); return np.sin(2 * np.pi * (52 * t + 9 * (1 - np.exp(-t * 28)))) * np.exp(-t * 13) + .5 * filtra(rng.normal(size=len(t)), 900, 5000) * np.exp(-t * 80)
def pega(p=1): t = T(.14); return .7 * np.sin(2 * np.pi * (170 * p * t + 3 * (1 - np.exp(-t * 60)))) * np.exp(-t * 38) + .5 * filtra(rng.normal(size=len(t)), 1500, 8000) * np.exp(-t * 120)
def pop(p): t = T(.12); return np.sin(2 * np.pi * (520 * p * t + 900 * p * t * t)) * np.exp(-t * 32) * np.minimum(1, t / .003)
def aire(d=.4, lo=400, hi=5000): t = T(d); return filtra(rng.normal(size=len(t)), lo, hi) * np.sin(np.pi * t / d) ** 2.2
def moneda(): t = T(.7); return sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1975, .6), (2637, .8), (5274, .25))) * np.exp(-t * 7) * np.minimum(1, t / .002)
def nota(f, d=.5): t = T(d); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 7) * np.minimum(1, t / .004)
def latido(): t = T(.3); return np.sin(2 * np.pi * (48 * t + 3 * (1 - np.exp(-t * 30)))) * np.exp(-t * 15)
fx = np.zeros(N + SR * 2)
def pon(t, s, g): i = int(t * SR); fx[i:i + len(s)] += s * g if i + len(s) <= len(fx) else 0
# gancho
pon(0, golpe(), 1.1); pon(0, aire(.5, 500, 8000), .7)
for i in range(8): pon(.05 + i * .05, pop(.7 + .07 * i), .14)
pon(1.0, aire(.3, 700, 9000), .6); pon(1.2, pop(.5), .5); pon(1.72, golpe(), .7); pon(1.84, aire(.2), .5); pon(2.02, golpe(), 1.1); pon(2.02, pega(1.2), .8); pon(2.06, moneda(), .22)
# 15 años y 1.500 €
pon(2.44, aire(.35), .6); pon(2.68, golpe(), 1.0); pon(3.3, aire(.5), .6); pon(3.86, golpe(), .8); pon(3.9, moneda(), .15); pon(4.9, aire(.5), .55)
# se parte la tapa, 1 €
pon(5.82, golpe(), 1.1); pon(5.8, aire(.5, 900, 9000), .6)
for i in range(10): pon(6.22 + i * .035, pop(.6 + .05 * i), .12); pon(7.04 + i * .045, pop(2 ** (i / 12)), .3)
pon(7.68, aire(.4), .6); pon(8.12, aire(.28), .5); pon(8.38, golpe(), 1.2); pon(8.38, pega(), .8)
for i in range(7): pon(8.64 + i * .06, aire(.2, 700, 6000), .3)
pon(9.85, aire(.4), .5); pon(10.48, golpe(), 1.3); pon(10.48, pega(.8), .9); pon(10.55, aire(.5, 300, 3000), .35); pon(11.32, moneda(), .32)
# barra, corazón y quién elige
for i in range(16): pon(12.0 + i * .054, nota(330 * 2 ** (i / 12), .16), .07 + .004 * i)
pon(12.85, moneda(), .24)
for k, f in enumerate((523, 659, 784, 1047)): pon(13.52 + k * .05, nota(f, .9), .16)
for i in range(3): pon(14.94 + i * .04, pop(1 + .2 * i), .3)
pon(15.2, aire(.3), .5); pon(15.35, golpe(), 1.0); pon(15.35, moneda(), .22)
# ¿y el gratis?
pon(15.72, aire(.3), .6)
for b in (15.86, 16.1): pon(b, latido(), .8)
pon(16.32, aire(.3), .5); pon(16.44, pega(1.2), .5)
for i in range(12): pon(16.68 + i * .052, pop(1.1 * 2 ** (i / 12)), .2)
pon(17.36, aire(.3), .6); pon(17.62, golpe(), 1.3); pon(17.62, pega(), .9); pon(17.68, moneda(), .25)
pon(17.74, aire(.36), .5)
for i in range(10): pon(17.97 + i * .075, pop(.9 * 2 ** (i / 12)), .22)
pon(19.0, aire(.4), .6); pon(19.42, golpe(), .8); pon(19.42, nota(1047, .7), .15); pon(20.34, aire(.45, 500, 9000), .7)
fx = fx[:N]
voz = largo(lee(voz_f)); voz *= .9 / np.abs(voz).max()
# el silencio que trae la canción (15,0) cae justo en «¿Y el gratis?» (15,82): se cuelan 2 golpes de música en el segundo 8
m = lee(mus_f)[int(.148 * SR):]; c, d, x = int(8 * SR), int(.968 * SR), 1500; r = np.linspace(0, 1, x)
m = np.concatenate([m[:c - x], m[c - x:c] * (1 - r) + m[c - d - x:c - d] * r, m[c - d:]]); m = largo(m)
vn = int(.05 * SR); e = np.sqrt(np.convolve(voz ** 2, np.ones(vn) / vn, "same")); habla = np.clip(e / .06, 0, 1); k = int(.16 * SR); habla = np.convolve(habla, np.hanning(k) / np.hanning(k).sum(), "same")
m *= .28 * (1 - .52 * habla) / np.abs(m).max() * 1.6
y = voz * 1.0 + m + fx * .34 * (1 - .25 * habla)
y = np.tanh(y * 1.15); y[-int(.04 * SR):] *= np.linspace(1, 0, int(.04 * SR))
tmp = (y / np.abs(y).max() * .95 * 32767).astype(np.int16)
with wave.open(sal, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(tmp.tobytes())
db = lambda a: round(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9), 1)
h = habla > .7; print("hablando → voz", db(voz[h]), "música", db(m[h]), "efectos", db(fx[h] * .34))
