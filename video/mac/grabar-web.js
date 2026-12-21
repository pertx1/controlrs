const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
  const p = await ctx.newPage();
  await p.goto('https://pertx-lab.vercel.app/', { waitUntil: 'networkidle' });
  await p.waitForTimeout(1000);
  const Y = async (sel, off) => p.evaluate(([s, o]) => document.querySelector(s).getBoundingClientRect().top + scrollY - o, [sel, off]);
  const mac = await Y('.mac-foto', 110), barra = await Y('.bm-barra-fondo', 300);
  let n = 0; const shot = async () => { await p.screenshot({ path: `fr/${String(n++).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 }); };
  const ease = k => k < .5 ? 2*k*k : 1 - Math.pow(-2*k+2, 2)/2;
  const go = y => p.evaluate(y => scrollTo(0, y), y);
  // B: 4.3 s en el Mac, deriva suave
  for (let i = 0; i < 129; i++) { await go(mac - 20 + 40 * (i / 129)); await shot(); }
  // C: 6.0 s, baja a la barra y se queda
  for (let i = 0; i < 180; i++) { const k = Math.min(1, i / 21); await go(mac + 20 + (barra - mac - 20) * ease(k) + (i > 21 ? (i - 21) * 0.12 : 0)); await shot(); }
  // D: 3.25 s, vuelve al Mac, toca un sitio y escribe
  for (let i = 0; i < 12; i++) { await go(barra + (mac - barra) * ease(i / 11)); await shot(); }
  await p.tap('.mac-tapa .sitio:nth-child(2)');
  const txt = 'tumarca.com'; const inp = '.bm-modal input[placeholder="tumarca.com"]';
  for (let i = 0; i < 86; i++) { if (i >= 8 && (i - 8) % 3 === 0 && (i - 8) / 3 < txt.length) await p.type(inp, txt[(i - 8) / 3]); await shot(); }
  await b.close(); console.log('frames', n);
})();
