#!/usr/bin/env python3
"""Carruseles de valor (1080x1350, 4:5) para Instagram y TikTok (modo foto), con el estilo de Pertx.
  python3 video/carruseles.py          → video/salida/carruseles/<id>/01.jpg … (JPG: TikTok no acepta PNG)
Los textos están en guiones/carruseles/<id>.json:
  {"id","fecha","titulo","acento","pose","slides":[{"n","t","p","codigo"}],"cta","pose_final","descripcion","hashtags"}
"""
import html as H
import json
import pathlib
import subprocess

RAIZ = pathlib.Path(__file__).resolve().parents[1]
OK = RAIZ / "personaje/higgsfield/ok"
LOGOS = RAIZ / "personaje/logos"
APOYO = RAIZ / "personaje/apoyo/ok"
COLOR_LOGO = {"openai": "#000000", "claude": "#D97757", "googlegemini": "#8E75B2", "canva": "#00C4CC",
              "instagram": "#E4405F", "tiktok": "#000000"}
GUIONES = RAIZ / "guiones/carruseles"
SALIDA = RAIZ / "video/salida/carruseles"

VIOLETA, CLARO, NEGRO, LILA = "#30009C", "#F7F6FA", "#111014", "#EBE5FF"
FUENTES = "<link href='https://fonts.googleapis.com/css2?family=Inter:wght@500;700;800&family=Instrument+Serif:ital@1&display=swap' rel='stylesheet'>"
BASE = "margin:0;width:1080px;height:1350px;font-family:Inter,Arial,sans-serif;position:relative;overflow:hidden"


def e(s):
    return H.escape(s).replace("\n", "<br>")


def marca(color, n, total):
    return (f"<div style='position:absolute;top:56px;left:72px;font-weight:800;font-size:30px;color:{color}'>@pertx.lab</div>"
            f"<div style='position:absolute;top:56px;right:72px;font-weight:700;font-size:30px;color:{color};opacity:.6'>{n}/{total}</div>")


def portada(c, total):
    return f"""<html><head>{FUENTES}</head><body style="{BASE};background:{VIOLETA}">
{marca('#fff', 1, total)}
<div style="position:absolute;left:50%;transform:translateX(-50%);bottom:-120px;width:820px;height:820px;border-radius:50%;background:#4A1FC0"></div>
<img src="file://{OK / (c['pose'] + '.webp')}" style="position:absolute;left:50%;transform:translateX(-50%);bottom:0;height:720px">
<div style="position:absolute;left:0;right:0;top:170px;text-align:center;padding:0 70px">
  <h1 style="font-size:104px;line-height:1;letter-spacing:-4px;margin:0;color:#fff;font-weight:800">{e(c['titulo'])}
  <i style="font-family:'Instrument Serif',Georgia,serif;font-weight:400;color:#C9B8FF">{e(c['acento'])}</i></h1>
  <div style="margin-top:34px;display:inline-block;background:#fff;color:{VIOLETA};border-radius:999px;padding:14px 34px;font-weight:800;font-size:32px">desliza →</div>
</div></body></html>"""


def imagen(nombre):
    """Logo de una herramienta (personaje/logos) o foto de apoyo (personaje/apoyo/ok/a-<nombre>.webp)."""
    if not nombre:
        return ""
    caja = "width:230px;height:230px;border-radius:44px;background:#fff;box-shadow:0 10px 40px rgba(48,0,156,.14);display:flex;align-items:center;justify-content:center"
    svg = LOGOS / f"{nombre}.svg"
    png = LOGOS / f"{nombre}.png"
    if svg.exists():
        dentro = svg.read_text().replace("<svg ", f"<svg width='130' height='130' fill='{COLOR_LOGO.get(nombre, NEGRO)}' ", 1)
    elif png.exists():
        dentro = f"<img src='file://{png}' style='width:140px;height:140px;border-radius:30px'>"
    else:
        f = APOYO / (f"{nombre}.webp" if nombre.startswith("ej-") else f"a-{nombre}.webp")
        return f"<img src='file://{f}' style='height:250px;max-width:420px;object-fit:contain;border-radius:20px'>"
    return f"<div style='{caja}'>{dentro}</div>"


def slide(s, k, total):
    codigo = ""
    if s.get("codigo"):
        codigo = (f"<div style='margin-top:44px;background:#fff;border:4px solid {VIOLETA};border-radius:28px;padding:40px 44px;"
                  f"font-size:{36 if s.get('lista') else 48}px;line-height:1.35;color:{NEGRO};font-weight:500'>{e(s['codigo'])}</div>")
    n = (f"<div style='width:130px;height:130px;border-radius:50%;background:{VIOLETA};color:#fff;font-weight:800;font-size:66px;"
         f"display:flex;align-items:center;justify-content:center'>{e(s['n'])}</div>") if s.get("n") else "<div></div>"
    n = f"<div style='display:flex;align-items:center;justify-content:space-between;margin-bottom:{24 if s.get('lista') else 40}px;min-height:{100 if s.get('lista') else 130}px'>{n}{'' if s.get('lista') else imagen(s.get('img'))}</div>"
    fu = f"<div style='margin-top:30px;font-size:28px;color:#7a7786;font-weight:600'>Fuente: {e(s['fuente'])}</div>" if s.get("fuente") else ""
    denso = bool(s.get("lista"))
    p = (f"<p style='font-size:{40 if denso else 54}px;line-height:1.3;color:#3b3946;margin:{24 if denso else 34}px 0 0;font-weight:500'>{e(s['p'])}</p>" if s.get("p") else "")
    if denso:
        p += "<div style='margin-top:30px;display:flex;flex-direction:column;gap:18px'>" + "".join(
            f"<div style='display:flex;gap:20px;font-size:38px;line-height:1.28;color:{NEGRO};font-weight:500'>"
            f"<span style='flex:none;width:46px;height:46px;border-radius:12px;background:{LILA};color:{VIOLETA};font-weight:800;font-size:28px;"
            f"display:flex;align-items:center;justify-content:center;margin-top:2px'>{k}</span><span>{x}</span></div>"
            for k, x in enumerate((neg(y) for y in s["lista"]), 1)) + "</div>"
    return f"""<html><head>{FUENTES}</head><body style="{BASE};background:{CLARO}">
{marca(VIOLETA, k, total)}
<div style="position:absolute;left:72px;right:72px;top:50%;transform:translateY(-46%)">
  {n}
  <h2 style="font-size:{72 if s.get('lista') else 92}px;line-height:1.02;letter-spacing:-2.5px;margin:0;color:{NEGRO};font-weight:800">{e(s['t'])}</h2>
  {p}{codigo}{fu}
</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:16px;background:{VIOLETA}"></div>
<div style="position:absolute;bottom:56px;right:72px;font-weight:800;font-size:30px;color:{VIOLETA}">{'desliza →' if k < total - 1 else ''}</div></body></html>"""


def final(c, total):
    return f"""<html><head>{FUENTES}</head><body style="{BASE};background:{VIOLETA}">
{marca('#fff', total, total)}
<div style="position:absolute;left:50%;transform:translateX(-50%);bottom:-160px;width:760px;height:760px;border-radius:50%;background:#4A1FC0"></div>
<img src="file://{OK / (c['pose_final'] + '.webp')}" style="position:absolute;left:50%;transform:translateX(-50%);bottom:0;height:640px">
<div style="position:absolute;left:0;right:0;top:190px;text-align:center;padding:0 80px">
  <h2 style="font-size:88px;line-height:1.02;letter-spacing:-3px;margin:0;color:#fff;font-weight:800">{e(c['cta'])}</h2>
  <div style="margin-top:40px;font-size:40px;color:#C9B8FF;font-weight:700">{e(c.get('final_sub', 'Guárdalo y compártelo con quien lo necesite.'))}</div>
</div></body></html>"""


# ---- Estilo "contraste": pares de objetos nuevo / gastado, fondo blanco, texto gris con una palabra en negrita ----
CONTRASTE = RAIZ / "personaje/apoyo/contraste"
GRIS = "#2b2b2b"


def neg(s):
    """'hablar de **tu marca**' → la parte entre ** en negrita."""
    partes = H.escape(s).split("**")
    return "".join(f"<b style='font-weight:800'>{t}</b>" if i % 2 else t for i, t in enumerate(partes)).replace("\n", "<br>")


def firma():
    return (f"<div style='position:absolute;left:0;right:0;bottom:120px;text-align:center;color:{GRIS};line-height:.9'>"
            f"<div style='font-weight:800;font-size:22px;letter-spacing:1px'>@PERTX</div>"
            f"<div style='font-weight:800;font-style:italic;font-size:50px;letter-spacing:-1.5px'>lab.</div></div>")


def par(s):
    col = lambda l: (f"<div style='width:470px;text-align:center'>"
                     f"<div style='font-size:60px;line-height:1.08;letter-spacing:-2px;color:{GRIS};font-weight:400;height:140px;"
                     f"display:flex;align-items:flex-end;justify-content:center'><div>{neg(l['txt'])}</div></div>"
                     f"<img src='file://{CONTRASTE / l['img']}' style='margin-top:30px;width:470px;height:470px;object-fit:contain'></div>")
    return f"""<html><head>{FUENTES}</head><body style="{BASE};background:#f6f6f4;font-family:Inter,Helvetica,Arial,sans-serif">
<div style="position:absolute;left:50px;right:50px;top:300px;display:flex;justify-content:space-between">{col(s['izq'])}{col(s['der'])}</div>
{firma()}</body></html>"""


def cierre(c):
    return f"""<html><head>{FUENTES}</head><body style="{BASE};background:#f6f6f4;font-family:Inter,Helvetica,Arial,sans-serif">
<div style="position:absolute;left:90px;right:90px;top:50%;transform:translateY(-60%);text-align:center;font-size:62px;line-height:1.15;letter-spacing:-2px;color:{GRIS}">{neg(c['cierre'])}
<div style="margin-top:60px;font-size:40px;letter-spacing:-1px;color:#6b6b6b">{neg(c['cta'])}</div></div>
{firma()}</body></html>"""


def paginas_de(c):
    if c.get("estilo") == "contraste":
        return [par(s) for s in c["slides"]] + [cierre(c)]
    total = len(c["slides"]) + 2
    return [portada(c, total)] + [slide(s, k, total) for k, s in enumerate(c["slides"], 2)] + [final(c, total)]


def main():
    js = ["const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});"]
    tmp = []
    import sys
    solo = sys.argv[1:]
    for f in sorted(GUIONES.glob("*.json")):
        if solo and f.stem not in solo:
            continue
        c = json.loads(f.read_text(encoding="utf-8"))
        out = SALIDA / c["id"]
        out.mkdir(parents=True, exist_ok=True)
        paginas = paginas_de(c)
        for k, h in enumerate(paginas, 1):
            hp = out / f"_{k:02d}.html"
            hp.write_text(h, encoding="utf-8")
            tmp.append(hp)
            js.append(f"await p.goto('file://{hp}');await p.waitForTimeout(400);await p.screenshot({{path:'{out / f'{k:02d}.jpg'}',type:'jpeg',quality:92}});")
    js.append("await b.close()})()")
    subprocess.run(["node", "-e", "".join(js)], check=True)
    for hp in tmp:
        hp.unlink()
    print("✓ carruseles en", SALIDA.relative_to(RAIZ))


if __name__ == "__main__":
    main()
