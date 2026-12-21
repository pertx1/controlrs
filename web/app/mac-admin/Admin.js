"use client";
import { useState } from "react";
import { eur } from "../../lib/mac";

// Panel privado: ver quién tiene cada sitio y quitar una pegatina que no cumple (devuelve el dinero solo).
export default function Admin() {
  const [clave, setClave] = useState("");
  const [datos, setDatos] = useState(null);
  const [aviso, setAviso] = useState("");
  const pedir = async (cuerpo) => {
    const r = await fetch("/api/mac/quitar", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ clave, ...cuerpo }) });
    return [r.ok, await r.json().catch(() => ({}))];
  };
  const ver = async () => { const [ok, j] = await pedir({ ver: true }); if (ok) { setDatos(j); setAviso(""); } else setAviso(j.error || "Error"); };
  const quitar = async (n) => {
    if (!confirm(`¿Quitar el sitio ${n} y devolver el dinero?`)) return;
    const [ok, j] = await pedir({ sitio: n });
    setAviso(ok ? (j.devuelto ? `Sitio ${n} quitado y dinero devuelto.` : `Sitio ${n} quitado, pero la devolución ha fallado: hazla desde PayPal.`) : j.error);
    ver();
  };
  return (
    <main className="bm-admin">
      <h1 style={{ fontSize: 28 }}>Panel del Mac</h1>
      {!datos ? (
        <form onSubmit={(e) => { e.preventDefault(); ver(); }} style={{ display: "grid", gap: 10 }}>
          <input type="password" placeholder="Clave" value={clave} onChange={(e) => setClave(e.target.value)} />
          <button className="bm-boton" type="submit">Entrar</button>
        </form>
      ) : (
        <>
          <p>{datos.sitios.length} sitios con marca · {eur(datos.sitios.reduce((t, s) => t + s.importe, 0))}</p>
          <ul style={{ listStyle: "none", padding: 0 }}>
            {datos.sitios.map((s) => (
              <li key={s.sitio}>
                <span><b>Sitio {s.sitio}</b> · {s.marca} · {eur(s.importe)}<br /><small>{s.email} · {s.fecha?.slice(0, 10)}</small></span>
                {s.logo && <img src={`/api/mac/logo/${s.sitio}?v=${s.id}`} alt="" />}
                <button type="button" className="bm-boton" style={{ background: "#c4271c" }} onClick={() => quitar(s.sitio)}>Quitar y devolver</button>
              </li>
            ))}
          </ul>
        </>
      )}
      {aviso && <p>{aviso}</p>}
    </main>
  );
}
