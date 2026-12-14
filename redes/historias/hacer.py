"""Portadas de destacadas e historias de los 4 destacados (1080x1920)."""
import base64, pathlib
from PIL import Image
import subprocess, json
R = pathlib.Path(__file__).resolve().parents[2]; OUT = pathlib.Path(__file__).parent
PF = base64.b64encode((R/"video/fuentes/playfair-900i.woff2").read_bytes()).decode()
MOR, VIO = "#310D77", "#2E0A9E"
def frame(clip, n):
    p = OUT/f"_{clip}.png"; Image.open(R/f"video/clips/{clip}/{n}.webp").save(p)
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()
CSS = f"""@font-face{{font-family:PF;src:url(data:font/woff2;base64,{PF}) format('woff2');font-style:italic;font-weight:900}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:360px;height:640px;overflow:hidden;font-family:Inter,Arial,sans-serif}}
i{{font-family:PF;font-style:italic;font-weight:900;letter-spacing:-.02em}}.abs{{position:absolute}}"""
def portada(txt, size):
    return f"""<body style="background:{MOR}"><div class="abs" style="left:0;right:0;top:0;bottom:0;display:flex;align-items:center;justify-content:center">
<div style="width:250px;height:250px;border-radius:50%;border:5px solid rgba(255,255,255,.22);display:flex;align-items:center;justify-content:center">
<i style="color:#fff;font-size:{size}px;line-height:1">{txt}</i></div></div></body>"""
def historia(cuerpo, clip, n, h=300, et="EMPIEZA AQUÍ"):
    return f"""<body style="background:#f7f6f9"><div class="abs" style="left:24px;top:56px;font-weight:800;font-size:13px;letter-spacing:.12em;color:{VIO}">{et}</div>
{cuerpo}<img class="abs" src="{frame(clip,n)}" style="left:50%;transform:translateX(-50%);bottom:30px;height:{h}px">
<div class="abs" style="left:0;right:0;bottom:12px;text-align:center;font-weight:800;font-size:12px;color:#6b6878">@pertx.lab</div></body>"""
T = lambda s, top, sz=40: f'<div class="abs" style="left:24px;right:24px;top:{top}px;font-weight:900;font-size:{sz}px;line-height:1.02;letter-spacing:-.05em;color:#1c1c1e">{s}</div>'
v = lambda s: f'<i style="color:{VIO}">{s}</i>'
items = lambda L, top: "".join(f'<div class="abs" style="left:24px;right:24px;top:{top+i*50}px;height:42px;border-radius:12px;background:#fff;box-shadow:0 6px 20px rgba(40,20,90,.08);display:flex;align-items:center;gap:10px;padding:0 12px;font-weight:800;font-size:15px;color:#1c1c1e"><span style="width:24px;height:24px;border-radius:50%;background:{VIO};color:#fff;text-align:center;line-height:24px;font-size:13px">{i+1}</span>{t}</div>' for i,t in enumerate(L))
Q = lambda q, top: f'<div class="abs" style="left:24px;right:24px;top:{top}px;border-radius:18px;background:#fff;box-shadow:0 6px 20px rgba(40,20,90,.10);overflow:hidden"><div style="background:{VIO};color:#fff;font-weight:800;font-size:12px;padding:7px 14px">Pregunta</div><div style="padding:11px 14px;font-weight:800;font-size:17px;color:#1c1c1e">{q}</div></div>'
PAG = {
 "portada-1-empieza-aqui": portada("15", 120),
 "portada-2-reto": portada("€", 140),
 "portada-3-gratis": portada("0 €", 96),
 "portada-4-preguntas": portada("?", 150),
 "historia-1": historia(T(f"Tengo {v('15 años')}<br>y una marca<br>de ropa.", 96) + T("Aquí lo cuento todo,<br>con números reales.", 250, 19), "k-02-explica", "040", 290),
 "historia-2": historia(T(f"Mi reto:<br>{v('5.000 €')}<br>de beneficio<br>al mes.", 96, 42) + T("Lo cuento día a día<br>en «Reto».", 300, 19), "k-06-recostado", "060", 250),
 "historia-3": historia(T(f"Qué vas a<br>ver {v('aquí')}", 96) + items(["Números reales de mi negocio", "Cómo uso la IA cada día", "Errores que no debes cometer"], 200) + T(f"{v('Sígueme')} 👆", 370, 30), "k-13-celebra", "050", 200),
 "gratis-1": historia(T(f"Mi prompt para<br>hacer una web<br>con IA. {v('Gratis.')}", 96) + T("El que uso yo. Lo copias,<br>lo pegas en Claude o ChatGPT<br>y cambias lo de los corchetes.", 268, 17), "k-08-portatil", "060", 270, "GRATIS"),
 "gratis-2": historia(T(f"Lo tienes<br>en el {v('link')}<br>de mi perfil.", 96) + T("Sin pagar nada.<br>Toca aquí 👇", 268, 17), "k-03-senala-arriba", "060", 250, "GRATIS"),
 "reto-1": historia(T(f"{v('5.000 €')}<br>facturados con<br>mi marca de ropa.", 96, 34) + T("Y 2.700 € limpios en 3 meses.<br>Tengo 15 años.", 240, 19), "k-16-de-pie", "050", 280, "RETO"),
 "reto-2": historia(T(f"Voy a sacar<br>una {v('guía')} con<br>todo lo que sé.", 96) + items(["Elige qué vender en una tarde", "Tu web en 2 horas con IA", "Facturar no es ganar", "Mis errores y lo que costaron"], 250), "k-04-senala-lado", "060", 190, "RETO"),
 "reto-3": historia(T(f"{v('19 €')}.<br>Escríbeme<br>«GUÍA».", 96, 46) + T("Te aviso el primero<br>el día que salga.", 280, 19), "k-24-secreto", "060", 260, "RETO"),
 "preguntas-1": historia(Q("¿Con cuánto dinero empezaste?", 96) + T(f"Con {v('30 €')}.", 190, 52) + T("Hacía cada camiseta<br>cuando ya estaba vendida.", 258, 19), "k-21-monedas", "060", 280, "PREGUNTAS"),
 "preguntas-2": historia(Q("¿Cuánto has ganado?", 96) + T(f"{v('5.000 €')}<br>facturados.", 190, 44) + T("Y 2.700 € limpios en 3 meses.<br>Facturar no es ganar.", 290, 19), "k-12-hombros", "060", 250, "PREGUNTAS"),
 "preguntas-3": historia(Q("¿Qué IA usas?", 96) + T(f"{v('Claude')}.<br>Todos los días.", 190, 44) + T("Te enseño cómo<br>en mis vídeos.", 290, 19), "k-07-movil", "060", 250, "PREGUNTAS"),
 "preguntas-4": historia(T(f"Pregúntame<br>{v('lo que quieras')}.", 96, 44) + T("Respondo en historias 👇", 210, 19), "k-23-saluda", "060", 270, "PREGUNTAS"),
}
lista = []
def emo(html):  # emojis de Apple (imágenes) en vez de los del sistema
    for ch in {c for c in html if ord(c) >= 0x1F300}:
        f = OUT/"emoji"/f"{ord(ch):x}.png"
        html = html.replace(ch, f'<img src="data:image/png;base64,{base64.b64encode(f.read_bytes()).decode()}" style="height:1.15em;vertical-align:-.2em">')
    return html
for k, body in PAG.items():
    h = OUT/f"_{k}.html"; h.write_text(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head>{emo(body)}</html>"); lista.append([str(h), str(OUT/f"{k}.png")])
JS = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:360,height:640},deviceScaleFactor:3});
for(const [h,o] of JSON.parse(process.argv[1])){await p.goto('file://'+h);await p.waitForTimeout(300);await p.screenshot({path:o});console.log(o)}await b.close()})()"""
subprocess.run(["node", "-e", JS, json.dumps(lista)], check=True, cwd=R/"video")
for f in list(OUT.glob("_*.png")) + list(OUT.glob("_*.html")): f.unlink()
