#!/usr/bin/env python3
"""Genera el pack de 9 €: PDF (desde PACK.md, con el estilo de Pertx) + 2 hojas de cálculo.
  python3 producto/pack-prompts/generar.py   → producto/pack-prompts/salida/
"""
import pathlib
import subprocess

import markdown
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

AQUI = pathlib.Path(__file__).resolve().parent
SAL = AQUI / "salida"
SAL.mkdir(exist_ok=True)
VIOLETA, LILA = "30009C", "EBE5FF"
TIT = Font(bold=True, size=14, color=VIOLETA)
CAB = Font(bold=True, color="FFFFFF")
FCAB = PatternFill("solid", fgColor=VIOLETA)
FLILA = PatternFill("solid", fgColor=LILA)


def calculadora():
    wb = Workbook(); ws = wb.active; ws.title = "Calculadora"
    ws["A1"] = "Calculadora de márgenes · Pack Pertx"; ws["A1"].font = TIT
    ws["A2"] = "Cambia solo las celdas lilas. Lo demás se calcula solo."
    filas = [("Coste de la prenda o producto (€)", 6), ("Estampado, vinilo o extras (€)", 3), ("Envío que pagas tú (€)", 4.5),
             ("Bolsa, etiqueta, pegatina (€)", 0.8), ("Comisión de la tienda y del pago (%)", 3), ("Precio de venta (€)", 25),
             ("Margen que quieres (%)", 55)]
    for i, (t, v) in enumerate(filas, start=4):
        ws.cell(i, 1, t); c = ws.cell(i, 2, v); c.fill = FLILA
    calc = [("Coste total por unidad (€)", "=B4+B5+B6+B7"), ("Comisión por venta (€)", "=B9*B8/100"),
            ("Te queda por unidad (€)", "=B9-B12-B13"), ("Margen real (%)", "=IF(B9=0,0,B14/B9*100)"),
            ("Precio para el margen que quieres (€)", "=IF((1-B10/100-B8/100)<=0,\"imposible\",ROUNDUP(B12/(1-B10/100-B8/100),0))")]
    for i, (t, f) in enumerate(calc, start=12):
        ws.cell(i, 1, t).font = Font(bold=True); c = ws.cell(i, 2, f); c.font = Font(bold=True, color=VIOLETA)
        c.number_format = '0.00' if "(%)" not in t else '0.0'
    ws.column_dimensions["A"].width = 44; ws.column_dimensions["B"].width = 16
    ws["A19"] = "Ejemplo orientativo: cambia cada número por los tuyos."
    wb.save(SAL / "calculadora-margenes.xlsx")


def cuentas():
    wb = Workbook(); ws = wb.active; ws.title = "Cuentas"
    ws["A1"] = "Hoja de cuentas · Pack Pertx"; ws["A1"].font = TIT
    ws["A2"] = "Una fila por cada venta o gasto, el mismo día. Si no lo apuntas, no existe."
    cab = ["Fecha", "Concepto", "Tipo", "Importe (€)", "Nota"]
    for j, t in enumerate(cab, start=1):
        c = ws.cell(4, j, t); c.font = CAB; c.fill = FCAB
    ejemplo = [("01/12", "Venta camiseta", "Venta", 25), ("01/12", "Coste camiseta", "Gasto", 11), ("02/12", "Envío", "Gasto", 3.9)]
    for i, (f, co, ti, im) in enumerate(ejemplo, start=5):
        ws.cell(i, 1, f); ws.cell(i, 2, co); ws.cell(i, 3, ti); ws.cell(i, 4, im)
    dv = DataValidation(type="list", formula1='"Venta,Gasto"', allow_blank=True); ws.add_data_validation(dv); dv.add("C5:C500")
    for i in range(5, 501):
        ws.cell(i, 4).number_format = '0.00'
    ws["G4"], ws["H4"] = "Resumen", ""; ws["G4"].font = CAB; ws["G4"].fill = FCAB; ws["H4"].fill = FCAB
    res = [("Ventas", '=SUMIF(C5:C500,"Venta",D5:D500)'), ("Gastos", '=SUMIF(C5:C500,"Gasto",D5:D500)'), ("Te queda", "=H5-H6"),
           ("Margen (%)", "=IF(H5=0,0,H7/H5*100)")]
    for i, (t, f) in enumerate(res, start=5):
        ws.cell(i, 7, t).font = Font(bold=True); c = ws.cell(i, 8, f); c.font = Font(bold=True, color=VIOLETA); c.number_format = '0.00'
    for col, w in zip("ABCDEFGH", (10, 30, 10, 13, 26, 3, 14, 12)):
        ws.column_dimensions[col].width = w
    ws["A2"].alignment = Alignment(wrap_text=False)
    wb.save(SAL / "hoja-cuentas.xlsx")


CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: Inter, Arial, sans-serif; color: #111014; font-size: 11pt; line-height: 1.5; }
h1 { font-size: 34pt; line-height: 1; letter-spacing: -1px; margin: 0 0 6mm; }
h1 em, h2 em { font-family: 'Instrument Serif', Georgia, serif; font-weight: 400; color: #30009C; }
h2 { font-size: 17pt; margin: 9mm 0 3mm; letter-spacing: -0.4px; page-break-after: avoid; }
h2::before { content: ''; display: inline-block; width: 10px; height: 10px; border-radius: 50%; background: #30009C; margin-right: 8px; vertical-align: middle; }
pre { background: #F1EEFB; border-left: 4px solid #30009C; border-radius: 10px; padding: 10px 12px; white-space: pre-wrap; font-size: 9.5pt;
      font-family: 'JetBrains Mono', Consolas, monospace; page-break-inside: avoid; }
code { font-family: 'JetBrains Mono', Consolas, monospace; }
hr { border: 0; border-top: 1px solid #E4E1EE; margin: 8mm 0; }
strong { color: #30009C; }
.portada { height: 250mm; display: flex; flex-direction: column; justify-content: center; align-items: flex-start; page-break-after: always; }
.pastilla { display: inline-block; background: #30009C; color: #fff; border-radius: 999px; padding: 4px 12px; font-weight: 800; font-size: 10pt; }
.portada h1 { font-size: 54pt; margin-top: 8mm; }
.portada p { font-size: 14pt; color: #5e5a6b; max-width: 140mm; }
li { margin: 2px 0; }
"""


def pdf():
    md = (AQUI / "PACK.md").read_text(encoding="utf-8")
    cuerpo = md.split("---", 1)[1]   # sin la ficha interna de arriba (precio, promesa...)
    html_cuerpo = markdown.markdown(cuerpo, extensions=["fenced_code", "tables"])
    html_cuerpo = html_cuerpo.replace("<li>[ ]", "<li>☐")
    portada = """<div class="portada"><span class="pastilla">pack pertx</span>
      <h1>tu web y tu tienda <em>con IA</em></h1>
      <p>Los 10 prompts que uso para hacer una web en 2 horas, una calculadora de márgenes y una hoja de cuentas. Para copiar, pegar y cambiar lo que va entre corchetes.</p>
      <p style="font-size:10pt;margin-top:20mm">@pertx.lab · Uso personal: no se puede revender ni compartir.</p></div>"""
    html = f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{portada}{html_cuerpo}</body></html>"
    (SAL / "pack.html").write_text(html, encoding="utf-8")
    js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{SAL / "pack.html"}');await p.waitForTimeout(300);await p.pdf({{path:'{SAL / "pack-pertx-web-y-tienda-con-ia.pdf"}',format:'A4',printBackground:true}});await b.close()}})()"""
    subprocess.run(["node", "-e", js], check=True)


if __name__ == "__main__":
    calculadora(); cuentas(); pdf()
    for f in sorted(SAL.iterdir()):
        print("✓", f.relative_to(AQUI.parents[1]))
