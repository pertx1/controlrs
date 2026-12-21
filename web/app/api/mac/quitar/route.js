import { NextResponse } from "next/server";
import { timingSafeEqual } from "node:crypto";
import { leerEstado, cambiarEstado, leerPuja, guardarPuja, devolver } from "../../../../lib/subasta";

const okClave = (c) => {
  const k = process.env.MAC_ADMIN_TOKEN || "";
  const a = Buffer.from(String(c || "")), b = Buffer.from(k);
  return k.length >= 12 && a.length === b.length && timingSafeEqual(a, b);
};

// Panel: ver quién tiene cada sitio y quitar una marca (se le devuelve el dinero).
export async function POST(req) {
  const { clave, sitio, ver } = await req.json().catch(() => ({}));
  if (!okClave(clave)) return NextResponse.json({ error: "Clave incorrecta" }, { status: 401 });
  if (ver) {
    const { datos } = await leerEstado();
    const lista = await Promise.all(Object.values(datos.sitios).map(async (s) => ({ ...s, email: (await leerPuja(s.id))?.email || "" })));
    return NextResponse.json({ sitios: lista.sort((a, b) => a.sitio - b.sitio), historial: datos.historial || [] });
  }
  const n = Number(sitio);
  const quitado = await cambiarEstado((e) => { const s = e.sitios[n]; delete e.sitios[n]; return s; });
  if (!quitado) return NextResponse.json({ error: "Ese sitio ya está libre" }, { status: 404 });
  const r = quitado.captura ? await devolver(quitado.captura, "Tu pegatina no cumple las normas. Te devolvemos el dinero.") : { ok: true };
  const p = await leerPuja(quitado.id);
  if (p) { p.estado = "quitada"; await guardarPuja(p); }
  return NextResponse.json({ ok: true, devuelto: r.ok });
}
