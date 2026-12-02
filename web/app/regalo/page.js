import Link from "next/link";
import FormEmail from "../../components/FormEmail";
import { PROMPT_WEB } from "../../lib/prompt-web";

export const metadata = { title: "Gratis: mi prompt para hacer una web con IA", description: "El prompt que uso para hacer webs en 2 horas con Claude o ChatGPT. Gratis, para copiar y pegar." };

export default function Regalo() {
  return (
    <main className="contenedor">
      <Link className="volver" href="/">← Volver</Link>
      <p className="kicker">Gratis</p>
      <h1>Mi prompt para hacer una web <span className="acento">con IA</span></h1>
      <p className="sub">El que uso para hacer webs en 2 horas. Cópialo, pégalo en Claude o ChatGPT y cambia lo que va entre corchetes.</p>
      <div className="panel">
        <pre className="prompt">{PROMPT_WEB}</pre>
      </div>
      <div className="panel">
        <h2 style={{ marginTop: 0 }}>¿Te lo mando con la calculadora de márgenes?</h2>
        <p className="sub" style={{ margin: 0 }}>Te llega el prompt, una calculadora para poner precio a lo que vendas y un checklist para lanzar. Y si sale algo nuevo, te aviso.</p>
        <FormEmail grupo="regalo" boton="Mándamelo gratis" ok="¡Hecho! Revisa tu email (y la carpeta de spam)." />
      </div>
      <p className="aviso">¿Quieres los 10 prompts (tienda, descripciones, precios, guiones…) y las plantillas? <Link href="/guia">Mira el pack de 9 €</Link>.</p>
    </main>
  );
}
