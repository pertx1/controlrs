import Link from "next/link";
import { DATOS, SITIO } from "../lib/config";

const ENLACES = [
  { href: "/regalo", icono: "01", titulo: "Gratis: mi prompt para hacer una web", texto: "El que uso con la IA. Cópialo y pégalo.", destacado: true },
  { href: "/guia", icono: "02", titulo: "Pack: tu web y tu tienda con IA\u00a0·\u00a09\u00a0€", texto: "10 prompts, calculadora de márgenes y hoja de cuentas." },
  { href: "/servicios", icono: "03", titulo: "¿Tu negocio o tu marca no tiene web?", texto: "Te la hago yo. Desde 49\u00a0€." },
  { href: "/creadores", icono: "04", titulo: "Mi web para creadores", texto: "Lleva todas tus redes desde un sitio. Lista de espera." },
];

export default function Inicio() {
  return (
    <main className="contenedor">
      <header className="cabecera">
        <p className="kicker">@pertx.lab</p>
        <h1>
          construyo negocios <span className="acento">{"desde\u00a00"}</span>
        </h1>
        <p className="sub">Ropa, reventa y apps con IA. Menor de edad y con todos los números, sin humo.</p>
        <img className="foto" src="/pertx-explica.webp" alt="Pertx sentado en un sillón negro, con la cara pixelada" width="250" height="444" />
      </header>

      <section className="datos" aria-label="Mis números">
        {DATOS.map((d) => (
          <div className="dato" key={d.texto}>
            <b>{d.cifra}</b>
            <span>{d.texto}</span>
          </div>
        ))}
      </section>

      <nav className="enlaces">
        {ENLACES.map((e) => (
          <Link key={e.href} href={e.href} className={`boton${e.destacado ? " destacado" : ""}`}>
            <span className="icono" aria-hidden="true">{e.icono}</span>
            <span>
              <b>{e.titulo}</b>
              <small>{e.texto}</small>
            </span>
          </Link>
        ))}
      </nav>

      <div className="redes">
        <a href={SITIO.tiktok} rel="noopener">TikTok</a>
        <a href={SITIO.instagram} rel="noopener">Instagram</a>
      </div>
    </main>
  );
}
