# Gumroad paso a paso (fin de semana, ~45 min, con tu padre o tu madre)

**Por qué Gumroad:** sin cuota mensual (se lleva una parte de cada venta), entrega los PDF solo al pagar y no se mezcla con la tienda de tu marca de ropa.
**Todo a nombre de tu padre o tu madre:** la cuenta, los datos fiscales y el banco. Pide ser mayor de edad.
**Archivos que vas a necesitar** (están en el repositorio):

| Para | Archivo |
|---|---|
| Pack (9 €) | `producto/pack-prompts/salida/pack-pertx-web-y-tienda-con-ia.pdf`, `calculadora-margenes.xlsx`, `hoja-cuentas.xlsx` |
| Guía (19 €) | `producto/guia-negocio-ia/salida/guia-tu-primer-negocio-online-con-ia.pdf` |
| Portadas | `producto/gumroad/pack-portada.png`, `pack-miniatura.png`, `guia-portada.png`, `guia-miniatura.png` |
| Foto de perfil | `personaje/png/perfil.png` |

---

## 1 · Crear la cuenta (10 min)
1. Entra en **gumroad.com → Start selling**.
2. Regístrate con el **correo de Outlook de la marca** y una contraseña nueva. Guárdala en el gestor de contraseñas de tu padre o tu madre.
3. **Settings → Security**: activa la **verificación en dos pasos** con el móvil de tu padre o tu madre.

## 2 · Perfil (5 min)
1. **Settings → Profile**:
   - Nombre: `Pertx`
   - Usuario: `pertx` (tu tienda quedará en `pertx.gumroad.com`; si está cogido, `pertxbuild` o el que tengas en TikTok).
   - Foto: `perfil.png`.
   - Bio: `Construyo negocios desde 0 con IA. Todos los números, sin humo.`
2. **Moneda: euros (EUR)**, en los ajustes de la cuenta.

## 3 · Cobros (10 min, aquí tiene que estar tu padre o tu madre)
1. **Settings → Payments** (o «Payouts»).
2. País: **España**. Datos personales y fiscales **de tu padre o tu madre** (nombre, dirección, NIF).
3. Cuenta bancaria (IBAN) **a su nombre**.
4. Gumroad puede pedir verificar la identidad con el DNI: lo hace él o ella.
5. Preguntad a la gestoría cómo declarar lo que os pague Gumroad.

## 4 · Producto 1: el pack (10 min)
1. **Products → New product → Digital product**.
2. Nombre: `Tu web y tu tienda con IA` · Precio: **9 €**.
3. **Descripción** (copia y pega):
   > Los 10 prompts que uso para hacer webs en 2 horas con Claude o ChatGPT (sirve la versión gratis). Copias, pegas y cambias lo que va entre corchetes.
   >
   > **Qué incluye:**
   > - La web de un negocio en una sola página
   > - El plan antes de programar
   > - Cambios de uno en uno, sin romper nada
   > - Que se vea bien en el móvil
   > - Tu tienda online paso a paso
   > - Descripciones de producto que venden
   > - Precio y margen con números
   > - 10 ganchos para TikTok y Reels
   > - Guion de 15 segundos
   > - El mensaje para vender una web a un negocio
   >
   > **Además:** calculadora de márgenes y hoja de cuentas (Excel o Google Sheets) y un checklist para publicar tu web.
   >
   > No hace magia: si le das buena información a la IA, te da un buen resultado. Te enseño cómo. — Pertx
4. **Portada:** `pack-portada.png` · **Miniatura:** `pack-miniatura.png`.
5. **Content** (lo que reciben al pagar): sube los **3 archivos** del pack.
6. **Resumen del recibo** (si lo pide): `Gracias por comprarlo. Empieza por la página «Cómo usar los prompts». Cualquier duda, escríbeme por Instagram: @pertx.`
7. **Publish** y copia el enlace del producto.

## 5 · Producto 2: la guía (5 min)
1. **New product → Digital product** → Nombre: `Tu primer negocio online con IA` · Precio: **19 €**.
2. **Descripción**:
   > Lo que hice para pasar de 30 € a 5.000 € facturados en 3 meses con mi marca de ropa (2.700 € limpios), y cómo lo haría hoy con IA.
   >
   > **10 capítulos:** qué vender (y a quién), tu web en 2 horas, tu tienda online, precio y margen, bajo demanda antes que stock, contenido sin anuncios, tus primeros clientes por mensaje, mis errores (uno me costó 500 €), lo legal siendo joven y un plan de 30 días.
   >
   > Cada capítulo trae un prompt para copiar y una tarea de «Hazlo hoy». No es un método mágico: es mi experiencia, con lo que funcionó y lo que no. — Pertx
3. Portada `guia-portada.png`, miniatura `guia-miniatura.png`, y en **Content** el PDF de la guía.
4. **Publish** y copia el enlace.

## 6 · Probar que llega (5 min)
1. **Checkout → Discounts**: crea un código `PRUEBA` del **100 %**.
2. Compra el pack con ese código usando otro email (el de tu padre o tu madre) y comprueba que llegan los 3 archivos.
3. **Borra el código `PRUEBA`.**

## 7 · Conectarlo a la web (2 min)
1. **vercel.com** → proyecto **pertx-prueba** → **Settings → Environment Variables**:
   - `NEXT_PUBLIC_GUMROAD_URL` = enlace del pack
   - `NEXT_PUBLIC_GUMROAD_GUIA_URL` = enlace de la guía
2. Dile a Claude **«ya están los enlaces de Gumroad»** y la vuelve a subir. Aparecen los botones «Comprar».

## Más adelante
- **Afiliados de Gumroad** (Settings → Affiliates): que otros vendan tus productos y se lleven, por ejemplo, el 30 %.
- **Precio de la guía:** subir a 24–29 € cuando tenga opiniones.
