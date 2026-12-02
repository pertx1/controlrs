#!/usr/bin/env python3
"""Crea el panel de descarga de una semana: video/salida/semana-XX/panel.html

  npm run panel -- 1

El panel enseña cada día con su vídeo, su historia, la descripción para copiar, la encuesta para la historia
y una casilla de "publicado". Se publica como página privada (Artifact) con los vídeos y las historias dentro.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
PEND = re.compile(r"\[[^\]]+\]")

# Encuesta sugerida para la historia de cada día (si el guion no trae "encuesta")
ENCUESTAS = {
    1: ("¿Llegará Pertx a su primer euro con apps?", ["Sí", "Ni de broma"]),
    2: ("¿Has creado alguna web con IA?", ["Sí", "Todavía no"]),
    3: ("¿Tú eres novato o Pertx?", ["Novato", "Pertx"]),
    4: ("¿Lo consigue en 30 días?", ["Sí", "No"]),
    5: ("¿Tus prompts son de novato?", ["Un poco", "Para nada"]),
    6: ("¿Cuál de los 3 errores te ha pasado?", ["El margen", "Los envíos", "Dejar de publicar"]),
    7: ("¿Qué número quieres ver la semana que viene?", ["Seguidores", "Ventas", "Horas"]),
}


def textos(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from textos(v)
    elif isinstance(o, list):
        for v in o:
            yield from textos(v)


def datos_semana(sem: int):
    salida = RAIZ / "video" / "salida" / f"semana-{sem:02d}"
    cfg = json.loads((RAIZ / "sistema" / "config.json").read_text(encoding="utf-8")) if (RAIZ / "sistema" / "config.json").exists() else {}
    inicio = dt.date.fromisoformat(cfg["fecha_inicio"]) if cfg.get("fecha_inicio") else None
    dias, ficheros = [], {}
    hora_a = cfg.get("hora_publicar", "19:00")
    rutas = sorted((RAIZ / "guiones" / f"semana-{sem:02d}").glob("dia-*.json"),
                   key=lambda r: (int(re.sub(r"\D", "", r.stem)), 0 if r.stem.endswith("b") else 1))
    for ruta in rutas:
        g = json.loads(ruta.read_text(encoding="utf-8"))
        ide = ruta.stem.split("-")[1]           # "01" (vídeo A) o "01b" (píldora)
        n = int(re.sub(r"\D", "", ide))
        pildora = g.get("tipo") == "pildora"
        pend = sorted({m for t in textos(g["escenas"]) for m in PEND.findall(t)})
        mp4 = salida / f"dia-{ide}.mp4"
        png = salida / f"historia-dia-{n:02d}.png"
        listo = mp4.exists() and not pend
        if listo:
            ficheros[f"videos/dia-{ide}.mp4"] = str(mp4)
        portada = salida / "portadas" / f"dia-{ide}.png"
        if portada.exists():
            ficheros[f"portadas/dia-{ide}.png"] = str(portada)
        historia = png.exists() and not pildora
        if historia:
            ficheros[f"historias/historia-dia-{n:02d}.png"] = str(png)
        pregunta, opciones = ("", []) if pildora else (g.get("encuesta") or ENCUESTAS.get(n, ("", [])))
        dia_real = (inicio + dt.timedelta(days=n - 1)) if inicio else None
        fecha = dia_real.strftime("%d/%m") if dia_real else ""
        dias.append({
            "n": n, "id": ide, "hora": g.get("hora", cfg.get("hora_pildora", "14:00")) if pildora else hora_a,
            "tipo": "Píldora" if pildora else "Vídeo principal",
            "dia": DIAS[dia_real.weekday()] if dia_real else g.get("dia_semana", DIAS[(n - 1) % 7]), "fecha": fecha, "serie": g["serie"], "titulo": g["titulo"],
            "texto": g["descripcion"] + "\n\n" + " ".join(g["hashtags"]),
            "video": f"videos/dia-{ide}.mp4" if listo else None,
            "historia": f"historias/historia-dia-{n:02d}.png" if historia else None,
            "portada": f"portadas/dia-{ide}.png" if portada.exists() else None,
            "pregunta": pregunta, "opciones": opciones,
            "falta": (g.get("necesita_de_ti") or ([f"Datos: {', '.join(pend)}"] if pend else [])) if not listo else [],
        })
    plan = (cfg.get("plan") or {}).get(str(sem))
    if not plan:
        return dias, ficheros
    # Orden de publicación fijado en sistema/config.json → "plan": [fecha, hora, id del guion o null, etiqueta]
    por_id = {d["id"]: d for d in dias}
    usados, salida_plan = set(), []
    for i, (fecha, hora, ide, etiqueta) in enumerate(plan):
        f = dt.date.fromisoformat(fecha)
        diario = hora == hora_a
        base = dict(por_id[ide]) if ide in por_id else {
            "n": 0, "id": f"hueco-{i}", "serie": "DIARIO", "titulo": etiqueta, "texto": "", "video": None,
            "historia": None, "portada": None, "pregunta": "", "opciones": [],
            "falta": ["Mándame tus 3 líneas la noche antes (qué has hecho, qué ha salido mal o te ha sorprendido, un número). Lo monto yo."]}
        if ide:
            usados.add(ide)
        base.update(dia=DIAS[f.weekday()], fecha=f.strftime("%d/%m"), hora=hora,
                    tipo="Diario" if diario else "Vender",
                    etiqueta=etiqueta or ("Diario" if diario else "Vender"))
        if ide and etiqueta:
            base["titulo"] = f"{etiqueta} · {base['titulo']}"
        salida_plan.append(base)
    ficheros = {k: v for k, v in ficheros.items() if any(u in k for u in (f"dia-{x}." for x in usados)) or "historia-dia-" in k and any(f"historia-dia-{int(re.sub(chr(92)+'D','',x)):02d}" in k for x in usados if not x.endswith("b"))}
    return salida_plan, ficheros


PLANTILLA = """<title>Panel de Pertx</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700;800;900&family=Instrument+Serif:ital@1&display=swap">
<style>
/* Estilo de los vídeos de Pertx: fondo claro, violeta #30009C, tarjetas blancas. Modo oscuro con el mismo violeta. */
:root{
  --bg:#F7F6FA; --panel:#FFFFFF; --panel-2:#F1EEFB; --line:#E4E1EE; --ink:#111014; --ink-2:#5E5A6B; --ink-3:#8D899A;
  --vio:#30009C; --vio-2:#4A1FC0; --lila:#EBE5FF; --sobre-vio:#FFFFFF; --ok:#1F9D55; --aviso:#B86A00;
  --sombra:0 6px 24px rgba(48,0,156,.08),0 1px 3px rgba(17,16,20,.06);
  --texto:"Inter",system-ui,-apple-system,"Segoe UI",sans-serif; --serif:"Instrument Serif",Georgia,serif;
  color-scheme:light;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#0F0D17; --panel:#17142A; --panel-2:#1E1A36; --line:#2C2748; --ink:#F3F1FA; --ink-2:#B9B3D0; --ink-3:#8C86A6;
  --vio:#B9A4FF; --vio-2:#CBBBFF; --lila:#2A2350; --sobre-vio:#140F2E; --ok:#6BD39A; --aviso:#F0B45A; --sombra:none; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#0F0D17; --panel:#17142A; --panel-2:#1E1A36; --line:#2C2748; --ink:#F3F1FA; --ink-2:#B9B3D0; --ink-3:#8C86A6;
  --vio:#B9A4FF; --vio-2:#CBBBFF; --lila:#2A2350; --sobre-vio:#140F2E; --ok:#6BD39A; --aviso:#F0B45A; --sombra:none; color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--texto);line-height:1.5;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
.marco{max-width:920px;margin:0 auto;padding-block:28px 56px;display:grid;gap:22px}
header{display:grid;gap:10px}
.kicker{justify-self:start;background:var(--vio);color:var(--sobre-vio);border-radius:999px;padding:5px 12px;font-weight:800;font-size:12.5px}
h1{font-weight:800;font-size:clamp(30px,7vw,46px);line-height:1.02;letter-spacing:-.03em;margin:0;text-wrap:balance}
h1 i,h2 i{font-family:var(--serif);font-weight:400;color:var(--vio)}
.sub{color:var(--ink-2);margin:0;max-width:62ch}
.pasos{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 0;padding:0;list-style:none}
.pasos li{background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:6px 12px;font-size:13px;color:var(--ink-2)}
.pasos b{color:var(--vio)}
.rutina{background:var(--lila);border-radius:16px;padding:14px 16px;font-size:14px;color:var(--ink)}
.rutina b{color:var(--vio)} .rutina ul{margin:6px 0 0;padding-left:18px} .rutina a{color:var(--vio)}
.dia{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:16px;display:grid;grid-template-columns:200px 1fr;gap:18px;box-shadow:var(--sombra)}
.dia.principal{border:2px solid var(--vio)}
.dia.hecho{opacity:.55}
.medios{display:grid;grid-template-columns:1fr;gap:10px}
video,.historia,.vacio{width:100%;aspect-ratio:9/16;border-radius:12px;background:#000;display:block;object-fit:cover}
.historia{background:var(--panel-2)}
.vacio{display:grid;place-items:center;text-align:center;padding:14px;color:var(--ink-3);font-size:13px;border:1px dashed var(--line);background:var(--panel-2)}
.info{display:grid;gap:12px;align-content:start;min-width:0}
.cab{display:flex;flex-wrap:wrap;align-items:baseline;gap:8px 12px}
.num{font-weight:800;font-size:13.5px;color:var(--vio);letter-spacing:.02em}
.serie{font-size:11.5px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-2);border:1px solid var(--line);border-radius:999px;padding:3px 9px}
h2{font-weight:800;font-size:22px;line-height:1.15;letter-spacing:-.02em;margin:0;text-wrap:balance}
.estado{font-size:12.5px;font-weight:800;border-radius:999px;padding:4px 10px;justify-self:start}
.estado.ok{background:color-mix(in srgb,var(--ok) 14%,transparent);color:var(--ok)} .estado.falta{background:color-mix(in srgb,var(--aviso) 15%,transparent);color:var(--aviso)}
.texto{white-space:pre-wrap;background:var(--panel-2);border:1px solid var(--line);border-radius:12px;padding:12px;font-size:13.5px;color:var(--ink);margin:0;overflow-wrap:anywhere}
.encuesta{font-size:13.5px;color:var(--ink-2)} .encuesta b{color:var(--ink)}
.encuesta span{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:2px 9px;margin:4px 6px 0 0;color:var(--vio)}
.botones{display:flex;flex-wrap:wrap;gap:8px}
.btn{font:700 14px var(--texto);border-radius:999px;padding:10px 16px;border:1px solid var(--vio);background:var(--vio);color:var(--sobre-vio);text-decoration:none;cursor:pointer}
.btn.sec{background:transparent;color:var(--vio)}
.btn:focus-visible,.publicado input:focus-visible{outline:2px solid var(--vio-2);outline-offset:2px}
.publicado{display:flex;gap:8px;align-items:center;font-size:13.5px;color:var(--ink-2)} .publicado input{accent-color:var(--vio)}
.falta{margin:0;padding-left:18px;color:var(--aviso);font-size:13.5px}
.pie{color:var(--ink-3);font-size:12.5px}
@media (max-width:620px){.dia{grid-template-columns:1fr}.medios{grid-template-columns:1fr 1fr}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style>
<div class="marco">
  <header>
    <span class="kicker">@pertx.lab · semana __SEM__</span>
    <h1>qué subir <i>y cuándo</i></h1>
    <p class="sub"><b>Diario a las 19:00</b> todos los días (TikTok, Reels y YouTube Shorts) y, casi todos los días, uno de <b>vender a las 14:00</b> (en Instagram, como <b>reel de prueba</b>). Si un día no puedes, sube solo el diario. El domingo, el diario es el resumen de la semana.</p>
    <ul class="pasos">
      <li><b>1</b> Descarga el vídeo</li><li><b>2</b> Súbelo a TikTok y a Reels</li><li><b>3</b> Pega la descripción</li>
      <li><b>4</b> Pon la portada (TikTok: «Seleccionar portada» → galería · Instagram: «Editar portada» → añadir desde el carrete)</li><li><b>5</b> Sube la historia con la encuesta o el enlace</li>
    </ul>
    <div class="rutina"><b>Rutina de cada día (20 min):</b>
      <ul><li><b>Antes de publicar:</b> 5 comentarios de verdad en vídeos de tu nicho.</li>
      <li><b>Primera hora:</b> contesta todos los comentarios y fija el mejor. A quien comente WEB o PROMPT, mándale <a href="https://pertx-lab.vercel.app/regalo" target="_blank" rel="noopener">pertx-lab.vercel.app/regalo</a> por privado.</li>
      <li><b>Instagram:</b> comparte el Reel en historias y sube la historia del día.</li>
      <li><b>Domingo:</b> apunta la retención a los 3 s y el % visto entero de cada vídeo.</li></ul></div>
  </header>
  <main id="dias" class="marco" style="padding:0"></main>
  <p class="pie">Los botones de descarga abren el archivo en otra pestaña: ahí lo guardas (en el móvil, mantén pulsado o usa ⋮ → Descargar). Las casillas de "publicado" solo se guardan en este navegador.</p>
</div>
<script>
const DIAS = __DATOS__;
const abs = (p) => new URL(p, location.href).href;
const clave = (n) => "pertx-publicado-__SEM__-" + n;
const leer = (k) => { try { return localStorage.getItem(k) === "1"; } catch { return false; } };
const guardar = (k, v) => { try { localStorage.setItem(k, v ? "1" : "0"); } catch {} };
const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));

function tarjeta(d) {
  const listo = !!d.video;
  const hecho = leer(clave(d.id));
  const el = document.createElement("article");
  el.className = "dia" + (d.tipo === "Diario" || d.tipo === "Vídeo principal" ? " principal" : "") + (hecho ? " hecho" : "");
  el.innerHTML = `
    <div class="medios">
      ${listo ? `<video controls preload="metadata" playsinline src="${esc(d.video)}"></video>` : `<div class="vacio">Vídeo pendiente</div>`}
      ${d.historia ? `<img class="historia" alt="Historia del día ${d.n}: ${esc(d.titulo)}" src="${esc(d.historia)}">` : ""}
    </div>
    <div class="info">
      <div class="cab"><span class="num">${esc(d.dia)}${d.fecha ? " · " + d.fecha : ""} · <b>${esc(d.hora)}</b></span><span class="serie">${esc(d.tipo)}</span></div>
      <h2>${esc(d.titulo)}</h2>
      <span class="estado ${listo ? "ok" : "falta"}">${listo ? "Listo para publicar" : "Falta algo"}</span>
      ${d.falta.length ? `<ul class="falta">${d.falta.map((f) => `<li>${esc(f)}</li>`).join("")}</ul>` : ""}
      ${d.texto ? `<pre class="texto" id="texto-${d.id}">${esc(d.texto)}</pre>` : ""}
      ${d.pregunta ? `<div class="encuesta"><b>Encuesta para la historia:</b> ${esc(d.pregunta)}<br>${d.opciones.map((o) => `<span>${esc(o)}</span>`).join("")}</div>` : ""}
      <div class="botones">
        ${listo ? `<a class="btn" href="${abs(d.video)}" target="_blank" rel="noopener">Descargar vídeo</a>` : ""}
        ${d.portada ? `<a class="btn sec" href="${abs(d.portada)}" target="_blank" rel="noopener">Descargar portada</a>` : ""}
        ${d.historia ? `<a class="btn sec" href="${abs(d.historia)}" target="_blank" rel="noopener">Descargar historia</a>` : ""}
        ${d.texto ? `<button class="btn sec" type="button" data-copiar="${d.id}">Copiar descripción</button>` : ""}
      </div>
      <label class="publicado"><input type="checkbox" id="pub-${d.id}" ${hecho ? "checked" : ""}> Publicado</label>
    </div>`;
  el.querySelector("[data-copiar]")?.addEventListener("click", async (ev) => {
    const b = ev.currentTarget, pre = el.querySelector(".texto");
    try { await navigator.clipboard.writeText(d.texto); b.textContent = "Copiado"; }
    catch { const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = "Seleccionado: cópialo"; }
    setTimeout(() => (b.textContent = "Copiar descripción"), 2200);
  });
  el.querySelector("input").addEventListener("change", (ev) => { guardar(clave(d.id), ev.target.checked); el.classList.toggle("hecho", ev.target.checked); });
  return el;
}
const cont = document.getElementById("dias");
DIAS.forEach((d) => cont.appendChild(tarjeta(d)));
</script>
"""


def main(sem: int):
    dias, ficheros = datos_semana(sem)
    destino = RAIZ / "video" / "salida" / f"semana-{sem:02d}" / "panel.html"
    pagina = PLANTILLA.replace("__SEM__", str(sem)).replace("__DATOS__", json.dumps(dias, ensure_ascii=False))
    destino.write_text(pagina, encoding="utf-8")
    (destino.parent / "panel-ficheros.json").write_text(json.dumps(ficheros, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Hecho: {destino.relative_to(RAIZ)} · {sum(1 for d in dias if d['video'])} vídeos listos de {len(dias)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(int(sys.argv[1]))
