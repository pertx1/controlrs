#!/usr/bin/env python3
"""Portadas de los vídeos (1080x1920) para TikTok e Instagram, con el estilo de Pertx.
El texto va en el centro (zona que se ve en la cuadrícula de Instagram, 4:5).
Principales (19:00) en violeta; píldoras (14:00) en claro → la cuadrícula queda en damero.
  python3 video/portadas.py 1   → video/salida/semana-01/portadas/dia-XX.png
"""
import json
import pathlib
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[1]
OK = RAIZ / "personaje/higgsfield/ok"

# título (la última palabra va en cursiva violeta) y pose de Pertx de cada vídeo
PORTADAS = {
    "01": ("día 1 · varios negocios y solo uno da", "dinero", "11-tres-dedos"),
    "01b": ("la camiseta de", "35 €", "30-pie-camiseta"),
    "02": ("día 2 · mi web ha vendido", "0 €", "39-suelo-portatil"),
    "02b": ("si no lo apuntas, no", "existe", "19-libreta"),
    "03": ("día 3 · bajo mis webs de 150 a", "49 €", "26-pie-senala-arriba"),
    "03b": ("agotado en", "2 días", "31-pie-caja"),
    "04": ("día 4 · 5 pedidos mientras", "entrenaba", "07-movil"),
    "06d": ("día 6 · 154 € en un día", "flojo", "31-pie-caja"),
    "23b": ('el 83 % de los jóvenes', 'usa IA', '08-portatil'),
    "24b": ('vídeos con IA', 'gratis', '07-movil'),
    "25b": ('tu vídeo se juega en', '2 segundos', '26-pie-senala-arriba'),
    "26b": ('chatgpt ha', 'cambiado', '08-portatil'),
    "27b": ('lo que hacen las cuentas que', 'crecen', '29-pie-movil'),
    "28b": ("los jóvenes, por debajo en", "finanzas", "21-monedas"),
    "29b": ('edita tus vídeos', 'gratis', '29-pie-movil'),
    "07d": ("día 7 · preparando la", "navidad", "09-camiseta"),
    "05d": ("día 5 · voy a pagar", "anuncios", "26-pie-senala-arriba"),
    "08b": ("cobro 49 € por una web y tardo", "2 horas", "07-movil"),
    "09b": ("1.000 € por una web es", "tirar el dinero", "26-pie-senala-arriba"),
    "10b": ("tu primer beneficio", "no es para ti", "11-tres-dedos"),
    "11b": ("mi app sin abrir y", "15 esperando", "07-movil"),
    "12b": ("las mejores apps no inventan", "nada", "08-portatil"),
    "14b": ('187 € en un día sin', 'anuncios', '36-pie-monedas'),
    "15b": ('vendí mi app antes de', 'terminarla', '08-portatil'),
    "16b": ('soy menor y tengo una', 'marca de ropa', '30-pie-camiseta'),
    "17b": ('los reels de prueba', 'funcionan', '07-movil'),
    "18b": ('lo difícil de un marketplace no es', 'la app', '39-suelo-portatil'),
    "19b": ('cuánto me falta para', '5.000 €/mes', '11-tres-dedos'),
    "20b": ('clase, entreno y 2 h de', 'negocios', '19-libreta'),
    "21b": ('3 cosas que aprendí vendiendo', 'ropa', '31-pie-caja'),
    "22b": ('si empezara hoy con', '30 €', '26-pie-senala-arriba'),
    "13b": ("2 horas al día a mis", "negocios", "28-pie-brazos-cruzados"),
    "04b": ("nadie te da", "permiso", "28-pie-brazos-cruzados"),
    "05": ("el prompt que", "funciona", "08-portatil"),
    "05b": ("facturar no es", "ganar", "36-pie-monedas"),
    "06": ("el error de", "500 €", "22-facepalm"),
    "06b": ("empecé con", "30 €", "21-monedas"),
    "07": ("semana 1:", "números", "07-movil"),
    "07b": ("semana 1", "hecha", "37-pie-saluda"),
}


def html(titulo, acento, foto, pildora, dia):
    fondo, color, acento_col, pill_bg, pill_col = (
        ("#F7F6FA", "#111014", "#30009C", "#30009C", "#fff") if pildora else
        ("#30009C", "#FFFFFF", "#C9B8FF", "#FFFFFF", "#30009C"))
    circulo = "#EBE5FF" if pildora else "#4A1FC0"
    return f"""<html><body style="margin:0;width:1080px;height:1920px;background:{fondo};font-family:Inter,Arial,sans-serif;position:relative;overflow:hidden">
<div style="position:absolute;left:50%;transform:translateX(-50%);bottom:180px;width:880px;height:880px;border-radius:50%;background:{circulo}"></div>
<img src="file://{OK / (foto + '.webp')}" style="position:absolute;left:50%;transform:translateX(-50%);bottom:0;height:1080px">
<div style="position:absolute;left:0;right:0;top:330px;text-align:center;padding:0 80px">
  <span style="background:{pill_bg};color:{pill_col};border-radius:999px;padding:12px 30px;font-weight:800;font-size:34px">{'píldora' if pildora else 'día ' + dia.lstrip('0')}</span>
  <h1 style="font-size:118px;line-height:1;letter-spacing:-4px;margin:46px 0 0;color:{color};font-weight:800">{titulo}
  <i style="font-family:'Instrument Serif',Georgia,serif;font-weight:400;color:{acento_col}">{acento.replace(" ", "&nbsp;")}</i></h1>
</div></body></html>"""


def main(semana):
    carpeta = RAIZ / f"video/salida/semana-{semana:02d}/portadas"
    carpeta.mkdir(parents=True, exist_ok=True)
    tmp = carpeta / "_tmp.html"
    js = ["const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});"]
    for dia, (t, a, foto) in PORTADAS.items():
        fj = RAIZ / f"guiones/semana-{semana:02d}/dia-{dia}.json"
        if not fj.exists():
            continue
        g = json.loads(fj.read_text(encoding="utf-8"))
        f = carpeta / f"_{dia}.html"
        f.write_text(html(t, a, foto, g.get("tipo") == "pildora", dia.rstrip("bd")), encoding="utf-8")
        js.append(f"await p.goto('file://{f}');await p.waitForTimeout(150);await p.screenshot({{path:'{carpeta / f'dia-{dia}.png'}'}});")
    js.append("await b.close()})()")
    subprocess.run(["node", "-e", "".join(js)], check=True)
    for f in carpeta.glob("_*.html"):
        f.unlink()
    tmp.unlink(missing_ok=True)
    print("✓", len(PORTADAS), "portadas en", carpeta.relative_to(RAIZ))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
