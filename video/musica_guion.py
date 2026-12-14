"""Música hecha a medida para cada guion (como la referencia «app de trenzas»).

- Cada vídeo tiene su tono, tempo, acordes, timbre y patrón (semilla = id del guion), así que nunca suena igual.
- Cada vez que aparece un texto en pantalla (escena, palabra gigante, palabras del cierre…) suena una nota
  exactamente en ese momento: la música «escribe» el texto.
- Gancho sin bajo ni bombo → subida + 0,12 s de silencio → DROP con bombo y bajo en el cambio (morado o 2.ª escena).
- La música baja (y se filtra) mientras habla la voz; en el cierre vuelve arriba, golpe final y corte seco.

En el guion (todo opcional):
  "musica": "serie"   → usa la base antigua de 96 bpm
  "drop": 0.76        → momento del golpe (por defecto: el primer «morado» o la 2.ª escena)
"""
import hashlib

import numpy as np

SR = 44100
NOTAS = {"La": 57, "Si": 59, "Do": 60, "Re": 62, "Mi": 64, "Fa": 65, "Sol": 67}
PROGRESIONES = [[0, -4, 3, -2], [0, 3, -4, -2], [0, -2, -4, -5], [0, 5, 3, -2], [0, -4, -2, 3]]
MENOR = [0, 2, 3, 5, 7, 8, 10]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, a=0.004, d=0.25):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def pluck(f, dur, timbre, vol=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    if timbre == 0:      # campana suave
        x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t)
    elif timbre == 1:    # pluck cuadrado
        x = np.tanh(3 * np.sin(2 * np.pi * f * t)) * 0.6 + 0.3 * np.sin(4 * np.pi * f * t)
    else:                # marimba
        x = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.05)
    return vol * x * env(n, 0.003, dur * 0.35)


def kick(vol=1.0):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t / 0.03)
    return vol * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16)


def hat(rng, vol=0.25):
    n = int(0.05 * SR)
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))
    return vol * x * np.exp(-np.arange(n) / SR / 0.012)


def clap(rng, vol=0.5):
    n = int(0.18 * SR)
    x = rng.standard_normal(n)
    x = x - np.convolve(x, np.ones(8) / 8, "same")
    t = np.arange(n) / SR
    e = sum(np.exp(-np.maximum(0, t - k) / 0.012) * (t >= k) for k in (0, 0.01, 0.02)) / 3 + np.exp(-t / 0.06) * 0.6
    return vol * x * e


def riser(rng, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    out = np.zeros(n)
    w = 64
    for i in range(0, n, w):       # ruido que se va abriendo
        k = max(2, int(40 * (1 - i / n) ** 2))
        seg = x[i:i + w]
        out[i:i + w] = seg - np.convolve(seg, np.ones(k) / k, "same") * (1 - i / n)
    tono = np.sin(2 * np.pi * np.cumsum(200 + 900 * (t / dur) ** 2) / SR) * 0.25
    return (out * 0.5 + tono) * (t / dur) ** 2


def tac(rng, vol=0.5):
    """Golpe seco y corto (como un chasquido de dedos) para cada cosa que entra de golpe."""
    n = int(0.06 * SR)
    tt = np.arange(n) / SR
    x = rng.standard_normal(n)
    x = x - np.convolve(x, np.ones(6) / 6, "same")
    cuerpo = np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.004)
    return vol * (x * np.exp(-tt / 0.006) * 0.7 + cuerpo * 0.5)


def boom(vol=1.0):
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    f = 38 + 70 * np.exp(-t / 0.06)
    return vol * np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / 0.45)


def lowpass(x, k):
    if k <= 1:
        return x
    return np.convolve(x, np.ones(k) / k, "same")


def poner(dst, s, t):
    i = int(max(0, t) * SR)
    m = min(len(s), len(dst) - i)
    if m > 0:
        dst[i:i + m] += s[:m]


def eventos_texto(g, subs):
    """Momentos en que aparece texto: (t, fuerza) con fuerza 2 = golpe grande, 1 = palabra/escena, 0.5 = subtítulo."""
    ev = []
    for e in g["escenas"]:
        ev.append((e["t"], 1.0))
        for x in e.get("grandes", []):
            ev.append((x[0], 2.0 if "*" in x[1] else 1.0))
        for x in e.get("palabras", []):
            ev.append((x[0], 2.0 if "*" in x[1] else 1.0))
        for k in ("desde", "limite", "envio", "crece"):
            if isinstance(e.get(k), (int, float)):
                ev.append((e[k], 2.0 if k == "desde" else 1.0))
        for k in ("detras", "sobre", "extra"):
            if k in e:
                ev.append((e[k][0], 1.5))
        for x in e.get("pedidos", []):
            ev.append((x, 1.0))
        for x in e.get("items", []) + e.get("filas", []):
            ev.append((x[0], 1.0))
    for s in subs:
        ev.append((s["s"], 0.5))
    ev.sort()
    out = []
    for t, f in ev:                         # junta eventos casi simultáneos
        if out and t - out[-1][0] < 0.09:
            out[-1] = (out[-1][0], max(out[-1][1], f))
        else:
            out.append((t, f))
    return out


def componer(g, subs, voz, dur):
    sem = int(hashlib.md5(g["id"].encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(sem)
    raiz = list(NOTAS.values())[sem % 7] - 12
    prog = PROGRESIONES[(sem >> 3) % len(PROGRESIONES)]
    bpm = [92, 98, 104, 110, 116][(sem >> 6) % 5]
    timbre = (sem >> 9) % 3
    patron = (sem >> 11) % 2                # 0: bombo en 1 y 3 · 1: bombo a negras
    beat = 60 / bpm
    n = int(dur * SR)
    escenas = g["escenas"]
    drop = g.get("drop")
    if drop is None:
        drop = next((e["morado"] for e in escenas if "morado" in e), escenas[1]["t"] if len(escenas) > 1 else 1.0)
    cierre = next((e["t"] for e in escenas if e["tipo"] == "cierre"), escenas[-1]["t"])

    graves, medios, perc = np.zeros(n), np.zeros(n), np.zeros(n)
    # --- rejilla con un tiempo justo en el drop
    t0 = drop - beat * np.ceil(drop / beat)
    nb = int((dur - t0) / beat) + 2
    for b in range(nb):
        t = t0 + b * beat
        if t < drop - 1e-3 or t >= dur:
            continue
        compas = int((t - drop) / (4 * beat) + 1e-6)
        acorde = raiz + prog[compas % 4]
        en = (b - int(round((drop - t0) / beat))) % 4
        if patron == 1 or en in (0, 2):
            poner(perc, kick(1.0 if en == 0 else 0.8), t)
        if en in (1, 3):
            poner(perc, clap(rng, 0.35), t)
        poner(perc, hat(rng, 0.18), t + beat / 2)
        if rng.random() < 0.35:
            poner(perc, hat(rng, 0.1), t + beat * 0.75)
        # bajo con «bombeo»
        m = int(beat * SR)
        tt = np.arange(m) / SR
        f = hz(acorde - 12)
        bajo = np.tanh(2.2 * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)))
        bajo *= np.minimum(1, tt / 0.05) * np.exp(-tt / (beat * 0.9))
        poner(graves, 0.55 * bajo, t)
    # --- acordes de fondo (pad) desde el principio, muy suaves
    m = int(4 * beat * SR)
    tt = np.arange(m) / SR
    k = 0
    t = 0.0
    while t < dur:
        acorde = raiz + 12 + prog[k % 4]
        pad = sum(np.sin(2 * np.pi * hz(acorde + iv) * tt * (1 + d)) for iv in (0, 3, 7) for d in (-0.002, 0.002))
        pad *= np.minimum(1, tt / 0.3) * np.minimum(1, (m / SR - tt) / 0.3) * 0.06
        poner(medios, pad, t)
        t += 4 * beat
        k += 1
    # --- una nota por cada texto que aparece (sin cuantizar: va pegada al texto)
    escala = [raiz + 24 + i for i in MENOR] + [raiz + 36 + i for i in MENOR[:4]]
    paso = 0
    for t, fuerza in eventos_texto(g, subs):
        if t >= dur:
            continue
        compas = max(0, int((t - drop) / (4 * beat))) if t >= drop else 0
        acorde = prog[compas % 4]
        tonos = sorted({(acorde + i) % 12 for i in (0, 3, 7)})
        cand = [x for x in escala if (x - raiz) % 12 in tonos] or escala
        nota = cand[paso % len(cand)]
        paso += 1 if fuerza < 2 else 2
        if fuerza >= 2:
            poner(medios, pluck(hz(nota), 0.9, timbre, 0.55), t)
            poner(medios, pluck(hz(nota + 12), 0.6, timbre, 0.25), t)
            if t >= drop:
                poner(graves, boom(0.35), t)
        elif fuerza >= 1:
            poner(medios, pluck(hz(nota), 0.5, timbre, 0.38), t)
        else:
            poner(medios, pluck(hz(nota + 12), 0.25, timbre, 0.14), t)
    # --- subida + silencio + golpe en el drop
    sube = riser(rng, 0.7)
    poner(medios, sube * 0.3, drop - 0.12 - 0.7)
    poner(graves, boom(0.9), drop)
    poner(perc, clap(rng, 0.6), drop)
    # --- golpe final en la última palabra gigante del cierre
    finales = [x[0] for e in escenas if e["tipo"] == "cierre" for x in e.get("palabras", []) if "*" in x[1]]
    if finales:
        poner(graves, boom(0.8), finales[-1])

    # --- secciones: gancho sin graves ni percusión; hueco antes del drop
    gg = np.ones(n)
    gg[:int(drop * SR)] = 0
    hueco = np.ones(n)
    a, b = int((drop - 0.12) * SR), int(drop * SR)
    hueco[a:b] = 0
    mus = (graves + perc) * gg + medios
    # mientras habla: filtro y baja (sidechain con la voz); en el cierre, arriba
    envv = np.convolve(np.abs(voz), np.ones(int(0.08 * SR)) / int(0.08 * SR), "same")
    envv = envv / (envv.max() + 1e-9)
    # suelta despacio (0,5 s): si la música sube entre palabra y palabra suena a eco
    paso = 100
    e2 = np.clip(envv[::paso] * 4, 0, 1)
    rel = np.exp(-paso / (0.5 * SR))
    for i in range(1, len(e2)):
        e2[i] = max(e2[i], e2[i - 1] * rel)
    e2 = np.repeat(e2, paso)[:n]
    duck = 1 - 0.7 * e2
    mus = mus * duck
    cerr = np.zeros(n)
    cerr[int(cierre * SR):] = 1
    cerr = np.convolve(cerr, np.ones(int(0.2 * SR)) / int(0.2 * SR), "same")
    mus = mus * (0.8 + 0.35 * cerr)
    mus *= hueco
    # corte seco al final
    fo = int(0.08 * SR)
    mus[-fo:] *= np.linspace(1, 0, fo)
    for a, b in g.get("cortes_musica_duros", []):
        mus[int(a * SR):int(b * SR)] = 0
    return np.tanh(mus * 1.3)
