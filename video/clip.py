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
    # 1) máscaras de todos los fotogramas y suavizado en el tiempo (sin parpadeo)
    alfas = []
    for i, fr in enumerate(frames):
        alfas.append(mascara(fr))
        print(f"\r{nombre}: máscara {i + 1}/{len(frames)}", end="", flush=True)
    print()
    def suave(i):   # mediana con el fotograma anterior y el siguiente
        if 0 < i < len(alfas) - 1:
            return np.median(np.stack([alfas[i - 1], alfas[i], alfas[i + 1]]), axis=0).astype(np.float32) / 255
        return alfas[i].astype(np.float32) / 255
    previa = []
    for i, fr in enumerate(frames):
        img = fr.astype(np.float32)
        a = suave(i)
        # 2) borde limpio: se aprieta un poco la máscara y se quita el blanco del fondo que se ha colado en el borde
        a = np.clip((a - 0.12) / 0.8, 0, 1)
        a = cv2.GaussianBlur(a, (3, 3), 0)
        fondo = np.median(fr[a < 0.02].reshape(-1, 3), axis=0) if np.any(a < 0.02) else np.array([245, 245, 245])
        borde = (a > 0.02) & (a < 0.98)
        aa = np.maximum(a, 0.05)[:, :, None]
        limpio = np.clip((img - (1 - aa) * fondo) / aa, 0, 255)
        img[borde] = limpio[borde]
        img = img.astype(np.uint8)
        if i:
            # 3) busca la cabeza cerca de donde estaba
            m = 60
            x0, y0 = max(0, x - m), max(0, y - m)
            zona = fr[y0:min(H, y + h + m), x0:min(W, x + w + m)]
            r = cv2.matchTemplate(zona, plantilla, cv2.TM_CCOEFF_NORMED)
            _, val, _, (bx, by) = cv2.minMaxLoc(r)
            if val > 0.35:
                x, y = x0 + bx, y0 + by
                plantilla = (0.7 * plantilla + 0.3 * fr[y:y + h, x:x + w]).astype(np.uint8)
        a8 = (a * 255).astype(np.uint8)
        mx = int(0.12 * w)
        pixelar(img, x - mx, y - int(0.10 * h), w + 2 * mx, int(h * 1.12), alfa=a8)
        rgba = np.dstack([img, a8])
        cv2.imwrite(str(sal / f"{i:03d}.webp"), rgba, [cv2.IMWRITE_WEBP_QUALITY, 82])
        af = a[:, :, None]
        previa.append((img * af + 247 * (1 - af)).astype(np.uint8))
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                          "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                          "-crf", "22", str(RAIZ / "video/clips" / f"{nombre}.mp4")], stdin=subprocess.PIPE)
    p.communicate(np.stack(previa).tobytes())
    (sal / "info.json").write_text(json.dumps({"fps": fps, "n": len(frames)}))


if __name__ == "__main__":
    main()
