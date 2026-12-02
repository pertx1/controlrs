import Link from "next/link";
import FormContacto from "../../components/FormContacto";
import { SERVICIOS, TRAMOS } from "../../lib/config";

export const metadata = { title: "Webs y tiendas online para negocios", description: "Te hago la web de tu negocio y te la enseño hecha antes de pagar. Desde 49 €." };

export default function Servicios() {
  return (
    <main className="contenedor">
      <Link className="volver" href="/">← Volver</Link>
      <p className="kicker">Pertx Studio</p>
      <h1>¿Tu negocio o tu marca no tiene web? <span className="acento">Te la hago.</span></h1>
      <p className="sub">Webs y tiendas online rápidas, que se ven bien en el móvil y que tus clientes entienden en 5 segundos. Monté la tienda de mi propia marca de ropa: sé lo que hace falta para vender.</p>
      <h2>Precios</h2>
      <p className="aviso">Te enseño tu web hecha antes de pagar nada. El precio sube a medida que entran clientes:</p>
      <table className="tabla">
        <tbody>
          {TRAMOS.map((t) => (
            <tr key={t.quien}><td>{t.quien}{t.nota ? ` (${t.nota})` : ""}</td><td>{t.precio} € + 9 €/mes</td></tr>
          ))}
        </tbody>
      </table>
      <div className="precios">
        {SERVICIOS.map((s) => (
          <article className="precio" key={s.nombre}>
            <header>
              <b>{s.nombre}</b>
              <span><span className="cifra">{s.precio} €</span><span className="antes">{s.antes} €</span></span>
            </header>
            <p>{s.texto} <i>Plazo: {s.plazo}.</i></p>
          </article>
        ))}
      </div>
      <h2>Pídela aquí</h2>
      <div className="panel"><FormContacto /></div>
    </main>
  );
}
