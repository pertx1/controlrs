# Referencia: «app de trenzas» (33,5 s) — motion graphics para copiar

Vídeo de otra cuenta, guardado SOLO como referencia de estilo. No se publica nada suyo. Fotogramas en `frames/` y la hoja completa en `hoja.jpg`.

## Guion (estructura)
| s | Qué dice | Función |
|---|---|---|
| 0–4 | «¿Puedo lanzar una app… y conseguir 10.000 descargas el primer mes?» | Reto en forma de pregunta = gancho |
| 4–5 | «Ok.» | Respiro + cambio de plano (mano) |
| 5–8 | «Me llamo X y estoy creando Renza» | Quién + nombre del proyecto |
| 8–15 | Qué es + «mira, es muy simple, te lo explico» | Promesa de explicación |
| 15–28 | Cómo funciona en 4 pasos | Demostración visual (mapa, fotos, tarjetas) |
| 28–29 | «Aún está en construcción» | Honestidad |
| 29–32 | «Pero dime, ¿tú te la descargarías?» | Pregunta final, en pantalla morada |

## Efectos, en orden
1. **Gancho en sillón (0–2,6 s)**: fondo blanco casi lila (#F1EEF6), persona sentada al centro, ocupa la mitad de abajo. Subtítulo de UNA palabra cada vez, negro, sans bold ~44 px, encima de la cabeza.
2. **Palabra clave en serif gigante**: «APP» en serif cursiva negra enorme, montada sobre la cabeza. La palabra pequeña anterior («una») se queda arriba a la izquierda.
3. **CORTE A MORADO (2,6 s)**: el MISMO plano, pero con fondo violeta (#3A10C8 → #2A0A8F) y la persona iluminada en morado oscuro, en sombra. Texto blanco: la cifra en sans («10.000») más la palabra en serif cursiva («descargas»), alineado a la derecha. Luego «el primer» en sans y «MES» en serif. Dura ~1,3 s: es el golpe del gancho.
4. **Mano gigante (4–5,5 s)**: vuelta al blanco. Entra una mano enorme desde abajo (manga de la sudadera) y saluda; el texto «okey.» va al lado.
5. **Zoom al hablar**: en las frases importantes la persona se acerca (escala 1 → 1,25) y vuelve.
6. **Transición vertical**: la persona sale por abajo mientras baja un mapa desde arriba (empujón vertical, ~0,4 s).
7. **Mapa con pines**: mapa blanco en 3D suave con pines-chincheta que llevan fotos de caras y aparecen escalonados. Uno pasa a negro (hover) y luego a VERDE con brillo (seleccionado).
8. **Paneo lateral**: entra desde la izquierda una chica con el móvil (recorte sin fondo) y el mapa se va por la derecha.
9. **Tarjetas que saltan**: fotos con borde azul redondeado aparecen con pop desde la mano/móvil, apiladas; luego una burbuja «•••» de escribiendo.
10. **Emoji 3D sobre la cabeza**: un despertador rojo grande cuando habla de la hora/cita, y unas herramientas a los lados con «en construcción».
11. **Marca DETRÁS de la cabeza**: «renza.» en sans negra gigante con el punto de color; la cabeza tapa las letras (capa de texto entre fondo y persona). Encima, texto pequeño «aún está».
12. **Cierre morado**: pantalla violeta lisa (#2E1287) y palabras blancas una a una («tú te la…»). La última, «descargarías», en serif cursiva gigante que ocupa todo el ancho. Después, 0,3 s en negro.

## Ritmo
- Cambia el plano o el elemento cada 1–2 s.
- Sin música fuerte: la voz manda.
- Subtítulos de una sola palabra; las palabras clave pasan a serif gigante.

## Qué ya tenemos en `video/serie.py` y qué es nuevo
- Ya teníamos: gancho grande, serif cursiva con `*palabra*`, pantalla violeta y subtítulos.
- Nuevo: `morado` (corte a la persona iluminada en morado), `video` en la escena persona (clips de Kreo/Kling en movimiento), marca detrás de la cabeza, emoji sobre la cabeza y cierre morado palabra a palabra. Pruebas en `video/salida/pruebas/`.

## Música (copiada del patrón, no de la pista)
- 0–4 s: sin bajo ni bombo, solo algo suave bajo la voz.
- Justo antes del cambio de plano: 0,1 s de silencio total → entra el ritmo con bajo.
- Las notas caen a la vez que aparecen los textos.
- Final: vuelve arriba y corta seco.
- En nuestro motor: `video/musica_guion.py`. Cada guion tiene su propio tono, tempo, acordes y timbre (semilla = id), una nota por cada texto que aparece, y el golpe en el «morado» o en la 2.ª escena.
