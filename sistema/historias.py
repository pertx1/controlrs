#!/usr/bin/env python3
"""Historia (1080x1920) de cada vídeo principal, con el estilo nuevo de Pertx (fondo claro, violeta, foto con la cara pixelada).

  python3 sistema/historias.py 1   → video/salida/semana-01/historia-dia-NN.png

Arriba «nuevo vídeo» + título; abajo queda libre para el sticker (enlace al vídeo o encuesta) que se pone desde la app.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "video"))
from portadas import OK, PORTADAS  # noqa: E402  (mismo título y la misma pose que la portada)


def html(titulo: str, acento: str, foto: str) -> str:
    return f"""<html><body style="margin:0;width:1080px;height:1920px;background:#F7F6FA;font-family:Inter,Arial,sans-serif;position:relative;overflow:hidden">
<div style="position:absolute;left:50%;transform:translateX(-50%);top:620px;width:760px;height:760px;border-radius:50%;background:#EBE5FF"></div>
<img src="file://{OK / (foto + '.webp')}" style="position:absolute;left:50%;transform:translateX(-50%);top:560px;height:900px">
<div style="position:absolute;left:0;right:0;top:170px;text-align:center;padding:0 90px">
  <span style="background:#30009C;color:#fff;border-radius:999px;padding:12px 30px;font-weight:800;font-size:34px">nuevo vídeo</span>
  <h1 style="font-size:104px;line-height:1;letter-spacing:-4px;margin:40px 0 0;color:#111014;font-weight:800">{titulo}
  <i style="font-family:'Instrument Serif',Georgia,serif;font-weight:400;color:#30009C">{acento.replace(" ", "&nbsp;")}</i></h1>
</div>
<div style="position:absolute;left:0;right:0;top:1500px;text-align:center;font-size:36px;font-weight:700;color:#5E5A6B">toca el enlace para verlo ↓</div>
<div style="position:absolute;left:0;right:0;bottom:90px;text-align:center;font-size:30px;font-weight:800;color:#30009C">@pertx.lab</div>
</body></html>"""


def main(sem: int):
    carpeta = RAIZ / "video" / "salida" / f"semana-{sem:02d}"
    carpeta.mkdir(parents=True, exist_ok=True)
    js = ["const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});"]
    hechas = 0
    for ruta in sorted((RAIZ / "guiones" / f"semana-{sem:02d}").glob("dia-*.json")):
        g = json.loads(ruta.read_text(encoding="utf-8"))
        ide = ruta.stem.split("-")[1]
        if g.get("tipo") == "pildora" or ide not in PORTADAS:
            continue                      # las píldoras no llevan historia
        t, a, foto = PORTADAS[ide]
        f = carpeta / f".historia-{ide}.html"
        f.write_text(html(t, a, foto), encoding="utf-8")
        n = int(ide)
        js.append(f"await p.goto('file://{f}');await p.waitForTimeout(150);await p.screenshot({{path:'{carpeta / f'historia-dia-{n:02d}.png'}'}});")
        hechas += 1
    js.append("await b.close()})()")
    subprocess.run(["node", "-e", "".join(js)], check=True)
    for f in carpeta.glob(".historia-*.html"):
        f.unlink()
    print(f"Hecho: {hechas} historias en {carpeta.relative_to(RAIZ)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(int(sys.argv[1]))
