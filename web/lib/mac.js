// Serie «Marcas en mi Mac». Cada sitio es una subasta que empieza en 1 €.
// Solo se apuntan pujas YA COBRADAS (las cobra y confirma su padre o su madre).
// La barra suma la puja ganadora de cada sitio. La serie no para hasta llegar a META.
export const META = 1500;
export const DIAS_EXTRA = 7; // al llegar a META la subasta sigue 7 días; lo que pase de META va a una asociación benéfica
export const MINIMO = 1;
export const SUBIDA = 1; // cada puja nueva supera a la anterior en al menos 1 €

// Posición en la tapa en % (x, y, ancho, alto). talla: G, M, P.
// Al ganar un sitio: marca, puja (€), color (fondo de la pegatina), web y logo (ruta en /public, opcional).
export const SITIOS = [
  { n: 1, nombre: "Arriba izquierda", talla: "G", x: 4, y: 5, w: 29, h: 30 },
  { n: 2, nombre: "Arriba centro", talla: "G", x: 35.5, y: 5, w: 29, h: 30 },
  { n: 3, nombre: "Arriba derecha", talla: "G", x: 67, y: 5, w: 29, h: 30 },
  { n: 4, nombre: "Izquierda 1", talla: "P", x: 4, y: 38, w: 14, h: 26 },
  { n: 5, nombre: "Izquierda 2", talla: "P", x: 19.5, y: 38, w: 14, h: 26 },
  { n: 6, nombre: "Derecha 1", talla: "P", x: 66.5, y: 38, w: 14, h: 26 },
  { n: 7, nombre: "Derecha 2", talla: "P", x: 82, y: 38, w: 14, h: 26 },
  { n: 8, nombre: "Abajo izquierda", talla: "M", x: 4, y: 67, w: 29, h: 28 },
  { n: 9, nombre: "Abajo centro", talla: "M", x: 35.5, y: 67, w: 29, h: 28 },
  { n: 10, nombre: "Abajo derecha", talla: "M", x: 67, y: 67, w: 29, h: 28 },
].map((s) => ({ marca: "", puja: 0, color: "#1d1d1f", web: "", logo: "", ...s }));

// Historial de pujas cobradas: { fecha: "2026-12-22", sitio: 2, marca: "…", importe: 5 }
export const HISTORIAL = [];

// La esquina: el comentario con más likes de todos los vídeos de la serie. Tiene el sitio 11 (al lado de la manzana, no se vende) y sale arriba a la izquierda de la web.
// Va ganando ahora (cambiar a mano cuando otro le supere; el anterior pasa a ESQUINA_ANTES)
export const ESQUINA = { texto: "Yo", usuario: "tortugardoramirez1", likes: 1, foto: "/m/sitio11.jpg" };
export const likes = (n) => `${n} ${n === 1 ? "like" : "likes"}`;
export const ESQUINA_ANTES = []; // { usuario, likes, dias }

export const TALLAS = { G: "Grande", M: "Mediano", P: "Pequeño" };
export const recaudado = () => SITIOS.reduce((s, x) => s + (x.puja || 0), 0);
export const eur = (n) => String(Math.round(n * 100) / 100).replace(".", ",").replace(/\B(?=(\d{3})+(?!\d))/g, ".") + "\u00a0€";
