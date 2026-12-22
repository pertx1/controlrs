"""Mezcla del vídeo m02: voz + música (baja sola bajo la voz) + efectos sincronizados con los golpes de diez.html.
Uso: python3 video/mac/audio_diez.py voz.wav musica.mp3 salida.wav duracion"""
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
CORTE, D = 19.9, 2.9  # escena añadida: todo lo que va después se retrasa D (6 golpes de la música)
def pon(t, s, g, fijo=False): i = int((t + (D if t >= CORTE and not fijo else 0)) * SR); fx[i:i + len(s)] += s * g if i + len(s) <= len(fx) else 0
pon(0, aire(.6), .5)
for i in range(10): pon(1.02 + i * .085, pega(.9 + i * .05), .42)
pon(1.9, golpe(), .8); pon(1.95, aire(.7, 200, 2500), .6); pon(2.75, aire(.55, 500, 9000), .5)
pon(3.24, golpe(), 1.0); pon(3.46, pop(1), .3); pon(4.4, aire(.5), .6); pon(5.0, golpe(), .45); pon(5.85, aire(.45), .5)
pon(6.42, golpe(), 1.0); pon(6.4, aire(.5, 900, 9000), .6)
for i in range(10): pon(7.2 + i * .035, pop(.6 + .05 * i), .12); pon(9.0 + i * .07, pop(1 * 2 ** (i / 12)), .3)
pon(10.4, aire(.5), .6); pon(10.96, golpe(), .7); pon(11.12, aire(.28), .5); pon(11.4, golpe(), 1.1); pon(11.4, pega(), .7)
for i in range(7): pon(11.86 + i * .085, aire(.24, 700, 6000), .3)
pon(13.62, aire(.4), .5); pon(14.2, aire(.24), .55); pon(14.42, golpe(), 1.2); pon(14.42, pega(.8), .8); pon(14.5, aire(.6, 300, 3000), .35); pon(15.98, moneda(), .28)
for i in range(16): pon(16.8 + i * .066, nota(330 * 2 ** (i / 12), .16), .07 + .004 * i)
pon(17.85, moneda(), .22)
for i in range(12): pon(17.9 + i * .06, pop(1.2 + .06 * i), .12)
for k, f in enumerate((523, 659, 784, 1047)): pon(18.42 + k * .05, nota(f, .9), .16)
for b in (18.96, 19.81): pon(b, latido(), .8)
for b in (20.66, 21.51): pon(b, latido(), .7, True)
pon(20.0, aire(.35), .4, True); pon(20.04, pop(1.3), .3, True)
for i in range(3): pon(20.92 + i * .1, pop(1 + .2 * i), .32, True)
pon(22.0, aire(.3), .5, True); pon(22.3, golpe(), 1.0, True); pon(22.3, moneda(), .25, True)
pon(20.0, aire(.45), .5)
for i in range(10): pon(20.5 + i * .075, pop(.9 * 2 ** (i / 12)), .22)
pon(21.84, aire(.45), .6); pon(22.36, golpe(), .7); pon(22.36, nota(1047, .7), .15)
Z = 25.62  # final: el comentario con más likes se pega al lado de la manzana
pon(Z, aire(.4), .5, True); pon(Z + .24, pega(1.2), .5, True)
for i in range(12): pon(Z + .62 + i * .07, pop(1.1 * 2 ** (i / 12)), .2, True)
pon(Z + 1.6, aire(.34), .6, True); pon(Z + 1.92, golpe(), 1.1, True); pon(Z + 1.92, pega(), .7, True); pon(Z + 2.27, moneda(), .22, True)
fx = fx[:N]
voz = largo(lee(voz_f)); voz *= .9 / np.abs(voz).max()
m = lee(mus_f)[int(.55 * SR):]; c, d, x = int(CORTE * SR), int(D * SR), 1500; r = np.linspace(0, 1, x)
m = np.concatenate([m[:c - x], m[c - x:c] * (1 - r) + m[c - d - x:c - d] * r, m[c - d:]])
c = int(24.6 * SR); m = np.concatenate([m[:c - x], m[c - x:c] * (1 - r) + m[c - d - x:c - d] * r, m[c - d:]])  # otros 6 golpes para el final
m = largo(m); t = np.arange(N) / SR
# en el apagón la música suena «tras la pared»; vuelve entera en 3,26 s
osc = np.interp(t, [1.9, 1.97, 3.2, 3.25], [0, 1, 1, 0]); m = m * (1 - osc) + filtra(m, 1, 260) * osc * .9
vn = int(.05 * SR); e = np.sqrt(np.convolve(voz ** 2, np.ones(vn) / vn, "same")); habla = np.clip(e / .06, 0, 1); k = int(.16 * SR); habla = np.convolve(habla, np.hanning(k) / np.hanning(k).sum(), "same")
m *= .28 * (1 - .52 * habla) / np.abs(m).max() * 1.6
y = voz * 1.0 + m + fx * .34 * (1 - .25 * habla)
y = np.tanh(y * 1.15); y[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))
tmp = (y / np.abs(y).max() * .95 * 32767).astype(np.int16)
with wave.open(sal, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(tmp.tobytes())
db = lambda a: round(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9), 1)
h = habla > .7; print("hablando → voz", db(voz[h]), "música", db(m[h]), "efectos", db(fx[h] * .34))
