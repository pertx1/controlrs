// Uso: node video/mac/render3d.js <html> <words.json> <carpeta> <fps> <segundos> [desde] [hasta]   → fotogramas NNNNN.jpg (tramos en paralelo)
//      node video/mac/render3d.js <html> <words.json> <carpeta> t 0.5,1.2,3   → solo esos instantes
const { chromium } = require("playwright");
const http = require("http"), fs = require("fs"), path = require("path");
(async () => {
  const [html, words, dir, fpsA, durA, desde, hasta] = process.argv.slice(2);
  fs.mkdirSync(dir, { recursive: true });
  const SUB = Number(process.env.SUB || 1); // desenfoque de movimiento: SUB fotos por fotograma (fps = 30*SUB), luego se promedian con tmix
  const raiz = path.dirname(path.resolve(html)), tipo = { ".html": "text/html", ".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg" };
  const s = http.createServer((q, r) => { const f = path.join(raiz, path.normalize(decodeURIComponent(q.url.split("?")[0]))); if (!f.startsWith(raiz) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": tipo[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); });
  await new Promise((r) => s.listen(0, "127.0.0.1", r));
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.log("ERROR", e.message)); p.on("console", (m) => m.type() === "error" && console.log("consola", m.text()));
  await p.goto(`http://127.0.0.1:${s.address().port}/${path.basename(html)}`);
  await p.waitForFunction(() => window.listo, null, { timeout: 60000 });
  await p.evaluate((w) => window.cargar(w), JSON.parse(fs.readFileSync(words, "utf8")));
  const saca = async (t, n) => { await p.evaluate((t) => window.render(t), t); await p.screenshot({ path: path.join(dir, n), type: "jpeg", quality: 95 }); };
  const ini = Date.now(); let n = 0;
  if (fpsA === "t") for (const t of durA.split(",")) { await saca(Number(t), `t${Number(t).toFixed(2).padStart(5, "0")}.jpg`); n++; }
  else { const fps = Number(fpsA), tot = Math.ceil(Number(durA) * fps); for (let i = Number(desde || 0); i < Math.min(tot, Number(hasta || tot)); i++) { await saca(SUB > 1 ? (Math.floor(i / SUB) * SUB + (i % SUB) * 0.6) / fps : i / fps, String(i).padStart(5, "0") + ".jpg"); n++; } }
  console.log("ok", n, "fotogramas,", ((Date.now() - ini) / n / 1000).toFixed(2), "s cada uno");
  await b.close(); s.close();
})();
