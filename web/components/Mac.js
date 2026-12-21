"use client";
import { useEffect, useRef, useState } from "react";
import { SITIOS, TALLAS, MINIMO, SUBIDA, eur } from "../lib/mac";
import { SITIO } from "../lib/config";

export default function Mac() {
  const [sel, setSel] = useState(null);
  const s = SITIOS.find((x) => x.n === sel);
  // La foto mide 1536x1024; los sitios se dibujan en ese tamaño y se escalan al ancho real.
  const caja = useRef(null);
  const [k, setK] = useState(0.5);
  useEffect(() => {
    const el = caja.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setK(el.clientWidth / 1536));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);
  return (
    <>
      <div className="mac-foto" ref={caja} style={{ "--k": k }}>
        <img className="mac-img" src="/mac.webp" alt="Mi Mac por detrás, con los 10 sitios para marcas" width="1536" height="1024" />
        <div className="mac-lienzo">
          <div className="mac-tapa">
            {SITIOS.map((x) => (
              <button
                key={x.n}
                type="button"
                className={`sitio${x.marca ? " ocupado" : ""}${sel === x.n ? " activo" : ""}`}
                style={{ left: `${x.x}%`, top: `${x.y}%`, width: `${x.w}%`, height: `${x.h}%` }}
                onClick={() => setSel(sel === x.n ? null : x.n)}
                aria-label={`Sitio ${x.n}, ${TALLAS[x.talla]}: ${x.marca ? `${x.marca}, ${eur(x.puja)}` : "libre, desde 1 €"}`}
              >
                {x.marca ? (
                  <>
                    <span className="pega" style={{ background: x.logo ? "transparent" : x.color }}>
                      {x.logo ? <img src={x.logo} alt={x.marca} /> : x.marca}
                    </span>
                    <span className="sp-precio">{eur(x.puja)}</span>
                    <span className="sp-pujar">Pujar · {eur(x.puja + SUBIDA)}</span>
                  </>
                ) : (
                  <>
                    <span className="num">{x.n}</span>
                    <span className="sp-precio">{eur(MINIMO)}</span>
                    <span className="sp-pujar">Pujar · {eur(MINIMO)}</span>
                  </>
                )}
              </button>
            ))}
          </div>
        </div>
      </div>
      <p className="bm-toca">{s ? "\u00a0" : "Toca cualquier sitio para pujar."}</p>
      {s && (
        <div className="bm-ficha" role="status">
          <h3>Sitio {s.n} · {s.nombre}</h3>
          <p>{TALLAS[s.talla]}. {s.marca ? <>Ahora lo tiene <b>{s.marca}</b> con <b>{eur(s.puja)}</b>.</> : "Libre: nadie ha pujado todavía."}</p>
          <p>Para quedártelo: <b>{eur(s.puja ? s.puja + SUBIDA : MINIMO)}</b> o más.</p>
          <a className="bm-boton" href={SITIO.instagram} rel="noopener">Pujar por Instagram</a>
        </div>
      )}
    </>
  );
}
