# Creador de videos ganadores (anuncios)

Videos verticales 1080×1920 para vender un producto. Lea `../MARCA.md` (marca, precios, trato, límites) y `conocimiento/LECCIONES.md` antes de empezar.

## Flujo obligatorio
1. **Producto y comprador.** Foto real del frasco o caja, lo que dice la etiqueta, precio y qué duele. Si falta un dato, se pregunta; no se inventa. Skills: `customer-research`, `product-marketing`.
2. **Ganador de referencia.** Biblioteca de Anuncios de Meta, TikTok o reels. Señal: muchos días activo o muchas vistas. Se ve con `claude-real-video` y se desarma con `reference-decode` (o `rea-video`).
3. **Ganchos.** Cadena: `ganchos-visuales` → `pattern-router` → `hook-design` → `reference-decode` → `visual-hook`. Proponer 3 distintos y recomendar uno.
4. **Guion en tabla** (`plantillas/1-guion-recreado.md`): tiempo, voz, imagen, texto, qué cambia frente al video anterior, qué se quitó y **costo total**.
5. **Esperar «sí, genéralo».** Corregir el guion no es dar la orden.
6. **Material.** Primero lo gratis (`conocimiento/MODELOS-Y-COSTOS.md`): celular → imagen → Flow (`flow-videos`) → Higgsfield/Buzzy. Antes de pagar un clip, `prompt-preflight-qa`.
7. **Voz y tiempos.** `voz_gratis.py`, `voz_eleven.py` o `palabras_de_audio.py` si la voz viene en el clip.
8. **Edición.** Plan con `plantillas/2-plan-visual.md`, luego una de estas:
   - `herramientas/armar_anuncio.py`: MP4 directo. Es la opción normal.
   - `capcut-videos`: proyecto editable de CapCut llamado `CLAUDE <producto> v<n>`.
   - `ghost-editor`, `remotion-ads`, `video-shotcraft`: cuando se necesita algo que las otras no hacen.
9. **Revisión.** `revisar_anuncio.py` con `--guion`, y mirar la hoja de contactos. Se corrige antes de mostrarlo.
10. **Entrega** en `../trabajos/<producto>/PARA-SUBIR/`: el video y un `.txt` con texto principal, título y descripción.

Si el usuario pide **solo clips**, se entrega la carpeta de clips revisados y se para ahí.

## Herramientas (desde la raíz del kit)
| Comando | Qué hace | Costo |
|---|---|---|
| `python 1_creador-de-videos-ganadores/herramientas/voz_gratis.py guion.txt voz.mp3` | voz y tiempos por palabra | gratis |
| `…/voz_eleven.py guion.txt carpeta nombre=voice_id` | voz ElevenLabs | créditos |
| `…/palabras_de_audio.py clip.mp4` | tiempos de una voz ya grabada | gratis |
| `…/musica_gratis.py musica.wav 25 pop` | música propia, 11 estilos | gratis |
| `…/efectos.py carpeta` | whoosh, pop, ding, kaching… | gratis |
| `…/armar_anuncio.py plan/proyecto.json` | arma el anuncio (`--rapido`, `--tiempos`) | gratis |
| `…/poner_logo.py entrada.mp4 salida.mp4` | logo y línea legal sobre un video terminado | gratis |
| `…/revisar_anuncio.py video.mp4 --guion guion.txt` | control de calidad | gratis |
| `…/revisar_bocas.py` · `…/revisar_tono.py` | quién habla · si la voz de niño es de niño | gratis |

Ejemplo que corre sin pagar nada: `python …/herramientas/ejemplo/crear_prueba.py` y luego `armar_anuncio.py …/herramientas/ejemplo/proyecto.json`.

## Cómo debe ser el video
- 15 a 28 s. Dolor primero, producto como solución, precio grande, cierre por WhatsApp (o el canal de `MARCA.md`).
- Gancho en 2 s con 3 cortes; tomas de 0,5 a 1,2 s; subtítulos palabra por palabra; un momento héroe del producto.
- Logo real chico siempre y grande al cierre.
- Diferente del anterior: persona, casa, ritmo, música, subtítulos y cierre.
- Con las palabras del comprador, no de laboratorio. Los ganchos pueden ser fuertes y usar **todo** lo que la etiqueta dice.

## Límites
- Solo lo que dice la etiqueta o una fuente guardada. Nada de diagnosticar, curar ni prometer resultados.
- Nada de testimonios inventados, médicos falsos, «antes/después» del cuerpo ni cifras sin fuente.
- Suplementos: «Suplemento alimenticio · No reemplaza el tratamiento médico» en chico.
- Del ganador se copia la estructura; nunca sus clips, su voz ni su guion palabra por palabra.
- No se tapan ni borran marcas de agua.
- Una persona real solo aparece con su permiso; de menores, con el de sus padres.
- Ningún crédito, publicación ni campaña sin el sí explícito del usuario.
