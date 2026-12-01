"""Pertx v2 (diciembre 2026): estilo de las referencias «chico en el sillón».

Chico con jersey negro de cuello redondo, pantalón ancho negro, cinturón, reloj plateado
y botas marrones, sentado en un sillón de cuero negro con patas de cromo. La cara va
PIXELADA (mosaico), así sigue sin enseñarse nunca. Todo dibujado en SVG, sin imágenes externas.

Misma API que pertx_cuerpo.py para que el motor no cambie:
  cuerpo(i, prop=None, ojos=..., parpadeo=...)  → <g> de 300x400 (el sillón sale por abajo)
  defs(i)                                        → gradientes
prop: None (explica con la mano), "senalar" (señala arriba), "celebrar" (puño arriba),
      "movil" (móvil en la mano), "portatil" (portátil en las rodillas).
`ojos` y `parpadeo` se aceptan pero no se usan: la cara está pixelada.
"""
from __future__ import annotations

PIEL, PIEL_SOMBRA = "#C99A7C", "#B4856A"


def defs(i):
    return f"""
    <linearGradient id="{i}jersey" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0C0C0E"/><stop offset=".55" stop-color="#26262B"/><stop offset="1" stop-color="#0F0F11"/></linearGradient>
    <linearGradient id="{i}pant" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0B0B0D"/><stop offset=".5" stop-color="#1A1A1D"/><stop offset="1" stop-color="#0D0D0F"/></linearGradient>
    <linearGradient id="{i}cuero" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2C2C31"/><stop offset=".45" stop-color="#151518"/><stop offset="1" stop-color="#0A0A0C"/></linearGradient>
    <linearGradient id="{i}cromo" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8D929B"/><stop offset=".5" stop-color="#EEF0F3"/><stop offset="1" stop-color="#9AA0A8"/></linearGradient>
    <linearGradient id="{i}piel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D3A486"/><stop offset="1" stop-color="{PIEL_SOMBRA}"/></linearGradient>"""


# Cara en mosaico (7 x 8 bloques). H/h pelo, s piel, d ojos, m nariz, r boca, . vacío.
CARA = ["HHHHHHH",
        "HHHHHHH",
        "HsssssH",
        "hsdsdsh",
        "hssmssh",
        ".sssss.",
        ".srrrs.",
        "..sss.."]
TONOS = {
    "H": ["#2B1D16", "#3A281E", "#45302A", "#33241B"],
    "h": ["#4A3427", "#5A3E2E"],
    "s": ["#C99A7C", "#D3A486", "#BF8F72", "#CFA083", "#C4957A"],
    "d": ["#7A5442", "#6A4838"],
    "m": ["#B98568", "#B07E63"],
    "r": ["#A86A5A", "#B17262"],
}


def cara_pixelada(x0=115, y0=50, b=10):
    out = []
    for r, fila in enumerate(CARA):
        for c, k in enumerate(fila):
            if k == ".":
                continue
            tonos = TONOS[k]
            col = tonos[(r * 3 + c * 5 + r * c) % len(tonos)]
            out.append(f'<rect x="{x0 + c * b:.1f}" y="{y0 + r * b}" width="{b + .4:.1f}" height="{b + .4:.1f}" fill="{col}"/>')
    return "".join(out)


def sillon(i):
    return f"""
    <path d="M58 205 Q58 178 92 176 H208 Q242 178 242 205 V322 H58 Z" fill="url(#{i}cuero)"/>
    <path d="M100 186 V310 M150 184 V310 M200 186 V310" stroke="#26262B" stroke-width="1.2" opacity=".7"/>
    <rect x="34" y="248" width="48" height="78" rx="20" fill="url(#{i}cuero)"/>
    <rect x="218" y="248" width="48" height="78" rx="20" fill="url(#{i}cuero)"/>
    <path d="M40 256 Q58 246 76 256" stroke="#3A3A40" stroke-width="2" fill="none"/>
    <path d="M224 256 Q242 246 260 256" stroke="#3A3A40" stroke-width="2" fill="none"/>
    <rect x="50" y="318" width="200" height="42" rx="15" fill="url(#{i}cuero)"/>
    <path d="M64 356 Q150 372 256 408 M236 356 Q150 372 44 408" stroke="url(#{i}cromo)" stroke-width="7" fill="none" stroke-linecap="round"/>
    <path d="M60 356 H240" stroke="url(#{i}cromo)" stroke-width="5" stroke-linecap="round"/>"""


def piernas(i):
    return f"""
    <path d="M94 298 H206 L224 352 H76 Z" fill="url(#{i}pant)"/>
    <path d="M76 346 H132 L130 404 H80 Z" fill="url(#{i}pant)"/>
    <path d="M168 346 H224 L220 404 H170 Z" fill="url(#{i}pant)"/>
    <path d="M150 304 V350 M104 352 Q106 372 100 398 M196 352 Q194 372 200 398" stroke="#26262B" stroke-width="1.6" fill="none"/>
    <rect x="78" y="394" width="56" height="14" rx="5" fill="#A8743F"/>
    <rect x="166" y="394" width="56" height="14" rx="5" fill="#9C6A38"/>"""


def torso(i):
    return f"""
    <path d="M150 144 C118 144 96 150 84 164 C76 200 82 250 96 300 H204 C218 250 224 200 216 164 C204 150 182 144 150 144 Z" fill="url(#{i}jersey)"/>
    <path d="M104 200 Q110 250 108 292 M196 200 Q190 250 192 292" stroke="#25252A" stroke-width="1.4" fill="none"/>
    <rect x="98" y="292" width="104" height="9" rx="2" fill="#070708"/>
    <rect x="143" y="292" width="14" height="9" rx="1.5" fill="none" stroke="#C4C7CD" stroke-width="1.6"/>
    <rect x="139" y="120" width="22" height="32" rx="8" fill="{PIEL_SOMBRA}"/>
    <ellipse cx="150" cy="148" rx="23" ry="8" fill="#141417" stroke="#26262B" stroke-width="2"/>"""


def brazo_izq():
    """El brazo que descansa en el reposabrazos (a la izquierda de la pantalla), con el reloj."""
    return f"""
    <path d="M92 164 C70 178 60 228 64 268 L92 274 C92 240 96 206 106 190 Z" fill="#141417"/>
    <path d="M64 260 C68 286 90 300 122 302 L124 284 C100 283 88 274 90 262 Z" fill="#141417"/>
    <rect x="112" y="284" width="8" height="16" rx="2" fill="#C4C7CD"/>
    <ellipse cx="131" cy="293" rx="12" ry="8" fill="url(#vpiel)"/>"""


def _mano_abierta(x, y):
    return (f'<ellipse cx="{x}" cy="{y}" rx="10" ry="12" fill="{PIEL}"/>'
            + "".join(f'<rect x="{x - 9 + n * 4.6:.1f}" y="{y - 22}" width="4" height="13" rx="2" fill="{PIEL}"/>' for n in range(4))
            + f'<rect x="{x + 7}" y="{y - 6}" width="11" height="4.5" rx="2" fill="{PIEL}" transform="rotate(-30 {x + 7} {y - 6})"/>')


def brazo_der(prop):
    if prop == "senalar":
        return (f'<path d="M206 164 C226 150 244 128 254 104 L272 112 C262 140 240 172 220 188 Z" fill="#141417"/>'
                f'<path d="M254 104 C262 86 270 70 278 58 L292 66 C286 80 278 96 272 112 Z" fill="#141417"/>'
                f'<circle cx="286" cy="56" r="9" fill="{PIEL}"/><rect x="286" y="30" width="5" height="22" rx="2.5" fill="{PIEL}" transform="rotate(25 288 52)"/>')
    if prop == "celebrar":
        return (f'<path d="M206 164 C224 140 232 110 232 84 L250 84 C252 116 240 150 220 186 Z" fill="#141417"/>'
                f'<rect x="228" y="56" width="26" height="28" rx="9" fill="{PIEL}"/>')
    if prop == "movil":
        return (f'<path d="M208 166 C232 186 240 236 232 262 L214 258 C220 232 214 200 200 186 Z" fill="#141417"/>'
                f'<path d="M232 256 C222 268 200 270 184 262 L190 246 C204 250 214 248 220 240 Z" fill="#141417"/>'
                f'<g transform="rotate(-14 178 236)"><rect x="164" y="206" width="30" height="54" rx="6" fill="#0B0B0C"/>'
                f'<rect x="167" y="210" width="24" height="46" rx="4" fill="#30009C"/></g>'
                f'<ellipse cx="184" cy="252" rx="10" ry="8" fill="{PIEL}"/>')
    if prop == "portatil":
        return (f'<path d="M208 166 C232 186 238 236 228 274 L210 270 C216 238 212 204 200 188 Z" fill="#141417"/>'
                f'<path d="M95 232 L205 232 L212 298 L88 298 Z" fill="#D9DBE0"/><path d="M80 298 H220 L226 310 H74 Z" fill="#C4C7CD"/>'
                f'<circle cx="150" cy="264" r="6" fill="#B9BCC4"/><ellipse cx="214" cy="292" rx="11" ry="7" fill="{PIEL}"/>')
    # por defecto: explica con la mano abierta
    return (f'<path d="M208 166 C232 186 244 232 236 262 L218 262 C222 232 214 204 200 188 Z" fill="#141417"/>'
            f'<path d="M236 256 C236 236 228 218 220 206 L204 216 C212 228 218 244 218 262 Z" fill="#141417"/>'
            + _mano_abierta(212, 204))


def cuerpo(i, prop=None, ojos="normal", parpadeo=False):
    # el gradiente de piel del brazo izquierdo usa el id fijo «vpiel» (el motor siempre usa i="v")
    return f"""
<g>
  {sillon(i)}
  {piernas(i)}
  {torso(i)}
  {brazo_izq().replace("url(#vpiel)", f"url(#{i}piel)")}
  <g class="pxcab" style="transform-box:fill-box;transform-origin:50% 100%">{cara_pixelada()}</g>
  <g class="pxbrazo" style="transform-box:fill-box;transform-origin:15% 8%">{brazo_der(prop)}</g>
</g>"""
