#!/usr/bin/env python3
"""Vídeos largos estilo "Content 101" (ver estrategia/ESTILO-REFERENCIA.md).

Uso:  python3 video/serie.py guiones/serie/s01-escalera.json [--html]
Sale en video/salida/serie/<id>.mp4

El guion trae la voz ya generada (wav) y sus palabras con tiempos (faster-whisper).
Cada escena empieza en su "t" y dura hasta la siguiente. Tipos: persona, grande, violeta, mano,
escalera, objeto, notas, chat, contador, barra, pregunta.
"""
from __future__ import annotations

import base64
import hashlib, json
import pathlib
import re
import subprocess
import sys
import wave

import numpy as np

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "video"))
from motor import _toc, _paso_banda, _ruido  # noqa: E402
from musica_guion import componer  # noqa: E402

SR = 44100
FPS = 30
VIOLETA = "#2E0A9E"
FOTOS = [RAIZ / "personaje/higgsfield/ok", RAIZ / "personaje/apoyo/ok"]


def uri(nombre):
    for d in FOTOS:
        p = d / f"{nombre}.webp"
        if p.exists():
            return "data:image/webp;base64," + base64.b64encode(p.read_bytes()).decode()
    raise SystemExit(f"No encuentro la foto {nombre}")


# ------------------------------------------------------------------ subtítulos
def subtitulos(palabras, corregir=None):
    """Junta las palabras en trozos de 1-3 (corta en puntuación o pausas)."""
    ws = []
    corregir = corregir or {}
    for w in palabras:
        w = dict(w)
        base = re.sub(r"[¿?¡!.,:;…]", "", w["w"])
        if base in corregir:
            w["w"] = w["w"].replace(base, corregir[base])
            if not w["w"].strip():
                continue
        t = w["w"]
        if ws and (re.fullmatch(r"\.\d+[.,]?|%", t)):
            ws[-1]["w"] += t if t != "%" else " %"
            ws[-1]["e"] = w["e"]
            continue
        ws.append(dict(w))
    trozos, cur = [], []
    for k, w in enumerate(ws):
        cur.append(w)
        sig = ws[k + 1] if k + 1 < len(ws) else None
        corta = (re.search(r"[.,?!…:]$", w["w"]) or len(cur) >= 3 or sig is None or sig["s"] - w["e"] > 0.3)
        if corta:
            txt = " ".join(x["w"] for x in cur)
            txt = re.sub(r"[.,:]+$", "", txt)
            trozos.append({"s": cur[0]["s"], "txt": txt})
            cur = []
    for k, tr in enumerate(trozos):
        tr["e"] = trozos[k + 1]["s"] if k + 1 < len(trozos) else tr["s"] + 1.2
    return trozos


# ------------------------------------------------------------------ HTML
PLAYFAIR = base64.b64encode((RAIZ / "video/fuentes/playfair-900i.woff2").read_bytes()).decode()

PAGINA = r"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:PF;src:url(data:font/woff2;base64,%PF%) format('woff2');font-style:italic;font-weight:900}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:360px;height:640px;overflow:hidden;background:#f7f6f9;font-family:Inter,sans-serif;color:#1c1c1e}
#cam{position:absolute;inset:0;transform-origin:50% 45%}
.abs{position:absolute}
.sub{position:absolute;left:20px;right:20px;text-align:center;font-weight:700;font-size:15.5px;letter-spacing:-.2px}
.big{position:absolute;left:10px;right:10px;text-align:center;font-weight:900;letter-spacing:-.06em;line-height:.9}
i.s{font-family:PF;font-style:italic;font-weight:900;letter-spacing:-.02em;color:var(--s,#111)}
.card{position:absolute;background:#fff;border-radius:16px;box-shadow:0 8px 30px rgba(40,20,90,.10),0 1px 3px rgba(0,0,0,.06)}
</style></head><body><svg width="0" height="0" style="position:absolute"><filter id="morado" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncR type="table" tableValues="0.004 0.007 0.010 0.013 0.016 0.020 0.030 0.040 0.050 0.060 0.071 0.087 0.104 0.120 0.136 0.153 0.177 0.202 0.226 0.250 0.275"/><feFuncG type="table" tableValues="0.000 0.001 0.002 0.002 0.003 0.004 0.009 0.015 0.020 0.026 0.031 0.042 0.053 0.064 0.075 0.086 0.107 0.129 0.150 0.171 0.192"/><feFuncB type="table" tableValues="0.012 0.030 0.048 0.066 0.084 0.102 0.125 0.149 0.173 0.196 0.220 0.250 0.281 0.311 0.342 0.373 0.404 0.435 0.467 0.498 0.529"/></feComponentTransfer></filter></svg><div id="cam"></div><div id="ov"></div><script>
const D=%DATA%;
const ease=x=>1-Math.pow(1-Math.max(0,Math.min(1,x)),3);
const back=x=>{x=Math.max(0,Math.min(1,x));const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const pop=(t,t0,d=.28)=>t<t0?0:(D.golpe?1:back((t-t0)/d));  // golpe: todo entra de golpe («tac»)
const fmt=s=>s.replace(/\*([^*]+)\*/g,'<i class="s">$1</i>');
const blob=(x,y,k=1,gorra=true,col='#2f2f33')=>`<svg class="abs" style="left:${x-20*k}px;top:${y-40*k}px" width="${40*k}" height="${44*k}" viewBox="0 0 40 44"><ellipse cx="20" cy="41" rx="13" ry="2.5" fill="rgba(0,0,0,.08)"/><ellipse cx="20" cy="24" rx="15" ry="16" fill="${col}"/>${gorra?'<path d="M7 18 Q8 5 21 5 Q33 5 34 17 Z" fill="#1d1d20"/><rect x="26" y="15" width="13" height="3.4" rx="1.7" fill="#1d1d20"/>':''}</svg>`;
// salto con anticipación, estirado en el aire, aplastado al caer y rebote suave
function salto(xa,ya,xb,yb,l,k=1,alto=58){
  const A=.12,V=.42,C=.14;let x=xa,y=ya,sx=1,sy=1;
  if(l<A){const q=Math.sin(Math.PI*(l/A)*.5);sx=1+.18*q;sy=1-.2*q;}
  else if(l<A+V){const p=(l-A)/V;const pe=p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;x=xa+(xb-xa)*pe;y=ya+(yb-ya)*pe-alto*4*p*(1-p);
    const v=Math.abs(1-2*p);sx=1-.12*v;sy=1+.16*v;}
  else{x=xb;y=yb;const q=l-A-V;if(q<C){const c=Math.sin(Math.PI*q/C);sx=1+.22*c;sy=1-.24*c;}
    else{const r=q-C;const b=Math.exp(-r*9)*Math.sin(r*26);sx=1-.05*b;sy=1+.06*b;}}
  return `<div class="abs" style="left:0;top:0;transform-origin:${x}px ${y}px;transform:scale(${sx},${sy})">${blob(x,y,k)}</div>`;}
const gris=(x,y,k=1,c='#b8b5c4')=>`<div class="abs" style="left:${x-11*k}px;top:${y-23*k}px;width:${22*k}px;height:${23*k}px;border-radius:50%;background:${c}"></div>`;
function grandes(e,t,top,tam){ // muestra la última palabra grande
  if(!e.grandes)return '';let g=null;for(const x of e.grandes) if(t>=x[0]) g=x; if(!g) return '';
  const k=.82+.18*pop(t,g[0],.25);const n=Math.max(...g[1].replace(/\*/g,'').split('|').map(x=>x.length));const sz=g[2]||(g[0]==0&&e.tam)||tam||Math.min(64,Math.max(28,470/Math.max(n,6)));const tp=(g[0]==0&&e.top!=null)?e.top:top;
  return `<div class="big" style="top:${tp}px;font-size:${sz}px;transform:scale(${k});--s:#2E0A9E">${fmt(g[1]).split('|').join('<br>')}</div>`; 
}
function foco(e){ // por defecto: acerca la cámara al dato final de cada pantallazo
  if(e.tipo=='lineas'){const x=e.lineas[e.lineas.length-1];return [x[0],250,250,1.3];}
  if(e.tipo=='hoja'&&e.filas.length){const x=e.filas[e.filas.length-1];return [x[0],180,200,1.1];}
  if(e.tipo=='barra')return [e.desde+1.0,180,190,1.3];
  if(e.tipo=='chat'){const x=e.mensajes[e.mensajes.length-1];return [x[0],180,260,1.25];}
  return null;}
function enMorado(e,t){return e.fondo=='morado'||e.morado!=null&&t>=e.morado&&!(e.blanco!=null&&t>=e.blanco);}
function hayGrande(e,t){return e.grandes&&e.grandes.some(x=>t>=x[0]);}
// ---- motion graphics elegidos (galería video/motion): escena {"tipo":"mg","mg":"<nombre>", ...}; "fondo":"morado" pinta fondo violeta
const AM='#E3A900',MAL='#E5484D',OK='#1E9E5A';
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const mb=(t,a,d=.35)=>t<a?0:back((t-a)/d);
const MG={
tarjetas(e,t,c){let h=mtit(e,t,c,70);(e.cartas||[]).forEach((k,i)=>{const g=io((t-k[2])/.5)*180,dors=g>90,x=i?190:20,col=i?D.violeta:'#1c1c1e';
  h+=`<div class="abs" style="left:${x}px;top:200px;width:150px;height:210px;perspective:600px"><div style="width:100%;height:100%;border-radius:18px;transform:rotateY(${g}deg);background:${dors?col:'#fff'};box-shadow:0 10px 30px rgba(0,0,0,.12);display:flex;align-items:center;justify-content:center;text-align:center;padding:14px;font-weight:900;font-size:${dors?18:21}px;line-height:1.15;color:${dors?'#fff':'#1c1c1e'}"><div style="transform:rotateY(${dors?180:0}deg)">${dors?k[1]:k[0]}</div></div></div>`});return h;},
billetes(e,t,c){let h=mtit(e,t,c,90);const l=t-e.t;
  h+=`<img class="abs" src="${D.img['a-cartera']}" style="left:85px;top:290px;width:190px;transform:scale(${mb(t,e.t,.4)})">`;
  for(let i=0;i<7;i++){const a=.35+i*.24,p=cl((l-a)/1.5);if(p<=0)continue;const x=180+Math.sin(i*2.1)*30+p*(i%2?100:-100)*Math.sin(i+1),y=300-p*250,r=p*(i%2?220:-200);
   h+=`<div class="abs" style="left:${x-28}px;top:${y}px;width:56px;height:30px;border-radius:6px;background:${OK};border:2px solid #fff;color:#fff;font-weight:900;font-size:14px;display:flex;align-items:center;justify-content:center;transform:rotate(${r}deg);opacity:${1-p*p}">€</div>`;}
  if(e.pie&&t>=e.pie[0])h+=`<div class="abs" style="left:0;right:0;top:490px;text-align:center;font-weight:800;font-size:18px;color:${c.sub};opacity:${ease((t-e.pie[0])/.3)}">${fmt(e.pie[1])}</div>`;return h;},
saldo(e,t,c){const v=Math.round(e.de+(e.a-e.de)*io((t-e.desde)/(e.hasta-e.desde)));const bajo=v<(e.de+e.a)/2;
  let h=mtit(e,t,c,90)+`<div class="card" style="left:40px;top:190px;width:280px;height:240px;padding:22px;transform:scale(${mb(t,e.t,.4)})"><div style="font-size:13px;font-weight:700;color:#6b6878">${e.etiqueta||''}</div>
  <div style="font-size:64px;font-weight:900;letter-spacing:-.05em;color:${bajo?MAL:'#1c1c1e'};margin-top:10px">${v} €</div>
  <div style="height:10px;background:#eee;border-radius:6px;margin-top:16px;overflow:hidden"><div style="height:100%;width:${100*v/Math.max(e.de,1)}%;background:${bajo?MAL:D.violeta};border-radius:6px"></div></div>`;
  if(e.pie&&t>=e.pie[0])h+=`<div style="font-size:15px;font-weight:800;margin-top:14px;color:${MAL};opacity:${ease((t-e.pie[0])/.3)}">${e.pie[1]}</div>`;return h+'</div>';},
linea(e,t,c){let h=mtit(e,t,c,70);(e.filas||[]).forEach((f,j)=>{const y=190+j*165,col=f.color=='violeta'?(c.mor?'#fff':D.violeta):(c.mor?'#D9CCFF':'#1c1c1e');
  h+=`<div class="abs" style="left:30px;top:${y-28}px;font-weight:900;color:${col};font-size:14px;letter-spacing:.06em;opacity:${ease((t-f.t)/.3)}">${f.nombre}</div><div class="abs" style="left:60px;top:${y+21}px;height:3px;background:${col};width:${210*ease((t-f.t)/1)}px"></div>`;
  f.pasos.forEach((p,i)=>{const k=mb(t,f.t+i*.35,.35);h+=`<div class="abs" style="left:${30+i*105}px;top:${y}px;width:90px;text-align:center;transform:scale(${k})"><div style="width:46px;height:46px;margin:0 auto;border-radius:50%;background:${p[1]?col:(c.mor?D.violeta:'#fff')};border:3px solid ${col};color:${p[1]?(c.mor?D.violeta:'#fff'):col};font-weight:900;font-size:18px;display:flex;align-items:center;justify-content:center">${i+1}</div><div style="font-size:14px;font-weight:800;margin-top:7px;color:${c.txt}">${p[0]}</div></div>`;});});return h;},
palabras(e,t,c){let h='';const n=e.palabras.length;e.palabras.forEach((w,i)=>{const k=mb(t,w[0],.35);if(k<=0)return;const ult=i==n-1;
  h+=`<div class="abs" style="left:0;right:0;top:${320-n*33+i*66}px;text-align:center;font-weight:900;font-size:${ult?66:50}px;letter-spacing:-.05em;color:${c.txt};--s:${c.acc};transform:scale(${k}) rotate(${(i%2?4:-4)*(1-k)}deg);opacity:${cl(k)}">${fmt(w[1])}</div>`});return h;},
rotulador(e,t,c){const k=io((t-e.marca)/.5);
  return `<div class="abs" style="left:30px;top:${e.top||240}px;width:300px;font-weight:900;font-size:44px;line-height:1.12;letter-spacing:-.04em;color:${c.txt};opacity:${ease((t-e.t)/.3)}">${e.antes||''} <span style="position:relative;display:inline-block"><span style="position:absolute;left:-4px;bottom:4px;height:24px;width:${k*108}%;background:${AM};border-radius:4px;transform:rotate(-1.5deg)"></span><span style="position:relative">${e.clave}</span></span> ${e.despues||''}</div>`;},
notis(e,t,c){let h=mtit(e,t,c,80);(e.items||[]).forEach((n,i)=>{const k=ease((t-n[0])/.4);if(k<=0)return;const pc=n[3]=='%';
  h+=`<div class="abs" style="left:22px;top:${180+i*84-(1-k)*40}px;width:316px;height:72px;border-radius:18px;background:rgba(255,255,255,.97);box-shadow:0 8px 24px rgba(0,0,0,.12);display:flex;align-items:center;gap:12px;padding:0 14px;opacity:${k}"><div style="width:42px;height:42px;border-radius:11px;background:${pc?AM:D.violeta};color:#fff;font-weight:900;font-size:18px;display:flex;align-items:center;justify-content:center">${n[3]||'€'}</div><div><div style="font-weight:800;font-size:15px;color:#1c1c1e">${n[1]}</div><div style="font-size:13px;color:#6b6878">${n[2]}</div></div><div style="margin-left:auto;font-size:11px;color:#8a8796">ahora</div></div>`});
  if(e.pie)h+=`<div class="abs" style="left:0;right:0;top:${190+(e.items||[]).length*84}px;text-align:center;font-size:12px;color:${c.sub}">${e.pie}</div>`;return h;},
barras(e,t,c){let h=mtit(e,t,c,70)+`<div class="abs" style="left:40px;top:470px;width:280px;height:3px;background:${c.txt}"></div>`;const n=e.barras.length,w=Math.min(100,220/n);
  e.barras.forEach((b,i)=>{const k=ease((t-b[3])/.8),x=180-(n*w+(n-1)*30)/2+i*(w+30),col=b[2]=='violeta'?(c.mor?'#fff':D.violeta):(b[2]=='rojo'?MAL:(c.mor?'#D9CCFF':'#1c1c1e'));
   h+=`<div class="abs" style="left:${x}px;top:${470-270*b[1]*k}px;width:${w}px;height:${270*b[1]*k}px;background:${col};border-radius:12px 12px 4px 4px"></div><div class="abs" style="left:${x-15}px;top:484px;width:${w+30}px;text-align:center;font-weight:800;font-size:15px;color:${c.txt};opacity:${t>=b[3]?pop(t,b[3],.25):0}">${b[0]}</div>`});
  const pT=e.pieT!=null?e.pieT:Math.max(...e.barras.map(b=>b[3]));
  if(e.pie&&t>=pT)h+=`<div class="abs" style="left:0;right:0;top:516px;text-align:center;font-size:12px;color:${c.sub};opacity:${pop(t,pT,.3)}">${e.pie}</div>`;return h;},
embudo(e,t,c){let h=mtit(e,t,c,70);const ws=[300,220,140],cols=['#c9bff2','#8f78e6',D.violeta];
  e.niveles.forEach((f,i)=>{const k=ease((t-f[0])/.45);h+=`<div class="abs" style="left:${180-ws[i]/2*k}px;top:${170+i*95}px;width:${ws[i]*k}px;height:82px;background:${c.mor?['#5a3fd0','#8f78e6','#fff'][i]:cols[i]};border-radius:14px;color:${c.mor&&i==2?D.violeta:'#fff'};font-weight:800;font-size:17px;display:flex;align-items:center;justify-content:center;white-space:nowrap;overflow:hidden">${k>.7?f[1]:''}</div>`});return h;},
switch(e,t,c){const on=io((t-e.on)/.3);
  return mtit(e,t,c,110)+`<div class="abs" style="left:100px;top:250px;width:160px;height:84px;border-radius:42px;background:${on>.5?(c.mor?'#fff':D.violeta):'#c7c4d1'}"><div style="position:absolute;top:8px;left:${8+76*on}px;width:68px;height:68px;border-radius:50%;background:${c.mor&&on>.5?D.violeta:'#fff'};box-shadow:0 4px 10px rgba(0,0,0,.2)"></div></div>
  <div class="abs" style="left:20px;right:20px;top:360px;text-align:center;font-weight:800;font-size:19px;color:${on>.5?c.acc:c.sub}">${fmt(on>.5?e.siTxt:e.noTxt)}</div>`;},
chat(e,t,c){let h=`<div class="abs" style="left:0;top:0;width:360px;height:74px;background:#fff;border-bottom:1px solid #eee"></div><div class="abs" style="left:20px;top:28px;font-weight:800;color:#1c1c1e">${e.usuario||'@creador'}</div>`;let y=110;
  e.mensajes.forEach(m=>{const k=mb(t,m[0],.3);const yo=m[1];if(k>0)h+=`<div class="abs" style="${yo?'right':'left'}:16px;top:${y}px;max-width:250px;padding:12px 14px;border-radius:20px;background:${yo?D.violeta:'#fff'};color:${yo?'#fff':'#1c1c1e'};font-size:16px;font-weight:600;line-height:1.25;transform:scale(${k});transform-origin:${yo?'100%':'0'} 100%;box-shadow:0 4px 14px rgba(0,0,0,.07)">${m[2]}</div>`;y+=m[2].length>28?92:66;});
  if(e.escribe&&t>=e.escribe[0]&&t<e.escribe[1]){h+=`<div class="abs" style="left:16px;top:${y}px;padding:14px 16px;border-radius:20px;background:#fff;display:flex;gap:5px">${[0,1,2].map(i=>`<i style="width:8px;height:8px;border-radius:50%;background:#8a8796;opacity:${.4+.6*Math.abs(Math.sin(t*6+i))}"></i>`).join('')}</div>`}return h;},
donut(e,t,c){const p=e.pct/100*io((t-e.desde)/1),R=90,C=2*Math.PI*R;
  let h=mtit(e,t,c,80)+`<svg class="abs" style="left:80px;top:170px" width="200" height="200" viewBox="0 0 200 200"><circle cx="100" cy="100" r="${R}" stroke="${c.mor?'rgba(255,255,255,.2)':'#e4e1ec'}" stroke-width="24" fill="none"/><circle cx="100" cy="100" r="${R}" stroke="${AM}" stroke-width="24" fill="none" stroke-dasharray="${C}" stroke-dashoffset="${C*(1-p)}" transform="rotate(-90 100 100)" stroke-linecap="round"/></svg>
  <div class="abs" style="left:0;right:0;top:238px;text-align:center;font-weight:900;font-size:46px;letter-spacing:-.04em;color:${c.txt}">${Math.round(p*100)} %</div>`;
  if(e.pie&&t>=e.pie[0])h+=`<div class="abs" style="left:0;right:0;top:400px;text-align:center;font-weight:800;font-size:18px;color:${c.acc};--s:${c.acc};opacity:${ease((t-e.pie[0])/.3)}">${fmt(e.pie[1])}</div>`;
  if(e.nota)h+=`<div class="abs" style="left:0;right:0;top:432px;text-align:center;font-size:12px;color:${c.sub}">${e.nota}</div>`;return h;},
zoom(e,t,c){const z=1+.18*mb(t,e.golpe,.25)-.18*ease((t-e.golpe-.3)/.6);const fl=t>=e.golpe?cl(1-(t-e.golpe)/.15):0;
  return `<div class="abs" style="left:0;top:0;width:360px;height:640px;transform:scale(${z})"><div class="big" style="top:${e.top||250}px;font-size:${e.tam||50}px;color:${c.txt};--s:${c.acc};line-height:1.02">${fmt(e.texto)}</div></div>
  ${e.pegatina?`<div class="abs" style="left:215px;top:${(e.top||250)-70}px;padding:8px 14px;background:${AM};color:#1c1c1e;border-radius:10px;font-weight:900;font-size:24px;transform:scale(${mb(t,e.golpe+.1,.35)}) rotate(${12-20*(1-mb(t,e.golpe+.1,.45))}deg);box-shadow:0 4px 0 #1c1c1e">${e.pegatina}</div>`:''}
  <div class="abs" style="left:0;top:0;width:360px;height:640px;background:#fff;opacity:${fl*.7}"></div>`;},
};
function mtit(e,t,c,top){return e.titulo?`<div class="abs" style="left:10px;right:10px;top:${top}px;text-align:center;font-weight:900;font-size:32px;letter-spacing:-.04em;color:${c.txt};--s:${c.acc};opacity:${ease((t-e.t)/.3)};transform:translateY(${14*(1-ease((t-e.t)/.4))}px)">${fmt(e.titulo)}</div>`:'';}
const R={
mg(e,t,l,d){const mor=e.fondo=='morado';const c={mor,txt:mor?'#fff':'#1c1c1e',acc:mor?'#D9CCFF':D.violeta,sub:mor?'rgba(255,255,255,.75)':'#6b6878'};
  return (mor?`<div class="abs" style="inset:0;background:${D.violeta}"></div>`:'')+MG[e.mg](e,t,c);},
persona(e,t,l,d){const z=e.zoom?1+.35*ease(l/d):1;const mor=enMorado(e,t);
  let src=D.img[e.foto];
  if(e.clip){const c=D.clip[e.clip],n=c.f.length;let i=Math.max(0,Math.floor((l+(e.desde??c.ini??0))*c.fps));i=i%(2*n-2);if(i>=n)i=2*n-2-i;src=c.f[i];}
  const st=e.clip?`left:0;top:-14px;width:360px;height:640px;object-fit:contain;object-position:50% 100%;transform-origin:50% 100%;transform:scale(${(e.escala||.74)*z})`:`left:0;top:80px;width:360px;height:640px;object-fit:contain;object-position:50% 100%;transform-origin:50% 38%;transform:scale(${z})`;
  let h='';
  const bgM=enMorado(e,t-.07);
  if(bgM)h+=`<div class="abs" style="inset:0;background:#310D77"></div>`;
  // sombra pegada al suelo: sale de dónde tocan pies y patas en el clip y sigue al zoom
  const C=e.clip&&D.clip[e.clip].contactos;
  if(C&&C.length){const s=(e.escala||.74)*z,X=f=>180+(f*360-180)*s,Y=f=>626-640*(1-f)*s,col=bgM?'8,1,30':'40,30,60';
    const capa=(cx,cy,rx,ry,a)=>`<div class="abs" style="left:${cx-rx}px;top:${cy-ry}px;width:${2*rx}px;height:${2*ry}px;background:radial-gradient(closest-side,rgba(${col},${a}),rgba(${col},${a*.4}) 60%,rgba(${col},0))"></div>`;
    const P=C.map(k=>[X(k[0]),X(k[1]),Y(k[2])]),x0=Math.min(...P.map(p=>p[0])),x1=Math.max(...P.map(p=>p[1])),y0=Math.min(...P.map(p=>p[2])),y1=Math.max(...P.map(p=>p[2]));
    h+=capa((x0+x1)/2,(y0+y1)/2+2*s,(x1-x0)/2+34*s,(y1-y0)/2+14*s,bgM?.45:.2);   // sombra suave bajo silla y pies
    P.forEach(p=>{h+=capa((p[0]+p[1])/2,p[2]-1*s,Math.max(12*s,(p[1]-p[0])*.75),7*s,bgM?.7:.52);});}   // apoyo de cada pie / pata
  if(e.detras&&t>=e.detras[0])h+=`<div class="big" style="top:${e.detras[2]||(e.clip?232:165)}px;font-size:${e.detras[3]||92}px;color:${bgM?'#fff':'#141414'};--s:${bgM?'#fff':D.violeta};transform:${e.detras[4]==='sube'?`translateY(${300*(1-ease(cl((t-e.detras[0])/.5)))}px)`:`scale(${.85+.15*pop(t,e.detras[0],.25)})`}">${fmt(e.detras[1])}</div>`;
  if(e.tras&&t>=e.tras[0]){const k=mb(t,e.tras[0],.45),r=e.tras[5]??10;h+=`<img class="abs" src="${D.img[e.tras[1]]}" style="left:${e.tras[2]}px;top:${e.tras[3]+40*(1-ease((t-e.tras[0])/.45))}px;width:${e.tras[4]}px;border-radius:${e.tras[6]??'22%'};box-shadow:0 14px 30px rgba(0,0,0,.18);opacity:${cl((t-e.tras[0])/.15)};transform:scale(${k}) rotate(${r+14*(1-k)}deg)">`;}
  h+=`<img class="abs" src="${src}" style="${st};${mor?'filter:url(#morado)':''}">`;
  if(mor){const mk=`-webkit-mask:url(${src}) center/100% 100% no-repeat`;
    h+=`<div class="abs" style="${st};${mk};background:linear-gradient(180deg,rgba(6,0,32,0) 55%,rgba(6,0,32,.35) 100%)"></div>`;}
  if(e.sobre&&t>=e.sobre[0])h+=`<img class="abs" src="${D.img[e.sobre[1]]}" style="left:120px;top:${e.sobre[2]||70}px;width:120px;transform:scale(${pop(t,e.sobre[0],.3)}) rotate(${-10*(1-pop(t,e.sobre[0],.4))}deg)">`;
  const L=e.lado?e.lado.filter(x=>t>=x[0]).pop():null;
  if(L)h+=`<div class="abs" style="left:22px;top:${e.ladoTop||218}px;display:flex;align-items:flex-start;gap:8px;color:#fff"><span style="font-family:PF;font-style:italic;font-weight:900;font-size:${L[3]||(String(L[1]).length>1?78:100)}px;line-height:.9">${L[1]}</span><span style="font-family:Inter,sans-serif;font-weight:700;font-size:26px;letter-spacing:-.02em;margin-top:6px">${L[2]}</span></div>`;
  let g=L?'':grandes(e,t,Math.max(90,e.gtop||(e.clip?(e.zoom?90:105):120)));if(bgM)g=g.replace('--s:#2E0A9E','--s:#fff;color:#fff');
  return h+g;},
cierre(e,t,l,d){let h=`<div class="abs" style="inset:0;background:#2E1287"></div>`;const ws=e.palabras.filter(x=>t>=x[0]);
  const peq=ws.filter(x=>!/\*/.test(x[1])),gr=ws.filter(x=>/\*/.test(x[1]));
  h+=`<div class="sub" style="top:${gr.length?255:290}px;color:#fff;font-size:30px;font-weight:800;letter-spacing:-.04em">${peq.map(x=>`<span style="display:inline-block;transform:scale(${.7+.3*pop(t,x[0],.2)})">${x[1]}</span>`).join(' ')}</div>`;
  if(gr.length){const g=gr[gr.length-1];const n=g[1].replace(/\*/g,'').length;h+=`<div class="big" style="top:300px;color:#fff;--s:#fff;font-size:${Math.min(110,640/n)}px;transform:scale(${.8+.2*pop(t,g[0],.25)})">${fmt(g[1])}</div>`;}
  if(e.extra&&t>=e.extra[0])h+=`<div class="sub" style="top:420px;color:#D9CCFF;font-size:22px;font-weight:800;transform:scale(${pop(t,e.extra[0],.25)})">${e.extra[1]}</div>`;
  return h;},
grande(e,t,l,d){const g=e.grandes.filter(x=>t>=x[0]).pop();if(!g)return `<div class="abs" style="inset:0;background:${D.violeta}"></div>`;const n=g[1].replace(/\*/g,'').length;
  return `<div class="abs" style="inset:0;background:${D.violeta}"></div><div class="big" style="top:250px;color:#fff;--s:#D9CCFF;font-size:${n<7?92:Math.min(70,600/n)}px;transform:scale(${.85+.15*pop(t,g[0],.22)}) rotate(${-3*(1-pop(t,g[0],.3))}deg)">${fmt(g[1])}</div>`;},
violeta(e,t,l,d){return `<div class="abs" style="inset:0;background:${D.violeta};--s:#fff"></div>
  ${e.peque?`<div class="sub" style="top:255px;color:#fff;font-size:17px">${e.peque}</div>`:''}
  <div class="big" style="top:285px;color:#fff;--s:#D9CCFF;font-size:${/\*/.test(e.grande)?110:54}px;transform:scale(${t<e.desde?0:.8+.2*pop(t,e.desde,.22)})">${fmt(e.grande)}</div>`;},
mano(e,t,l,d){const y=D.golpe?0:110*(1-ease(l/.35));
  if(e.abajo){const W=340,X=10,T=350+y,k=W/1024;let h=`<img class="abs" src="${D.img[e.foto]}" style="left:${X}px;top:${T}px;width:${W}px">`;
   if(e.pantalla){const sx=X+343*k,sy=T+162*k,sw=340*k,sh=699*k;const vis=e.pantalla.filter(x=>t>=x[0]).pop();
    h+=`<div class="abs" style="left:${sx+2}px;top:${sy+2}px;width:${sw-4}px;height:${sh-4}px;border-radius:16px;overflow:hidden;background:linear-gradient(160deg,#3b2a8f,#120a3a)">
     <div style="position:absolute;left:50%;top:38%;width:46px;height:46px;margin-left:-23px;border-radius:50%;background:rgba(255,255,255,.18)"></div><div style="position:absolute;left:50%;top:52%;width:70px;height:60px;margin-left:-35px;border-radius:30px 30px 0 0;background:rgba(255,255,255,.18)"></div>
     <div style="position:absolute;right:8px;top:10px;font-size:13px">🔇</div>
     ${vis?`<div style="position:absolute;left:6px;right:6px;top:68%;text-align:center;font-weight:900;font-size:17px;line-height:1.05;color:#fff;letter-spacing:-.02em;text-shadow:0 2px 6px rgba(0,0,0,.5);transform:scale(${pop(t,vis[0],.2)})">${vis[1].replace(/\*([^*]+)\*/g,'<span style="color:#FFD43B">$1</span>')}</div>`:''}</div>`;}
   return h+`<div style="--s:${D.violeta}">`+grandes(e,t,e.gtop||120,60)+`</div>`;}
  return `<img class="abs" src="${D.img[e.foto]}" style="left:40px;top:${300+y}px;width:280px">`+`<div style="--s:${D.violeta}">`+grandes(e,t,150,60)+`</div>`;},
escalera(e,t,l,d){return escalera(e,t,l,d,e.paso);},
pregunta(e,t,l,d){return escalera(e,t,l+5,d,5)+`<div class="big" style="top:90px;font-size:44px;--s:${D.violeta};transform:scale(${.85+.15*pop(t,e.t,.25)})">${fmt(e.grande)}</div>`;},
objeto(e,t,l,d){const k=pop(t,e.desde);
  return blob(110,410,1.6)+`<img class="abs" src="${D.img[e.foto]}" style="left:170px;top:270px;width:160px;transform:scale(${k}) rotate(${-8*(1-k)}deg)">`;},
notas(e,t,l,d){let h=`<div class="card" style="left:45px;top:120px;width:270px;height:270px;padding:16px 18px;transform:translateY(${18*(1-ease(Math.min(1,l/.3)))}px) scale(${.94+.06*ease(Math.min(1,l/.3))});opacity:${ease(Math.min(1,l/.2))}">
  <div style="color:#d6a100;font-size:11px;font-weight:600">‹ Notas</div><div style="font-weight:800;font-size:21px;margin:10px 0 12px">${e.titulo}</div>`;
  e.items.forEach((it,k)=>{const ok=t>=it[0];const ult=k==e.items.length-1;const resalta=ult&&e.resaltar!==false&&t>=e.t+3.1;
   const vis=ok||resalta?ease((t-it[0])/.3):0;h+=`<div style="display:flex;align-items:center;gap:10px;margin:11px 0;opacity:${resalta&&!ok?1:vis};transform:translateX(${ok?14*(1-vis):0}px)">
   <div style="width:18px;height:18px;border-radius:50%;flex:none;${ok?`background:#e3a900;transform:scale(${pop(t,it[0],.2)})`:`border:1.6px solid ${resalta?D.violeta:'#c7c7cc'}`};display:flex;align-items:center;justify-content:center;color:#fff;font-size:11px;font-weight:900">${ok?'✓':''}</div>
   <div style="font-size:15px;font-weight:${resalta?800:600};color:${resalta?D.violeta:'#1c1c1e'}">${it[1]}</div></div>`;});
  return h+'</div>';},
chat(e,t,l,d){let h=`<div class="card" style="left:30px;top:90px;width:300px;height:330px;padding:14px">
  <div style="text-align:center"><div style="width:30px;height:30px;border-radius:50%;background:#cfcbe0;margin:0 auto"></div><div style="font-size:10px;font-weight:600;margin-top:4px">${e.nombre||"cliente"}</div></div><div style="margin-top:14px">`;
  for(const m of e.mensajes){if(t<m[0])continue;const yo=m[1]=='yo';const k=pop(t,m[0],.22);
   h+=`<div style="display:flex;justify-content:${yo?'flex-end':'flex-start'};margin:7px 0"><div style="max-width:200px;padding:8px 12px;border-radius:16px;font-size:13px;font-weight:500;background:${yo?D.violeta:'#e9e9eb'};color:${yo?'#fff':'#111'};transform:scale(${k});transform-origin:${yo?'right':'left'} bottom">${m[2]}</div></div>`;}
  return h+'</div></div>';},
lineas(e,t,l,d){let h=`<div class="card" style="left:40px;top:120px;width:280px;padding:18px 20px">${e.titulo?`<div style="font-size:12px;font-weight:600;color:#8e8e93;margin-bottom:8px">${e.titulo}</div>`:''}`;
  e.lineas.forEach((x,k)=>{const ok=t>=x[0];const fin=k==e.lineas.length-1;
   h+=`${fin?'<div style="border-top:2px solid #1c1c1e;margin:8px 0"></div>':''}<div style="display:flex;justify-content:space-between;align-items:baseline;margin:6px 0;opacity:${ok?1:.15};transform:scale(${ok?.9+.1*pop(t,x[0],.2):1});transform-origin:left">
   <span style="font-size:${fin?20:16}px;font-weight:${fin?800:600}">${x[1]}</span><span style="font-size:${fin?40:26}px;font-weight:900;letter-spacing:-.04em;color:${fin?D.violeta:'#1c1c1e'}">${x[2]}</span></div>`;});
  return h+'</div>';},
hoja(e,t,l,d){const c=e.columnas;let h=`<div class="card" style="left:20px;top:110px;width:320px;padding:12px;overflow:hidden"><div style="font-size:11px;font-weight:700;color:#1E9E5A;margin-bottom:8px">▦ ${e.titulo||'Cuentas'}</div><table style="width:100%;border-collapse:collapse;font-size:12px">`;
  h+='<tr>'+c.map((x,k)=>{const on=t>=x[0];return `<th style="text-align:left;padding:6px;border:1px solid #e3e1ea;background:${on?D.violeta:'#f2f1f6'};color:${on?'#fff':'#8e8e93'};transform:scale(${on?.9+.1*pop(t,x[0],.2):1})">${x[1]}</th>`}).join('')+'</tr>';
  e.filas.forEach(f=>{const on=t>=f[0];h+='<tr style="opacity:'+(on?1:0)+'">'+f.slice(1).map(v=>`<td style="padding:6px;border:1px solid #e3e1ea;font-weight:600;color:${/^\+/.test(v)?'#1E9E5A':/^[−-]/.test(v)?'#E5484D':'#1c1c1e'}">${v}</td>`).join('')+'</tr>';});
  for(let k=e.filas.length;k<6;k++)h+='<tr>'+c.map(()=>'<td style="padding:6px;border:1px solid #eeedf3;height:28px"></td>').join('')+'</tr>';
  return h+'</table></div>';},
contador(e,t,l,d){const p=Math.max(0,Math.min(1,(t-e.desde)/(e.fin-e.desde)));const n=Math.max(1,Math.round(1+p*(e.hasta-1)));
  let h=`<div class="big" style="top:95px;font-size:120px;color:${D.violeta}">${n}</div><div class="big" style="top:215px;font-size:34px"><i class="s">ventas</i></div>`;
  for(let k=0;k<e.hasta;k++){const tk=e.desde+k*(e.fin-e.desde)/(e.hasta-1);const s=pop(t,tk,.22);const x=38+(k%5)*60,y=290+Math.floor(k/5)*62;
   h+=`<img class="abs" src="${D.img['a-camiseta']}" style="left:${x}px;top:${y}px;width:48px;transform:scale(${s})">`;}
  return h;},
barra(e,t,l,d){const p=ease((t-e.desde)/(e.dur||1.0));const v=Math.round(p*e.a);
  return `<div class="card" style="left:30px;top:130px;width:300px;height:210px;padding:18px">
  <div style="font-size:12px;font-weight:600;color:#8e8e93">${e.titulo}</div>
  <div style="font-size:54px;font-weight:900;letter-spacing:-.05em;margin:6px 0 14px">${p<1||e.de==e.a?v:e.de+'–'+e.a} %</div>
  <div style="position:relative;height:26px;border-radius:13px;background:#eeedf3;overflow:hidden">
   <div class="abs" style="left:0;top:0;bottom:0;width:${p*e.de}%;background:${D.violeta}"></div>
   <div class="abs" style="left:${e.de}%;top:0;bottom:0;width:${Math.max(0,p*e.a-e.de)}%;background:repeating-linear-gradient(45deg,${D.violeta} 0 5px,#7d5fe0 5px 10px)"></div></div>
  <div style="display:flex;justify-content:space-between;font-size:10px;color:#8e8e93;margin-top:8px;font-weight:600"><span>${e.izq??"lo que ganas"}</span><span>${e.der??"lo que cuesta"}</span></div></div>`;},
margen(e,t,l,d){ // barra del precio que se parte en coste y margen; luego se caen trozos (envíos, comisiones)
  const X=40,W=280,Y=330,H=58,[tp,pr]=e.precio,[tc,co]=e.coste,[tq,qu]=e.queda;const wc=W*co/pr;
  let h=`<img class="abs" src="${D.img[e.foto]}" style="left:115px;top:95px;width:130px;transform:scale(${pop(t,e.t-.05,.3)})">`;
  const a=pop(t,tp,.3);h+=`<div class="abs" style="left:${X}px;top:${Y}px;width:${W}px;height:${H}px;border:2px solid #2b2b2b;border-radius:6px;background:#fff;transform-origin:left;transform:scaleX(${Math.min(1,a)})"></div>`;
  h+=`<div class="abs" style="left:140px;top:${Y-34}px;width:80px;text-align:center;font-weight:900;font-size:24px;letter-spacing:-.04em;opacity:${t>=tp?1:0}">${pr} €</div>`;
  if(t>=tc){const k=ease((t-tc)/.4);h+=`<div class="abs" style="left:${X+2}px;top:${Y+2}px;width:${(wc-2)*k}px;height:${H-4}px;background:#d9d7e0;border-radius:4px 0 0 4px"></div><div class="abs" style="left:${X}px;top:${Y+H+8}px;width:${wc}px;text-align:center;font-weight:700;font-size:13px;color:#6b6878;opacity:${k}">coste ${co} €</div>`;}
  let resto=W-wc,caido=0;(e.fugas||[]).forEach(f=>{if(t>=f[0])caido+=f[2];});
  if(t>=tq){const k=ease((t-tq)/.4);const wv=(resto-2)*k;
    h+=`<div class="abs" style="left:${X+wc}px;top:${Y+2}px;width:${Math.max(0,wv-caido)}px;height:${H-4}px;background:${D.violeta};border-radius:0 4px 4px 0"></div>`;
    const lab=caido>0?'¿?':qu+' €';h+=`<div class="abs" style="left:${X+wc}px;top:${Y+12}px;width:${Math.max(40,resto-caido)}px;text-align:center;font-weight:900;font-size:26px;color:#fff;letter-spacing:-.04em;transform:scale(${pop(t,caido>0?e.fugas[0][0]:tq,.25)})">${lab}</div>`;
    if(e.pct&&t>=e.pct[0]&&!caido)h+=`<div class="abs" style="left:${X+wc}px;top:${Y+H+8}px;width:${resto}px;text-align:center;font-weight:900;font-size:34px;color:${D.violeta};letter-spacing:-.04em;transform:scale(${pop(t,e.pct[0],.25)})">${e.pct[1]}</div>`;}
  // trozos que se caen
  let off=0;(e.fugas||[]).forEach(f=>{const xr=X+W-2-off-f[2];off+=f[2];if(t<f[0])return;const q=Math.min(1,(t-f[0])/.7);
    h+=`<div class="abs" style="left:${xr}px;top:${Y+2+230*q*q}px;width:${f[2]}px;height:${H-4}px;background:${D.violeta};transform:rotate(${25*q}deg);opacity:${1-q*.4}"></div>
    <div class="abs" style="left:${xr-40}px;top:${Y+H+34+(f[3]||0)}px;width:${f[2]+80}px;text-align:center;font-weight:800;font-size:15px;color:#E5484D;transform:scale(${pop(t,f[0],.25)})">− ${f[1]}</div>`;});
  // la bolita encima del margen
  if(e.bola!==false){ // la bolita encima del margen
  if(t>=tq){const xb=X+wc+(resto-caido)/2;const xa=X+wc/2;h+=salto(xa,Y-2,xb,Y-2,t-tq,1.15,45);}
  else if(t>=tc)h+=blob(X+wc/2,Y-2,1.15);
  }
  return h;},
ojo(e,t,l,d){const ps=e.precios;const k=Math.floor(Math.max(0,l)/.22)%ps.length;
  return blob(115,420,2)+`<div class="card" style="left:185px;top:250px;width:140px;height:84px;border:2px solid #2b2b2b;transform-origin:20px 42px;transform:rotate(${6*Math.sin(t*5)}deg) scale(${pop(t,e.t,.25)})"><div style="position:absolute;left:12px;top:34px;width:12px;height:12px;border-radius:50%;border:2px solid #2b2b2b"></div><div style="text-align:center;line-height:80px;font-weight:900;font-size:36px;letter-spacing:-.04em;padding-left:18px;color:${ps[k]=='¿?'?D.violeta:'#1c1c1e'}">${ps[k]}</div></div>
  <svg class="abs" style="left:0;top:0" width="360" height="640"><path d="M150 360 Q170 330 190 300" stroke="#2b2b2b" stroke-width="2" fill="none" stroke-dasharray="5 5"/></svg>`;},
cascada(e,t,l,d){ // columna de lo facturado; se cae la parte de gastos y queda lo limpio
  const X=110,W=140,B=520,HT=330,[tf,vf]=e.facturado,[tl,vl,nl]=e.limpio;const hl=HT*nl;
  let h=`<svg class="abs" style="left:0;top:0" width="360" height="640"><line x1="0" y1="${B}" x2="360" y2="${B}" stroke="#2b2b2b" stroke-width="2"/></svg>`;
  const g=ease((t-tf)/.6);const hh=HT*g;
  if(t>=tf){h+=`<div class="abs" style="left:${X}px;top:${B-hh}px;width:${W}px;height:${hh}px;border:2px solid #2b2b2b;border-bottom:none;background:#fff"></div>`;
    h+=`<div class="abs" style="left:${X-40}px;top:${B-hh-92}px;width:${W+80}px;text-align:center;font-weight:900;font-size:34px;letter-spacing:-.04em;opacity:${t>=tl?0:1}">${vf}</div>`;
    h+=`<div class="abs" style="left:${X}px;top:${B+8}px;width:${W}px;text-align:center;font-weight:700;font-size:13px;color:#6b6878">${t>=tl?'limpio':'facturado'}</div>`;}
  let yb=B-hh;
  if(t>=tl){const q=Math.min(1,(t-tl)/.7);const k=ease((t-tl)/.4);
    h+=`<div class="abs" style="left:${X+2}px;top:${B-hl*k}px;width:${W-4}px;height:${hl*k}px;background:${D.violeta}"></div>`;
    h+=`<div class="abs" style="left:${X+6+60*q}px;top:${B-HT+260*q*q}px;width:${W-4}px;height:${HT-hl}px;background:#d9d7e0;border:2px solid #2b2b2b;transform:rotate(${20*q}deg);opacity:${1-q}"><div style="text-align:center;margin-top:30px;font-weight:800;color:#E5484D">− ${e.gastos}</div></div>`;
    h+=`<div class="abs" style="left:${X-40}px;top:${B-hl-100}px;width:${W+80}px;text-align:center;font-weight:900;font-size:40px;color:${D.violeta};letter-spacing:-.04em;transform:scale(${pop(t,tl+.3,.25)})">${vl}</div>`;
    yb=B-HT+(HT-hl)*ease((t-tl-.1)/.45);}
  if(t>=tf)h+=blob(X+W/2,yb-2,1.2);
  return h;},
comenta(e,t,l,d){let h=`<div class="card" style="left:40px;top:95px;width:280px;padding:16px 18px;transform:scale(${pop(t,e.t,.3)})"><div style="font-size:12px;font-weight:700;color:#8e8e93">${e.titulo}</div>`;
  e.filas.forEach((f,k)=>{const ok=t>=f[0];const fin=k==e.filas.length-1;h+=`<div style="display:flex;justify-content:space-between;align-items:center;margin:10px 0;padding:8px 10px;border-radius:10px;border:2px solid ${fin&&ok?D.violeta:'#e3e1ea'};opacity:${ok?1:.25}"><span style="font-weight:700;font-size:14px">${f[1]}</span><span style="font-weight:900;font-size:${fin?22:18}px;color:${fin?D.violeta:'#1c1c1e'};transform:scale(${ok?pop(t,f[0],.2):1})">${f[2]}</span></div>`;});
  h+='</div>';
  if(e.sello&&t>=e.sello[0])h+=`<div class="abs" style="left:225px;top:78px;padding:6px 12px;border-radius:10px;background:${D.violeta};color:#fff;font-weight:900;font-size:18px;transform:rotate(8deg) scale(${pop(t,e.sello[0],.25)})">${e.sello[1]}</div>`;
  if(t>=e.comenta[0])h+=blob(70,470,1.3)+`<div class="abs" style="left:100px;top:420px;padding:9px 14px;border-radius:16px 16px 16px 4px;background:#e9e9eb;font-weight:800;font-size:16px;transform-origin:left bottom;transform:scale(${pop(t,e.comenta[0],.25)})">${e.comenta[1]}</div>`;
  if(e.dm&&t>=e.dm)h+=`<div class="abs" style="right:24px;top:480px;padding:9px 14px;border-radius:16px 16px 4px 16px;background:${D.violeta};color:#fff;font-weight:700;font-size:14px;transform-origin:right bottom;transform:scale(${pop(t,e.dm,.25)})">te lo paso por privado</div>`;
  return h;},
pack(e,t,l,d){ // dos prendas se juntan en un pack con su precio
  const p=ease((t-e.t-.1)/.5);const j=ease((t-e.junta)/.4);
  let h=`<img class="abs" src="${D.img[e.foto]}" style="left:${-150+(90-(-150))*p+30*j}px;top:200px;width:150px;transform:rotate(${-8*(1-j)}deg)">
  <img class="abs" src="${D.img[e.foto]}" style="left:${360+(120-360)*p-30*j}px;top:200px;width:150px;transform:rotate(${8*(1-j)}deg)">`;
  if(t>=e.junta)h+=`<div class="abs" style="left:70px;top:185px;width:220px;height:185px;border:2.5px solid ${D.violeta};border-radius:18px;transform:scale(${pop(t,e.junta,.3)})"></div><div class="abs" style="left:130px;top:160px;width:100px;text-align:center;background:${D.violeta};color:#fff;font-weight:900;font-size:15px;letter-spacing:.1em;border-radius:8px;padding:4px 0;transform:scale(${pop(t,e.junta,.3)})">PACK</div>`;
  if(t>=e.precio[0])h+=`<div class="card" style="left:200px;top:350px;width:120px;height:62px;border:2px solid #2b2b2b;text-align:center;line-height:58px;font-weight:900;font-size:32px;letter-spacing:-.04em;color:${D.violeta};transform:rotate(-6deg) scale(${pop(t,e.precio[0],.3)})">${e.precio[1]}</div>`;
  return h+blob(70,440,1.3);},
versus(e,t,l,d){ // izquierda: el descuento se come el margen · derecha: el pack hace el pedido más grande
  const B=470;let h=`<svg class="abs" style="left:0;top:0" width="360" height="640"><line x1="180" y1="120" x2="180" y2="${B}" stroke="#d9d7e0" stroke-width="2"/><line x1="20" y1="${B}" x2="340" y2="${B}" stroke="#2b2b2b" stroke-width="2"/></svg>`;
  h+=`<div class="abs" style="left:20px;top:${B+12}px;width:140px;text-align:center;font-weight:800;font-size:15px">descuento</div><div class="abs" style="left:200px;top:${B+12}px;width:140px;text-align:center;font-weight:800;font-size:15px;color:${D.violeta}">pack</div>`;
  // izquierda: barra de margen que pierde un trozo
  const H1=150;const q=t>=e.come?Math.min(1,(t-e.come)/.6):0;const cut=70*ease((t-e.come)/.3)*(t>=e.come?1:0);
  h+=`<div class="abs" style="left:55px;top:${B-H1}px;width:70px;height:${H1}px;border:2px solid #2b2b2b;border-bottom:none"></div><div class="abs" style="left:57px;top:${B-H1+2+cut}px;width:66px;height:${H1-2-cut}px;background:${D.violeta}"></div>`;
  if(t>=e.come)h+=`<div class="abs" style="left:${57+40*q}px;top:${B-H1+2+200*q*q}px;width:66px;height:70px;background:${D.violeta};transform:rotate(${25*q}deg);opacity:${1-q}"></div><div class="abs" style="left:20px;top:${B-H1-34}px;width:140px;text-align:center;font-weight:800;color:#E5484D;transform:scale(${pop(t,e.come,.25)})">− margen</div>`;
  h+=`<div class="abs" style="left:20px;top:${B-H1/2-8}px;width:140px;text-align:center;font-weight:700;font-size:11px;color:#fff;opacity:${t>=e.come?0:1}">margen</div>`;
  // derecha: pedido que crece con 1 → 2 prendas
  const g=t>=e.crece?ease((t-e.crece)/.5):0;const H2=90+90*g;
  h+=`<div class="abs" style="left:235px;top:${B-H2}px;width:70px;height:${H2}px;border:2px solid #2b2b2b;border-bottom:none;background:#fff"></div>`;
  h+=`<img class="abs" src="${D.img[e.foto]}" style="left:242px;top:${B-80}px;width:56px">`;
  if(t>=e.crece)h+=`<img class="abs" src="${D.img[e.foto]}" style="left:242px;top:${B-170}px;width:56px;transform:scale(${pop(t,e.crece,.3)})"><div class="abs" style="left:200px;top:${B-H2-78}px;width:140px;text-align:center;font-weight:800;color:#1E9E5A;transform:scale(${pop(t,e.crece,.25)})">+ pedido</div>`;
  if(t>=e.crece)h+=blob(270,B-H2-2,1.1);
  return h;},
calendario(e,t,l,d){ // línea de días hasta Nochebuena, fecha límite y dos pedidos
  const X0=30,X1=330,y=330,dias=e.dias;const xd=k=>X0+(X1-X0)*k/(dias.length-1);
  let h=`<svg class="abs" style="left:0;top:0" width="360" height="640"><line x1="${X0}" y1="${y}" x2="${X0+(X1-X0)*Math.min(1,ease(l/.6))}" y2="${y}" stroke="#2b2b2b" stroke-width="2"/>`;
  dias.forEach((dd,k)=>{h+=`<line x1="${xd(k)}" y1="${y-6}" x2="${xd(k)}" y2="${y+6}" stroke="#2b2b2b" stroke-width="2"/><text x="${xd(k)}" y="${y+26}" text-anchor="middle" font-family="Inter" font-weight="${dd==24?900:600}" font-size="${dd==24?15:12}" fill="${dd==24?D.violeta:'#6b6878'}">${dd}</text>`;});
  h+='</svg>';const k24=dias.indexOf(24);
  h+=`<div class="abs" style="left:${Math.min(xd(k24)-55,240)}px;top:${y+40}px;width:110px;text-align:${xd(k24)-55>240?'right':'center'};font-weight:800;font-size:13px;color:${D.violeta}">Nochebuena</div>`;
  if(t>=e.limite[0]){const k=dias.indexOf(e.limite[1]);h+=`<div class="abs" style="left:${xd(k)-1.5}px;top:${y-120}px;width:3px;height:${120*ease((t-e.limite[0])/.3)}px;background:#E5484D"></div><div class="abs" style="left:${xd(k)-60}px;top:${y-148}px;width:120px;text-align:center;font-weight:800;font-size:13px;color:#E5484D;transform:scale(${pop(t,e.limite[0],.25)})">fecha límite</div>`;}
  e.pedidos.forEach(([t0,a,b,ok])=>{if(t<t0)return;const p=ease((t-t0)/.8);const x=xd(dias.indexOf(a))+(xd(dias.indexOf(b))-xd(dias.indexOf(a)))*p;
    h+=`<img class="abs" src="${D.img['a-caja']}" style="left:${x-26}px;top:${y-62-8*Math.abs(Math.sin(p*9))}px;width:52px">`;
    if(p>=1)h+=`<div class="abs" style="left:${x-15}px;top:${y-100}px;width:30px;height:30px;border-radius:50%;background:${ok?'#1E9E5A':'#E5484D'};color:#fff;text-align:center;line-height:30px;font-weight:900;transform:scale(${pop(t,t0+.8,.25)})">${ok?'✓':'✕'}</div>`;});
  return h;},
audiencia(e,t,l,d){ // un reel y dos grupos: seguidores / gente que no te sigue
  const V=D.violeta,G=[[90,385],[270,385]];const PT=[[-34,-18],[0,-26],[34,-16],[-22,14],[16,10],[-44,22],[44,26]];
  const fase=t>=e.nadie?4:t>=e.funciona?3:t>=e.prueba?2:t>=e.normal?1:0;
  const tf=[e.t,e.normal,e.prueba,e.funciona,e.nadie][fase];
  const vivo=[fase==1||fase==3,fase==2||fase==3];
  let h=`<svg class="abs" style="left:0;top:0" width="360" height="640">`;
  [0,1].forEach(g=>{if(!vivo[g])return;const k=ease((t-tf)/.45);const [gx,gy]=G[g];const x0=180,y0=262,x1=x0+(gx-x0)*k,y1=y0+(gy-50-y0)*k;
    h+=`<line x1="${x0}" y1="${y0}" x2="${x1}" y2="${y1}" stroke="${V}" stroke-width="3" stroke-dasharray="7 6" stroke-dashoffset="${-t*30}"/>`;
    if(k>=1)h+=`<path d="M${gx-8} ${gy-62} L${gx} ${gy-48} L${gx+8} ${gy-62}" stroke="${V}" stroke-width="3" fill="none" transform="rotate(${g?-35:35} ${gx} ${gy-50})"/>`;});
  h+='</svg>';
  // grupos de bolitas
  [0,1].forEach(g=>{const [gx,gy]=G[g];const on=vivo[g]&&ease((t-tf-.35)/.3);
    PT.forEach(([dx,dy],k)=>{const a=pop(t,e.t+.15+k*.05+g*.2,.25);const c=on>.5?V:(g==0?'#cfc6ef':'#d9d7e0');
      h+=`<div class="abs" style="left:${gx+dx-11}px;top:${gy+dy-11}px;width:22px;height:22px;border-radius:50%;background:${c};border:2px solid #2b2b2b;transform:scale(${a*(on>.5?1+.15*Math.sin(t*8+k):1)})"></div>`;});
    h+=`<div class="abs" style="left:${gx-80}px;top:${gy+48}px;width:160px;text-align:center;font-weight:800;font-size:15px;color:${vivo[g]?V:'#6b6878'};opacity:${pop(t,e.t+.3+g*.2,.25)}">${g?'no te siguen':'seguidores'}</div>`;});
  // el reel
  const pr=t>=e.prueba;h+=`<div class="card" style="left:138px;top:92px;width:84px;height:150px;border:2.5px solid #2b2b2b;border-radius:14px;transform:scale(${pop(t,e.t,.3)})"><svg width="80" height="146"><path d="M33 58 L53 72 L33 86 Z" fill="${V}"/></svg></div>`;
  h+=`<div class="abs" style="left:110px;top:252px;width:140px;text-align:center"><span style="display:inline-block;padding:4px 12px;border-radius:8px;font-weight:900;font-size:14px;background:${pr?V:'#fff'};color:${pr?'#fff':'#1c1c1e'};border:2px solid ${pr?V:'#2b2b2b'};transform:scale(${t>=e.normal?pop(t,pr?e.prueba:e.normal,.25):0})">${pr?'de prueba':'normal'}</span></div>`;
  if(fase>=3){const ok=fase==3,t0=ok?e.funciona:e.nadie;h+=`<div class="abs" style="left:205px;top:76px;width:38px;height:38px;border-radius:50%;background:${ok?'#1E9E5A':'#E5484D'};color:#fff;text-align:center;line-height:38px;font-weight:900;font-size:20px;transform:scale(${pop(t,t0,.25)})">${ok?'✓':'✕'}</div>`;}
  return h+blob(60,190,1.1);},
semana(e,t,l,d){ // L a D alternando prueba / normal, y máximo 1 al día
  const V=D.violeta,N=['L','M','X','J','V','S','D'],W=44,X0=10,Y=210,H=120;let h='';
  N.forEach((n,k)=>{const x=X0+k*(W+6);const esP=k%2==0;const t0=(esP?e.prueba:e.normal)+Math.floor(k/2)*.12;const on=t>=t0;
    h+=`<div class="abs" style="left:${x}px;top:${Y-34}px;width:${W}px;text-align:center;font-weight:900;font-size:18px;opacity:${pop(t,e.t+k*.05,.2)}">${n}</div>`;
    h+=`<div class="abs" style="left:${x}px;top:${Y}px;width:${W}px;height:${H}px;border-radius:10px;border:2px solid ${on&&esP?V:'#2b2b2b'};background:${on&&esP?V:'#fff'};opacity:${pop(t,e.t+k*.05,.2)}"></div>`;
    if(on)h+=`<div class="abs" style="left:${x}px;top:${Y+H/2-8}px;width:${W}px;text-align:center;font-weight:800;font-size:10.5px;color:${esP?'#fff':'#1c1c1e'};transform:scale(${pop(t,t0,.25)})">${esP?'prueba':'normal'}</div>`;
    if(t>=e.max)h+=`<div class="abs" style="left:${x+W/2-13}px;top:${Y+H+12}px;width:26px;height:26px;border-radius:50%;background:#1c1c1e;color:#fff;text-align:center;line-height:26px;font-weight:900;font-size:14px;transform:scale(${pop(t,e.max+k*.06,.25)})">1</div>`;});
  if(t>=e.max)h+=`<div class="abs" style="left:0;top:${Y+H+56}px;width:360px;text-align:center;font-weight:900;font-size:30px;letter-spacing:-.04em;color:${V};transform:scale(${pop(t,e.max+.45,.25)})">máx. 1 al día</div>`;
  // la bolita salta de día en día
  const s=Math.max(0,(t-e.prueba)/.42);const k=Math.min(6,Math.floor(s));const f=k>=6?0:s-k;const x=X0+W/2+(k+ease(f))*(W+6);
  if(t>=e.prueba)h+=blob(x,Y-40-26*Math.sin(Math.PI*f),.9);
  return h;},
pedidos(e,t,l,d){ // los pedidos caen y el contador sube; a la derecha, "entrenando" con cronómetro
  const V=D.violeta,ps=e.pedidos,val=e.valor;let n=ps.filter(x=>t>=x).length;
  let suma=0;ps.forEach(x=>{if(t>=x)suma+=val*Math.min(1,ease((t-x)/.35));});
  const fin=t>=ps[ps.length-1]+.35;const txt=fin?e.total:(e.sinvalor?'…':suma.toFixed(2).replace('.',','));
  let h=`<div class="abs" style="left:0;top:90px;width:360px;text-align:center;font-weight:900;font-size:64px;letter-spacing:-.05em;color:${fin?V:'#1c1c1e'};transform:scale(${fin?pop(t,ps[ps.length-1]+.35,.3):1})">${txt} €</div>`;
  h+=`<div class="abs" style="left:0;top:176px;width:360px;text-align:center;font-weight:700;font-size:14px;color:#6b6878">${n} de ${ps.length} pedidos</div>`;
  // tarjeta entrenando
  const [m0,m1]=e.reloj||[960,1050];const pr=Math.max(0,Math.min(1,(t-e.t-.2)/(ps[ps.length-1]+.4-e.t-.2)));const mm=Math.round(m0+(m1-m0)*pr);const m=Math.floor(mm/60),s=mm%60;
  if(e.reloj!==false)h+=`<div class="card" style="left:228px;top:215px;width:112px;padding:8px 10px;text-align:center;transform:scale(${pop(t,e.t+.2,.25)})"><div style="font-weight:800;font-size:12px;color:#6b6878">entrenando</div><div style="font-weight:900;font-size:22px;letter-spacing:-.03em">${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}</div></div>`;
  // cajas
  ps.forEach((x,k)=>{if(t<x)return;const q=Math.min(1,(t-x)/.35);const env=e.envio&&t>=e.envio;const qe=env?ease((t-e.envio-k*.06)/.5):0;
    const xx=14+k*67,yy=210+90*(1-Math.pow(1-q,2));
    h+=`<img class="abs" src="${D.img['a-caja']}" style="left:${xx+qe*400}px;top:${yy+40}px;width:64px;opacity:${1-qe}">`;
    if(!e.sinvalor)h+=`<div class="abs" style="left:${xx-4+qe*400}px;top:${yy+108}px;width:72px;text-align:center;font-weight:800;font-size:12px;color:${V};opacity:${(1-qe)*Math.min(1,q*2)}">+${val.toFixed(2).replace('.',',')} €</div>`;});
  if(e.envio&&t>=e.envio)h+=`<div class="abs" style="left:0;top:370px;width:360px;text-align:center;font-weight:900;font-size:28px;color:#1E9E5A;transform:scale(${pop(t,e.envio+.3,.25)})">enviados ✓</div>`;
  return h+blob(60,250,1.1);},
interruptor(e,t,l,d){ // anuncios apagados mientras lo gratis funcione; línea de límite
  const V=D.violeta;let h=`<div class="card" style="left:40px;top:110px;width:280px;padding:16px 18px;transform:scale(${pop(t,e.t,.3)})"><div style="display:flex;align-items:center;justify-content:space-between"><span style="font-weight:900;font-size:22px">anuncios</span><span style="display:inline-block;width:64px;height:34px;border-radius:17px;background:#d9d7e0;position:relative"><span style="position:absolute;left:3px;top:3px;width:28px;height:28px;border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.3)"></span></span></div><div style="font-weight:700;font-size:13px;color:#6b6878;margin-top:6px">apagados · 0 €</div></div>`;
  const X=70,B=520,W=90,HT=230;const g=ease((t-e.t-.2)/.6);const baja=e.limite&&t>=e.limite?.0:0;
  h+=`<svg class="abs" style="left:0;top:0" width="360" height="640"><line x1="20" y1="${B}" x2="340" y2="${B}" stroke="#2b2b2b" stroke-width="2"/></svg>`;
  h+=`<div class="abs" style="left:${X}px;top:${B-HT*g}px;width:${W}px;height:${HT*g}px;background:${V};border:2px solid #2b2b2b;border-bottom:none"></div><div class="abs" style="left:${X-20}px;top:${B+8}px;width:${W+40}px;text-align:center;font-weight:800;font-size:14px;color:${V}">lo gratis</div>`;
  if(e.limite&&t>=e.limite){const k=ease((t-e.limite)/.4);const yl=B-90;h+=`<div class="abs" style="left:30px;top:${yl}px;width:${300*k}px;height:0;border-top:3px dashed #E5484D"></div><div class="abs" style="left:180px;top:${yl-46}px;width:160px;font-weight:800;font-size:13px;line-height:1.25;color:#E5484D;transform:scale(${pop(t,e.limite+.2,.25)})">${e.etiqueta||'si baja de aquí,<br>pago anuncios'}</div>`;}
  return h+blob(X+W/2,B-HT*g-2,1.2);},
reto(e,t,l,d){ // barra hacia el objetivo: se llena hasta lo que llevo, luego "faltan", luego casillas de días
  const V=D.violeta,[tl,llevo]=e.llevo,obj=e.objetivo,X=30,W=300,Y=250,H=44;
  let h=`<div class="abs" style="left:0;top:88px;width:360px;text-align:center;font-weight:800;font-size:15px;color:#6b6878;opacity:${pop(t,e.t,.25)}">objetivo</div><div class="abs" style="left:0;top:108px;width:360px;text-align:center;font-weight:900;font-size:54px;letter-spacing:-.05em;transform:scale(${pop(t,e.t,.3)})">${String(obj).replace(/\B(?=(\d{3})+(?!\d))/g,'.')} €<span style="font-size:20px;letter-spacing:0;color:#6b6878"> /mes</span></div>`;
  h+=`<div class="abs" style="left:${X}px;top:${Y}px;width:${W}px;height:${H}px;border:2px solid #2b2b2b;border-radius:${H/2}px;background:#fff;overflow:hidden;transform-origin:left;transform:scaleX(${ease((t-e.t-.1)/.4)})"><div style="width:${Math.max(0,W*llevo/obj*ease((t-tl)/.6))}px;height:100%;background:${V};min-width:${t>=tl?H:0}px;border-radius:${H/2}px"></div></div>`;
  if(t>=tl){const v=Math.round(llevo*ease((t-tl)/.6));h+=`<div class="abs" style="left:${X}px;top:${Y+H+10}px;width:160px;font-weight:900;font-size:30px;letter-spacing:-.04em;color:${V}">${v} €</div><div class="abs" style="left:${X}px;top:${Y+H+46}px;width:160px;font-weight:700;font-size:13px;color:#6b6878">llevo este mes</div>`;}
  if(e.faltan&&t>=e.faltan[0])h+=`<div class="abs" style="right:${360-X-W}px;top:${Y+H+10}px;width:170px;text-align:right;font-weight:900;font-size:30px;letter-spacing:-.04em;color:#E5484D;transform-origin:right;transform:scale(${pop(t,e.faltan[0],.25)})">${e.faltan[1]}</div><div class="abs" style="right:${360-X-W}px;top:${Y+H+46}px;width:170px;text-align:right;font-weight:700;font-size:13px;color:#6b6878">me faltan</div>`;
  if(e.dias&&t>=e.dias){const N=30;h+=`<div class="abs" style="left:${X}px;top:${Y+118}px;font-weight:800;font-size:13px;color:${V}">día 1 de 30</div>`;for(let k=0;k<N;k++){const c=k%10,r=Math.floor(k/10);const on=k==0;h+=`<div class="abs" style="left:${X+c*30.5}px;top:${Y+144+r*34}px;width:26px;height:26px;border-radius:6px;border:2px solid ${on?V:'#d9d7e0'};background:${on?V:'#fff'};color:${on?'#fff':'#9a97a6'};text-align:center;line-height:22px;font-weight:800;font-size:10px;transform:scale(${pop(t,e.dias+k*.02,.2)})">${k+1}</div>`;}}
  const xb=X+Math.max(H/2,W*llevo/obj*ease((t-tl)/.6));return h+blob(xb,Y-2,1.05);},
tres(e,t,l,d){ // 3 cosas: lista de 3 tarjetas; la activa grande con su mini-gráfico
  const V=D.violeta,IT=e.items;let n=0;IT.forEach((x,k)=>{if(t>=x[0])n=k+1;});
  let h=`<div class="abs" style="left:0;top:78px;width:360px;text-align:center;font-weight:900;font-size:24px;letter-spacing:-.04em;opacity:${pop(t,e.t,.25)}">si empezara <i class="s" style="--s:${V}">de cero</i></div>`;
  IT.forEach((x,k)=>{const on=k+1==n,hecho=k+1<n;const y=124+k*52;const a=pop(t,e.t+.1+k*.08,.25);
    h+=`<div class="abs" style="left:24px;top:${y}px;width:312px;height:42px;border-radius:12px;border:2px solid ${on||hecho?V:'#d9d7e0'};background:${on?V:'#fff'};transform:scale(${a});display:flex;align-items:center;gap:10px;padding:0 12px">
    <span style="width:24px;height:24px;border-radius:50%;background:${on?'#fff':(hecho?V:'#efedf4')};color:${on?V:(hecho?'#fff':'#9a97a6')};text-align:center;line-height:24px;font-weight:900;font-size:13px">${hecho?'✓':k+1}</span>
    <span style="font-weight:800;font-size:15px;color:${on?'#fff':(hecho?'#1c1c1e':'#b8b5c4')}">${t>=x[0]?x[1]:'· · ·'}</span></div>`;});
  // mini-gráfico de la activa (zona 290-540)
  const Y=325;if(n==1){const t0=IT[0][0];const v=e.vendida||t0+1.2;const ok=t>=v;
    h+=`<div class="card" style="left:40px;top:${Y+10}px;width:120px;height:150px;transform:scale(${pop(t,t0+.2,.3)});text-align:center;padding-top:16px"><div style="font-weight:800;font-size:12px;color:#6b6878">pedido</div><div style="font-weight:900;font-size:26px;margin-top:8px;color:${ok?'#1E9E5A':'#b8b5c4'}">${ok?'vendida':'…'}</div><div style="font-size:30px;margin-top:6px">${ok?'✓':''}</div></div>`;
    h+=`<div class="abs" style="left:166px;top:${Y+70}px;font-weight:900;font-size:30px;color:${V};opacity:${ok?ease((t-v)/.3):0}">→</div>`;
    h+=`<img class="abs" src="${D.img['a-camiseta']}" style="left:205px;top:${Y+10}px;width:120px;opacity:${ok?1:.15};filter:${ok?'none':'grayscale(1)'};transform:scale(${ok?pop(t,v+.25,.3):1})"><div class="abs" style="left:205px;top:${Y+140}px;width:120px;text-align:center;font-weight:800;font-size:13px;color:${V};opacity:${ok?1:0}">la hago</div>`;
    return h;}
  if(n==2){const t0=IT[1][0];const c=e.coste||t0+1.4;
    [['envíos A',.2],['envíos B',.35]].forEach(([nm,dd],k)=>{h+=`<div class="card" style="left:${40+k*150}px;top:${Y+10}px;width:130px;padding:12px;text-align:center;transform:scale(${pop(t,t0+dd,.3)})"><div style="font-weight:800;font-size:13px;color:#6b6878">${nm}</div><div style="font-weight:900;font-size:22px;margin-top:4px">${k?'?':'firmado'}</div></div>`;});
    h+=`<div class="abs" style="left:174px;top:${Y+30}px;font-weight:900;font-size:16px;color:#6b6878;opacity:${pop(t,t0+.4,.25)}">vs</div>`;
    if(t>=c)h+=`<div class="abs" style="left:0;top:${Y+110}px;width:360px;text-align:center;font-weight:900;font-size:64px;letter-spacing:-.05em;color:#E5484D;transform:scale(${pop(t,c,.3)})">−500 €</div><div class="abs" style="left:0;top:${Y+182}px;width:360px;text-align:center;font-weight:700;font-size:14px;color:#6b6878;opacity:${pop(t,c+.2,.25)}">por no comparar</div>`;
    return h;}
  if(n==3){const t0=IT[2][0];const fs=e.filas||[[t0+.5,'+ venta','+38,95 €','#1E9E5A'],[t0+.8,'− gasto','−16 €','#E5484D'],[t0+1.1,'+ venta','+18,95 €','#1E9E5A']];
    h+=`<div class="card" style="left:40px;top:${Y+10}px;width:280px;padding:12px 16px;transform:scale(${pop(t,t0+.15,.3)})"><div style="font-size:11px;font-weight:700;color:#1E9E5A;margin-bottom:6px">▦ Cuentas</div>`;
    fs.forEach(f=>{if(t>=f[0])h+=`<div style="display:flex;justify-content:space-between;border-top:1px solid #eee;padding:7px 0;font-weight:800;font-size:18px;transform:scale(${pop(t,f[0],.2)})"><span>${f[1]}</span><span style="color:${f[3]}">${f[2]}</span></div>`;});
    return h+`</div>`+blob(300,Y+12,1);}
  return h+blob(180,Y+120,1.1);},
miradas(e,t,l,d){ // tú en el centro; 3 grupos que ven solo una parte de ti; luego nadie ve todo; al final, aquí las 3
  const V=D.violeta,C=[180,322],G=[[78,190],[282,190],[180,470]];const PT=[[-26,-12],[0,-20],[26,-10],[-14,12],[14,10]];
  const todas=e.todas&&t>=e.todas,nadie=e.ninguno&&t>=e.ninguno&&!todas;
  let h=`<svg class="abs" style="left:0;top:0" width="360" height="640">`;
  e.grupos.forEach(([t0],g)=>{if(t<t0)return;const [gx,g0]=G[g];const gy=g<2?g0+52:g0-66;const k=ease((t-t0)/.45);const on=todas||(!nadie&&e.grupos.findLastIndex(x=>t>=x[0])==g);
    h+=`<line x1="${gx}" y1="${gy}" x2="${gx+(C[0]-gx)*k}" y2="${gy+(C[1]-gy)*k}" stroke="${nadie?'#d9d7e0':(on?V:'#cfc6ef')}" stroke-width="3" stroke-dasharray="7 6" stroke-dashoffset="${-t*30}"/>`;});
  h+='</svg>';
  e.grupos.forEach(([t0,nm,ve],g)=>{const [gx,gy]=G[g];const a=pop(t,t0,.3);if(t<t0)return;const on=todas||(!nadie&&e.grupos.findLastIndex(x=>t>=x[0])==g);
    PT.forEach(([dx,dy],k)=>{h+=`<div class="abs" style="left:${gx+dx-10}px;top:${gy+dy-10}px;width:20px;height:20px;border-radius:50%;background:${on?V:'#cfc6ef'};border:2px solid #2b2b2b;transform:scale(${pop(t,t0+k*.05,.25)})"></div>`;});
    h+=`<div class="abs" style="left:${gx-70}px;top:${gy+28}px;width:140px;text-align:center;font-weight:900;font-size:16px;color:${on?V:'#6b6878'};opacity:${a}">${nm}</div>`;
    h+=`<div class="abs" style="left:${gx-70}px;top:${gy-58}px;width:140px;text-align:center;opacity:${a}"><span style="display:inline-block;padding:4px 10px;border-radius:8px;background:#fff;border:2px solid ${on?V:'#d9d7e0'};font-weight:800;font-size:13px;color:#1c1c1e;transform:scale(${a})">ve: ${ve}</span></div>`;});
  h+=`<div class="abs" style="left:${C[0]-34}px;top:${C[1]-34}px;width:68px;height:68px;border-radius:50%;background:${todas?V:'#fff'};border:3px solid #2b2b2b;color:${todas?'#fff':'#1c1c1e'};text-align:center;line-height:62px;font-weight:900;font-size:20px;transform:scale(${pop(t,e.t,.3)})">tú</div>`;
  if(nadie)h+=`<div class="abs" style="left:${C[0]+22}px;top:${C[1]-48}px;width:34px;height:34px;border-radius:50%;background:#E5484D;color:#fff;text-align:center;line-height:34px;font-weight:900;font-size:18px;transform:scale(${pop(t,e.ninguno,.25)})">✕</div>`;
  if(todas)h+=`<div class="abs" style="left:${C[0]+22}px;top:${C[1]-48}px;width:34px;height:34px;border-radius:50%;background:#1E9E5A;color:#fff;text-align:center;line-height:34px;font-weight:900;font-size:18px;transform:scale(${pop(t,e.todas,.25)})">✓</div>`;
  return h;},
recibo(e,t,l,d){ // ticket mensual: las líneas entran una a una y el total va sumando; al final, total en violeta
  const V=D.violeta,L=e.lineas;let h=`<div class="abs" style="left:0;top:70px;width:360px;text-align:center;font-weight:900;font-size:26px;letter-spacing:-.04em;--s:${V};opacity:${pop(t,e.t,.25)}">${fmt(e.titulo)}</div>`;
  const a=pop(t,e.t+.05,.3);h+=`<div class="card" style="left:40px;top:118px;width:280px;height:${90+L.length*50}px;transform:scale(${a});transform-origin:50% 0"></div>`;
  let suma=0;L.forEach((x,k)=>{const q=pop(t,x[0],.25);if(t>=x[0])suma+=x[2]*Math.min(1,ease((t-x[0])/.4));
    h+=`<div class="abs" style="left:60px;top:${138+k*50}px;width:240px;display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:20px;color:#1c1c1e;opacity:${Math.min(1,q)};transform:translateX(${-20*(1-Math.min(1,q))}px)"><span>${x[1]}</span><span>${x[2]} €</span></div>`;});
  const yT=138+L.length*50,fin=t>=e.total;
  h+=`<div class="abs" style="left:60px;top:${yT-8}px;width:240px;border-top:2px dashed #c9c6d3"></div>`;
  h+=`<div class="abs" style="left:60px;top:${yT+4}px;width:240px;display:flex;justify-content:space-between;align-items:baseline;font-weight:900;color:${fin?V:'#1c1c1e'}"><span style="font-size:18px">TOTAL</span><span style="font-size:${fin?40:34}px;letter-spacing:-.04em;display:inline-block;transform:scale(${fin?pop(t,e.total,.3):1});transform-origin:100% 50%">${fin?e.valorTotal:Math.round(suma)} €</span></div>`;
  if(e.pie&&t>=e.total)h+=`<div class="abs" style="left:0;top:${yT+70}px;width:360px;text-align:center;font-weight:800;font-size:16px;color:#6b6878;opacity:${pop(t,e.total+.2,.3)}">${e.pie}</div>`;
  return h;},
lista3(e,t,l,d){ // 3 pasos con título; debajo, un mini motion graphic del paso activo (tarjeta, mano, reyes)
  const V=D.violeta,IT=e.items;let n=0;IT.forEach((x,k)=>{if(t>=x[0])n=k+1;});
  let h=`<div class="abs" style="left:0;top:74px;width:360px;text-align:center;font-weight:900;font-size:26px;letter-spacing:-.04em;--s:${V};opacity:${pop(t,e.t,.25)}">${fmt(e.titulo)}</div>`;
  IT.forEach((x,k)=>{const on=k+1==n,hecho=k+1<n;const y=124+k*52;const a=pop(t,e.t+.1+k*.08,.25);
    h+=`<div class="abs" style="left:24px;top:${y}px;width:312px;height:42px;border-radius:12px;border:2px solid ${on||hecho?V:'#d9d7e0'};background:${on?V:'#fff'};transform:scale(${a});display:flex;align-items:center;gap:10px;padding:0 12px">
    <span style="width:24px;height:24px;border-radius:50%;background:${on?'#fff':(hecho?V:'#efedf4')};color:${on?V:(hecho?'#fff':'#9a97a6')};text-align:center;line-height:24px;font-weight:900;font-size:13px">${hecho?'✓':k+1}</span>
    <span style="font-weight:800;font-size:15px;color:${on?'#fff':(hecho?'#1c1c1e':'#b8b5c4')}">${t>=x[0]?x[1]:'· · ·'}</span></div>`;});
  if(!n)return h+blob(180,445,1.1);
  const [t0,,ilu]=IT[n-1];const Y=300;
  if(ilu=='prompt'){const txt=IT[n-1][3]||'';const k=Math.min(txt.length,Math.floor(Math.max(0,t-t0-.1)*38));const done=k>=txt.length;
    h+=`<div class="abs" style="left:32px;top:${Y+14}px;font-weight:800;font-size:12px;color:#6b6878;letter-spacing:.08em;opacity:${pop(t,t0,.25)}">${e.etiqueta||"COPIA ESTA FRASE"}</div>`;
    h+=`<div class="abs" style="left:32px;top:${Y+36}px;width:296px;padding:14px 16px;border-radius:18px 18px 4px 18px;background:${V};color:#fff;font-weight:800;font-size:18px;line-height:1.3;transform:scale(${pop(t,t0,.3)});transform-origin:right bottom">«${txt.slice(0,k)}${done?'»':'<span style="opacity:.6">|</span>'}</div>`;
    if(done){const tr=t0+.1+txt.length/38;h+=`<div class="card" style="left:32px;top:${Y+170}px;width:84px;padding:10px 14px;border-radius:18px 18px 18px 4px;display:flex;gap:6px;transform:scale(${pop(t,tr,.3)})">${[0,1,2].map(j=>`<span style="width:10px;height:10px;border-radius:50%;background:#b8b5c4;opacity:${.4+.6*Math.abs(Math.sin(t*6+j))}"></span>`).join('')}</div>`;}
    return h;}
  if(ilu=='tarjeta'){const k=pop(t,t0+.1,.35);
    h+=`<div class="abs" style="left:70px;top:${Y+40}px;width:220px;height:132px;border-radius:16px;background:${V};box-shadow:0 14px 30px rgba(49,13,119,.28);transform:scale(${k}) rotate(${-6+6*(1-k)}deg);overflow:hidden">
      <div style="position:absolute;left:188px;top:0;width:16px;height:132px;background:#D9CCFF"></div><div style="position:absolute;left:0;top:44px;width:220px;height:18px;background:#D9CCFF"></div>
      <div style="position:absolute;left:16px;bottom:14px;font-weight:900;font-size:22px;letter-spacing:-.03em;color:#fff">tarjeta regalo</div></div>`;
    const tn=t0+.9;if(t>=tn)h+=`<div class="card" style="left:80px;top:${Y+188}px;width:200px;padding:9px 12px;white-space:nowrap;display:flex;align-items:center;gap:8px;transform:scale(${pop(t,tn,.3)})"><span style="width:22px;height:22px;border-radius:50%;background:#1E9E5A;color:#fff;text-align:center;line-height:22px;font-weight:900;font-size:13px">✓</span><span style="font-weight:800;font-size:14px">llega al momento</span></div>`;
    return h;}
  if(ilu=='mano'){const A=[80,Y+110],B=[280,Y+110];const k=ease((t-t0-.3)/.9);
    h+=`<svg class="abs" style="left:0;top:0" width="360" height="640"><line x1="${A[0]}" y1="${A[1]}" x2="${A[0]+(B[0]-A[0])*ease((t-t0)/.4)}" y2="${B[1]}" stroke="${V}" stroke-width="3" stroke-dasharray="7 6"/></svg>`;
    [[A,'tú'],[B,'cliente']].forEach(([p,nm],j)=>{h+=`<div class="abs" style="left:${p[0]-26}px;top:${p[1]-26}px;width:52px;height:52px;border-radius:50%;background:${j?'#fff':V};border:2.5px solid #2b2b2b;transform:scale(${pop(t,t0+j*.12,.3)})"></div><div class="abs" style="left:${p[0]-50}px;top:${p[1]+34}px;width:100px;text-align:center;font-weight:800;font-size:15px;color:${j?'#1c1c1e':V}">${nm}</div>`;});
    const x=A[0]+(B[0]-A[0])*k;h+=`<div class="abs" style="left:${x-17}px;top:${A[1]-70-14*Math.sin(Math.PI*k)}px;width:34px;height:30px;border-radius:5px;background:#E5484D;border:2px solid #2b2b2b"><div style="position:absolute;left:12px;top:0;width:6px;height:26px;background:#fff"></div></div>`;
    const tv=t0+1.3;if(t>=tv)h+=`<div class="abs" style="left:0;top:${Y+180}px;width:360px;text-align:center;font-weight:900;font-size:30px;letter-spacing:-.04em;color:#1E9E5A;transform:scale(${pop(t,tv,.3)})">0 € de envío</div>`;
    return h;}
  if(ilu=='reyes'){const X0=50,X1=310,y=Y+120;const k=ease((t-t0)/.5);
    h+=`<svg class="abs" style="left:0;top:0" width="360" height="640"><line x1="${X0}" y1="${y}" x2="${X0+(X1-X0)*k}" y2="${y}" stroke="#2b2b2b" stroke-width="2"/></svg>`;
    [[X0,'24 dic','Nochebuena'],[X1,'6 ene','Reyes']].forEach(([x,f,nm],j)=>{const a=pop(t,t0+j*.35,.3);h+=`<div class="abs" style="left:${x-9}px;top:${y-9}px;width:18px;height:18px;border-radius:50%;background:${j?V:'#d9d7e0'};border:2px solid #2b2b2b;transform:scale(${a})"></div><div class="abs" style="left:${x-60}px;top:${y+18}px;width:120px;text-align:center;font-weight:900;font-size:17px;color:${j?V:'#6b6878'};opacity:${a}">${f}</div><div class="abs" style="left:${x-60}px;top:${y+40}px;width:120px;text-align:center;font-weight:700;font-size:12px;color:#6b6878;opacity:${a}">${nm}</div>`;});
    const tp=t0+.8;if(t>=tp)h+=`<div class="abs" style="left:${X1-150}px;top:${y-74}px;width:150px;text-align:right"><span style="display:inline-block;padding:6px 14px;border-radius:10px;background:${V};color:#fff;font-weight:900;font-size:17px;transform:scale(${pop(t,tp,.3)})">preventa ✓</span></div>`;
    return h+blob(X0+(X1-X0)*ease((t-t0-.2)/.6),y-11,.9);}
  return h;},
};
const NOMBRES=['la idea','1ª venta','10 ventas','margen'];
function escalera(e,t,l,d,paso){
  let h='<svg class="abs" style="left:0;top:0" width="360" height="640">';const x0=30,w=75,base=520;
  for(let k=1;k<=4;k++){const y=base-k*62;const apar=paso==0?pop(t,e.t+.15+k*.35,.25):1;const act=k<=paso&&paso<5;const lleno=k<paso||paso==5?1:(k==paso?ease((l-.35)/.4):0);
   h+=`<g style="transform-origin:${x0+(k-1)*w+w/2}px ${base}px;transform:scaleY(${apar})"><rect x="${x0+(k-1)*w}" y="${y}" width="${w}" height="${base-y}" fill="#fff" stroke="#2b2b2b" stroke-width="2"/>
   <rect x="${x0+(k-1)*w+1}" y="${y+1}" width="${w-2}" height="${(base-y-2)}" fill="${D.violeta}" opacity="${act||paso==5?lleno:0}"/>
   <text x="${x0+(k-1)*w+w/2}" y="${y+22}" text-anchor="middle" font-family="Inter" font-weight="800" font-size="9" fill="${(act&&lleno>.5)||paso==5?'#fff':'#9a97a6'}">${e.etiqueta||'PELDAÑO'} ${k}</text>
   <text x="${x0+(k-1)*w+w/2}" y="${y+38}" text-anchor="middle" font-family="Inter" font-weight="800" font-size="12" fill="${(act&&lleno>.5)||paso==5?'#fff':'#2b2b2b'}">${(e.nombres||NOMBRES)[k-1].toUpperCase()}</text></g>`;}
  if(e.pcts)e.pcts.forEach((pc,k)=>{if(!pc||k+1>paso)return;const y=base-(k+1)*62;const a=k+1==paso?pop(t,e.t+.5,.3):1;const ny=Math.max(y+57,y+(base-y)/2+20);const cx=x0+k*w+w/2;h+=`<text x="${cx}" y="${ny}" text-anchor="middle" font-family="PF" font-style="italic" font-weight="900" font-size="${(k?30:17)*a}" fill="#fff">${pc[0]}</text><text x="${cx}" y="${base+15}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="8" fill="#6b6878" opacity="${a}">${pc[1]}</text>`;});
  h+=`<line x1="0" y1="${base}" x2="360" y2="${base}" stroke="#2b2b2b" stroke-width="2"/></svg>`;
  // multitud en el peldaño 1
  const mult=!e.sinMultitud&&(paso>=2||paso==5||(paso==1&&e.multitud&&t>=e.multitud));
  if(mult)[[42,0],[58,.08],[74,.16],[50,.24],[66,.32]].forEach(([x,dd],k)=>{const s=paso==1?pop(t,e.multitud+dd,.25):1;h+=`<div style="transform:scale(${s})">${gris(x,base-62-(k>2?5:0),.9)}</div>`;});
  // la bolita salta al peldaño
  if(paso>=1&&paso<5){const from=paso-1,to=paso;const xa=from==0?14:x0+(from-.5)*w,xb=x0+(to-.5)*w;
   const ya=base-from*62,yb=base-to*62;h+=salto(xa,ya-1,xb,yb-1,Math.max(0,l-.05),1.1);}
  else if(paso==5){h+=blob(x0+w-14,base-62,1.1)+`<div class="abs" style="left:${x0+w-27}px;top:${base-140}px;width:26px;height:26px;border-radius:8px;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.12);text-align:center;font-weight:900;color:${D.violeta};line-height:26px">?</div>`;}
  return h;
}
window.setT=function(t){
  let i=0;for(let k=0;k<D.escenas.length;k++) if(t>=D.escenas[k].t) i=k;
  const e=D.escenas[i],t1=i+1<D.escenas.length?D.escenas[i+1].t:D.fin,l=t-e.t,d=t1-e.t;
  const cam=document.getElementById('cam');
  const zin=D.golpe?1:ease(l/.3);const sc=1.07-.07*zin+.035*(l/d);
  // zoom de cámara a un detalle y vuelta (como la referencia): e.foco=[t0,x,y,k]
  const f=e.foco||foco(e);let fx=180,fy=320,fk=1;
  if(f&&t>=f[0]){const a=ease((t-f[0])/.45),b=f[4]?ease((t-f[4])/.4):0,m=a*(1-b);fk=1+(f[3]-1)*m;fx=f[1];fy=f[2];}
  cam.style.transformOrigin=`${fx}px ${fy}px`;cam.style.transform=`scale(${sc*fk})`;
  cam.innerHTML=R[e.tipo](e,t,l,d);
  // subtítulo
  let s='';const sinSub=['violeta','grande','pregunta','contador','cierre'].includes(e.tipo)||e.sub===false||hayGrande(e,t)||(e.detras&&t>=e.detras[0]-.3);
  if(!sinSub){const tr=D.subs.find(x=>t>=x.s&&t<x.e);if(tr){const y=e.tipo=='persona'?150:(e.tipo=='mano'?190:(e.tipo=='escalera'?560:(['objeto','margen','ojo','comenta','pack','versus','calendario','audiencia','semana','pedidos','interruptor','reto','tres','lista3','miradas','recibo','mg'].includes(e.tipo)?560:(e.tipo=='cascada'?575:440))));
    const cs=enMorado(e,t)?'#fff':D.violeta;s=`<div class="sub" style="top:${y}px;color:${cs};--s:${cs};transform:scale(${.85+.15*pop(t,tr.s,.15)})">${fmt(tr.txt)}</div>`;}}
  // portada: primer fotograma violeta con el gancho, se cierra en círculo
  if(D.portada&&t<.6){const r=t<.3?900:900*(1-ease((t-.3)/.3));
    s+=`<div class="abs" style="inset:0;background:${D.violeta};clip-path:circle(${r}px at 180px 340px)">
    <div class="sub" style="top:215px;color:#D9CCFF;font-size:15px;letter-spacing:.12em;font-weight:800">${D.portada[0]}</div>
    <div class="big" style="top:250px;color:#fff;--s:#D9CCFF;font-size:${D.portada[2]||66}px">${fmt(D.portada[1])}</div></div>`;}
  document.getElementById('ov').innerHTML=s;
};
setT(0);
</script></body></html>"""


def asignar_clips(g):
    """Variedad: foto con clip animado -> usa el clip; "clip":"auto" -> el clip menos usado.
    Nunca repite clip dentro del mismo vídeo. Lleva la cuenta en video/clips/uso.json."""
    base = RAIZ / "video/clips"
    hay = sorted(d.name for d in base.glob("k-*") if (d / "info.json").exists())
    malos = set((base / "vetados.txt").read_text().split()) if (base / "vetados.txt").exists() else set()
    hay = [c for c in hay if c not in malos]  # clips con fallos (p. ej. 3 manos) no se usan
    uso_p = base / "uso.json"
    uso = json.loads(uso_p.read_text()) if uso_p.exists() else {}
    veces = {c: len([i for i in uso.get(c, []) if i != g["id"]]) for c in hay}
    usados = {e["clip"] for e in g["escenas"] if e.get("clip") not in (None, "auto")}
    for e in g["escenas"]:
        if e.get("tipo") != "persona" or g.get("animar", True) is False:
            continue
        if "clip" not in e and e.get("foto") and f"k-{e['foto']}" in hay and f"k-{e['foto']}" not in usados:
            e["clip"] = f"k-{e['foto']}"
        if e.get("clip") == "auto":
            libres = [c for c in hay if c not in usados] or hay
            e["clip"] = min(libres, key=lambda c: (veces[c], int(hashlib.md5((c + g["id"]).encode()).hexdigest(), 16)))
        if e.get("clip"):
            usados.add(e["clip"])
    return uso, uso_p


def apuntar_uso(g, uso, uso_p):
    for e in g["escenas"]:
        if e.get("clip"):
            l = uso.setdefault(e["clip"], [])
            if g["id"] not in l:
                l.append(g["id"])
    uso_p.write_text(json.dumps(uso, ensure_ascii=False, indent=1))


def html(g, subs):
    fotos = {e["foto"] for e in g["escenas"] if "foto" in e} | {"a-camiseta", "a-caja"}
    if any(e.get("mg") == "billetes" for e in g["escenas"]):
        fotos.add("a-cartera")
    fotos |= {e["sobre"][1] for e in g["escenas"] if "sobre" in e}
    fotos |= {e["tras"][1] for e in g["escenas"] if "tras" in e}
    clips = {}
    for nombre in {e["clip"] for e in g["escenas"] if "clip" in e}:
        d = RAIZ / "video/clips" / nombre
        info = json.loads((d / "info.json").read_text())
        clips[nombre] = {"fps": info["fps"], "suelo": info.get("suelo"), "contactos": info.get("contactos"), "ini": info.get("ini", 0), "f": ["data:image/webp;base64," + base64.b64encode(f.read_bytes()).decode()
                                                   for f in sorted(d.glob("*.webp"))]}
    data = {"escenas": g["escenas"], "fin": g["fin"], "subs": subs, "violeta": VIOLETA, "portada": g.get("portada"), "golpe": g.get("golpe", True),
            "img": {f: uri(f) for f in fotos}, "clip": clips}
    return PAGINA.replace("%PF%", PLAYFAIR).replace("%DATA%", json.dumps(data, ensure_ascii=False))


# ------------------------------------------------------------------ audio
def musica_serie(dur, bpm=96):
    """Base grave tipo referencia: sub-bajo en cada tiempo (La m – Fa – Do – Sol), bombo suave
    y una melodía punteada alrededor de 1-1,3 kHz."""
    n = int(dur * SR)
    out = np.zeros(n)
    beat = 60 / bpm
    raices = [55.0, 43.65, 65.41, 49.0]
    arpegios = [[880.0, 1046.5, 1318.5, 1046.5], [698.5, 880.0, 1046.5, 1318.5],
                [784.0, 1046.5, 1318.5, 1568.0], [784.0, 987.8, 1174.7, 987.8]]
    nb = int(dur / beat) + 1
    for b in range(nb):
        t0 = b * beat
        i0 = int(t0 * SR)
        if i0 >= n:
            break
        compas = (b // 4) % 4
        m = min(n - i0, int(beat * SR))
        tt = np.arange(m) / SR
        f = raices[compas]
        bajo = np.tanh(1.8 * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)))
        out[i0:i0 + m] += 0.55 * bajo * np.minimum(1, tt / 0.01) * np.exp(-tt / 0.32)
        if b % 2 == 0:   # bombo
            mk = min(n - i0, int(0.3 * SR))
            tk = np.arange(mk) / SR
            out[i0:i0 + mk] += 0.5 * np.sin(2 * np.pi * np.cumsum(48 + 80 * np.exp(-tk * 35)) / SR) * np.exp(-tk / 0.12)
        for h in range(2):   # melodía en corcheas
            j0 = int((t0 + h * beat / 2) * SR)
            mm = min(n - j0, int(0.35 * SR))
            if mm <= 0:
                continue
            tm = np.arange(mm) / SR
            fm = arpegios[compas][(b * 2 + h) % 4]
            nota = np.sin(2 * np.pi * fm * tm) + 0.25 * np.sin(4 * np.pi * fm * tm)
            out[j0:j0 + mm] += 0.07 * nota * np.minimum(1, tm / 0.003) * np.exp(-tm / 0.09)
        for h in range(4):   # charles muy flojo
            j0 = int((t0 + h * beat / 4) * SR)
            mh = min(n - j0, int(0.03 * SR))
            if mh > 0:
                out[j0:j0 + mh] += (0.02 if h % 2 else 0.035) * _ruido(mh, b * 4 + h) * np.exp(-np.arange(mh) / SR / 0.008)
    return out


def whoosh():
    m = int(0.32 * SR)
    tt = np.arange(m) / SR
    x = _ruido(m, 11)
    f = np.fft.rfft(x)
    fr = np.fft.rfftfreq(m, 1 / SR)
    f *= np.exp(-((fr - 1800) / 1500) ** 2)
    x = np.fft.irfft(f, m)
    env = np.sin(np.pi * np.minimum(1, tt / 0.32)) ** 2
    return 0.5 * x / (np.max(np.abs(x)) or 1) * env


def ding():
    m = int(0.6 * SR)
    tt = np.arange(m) / SR
    return 0.22 * (np.sin(2 * np.pi * 1568 * tt) + 0.6 * np.sin(2 * np.pi * 2093 * tt)) * np.exp(-tt / 0.18) * np.minimum(1, tt / 0.002)


def efectos(g):
    ev = []
    esc = g["escenas"]
    for k, e in enumerate(esc):
        if k:
            ev.append((e["t"] - 0.12, "whoosh"))
        for gr in e.get("grandes", []):
            ev.append((gr[0], "pop"))
        tp = e["tipo"]
        if tp == "violeta":
            ev.append((e["desde"], "pop"))
        if tp == "escalera":
            if e["paso"] == 0:
                ev += [(e["t"] + 0.15 + k2 * 0.35, "pop") for k2 in range(1, 5)]
            else:
                ev += [(e["t"] + 0.1, "clic"), (e["t"] + 0.6, "ding")]
            if e.get("multitud"):
                ev += [(e["multitud"] + d, "tic") for d in (0, .08, .16, .24, .32, .4)]
        if tp == "objeto":
            ev.append((e["desde"], "pop"))
        if tp == "notas":
            ev += [(it[0], "pop") for it in e["items"] if it[0] < 90]
        if tp == "chat":
            ev += [(m[0], "pop") for m in e["mensajes"]]
            ev.append((e["mensajes"][-1][0], "ding"))
        if tp == "contador":
            ev += [(e["desde"] + i * (e["fin"] - e["desde"]) / (e["hasta"] - 1), "tic") for i in range(e["hasta"])]
            ev.append((e["fin"], "ding"))
        if tp == "barra":
            ev.append((e["desde"] + 1.0, "ding"))
        if tp == "lineas":
            ev += [(x[0], "pop") for x in e["lineas"]]
            ev.append((e["lineas"][-1][0], "ding"))
        if tp == "hoja":
            ev += [(x[0], "clic") for x in e["columnas"]] + [(x[0], "pop") for x in e["filas"]]
        if tp == "margen":
            ev += [(e["precio"][0], "pop"), (e["coste"][0], "clic"), (e["queda"][0], "ding")]
            if e.get("pct"):
                ev.append((e["pct"][0], "pop"))
            ev += [(f[0], "whoosh") for f in e.get("fugas", [])]
        if tp == "ojo":
            ev += [(e["t"] + k2 * 0.22, "tic") for k2 in range(int(8))]
        if tp == "cascada":
            ev += [(e["facturado"][0], "pop"), (e["limpio"][0], "whoosh"), (e["limpio"][0] + 0.3, "ding")]
        if tp == "comenta":
            ev += [(f[0], "pop") for f in e["filas"]] + [(e["comenta"][0], "pop")]
            if e.get("sello"):
                ev.append((e["sello"][0], "ding"))
            if e.get("dm"):
                ev.append((e["dm"], "ding"))
        if tp == "pack":
            ev += [(e["t"] + 0.1, "whoosh"), (e["junta"], "pop"), (e["precio"][0], "ding")]
        if tp == "versus":
            ev += [(e["come"], "whoosh"), (e["crece"], "pop"), (e["crece"] + 0.4, "ding")]
        if tp == "calendario":
            ev += [(e["limite"][0], "clic")] + [(pd[0], "whoosh") for pd in e["pedidos"]] + [(pd[0] + 0.8, "ding" if pd[3] else "pop") for pd in e["pedidos"]]
        if tp == "audiencia":
            ev += [(e["normal"], "whoosh"), (e["prueba"], "whoosh"), (e["funciona"], "ding"), (e["nadie"], "pop")]
        if tp == "semana":
            ev += [(e["prueba"], "pop"), (e["normal"], "pop"), (e["max"], "ding")]
        if tp == "pedidos":
            ev += [(x, "pop") for x in e["pedidos"]] + [(e["pedidos"][-1] + 0.35, "ding")]
            if e.get("envio"):
                ev.append((e["envio"], "whoosh"))
        if tp == "interruptor":
            ev += [(e["t"], "clic")] + ([(e["limite"], "pop")] if e.get("limite") else [])
        if tp == "reto":
            ev += [(e["t"], "pop"), (e["llevo"][0], "whoosh"), (e["llevo"][0] + 0.6, "ding")]
            if e.get("faltan"):
                ev.append((e["faltan"][0], "pop"))
            if e.get("dias"):
                ev.append((e["dias"], "clic"))
        if tp == "tres":
            ev += [(it[0], "pop") for it in e["items"]]
            if e.get("vendida"):
                ev.append((e["vendida"], "ding"))
            if e.get("coste"):
                ev.append((e["coste"], "whoosh"))
            ev += [(f[0], "tic") for f in e.get("filas", [])]
        if tp == "miradas":
            ev += [(g[0], "pop") for g in e["grupos"]] + ([(e["ninguno"], "pop")] if e.get("ninguno") else []) + ([(e["todas"], "ding")] if e.get("todas") else [])
        if tp == "recibo":
            ev += [(x[0], "pop") for x in e["lineas"]] + [(e["total"], "ding")]
        if tp == "lista3":
            ev += [(it[0], "pop") for it in e["items"]]
        if tp == "mg":
            ev.append((e["t"], "whoosh"))
            m = e.get("mg")
            ev += [(x[0], "pop") for x in e.get("palabras", []) + e.get("items", []) + e.get("niveles", []) + e.get("mensajes", [])]
            ev += [(x[2], "whoosh") for x in e.get("cartas", [])] + [(x[3], "pop") for x in e.get("barras", [])]
            for k2 in ("on", "marca", "golpe"):
                if e.get(k2) is not None:
                    ev.append((e[k2], "clic" if k2 == "on" else "pop"))
            if m == "saldo":
                ev.append((e["hasta"], "ding"))
        if tp in ("pregunta",):
            ev.append((e["t"], "ding"))
    return ev


def leer_wav(ruta):
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(ruta), "-f", "s16le", "-ac", "1",
                          "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768


def mezcla(g, dur):
    n = int(dur * SR)
    voz = np.zeros(n)
    v = leer_wav(RAIZ / g["voz"])
    voz[:min(n, len(v))] = v[:n]
    rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2)) if np.any(np.abs(x) > 1e-4) else 1
    voz *= 0.25 / rms(voz)
    if g.get("musica") == "serie":
        mus = musica_serie(dur)
        mus *= 0.25 / rms(mus) * 10 ** (-6 / 20)       # música ~6 dB por debajo de la voz (la referencia: 1-4 dB)
        cortes = g.get("cortes_musica", [])
    else:                                              # música a medida del guion (video/musica_guion.py)
        mus = componer(g, g["_subs"], voz, dur)
        mus *= 0.25 / rms(mus) * 10 ** (-10 / 20)   # más baja: con -7 dB tapaba la voz y sonaba a eco
        cortes = []
    gan = np.ones(n)
    for a, b in cortes:
        i, j = int(a * SR), min(n, int(b * SR))
        gan[i:j] = 0
    k = int(0.03 * SR)
    gan = np.convolve(gan, np.ones(k) / k, mode="same")
    fx = np.zeros(n)
    for t, tipo in efectos(g):
        s = {"whoosh": whoosh(), "ding": ding(), "pop": _toc(780, vol=0.45), "clic": _toc(950, 0.05, 0.35, 0.03),
             "tic": _toc(1650, 0.03, 0.18, 0.015)}[tipo]
        i0 = int(max(0, t) * SR)
        m = min(len(s), n - i0)
        if m > 0:
            fx[i0:i0 + m] += s[:m]
    fin = np.ones(n)
    fo = int(0.4 * SR)
    fin[-fo:] = np.linspace(1, 0, fo)
    return np.tanh((voz + mus * gan * fin + fx * 0.6) * 1.2) * 0.9


def escribir_wav(ruta, mono):
    est = (np.stack([mono, mono], axis=1) * 32767).astype("<i2")
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(est.tobytes())


def main():
    ruta = pathlib.Path(sys.argv[1])
    g = json.loads(ruta.read_text(encoding="utf-8"))
    subs = subtitulos(json.loads((RAIZ / g["palabras"]).read_text(encoding="utf-8")), g.get("corregir"))
    sal = RAIZ / "video/salida/serie"
    sal.mkdir(parents=True, exist_ok=True)
    uso, uso_p = asignar_clips(g)
    pag = sal / f"{g['id']}.html"
    pag.write_text(html(g, subs), encoding="utf-8")
    if "--html" in sys.argv:
        print(pag)
        return
    apuntar_uso(g, uso, uso_p)
    dur = g["fin"]
    mudo = sal / f".{g['id']}-mudo.mp4"
    subprocess.run(["node", str(RAIZ / "video/render.js"), str(pag), str(dur), str(FPS), str(mudo)], check=True)
    audio = sal / f".{g['id']}.wav"
    g["_subs"] = subs
    escribir_wav(audio, mezcla(g, dur))
    final = sal / f"{g['id']}.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(mudo), "-i", str(audio),
                    "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                    "-shortest", "-movflags", "+faststart", str(final)], check=True)
    mudo.unlink()
    audio.unlink()
    print(final)


if __name__ == "__main__":
    main()
