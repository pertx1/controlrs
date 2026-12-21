import { META, recaudado } from "../lib/mac";

export const eur = (n) => String(Math.round(n * 100) / 100).replace(".", ",").replace(/\B(?=(\d{3})+(?!\d))/g, ".") + "\u00a0€";

export default function Barra() {
  const total = recaudado();
  const pct = Math.min((total / META) * 100, 100);
  return (
    <div className="barra" aria-label={`${eur(total)} de ${eur(META)}`}>
      <div className="barra-cifras">
        <b>{eur(total)}</b>
        <span>de {eur(META)}</span>
        <span className="barra-pct">{Math.floor(pct)} %</span>
      </div>
      <div className="barra-fondo" role="progressbar" aria-valuemin={0} aria-valuemax={META} aria-valuenow={total}>
        <div className="barra-relleno" style={{ width: `${Math.max(pct, 0.8)}%` }} />
      </div>
      <p className="barra-nota">{pct >= 100 ? "¡Mac lleno! 🎉" : "No paro hasta llegar a 1.500\u00a0€"}</p>
    </div>
  );
}
