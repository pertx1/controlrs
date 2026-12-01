#!/usr/bin/env python3
"""Imágenes de apoyo (manos, objetos, carteles) → fondo transparente para los vídeos.

  python3 personaje/apoyo/recortar.py        # apoyo/img/*.jpg → apoyo/ok/*.webp
Usa el mismo recorte que las fotos de Pertx (personaje/higgsfield/pixelar.py).
"""
import pathlib
import sys

import cv2

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "higgsfield"))
from pixelar import recortar_fondo  # noqa: E402

(AQUI / "ok").mkdir(exist_ok=True)
for f in sorted((AQUI / "img").glob("*.jpg")):
    img = cv2.imread(str(f))
    cv2.imwrite(str(AQUI / "ok" / (f.stem + ".webp")), recortar_fondo(img), [cv2.IMWRITE_WEBP_QUALITY, 90])
    print("✓", f.stem)
