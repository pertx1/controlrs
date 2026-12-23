"""Mezcla del vídeo m04: voz + música (baja sola bajo la voz) + efectos sincronizados con los golpes de marcas.html.
Uso: python3 video/mac/audio_marcas.py voz.wav musica.mp3 salida.wav duracion"""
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
# gancho: vuela, se estampa, 1 €
pon(0, aire(.5, 500, 8000), .6); pon(.02, pop(.6), .4); pon(1.02, aire(.4, 700, 9000), .8); pon(1.4, golpe(), 1.3); pon(1.4, pega(), 1.0)
pon(2.02, moneda(), .34); pon(2.04, pop(1.2), .3); pon(2.6, aire(.35), .5)
# todos los vídeos
for i in range(7): pon(3.84 + i * .075, aire(.2, 700, 6000), .32)
pon(5.0, aire(.4), .5)
# 15 años, desaparece, lo pagáis vosotros
pon(5.42, aire(.3), .5); pon(5.62, golpe(), 1.0); pon(6.3, aire(.4), .45); pon(6.95, aire(.25, 700, 9000), .5); pon(7.2, pop(.5), .55)
for i in range(11): pon(7.98 + i * .05, pega(.9 + .05 * i), .3); pon(8.0 + i * .05, pop(2 ** (i / 12)), .18)
pon(8.56, golpe(), .9); pon(8.6, moneda(), .24)
# quedan 9
pon(9.04, golpe(), .8); pon(9.04, pega(.8), .8)
for i in range(9): pon(9.18 + i * .05, pop(.9 * 2 ** (i / 12)), .24)
# otra marca puja más
pon(9.86, aire(.2), .4); pon(10.0, pega(1.2), .6); pon(10.12, aire(.3), .6); pon(10.32, golpe(), 1.3); pon(10.32, pega(.8), .9); pon(10.4, aire(.5, 300, 3000), .35)
pon(11.05, aire(.35), .4); pon(11.4, moneda(), .34); pon(11.78, aire(.25), .5)
# el gratis y el comentario
pon(13.05, aire(.28), .6); pon(13.3, golpe(), 1.0); pon(13.3, pega(1.2), .8); pon(13.72, aire(.25), .5); pon(13.84, pega(1.3), .4)
for i in range(10): pon(14.08 + i * .05, pop(1.1 * 2 ** (i / 12)), .2)
pon(14.72, aire(.28), .6); pon(14.95, golpe(), 1.2); pon(14.95, pega(), .9); pon(15.0, moneda(), .2)
pon(15.28, pop(.8), .5); pon(15.3, pega(1.1), .5); pon(16.44, golpe(), .9); pon(16.44, nota(1047, .6), .16)
# web y vuelta al principio
pon(16.88, aire(.4), .6); pon(17.35, golpe(), .7); pon(17.35, nota(1047, .7), .14)
for i in range(5): pon(17.42 + i * .07, pop(1.6), .1)
pon(18.02, aire(.45, 500, 9000), .7)
fx = fx[:N]
voz = largo(lee(voz_f)); voz *= .9 / np.abs(voz).max()
# el silencio que trae la canción (14,85) cae justo antes de «Y en Instagram solo hay uno»
m = largo(lee(mus_f)[int(.148 * SR):])
vn = int(.05 * SR); e = np.sqrt(np.convolve(voz ** 2, np.ones(vn) / vn, "same")); habla = np.clip(e / .06, 0, 1); k = int(.16 * SR); habla = np.convolve(habla, np.hanning(k) / np.hanning(k).sum(), "same")
m *= .28 * (1 - .52 * habla) / np.abs(m).max() * 1.6
y = voz * 1.0 + m + fx * .34 * (1 - .25 * habla)
y = np.tanh(y * 1.15); y[-int(.04 * SR):] *= np.linspace(1, 0, int(.04 * SR))
tmp = (y / np.abs(y).max() * .95 * 32767).astype(np.int16)
with wave.open(sal, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(tmp.tobytes())
db = lambda a: round(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9), 1)
h = habla > .7; print("hablando → voz", db(voz[h]), "música", db(m[h]), "efectos", db(fx[h] * .34))
