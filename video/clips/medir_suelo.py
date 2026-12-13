"""Mide en cada clip dónde toca el suelo (pies y patas de la silla) y cuándo empieza a moverse.
Lo guarda en info.json: "suelo": [x0, x1, ytop, ymax], "contactos": [[x0, x1, y], ...] (fracciones del frame) e "ini" (segundos)."""
import json
from pathlib import Path
from PIL import Image
import numpy as np
base = Path(__file__).parent
for d in sorted(base.glob("k-*")):
    p = d / "info.json"
    if not p.exists():
        continue
    info = json.loads(p.read_text())
    fr = sorted(d.glob("*.webp"))
    a0 = np.asarray(Image.open(fr[0]))[..., 3] > 40
    H, W = a0.shape
    ymax = np.where(a0.any(1))[0].max()
    y0 = int(ymax - 0.07 * H)
    ys, xs = np.where(a0[y0:ymax + 1])
    info["suelo"] = [round(float(xs.min()) / W, 3), round(float(xs.max()) / W, 3), round(float(y0 + ys.min()) / H, 3), round(float(ymax) / H, 3)]
    # puntos de apoyo: columnas cuyo borde inferior es un mínimo local cerca del suelo (pies, patas)
    m = np.asarray(Image.open(fr[0]))[..., 3] > 128
    yb = np.array([np.where(m[:, x])[0].max() if m[:, x].any() else -1 for x in range(W)])
    ym = yb.max(); cand = [x for x in range(W) if yb[x] >= ym - 0.14 * H and yb[x] >= yb[max(0, x - 30):x + 31].max() - 4]
    cl = []
    for x in cand:
        if cl and x - cl[-1][-1] <= 8: cl[-1].append(x)
        else: cl.append([x])
    info["contactos"] = [[round(k[0] / W, 3), round(k[-1] / W, 3), round(float(yb[k].max()) / H, 3)] for k in cl]
    diffs = np.array([((np.asarray(Image.open(f))[..., 3] > 40) ^ a0).mean() for f in fr[::3]])
    ini = int(np.argmax(diffs > max(0.004, diffs.max() * 0.15))) * 3
    info["ini"] = round(max(0, ini / info["fps"] - 0.25), 2)
    p.write_text(json.dumps(info))
    print(d.name, info)
