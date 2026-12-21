// Renderiza una capa transparente (PNG por fotograma). Uso: node capa.js capa.html segundos carpeta
const { chromium } = require("playwright"); const path = require("path"); const fs = require("fs");
(async () => {
  const [html, dur, dir] = process.argv.slice(2); fs.mkdirSync(dir, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto("file://" + path.resolve(html));
  const n = Math.ceil(Number(dur) * 30);
  for (let i = 0; i < n; i++) { await p.evaluate((t) => window.render(t), i / 30); await p.screenshot({ path: `${dir}/${String(i).padStart(4, "0")}.png`, omitBackground: true }); }
  await b.close(); console.log("capa", n);
})();
