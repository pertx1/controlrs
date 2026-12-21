import Mac from "../components/Mac";
import Barra, { eur } from "../components/Barra";
import { SITIOS, TALLAS, SUBIDA } from "../lib/mac";
import { SITIO } from "../lib/config";

export const metadata = {
  title: { absolute: "Marcas en mi Mac" },
  description: "Tengo 15 años y subasto sitios de mi Mac para marcas. Desde 1 €. No paro hasta llegar a 1.500 €.",
};

export const viewport = { themeColor: "#0b0b0e" };

const PREGUNTAS = [
  ["¿Cuánto cuesta?", "Todos los sitios empiezan en 1 €. Gana la puja más alta. Para superar a alguien tienes que poner al menos 1 € más."],
  ["¿Cómo pago?", "Me escribes por Instagram y te paso cómo pagar. Los pagos los gestiona mi padre o mi madre. Tu marca solo entra cuando está pagado."],
  ["¿Y si me superan?", "Te avisamos por Instagram y puedes volver a pujar. Si no pujas, te devolvemos lo que pagaste."],
  ["¿Hasta cuándo?", "Hasta que la barra llegue a 1.500 €. Entonces el Mac se cierra y pego las pegatinas de verdad."],
  ["¿Qué marcas no?", "Apuestas, alcohol, vapeadores, cripto y cualquier cosa para mayores de 18. Las reviso todas a mano."],
];

export default function Inicio() {
  const ranking = SITIOS.filter((s) => s.marca && !s.comentario).sort((a, b) => b.puja - a.puja);
  return (
    <main className="mp">
      <Barra />

      <header style={{ marginTop: 22 }}>
        <span className="chip">@pertx.lab</span>
        <h1>
          Marcas en mi <em>Mac</em>
        </h1>
        <p className="intro">Tengo 15 años y subasto los sitios de mi Mac. Todos empiezan en 1&nbsp;€ y se queda el que más pone. No paro hasta llegar a 1.500&nbsp;€.</p>
      </header>

      <Mac />

      <section className="mp-card">
        <h2>Los sitios</h2>
        <table className="mp-tabla">
          <tbody>
            {SITIOS.map((s) => (
              <tr key={s.n}>
                <td>#{s.n}</td>
                <td>{s.comentario ? "Comentario" : TALLAS[s.talla]}</td>
                <td>{s.comentario ? "con más likes" : s.marca || "libre"}</td>
                <td>{s.comentario ? "—" : s.puja ? eur(s.puja) : "desde 1\u00a0€"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {ranking.length > 0 && (
        <section className="mp-card">
          <h2>🏆 Top marcas</h2>
          <ol className="podio">
            {ranking.slice(0, 3).map((s) => (
              <li key={s.n}>
                <b>{s.web ? <a href={s.web} rel="noopener sponsored">{s.marca}</a> : s.marca}</b>
                <span>{eur(s.puja)}</span>
              </li>
            ))}
          </ol>
        </section>
      )}

      <section className="mp-card">
        <h2>Cómo funciona</h2>
        <ol>
          <li>Elige un sitio del Mac. Cuanto más grande, más se ve.</li>
          <li>Puja por Instagram. Mínimo 1&nbsp;€, o {SUBIDA}&nbsp;€ más que la puja actual.</li>
          <li>Cuando la barra llega a 1.500&nbsp;€, pego tu pegatina y sale en vídeo, marcado como publicidad.</li>
        </ol>
      </section>

      <section className="mp-card">
        <h2>💬 El sitio del comentario</h2>
        <p>El sitio 11 no se compra: se lo queda el comentario con más likes entre todos los vídeos de la serie.</p>
      </section>

      <section className="mp-card preguntas">
        <h2>Preguntas</h2>
        {PREGUNTAS.map(([p, r]) => (
          <details key={p}>
            <summary>{p}</summary>
            <p>{r}</p>
          </details>
        ))}
      </section>

      <div className="mp-redes">
        <a href={SITIO.tiktok} rel="noopener">TikTok</a>
        <a href={SITIO.instagram} rel="noopener">Instagram</a>
      </div>
      <p className="mp-legal">Proyecto personal. No tiene relación con Apple.</p>
    </main>
  );
}
