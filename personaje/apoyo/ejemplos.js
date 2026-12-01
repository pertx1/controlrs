// Ejemplos para enseñar en los vídeos (webs feas y bonitas, prompts, tienda, cuentas...).
// Son capturas de móvil hechas en HTML: nítidas, gratis y sin marcas reales.
//   node personaje/apoyo/ejemplos.js      → personaje/apoyo/ok/ej-*.webp (fondo transparente)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const V = '#30009C';
// fotos generadas con Kreo (personaje/apoyo/ejemplos-img)
const img = (n) => 'data:image/jpeg;base64,' + fs.readFileSync(path.join(__dirname, 'ejemplos-img', n + '.jpg')).toString('base64');
const base = `*{box-sizing:border-box;margin:0;padding:0}body{background:transparent;font-family:Inter,Arial,sans-serif}
.tel{width:300px;height:620px;border-radius:44px;background:#0d0d10;padding:11px;box-shadow:0 18px 40px rgba(0,0,0,.18)}
.pan{width:100%;height:100%;border-radius:34px;overflow:hidden;background:#fff;position:relative}
.isla{position:absolute;top:9px;left:50%;transform:translateX(-50%);width:84px;height:22px;border-radius:12px;background:#0d0d10;z-index:9}
.barra{height:40px}`;

const EJ = {
  // web genérica de plantilla: lo que sale con «hazme una web»
  'ej-web-fea': `<div class="barra" style="background:#ddd"></div>
    <div style="background:#2b5fd9;color:#ff0;padding:10px;font:bold 15px 'Comic Sans MS',cursive;text-align:center">LOGO &nbsp;|&nbsp; Home &nbsp;|&nbsp; About &nbsp;|&nbsp; Contact</div>
    <div style="padding:16px;font-family:'Times New Roman',serif;text-align:center">
      <h1 style="font-size:26px;color:#c00">Welcome to our website!!</h1>
      <img src="${img('stock')}" style="margin:14px auto;width:100%;height:120px;object-fit:cover;filter:saturate(1.6) contrast(1.15)">
      <p style="font-size:12px;color:#777;line-height:1.3">Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam.</p>
      <p style="margin-top:12px"><a style="color:#00e;text-decoration:underline;font-size:14px">Click here</a></p>
      <div style="margin-top:14px;display:flex;gap:6px;justify-content:center">
        <div style="width:70px;height:54px;background:#e6e6e6"></div><div style="width:70px;height:54px;background:#e6e6e6"></div><div style="width:70px;height:54px;background:#e6e6e6"></div></div>
      <p style="font-size:11px;color:#999;margin-top:14px">© 2024 Company Name. All rights reserved.</p></div>`,

  // web clara de un negocio de barrio: lo que sale con un buen prompt
  'ej-web-bonita': `<div class="barra"></div>
    <div style="padding:0 18px"><div style="display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:15px">Peluquería Nerea<span style="width:26px;height:4px;border-top:3px solid #111;border-bottom:3px solid #111;height:12px"></span></div></div>
    <div style="margin:14px 14px 0;height:170px;border-radius:20px;background:url(${img('peluqueria')}) center/cover;position:relative">
      <span style="position:absolute;left:12px;bottom:12px;background:#fff;border-radius:999px;padding:5px 10px;font-size:12px;font-weight:700">★ 4,9 · 212 reseñas</span></div>
    <div style="padding:16px 18px">
      <h1 style="font-size:28px;line-height:1.05;letter-spacing:-1px;font-weight:800">cortes que <i style="font-family:Georgia,serif;font-weight:400;color:${V}">duran</i></h1>
      <p style="color:#5e5a6b;font-size:13px;margin-top:8px">Corte, tinte y barba. Reserva en 10 segundos.</p>
      <div style="margin-top:14px;background:#25d366;color:#fff;border-radius:999px;padding:13px;text-align:center;font-weight:800;font-size:15px">Reservar por WhatsApp</div>
      <div style="margin-top:8px;border:2px solid ${V};color:${V};border-radius:999px;padding:11px;text-align:center;font-weight:800;font-size:14px">Llamar</div>
      <div style="margin-top:14px;display:flex;justify-content:space-between;font-size:12px;color:#5e5a6b;border-top:1px solid #eee;padding-top:10px"><span>L–V 9:30–20:00</span><span>Sáb 9:00–14:00</span></div></div>`,

  // chat con la IA: prompt malo
  'ej-prompt-malo': `<div class="barra"></div>
    <div style="padding:6px 16px;font-weight:800;font-size:15px;border-bottom:1px solid #eee;padding-bottom:12px">Chat con la IA</div>
    <div style="padding:18px 14px;display:flex;flex-direction:column;gap:12px">
      <div style="align-self:flex-end;background:${V};color:#fff;border-radius:18px 18px 4px 18px;padding:12px 16px;font-size:16px;font-weight:600">hazme una web bonita</div>
      <div style="align-self:flex-start;background:#f1eff6;border-radius:18px 18px 18px 4px;padding:12px 14px;font-size:13px;color:#333;max-width:85%">¡Claro! Aquí tienes una web para tu empresa:<br><br><b>Welcome to our website</b><br>Lorem ipsum dolor sit amet…</div>
      <div style="align-self:flex-start;background:#f1eff6;border-radius:18px;padding:10px 14px;font-size:13px;color:#999">¿Qué te parece? 😊</div></div>
    <div style="position:absolute;left:12px;right:12px;bottom:14px;border:1px solid #e4e1ee;border-radius:999px;padding:11px 14px;font-size:13px;color:#aaa">Escribe un mensaje…</div>`,

  // chat con la IA: prompt bueno (para quién, qué vende, qué pasa al pulsar)
  'ej-prompt-bueno': `<div class="barra"></div>
    <div style="padding:6px 16px;font-weight:800;font-size:15px;border-bottom:1px solid #eee;padding-bottom:12px">Chat con la IA</div>
    <div style="padding:14px 12px">
      <div style="margin-left:18px;background:${V};color:#fff;border-radius:18px 18px 4px 18px;padding:13px 14px;font-size:12.5px;line-height:1.45">
        Web para una <b>peluquería de barrio</b>.<br><br>
        <b style="color:#c9b8ff">PARA QUIÉN:</b> gente de 25–50 años que reserva desde el móvil.<br>
        <b style="color:#c9b8ff">QUÉ VENDE:</b> corte, tinte y barba. Precios visibles.<br>
        <b style="color:#c9b8ff">AL PULSAR:</b> «Reservar» abre WhatsApp con el mensaje ya escrito. «Llamar» llama.<br>
        Arriba: botón grande. Abajo: horario y mapa. Estilo claro y moderno.</div>
      <div style="margin-top:12px;margin-right:30px;background:#f1eff6;border-radius:18px 18px 18px 4px;padding:12px 14px;font-size:13px;color:#333">Perfecto. Primero te propongo un plan de 4 secciones ✅</div></div>`,

  // tienda sin publicar
  'ej-tienda-cerrada': `<div class="barra"></div>
    <div style="height:100%;display:flex;flex-direction:column;align-items:center;padding:60px 26px 0;text-align:center">
      <div style="width:74px;height:74px;border-radius:50%;background:#f1eff6;display:grid;place-items:center;font-size:34px">🔒</div>
      <h1 style="font-size:22px;margin-top:20px;font-weight:800">Tienda no publicada</h1>
      <p style="color:#777;font-size:13px;margin-top:8px">Esta tienda está protegida con contraseña.</p>
      <div style="margin-top:20px;width:100%;border:1px solid #ddd;border-radius:12px;padding:12px;color:#aaa;font-size:13px;text-align:left">Contraseña</div>
      <div style="margin-top:28px;width:100%;display:flex;justify-content:space-between;background:#fff4f4;border:1px solid #f3c9cc;border-radius:14px;padding:12px 14px;font-size:13px">
        <span>Visitas hoy</span><b style="color:#d92d3a">0</b></div>
      <div style="margin-top:8px;width:100%;display:flex;justify-content:space-between;background:#fff4f4;border:1px solid #f3c9cc;border-radius:14px;padding:12px 14px;font-size:13px">
        <span>Ventas</span><b style="color:#d92d3a">0 €</b></div></div>`,

  // tienda sencilla publicada: 5 productos, fotos con el móvil y precios
  'ej-tienda-movil': `<div class="barra"></div>
    <div style="padding:4px 16px 10px;display:flex;justify-content:space-between;font-weight:900;font-size:16px;letter-spacing:1px">TU MARCA<span>🛒</span></div>
    <div style="margin:0 14px;background:${V};color:#fff;border-radius:14px;padding:10px 12px;font-size:12.5px;font-weight:700">Envío en 48 h · Nuevo drop</div>
    <div style="padding:12px 14px;display:grid;grid-template-columns:1fr 1fr;gap:10px">
      ${[['cam-negra', 'Camiseta negra', '25 €'], ['cam-blanca', 'Camiseta blanca', '25 €'], ['sudadera', 'Sudadera', '35 €'], ['cam-violeta', 'Camiseta violeta', '25 €']].map(([f, n, p]) => `
      <div><img src="${img(f)}" style="width:100%;height:112px;object-fit:cover;border-radius:14px">
        <div style="font-size:12px;margin-top:6px;font-weight:600">${n}</div><div style="font-size:13px;font-weight:900;color:${V}">${p}</div></div>`).join('')}</div>
    <div style="margin:2px 14px 0;background:#111;color:#fff;border-radius:999px;padding:12px;text-align:center;font-weight:800;font-size:14px">Comprar</div>`,

  // ficha de mapa de un negocio sin web (sin la marca de ningún buscador)
  'ej-maps-sin-web': `<div class="barra"></div>
    <div style="height:210px;background:#e9eef3;position:relative;overflow:hidden">
      <div style="position:absolute;inset:0;background:url(${img('mapa')}) center/cover"></div>
      <div style="position:absolute;left:128px;top:72px;width:34px;height:34px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:#d92d3a"></div></div>
    <div style="padding:16px">
      <h1 style="font-size:20px;font-weight:800">Taller Martínez</h1>
      <p style="font-size:13px;color:#5e5a6b;margin-top:4px">★ 4,7 (128) · Taller mecánico · <span style="color:#1f9d55;font-weight:700">Abierto</span></p>
      <div style="display:flex;gap:8px;margin-top:14px">
        <div style="flex:1;border-radius:999px;background:#e8f0fe;color:#1a56db;text-align:center;padding:9px;font-size:12px;font-weight:700">Llamar</div>
        <div style="flex:1;border-radius:999px;background:#e8f0fe;color:#1a56db;text-align:center;padding:9px;font-size:12px;font-weight:700">Cómo llegar</div></div>
      <div style="margin-top:14px;border:2px dashed #d92d3a;border-radius:14px;padding:12px;display:flex;justify-content:space-between;align-items:center">
        <span style="font-size:13px">🌐 Sitio web</span><b style="color:#d92d3a;font-size:13px">No tiene</b></div>
      <p style="font-size:12px;color:#888;margin-top:12px">L–V 8:00–19:00 · 2 min andando</p></div>`,

  // hoja de cuentas: cada venta y cada gasto apuntados
  'ej-hoja-cuentas': `<div class="barra"></div>
    <div style="padding:4px 14px 10px;font-weight:800;font-size:15px">Ventas y gastos</div>
    <table style="width:100%;border-collapse:collapse;font-size:12px">
      <tr style="background:#f1eff6;font-weight:800"><td style="padding:8px 10px">Concepto</td><td style="text-align:right;padding:8px 10px">€</td></tr>
      ${[['Venta camiseta fútbol', '+35,00', '#1f9d55'], ['Coste camiseta', '−16,00', '#d92d3a'], ['Venta sudadera', '+25,00', '#1f9d55'], ['Envío', '−3,90', '#d92d3a'], ['Venta camiseta', '+15,00', '#1f9d55'], ['Bolsas y pegatinas', '−2,40', '#d92d3a'], ['Comisión de pago', '−1,20', '#d92d3a']]
        .map(([c, v, col]) => `<tr style="border-bottom:1px solid #eee"><td style="padding:9px 10px">${c}</td><td style="text-align:right;padding:9px 10px;font-weight:800;color:${col}">${v}</td></tr>`).join('')}
      <tr style="background:${V};color:#fff;font-weight:900"><td style="padding:11px 10px">Te queda</td><td style="text-align:right;padding:11px 10px">+51,50</td></tr></table>
    <p style="font-size:11px;color:#999;padding:10px 14px">Ejemplo. Apunta cada euro, el mismo día.</p>`,

  // envíos: comparar tarifas antes de firmar
  'ej-envios': `<div class="barra"></div>
    <div style="padding:4px 16px 12px;font-weight:800;font-size:15px">Ejemplo · envío de 1 kg</div>
    <div style="padding:0 14px;display:flex;flex-direction:column;gap:10px">
      <div style="border:1px solid #f3c9cc;background:#fff4f4;border-radius:16px;padding:14px;display:flex;justify-content:space-between;align-items:center">
        <div><b style="font-size:14px">Sin comparar</b><div style="font-size:12px;color:#777">primera oferta</div></div><b style="color:#d92d3a;font-size:20px;white-space:nowrap">6,50 €</b></div>
      <div style="border:2px solid ${V};background:#fff;border-radius:16px;padding:14px;display:flex;justify-content:space-between;align-items:center">
        <div><b style="font-size:14px">Comparando</b><div style="font-size:12px;color:#777">etiqueta desde la tienda</div></div><b style="color:${V};font-size:20px;white-space:nowrap">3,90 €</b></div>
      <div style="margin-top:6px;background:#f1eff6;border-radius:16px;padding:16px;text-align:center">
        <div style="font-size:12px;color:#5e5a6b">Ahorro por pedido</div><div style="font-size:30px;font-weight:900;color:${V}">2,60 €</div></div>
      <div style="margin-top:4px;height:70px;border-radius:12px;background:repeating-linear-gradient(90deg,#111 0 3px,#fff 3px 6px,#111 6px 7px,#fff 7px 11px)"></div>
      <div style="font-size:11px;color:#999;text-align:center">Tarifas de ejemplo</div></div>`,
};

(async () => {
  const salida = path.join(__dirname, 'ok');
  fs.mkdirSync(salida, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 300, height: 620 }, deviceScaleFactor: 2 });
  for (const [nombre, html] of Object.entries(EJ)) {
    await p.setContent(`<html><head><style>${base}</style></head><body><div class="tel"><div class="pan"><div class="isla"></div>${html}</div></div></body></html>`);
    const png = path.join(salida, nombre + '.png');
    await p.locator('.tel').screenshot({ path: png, omitBackground: true });
    console.log('✓', nombre);
  }
  await b.close();
})();
