// Uso: node video/mac/render.js <html> <words.json> <wav> <salida.mp4> [fps]
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const fs = require("fs"), path = require("path");
(async () => {
  const [html, words, wav, out, fpsArg] = process.argv.slice(2);
  const fps = Number(fpsArg || 30);
  const W = JSON.parse(fs.readFileSync(words, "utf8"));
  const dur = W[W.length - 1].e + 1.3;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto("file://" + path.resolve(html));
  await p.waitForLoadState("networkidle");
  await p.evaluate((w) => window.cargar(w), W);
  const ff = spawn("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", String(fps), "-i", "-", "-i", wav,
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-shortest", "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });
  const n = Math.ceil(dur * fps);
  for (let i = 0; i < n; i++) {
    await p.evaluate((t) => window.render(t), i / fps);
    const buf = await p.screenshot({ type: "jpeg", quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
  }
  ff.stdin.end();
  await new Promise((r) => ff.on("close", r));
  await b.close();
  console.log("ok", out, dur.toFixed(2) + "s");
})();
