# Pertx con Higgsfield: imágenes «chico del sillón»

**Modelo:** Seedream 5.0 Flash (`seedream_5_0_flash`) a 1k, en vertical 9:16. Es el más barato que he encontrado: **0,5 créditos por imagen** (GPT Image 2.6 en calidad baja: 0,75; Nano Banana: 1).
**Coherencia:** primero se genera la imagen **base** (n.º 1). Las demás se generan con la base como referencia (`image_references`), para que salga siempre el mismo chico, la misma ropa y el mismo sillón.
**Cara:** el modelo no pixela bien de forma fiable. Por eso las imágenes se generan normales y **yo pixelo la cara en código** (`personaje/higgsfield/pixelar.py`, por hacer) antes de usarlas. Así ninguna imagen sale con la cara a la vista.
**Fondo:** blanco de estudio, para que encaje con el fondo de los vídeos sin recortar.

## Prompt base (n.º 1)

> Full-body photo of a young man in his late teens sitting relaxed in a black leather Barcelona-style lounge chair with chrome X legs, wearing an oversized plain black crewneck sweater, wide black trousers, black belt, silver wristwatch and tan suede boots, short messy dark brown hair, slim build. Pure white seamless studio background, soft even light, slight floor shadow, shot on 35mm, editorial minimalist, centered, 9:16. No logos, no text.

## Las situaciones (24 imágenes, ≈ 12 créditos)

| N.º | Situación | Para qué vídeos |
|---|---|---|
| 1 | Base: sentado, relajado, manos en los reposabrazos | todos |
| 2 | Explicando con una mano abierta | explicaciones |
| 3 | Señalando hacia arriba (a un texto) | ganchos, listas |
| 4 | Señalando a un lado | tarjetas, números |
| 5 | Inclinado hacia delante, codos en las rodillas, serio | «sin excusas» |
| 6 | Recostado, brazo detrás de la cabeza | «facturé…», calma |
| 7 | Mirando el móvil | redes, métricas |
| 8 | Portátil en las rodillas, escribiendo | IA, webs |
| 9 | Sujetando una camiseta negra doblada | marca de ropa |
| 10 | Sujetando una caja de envío de cartón | envíos, errores |
| 11 | Contando con los dedos (3) | «3 errores», «3 pasos» |
| 12 | Encogiéndose de hombros | errores, «no lo sé» |
| 13 | Celebrando con el puño | logros |
| 14 | Mano en la barbilla, pensando | preguntas |
| 15 | Brazos cruzados, firme | mentalidad |
| 16 | De pie junto al sillón, de cuerpo entero | variedad |
| 17 | De pie, andando hacia la cámara | entradas |
| 18 | De espaldas, mirando una pared blanca | misterio, finales |
| 19 | Con una libreta y un boli, apuntando | «si no lo apuntas…» |
| 20 | Con una plancha de calor sobre una mesa blanca | DTF, producción |
| 21 | Con unos billetes no: **monedas** en la mano | dinero (sin fajos) |
| 22 | Tapándose la cara con la mano (error) | errores |
| 23 | Saludando a cámara | despedidas, CTA |
| 24 | Dedo en los labios, «secreto» | ganchos |
