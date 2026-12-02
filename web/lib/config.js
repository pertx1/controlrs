// Datos de la web en un solo sitio. Lo que es secreto va en variables de entorno (ver .env.example).
export const SITIO = {
  nombre: "Pertx",
  frase: "Construyo negocios desde 0: ropa, reventa y apps con IA. Todos los números, sin humo.",
  url: "https://pertx-prueba.vercel.app",
  tiktok: "https://www.tiktok.com/@pertx.lab",
  instagram: "https://www.instagram.com/pertx.lab",
};

export const DATOS = [
  { cifra: "5.000 €", texto: "facturados con mi marca de ropa" },
  { cifra: "2.700 €", texto: "limpios en 3 meses" },
  { cifra: "50–60 %", texto: "de margen por prenda" },
];

export const GUMROAD_URL = process.env.NEXT_PUBLIC_GUMROAD_URL || "";          // pack de 9 €
export const GUMROAD_GUIA_URL = process.env.NEXT_PUBLIC_GUMROAD_GUIA_URL || ""; // guía de 19 €

export const TITULAR = {
  nombre: process.env.NEXT_PUBLIC_TITULAR_NOMBRE || "[NOMBRE DEL TITULAR]",
  nif: process.env.NEXT_PUBLIC_TITULAR_NIF || "[NIF]",
  email: process.env.NEXT_PUBLIC_TITULAR_EMAIL || "[EMAIL DE CONTACTO]",
};

// Webs para negocios (02/12/2026): precio por tramos. Se venden por mensaje, no desde el contenido de Pertx.
export const TRAMOS = [
  { quien: "Clientes 1 a 3", precio: 49, nota: "a cambio de enseñarla y una opinión" },
  { quien: "Clientes 4 a 10", precio: 99 },
  { quien: "Desde el 11", precio: 149 },
];
export const SERVICIOS = [
  { nombre: "Web para tu negocio", precio: 49, antes: 149, plazo: "2–3 días", texto: "Una página que se ve bien en el móvil: botón de WhatsApp o llamada, mapa, horario y fotos. Te la enseño hecha antes de pagar nada." },
  { nombre: "Mantenimiento", precio: 9, antes: 25, plazo: "al mes", texto: "Dominio, que todo siga funcionando y cambios pequeños cada mes." },
];
