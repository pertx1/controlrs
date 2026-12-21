"use client";
import { useState } from "react";
import { SITIOS, TALLAS, MINIMO, SUBIDA, COMENTARIO } from "../lib/mac";
import { SITIO } from "../lib/config";

const eur = (n) => String(n).replace(".", ",") + "\u00a0€";

export default function Mac() {
  const [sel, setSel] = useState(null);
  const s = SITIOS.find((x) => x.n === sel);
  const siguiente = s ? (s.puja ? s.puja + SUBIDA : MINIMO) : 0;
  return (
    <>
      <div className="escena">
        <div className="portatil">
          <div className="tapa">
            <div className="tapa-cara">
              {SITIOS.map((x) => (
                <button
                  key={x.n}
                  type="button"
                  className={`sitio${x.marca ? " ocupado" : ""}${x.comentario ? " sitio-comentario" : ""}${sel === x.n ? " activo" : ""}`}
                  style={{ left: `${x.x}%`, top: `${x.y}%`, width: `${x.w}%`, height: `${x.h}%`, "--c": x.color || "#d4ff3a" }}
                  onClick={() => setSel(sel === x.n ? null : x.n)}
                  aria-label={x.comentario ? "Sitio 11: comentario ganador" : `Sitio ${x.n}, ${TALLAS[x.talla]}: ${x.marca ? `${x.marca}, ${x.puja} €` : "libre"}`}
                >
                  {x.comentario ? (
                    <span>💬</span>
                  ) : x.marca ? (
                    <span>{x.marca}<small>{eur(x.puja)}</small></span>
                  ) : (
                    <span><i>{x.n}</i><small>{eur(MINIMO)}</small></span>
                  )}
                </button>
              ))}
            </div>
            <div className="tapa-pantalla" />
            <div className="canto canto-arriba" />
            <div className="canto canto-izq" />
            <div className="canto canto-der" />
          </div>
          <div className="base">
            <div className="base-arriba" />
          </div>
        </div>
      </div>
      <p className="toca">Toca un sitio del Mac para ver cómo pujar</p>

      {s && (
        <div className="mp-card ficha" role="status">
          {s.comentario ? (
            <>
              <h2>Sitio 11 · el comentario ganador</h2>
              <p>{COMENTARIO.texto ? `«${COMENTARIO.texto}» — @${COMENTARIO.usuario}` : "Este no se compra: se lo queda el comentario con más likes de todos los vídeos de la serie."}</p>
            </>
          ) : (
            <>
              <h2>Sitio {s.n} · {TALLAS[s.talla]}</h2>
              <p>{s.marca ? <>Ahora lo tiene <b>{s.marca}</b> con <b>{eur(s.puja)}</b>.</> : "Libre. Nadie ha pujado todavía."}</p>
              <p className="ficha-puja">Puja mínima: <b>{eur(siguiente)}</b></p>
              <a className="mp-boton" href={SITIO.instagram} rel="noopener">Pujar por Instagram</a>
            </>
          )}
        </div>
      )}
    </>
  );
}
