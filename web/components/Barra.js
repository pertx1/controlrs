import { META, PUJAS } from "../lib/mac";

export default function Barra() {
  const recaudado = PUJAS.reduce((s, p) => s + (p.importe > 0 ? p.importe : 0), 0);
  const pct = Math.min((recaudado / META) * 100, 100);
  const eur = (n) => String(Math.round(n * 100) / 100).replace(".", ",").replace(/\B(?=(\d{3})+(?!\d))/g, ".") + "\u00a0€";
  return (
    <div className="barra" aria-label={`${eur(recaudado)} de ${eur(META)}`}>
      <div className="barra-cifras">
        <b>{eur(recaudado)}</b>
        <span>de {eur(META)}</span>
      </div>
      <div className="barra-fondo" role="progressbar" aria-valuemin={0} aria-valuemax={META} aria-valuenow={recaudado}>
        <div className="barra-relleno" style={{ width: `${Math.max(pct, 0.8)}%` }} />
      </div>
      <p className="barra-nota">{pct >= 100 ? "¡Mac lleno! 🎉" : "No paro hasta llegar a 1.500\u00a0€"}</p>
    </div>
  );
}
