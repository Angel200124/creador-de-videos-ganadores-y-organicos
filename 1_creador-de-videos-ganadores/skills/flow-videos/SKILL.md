---
name: flow-videos
description: Genera en Google Flow (imágenes Nano Banana + clips Veo 3.1 Lite) CUALQUIER toma para los anuncios de TU MARCA - presentador o doctor hablando, testimonio UGC, producto héroe, manos usando el producto, escenas de mamá/niño/problema-solución, B-roll, ganchos visuales e imágenes sueltas - y entrega SOLO los clips revisados y ordenados (clip1..clipN). Úsala siempre que el usuario pida hacer, generar o crear videos, clips, tomas o imágenes con IA para la tienda, o un "video de referencia para Genjutsu".
---

> **Carpeta del kit:** `{{KIT}}`. Las rutas de esta skill salen de ahí. `herramientas/`, `plantillas/`, `conocimiento/` y `ejemplos-de-codigo/` están en `{{KIT}}/1_creador-de-videos-ganadores/`; `MARCA.md`, `productos/` y `trabajos/`, en la raíz.

# Videos con Google Flow — cualquier toma, hasta los clips y nada más

Probada con un presentador de 5 clips: todos dijeron su frase exacta a la primera. **El usuario pidió que se entregue la carpeta `clips-veo-originales/` con `clip1.mp4 … clipN.mp4` (y las imágenes, si hubo) y ahí se termine.**

**No hacer salvo que el usuario lo pida con palabras:**
- unir clips, recortar o sincronizar su voz, subtítulos, logo, chips, tarjeta de promo, música;
- montar en CapCut (skill `capcut-videos`) o pasar por Genjutsu.

El usuario edita el resto. Si pide el montaje completo, seguir `{{KIT}}/1_creador-de-videos-ganadores/CLAUDE.md` (§ Edición).

## Costo (decirlo siempre antes de generar)
| Qué | Créditos |
|---|---|
| Imagen Nano Banana | ~0 (unas 400 al día) |
| Clip Veo 3.1 Lite 720p, de 4, 6 u 8 s | **10** (cuesta lo mismo, así que pedir 8 s y que el usuario recorte) |
| Omni 1.2 Flash 720p | 3 por segundo. No acepta audio propio; usarlo solo si Veo no sirve |

- Sale del plan de Google del usuario (gratis: 50 créditos al día; AI Pro: unos 1.000 al mes; cambian, verificar en el menú de su foto de perfil). Decir cuántos quedan.
- No usar claves de API de pago para esto: todo va por la web de Flow con la sesión del usuario en Chrome.
- Usar Veo 3.1 **Lite** (Fast y Quality ya se retiraron). El agente de Flow trae por defecto **Omni y 16:9**: cambiar a **Veo 3.1 Lite, 9:16, x1** antes de pedir.

## 1. Plan de tomas (esperar el "sí")
- Si es un anuncio, primero van los ganchos con la cadena de skills de ganchos (skill `ganchos-visuales`). Si el usuario solo pide tomas sueltas, no hace falta.
- Mostrar una tabla con:
  - **#** · **tipo** (ver §3) · **qué se ve** · **frase** (si habla, ≤ 8 s ≈ 18–20 palabras) · **personaje / imagen de inicio** · **créditos**;
  - el **total** de créditos y cuántos quedarían.
- Frases que se dicen:
  - escritura normal para revisar; escritura fonética para el prompt (una marca con x, como "Lunexa", se escribe "Lunéksa"; "Múlti Omégas", "inmúne", "omega tres");
  - quitar lo que Meta rechaza o engaña: "como profesional de la salud", "Dr.", nombres o títulos de médico, curas, "sin efectos secundarios", antes/después de peso. Decir qué se quitó y por qué.
- **Esperar el "sí / genéralo".** Una corrección del plan no es una orden de generar.

## 2. Abrir Flow
- Usar Claude in Chrome. Si hay dos navegadores, preguntar cuál usar.
- Abrir una pestaña NUEVA en `https://flow.google.com` y luego "Nuevo proyecto". Si la pestaña da 0x0, la ventana está minimizada: abrir otra pestaña nueva.
- Flow se maneja con un **agente en el panel derecho**: se le escribe en español qué generar.
- "Confirmar antes de generar: **Siempre**" debe seguir encendido. Flow muestra el costo y espera "Aprobar". Aprobar solo lo que el usuario autorizó en el plan.
- Leer con `get_page_text` o `find`. Captura solo para mirar una imagen o un video, y nunca dos seguidas del mismo estado.
- Si aparece un aviso de privacidad o de términos, preguntar al usuario antes de aceptarlo.
- Para subir una foto real (producto o persona) usar la herramienta de subir archivo de Chrome. Fotos del producto: `productos/<producto>/fotos/`, reducidas a ≤ 1000 px.

## 3. Imágenes primero, después video
Cada personaje o escena empieza con **una imagen Nano Banana en 9:16 y 1 resultado**. Se revisa (es barata) y se usa como **primer fotograma** de todos sus clips: así el personaje, la ropa y el fondo quedan iguales en todas las tomas.

Al revisar cada imagen:
- un solo frasco;
- manos y dedos bien hechos;
- sin texto ni logos inventados;
- personas con piel real, sin cara de plástico.

Si algo falla, se regenera la imagen, nunca el video.

**Reglas que van en TODOS los prompts de imagen:** `Photorealistic vertical smartphone photo, UGC style, natural light, realistic skin texture, no text, no watermark, no logos, no subtitles.`

**Reglas que van en TODOS los prompts de video:**
- Siempre: `Vertical 9:16 smartphone footage, photorealistic. No music, no subtitles, no on-screen text, no logos.`
- Si NO habla: `Ambient sound only, nobody speaks.`

### Tipos de toma y su prompt base
Adaptar persona, producto y lugar. Lo que va entre [ ] se cambia.

**A. Presentador / testimonio hablando.** Probado; cambiar solo la frase entre comillas.
- Imagen:
  > A friendly Latin American man around 40 years old, short dark hair, clean shaven, wearing a plain light-blue button-up shirt (no lab coat, no name tag, no logos). He sits facing the camera in a bright, tidy home office with a plant and a bookshelf softly blurred behind him. He holds EXACTLY ONE plain white plastic supplement bottle with a white cap and a completely blank white label (no text, no logo) in his right hand at chest height, fingers wrapped around the lower half of the bottle so the label area stays fully visible. His left hand is relaxed and visible in frame. Medium shot from the waist up, eye-level, he looks straight into the lens with a warm, confident expression, mouth slightly open as if starting to speak. Soft natural window daylight.
- Video (Veo 3.1 Lite, 8 s, usando ESA imagen como primer fotograma):
  > Static tripod smartphone shot, no camera movement, no cuts. The same man talks directly to the camera like a UGC testimonial, speaking natural Latin American Spanish with a warm, confident male voice at a relaxed, natural pace, clear lip movements. He keeps holding the same single plain white bottle in his right hand the whole time, occasionally lifting it slightly toward the camera, and makes natural small gestures with his free left hand, natural blinking and head movement. No music, no subtitles, no on-screen text. He says: "FRASE".
- Con varias frases, pedirlas todas en un solo mensaje: "genera N videos separados… usa este prompt base sin cambiarlo y solo cambia la frase entre comillas. FRASES: Video 1: "…" Video 2: "…"".
- Para una mujer, cambiar man, male voice y his. Sin bata con nombre, diploma ni "Dr.".
- Si el usuario va a pasarlo por Genjutsu, el frasco va sin etiqueta, porque Genjutsu lo cambia por el real.

**B. Producto héroe.**
- Subir el packshot real como imagen de referencia o primer fotograma. Los modelos deforman las etiquetas, así que:
  - movimiento simple;
  - etiqueta de frente;
  - clip corto de uso.
- Si la etiqueta sale rara, avisar: el usuario pondrá el packshot real encima al editar.
- Prompt:
  > The exact bottle from the reference image stands on [a light wooden kitchen counter] next to [fresh fruit]. Slow smooth push-in toward the bottle, soft morning window light, shallow depth of field. The bottle keeps exactly the same shape, colors and label the whole time; nothing is added to it. Ambient sound only, nobody speaks.

**C. Manos usando el producto.**
> Close-up, handheld smartphone, slight natural shake. A [mother's] hands [open the bottle and place one gummy in a child's small open palm] on [a breakfast table]. Natural, unhurried movement, realistic fingers. Ambient kitchen sound only, nobody speaks.

**D. Escena de vida / problema → solución** (mamá, niño, familia, adulto mayor).
> Handheld smartphone footage at home, eye-level. [A tired Latin American mother sits at the dinner table while her 7-year-old son pushes his full plate away and crosses his arms.] Natural expressions, warm evening indoor light, candid documentary feel. Ambient sound only, nobody speaks.

- Si Flow bloquea por menores, mostrar al niño de espaldas, solo sus manos, o con más edad.
- Nada de hospitales ni diagnósticos.

**E. Gancho visual** (los primeros 1–2 s para frenar el dedo). Una acción rara o fuerte sacada de la cadena de ganchos:
> Extreme close-up, fast push-in, [a bottle drops onto a table and gummies bounce out in slow motion]. Punchy, high-contrast natural light. Ambient sound only, nobody speaks.

**F. B-roll / ambiente.** Ingredientes, cocina con luz de mañana, frascos en un estante, paquete llegando a la puerta (envío gratis):
> Slow handheld pan across [a sunny kitchen counter with oranges, a glass of milk and a lunchbox]. Calm, bright, realistic. Ambient sound only, nobody speaks.

**G. Imágenes sueltas** para anuncio estático o portada: solo Nano Banana, sin video. Precio grande, vertical y sin botones falsos de WhatsApp: eso lo pone el usuario o la skill de imágenes.

### Generar
- Mandar **tandas de 4 a 5 videos** por mensaje: 13 juntos dan "Se produjo un error".
- Mandar al agente de Flow las tomas de un mismo personaje juntas, con el modelo, el formato y los segundos.
- Esperar a que estén todas. Revisar el avance con `get_page_text`, no con capturas.
- Abrir cada resultado y confirmar en el texto que usó el prompt tal cual.

## 4. Bajar, ordenar y revisar
1. **Pedir permiso para descargar**, por ejemplo: "N clips .mp4 de Flow, ~3–5 MB cada uno, más M imágenes, a Descargas".
2. En Flow, abrir cada resultado, tocar el botón **Descargar** (arriba a la derecha) y elegir la calidad original (720p).
3. Escribir `tomas.txt` en la carpeta del trabajo, una línea por toma y en orden:
   ```
   Si tenemos niños que no comen, que no suben de peso...
   - frasco en la cocina con push-in
   ¿Qué es lo que hacemos? Yo recurro y recomiendo...
   ```
   - Las tomas con voz llevan la frase en escritura normal.
   - Las tomas sin voz empiezan con `-` y una descripción corta.
4. Ordenar y revisar:
   ```
   python ~/.claude/skills/flow-videos/scripts/ordenar_clips.py tomas.txt "<carpeta>/clips-veo-originales" --minutos 30
   ```
   - Las tomas con voz se emparejan escuchando cada clip con Whisper. El informe dice **OK** o **REVISAR** (parecido < 0,80) y las palabras que no se oyeron. Un nombre de marca mal escrito suele ser error de Whisper, no del clip.
   - Las tomas sin voz se asignan en el orden en que se bajaron. Si un clip sin voz habla, sale "OJO, se oye voz" y conviene regenerarlo.
   - **FALTA** quiere decir que no hay clip para esa toma. Se regenera solo esa, con permiso, porque cuesta 10 créditos.
   - Correr sin `python -I`, porque con `-I` no encuentra `imageio_ffmpeg`.
   - Las imágenes se mueven a mano a `<carpeta>/imagenes/`.
5. Hacer **una sola** hoja de contactos de todos los clips para ver que el personaje sea el mismo, que haya un solo frasco y que las manos estén bien. ffmpeg se toma de `imageio_ffmpeg.get_ffmpeg_exe()`, no del PATH:
   ```
   ffmpeg -i clipN.mp4 -vf "fps=1/2,scale=240:-1,tile=4x1" hojaN.png
   ```

## 5. Entregar y PARAR
- Carpeta: la que diga el usuario. Si no dice, usar `trabajos/<producto>/<nombre>/clips-veo-originales/` (más `imagenes/`). Al Escritorio solo si él lo pide.
- Mensaje corto al usuario:
  - dónde quedó;
  - una línea por clip (OK, REVISAR o sin voz);
  - créditos gastados y cuántos quedan;
  - el nombre del proyecto de Flow, donde quedan las imágenes de los personajes.
- No ofrecer el montaje. Si él lo pide, ver el inicio de esta skill.
- Si se aprendió algo nuevo (un prompt que falló, un bloqueo de Flow), anotarlo en `conocimiento/LECCIONES.md`.

## Problemas conocidos
| Problema | Solución |
|---|---|
| Veo duplica el frasco | "EXACTLY ONE … single bottle" en imagen y prompt; regenerar la imagen antes de los clips |
| Etiqueta deformada | packshot real de referencia, movimiento simple; si sigue mal, el usuario la tapa al editar |
| Marca mal pronunciada | escritura fonética dentro de las comillas ("Lunéksa" para "Lunexa") |
| Frase muy larga: la corta o acelera | ≤ 18–20 palabras por clip de 8 s |
| Toma sin voz que habla | "Ambient sound only, nobody speaks." al final del prompt |
| Personaje distinto entre tomas | misma imagen como primer fotograma en todos sus clips |
| De 9:00 a 12:00 (Ecuador) Flow no deja generar | esperar o probar más tarde |
| El presentador graba en selfie con la mano rara | "static tripod shot, both hands free and visible, not a selfie" |
| Dos personas en cuadro: mueve la boca la equivocada | **una sola persona habla por clip**; las demás "keep their lips pressed together" |
| Aparece una pantalla de app falsa al final | "absolutely no buttons, no app interface, no phone screen"; recortar la cola |
| Aparece un frasco en la mano sin pedirlo | "her hands are empty" |
| El frasco girando deforma la etiqueta | no pedir giros completos: frasco quieto y se mueve la cámara |
| "tab not in group" o pestaña rara | volver a leer `tabs_context_mcp` y usar una pestaña nueva |
