"""Motor de vídeo de Pertx: anima SVG en el navegador y lo exporta a MP4 9:16 (1080x1920).

Todo es gratis y local: Python dibuja, Chromium (Playwright) hace las fotos de cada
fotograma, ffmpeg monta el vídeo y la música/efectos se sintetizan con numpy.

Cómo se usa: mira video/videos/*.py. Cada vídeo crea un `Video`, le añade elementos
con tiempos y llama a `render()`.
"""
from __future__ import annotations

import html
import json
import math
import pathlib
import subprocess
import sys
import wave

import numpy as np

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "personaje"))
import auro as _auro  # noqa: E402
import pertx_cuerpo as _pertx  # noqa: E402
import pertx_v2 as _pertx2  # noqa: E402
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import objetos as _objetos  # noqa: E402

W, H = 360, 640          # espacio de dibujo (se exporta x3 = 1080x1920)
FPS = 30
# Estilo «violeta»: fondo blanco lavanda, violeta intenso y tinta casi negra (como las referencias de 2026).
# GOLD/CREMA se mantienen como nombres para no romper el resto del código: GOLD = acento, CREMA = texto.
GOLD, GOLD2, GOLD3 = "#30009C", "#6B4BD8", "#B9A6F2"
CREMA = "#26232E"
VIOLETA, LILA, FONDO_CLARO, GRIS_T = "#30009C", "#E9E2F8", "#F7F2FA", "#6E6A78"
FUENTE = "Inter, 'Arial Black', Arial, sans-serif"
SERIF = "Caladea, 'Bitstream Charter', Georgia, 'Liberation Serif', serif"
SR = 44100


def esc(t):
    return html.escape(str(t), quote=True)


class Video:
    def __init__(self, nombre: str, duracion: float):
        self.nombre = nombre
        self.dur = duracion
        self.capas: list[str] = []
        self.sfx: list[tuple[float, str]] = []   # (segundo, "whoosh" | "ding" | "pop" | "error")
        self.guion: list[tuple[float, float, str, str]] = []  # (inicio, fin, quién, frase)

    # ---------- elementos ----------
    def add(self, s, e, svg, a="fade", din=0.25, dout=0.2, flota=None, extra=""):
        f = f' data-f="{flota[0]},{flota[1]}"' if flota else ""
        self.capas.append(
            f'<g data-s="{s}" data-e="{e}" data-a="{a}" data-din="{din}" data-dout="{dout}"{f}{extra} '
            f'style="opacity:0;transform-box:fill-box;transform-origin:center">{svg}</g>')

    def pertx(self, s, e, x, y, k, prop=None, ojos="normal", gris=False, a="fade", blink_off=0.0, mov="idle", din=0.25):
        """Pertx en foto (personaje/higgsfield/ok/*.jpg, cabeza pixelada). Elige la pose según la escena:
        prop (senalar, celebrar, movil, portatil), ojos (pensativo, sorprendido, decidido, feliz), mov y los
        objetos de la escena (self._pista). Si no hay fotos, usa el Pertx dibujado."""
        grande = k >= 0.6
        foto = elegir_foto(prop, ojos, mov, getattr(self, "_pista", set()), sentado=grande, semilla=int(s * 10))
        centro = x + 150 * k
        if foto:
            uri, cab = foto
            filtro = ' filter="url(#gris)" opacity=".45"' if gris else ""
            hx, hy, hw, hh = cab or (0.4, 0.25, 0.2, 0.15)
            if grande:
                w, h, cabeza_y = 360, 640, 300
                centro = 120 if centro < 150 else 240 if centro > 210 else 180
            else:
                if centro < 120 and not gris:
                    centro = 180
                w, h, cabeza_y = 252, 448, 432
            fx, fy = centro - (hx + hw / 2) * w, cabeza_y - hy * h
            img = f'<image href="{uri}" x="{fx:.1f}" y="{fy:.1f}" width="{w}" height="{h}"{filtro}/>'
            self.add(s, e, img, a=a, din=din, extra=f' data-mov="{mov}"')
            return
        cuerpo = _pertx2.cuerpo("v", prop, ojos)
        filtro = ' filter="url(#gris)" opacity=".5"' if gris else ""
        if k < 0.6:
            if centro < 120 and not gris:
                centro = 180
            k = 0.72
            x, y = centro - 150 * k, 452
        else:
            k = 1.0
            x, y = centro - 150 * k + (-25 if centro < 150 else 25 if centro > 210 else 0), 300
        self.add(s, e, f'<g transform="translate({x} {y}) scale({k})"{filtro}>{cuerpo}</g>', a=a, din=din, extra=f' data-mov="{mov}"')

    def objeto(self, s, e, x, y, tipo, etiqueta="", k=1.0, a="pop", dx=0, dy=0, gira=0, flota=None, din=0.35):
        """Un objeto de video/objetos.py. a='desde' lo trae desde (x+dx, y+dy); gira = grados por segundo."""
        svg = f'<g transform="translate({x} {y})">{_objetos.objeto(tipo, etiqueta, k)}</g>'
        extra = f' data-dx="{dx}" data-dy="{dy}"' + (f' data-rot="{gira}"' if gira else "")
        self.add(s, e, svg, a=a, din=din, flota=flota, extra=extra)
        self.sfx.append((s, "pop"))

    def fondo(self, s, e, tipo):
        if tipo and tipo != "noche":
            self.add(s, e, fondo_escena(tipo), a="fade", din=0.3, dout=0.3)

    def auro(self, s, e, x, y, k, cara="feliz", a="pop"):
        # Auro se dibuja centrado en (300,244) dentro de su marco: lo movemos para que su centro quede en (x,y)
        svg = f'<g transform="translate({x - 300 * k} {y - 244 * k}) scale({k})">{_auro.auro("v", cara)}</g>'
        self.add(s, e, svg, a=a, flota=(3, 2.2))

    def sub(self, s, e, peque, grande):
        """Subtítulo como en las referencias: una línea, negro, sans en negrita, sin adornos."""
        frase = f"{peque} {grande}".strip()
        tam = 20 if len(frase) <= 18 else 17 if len(frase) <= 26 else 14.5
        svg = (f'<text x="{W/2}" y="{getattr(self, "sub_y", 412)}" font-family="{FUENTE}" font-size="{tam}" font-weight="700" fill="#1D1D22" '
               f'text-anchor="middle" letter-spacing="-.3" stroke="#F6F5F9" stroke-width="5" paint-order="stroke" stroke-linejoin="round">{esc(frase)}</text>')
        self.add(s, e, svg, a="fade", din=0.06, dout=0.04)

    def voz(self, s, e, quien, frase):
        self.guion.append((s, e, quien, frase))

    # ---------- salida ----------
    def html(self) -> str:
        gdefs, _ = _pertx.fondo("v", W, H)
        defs = (_pertx.defs("v") + _pertx2.defs("v") + '<filter id="gris"><feColorMatrix type="saturate" values="0"/></filter>'
                '<filter id="sombra" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#30009C" flood-opacity=".10"/></filter>'
                '<filter id="pegatina"><feMorphology in="SourceAlpha" operator="dilate" radius="2.2" result="b"/><feFlood flood-color="#FFFFFF"/><feComposite in2="b" operator="in" result="borde"/>'
                '<feDropShadow in="borde" dx="0" dy="3" stdDeviation="3" flood-color="#30009C" flood-opacity=".18" result="bs"/><feMerge><feMergeNode in="bs"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
                f'<linearGradient id="vbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FAFAFC"/><stop offset=".7" stop-color="#F6F5F9"/><stop offset="1" stop-color="#EFEAF8"/></linearGradient>')
        fondo = f'<rect width="{W}" height="{H}" fill="url(#vbg)"/>'
        return PLANTILLA.replace("%W%", str(W)).replace("%H%", str(H)).replace("%DEFS%", defs) \
            .replace("%FONDO%", fondo).replace("%CAPAS%", "\n".join(self.capas))

    def render(self, carpeta: pathlib.Path, solo_html=False, con_voz=False):
        """con_voz=True mete las voces de video/voz/. Por defecto el vídeo sale SIN voz."""
        carpeta.mkdir(parents=True, exist_ok=True)
        pag = carpeta / f"{self.nombre}.html"
        pag.write_text(self.html(), encoding="utf-8")
        (carpeta / f"{self.nombre}-guion-voz.md").write_text(self.guion_md(), encoding="utf-8")
        if solo_html:
            return pag
        mudo = carpeta / f".{self.nombre}-mudo.mp4"
        subprocess.run(["node", str(pathlib.Path(__file__).parent / "render.js"), str(pag), str(self.dur), str(FPS), str(mudo)], check=True)
        audio = carpeta / f".{self.nombre}-audio.wav"
        escribir_wav(audio, mezcla(self.dur, self.sfx, self.voces() if con_voz else ()))
        final = carpeta / f"{self.nombre}.mp4"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(mudo), "-i", str(audio),
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(final)], check=True)
        mudo.unlink()
        audio.unlink()
        return final

    voces_fijas = None   # lista (inicio, fin, ruta, es_auro) que pone montar.py; si es None se buscan en video/voz/

    def voces(self):
        """Busca video/voz/<vNN>-<n>.mp3 para cada frase del guion (n empieza en 1)."""
        if self.voces_fijas is not None:
            return self.voces_fijas
        pref = self.nombre.split("-")[0]
        out = []
        for n, (s, e, _q, _f) in enumerate(self.guion, 1):
            ruta = RAIZ / "video" / "voz" / f"{pref}-{n}.mp3"
            if ruta.exists():
                out.append((s, e, ruta))
        return out

    def guion_md(self) -> str:
        filas = "\n".join(f"| {s:05.1f}–{e:05.1f} s | {q} | {f} |" for s, e, q, f in self.guion)
        return (f"# Guion de voz · {self.nombre}\n\nCada frase se genera aparte y el motor la coloca en su tramo.\n"
                f"Voz de Pertx: ElevenLabs, 'Tom - Calma y claridad' (voice_id B0r3rOF9WOwQ4BBKhRWO), modelo eleven_v4.\nLos audios van en video/voz/<vNN>-<n>.mp3 (n = número de frase).\n\n"
                f"| Tiempo | Quién | Frase |\n|---|---|---|\n{filas}\n")


def _tam(palabra):
    n = len(palabra)
    return 40 if n <= 8 else 34 if n <= 11 else 28 if n <= 14 else 23


# ---------- fotos de Pertx (Kreo, cabeza pixelada) ----------

FOTOS = RAIZ / "personaje" / "higgsfield" / "ok"
_CACHE_FOTOS: dict[str, str] = {}

POSES = {   # (sentado en el sillón, de pie)
    "senalar": ("03-senala-arriba", "26-pie-senala-arriba"), "celebrar": ("13-celebra", "33-pie-celebra"),
    "movil": ("07-movil", "29-pie-movil"), "portatil": ("08-portatil", "39-suelo-portatil"),
    "camiseta": ("09-camiseta", "30-pie-camiseta"), "caja": ("10-caja", "31-pie-caja"), "bolsa": ("10-caja", "31-pie-caja"),
    "moneda": ("21-monedas", "36-pie-monedas"), "monedas": ("21-monedas", "36-pie-monedas"), "euro": ("21-monedas", "36-pie-monedas"),
    "libro": ("19-libreta", "19-libreta"), "papel": ("19-libreta", "19-libreta"), "error": ("22-facepalm", "32-pie-hombros"),
    "camina": ("17-andando", "17-andando"), "salta": ("13-celebra", "33-pie-celebra"),
    "pensativo": ("14-piensa", "34-pie-piensa"), "sorprendido": ("12-hombros", "32-pie-hombros"),
    "decidido": ("15-brazos-cruzados", "28-pie-brazos-cruzados"), "feliz": ("23-saluda", "37-pie-saluda"),
}
POR_DEFECTO = (["02-explica", "05-inclinado", "04-senala-lado", "01-base"], ["25-pie-explica", "41-pared", "27-pie-senala-lado", "42-mesa"])


def _foto_uri(nombre):
    """(data URI del .webp con fondo transparente, caja de la cabeza en fracciones) o None."""
    if nombre not in _CACHE_FOTOS:
        ruta = FOTOS / f"{nombre}.webp"
        if not ruta.exists():
            return None
        import base64
        cabezas = json.loads((FOTOS / "cabezas.json").read_text(encoding="utf-8")) if (FOTOS / "cabezas.json").exists() else {}
        _CACHE_FOTOS[nombre] = ("data:image/webp;base64," + base64.b64encode(ruta.read_bytes()).decode(), cabezas.get(nombre))
    return _CACHE_FOTOS[nombre]


def elegir_foto(prop, ojos, mov, pista, sentado=True, semilla=0):
    """Devuelve la foto (data URI) que mejor encaja, o None si no hay fotos."""
    if not FOTOS.exists():
        return None
    col = 0 if sentado else 1
    for clave in [prop, *sorted(pista), mov if mov in ("camina", "salta") else None, ojos]:
        if clave in POSES:
            return _foto_uri(POSES[clave][col])
    lista = POR_DEFECTO[col]
    return _foto_uri(lista[semilla % len(lista)])


# ---------- piezas de dibujo reutilizables ----------

def panel(x, y, w, h, titulo=""):
    """Tarjeta blanca con sombra suave (estilo violeta)."""
    t = (f'<circle cx="{x+14}" cy="{y+13}" r="3" fill="{VIOLETA}"/><circle cx="{x+24}" cy="{y+13}" r="3" fill="{LILA}"/><circle cx="{x+34}" cy="{y+13}" r="3" fill="{LILA}"/>'
         f'<text x="{x+w/2}" y="{y+17}" font-family="{FUENTE}" font-size="9" font-weight="700" fill="{GRIS_T}" text-anchor="middle">{esc(titulo)}</text>'
         f'<path d="M{x+10} {y+25} H{x+w-10}" stroke="#EFEAF7"/>') if titulo else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="#FFFFFF" filter="url(#sombra)"/>{t}')


def texto(x, y, t, tam=11, color=CREMA, peso=600, anchor="start", mono=False, extra=""):
    fam = "'IBM Plex Mono', 'DejaVu Sans Mono', monospace" if mono else FUENTE
    return f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{tam}" font-weight="{peso}" fill="{color}" text-anchor="{anchor}"{extra}>{esc(t)}</text>'


def escribiendo(x, y, t, s, e, tam=11, color=CREMA, mono=True):
    """Texto que se escribe letra a letra entre s y e."""
    return texto(x, y, "", tam, color, 500, mono=mono, extra=f' data-type="{s},{e}" data-full="{esc(t)}"')


def etiqueta(x, y, t, oro=True, w=None):
    w = w or (len(t) * 7 + 22)
    fondo, color = (GOLD, "#FFFFFF") if oro else ("#ECE7F5", "#6E6A78")
    return (f'<rect x="{x}" y="{y}" width="{w}" height="18" rx="9" fill="{fondo}"/>'
            + texto(x + w / 2, y + 12.5, t, 9, color, 800, "middle"))


def barra(x, y, w, s, e, desde=0.0, hasta=1.0, color=GOLD):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="8" rx="4" fill="#ECE7F5"/>'
            f'<rect x="{x}" y="{y}" width="{w*desde}" height="8" rx="4" fill="{color}" data-w="{s},{e},{w*desde},{w*hasta}"/>')


def movil(x, y, k=1.0, contenido=""):
    return (f'<g transform="translate({x} {y}) scale({k})">'
            f'<rect x="0" y="0" width="120" height="220" rx="18" fill="#FFFFFF" stroke="#DCD5EA" stroke-width="2" filter="url(#sombra)"/>'
            f'<rect x="8" y="10" width="104" height="200" rx="12" fill="#FFFFFF"/>'
            f'<rect x="45" y="14" width="30" height="5" rx="2.5" fill="#ECE7F5"/>{contenido}</g>')


# ---------- audio ----------

def _env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / r)


def musica(dur):
    """Base oscura y tranquila: 84 BPM, La menor, bombo + charles + sub + acordes de pad."""
    n = int(dur * SR)
    out = np.zeros(n)
    bpm = 84
    beat = 60 / bpm
    # acordes (Am, F, Dm, E) en frecuencias
    acordes = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [146.83, 174.61, 220.0], [164.81, 207.65, 246.94]]
    bajos = [55.0, 43.65, 36.71, 41.20]
    t_all = np.arange(n) / SR
    compas = beat * 4
    for i in range(int(dur / compas) + 1):
        t0 = i * compas
        a = acordes[i % 4]
        i0, i1 = int(t0 * SR), min(n, int((t0 + compas) * SR))
        if i0 >= n:
            break
        tt = t_all[i0:i1] - t0
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (compas - tt) / 0.4)
        pad = sum(np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2.003 * tt) for f in a)
        out[i0:i1] += 0.035 * pad * env
        out[i0:i1] += 0.10 * np.sin(2 * np.pi * bajos[i % 4] * tt) * env
    for k in range(int(dur / beat) + 1):
        t0 = k * beat
        i0 = int(t0 * SR)
        if i0 >= n:
            break
        if k % 2 == 0:  # bombo
            m = min(n - i0, int(0.35 * SR))
            tt = np.arange(m) / SR
            f = 50 + 70 * np.exp(-tt * 30)
            out[i0:i0 + m] += 0.45 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
        for h in (0, 0.5):  # charles en corcheas
            j0 = int((t0 + h * beat) * SR)
            m = min(n - j0, int(0.05 * SR))
            if m > 0:
                out[j0:j0 + m] += 0.03 * np.random.default_rng(k * 2 + int(h * 2)).standard_normal(m) * _env(m, 0.001, 0.015)
        if k % 4 == 2:  # palmada suave
            m = min(n - i0, int(0.2 * SR))
            out[i0:i0 + m] += 0.08 * np.random.default_rng(1000 + k).standard_normal(m) * _env(m, 0.001, 0.06)
    # entrada y salida suaves
    fade = int(1.0 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out


def efecto(tipo):
    if tipo == "ding":
        m = int(0.6 * SR)
        tt = np.arange(m) / SR
        return 0.22 * (np.sin(2 * np.pi * 1318.5 * tt) + 0.5 * np.sin(2 * np.pi * 1975.5 * tt)) * _env(m, 0.002, 0.18)
    if tipo == "pop":
        m = int(0.12 * SR)
        tt = np.arange(m) / SR
        return 0.25 * np.sin(2 * np.pi * (600 + 900 * np.exp(-tt * 40)) * tt) * _env(m, 0.001, 0.03)
    if tipo == "error":
        m = int(0.35 * SR)
        tt = np.arange(m) / SR
        return 0.15 * np.sign(np.sin(2 * np.pi * 180 * tt)) * _env(m, 0.002, 0.12)
    # whoosh: ruido filtrado que sube y baja
    m = int(0.45 * SR)
    rng = np.random.default_rng(7)
    ruido = rng.standard_normal(m)
    k = np.ones(40) / 40
    suave = np.convolve(ruido, k, mode="same")
    env = np.sin(np.linspace(0, np.pi, m)) ** 2
    return 0.35 * (ruido - suave) * env * 0.5 + 0.2 * suave * env


# Filtro de voz de Auro: un poco más aguda, metálica y con eco corto (todo local y gratis).
FILTRO_ROBOT = ("asetrate=44100*1.10,aresample=44100,atempo=0.91,"
                "aecho=0.8:0.6:12:0.35,aphaser=type=t:speed=2:decay=0.4,highpass=f=180")


def leer_audio(ruta, tempo=1.0, robot=False):
    """Decodifica un audio (mp3, wav...) a mono 44,1 kHz con ffmpeg. tempo>1 lo acelera sin cambiar el tono."""
    cadena = [FILTRO_ROBOT] if robot else []
    if abs(tempo - 1) > 0.001:
        cadena.append(f"atempo={tempo:.3f}")
    filtros = ["-af", ",".join(cadena)] if cadena else []
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(ruta), *filtros,
                          "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768


def mezcla(dur, sfx, voces=()):
    n = int(dur * SR)
    mus = musica(dur)
    mus = mus / (np.max(np.abs(mus)) or 1)
    voz = np.zeros(n)
    hay_voz = np.zeros(n)
    for v in voces:
        s, e, ruta = v[:3]
        robot = len(v) > 3 and v[3]
        hueco = max(0.5, e - s - 0.05)
        a = leer_audio(ruta, robot=robot)
        tempo = min(1.15, len(a) / SR / hueco) if len(a) / SR > hueco else 1.0
        if tempo > 1:
            a = leer_audio(ruta, tempo, robot)
        a = a / (np.max(np.abs(a)) or 1) * 0.92
        i0 = int(s * SR)
        m = min(len(a), n - i0)
        voz[i0:i0 + m] += a[:m]
        hay_voz[i0:i0 + m] = 1
    # la música baja cuando habla Pertx (con transiciones suaves)
    k = int(0.25 * SR)
    suave = np.convolve(hay_voz, np.ones(k) / k, mode="same") if voces else hay_voz
    nivel_musica = 0.30 - 0.18 * suave if voces else np.full(n, 0.45)
    fx = np.zeros(n)
    for t, tipo in sfx:
        e = efecto(tipo)
        i0 = int(t * SR)
        m = min(len(e), n - i0)
        if m > 0:
            fx[i0:i0 + m] += e[:m]
    out = voz + mus * nivel_musica + fx * (0.45 if voces else 0.9)
    return np.tanh(out * 1.1) * 0.9


def escribir_wav(ruta, mono):
    est = (np.stack([mono, mono], axis=1) * 32767).astype("<i2")
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(est.tobytes())


PLANTILLA = r"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<style>html,body{margin:0;background:#F7F2FA}svg{display:block}</style></head>
<body>
<svg id="v" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %W% %H%" width="%W%" height="%H%">
<defs>%DEFS%</defs>
%FONDO%
%CAPAS%
</svg>
<script>
const capas=[...document.querySelectorAll('[data-s]')];
const ease=x=>x<=0?0:x>=1?1:1-Math.pow(1-x,3);
window.setT=function(t){
  for(const el of capas){
    const s=+el.dataset.s,e=+el.dataset.e,a=el.dataset.a,din=+el.dataset.din,dout=+el.dataset.dout;
    if(t<s||t>e){el.style.opacity=0;continue}
    const pi=ease((t-s)/din),po=ease((e-t)/dout);
    let tf='';
    if(a==='pop')tf=`scale(${0.82+0.18*pi})`;
    else if(a==='up')tf=`translateY(${(1-pi)*28}px)`;
    else if(a==='left')tf=`translateX(${(1-pi)*-50}px)`;
    else if(a==='right')tf=`translateX(${(1-pi)*50}px)`;
    else if(a==='down')tf=`translateY(${(1-pi)*-40}px)`;
    else if(a==='desde')tf=`translate(${(1-pi)*(+el.dataset.dx)}px,${(1-pi)*(+el.dataset.dy)}px) scale(${0.55+0.45*pi})`;
    if(el.dataset.rot)tf+=` rotate(${(t-s)*(+el.dataset.rot)}deg)`;
    const m=el.dataset.mov;
    if(m){
      if(m==='camina'){const w=Math.min(1,(t-s)/1.3);tf=`translateX(${(1-ease(w))*-190}px) translateY(${w<1?-Math.abs(Math.sin(t*Math.PI*3.4))*6:0}px) `+tf;}
      if(m==='salta'){const j=(t-s)%1.1;tf+=` translateY(${j<0.45?-Math.sin(j/0.45*Math.PI)*24:0}px)`;}
      tf+=` translateY(${Math.sin(t*2*Math.PI*0.45)*1.3}px)`;
      const vivo=(m!=='idle');
      const cab=el.querySelector('.pxcab');
      if(cab)cab.style.transform=`rotate(${vivo?Math.sin(t*2*Math.PI*1.6)*2.6+Math.sin(t*2*Math.PI*0.55)*1.2:Math.sin(t*2*Math.PI*0.35)*1.3}deg)`;
      const br=el.querySelector('.pxbrazo');
      if(br)br.style.transform=`rotate(${Math.sin(t*2*Math.PI*(vivo?0.9:0.45)+1)*(vivo?3.2:1.4)}deg)`;
    }
    if(el.dataset.f){const [amp,per]=el.dataset.f.split(',').map(Number);tf+=` translateY(${Math.sin(t*2*Math.PI/per)*amp}px)`}
    el.style.opacity=Math.min(pi,po);el.style.transform=tf;
  }
  for(const el of document.querySelectorAll('[data-type]')){
    const [s,e]=el.dataset.type.split(',').map(Number),full=el.dataset.full;
    el.textContent=full.slice(0,Math.round(Math.max(0,Math.min(1,(t-s)/(e-s)))*full.length));
  }
  for(const el of document.querySelectorAll('[data-w]')){
    const [s,e,a,b]=el.dataset.w.split(',').map(Number);
    el.setAttribute('width',a+(b-a)*ease((t-s)/(e-s)));
  }
  for(const el of document.querySelectorAll('[data-count]')){
    const [s,e,a,b]=el.dataset.count.split(',').map(Number);
    el.textContent=Math.round(a+(b-a)*ease((t-s)/(e-s)))+(el.dataset.suf||'');
  }
  for(const el of document.querySelectorAll('.blink')){
    const ph=(t+(+el.dataset.o))%3.6;el.style.opacity=ph<0.13?1:0;
  }
};
window.setT(0);
</script>
</body></html>
"""


def fondo_escena(tipo):
    """Fondos: limpio por defecto (estilo referencia). Los escenarios antiguos solo con prefijo «dibujo-»."""
    if tipo == "violeta":
        return f'<rect width="{W}" height="{H}" fill="{VIOLETA}"/>'
    if not str(tipo).startswith("dibujo-"):
        return ""
    tipo = tipo[7:]
    if tipo == "habitacion":
        return (f'<rect x="26" y="78" width="104" height="104" rx="14" fill="#FFFFFF" filter="url(#sombra)"/>'
                f'<path d="M78 84 V176 M32 130 H124" stroke="{LILA}" stroke-width="3"/>'
                f'<rect x="214" y="100" width="116" height="5" rx="2.5" fill="{LILA}"/>'
                f'<rect x="224" y="78" width="12" height="22" rx="2" fill="#DCD5EA"/><rect x="240" y="84" width="10" height="16" rx="2" fill="{LILA}"/><rect x="254" y="74" width="14" height="26" rx="2" fill="{GOLD3}"/>'
                f'<rect x="0" y="470" width="360" height="170" fill="#EFE9F8"/><rect x="0" y="468" width="360" height="3" fill="{LILA}"/>')
    if tipo == "calle":
        tiendas = ""
        for k, (x, w, h) in enumerate([(-10, 90, 190), (84, 100, 230), (188, 86, 200), (278, 100, 220)]):
            y = 470 - h
            tiendas += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#FFFFFF" stroke="{LILA}"/>'
                        f'<path d="M{x} {470 - 84} H{x + w} L{x + w - 6} {470 - 70} H{x + 6} Z" fill="{VIOLETA if k % 2 else GOLD3}" opacity=".85"/>'
                        + "".join(f'<rect x="{x + 12 + c * 22}" y="{y + 18 + f * 30}" width="12" height="16" rx="2" fill="{LILA}"/>'
                                  for f in range((h - 110) // 30) for c in range(max(1, (w - 20) // 22))))
        return f'{tiendas}<rect x="0" y="470" width="360" height="170" fill="#EFE9F8"/><path d="M0 520 H360" stroke="#DCD5EA" stroke-width="3" stroke-dasharray="26 18"/>'
    if tipo == "escenario":
        return (f'<linearGradient id="fspot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VIOLETA}" stop-opacity=".10"/><stop offset="1" stop-color="{VIOLETA}" stop-opacity=".02"/></linearGradient>'
                f'<path d="M150 0 H210 L300 470 H60 Z" fill="url(#fspot)"/>'
                f'<ellipse cx="180" cy="474" rx="140" ry="18" fill="{VIOLETA}" opacity=".06" stroke="{VIOLETA}" stroke-opacity=".25"/>')
    if tipo == "violeta":
        return f'<rect width="{W}" height="{H}" fill="{VIOLETA}"/>'
    return ""


def perfil_movil(x=176, y=86):
    """Móvil con el perfil de @pertx y el botón Seguir (para el CTA)."""
    return movil(x, y, 1.0,
                 f'<circle cx="60" cy="56" r="22" fill="#F1EEF6" stroke="{GOLD}" stroke-width="2"/>'
                 + texto(60, 61, "PX", 12, GOLD, 800, "middle")
                 + texto(60, 96, "@pertx", 11, CREMA, 800, "middle")
                 + texto(60, 112, "Construyo negocios", 7.5, "#6E6A78", 500, "middle")
                 + texto(60, 122, "con IA desde 0", 7.5, "#6E6A78", 500, "middle")
                 + f'<rect x="20" y="136" width="80" height="24" rx="12" fill="{GOLD}"/>' + texto(60, 152, "Seguir", 10, "#FFFFFF", 800, "middle")
                 + "".join(f'<rect x="{14+n*32}" y="172" width="28" height="30" rx="4" fill="#F1EEF6"/>' for n in range(3)))
