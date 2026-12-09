#!/usr/bin/env python3
"""Convierte un clip animado (Kling/Kreo) de una foto de Pertx en fotogramas listos para serie.py.

- Sigue la cabeza fotograma a fotograma (template matching desde la caja de la foto original, ok/cabezas.json)
  y la pixela igual que pixelar.py (10 bloques), con margen extra porque la cabeza se mueve.
- Quita el fondo con rembg (isnet) → webp con transparencia.
- Guarda video/clips/<nombre>/000.webp… y una vista previa video/clips/<nombre>.mp4 (sobre blanco).

  python3 video/clip.py <clip.mp4> <nombre> <foto-origen> [fps=30]
  p. ej.: python3 video/clip.py kling.mp4 k-01-base 01-base
"""
import json
import pathlib
import subprocess
import sys

import cv2
import numpy as np

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "personaje/higgsfield"))
from pixelar import pixelar, mascara  # noqa: E402

W, H = 576, 1024


def fotogramas(mp4, fps):
    crudo = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(mp4), "-vf",
                            f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                            "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(crudo, np.uint8).reshape(-1, H, W, 3)


def main():
    mp4, nombre, origen = sys.argv[1], sys.argv[2], sys.argv[3]
    fps = int(sys.argv[4]) if len(sys.argv) > 4 else 30
    cab = json.loads((RAIZ / "personaje/higgsfield/ok/cabezas.json").read_text())[origen]
    x, y, w, h = int(cab[0] * W), int(cab[1] * H), int(cab[2] * W), int(cab[3] * H)
    frames = fotogramas(mp4, fps)
    sal = RAIZ / "video/clips" / nombre
    sal.mkdir(parents=True, exist_ok=True)
    for f in sal.glob("*.webp"):
        f.unlink()
    plantilla = frames[0][y:y + h, x:x + w].copy()
    previa = []
    for i, fr in enumerate(frames):
        img = fr.copy()
        if i:
            # busca la cabeza cerca de donde estaba
            m = 60
            x0, y0 = max(0, x - m), max(0, y - m)
            zona = fr[y0:min(H, y + h + m), x0:min(W, x + w + m)]
            r = cv2.matchTemplate(zona, plantilla, cv2.TM_CCOEFF_NORMED)
            _, val, _, (bx, by) = cv2.minMaxLoc(r)
            if val > 0.35:
                x, y = x0 + bx, y0 + by
                plantilla = (0.7 * plantilla + 0.3 * fr[y:y + h, x:x + w]).astype(np.uint8)
        alfa = mascara(fr)
        mx, my = int(0.12 * w), int(0.10 * h)
        pixelar(img, x - mx, y - my, w + 2 * mx, h + 2 * my, alfa=alfa)
        rgba = np.dstack([img, cv2.GaussianBlur(alfa, (3, 3), 0)])
        cv2.imwrite(str(sal / f"{i:03d}.webp"), rgba, [cv2.IMWRITE_WEBP_QUALITY, 80])
        a = alfa.astype(np.float32)[:, :, None] / 255
        previa.append((img * a + 247 * (1 - a)).astype(np.uint8))
        print(f"\r{nombre}: {i + 1}/{len(frames)}", end="", flush=True)
    print()
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                          "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                          "-crf", "22", str(RAIZ / "video/clips" / f"{nombre}.mp4")], stdin=subprocess.PIPE)
    p.communicate(np.stack(previa).tobytes())
    (sal / "info.json").write_text(json.dumps({"fps": fps, "n": len(frames)}))


if __name__ == "__main__":
    main()
