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
        self.subs: list[str] = []        # subtítulos: fuera de la cámara (no hacen zoom)
        self.fijos: list[str] = []       # Pertx: quieto, fuera de la cámara
        self.golpes: list[float] = []    # pequeños «bumps» de cámara (uno por subtítulo)
        self.cortes: list[float] = []    # inicio de cada escena: la cámara hace un «golpe» de zoom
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
                w, h, cabeza_y, centro = 360, 640, 300, 262
            else:
                w, h, cabeza_y = 252, 448, 432
                centro = centro if gris else 272
            fx, fy = centro - (hx + hw / 2) * w, cabeza_y - hy * h
            img = f'<image href="{uri}" x="{fx:.1f}" y="{fy:.1f}" width="{w}" height="{h}"{filtro}/>'
            self.fijos.append(f'<g data-s="{s}" data-e="{e}" data-a="fade" data-din="0.12" data-dout="0.08" style="opacity:0">{img}</g>')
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

    def fijo(self, s, e, svg, a="pop", din=0.25):
        """Elemento que NO se mueve con la cámara (p. ej. la pastilla de arriba)."""
        self.fijos.append(f'<g data-s="{s}" data-e="{e}" data-a="{a}" data-din="{din}" data-dout="0.1" '
                          f'style="opacity:0;transform-box:fill-box;transform-origin:center">{svg}</g>')

    def objeto(self, s, e, x, y, tipo, etiqueta="", k=1.0, a="pop", dx=0, dy=0, gira=0, flota=None, din=0.35, foto=True):
        """Un objeto: en foto (personaje/apoyo/ok) si la hay; si no, el dibujo de video/objetos.py.
        a='desde' lo trae desde (x+dx, y+dy); gira = grados por segundo."""
        uri = _apoyo_uri(tipo) if foto else None
        if uri:
            ejemplo = tipo.startswith("ej-")
            t = (200 if ejemplo else 104) * k     # los ejemplos de móvil van grandes y sin anillo
            fondo_anillo = anillo(x, y, t * 0.52, s + 0.1, s + 0.7) if not (ejemplo or tipo.startswith(("mano", "manos"))) else ""
            svg = fondo_anillo + f'<image href="{uri}" x="{x - t / 2:.1f}" y="{y - t / 2:.1f}" width="{t:.1f}" height="{t:.1f}"/>'
            if tipo.startswith("cartel") or tipo == "manos-cartel":
                svg += _texto_cartel(tipo, x, y, t, etiqueta)   # en los carteles el texto va solo dentro, sin repetirlo abajo
            elif etiqueta:
                svg += etiqueta_violeta(x, y + t / 2 + 6, etiqueta)
        else:
            svg = f'<g transform="translate({x} {y})">{_objetos.objeto(tipo, etiqueta, k)}</g>'
        extra = f' data-dx="{dx}" data-dy="{dy}"' + (f' data-rot="{gira}"' if gira else "")
        self.add(s, e, svg, a=a, din=din, flota=flota, extra=extra)
        self.sfx.append((s, {"check": "ding", "error": "error", "cohete": "sube"}.get(tipo, "pop")))

    def fondo(self, s, e, tipo):
        if tipo and tipo != "noche":
            self.add(s, e, fondo_escena(tipo), a="fade", din=0.3, dout=0.3)

    def auro(self, s, e, x, y, k, cara="feliz", a="pop"):
        # Auro se dibuja centrado en (300,244) dentro de su marco: lo movemos para que su centro quede en (x,y)
        svg = f'<g transform="translate({x - 300 * k} {y - 244 * k}) scale({k})">{_auro.auro("v", cara)}</g>'
        self.add(s, e, svg, a=a, flota=(3, 2.2))

    def sub(self, s, e, peque, grande):
        """Subtítulo estilo referencia: frase corta en negro; si es una palabra sola, grande y en el centro."""
        frase = f"{peque} {grande}".strip()
        y = getattr(self, "sub_y", 400)
        sx = getattr(self, "sub_x", W / 2)
        if not peque and " " not in grande and 3 <= len(grande) <= 11 and not any(c.isdigit() for c in grande):
            svg = (f'<text x="{sx}" y="{y + 6}" font-family="{FUENTE}" font-size="{38 if len(grande) <= 7 else 30}" font-weight="900" fill="#1D1D22" '
                   f'text-anchor="middle" letter-spacing="-1.2" stroke="#F6F5F9" stroke-width="7" paint-order="stroke" stroke-linejoin="round">{esc(grande.lower())}</text>')
        else:
            tam = 20 if len(frase) <= 18 else 17 if len(frase) <= 26 else 14.5
            svg = (f'<text x="{sx}" y="{y}" font-family="{FUENTE}" font-size="{tam}" font-weight="700" fill="#1D1D22" '
                   f'text-anchor="middle" letter-spacing="-.3" stroke="#F6F5F9" stroke-width="5" paint-order="stroke" stroke-linejoin="round">{esc(frase)}</text>')
        self.golpes.append(s)
        if not peque and " " not in grande:
            self.sfx.append((s, "clic"))
        self.subs.append(f'<g data-s="{s}" data-e="{e}" data-a="pop" data-din="0.12" data-dout="0.03" '
                         f'style="opacity:0;transform-box:fill-box;transform-origin:center">{svg}</g>')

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
            .replace("%FONDO%", fondo).replace("%CAPAS%", '<g id="cam" style="transform-origin:180px 330px">' + "\n".join(self.capas) + "</g>\n" + "\n".join(self.fijos) + "\n" + "\n".join(self.subs)) \
            .replace("%CORTES%", json.dumps(sorted(self.cortes))).replace("%GOLPES%", json.dumps(sorted(self.golpes)))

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


APOYO = RAIZ / "personaje" / "apoyo" / "ok"
APOYO_TIPOS = {   # tipo de objeto del guion → foto de apoyo
    "camiseta": "a-camiseta", "camiseta-futbol": "a-camiseta-futbol", "sudadera": "a-sudadera", "caja": "a-caja",
    "bolsa": "a-caja", "calendario": "a-calendario", "movil": "a-movil", "portatil": "a-portatil", "web": "a-portatil",
    "grafica": "a-grafica", "cohete": "a-cohete", "bombilla": "a-bombilla", "tienda": "a-tienda", "monedas": "a-hucha",
    "hucha": "a-hucha", "calculadora": "a-calculadora", "megafono": "a-megafono", "plancha": "a-plancha",
    "mano-arriba": "a-mano-arriba", "mano-lado": "a-mano-lado", "mano-pulgar": "a-mano-pulgar", "mano-movil": "a-mano-movil",
    "mano-monedas": "a-mano-monedas", "mano-abierta": "a-mano-abierta", "mano-tarjeta": "a-mano-tarjeta", "manos-cartel": "a-manos-cartel", "cartel": "a-cartel",
    "papel": "a-papel", "contrato": "a-papel", "libreta": "a-libreta",
    # ejemplos en pantalla de móvil (personaje/apoyo/ejemplos.js)
    **{n: n for n in ("ej-web-fea", "ej-web-bonita", "ej-prompt-malo", "ej-prompt-bueno", "ej-tienda-cerrada",
                      "ej-tienda-movil", "ej-maps-sin-web", "ej-hoja-cuentas", "ej-envios", "ej-mi-web")},
}
_CACHE_APOYO: dict[str, str] = {}


def _apoyo_uri(tipo):
    nombre = APOYO_TIPOS.get(tipo)
    if not nombre or not (APOYO / f"{nombre}.webp").exists():
        return None
    if nombre not in _CACHE_APOYO:
        import base64
        _CACHE_APOYO[nombre] = "data:image/webp;base64," + base64.b64encode((APOYO / f"{nombre}.webp").read_bytes()).decode()
    return _CACHE_APOYO[nombre]


def etiqueta_violeta(cx, y, t):
    w = len(t) * 6.6 + 20
    return (f'<rect x="{cx - w / 2:.1f}" y="{y:.1f}" width="{w:.1f}" height="17" rx="8.5" fill="#30009C"/>'
            f'<text x="{cx}" y="{y + 12:.1f}" font-family="{FUENTE}" font-size="9" font-weight="800" fill="#FFFFFF" text-anchor="middle">{esc(t)}</text>')


def _texto_cartel(tipo, x, y, t, texto_cartel):
    """Escribe el texto dentro del cartel de la foto: en 1 o 2 líneas y del tamaño justo para que no se salga."""
    cy = y - t * (0.08 if tipo == "manos-cartel" else 0.12)
    palabras = str(texto_cartel).split()
    lineas = [" ".join(palabras)]
    if len(lineas[0]) > 11 and len(palabras) > 1:
        corte = min(range(1, len(palabras)), key=lambda i: abs(len(" ".join(palabras[:i])) - len(" ".join(palabras[i:]))))
        lineas = [" ".join(palabras[:corte]), " ".join(palabras[corte:])]
    ancho = t * (0.5 if tipo == "manos-cartel" else 0.6)
    tam = min(t * 0.11, ancho / (0.62 * max(len(l) for l in lineas)))
    y0 = cy - (len(lineas) - 1) * tam * 0.55
    return "".join(f'<text x="{x}" y="{y0 + i * tam * 1.1:.1f}" font-family="{FUENTE}" font-size="{max(6, tam):.1f}" font-weight="900" '
                   f'fill="#1D1D22" text-anchor="middle">{esc(l)}</text>' for i, l in enumerate(lineas))


# ---------- gráficos animados (motion graphics como en las referencias) ----------

def contorno(x, y, w, h, s, e, rx=16, color="#30009C", grosor=2.2):
    """Borde violeta que se dibuja solo alrededor de una tarjeta, entre s y e."""
    largo = 2 * (w + h)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="none" stroke="{color}" stroke-width="{grosor}" '
            f'data-draw="{s},{e},{largo:.0f}" style="stroke-dasharray:{largo:.0f};stroke-dashoffset:{largo:.0f}"/>')


def anillo(cx, cy, r, s, e, color="#30009C"):
    """Anillo violeta que se dibuja alrededor de un objeto."""
    largo = 2 * math.pi * r
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" '
            f'transform="rotate(-90 {cx} {cy})" data-draw="{s},{e},{largo:.0f}" style="stroke-dasharray:{largo:.0f};stroke-dashoffset:{largo:.0f}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r - 7}" fill="#EFEAF8" opacity=".55"/>')


def punto_ruta(paradas):
    """Punto negro que salta de un sitio a otro: paradas = [(segundo, x, y), ...]."""
    ruta = ";".join(f"{t:.2f},{x:.1f},{y:.1f}" for t, x, y in paradas)
    t0, x0, y0 = paradas[0]
    return (f'<circle cx="{x0}" cy="{y0}" r="7" fill="#1D1D22" data-ruta="{ruta}"/>')


def numero_que_cuenta(valor, s, e):
    """'5.000 €' → (prefijo, número, sufijo) para el contador animado, o None si no es un número."""
    import re as _re
    m = _re.match(r"^([−\-+]?)([\d.]+)(.*)$", valor.strip())
    if not m:
        return None
    try:
        n = int(m.group(2).replace(".", ""))
    except ValueError:
        return None
    return f' data-count="{s},{e},0,{n}" data-pre="{m.group(1)}" data-suf="{esc(m.group(3))}"'


def insignia_numero(cx, cy, n, s):
    """Círculo violeta con un número que salta (Error 1, Paso 2…), con anillo que se dibuja."""
    return (anillo(cx, cy, 30, s + 0.05, s + 0.55)
            + f'<circle cx="{cx}" cy="{cy}" r="22" fill="#30009C"/>'
            f'<text x="{cx}" y="{cy + 8}" font-family="{FUENTE}" font-size="23" font-weight="900" fill="#FFFFFF" text-anchor="middle">{n}</text>')


def rejilla_puntos(x0, y0, cols, filas, s, e, paso=19, r=5.5):
    """Rejilla de puntos lila que se van llenando de violeta (motivo de las referencias)."""
    out, total = [], cols * filas
    dur = max(0.6, (e - s) * 0.7)
    for k in range(total):
        c, f = k % cols, k // cols
        x, y = x0 + c * paso, y0 + f * paso
        t = s + 0.2 + dur * k / total
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#E4DEF0"/>'
                   f'<g data-s="{t:.2f}" data-e="{e}" data-a="pop" data-din="0.18" data-dout="0.1" style="opacity:0;transform-box:fill-box;transform-origin:center">'
                   f'<circle cx="{x}" cy="{y}" r="{r}" fill="#30009C"/></g>')
    return "".join(out)


def grafica_que_sube(x, y, w, h, s, e):
    """Tarjeta con una línea que se dibuja subiendo (como los gráficos de las referencias)."""
    pts = [(0, .85), (.18, .7), (.34, .74), (.5, .5), (.66, .55), (.82, .28), (1, .1)]
    d = "M" + " L".join(f"{x + 14 + px * (w - 28):.1f} {y + 14 + py * (h - 28):.1f}" for px, py in pts)
    largo = w * 1.6
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#FFFFFF" filter="url(#sombra)"/>'
            f'<path d="{d}" fill="none" stroke="#30009C" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" '
            f'data-draw="{s},{e},{largo:.0f}" style="stroke-dasharray:{largo:.0f};stroke-dashoffset:{largo:.0f}"/>')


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
    """Música épica y chulona, sintetizada: trap a 140 BPM (medio tiempo) en Re menor (Dm–B♭–F–C),
    808 con caída, charles con redobles, cuerdas épicas, metales en cada compás y un «boom» cada 4."""
    n = int(dur * SR)
    out = np.zeros(n)
    bpm = 140
    beat = 60 / bpm
    compas = 4 * beat
    rng = np.random.default_rng(9)
    acordes = [[146.83, 174.61, 220.00], [116.54, 146.83, 174.61], [174.61, 220.00, 261.63], [130.81, 164.81, 196.00]]
    raices = [36.71, 29.14, 43.65, 32.70]   # 808: D1, B♭0, F1, C1

    def sierra(f, m, det=0.0):
        tt = np.arange(m) / SR
        x = np.zeros(m)
        for k in range(1, 9):   # sierra suave (8 armónicos)
            x += np.sin(2 * np.pi * f * (1 + det) * k * tt) / k
        return x

    for c in range(int(dur / compas) + 1):
        t0 = c * compas
        i0 = int(t0 * SR)
        if i0 >= n:
            break
        a, r = acordes[c % 4], raices[c % 4]
        m = min(n - i0, int(compas * SR))
        tt = np.arange(m) / SR
        # cuerdas épicas (dos capas desafinadas, entran y salen suaves)
        env = np.minimum(1, tt / 0.25) * np.minimum(1, (compas - tt) / 0.2)
        cuerdas = sum(sierra(f, m, -0.003) + sierra(f, m, 0.003) + 0.5 * sierra(f * 2, m) for f in a)
        out[i0:i0 + m] += 0.010 * cuerdas * env
        # metales: golpe en el 1 de cada compás
        mb = min(n - i0, int(0.45 * SR))
        tb = np.arange(mb) / SR
        out[i0:i0 + mb] += 0.022 * sum(sierra(f * 2, mb) for f in a) * np.minimum(1, tb / 0.01) * np.exp(-tb / 0.16)
        # 808 con pequeña caída de tono, en el 1 y en el «y» del 2
        for off in (0, 1.5):
            j0 = int((t0 + off * beat) * SR)
            m8 = min(n - j0, int(beat * 1.4 * SR))
            if m8 <= 0:
                continue
            t8 = np.arange(m8) / SR
            f = r * 2 * (1 + 0.5 * np.exp(-t8 * 30))
            out[j0:j0 + m8] += 0.34 * np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, t8 / 0.003) * np.exp(-t8 / 0.55)
        # «boom» épico cada 4 compases
        if c % 4 == 0:
            mm = min(n - i0, int(1.4 * SR))
            tm = np.arange(mm) / SR
            out[i0:i0 + mm] += 0.45 * np.sin(2 * np.pi * np.cumsum(32 + 60 * np.exp(-tm * 9)) / SR) * np.exp(-tm / 0.5)
    # batería trap: bombo en 1 y «y» del 2, palmada+caja en el 3, charles en semicorcheas con redobles
    for k in range(int(dur / beat) + 1):
        t0 = k * beat
        i0 = int(t0 * SR)
        if i0 >= n:
            break
        pos = k % 4
        if pos == 2:
            mc = min(n - i0, int(0.25 * SR))
            tc = np.arange(mc) / SR
            out[i0:i0 + mc] += 0.22 * rng.standard_normal(mc) * np.exp(-tc / 0.07) + 0.12 * np.sin(2 * np.pi * 190 * tc) * np.exp(-tc / 0.05)
        sub = 6 if (k % 8 == 7) else 4     # redoble cada 2 compases
        for h in range(sub):
            j0 = int((t0 + h * beat / sub) * SR)
            mh = min(n - j0, int(0.035 * SR))
            if mh > 0:
                out[j0:j0 + mh] += (0.03 if h % 2 == 0 else 0.018) * rng.standard_normal(mh) * _env(mh, 0.0004, 0.01)
    fade = int(0.5 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    return np.tanh(out * 1.2)


def _ruido(m, semilla=7):
    return np.random.default_rng(semilla).standard_normal(m)


def _paso_banda(x, bajo, alto):
    """Filtro paso banda sencillo por FFT."""
    f = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    f[(fr < bajo) | (fr > alto)] = 0
    return np.fft.irfft(f, len(x))


def _toc(f, dur=0.07, vol=0.30, caida=0.045):
    """«Toc» suave de interfaz (como en las referencias): tono corto que baja un poco + un clic mínimo."""
    m = int(dur * SR); tt = np.arange(m) / SR
    fr = f * (1 + 0.35 * np.exp(-tt * 90))
    tono = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt / (caida / 3))
    clic = _paso_banda(_ruido(m, 3), 1500, 6000) * np.exp(-tt / 0.002)
    return vol * (tono + 0.15 * clic / (np.max(np.abs(clic)) or 1)) * _env(m, 0.0006, dur * 0.9)


def _sub(f=64, dur=0.55, vol=0.75, caida=0.25, desde=110):
    """Golpe sub-grave: seno que cae de `desde` a `f` Hz y se apaga en ~`caida` s (el «boom» de las referencias)."""
    m = int(dur * SR); tt = np.arange(m) / SR
    fr = f + (desde - f) * np.exp(-tt * 45)
    x = np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(fr) / SR)) * np.exp(-tt / (caida / 2.3))
    return vol * x * np.minimum(1, tt / 0.004)


def efecto(tipo):
    """Efectos copiados de los vídeos de referencia (medidos en su audio): pocos, graves y suaves.
    - boom: sub-grave ~64 Hz, cae en ~0,25 s (cuando aparece algo grande)
    - impacto: golpe seco ~145 Hz + sub (pantalla violeta, insignias)
    - pop / clic / tic: «toc» suave ~780 Hz (tarjetas, objetos, palabras grandes), más flojo en tic
    - burbuja: «bloop» que sube (el punto que salta, el check)
    - whoosh: en las referencias los cortes van sin whoosh → silencio
    """
    if tipo == "whoosh":
        return np.zeros(int(0.05 * SR))
    if tipo in ("boom", "error"):
        return _sub(64, 0.6, 0.8 if tipo == "boom" else 0.7, 0.26)
    if tipo == "impacto":
        return _sub(145, 0.5, 0.55, 0.23, desde=230) + _sub(64, 0.5, 0.35, 0.2)
    if tipo == "pop":
        return _toc(780)
    if tipo == "clic":
        return _toc(950, 0.05, 0.20, 0.03)
    if tipo == "tic":
        return _toc(1650, 0.03, 0.07, 0.015)
    if tipo in ("burbuja", "ding"):
        m = int(0.09 * SR); tt = np.arange(m) / SR
        fr = 520 + 900 * (1 - np.exp(-tt * 60))
        return (0.30 if tipo == "burbuja" else 0.34) * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt / 0.03) * np.minimum(1, tt / 0.002)
    if tipo == "sube":
        m = int(0.45 * SR); env = np.linspace(0, 1, m) ** 2.5 * np.minimum(1, (m - np.arange(m)) / (0.02 * SR))
        x = _paso_banda(_ruido(m, 5), 300, 2500)
        return 0.16 * x / (np.max(np.abs(x)) or 1) * env
    return _toc(780)


# Filtro de voz de Auro: un poco más aguda, metálica y con eco corto (todo local y gratis).
FILTRO_ROBOT = ("asetrate=44100*1.10,aresample=44100,atempo=0.91,"
                "aecho=0.8:0.6:12:0.35,aphaser=type=t:speed=2:decay=0.4,highpass=f=180")


SIN_SILENCIOS = ("silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.02,"
                 "silenceremove=stop_periods=-1:stop_duration=0.12:stop_threshold=-42dB:stop_silence=0.07,"
                 "areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.03,areverse,"
                 "atempo=1.08")


def leer_audio(ruta, tempo=1.0, robot=False):
    """Decodifica un audio (mp3, wav...) a mono 44,1 kHz con ffmpeg. tempo>1 lo acelera sin cambiar el tono."""
    # voz dinámica: fuera silencios al principio y al final, pausas internas recortadas y un 8 % más rápida
    cadena = [SIN_SILENCIOS] + ([FILTRO_ROBOT] if robot else [])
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
    nivel_musica = 0.22 - 0.12 * suave if voces else np.full(n, 0.45)
    fx = np.zeros(n)
    for t, tipo in sfx:
        e = efecto(tipo)
        i0 = int(t * SR)
        m = min(len(e), n - i0)
        if m > 0:
            fx[i0:i0 + m] += e[:m]
    out = voz + mus * nivel_musica + fx * (0.55 if voces else 0.9)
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
const CORTES=%CORTES%;
const GOLPES=%GOLPES%;
const back=x=>{x=Math.max(0,Math.min(1,x));const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2);};
const cam=document.getElementById('cam');
const ease=x=>x<=0?0:x>=1?1:1-Math.pow(1-x,3);
window.setT=function(t){
  if(false&&cam&&CORTES.length){   // cámara quieta: los gráficos no se mueven
    let k=0;for(let i=0;i<CORTES.length;i++){if(CORTES[i]<=t)k=i;}
    const dt=Math.max(0,t-CORTES[k]);
    let g=0;for(const b of GOLPES){if(b<=t&&t-b<0.5)g=Math.max(g,0.03*Math.exp(-(t-b)*11));}
    const z=1+0.15*Math.exp(-dt*9)+Math.min(0.07,0.02*dt)+g;
    const px=(k%2?1:-1)*(6+9*Math.sin(dt*1.1)), py=Math.sin(dt*0.9+k)*4+(k%3-1)*10*Math.exp(-dt*6);
    const rot=(k%2?-1:1)*1.4*Math.exp(-dt*6);
    cam.style.transform=`translate(${px}px,${py}px) scale(${z}) rotate(${rot}deg)`;
  }
  for(const el of capas){
    const s=+el.dataset.s,e=+el.dataset.e,a=el.dataset.a,din=+el.dataset.din,dout=+el.dataset.dout;
    if(t<s||t>e){el.style.opacity=0;continue}
    const pi=ease((t-s)/din),po=ease((e-t)/dout);
    let tf='';
    if(a==='pop')tf=`scale(${0.55+0.45*back((t-s)/din)})`;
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
    const n=Math.round(a+(b-a)*ease((t-s)/(e-s)));
    el.textContent=(el.dataset.pre||'')+String(n).replace(/\B(?=(\d{3})+(?!\d))/g,'.')+(el.dataset.suf||'');
  }
  for(const el of document.querySelectorAll('[data-draw]')){
    const [s,e,len]=el.dataset.draw.split(',').map(Number);
    el.style.strokeDasharray=len;el.style.strokeDashoffset=len*(1-ease((t-s)/(e-s)));
  }
  for(const el of document.querySelectorAll('[data-ruta]')){
    const tr=el.dataset.ruta.split(';').map(x=>x.split(',').map(Number));
    let x=tr[0][1],y=tr[0][2];
    for(let i=1;i<tr.length;i++){
      const [t1]=tr[i],[t0]=tr[i-1];
      if(t>=t1){x=tr[i][1];y=tr[i][2];}
      else if(t>t0){const u=ease((t-t0)/(t1-t0));x=tr[i-1][1]+(tr[i][1]-tr[i-1][1])*u;y=tr[i-1][2]+(tr[i][2]-tr[i-1][2])*u-Math.sin(u*Math.PI)*18;break;}
    }
    el.setAttribute('cx',x);el.setAttribute('cy',y);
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
    """Móvil con el perfil de @pertx.lab y el botón Seguir (para el CTA)."""
    return movil(x, y, 1.0,
                 f'<circle cx="60" cy="56" r="22" fill="#F1EEF6" stroke="{GOLD}" stroke-width="2"/>'
                 + texto(60, 61, "PX", 12, GOLD, 800, "middle")
                 + texto(60, 96, "@pertx.lab", 11, CREMA, 800, "middle")
                 + texto(60, 112, "Construyo negocios", 7.5, "#6E6A78", 500, "middle")
                 + texto(60, 122, "con IA desde 0", 7.5, "#6E6A78", 500, "middle")
                 + f'<rect x="20" y="136" width="80" height="24" rx="12" fill="{GOLD}"/>' + texto(60, 152, "Seguir", 10, "#FFFFFF", 800, "middle")
                 + "".join(f'<rect x="{14+n*32}" y="172" width="28" height="30" rx="4" fill="#F1EEF6"/>' for n in range(3)))
