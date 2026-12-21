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
      <p className="bm-toca">Toca cualquier sitio para pujar.</p>
      {s && <Puja s={s} cerrar={() => setSel(null)} />}
    </>
  );
}

// Ventana de puja. Todavía no cobra: prepara el mensaje y abre Instagram. Cuando estén los pagos, el botón irá al cobro.
function Puja({ s, cerrar }) {
  const minimo = s.puja ? s.puja + SUBIDA : MINIMO;
  const [importe, setImporte] = useState(minimo);
  const [web, setWeb] = useState("");
  const [email, setEmail] = useState("");
  const [logo, setLogo] = useState("");
  const [copiado, setCopiado] = useState(false);
  useEffect(() => {
    const esc = (e) => e.key === "Escape" && cerrar();
    window.addEventListener("keydown", esc);
    return () => window.removeEventListener("keydown", esc);
  }, [cerrar]);
  const valida = importe >= minimo && web.trim() && /.+@.+\..+/.test(email);
  const nombre = web.trim().replace(/^https?:\/\//, "").replace(/\/.*$/, "");
  const pujar = async () => {
    const texto = `Puja · Sitio ${s.n} (${s.nombre}) · ${eur(importe)} · Web: ${web.trim()} · Email: ${email.trim()}`;
    try { await navigator.clipboard.writeText(texto); setCopiado(true); } catch {}
    window.open(SITIO.instagram, "_blank", "noopener");
  };
  return (
    <div className="bm-modal-fondo" onClick={cerrar}>
      <div className="bm-modal" role="dialog" aria-modal="true" aria-labelledby="puja-titulo" onClick={(e) => e.stopPropagation()}>
        <button type="button" className="bm-cerrar" onClick={cerrar} aria-label="Cerrar">×</button>
        <h3 id="puja-titulo">Sitio {s.n} · {s.nombre}</h3>
        <p className="bm-sub">Pegatina {TALLAS[s.talla].toLowerCase()} · sale en todos los vídeos de la serie</p>
        <p className="bm-actual">{s.marca ? <>Ahora lo tiene <b>{s.marca}</b> con <b>{eur(s.puja)}</b></> : <>Libre · desde <b>{eur(MINIMO)}</b></>}</p>

        <label className="bm-campo bm-campo-importe">
          <span>Tu puja</span>
          <div className="bm-importe">
            <input type="number" inputMode="decimal" min={minimo} step="1" value={importe} onChange={(e) => setImporte(Number(e.target.value))} />
            <b>€</b>
          </div>
          <small>Mínimo {eur(minimo)}</small>
        </label>
        <div className="bm-dos">
          <label className="bm-campo"><span>Web</span><input autoFocus placeholder="tumarca.com" value={web} onChange={(e) => setWeb(e.target.value)} /></label>
          <label className="bm-campo"><span>Email</span><input type="email" placeholder="tu@tumarca.com" value={email} onChange={(e) => setEmail(e.target.value)} /></label>
        </div>

        <span className="bm-etiqueta">En la pegatina</span>
        <div className="bm-pegatina">
          {logo ? <img src={logo} alt="Tu logo" /> : nombre ? <b>{nombre}</b> : <span>Aquí sale el logo y el nombre de tu marca.</span>}
        </div>
        <label className="bm-subir">
          Subir mi logo
          <input type="file" accept="image/*" hidden onChange={(e) => { const f = e.target.files?.[0]; if (f) setLogo(URL.createObjectURL(f)); }} />
        </label>

        <div className="bm-pie">
          <button type="button" className="bm-pujar" disabled={!valida} onClick={pujar}>Pujar {eur(Math.max(importe || 0, 0))}</button>
          <p>{copiado ? "Puja copiada. Pégala en un mensaje a @pertx.lab y mándame tu logo." : "De momento la puja se confirma por mensaje en Instagram. No pagas nada hasta que lo confirmemos."}</p>
          <p className="bm-prohibido">No acepto apuestas, alcohol, vapeadores, cripto ni +18.</p>
        </div>
      </div>
    </div>
  );
}
