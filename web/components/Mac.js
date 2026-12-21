"use client";
import { useState } from "react";
import { SITIOS, TALLAS, MINIMO, SUBIDA, eur } from "../lib/mac";
import { SITIO } from "../lib/config";

export default function Mac() {
  const [sel, setSel] = useState(null);
  const s = SITIOS.find((x) => x.n === sel);
  return (
    <>
      <div className="escena">
        <div className="portatil">
          <div className="tapa">
            <div className="tapa-cara">
              <svg className="manzana" viewBox="0 0 100 110" aria-hidden="true">
                <path d="M58 6c-7 2-12 9-11 17 8 0 14-8 11-17z" />
                <path d="M50 30c-6-4-14-6-22-4C14 30 6 44 8 62c2 20 14 42 28 44 6 1 9-2 14-2s8 3 14 2c14-2 26-24 28-44 2-18-6-32-20-36-8-2-16 0-22 4z" />
              </svg>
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
            <div className="tapa-pantalla" />
            <div className="canto-der" />
          </div>
          <div className="base"><div className="base-arriba" /></div>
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
