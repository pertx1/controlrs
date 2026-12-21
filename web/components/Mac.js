import { META, PUJAS, COMENTARIO } from "../lib/mac";

// Treemap «squarified»: reparte el rectángulo del Mac en proporción a cada importe
function repartir(items, x, y, w, h) {
  const out = [];
  let resto = items.slice();
  while (resto.length) {
    const total = resto.reduce((s, i) => s + i.v, 0);
    const corto = Math.min(w, h);
    let fila = [];
    let peor = Infinity;
    for (const it of resto) {
      const prueba = [...fila, it];
      const suma = prueba.reduce((s, i) => s + i.v, 0);
      const area = (suma / total) * w * h;
      const lado = area / corto;
      const p = Math.max(...prueba.map((i) => {
        const a = (i.v / suma) * lado * corto / lado;
        return Math.max(lado / a, a / lado);
      }));
      if (p > peor) break;
      peor = p;
      fila = prueba;
    }
    const suma = fila.reduce((s, i) => s + i.v, 0);
    const frac = suma / total;
    if (w >= h) {
      const fw = w * frac;
      let yy = y;
      for (const i of fila) { const fh = h * (i.v / suma); out.push({ ...i, x, y: yy, w: fw, h: fh }); yy += fh; }
      x += fw; w -= fw;
    } else {
      const fh = h * frac;
      let xx = x;
      for (const i of fila) { const fw = w * (i.v / suma); out.push({ ...i, x: xx, y, w: fw, h: fh }); xx += fw; }
      y += fh; h -= fh;
    }
    resto = resto.slice(fila.length);
  }
  return out;
}

export default function Mac() {
  const pujas = PUJAS.filter((p) => p.importe > 0).sort((a, b) => b.importe - a.importe);
  const recaudado = pujas.reduce((s, p) => s + p.importe, 0);
  const libre = Math.max(META - recaudado, 0);
  const items = [
    ...pujas.map((p) => ({ v: p.importe, tipo: "marca", ...p })),
    { v: META * 0.03, tipo: "comentario" },
    ...(libre > 0 ? [{ v: libre, tipo: "libre" }] : []),
  ];
  const zonas = repartir(items, 0, 0, 100, 100);
  return (
    <div className="mac" role="img" aria-label={`Mac con ${pujas.length} marcas. ${recaudado} € de ${META} €.`}>
      <div className="mac-tapa">
        {zonas.map((z, i) => (
          <div
            key={i}
            className={`zona zona-${z.tipo}`}
            style={{ left: `${z.x}%`, top: `${z.y}%`, width: `${z.w}%`, height: `${z.h}%`, background: z.tipo === "marca" ? z.color || "var(--violeta)" : undefined }}
          >
            {z.tipo === "marca" && <span>{z.marca}<small>{z.importe} €</small></span>}
            {z.tipo === "comentario" && <span>{COMENTARIO.texto ? `«${COMENTARIO.texto}»` : "💬 tu comentario"}</span>}
            {z.tipo === "libre" && <span>libre<small>desde 1 €</small></span>}
          </div>
        ))}
      </div>
      <div className="mac-base" aria-hidden="true" />
    </div>
  );
}
