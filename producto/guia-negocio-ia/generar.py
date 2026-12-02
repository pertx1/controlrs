#!/usr/bin/env python3
"""Guía «Tu primer negocio online con IA» → PDF con el estilo de Pertx.
  python3 producto/guia-negocio-ia/generar.py   → producto/guia-negocio-ia/salida/
"""
import pathlib
import subprocess
import sys

import markdown

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "pack-prompts"))
import generar as pack  # noqa: E402  (reutiliza el CSS del pack)

SAL = AQUI / "salida"
SAL.mkdir(exist_ok=True)
CSS = pack.CSS + """
table{width:100%;border-collapse:collapse;font-size:10pt;margin:3mm 0} td,th{padding:6px 8px;border-bottom:1px solid #E4E1EE;text-align:left;vertical-align:top} th{background:#30009C;color:#fff}
blockquote{margin:3mm 0;padding:8px 12px;background:#EBE5FF;border-radius:10px;color:#30009C}
h2{page-break-before:always}
.indice li{margin:3px 0;font-size:12pt}
"""
PORTADA = """<div class="portada"><span class="pastilla">guía · @pertx.lab</span>
<h1>tu primer negocio online <em>con IA</em></h1>
<p>Qué vender, tu web en 2 horas, tu tienda, precios que dejan dinero, contenido sin anuncios y tus primeros clientes. Con mi marca de ropa como ejemplo real: de 30 € a 5.000 € facturados en 3 meses.</p>
<p style="font-size:10pt;margin-top:20mm">@pertx.lab · Uso personal: no se puede revender ni compartir. No es asesoramiento financiero ni legal.</p></div>"""

md = (AQUI / "GUIA.md").read_text(encoding="utf-8")
cuerpo = md.split("\n", 1)[1]
caps = [l[3:] for l in cuerpo.splitlines() if l.startswith("## ")]
indice = ('<h2>Índice</h2><ol class="indice" start="0">'
          + "".join(f"<li>{c.split(' · ', 1)[1]}</li>" for c in caps) + "</ol>")
html = (f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{PORTADA}{indice}"
        f"{markdown.markdown(cuerpo, extensions=['fenced_code', 'tables'])}</body></html>")
(SAL / "guia.html").write_text(html, encoding="utf-8")
pie = '<div style="font-size:8px;color:#8d899a;width:100%;text-align:center">@pertx.lab · <span class=pageNumber></span></div>'
js = (f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();"
      f"await p.goto('file://{SAL / 'guia.html'}');await p.waitForTimeout(300);"
      f"await p.pdf({{path:'{SAL / 'guia-tu-primer-negocio-online-con-ia.pdf'}',format:'A4',printBackground:true,"
      f"displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:{pie!r}}});await b.close()}})()")
subprocess.run(["node", "-e", js], check=True)
print("✓", (SAL / "guia-tu-primer-negocio-online-con-ia.pdf").relative_to(AQUI.parents[1]))
