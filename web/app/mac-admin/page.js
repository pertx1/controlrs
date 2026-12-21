import Admin from "./Admin";
export const metadata = { title: "Panel del Mac", robots: { index: false, follow: false } };
export default function Pagina() {
  return <div className="bm"><Admin /></div>;
}
