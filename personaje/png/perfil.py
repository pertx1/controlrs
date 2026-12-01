#!/usr/bin/env python3
"""Foto de perfil 1080x1080: Pertx (cara pixelada, sin fondo) sobre círculo violeta. python3 personaje/png/perfil.py"""
import json, pathlib
import cv2, numpy as np
R = pathlib.Path(__file__).resolve().parents[2]
ok = R / "personaje/higgsfield/ok"
a = cv2.imread(str(ok / "02-explica.webp"), cv2.IMREAD_UNCHANGED); H, W = a.shape[:2]
x, y, w, h = json.load(open(ok / "cabezas.json"))["02-explica"]; x, y, w, h = x * W, y * H, w * W, h * H
lado = int(w * 3.4); cx = x + w / 2; y0 = int(y - h * 0.45); x0 = int(cx - lado / 2)
a = cv2.copyMakeBorder(a, lado, lado, lado, lado, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
rec = cv2.resize(a[y0 + lado:y0 + 2 * lado, x0 + lado:x0 + 2 * lado], (1080, 1080), interpolation=cv2.INTER_CUBIC)
fondo = np.zeros((1080, 1080, 3), np.uint8); fondo[:] = (0xF5, 0xEE, 0xF2)
cv2.circle(fondo, (540, 640), 400, (0x9C, 0x00, 0x30), -1, cv2.LINE_AA)
al = rec[:, :, 3:] / 255.
cv2.imwrite(str(R / "personaje/png/perfil.png"), (rec[:, :, :3] * al + fondo * (1 - al)).astype(np.uint8))
print("✓ personaje/png/perfil.png")
