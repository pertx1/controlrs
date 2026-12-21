import { get } from "@vercel/blob";
import { leerEstado } from "../../../../../lib/subasta";

// Enseña el logo de quien tiene el sitio (los logos se guardan en privado).
export async function GET(_req, { params }) {
  const { n } = await params;
  const { datos } = await leerEstado();
  const ruta = datos.sitios[Number(n)]?.logo;
  if (!ruta) return new Response("No hay logo", { status: 404 });
  const r = await get(ruta, { access: "private" });
  if (!r || r.statusCode !== 200) return new Response("No hay logo", { status: 404 });
  return new Response(r.stream, { headers: { "Content-Type": r.blob.contentType, "Cache-Control": "public, max-age=300", "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'", "X-Content-Type-Options": "nosniff" } });
}
