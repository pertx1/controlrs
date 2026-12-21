// Serie «Marcas en mi Mac». Cada sitio es una subasta que empieza en 1 €.
// Solo se apuntan pujas YA COBRADAS (las cobra y confirma su padre o su madre).
// La barra suma la puja ganadora de cada sitio. La serie no para hasta llegar a META.
export const META = 1500;
export const MINIMO = 1;
export const SUBIDA = 1; // cada puja nueva tiene que superar la anterior en al menos 1 €

// Posición en la tapa en % (x, y, ancho, alto). talla: G (grande), M (mediano), P (pequeño).
// Cuando alguien gana un sitio: rellena marca, puja (€), color y, si quiere, web.
export const SITIOS = [
  { n: 1, talla: "G", x: 4, y: 6, w: 44, h: 30 },
  { n: 2, talla: "G", x: 52, y: 6, w: 44, h: 30 },
  { n: 3, talla: "M", x: 4, y: 40, w: 29, h: 24 },
  { n: 4, talla: "M", x: 35.5, y: 40, w: 29, h: 24 },
  { n: 5, talla: "M", x: 67, y: 40, w: 29, h: 24 },
  { n: 6, talla: "P", x: 4, y: 68, w: 14, h: 26 },
  { n: 7, talla: "P", x: 20.4, y: 68, w: 14, h: 26 },
  { n: 8, talla: "P", x: 36.8, y: 68, w: 14, h: 26 },
  { n: 9, talla: "P", x: 53.2, y: 68, w: 14, h: 26 },
  { n: 10, talla: "P", x: 69.6, y: 68, w: 14, h: 26 },
  { n: 11, talla: "P", x: 86, y: 68, w: 10, h: 26, comentario: true },
].map((s) => ({ marca: "", puja: 0, color: "", web: "", ...s }));

// Texto y usuario del comentario con más likes (va en el sitio 11; no cuenta en la barra)
export const COMENTARIO = { texto: "", usuario: "" };

export const TALLAS = { G: "Grande", M: "Mediano", P: "Pequeño" };
export const recaudado = () => SITIOS.reduce((s, x) => s + (x.comentario ? 0 : x.puja || 0), 0);
