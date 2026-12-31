# Lecciones de los videos hechos (leer antes de generar o editar)

Cada línea costó una toma repetida. Si aprende algo nuevo, agréguelo aquí con la fecha.

## Generar con IA
- **Imagen primero, video después.** La imagen es casi gratis y se corrige; el clip no. La misma imagen es el primer fotograma de todas las tomas de ese personaje.
- Una frase por clip, con palabras comunes. Los nombres raros se escriben como suenan.
- Todos los modelos deforman etiquetas: movimiento simple, frasco de frente, plano corto. En el plano héroe se usa la **foto real**, sin pegarla encima de manos (se nota).
- `EXACTLY ONE bottle` en imagen y video; si no, aparecen dos.
- La IA copia la etiqueta en otros objetos: `This label belongs ONLY on that bottle`.
- Aunque se prohíba, a veces escribe texto mal («EVÍO GRATIS»). Mirar siempre los últimos 2 segundos.
- Si el usuario dice «animado», quiere **3D estilo película animada**, no dibujo plano. Confirmar con una imagen antes de animar.
- Seedance: para mantener la voz entre clips, dar 4 s de la voz anterior como `audio_references`.
- Buzzy/Seedance: la voz arranca 1 a 1,9 s tarde; pedir `Start the voiceover right at the first frame`.
- Al corregir una toma con otro enfoque (encuadre, personas, número de clips), mostrar la propuesta y esperar el sí.

## Google Flow
- El agente trae por defecto Omni y 16:9: cambiar a **Veo 3.1 Lite, 9:16, x1**.
- Tandas de 4 a 5 clips. Con 13 juntos da error.
- A ciertas horas pico rechaza pedidos; se prueba más tarde.
- Si el texto no entra en el cuadro del agente desde código: `document.execCommand('insertText', false, texto)` con el cursor en `.ProseMirror`.
- Poner «Confirmar antes de generar: Siempre».

## Genjutsu (Higgsfield): cambiar el objeto de un video
- Modelo `hf_mult_replace_object`, videos de 4 a 30 s. Sirve para poner el frasco real en la mano de una persona generada.
- La toma de base lleva un frasco **blanco sin etiqueta**, visible y sin dedos encima.

## Voz
| Motor | Uso | Nota |
|---|---|---|
| **Edge** (`voz_gratis.py`) | pruebas y orgánico | `es-EC-LuisNeural`, `es-EC-AndreaNeural`, `es-MX-JorgeNeural`. Con edge-tts viejo da error 403: usar 7.3.1 o más nuevo |
| **ElevenLabs** (`voz_eleven.py`) | anuncio pagado | `eleven_multilingual_v2`, stability 0,45, style 0,35. El plan gratis **no** permite uso comercial; Starter sí |
| **Piper** `es_AR-daniela-high` | respaldo sin internet | «WhatsApp» se escribe «guásap» |

Voces latinas de ElevenLabs que gustaron: Enrique `iDEmt5MnqUotdwCIVplo` · Fernando `dlGxemPxFMTY7iXagmOj` · Alejandro `YKUjKbMlejgvkOZlnnvt` · Silvara `n3yMmKmTfVCEM13Kk2lp`. Deben agregarse a su biblioteca de voces. Escuchar siempre la muestra antes de gastar.
- Hacer 2 o 3 voces de la primera frase y que el usuario elija.
- La marca en minúscula («Nuvia», no «NUVIA») o la deletrea. Si empieza con N después de «en», poner micro pausa.
- Nunca clonar la voz de una persona sin su permiso.

## Edición
- Gancho de 2 s con 3 cortes. Después tomas de 0,5 a 1,2 s. Ningún tramo quieto.
- Subtítulos tipo TikTok: 1 a 3 palabras, la que suena en color. Corregir la ortografía contra el guion: Whisper escribe mal las marcas.
- Whisper marca la **primera palabra** 0,3 a 0,7 s tarde: adelantarla a mano.
- Logo real chico todo el video y grande al cierre. Nunca dibujado por IA.
- El producto es la **conclusión**, no el saludo: primero el dolor.
- Precio grande y claro. Nada de botones falsos de WhatsApp ni flechas de «toque aquí».
- Cada video con otra música, otros subtítulos, otro cierre.
- El signo ✓ no existe en Segoe UI Black: usar ✅ o dibujarlo.
- Audio final estéreo AAC, −14 a −16 LUFS. La música, muy por debajo de la voz.
- Música: la propia (`musica_gratis.py`) o con licencia guardada. «Gratis en internet» no es permiso para redistribuir ni para pautar.

## Revisar antes de entregar
1. `revisar_anuncio.py video.mp4 --guion guion.txt` (formato, volumen, negros, congelados, voz contra guion).
2. Mirar **una** hoja de contactos: manos, etiqueta, texto tapado, cambios de cara.
3. Dos personas en cuadro → `revisar_bocas.py`. Un niño que habla → `revisar_tono.py`.
4. Escucharlo una vez con audífonos y verlo una vez sin sonido.

## Anuncios (Meta)
- Meta agrupa anuncios parecidos: cambiar persona, primer cuadro y formato, no solo el texto.
- Primera línea del texto: «Envío GRATIS y pagas al recibir» (si es verdad en su tienda).
- No se pausa por el costo del chat: se mira el costo por **pedido** y si la ganancia sube.
- Meta rechaza: antes/después del cuerpo, señalar al lector («¿tienes ansiedad?»), diagnósticos, curas.
