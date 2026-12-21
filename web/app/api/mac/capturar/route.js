import { NextResponse } from "next/server";
import { eur, META } from "../../../../lib/mac";
import { activa, leerPuja, guardarPuja, cambiarEstado, minimoDe, paypal, devolver } from "../../../../lib/subasta";

// Cobra la puja y, si sigue siendo la más alta, se queda el sitio al momento (aprobación automática).
// A la marca que pierde el sitio se le devuelve su dinero sola.
export async function POST(req) {
  if (!activa()) return NextResponse.json({ error: "Los pagos aún no están activados." }, { status: 503 });
  const { orderID } = await req.json().catch(() => ({}));
  const p = orderID && (await leerPuja(orderID));
  if (!p) return NextResponse.json({ error: "No encuentro esa puja" }, { status: 404 });
  if (p.estado !== "creada") return NextResponse.json({ ok: p.estado === "pagada" });

  const { ok, datos } = await paypal(`/v2/checkout/orders/${orderID}/capture`, null, `capture-${orderID}`);
  const cap = datos?.purchase_units?.[0]?.payments?.captures?.[0];
  if (!ok || datos.status !== "COMPLETED" || cap?.status !== "COMPLETED" || Number(cap.amount?.value) !== p.importe || cap.amount?.currency_code !== "EUR") {
    return NextResponse.json({ error: "El pago no se ha completado." }, { status: 402 });
  }
  p.captura = cap.id;
  p.pagada = new Date().toISOString();

  const anterior = await cambiarEstado((e) => {
    if (p.importe < minimoDe(e, p.sitio)) return { perdida: true };
    const antes = e.sitios[p.sitio] || null;
    e.sitios[p.sitio] = { sitio: p.sitio, id: p.id, marca: p.marca, web: p.web, importe: p.importe, logo: p.logo, captura: p.captura, fecha: p.pagada };
    const total = Object.values(e.sitios).reduce((t, x) => t + x.importe, 0);
    if (total >= META && !e.metaFecha) e.metaFecha = p.pagada;
    e.historial = [{ fecha: p.pagada.slice(0, 10), sitio: p.sitio, marca: p.marca, importe: p.importe }, ...(e.historial || [])].slice(0, 500);
    return { antes };
  });

  if (anterior.perdida) {
    // Alguien ha pujado más justo a la vez: se devuelve.
    await devolver(p.captura, "Otra marca ha pujado más por este sitio. Te devolvemos el dinero.");
    p.estado = "devuelta";
    await guardarPuja(p);
    return NextResponse.json({ error: "Otra marca ha pujado más justo ahora. Te hemos devuelto el dinero." }, { status: 409 });
  }
  p.estado = "pagada";
  await guardarPuja(p);
  if (anterior.antes?.captura) {
    await devolver(anterior.antes.captura, `Otra marca ha pujado más por el sitio ${p.sitio}. Te devolvemos el dinero.`);
    const vieja = await leerPuja(anterior.antes.id);
    if (vieja) { vieja.estado = "superada"; await guardarPuja(vieja); }
  }
  return NextResponse.json({ ok: true, mensaje: `¡Sitio ${p.sitio} tuyo por ${eur(p.importe)}!` });
}
