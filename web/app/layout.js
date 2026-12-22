import "./globals.css";
import Link from "next/link";
import Script from "next/script";
import { SITIO } from "../lib/config";
import { Inter, Instrument_Serif } from "next/font/google";

// Fuentes servidas desde la propia web (next/font): no se manda la IP de nadie a Google
const inter = Inter({ subsets: ["latin"], weight: ["400", "500", "700", "800", "900"], variable: "--f-inter" });
const serif = Instrument_Serif({ subsets: ["latin"], weight: "400", style: "italic", variable: "--f-serif" });

export const metadata = {
  metadataBase: new URL(SITIO.url),
  title: { default: "Pertx · Construyo negocios desde 0", template: "%s · Pertx" },
  description: SITIO.frase,
  openGraph: { title: "Pertx", description: SITIO.frase, images: ["/og.png"], locale: "es_ES", type: "website" },
  icons: { icon: "/pertx.png" },
};

export const viewport = { themeColor: "#f7f6fa" };

export default function RootLayout({ children }) {
  return (
    <html lang="es" className={`${inter.variable} ${serif.variable}`}>
      <body>
        {children}
        <footer className="pie">
          <p>Los números que comparto son reales; no son consejos financieros.</p>
          <p>
            <Link href="/aviso-legal">Aviso legal</Link>·<Link href="/privacidad">Privacidad</Link>
          </p>
        </footer>
        {/* Contador de visitas de Vercel: sin cookies. Solo existe en producción */}
        {process.env.VERCEL_ENV === "production" && <Script src="/_vercel/insights/script.js" strategy="afterInteractive" />}
      </body>
    </html>
  );
}
