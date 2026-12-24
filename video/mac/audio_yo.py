"""Mezcla del vídeo m05: voz + música (baja sola bajo la voz) + efectos sincronizados con los golpes de yo.html.
Uso: python3 video/mac/audio_yo.py voz.wav musica.mp3 salida.wav duracion"""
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
# gancho: el comentario se estampa
pon(0, pop(.7), .5); pon(0, golpe(), .6); pon(1.3, aire(.4, 700, 9000), .8); pon(1.66, golpe(), 1.3); pon(1.66, pega(), 1.0)
# «Yo» · silencio · 1 like
pon(2.1, aire(.45, 300, 5000), .7); pon(2.54, golpe(), 1.7); pon(2.54, pega(.7), .9); pon(3.98, pop(1.5), .6); pon(4.0, nota(1319, .5), .2)
# 15 años, vuelta, desaparece, lo montan las marcas
pon(4.26, aire(.25), .5); pon(4.46, golpe(), 1.0); pon(5.2, aire(.8, 300, 5000), .6); pon(6.72, aire(.25, 700, 9000), .5); pon(6.95, pop(.5), .55)
for i in range(11): pon(7.44 + i * .05, pega(.9 + .05 * i), .3); pon(7.46 + i * .05, pop(2 ** (i / 12)), .18)
pon(8.06, golpe(), .9); pon(8.24, pega(.9), .5); pon(8.3, aire(.22), .4); pon(8.52, golpe(), 1.0); pon(8.52, pega(), .8); pon(8.56, moneda(), .32)
# no se vende: la moneda rebota
pon(9.0, aire(.28), .5); pon(9.6, aire(.36, 500, 8000), .7); pon(9.98, golpe(), 1.3); pon(9.98, moneda(), .5); pon(10.02, pop(.8), .4)
# gratis y comentario con más likes
pon(10.36, aire(.2), .5); pon(10.56, golpe(), 1.0); pon(10.56, pega(1.2), .8); pon(11.2, aire(.28), .5); pon(11.3, pega(1.3), .4)
for i in range(12): pon(11.55 + i * .055, pop(1.1 * 2 ** (i / 12)), .2)
# duelo
pon(12.5, aire(.3), .6); pon(12.72, pega(.8), .6); pon(13.24, golpe(), .8); pon(13.24, nota(1319, .6), .2); pon(13.3, pop(1.6), .3)
pon(13.8, aire(.22), .6); pon(14.0, golpe(), 1.6); pon(14.0, pega(), 1.0); pon(14.05, aire(.5, 300, 4000), .6)
pon(14.46, pop(1.2), .4); pon(14.74, golpe(), 1.2); pon(14.74, pega(1.1), .8); pon(14.78, moneda(), .18)
pon(15.32, aire(.5, 500, 9000), .7)
fx = fx[:N]
voz = largo(lee(voz_f)); voz *= .9 / np.abs(voz).max()
m = largo(lee(mus_f)[int(.148 * SR):])
vn = int(.05 * SR); e = np.sqrt(np.convolve(voz ** 2, np.ones(vn) / vn, "same")); habla = np.clip(e / .06, 0, 1); k = int(.16 * SR); habla = np.convolve(habla, np.hanning(k) / np.hanning(k).sum(), "same")
m *= .28 * (1 - .52 * habla) / np.abs(m).max() * 1.6
# broma: la música se corta después de «Yo» y vuelve con el like
tt = np.arange(N) / SR; m *= np.interp(tt, [0, 2.95, 3.0, 4.2, 4.26, dur], [1, 1, 0, 0, 1, 1])
y = voz * 1.0 + m + fx * .34 * (1 - .25 * habla)
y = np.tanh(y * 1.15); y[-int(.04 * SR):] *= np.linspace(1, 0, int(.04 * SR))
tmp = (y / np.abs(y).max() * .95 * 32767).astype(np.int16)
with wave.open(sal, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(tmp.tobytes())
db = lambda a: round(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9), 1)
h = habla > .7; print("hablando → voz", db(voz[h]), "música", db(m[h]), "efectos", db(fx[h] * .34))
