// Subasta del Mac: estado guardado en Vercel Blob (privado) y cobros con PayPal.
// Solo se usa en el servidor.
import { get, put } from "@vercel/blob";
import { SITIOS, MINIMO, SUBIDA } from "./mac";

const ESTADO = "subasta/estado.json";
export const activa = () => Boolean(process.env.BLOB_READ_WRITE_TOKEN && process.env.NEXT_PUBLIC_PAYPAL_CLIENT_ID && process.env.PAYPAL_SECRET);

// Entran todas las marcas menos: las que fomentan el odio y las que la ley no deja anunciar
// en el canal de un menor (apuestas, alcohol, tabaco/vapeo y +18).
const PROHIBIDAS = ["odio", "hate", "nazi", "kkk", "racis", "homofob", "apuesta", "apostar", "bet", "casino", "poker", "slot", "alcohol", "cerveza", "beer", "vodka", "whisky", "ron", "gin", "vino", "wine", "vape", "vaper", "vapeo", "tabaco", "porn", "xxx", "sex", "onlyfans", "adult", "escort", "18+"];
export function prohibida(texto) {
  const t = String(texto).toLowerCase();
  return PROHIBIDAS.some((p) => (p.length <= 3 ? new RegExp(`(^|[^a-z])${p.replace("+", "\\+")}([^a-z]|$)`).test(t) : t.includes(p)));
}

async function leerJSON(ruta) {
  try {
    const r = await get(ruta, { access: "private", useCache: false });
    if (!r || r.statusCode !== 200) return null;
    return { datos: JSON.parse(await new Response(r.stream).text()), etag: r.blob.etag };
  } catch {
    return null;
  }
}
const guardarJSON = (ruta, datos, ifMatch) =>
  put(ruta, JSON.stringify(datos), { access: "private", contentType: "application/json", allowOverwrite: true, addRandomSuffix: false, cacheControlMaxAge: 60, ...(ifMatch ? { ifMatch } : {}) });

export async function leerEstado() {
  if (!process.env.BLOB_READ_WRITE_TOKEN) return { datos: { sitios: {}, historial: [] }, etag: null };
  return (await leerJSON(ESTADO)) || { datos: { sitios: {}, historial: [] }, etag: null };
}
// Escribe el estado sin pisar cambios de otra puja a la vez (reintenta si ha cambiado).
export async function cambiarEstado(fn) {
  for (let i = 0; i < 5; i++) {
    const { datos, etag } = await leerEstado();
    const res = await fn(datos);
    try {
      await guardarJSON(ESTADO, datos, etag || undefined);
      return res;
    } catch (e) {
      if (i === 4) throw e;
    }
  }
}
export const leerPuja = async (id) => (await leerJSON(`subasta/pujas/${id}.json`))?.datos || null;
export const guardarPuja = (p) => guardarJSON(`subasta/pujas/${p.id}.json`, p);
export const minimoDe = (estado, n) => (estado.sitios[n] ? estado.sitios[n].importe + SUBIDA : MINIMO);

// Las marcas escriben «tumarca.com»: sin https:// el navegador lo tomaría como una página de esta web.
export const enlace = (w) => (w ? `https://${String(w).replace(/^https?:\/\//i, "")}` : "");

// Lo que ve la web: el diseño de los sitios + quién los tiene.
export async function cargarSubasta() {
  const { datos } = await leerEstado();
  const sitios = SITIOS.map((s) => {
    const d = datos.sitios[s.n];
    return d ? { ...s, marca: d.marca, puja: d.importe, web: enlace(d.web), logo: d.logo ? `/api/mac/logo/${s.n}?v=${d.id}` : "" } : s;
  });
  return { sitios, historial: datos.historial || [], activa: activa() };
}

// PayPal
const BASE = () => (process.env.PAYPAL_ENV === "live" ? "https://api-m.paypal.com" : "https://api-m.sandbox.paypal.com");
async function token() {
  const r = await fetch(`${BASE()}/v1/oauth2/token`, {
    method: "POST",
    headers: { Authorization: "Basic " + Buffer.from(`${process.env.NEXT_PUBLIC_PAYPAL_CLIENT_ID}:${process.env.PAYPAL_SECRET}`).toString("base64"), "Content-Type": "application/x-www-form-urlencoded" },
    body: "grant_type=client_credentials",
  });
  if (!r.ok) throw new Error("PayPal no responde");
  return (await r.json()).access_token;
}
export async function paypal(ruta, cuerpo, idem) {
  const r = await fetch(`${BASE()}${ruta}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${await token()}`, "Content-Type": "application/json", ...(idem ? { "PayPal-Request-Id": idem } : {}) },
    body: cuerpo ? JSON.stringify(cuerpo) : undefined,
  });
  const datos = await r.json().catch(() => ({}));
  return { ok: r.ok, datos };
}
export const devolver = (captura, motivo) => paypal(`/v2/payments/captures/${captura}/refund`, { note_to_payer: motivo }, `refund-${captura}`);
