import Mac from "../components/Mac";
import { ESQUINA, ESQUINA_ANTES, TALLAS, META, SUBIDA, DIAS_EXTRA, eur, likes } from "../lib/mac";
import { SITIO } from "../lib/config";
import { cargarSubasta } from "../lib/subasta";

export const dynamic = "force-dynamic";

export const metadata = {
  title: { absolute: "Marcas en mi Mac" },
  description: "Tengo 15 años y no tengo Mac: subasto los sitios de su tapa a marcas. Todos empiezan en 1 €. No paro hasta llegar a 1.500 €.",
};
export const viewport = { themeColor: "#ffffff" };

const PREGUNTAS = [
  ["¿Esto va en serio?", "Sí. No tengo Mac: cuando la barra llegue a 1.500 €, me lo compro, pego las pegatinas de verdad y lo enseño en vídeo."],
  ["¿Cuánto cuesta un sitio?", "Todos empiezan en 1 €. Se lo queda la puja más alta. Para superar a alguien tienes que poner al menos 1 € más."],
  ["¿Qué me llevo?", "Tu pegatina en mi Mac, tu marca en los vídeos de la serie (marcados como publicidad) y un enlace a tu web en esta página."],
  ["¿Cómo se paga?", "Con tarjeta o PayPal, aquí mismo: tocas un sitio, pones tu puja y pagas. El sitio es tuyo al momento. Como tengo 15 años, los cobros los gestiona mi padre o mi madre."],
  ["¿Y si alguien me supera?", "Te devolvemos el dinero solo, al momento, y puedes volver a pujar."],
  ["¿Puede entrar cualquier marca?", "Casi todas. No entran las que fomentan el odio ni las que la ley no deja anunciar a un menor: apuestas, alcohol, tabaco/vapeo y +18. Si alguna se cuela, se quita y se le devuelve el dinero."],
  ["¿Cuándo acaba?", `Al llegar a 1.500 € la subasta sigue ${DIAS_EXTRA} días más. Después se cierra.`],
  ["¿Y si se pasa de 1.500 €?", "Todo lo que pase de 1.500 € va a una asociación benéfica. La elige la marca con la puja más alta al cerrar (tiene que ser una asociación registrada, sin partidos políticos ni religión). Publicaré aquí el justificante de la donación."],
];

const fecha = (f) => new Date(f + "T12:00:00").toLocaleDateString("es-ES", { day: "numeric", month: "short" });

export default async function Inicio() {
  const { sitios: SITIOS, historial: HISTORIAL, activa } = await cargarSubasta();
  const total = SITIOS.reduce((t, x) => t + (x.puja || 0), 0);
  const pct = Math.min((total / META) * 100, 100);
  const ocupados = SITIOS.filter((s) => s.marca).length;
  const ranking = SITIOS.filter((s) => s.marca).sort((a, b) => b.puja - a.puja);
  const dias = Object.entries(
    HISTORIAL.reduce((acc, h) => ((acc[h.fecha] ||= []).push(h), acc), {})
  ).sort((a, b) => (a[0] < b[0] ? 1 : -1));

  return (
    <div className="bm">
      <div className="bm-aviso">Todos los sitios empiezan en 1&nbsp;€ · No paro hasta llegar a 1.500&nbsp;€</div>
      <nav className="bm-nav">
        <div className="bm-nav-in">
          <a className="bm-logo" href="#"><i>💻</i> Marcas en mi Mac</a>
          <div className="bm-links">
            <a href="#subasta">La subasta</a>
            <a href="#ranking">Ranking</a>
            <a href="#como">Cómo funciona</a>
            <a href="#esquina">El sitio 11</a>
          </div>
          <a className="bm-cta" href={SITIO.instagram} rel="noopener">Pujar</a>
        </div>
      </nav>

      <div className="bm-blanco">
        <header className="bm-hero">
          <a className="bm-esquina" href="#esquina">
            <small>💬 sitio 11 · comentario con más likes</small>
            <b>{ESQUINA.texto ? `«${ESQUINA.texto}»` : "Aquí irá tu comentario"}</b>
            {ESQUINA.usuario ? `@${ESQUINA.usuario} · ${likes(ESQUINA.likes)}` : "Comenta en mis vídeos"}
          </a>
          <div className="bm-stats">
            <span><b>{SITIOS.length}</b> sitios</span>
            <span><b>{ocupados}/{SITIOS.length}</b> ocupados</span>
            <span><b>{HISTORIAL.length}</b> {HISTORIAL.length === 1 ? "puja" : "pujas"}</span>
          </div>
          <h1>Tu marca, en mi Mac.</h1>
          <p className="bm-sub">Tengo 15 años y no tengo Mac. Subasto los sitios de su tapa: tu logo sale en todos los vídeos de la serie. Lo que pase de 1.500&nbsp;€, para una asociación benéfica.</p>
          <div className="bm-barra">
            <div className="bm-barra-cifras">
              <b>{eur(total)}</b><span>recaudados</span>
              <em>meta 1.500&nbsp;€ · <b>{Math.floor(pct)}&nbsp;%</b></em>
            </div>
            <div className="bm-barra-fondo" role="progressbar" aria-valuemin={0} aria-valuemax={META} aria-valuenow={total}>
              <div className="bm-barra-relleno" style={{ width: `${Math.max(pct, 1)}%` }} />
            </div>
            <p>{pct >= 100 ? <>¡Mac conseguido! 🎉 Para la asociación benéfica: <b>{eur(Math.max(total - META, 0))}</b></> : `La subasta no se cierra hasta llegar a 1.500\u00a0€. Lo que pase, para una asociación benéfica.`}</p>
          </div>
        </header>
        <Mac sitios={SITIOS} pagos={activa ? process.env.NEXT_PUBLIC_PAYPAL_CLIENT_ID : ""} />
      </div>

      <section className="bm-sec" id="subasta">
        <p className="bm-estado"><i /> Subasta abierta · {ocupados} de {SITIOS.length} sitios con dueño</p>
        <h2>La subasta, abierta.</h2>
        <p className="bm-texto">Todos los sitios empiezan en 1&nbsp;€: grandes, medianos y pequeños. Gana la puja más alta. Para superar a alguien, al menos {SUBIDA}&nbsp;€ más.</p>

        <div className="bm-caja" id="ranking">
          <div className="bm-caja-tit"><span>Top marcas en el Mac</span></div>
          {ranking.length ? ranking.slice(0, 3).map((s, i) => (
            <div className="bm-fila" key={s.n}>
              <span className={`bm-medalla m${i + 1}`}>{i + 1}</span>
              <span>{s.web ? <a href={s.web} target="_blank" rel="noopener sponsored">{s.marca}</a> : s.marca} <span className="gris">· {s.nombre}</span></span>
              <span className="der">{eur(s.puja)}</span>
            </div>
          )) : <p className="bm-vacio">Todavía no hay ninguna marca. La primera puja sale en el próximo vídeo.</p>}
        </div>

        <div className="bm-caja">
          <table className="bm-tabla">
            <thead><tr><th>Sitio</th><th>Tamaño</th><th>De</th><th>Puja actual</th></tr></thead>
            <tbody>
              {SITIOS.map((s) => (
                <tr key={s.n}>
                  <td>#{s.n} {s.nombre}</td>
                  <td>{TALLAS[s.talla]}</td>
                  <td className={s.marca ? "" : "libre"}>{s.marca || "libre"}</td>
                  <td className={s.puja ? "puja" : "libre"}>{s.puja ? eur(s.puja) : "desde 1\u00a0€"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <h3 style={{ fontSize: 15, margin: "30px 0 4px" }}>Día a día</h3>
        <p className="bm-texto" style={{ marginBottom: 12 }}>Cada puja cobrada, el día que entró.</p>
        <div className="bm-caja">
          {dias.length ? dias.map(([f, hs]) => (
            <details key={f} className="bm-dia">
              <summary className="bm-fila">
                <span>{fecha(f)}<br /><small className="gris">{hs.length} {hs.length === 1 ? "puja" : "pujas"}</small></span>
                <span className="der" style={{ color: "var(--t)" }}>{eur(hs.reduce((s, h) => s + h.importe, 0))}</span>
              </summary>
              {hs.map((h, i) => (
                <div className="bm-fila" key={i} style={{ background: "#fafafa" }}>
                  <span>{h.marca} <span className="gris">· sitio {h.sitio}</span></span>
                  <span className="der">{eur(h.importe)}</span>
                </div>
              ))}
            </details>
          )) : <p className="bm-vacio">Aún no hay pujas. ¿Serás la primera marca?</p>}
        </div>
      </section>

      <section className="bm-sec bm-blanco" id="como" style={{ maxWidth: "none" }}>
        <div style={{ maxWidth: 860, margin: "0 auto" }}>
          <h2>Cómo funciona</h2>
          <div className="bm-pasos">
            <div className="bm-paso"><b>1</b><h3>Elige un sitio</h3><p>Toca un sitio del Mac. Cuanto más grande, más se ve en los vídeos.</p></div>
            <div className="bm-paso"><b>2</b><h3>Puja</h3><p>{activa ? "Toca un sitio y paga con tarjeta o PayPal." : "Toca un sitio y mándame tu puja por Instagram."} Desde 1&nbsp;€, o {SUBIDA}&nbsp;€ más que la puja actual.</p></div>
            <div className="bm-paso"><b>3</b><h3>A tu Mac… bueno, al mío</h3><p>Al llegar a 1.500&nbsp;€ me compro el Mac, pego las pegatinas de verdad y lo enseño en vídeo. Lo que sobre, a una asociación benéfica.</p></div>
          </div>
        </div>
      </section>

      <section className="bm-sec bm-faq">
        <h2>Preguntas</h2>
        {(activa ? PREGUNTAS : PREGUNTAS.map(([q, r]) => [q, q === "¿Cómo se paga?" ? "De momento, me escribes por Instagram y te paso cómo pagar. Muy pronto se podrá pagar aquí mismo con tarjeta o PayPal. Como tengo 15 años, los cobros los gestiona mi padre o mi madre." : q === "¿Y si alguien me supera?" ? "Te avisamos, te devolvemos el dinero y puedes volver a pujar." : r])).map(([p, r]) => (
          <details key={p}><summary>{p}</summary><p>{r}</p></details>
        ))}
      </section>

      <section className="bm-sec" id="esquina" style={{ paddingTop: 10 }}>
        <h2>El sitio 11</h2>
        <p className="bm-texto">El sitio 11, al lado de la manzana, no se vende. Es gratis para el comentario con más likes entre todos los vídeos de la serie. Mientras la subasta está abierta, si otro comentario le supera, le quita el sitio. El que vaya primero al cerrar se queda con su pegatina en el Mac. Valen las mismas normas que para las marcas.</p>
        <div className="bm-caja">
          {ESQUINA.usuario ? (
            <div className="bm-fila" style={{ background: "#f3f8ff" }}>
              <span>@{ESQUINA.usuario} <span className="gris">· «{ESQUINA.texto}»</span></span>
              <span className="der" style={{ color: "var(--t)" }}>{likes(ESQUINA.likes)}<br /><small style={{ color: "var(--a)" }}>arriba ahora</small></span>
            </div>
          ) : <p className="bm-vacio">Aún vacío. Comenta en mis vídeos de la serie.</p>}
          {ESQUINA_ANTES.map((e) => (
            <div className="bm-fila" key={e.usuario}>
              <span>@{e.usuario}</span>
              <span className="der" style={{ color: "var(--t)" }}>{e.likes} likes<br /><small className="gris">{e.dias} días arriba</small></span>
            </div>
          ))}
        </div>
      </section>

      <div className="bm-bio">
        <div className="bm-bio-in">
          <div className="bm-avatar" aria-hidden="true">👋</div>
          <div>
            <b>Hola, soy Pertx</b>
            <p>Tengo 15 años y construyo negocios desde 0: una marca de ropa, webs y ahora una app. Esta subasta es mi nuevo reto. ¿Dudas? Escríbeme por <a href={SITIO.instagram} rel="noopener">Instagram</a> o <a href={SITIO.tiktok} rel="noopener">TikTok</a>.</p>
          </div>
        </div>
      </div>
      <div className="bm-pie-fondo">
        <footer className="bm-pie">
          <div className="bm-pie-links">
            <a href="#subasta">La subasta</a><a href="#ranking">Ranking</a><a href="#como">Cómo funciona</a><a href="#esquina">El sitio 11</a>
            <a href="/aviso-legal">Aviso legal</a><a href="/privacidad">Privacidad</a>
          </div>
          <p>Proyecto personal. No tiene relación con Apple Inc. Mac es una marca de Apple Inc.</p>
        </footer>
      </div>
    </div>
  );
}
