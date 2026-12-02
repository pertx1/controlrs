import Link from "next/link";
import FormEmail from "../../components/FormEmail";
import { GUMROAD_URL } from "../../lib/config";

export const metadata = { title: "Pack: tu web y tu tienda con IA", description: "Los 10 prompts que uso para hacer webs y tiendas con IA, una calculadora de márgenes y una hoja de cuentas. 9 €." };

const DENTRO = [
  "La web de un negocio en una sola página",
  "El plan antes de programar (para que la IA no se invente cosas)",
  "Cambios de uno en uno, sin romper nada",
  "Que se vea bien en el móvil",
  "Tu tienda online paso a paso",
  "Descripciones de producto que venden",
  "Precio y margen con números",
  "10 ganchos para TikTok y Reels",
  "Guion de 15 segundos: gancho, problema, solución y llamada a la acción",
  "El mensaje para vender una web a un negocio",
];

export default function Pack() {
  return (
    <main className="contenedor">
      <Link className="volver" href="/">← Volver</Link>
      <p className="kicker">Pack · 9 €</p>
      <h1>Tu web y tu tienda <span className="acento">con IA</span></h1>
      <p className="sub">Los 10 prompts que uso para hacer webs en 2 horas, para copiar y pegar en Claude o ChatGPT (sirve la versión gratis). Más una calculadora de márgenes y una hoja de cuentas.</p>
      <div className="panel">
        <h2 style={{ marginTop: 0 }}>Lo que hay dentro</h2>
        <ol className="lista">{DENTRO.map((c) => <li key={c}>{c}</li>)}</ol>
        <p className="aviso">Incluye: calculadora de márgenes y hoja de cuentas (Excel o Google Sheets) y un checklist para publicar tu web.</p>
        <p className="aviso">No hace magia: si le das buena información a la IA, te da un buen resultado. Te enseño cómo.</p>
      </div>
      <div className="panel">
        {GUMROAD_URL ? (
          <a className="boton destacado" href={GUMROAD_URL} rel="noopener">
            <span className="icono" aria-hidden="true">9€</span>
            <span><b>Comprar el pack · 9 €</b><small>Pago seguro. Lo recibes al momento en tu email.</small></span>
          </a>
        ) : (
          <>
            <h2 style={{ marginTop: 0 }}>Sale muy pronto</h2>
            <p className="sub" style={{ margin: 0 }}>Apúntate y te aviso el día que salga, con precio especial para la lista.</p>
            <FormEmail grupo="guia" boton="Avísame cuando salga" ok="¡Apuntado! Te aviso el día del lanzamiento." />
          </>
        )}
      </div>
      <p className="aviso">Próximamente: la guía «Tu primer negocio online con IA», con mi marca de ropa como ejemplo real.</p>
    </main>
  );
}
