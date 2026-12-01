#!/usr/bin/env python3
"""Pixela la cabeza de Pertx en todas las imágenes, igual en todas (estilo «censura de la tele»).

1. Busca la cara con OpenCV (de frente y de perfil), solo en la parte de arriba de la persona.
2. Si no la encuentra (cara ya pixelada por el modelo, de lado...), localiza la cabeza por el pelo:
   la mancha oscura más alta del cuerpo.
3. Tapa TODA la cabeza (pelo + cara) con un mosaico de 10 bloques de ancho (antes 6).
4. Quita el fondo con IA (rembg, modelo isnet) sobre la foto original, antes de pixelar.

  pip install "opencv-python-headless<5"
  python3 personaje/higgsfield/pixelar.py                 # img/*.jpg → ok/*.jpg (con fondo) y ok/*.webp (fondo transparente, para los vídeos) + ok/cabezas.json
  python3 personaje/higgsfield/pixelar.py --no 18-espaldas.jpg   # no pixelar esa (de espaldas)
  python3 personaje/higgsfield/pixelar.py --caja 03-senala-arriba.jpg 300,170,80,95   # cabeza a mano (x,y,w,h)
También guarda ok/revision.png con todas las cabezas para comprobarlas de un vistazo.
"""
import pathlib
import sys

import cv2
import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
ENTRADA, SALIDA = AQUI / "img", AQUI / "ok"
CASCADAS = [cv2.CascadeClassifier(cv2.data.haarcascades + n) for n in
            ("haarcascade_frontalface_default.xml", "haarcascade_frontalface_alt2.xml", "haarcascade_profileface.xml")]
# Cabezas puestas a mano (x, y, ancho, alto en píxeles de la imagen de 576x1024) cuando la detección falla
MANUAL = {"26-pie-senala-arriba.jpg": (252, 160, 110, 125), "02-explica.jpg": (238, 215, 115, 160)}


def caja_persona(gris):
    _, m = cv2.threshold(gris, 200, 255, cv2.THRESH_BINARY_INV)
    pts = cv2.findNonZero(m)
    return cv2.boundingRect(pts) if pts is not None else (0, 0, gris.shape[1], gris.shape[0])


def cara_opencv(gris):
    px, py, pw, ph = caja_persona(gris)
    mejores = []
    for c in CASCADAS:
        for g, espejo in ((gris, False), (cv2.flip(gris, 1), True)):
            for (x, y, w, h) in c.detectMultiScale(g, scaleFactor=1.08, minNeighbors=5, minSize=(18, 18)):
                x = g.shape[1] - x - w if espejo else x
                if y + h / 2 < py + 0.33 * ph and w < 0.45 * pw:
                    mejores.append((x, y, w, h))
    if not mejores:
        return None
    # la detección más alta y grande de la zona de la cabeza
    x, y, w, h = max(mejores, key=lambda b: b[2] * b[3] - 3 * b[1])
    return (int(x - 0.25 * w), int(y - 0.6 * h), int(1.5 * w), int(1.85 * h))


def cabeza_por_pelo(img):
    """La cabeza = el bloque de pelo oscuro más alto con anchura de cabeza, y la cara justo debajo."""
    gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    px, py, pw, ph = caja_persona(gris)
    oscuro = (gris < 90).astype(np.uint8)
    for y in range(py, py + int(0.4 * ph)):
        fila = np.where(oscuro[y, px:px + pw])[0]
        if len(fila) < 12:
            continue
        # tramo continuo más ancho de esa fila
        cortes = np.split(fila, np.where(np.diff(fila) > 4)[0] + 1)
        tramo = max(cortes, key=len)
        if len(tramo) >= 0.06 * pw:
            # bajamos unas filas para medir el ancho real de la cabeza
            y2 = min(y + int(0.03 * ph), img.shape[0] - 1)
            fila2 = np.where(oscuro[y2, px:px + pw])[0]
            c2 = np.split(fila2, np.where(np.diff(fila2) > 4)[0] + 1) if len(fila2) else [tramo]
            t2 = min(c2, key=lambda t: abs(t.mean() - tramo.mean())) if len(c2) else tramo
            x0, x1 = px + min(tramo.min(), t2.min()), px + max(tramo.max(), t2.max())
            w = max(x1 - x0, int(0.11 * pw))
            cx = (x0 + x1) // 2
            return (int(cx - 0.6 * w), y - 4, int(1.2 * w), int(1.45 * w))
    return None


BLOQUES = 10   # bloques de ancho en toda la cabeza (antes 6): se ve el gesto pero no quién es


def pixelar(img, x, y, w, h, alfa=None):
    """Mosaico sobre la cabeza. Con `alfa` (máscara de la persona) los bloques del borde solo usan píxeles de Pertx:
    así no se mezcla el fondo blanco y no sale halo."""
    H, W = img.shape[:2]
    h = min(h, int(1.45 * w))     # solo la cabeza, sin bajar al pecho
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    zona = img[y0:y1, x0:x1].astype(np.float32)
    bw = BLOQUES
    bh = max(1, round(bw * (y1 - y0) / max(1, x1 - x0)))
    if alfa is not None:
        a = alfa[y0:y1, x0:x1].astype(np.float32)[:, :, None] / 255
        suma = cv2.resize(zona * a, (bw, bh), interpolation=cv2.INTER_AREA)
        peso = cv2.resize(a, (bw, bh), interpolation=cv2.INTER_AREA)[:, :, None] if a.ndim == 3 else None
        peso = cv2.resize(a[:, :, 0], (bw, bh), interpolation=cv2.INTER_AREA)[:, :, None]
        media = cv2.resize(zona, (bw, bh), interpolation=cv2.INTER_AREA)
        peque = np.where(peso > 0.02, suma / np.maximum(peso, 1e-6), media)
    else:
        peque = cv2.resize(zona, (bw, bh), interpolation=cv2.INTER_AREA)
    img[y0:y1, x0:x1] = np.clip(cv2.resize(peque, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST), 0, 255).astype(np.uint8)
    return (x0, y0, x1 - x0, y1 - y0)


def mascara(img):
    """Máscara de la persona (0–255) con rembg; None si no está instalado."""
    global _SESION
    try:
        from rembg import remove, new_session
    except ImportError:
        return None
    if _SESION is None:
        _SESION = new_session("isnet-general-use")
    return remove(img, session=_SESION, only_mask=True)


_SESION = None


def recortar_fondo(img, original=None, alfa=None):
    """Fondo → transparente. Con rembg (IA, modelo isnet) si está instalado; si no, lo claro conectado con los bordes.
    `original` es la foto sin pixelar: la máscara sale mejor de ahí."""
    global _SESION
    fuente = img if original is None else original
    if alfa is not None:
        return np.dstack([img, cv2.GaussianBlur(alfa, (3, 3), 0)])
    try:
        from rembg import remove, new_session
        if _SESION is None:
            _SESION = new_session("isnet-general-use")
        alfa = remove(fuente, session=_SESION, only_mask=True)
        alfa = cv2.GaussianBlur(alfa, (3, 3), 0)
        return np.dstack([img, alfa])
    except ImportError:
        pass
    hsv = cv2.cvtColor(fuente, cv2.COLOR_BGR2HSV)
    claro = ((hsv[:, :, 2] > 200) & (hsv[:, :, 1] < 40)).astype(np.uint8)
    n, etiquetas = cv2.connectedComponents(claro)
    bordes = set(np.unique(np.concatenate([etiquetas[0], etiquetas[-1], etiquetas[:, 0], etiquetas[:, -1]]))) - {0}
    fondo = np.isin(etiquetas, list(bordes)).astype(np.uint8)
    fondo = cv2.morphologyEx(fondo, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    alfa = (1 - fondo).astype(np.float32)
    alfa = cv2.GaussianBlur(cv2.erode(alfa, np.ones((2, 2), np.uint8)), (5, 5), 0)
    return np.dstack([img, (alfa * 255).astype(np.uint8)])


def main():
    SALIDA.mkdir(exist_ok=True)
    manual, saltar = dict(MANUAL), set()
    args = sys.argv[1:]
    while args:
        a = args.pop(0)
        if a == "--caja":
            manual[args.pop(0)] = tuple(int(v) for v in args.pop(0).split(","))
        elif a == "--no":
            saltar.add(args.pop(0))
    miniaturas, cabezas = [], {}
    for f in sorted(ENTRADA.glob("*.jpg")):
        img = cv2.imread(str(f))
        original = img.copy()
        alfa = mascara(original)
        if f.name in saltar:
            caja, como = None, "sin tocar (a mano)"
        elif f.name in manual:
            caja, como = manual[f.name], "a mano"
        else:
            caja = cara_opencv(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
            pelo = cabeza_por_pelo(img)
            como = "OpenCV"
            if caja is None:
                caja, como = pelo, "por el pelo"
            elif pelo is not None:
                # si OpenCV «ve» la cara lejos del pelo, se ha equivocado: manda el pelo
                cx1, cy1 = caja[0] + caja[2] / 2, caja[1] + caja[3] / 2
                cx2, cy2 = pelo[0] + pelo[2] / 2, pelo[1] + pelo[3] / 2
                if abs(cx1 - cx2) > pelo[2] * 0.8 or abs(cy1 - cy2) > pelo[3] * 0.9:
                    caja, como = pelo, "por el pelo (OpenCV descartado)"
        if caja:
            # con bloques más finos hay que tapar con margen: un poco más ancho y más hacia la barbilla
            x, y, w, h = caja
            caja = (int(x - 0.10 * w), int(y - 0.04 * h), int(w * 1.20), int(h * 1.22))
            caja = pixelar(img, *caja, alfa=alfa)
            cabezas[f.stem] = [round(v / img.shape[0], 4) if i % 2 else round(v / img.shape[1], 4) for i, v in enumerate(caja)]
            x, y, w, h = caja
            m = 40
            recorte = img[max(0, y - m):y + h + m, max(0, x - m):x + w + m]
            miniaturas.append(cv2.resize(recorte, (120, 150)))
        cv2.imwrite(str(SALIDA / (f.stem + ".jpg")), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
        cv2.imwrite(str(SALIDA / (f.stem + ".webp")), recortar_fondo(img, original, alfa), [cv2.IMWRITE_WEBP_QUALITY, 90])
        print(f"{f.name}: cabeza pixelada ({como})" if caja else f"{f.name}: ⚠️ sin pixelar ({como})")
    import json
    (SALIDA / "cabezas.json").write_text(json.dumps(cabezas, indent=1), encoding="utf-8")
    if miniaturas:
        filas = [np.hstack(miniaturas[i:i + 10] + [np.full((150, 120, 3), 255, np.uint8)] * (10 - len(miniaturas[i:i + 10])))
                 for i in range(0, len(miniaturas), 10)]
        cv2.imwrite(str(SALIDA / "revision.png"), np.vstack(filas))


if __name__ == "__main__":
    main()
