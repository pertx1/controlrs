"use client";
import { useEffect, useRef, useState } from "react";
import { SITIOS as BASE, ESQUINA, TALLAS, MINIMO, SUBIDA, eur } from "../lib/mac";
import { SITIO } from "../lib/config";

export default function Mac({ sitios: SITIOS = BASE, pagos = "" }) {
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
            <a className="sitio-once" href="#esquina" aria-label={`Sitio 11, no se vende: ${ESQUINA.usuario ? `@${ESQUINA.usuario}` : "para el comentario con más likes"}`}>
              {ESQUINA.foto ? <img src={ESQUINA.foto} alt="" /> : "TÚ"}
            </a>
          </div>
        </div>
      </div>
      <p className="bm-toca">Toca cualquier sitio para pujar.</p>
      {s && <Puja s={s} pagos={pagos} cerrar={() => setSel(null)} />}
    </>
  );
}

// Ventana de puja. Con PayPal activado cobra al momento y el sitio es tuyo (aprobación automática).
// Si PayPal aún no está activado, prepara el mensaje y abre Instagram.
function Puja({ s, pagos, cerrar }) {
  const minimo = s.puja ? s.puja + SUBIDA : MINIMO;
  const [importe, setImporte] = useState(minimo);
  const [web, setWeb] = useState("");
  const [email, setEmail] = useState("");
  const [archivo, setArchivo] = useState(null);
  const [logo, setLogo] = useState("");
  const [aviso, setAviso] = useState("");
  const [hecho, setHecho] = useState("");
  const botones = useRef(null);
  const datos = useRef({});
  useEffect(() => {
    const esc = (e) => e.key === "Escape" && cerrar();
    window.addEventListener("keydown", esc);
    return () => window.removeEventListener("keydown", esc);
  }, [cerrar]);
  const valida = importe >= minimo && /^[a-z0-9-]+(\.[a-z0-9-]+)+/i.test(web.trim().replace(/^https?:\/\//i, "")) && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim());
  datos.current = { importe, web, email, archivo };
  const nombre = web.trim().replace(/^https?:\/\//, "").replace(/^www\./, "").replace(/\/.*$/, "");

  // Botones de PayPal (tarjeta o PayPal)
  useEffect(() => {
    if (!pagos || !valida || hecho || !botones.current) return;
    let vivo = true;
    const pintar = () => {
      if (!vivo || !window.paypal || !botones.current) return;
      botones.current.innerHTML = "";
      window.paypal.Buttons({
        style: { shape: "pill", label: "pay", height: 48 },
        createOrder: async () => {
          setAviso("");
          const d = datos.current;
          const f = new FormData();
          f.set("sitio", String(s.n)); f.set("importe", String(d.importe)); f.set("web", d.web.trim()); f.set("email", d.email.trim());
          if (d.archivo) f.set("logo", d.archivo);
          const r = await fetch("/api/mac/orden", { method: "POST", body: f });
          const j = await r.json().catch(() => ({}));
          if (!r.ok) { setAviso(j.error || "No se ha podido crear el pago."); throw new Error(j.error); }
          return j.id;
        },
        onApprove: async ({ orderID }) => {
          const r = await fetch("/api/mac/capturar", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ orderID }) });
          const j = await r.json().catch(() => ({}));
          if (!r.ok) { setAviso(j.error || "El pago no se ha completado."); return; }
          setHecho(j.mensaje || "¡Sitio tuyo!");
          setTimeout(() => window.location.reload(), 2500);
        },
        onError: () => setAviso((a) => a || "Algo ha fallado con el pago. No se te ha cobrado."),
      }).render(botones.current);
    };
    if (window.paypal) pintar();
    else {
      let sc = document.getElementById("paypal-sdk");
      if (!sc) {
        sc = document.createElement("script");
        sc.id = "paypal-sdk";
        sc.src = `https://www.paypal.com/sdk/js?client-id=${encodeURIComponent(pagos)}&currency=EUR&intent=capture&components=buttons&enable-funding=card&locale=es_ES`;
        document.head.appendChild(sc);
      }
      sc.addEventListener("load", pintar);
    }
    return () => { vivo = false; };
  }, [pagos, valida, hecho, s.n]);

  const porInstagram = async () => {
    const texto = `Puja · Sitio ${s.n} (${s.nombre}) · ${eur(importe)} · Web: ${web.trim()} · Email: ${email.trim()}`;
    try { await navigator.clipboard.writeText(texto); setAviso("Puja copiada. Pégala en un mensaje a @pertx.lab y mándame tu logo."); } catch {}
    window.open(SITIO.instagram, "_blank", "noopener");
  };
  return (
    <div className="bm-modal-fondo" onClick={cerrar}>
      <div className="bm-modal" role="dialog" aria-modal="true" aria-labelledby="puja-titulo" onClick={(e) => e.stopPropagation()}>
        <button type="button" className="bm-cerrar" onClick={cerrar} aria-label="Cerrar">×</button>
        <h3 id="puja-titulo">Sitio {s.n} · {s.nombre}</h3>
        <p className="bm-lema">Pegatina {{ G: "grande", M: "mediana", P: "pequeña" }[s.talla]} · sale en todos los vídeos de la serie</p>
        <p className="bm-actual">{s.marca ? <>Ahora lo tiene <b>{s.marca}</b> con <b>{eur(s.puja)}</b></> : <>Libre · desde <b>{eur(MINIMO)}</b></>}</p>

        {hecho ? (
          <p className="bm-hecho">{hecho}</p>
        ) : (
          <>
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
              {archivo ? "Cambiar logo" : "Subir mi logo"}
              <input type="file" accept="image/png,image/jpeg,image/webp,image/svg+xml" hidden onChange={(e) => { const f = e.target.files?.[0]; if (f) { setArchivo(f); setLogo(URL.createObjectURL(f)); } }} />
            </label>

            <div className="bm-pie">
              {pagos ? (
                valida ? <div ref={botones} className="bm-paypal" /> : <button type="button" className="bm-pujar" disabled>Pujar {eur(Math.max(importe || 0, 0))}</button>
              ) : (
                <button type="button" className="bm-pujar" disabled={!valida} onClick={porInstagram}>Pujar {eur(Math.max(importe || 0, 0))}</button>
              )}
              {aviso && <p className="bm-error">{aviso}</p>}
              <p>{pagos ? "Pagas con tarjeta o PayPal y el sitio es tuyo al momento. Si otra marca puja más, te devolvemos el dinero solo." : "De momento la puja se confirma por mensaje en Instagram. No pagas nada hasta que lo confirmemos."}</p>
              <p className="bm-prohibido">Entran todas las marcas menos las que fomentan el odio y las que la ley no deja anunciar a un menor (apuestas, alcohol, tabaco/vapeo y +18). Si una pegatina no cumple, se quita y se devuelve el dinero.</p>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
