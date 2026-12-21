import { NextResponse } from "next/server";
import { put } from "@vercel/blob";
import { SITIOS, DIAS_EXTRA, eur } from "../../../../lib/mac";
import { activa, leerEstado, minimoDe, prohibida, guardarPuja, paypal } from "../../../../lib/subasta";

// Crea la orden de PayPal para una puja. Todavía no cobra: cobra al confirmar (capturar).
export async function POST(req) {
  if (!activa()) return NextResponse.json({ error: "Los pagos aún no están activados." }, { status: 503 });
  let f;
  try { f = await req.formData(); } catch { return NextResponse.json({ error: "Datos no válidos" }, { status: 400 }); }
  const n = Number(f.get("sitio"));
  const importe = Math.round(Number(f.get("importe")) * 100) / 100;
  const web = String(f.get("web") || "").trim().slice(0, 80);
  const email = String(f.get("email") || "").trim().slice(0, 120);
  const logo = f.get("logo");
  const sitio = SITIOS.find((s) => s.n === n);
  if (!sitio) return NextResponse.json({ error: "Ese sitio no existe" }, { status: 400 });
  if (!/^[a-z0-9-]+(\.[a-z0-9-]+)+(\/\S*)?$/i.test(web.replace(/^https?:\/\//i, ""))) return NextResponse.json({ error: "Pon la web de tu marca, por ejemplo tumarca.com" }, { status: 400 });
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return NextResponse.json({ error: "Ese email no parece válido" }, { status: 400 });
  if (prohibida(web)) return NextResponse.json({ error: "Esa marca no puede entrar: odio, apuestas, alcohol, tabaco/vapeo o +18." }, { status: 400 });
  if (!(importe > 0) || importe > 10000) return NextResponse.json({ error: "Importe no válido" }, { status: 400 });
  const { datos } = await leerEstado();
  if (datos.metaFecha && Date.now() > new Date(datos.metaFecha).getTime() + DIAS_EXTRA * 864e5) return NextResponse.json({ error: "La subasta ya se ha cerrado. ¡Gracias!" }, { status: 410 });
  const minimo = minimoDe(datos, n);
  if (importe < minimo) return NextResponse.json({ error: `La puja mínima ahora es ${eur(minimo)}` }, { status: 409 });

  const marca = web.replace(/^https?:\/\//i, "").replace(/^www\./i, "").replace(/\/.*$/, "");
  const { ok, datos: orden } = await paypal("/v2/checkout/orders", {
    intent: "CAPTURE",
    purchase_units: [{ custom_id: `sitio-${n}`, description: `Pegatina en el Mac · Sitio ${n}`, amount: { currency_code: "EUR", value: importe.toFixed(2) } }],
    payment_source: { paypal: { experience_context: { brand_name: "Marcas en mi Mac", shipping_preference: "NO_SHIPPING", user_action: "PAY_NOW", locale: "es-ES" } } },
  });
  if (!ok || !orden.id) return NextResponse.json({ error: "No se ha podido crear el pago. Inténtalo otra vez." }, { status: 502 });

  let rutaLogo = "";
  if (logo && typeof logo === "object" && logo.size > 0) {
    if (!/^image\/(png|jpe?g|webp|svg\+xml|gif)$/.test(logo.type) || logo.size > 3 * 1024 * 1024) return NextResponse.json({ error: "El logo tiene que ser una imagen de menos de 3 MB" }, { status: 400 });
    const ext = logo.type.split("/")[1].replace("svg+xml", "svg").replace("jpeg", "jpg");
    rutaLogo = (await put(`subasta/logos/${orden.id}.${ext}`, logo, { access: "private", contentType: logo.type, addRandomSuffix: false })).pathname;
  }
  await guardarPuja({ id: orden.id, sitio: n, importe, web, marca, email, logo: rutaLogo, estado: "creada", creada: new Date().toISOString() });
  return NextResponse.json({ id: orden.id });
}
