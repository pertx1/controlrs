import Mac from "../components/Mac";
import Barra from "../components/Barra";
import { PUJAS } from "../lib/mac";
import { SITIO } from "../lib/config";

export default function Inicio() {
  const marcas = PUJAS.filter((p) => p.importe > 0).sort((a, b) => b.importe - a.importe);
  return (
    <main className="contenedor">
      <Barra />

      <header className="mac-cabecera">
        <p className="kicker">@pertx.lab</p>
        <h1>
          marcas en mi <span className="acento">Mac</span>
        </h1>
        <p className="sub">Tengo 15 años y voy a llenar mi Mac de marcas. Desde 1&nbsp;€. Cuanto más pujas, más espacio ocupas. No paro hasta llegar a 1.500&nbsp;€.</p>
      </header>

      <Mac />

      <section className="panel">
        <h2>Cómo entrar</h2>
        <ol className="lista">
          <li>Escríbeme por <a href={SITIO.instagram} rel="noopener">Instagram</a> con tu marca y cuánto pones (mínimo 1&nbsp;€).</li>
          <li>Cuando está pagado, tu marca entra en el Mac. Cada 15&nbsp;€ = 1&nbsp;% del Mac.</li>
          <li>Sale en el siguiente vídeo, marcado como publicidad.</li>
        </ol>
        <p className="aviso">Los pagos los gestiona mi padre o mi madre. No acepto apuestas, alcohol, vapeadores, cripto ni nada para mayores de 18.</p>
      </section>

      <section className="panel">
        <h2>💬 El comentario ganador</h2>
        <p>El comentario con más likes entre todos los vídeos de la serie se queda un hueco en el Mac.</p>
      </section>

      {marcas.length > 0 && (
        <section className="panel">
          <h2>Marcas dentro</h2>
          <table className="tabla">
            <tbody>
              {marcas.map((m) => (
                <tr key={m.marca}>
                  <td>{m.web ? <a href={m.web} rel="noopener sponsored">{m.marca}</a> : m.marca}</td>
                  <td>{m.importe}&nbsp;€</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      <div className="redes">
        <a href={SITIO.tiktok} rel="noopener">TikTok</a>
        <a href={SITIO.instagram} rel="noopener">Instagram</a>
      </div>
    </main>
  );
}
