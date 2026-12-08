# Estilo de referencia ("Content 101") — cómo copiarlo

Sacado de 3 vídeos de referencia (115 s, 100 s y 40 s) analizados frame a frame (1 fps),
con transcripción por palabra, separación voz/música (demucs) y espectrograma.

## 1. Estructura
1. **Gancho en el segundo 0**: frase de contraste o dato ("200k en menos de 2 meses", "todos te dicen que publiques… nadie te dice cómo").
2. **Marco de serie**: "esto es la parte X de mi serie ___ donde te ayudo a…" con mano real haciendo el número (✌️ = parte 2, ☝️ = parte 1).
3. **Una metáfora / marco con pasos** (4 círculos, ciudad → edificio → planta → habitación, bucle abierto).
4. **Un ejemplo que acompaña todo el vídeo** (el entrenador de fútbol): cada paso del marco se aplica al ejemplo.
5. **Escalera de premio por paso**: "top 90% → 50% → 10% → 1%" con un podio que sube.
6. **Pantallazos "reales"** de herramientas (Notas, Google Trends, Reddit, Analytics, chat) que se rellenan mientras habla.
7. **Cierre con gancho**: "ya sabes dónde encontrarme para la parte 3" o "lo acabo de usar contigo. Vuélvelo a ver."

## 2. Voz y ritmo
- ~4 palabras/segundo (vídeo corto ~3,6). La voz empieza en 0,0 s. Casi sin pausas (>0,4 s solo 4-6 por vídeo).
- Tono de colega listo, frases cortas, una idea por frase.
- Volumen final ≈ −16 LUFS.

## 3. Pantalla
- **Fondo**: blanco roto / gris muy claro (#f7f6f9). Formato 9:16.
- **Color de acento único**: violeta intenso (#2E0A9E). Todo lo que importa se pinta de ese violeta.
- **Golpes violeta a pantalla completa** con texto blanco grande ("pero ahora…", "así que…", "honestamente…") — 1 cada ~10-15 s, siempre antes de un giro.
- **Subtítulos**: 1-4 palabras, centrados, en la parte baja (≈ 60 % de alto), sans negrita oscura pequeña. Se cambian con cada golpe de voz.
- **Palabra gorda**: 1 cada ~5-8 s, una palabra enorme (sans 900 o serif cursiva negra) arriba ("so good.", "tough.", "paid", "rest.").
  Mezcla sans negra + serif cursiva en la misma frase ("your *broad* niche", "spend *money*").
- **Persona real** (cara pixelada) sentada en un sillón sobre fondo blanco: abre, cierra y aparece en los giros.
- **Manos reales recortadas** (✌️, ☝️, 👉, dinero en la mano).
- **Mascota**: bolita gris oscuro (a veces con gorra) + multitud de bolitas grises/de colores. Es "el creador" del ejemplo.
- **Diagramas finos**: líneas de 2 px gris oscuro, un elemento se resalta en violeta (relleno o trazo).
- **Movimiento continuo**: casi no hay cortes (≈1 corte cada 5 s); todo entra con escala/zoom suave, la cámara hace zoom a un detalle y vuelve.

## 4. Sonido
- **Música de fondo** casi todo el rato (89-96 % del tiempo) y **alta**: solo 1-4 dB por debajo de la voz. Muy grave (75-83 % de la energía < 150 Hz) con una melodía tonal sobre 1,1-1,2 kHz.
- **La música se corta en seco** en los momentos clave (tras el gancho, en cada golpe violeta, en la revelación final) y vuelve al siguiente golpe.
- **Efectos**: ~5 por cada 10 s, uno por animación: whoosh/swish (la mayoría), pop/click cortos y "ding" en los aciertos/revelaciones.

## 5. Cómo lo aplicamos a PERTX
- Serie propia: **"Emprender siendo menor"** — parte 1, 2, 3… (mismo marco y cliffhanger).
- Ejemplo que acompaña: **la marca de ropa** (lo real) y la app marketplace.
- Mascota = bolita con gorra = "tú" (el que empieza). Persona en sillón = PERTX (siempre pixelado).
- Datos solo reales; si no hay número real, se usa el marco sin cifras.
- **REGLA (08/12): TODOS los vídeos se hacen con este estilo** (`video/serie.py`), sin excepción: valor de las 14:00, diario de las 19:00 y series.
  - Serie larga: 40-90 s. Valor y diario: 20-40 s con el mismo lenguaje (gancho en 0 s, golpe violeta, palabra gorda, mascota, pantallazos, música con cortes, efectos).
  - El motor antiguo (`video/montar.py`) queda solo para rehacer cosas viejas.
- El carrusel "contraste" (nuevo vs gastado) copia el carrusel de referencia: `video/carruseles.py`, `"estilo": "contraste"`.

## 6. Decisiones del 08/12 (tras mirar TikTok)
- **No inventar**: solo los recursos de la referencia. Probados y descartados por Pertx: fondo de puntos, halos, rayos, barridos, subtítulos en píldora.
- **Subtítulos SIEMPRE en violeta** (Pertx, 08/12).
- **Inicio SIEMPRE con una foto de la silla** (cualquiera) (escena `persona`), sin pantalla violeta al principio (Pertx, 08/12). El campo `portada` ya no se usa. Las escenas `grande` van a pantalla completa violeta.
- **Los motion graphics explican la idea** (como s01): `margen`, `ojo`, `cascada`, `comenta`, `escalera`… Poca persona + texto.
- **Zoom de cámara a un detalle** (como la referencia): automático en `lineas`, `hoja`, `barra` y `chat`; manual con `"foco": [t, x, y, escala, t_vuelta]`.
- Portada en Metricool: `videoCoverMilliseconds` 100.
