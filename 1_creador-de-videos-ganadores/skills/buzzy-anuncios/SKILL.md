---
name: buzzy-anuncios
description: Crear videos de anuncios profesionales con Buzzy (Seedance 2.5 / Kling / Nano Banana) que atacan el dolor del cliente, y armarlos con editor.py (cortes rápidos, subtítulos TikTok, frasco real, precios). Usar siempre que el usuario pida videos, creativos, ganchos o anuncios con Buzzy para cualquier producto.
---

> **Carpeta del kit:** `{{KIT}}`. Las rutas de esta skill salen de ahí. `herramientas/`, `plantillas/`, `conocimiento/` y `ejemplos-de-codigo/` están en `{{KIT}}/1_creador-de-videos-ganadores/`; `MARCA.md`, `productos/` y `trabajos/`, en la raíz.

# Videos de anuncios con Buzzy

Junta en un solo flujo:
- lo que aprendimos con el colágeno (8 oct 2026);
- las skills de prompts de Seedance instaladas (`seedance-social-hook`, `seedance-ecommerce-ad`, `seedance-product-360`, `seedance-3d-cgi`, `seedance-motion-design-ad`);
- el editor propio (`ejemplos-de-codigo/colageno/editor.py`).

## 0. Primero, el gancho (regla fija desde el 9 oct)

Antes de escribir el prompt, pasa por `ganchos-visuales`:
- elige el mecanismo y la familia visual;
- llena la ficha del primer cuadro;
- cuando el prompt esté listo, revísalo con `prompt-preflight-qa` antes de gastar créditos.

## 1. Estrategia (regla del usuario, 8 oct)

**Atacar el dolor, no listar características.** El anuncio muestra un problema cotidiano que la gente reconoce al instante y después la solución con el producto. Los ingredientes van en UNA línea, nunca como protagonistas.

Estructura de cada video (15–25 s):

| Tramo | Qué pasa |
|---|---|
| 0–2 s · DOLOR | Una escena del día a día que duele o frustra, mostrada (no dicha), con 3 cortes, zoom de golpe y sacudida. Ejemplos: el polvo que no se disuelve, la uña que se quiebra al abrir una lata, el cabello opaco en el espejo. |
| 2–5 s · AGITAR | 2–3 tomas más del mismo problema y cómo se siente ("y a batir todos los días…"). |
| 5–8 s · GIRO | Transición fuerte (barrido o destello) a la solución: el producto entra como héroe. |
| 8–14 s · SOLUCIÓN | La persona con el problema resuelto en su día a día: cápsulas con agua, sonrisa, energía. |
| Cierre | La persona escribe en su celular (pantalla de espaldas a la cámara, sin logos de apps) y la voz dice **"Pídelo por WhatsApp en [Marca]: envío gratis, pagas al recibir."** Los precios se ponen en la edición. |

**Regla del usuario (9 oct):** todo video y todo master prompt cierra diciendo que se consigue por WhatsApp en TU MARCA.
- En el texto de la voz la marca se escribe como nombre propio ("Mimarca", no "MIMARCA"), para que la IA no la deletree.
- Agrega la pronunciación por sílabas: "mi-MAR-ca", "guats-ap".
- En pantalla no va ningún botón falso de WhatsApp (CLAUDE.md); lo dice la voz.

**Logo TU MARCA en todo video (regla del usuario, 9 oct):** se usa el logo real de `MARCA.md`, puesto encima del video. Nunca se le pide a la IA que lo dibuje, porque deforma las letras.
- Debe verse chico arriba a la izquierda durante todo el video y grande en el cierre. `editor.py` ya lo hace en `logo()` y `cierre()`.
- Cada prompt termina con "no logos (the brand logo is added later in editing)" y pide dejar libre el tercio de arriba en los últimos 3 s.
- Si el usuario arma el video él mismo, va en CapCut como Superposición.

**Cumplimiento** (CLAUDE.md y Meta):
- Dolor cotidiano, nunca una enfermedad: nada de artritis, osteoporosis, caída del cabello como enfermedad o TDAH, ni "dolor de rodillas" como promesa.
- Solo "apoya / contribuye / ayuda a mantener". Nada de "menos arrugas", "rejuvenece", "quita", "cura", antes/después, médicos falsos ni testimonios inventados.
- No preguntar por atributos personales ("¿tienes más de 40?"). Mostrar el problema y nombrarlo en general.
- Registro sanitario: solo si está confirmado. Etiqueta real siempre: el frasco que se lee en el video es el packshot real, puesto por el editor.

## 2. Prompts maestros (Seedance 2.5)

Lee la skill `seedance-social-hook` (gancho de 2 s) y `seedance-ecommerce-ad` (plantilla de producto) y escribe el prompt así:
- **En inglés**, 9:16, por tramos de tiempo: `[0.0-0.8s] …`.
- **Cámara explícita en cada toma:** snap zoom, whip pan, orbit, push-in, ultra slow motion, macro.
- **Tomas de 0.5–1.5 s** y una persona latina coherente en todo el video.
- **Siempre "No on-screen text, no captions, no logos, no dialogue":** el texto y la voz los pone el editor.
- **Producto:** pasa `referencias-frasco-packshot.png` como `image_urls` y pide "the EXACT bottle from the reference image, keep the label unchanged". Aun así, el frasco nítido del cierre lo pone el editor.
- **Lo que aprendimos el 9 oct** (3 videos de Seedance 2.5, todos bien a la primera):
  - Con `<<<image_1>>>` la etiqueta sale casi perfecta.
  - **La IA copia la etiqueta en otros objetos** (un tarro, una lata, la repisa) y en las tomas del "problema", lo que haría ver nuestro producto como el malo. Agrega siempre: "This label belongs ONLY on that bottle: never print it on any other object" y "the bottle appears ONLY from the turn onward; in the problem shots there is no purple label".
  - **A veces escribe texto aunque se le prohíba** (salió "EVÍO GRATIS / PAGAS AL RECIB"). Revisa siempre el cierre.
  - **La voz arranca entre 1 y 1.9 s tarde.** Pide "Start the voiceover right at the first frame" y corrige lo que falte en la edición.
  - La voz en español de Seedance es natural y dice bien la marca y "WhatsApp". Se confirma con Whisper sin pista (`prompt`).
  - El celular a veces termina mostrando la pantalla con letras inventadas: corta antes.
- **Lo que aprendimos el 9 oct con las gomitas** (`ejemplos-de-codigo/gomitas/buzzy-oct/`):
  - **La voz puede pronunciar mal palabras clave** ("distrate", "magnismio" en vez de "magnesio"). Revisa SIEMPRE cada frase con Whisper sin pista y con 2 modelos (`whisper-large-v3` y `-turbo`); si los dos oyen mal el nombre del producto, no se regenera: `editar_gomitas.py` le pone voz nueva de Edge (es-EC, gratis) con música y efectos propios y usa los tiempos de palabra de Edge para los subtítulos.
  - una marca que empieza con N después de "en" se oye cortada en Edge (se juntan las dos n): parte la frase con una micro pausa ("en | Nuvia").
  - **La IA puso un escudo con un panda (como el de la etiqueta) en la camiseta del niño**: se reencuadra o se difumina siguiendo su recorrido (`difuminar`). En el prompt: "plain school polo without any emblem".
  - El "giro" no siempre cae donde lo pediste (salió a los 7.4 s, no a los 6): mide los cortes y mueve la voz al giro real para que el producto se nombre cuando aparece.
  - Aunque se pida, la cara de la mamá queda en el tercio de arriba en el cierre: la tarjeta con el logo y los precios va ABAJO (`capa_cta` de `editar_gomitas.py`).

Ejemplos listos: `plantillas/`.

## 3. Operar Buzzy (plan Basic)

- **1 tarea a la vez.** Manda UNA generación, consulta `get_task` hasta `TASK_STATE_SUCCEEDED` y recién ahí manda la siguiente. El 8 oct se mandaron 13 juntas y todo se trabó horas.
- **Los créditos se cobran al mandar**, no al terminar: el plan Basic trae 2000 créditos al mes. Nunca reenvíes una tarea "trabada": se cobra otra vez. Si una tarda más de 30 min, pide al usuario que mire el proyecto en buzzy.now (ícono de carpeta) y el saldo (⚡ arriba a la derecha), y que escriba al soporte (burbuja amarilla) si sigue igual.
- **Antes de generar**, dile al usuario cuántas tareas vas a mandar.
- **Modelos:** `list_model` y copiar sus valores.
  - Video: Seedance 2.5 (`9:16`, `720p`, 4–30 s).
  - Animar una foto: Kling 3.0 (`image_urls`).
  - Imágenes: Nano Banana Pro (`4:5` / `9:16`, `2K`), que es fiel a la etiqueta si le pasas la foto real.
- **Subir referencias:** `UploadFile` → `curl -X PUT -H 'If-None-Match: *' -H 'Content-Type: …' --upload-file <ruta> '<upload_url>'` → `ConfirmFileUpload`.
- **Tiempo:** cada Seedance 2.5 de 15 s tardó de 10 a 15 min. Mientras tanto se edita el anterior, y se espera con un temporizador en segundo plano (`sleep 150` con `run_in_background`).
- **Bajar resultados** a `trabajos/<producto>/clips/` con curl.

## 4a. Clip de Buzzy con voz → `buzzy-v2/editar_buzzy.py` (costo $0, el flujo del 9 oct)

Cuando Seedance trae la voz y la música, no se corta en pedazos: se respeta el clip y se le pone encima lo nuestro.
- **Subtítulos:** Groq Whisper con tiempos por palabra; la puntuación y la ortografía salen del guion.
- **Gancho:** escrito arriba en los primeros ~2 s.
- **Logo:** chico arriba a la izquierda.
- **Cierre de WhatsApp:** el logo grande y los precios en el tercio de arriba.
- **Pantalla final:** la de `editor.py`, con el frasco real.

Cada video se configura en `VIDEOS` del script:
- `guion`, `gancho`, `hasta`, `emojis`;
- `reencuadres` `(t0, t1, z0, z1, fx, fy)`: acerca la cámara para sacar del cuadro lo que no debe verse;
- `retime` `[(desde, hasta, dura_salida)]`: cambia el ritmo de tramos para que la imagen calce con la voz;
- `adelanto_audio`: adelanta la voz si arrancó tarde;
- `cta_desde`: cuándo entran el logo grande y los precios;
- `cta_panel`: tarjeta crema que tapa texto inventado por la IA;
- `sub_arriba`: sube los subtítulos para no tapar la etiqueta.

**Flujo de revisión:**
1. Hoja de cuadros (`fps=2,tile=6x5`).
2. Cortes de escena.
3. Whisper con y sin pista.
4. Cuadros sueltos con las capas puestas.
5. Render.
6. Hoja del final.

Copia la función de cuadros sueltos de `cuadro_editado(..., demo=True)`.

## 4b. Lecciones del video UGC "5 frascos → 1" (10 oct, `ejemplos-de-codigo/colageno/buzzy-v3/editar_v3.py`)

- **El selfie UGC funciona a la primera** si el prompt pide "front-camera selfie", la mano pegada al lente y el evento del dolor escrito explícito (uña partida que se arranca + macro de respaldo).
- **Revisar que se rompa la UÑA y no el dedo (error real).** En la toma de cerca del suéter la uña quedó entera y la IA abrió la piel del dedo, como una herida. En la revisión hay que mirar a tamaño completo cada toma de dolor y preguntarse "¿qué parte del cuerpo se rompe?". Arreglo sin créditos: reemplazar la toma por cuadros (`INSERTOS`) con la uña que se quiebra en la lata de `buzzy-v2/clips/unas-gancho-v2.mp4`. En el prompt, evitar "snags… bends backwards… snaps" sobre tela: mejor un objeto duro (anillo de lata) y "the white tip of the nail cracks; the skin and finger stay intact".
- **Voz en dos mitades.** Seedance pronunció mal solo la segunda mitad ("uno solgo", "Novecas"). Se dejó la voz original de ella donde habla a cámara y, desde el giro, voz de Edge con música y efectos propios. El corte va en un silencio (mira la envolvente del audio) y se iguala el volumen de las dos voces por RMS.
- **Aunque pidas "narración, sin mover los labios", ella habla a cámara** en varias tomas. Por eso conviene que las frases de marca (la marca, precios) caigan en tomas sin labios (frasco, cápsulas, agua).
- **La voz puede seguir sobre la pantalla final**: "pagas al recibir" cae sobre el cierre, que muestra ese mismo texto desde el primer cuadro.
- **Un solo dedo levantado con los nudillos doblados se puede leer como una seña grosera.** Se arregla acercando la cámara (reencuadre 1.55→1.45 en 0–0.7 s) para que solo se vean la cara y la uña.
- **"Completely blank, no labels" no basta:** la IA igual escribe letras inventadas en los otros frascos. Se suaviza esa franja como si estuviera fuera de foco (`fuera_de_foco`).
- **Subtítulos:** la altura va por tramo (`SUB_Y`) para no tapar el logo, la etiqueta ni lo que tiene en la mano. Un subtítulo centrado choca con el logo de arriba a la izquierda si va a menos de y 450.
- **Precios durante el cierre de WhatsApp:** fila chica en y 1445 (dentro de la zona que sobrevive al recorte 4:5 del feed, y 285–1635) en vez de la tarjeta grande.

## 4c. Video explicativo con voz de hombre en dos estilos (10 oct, `ejemplos-de-codigo/colageno/buzzy-v4/editar_v4.py`)

- **Cuándo:** el usuario pide una voz que explica (narrador) y probar el mismo guion en varios estilos de imagen (novela, 3D…).
- **Buzzy solo pone la imagen, sin voz** ("There is no voice at all… she never speaks"), en clips de 20 s. La voz (Edge `es-EC-LuisNeural`, +4%), los subtítulos y todo lo demás van en la edición. Así ninguna palabra sale mal y el mismo audio sirve para todas las versiones. Whisper a ciegas: perfecto a la primera.
- **`editar_v4.py`:** un GUION común (línea de voz, pausa, subtítulos, número del dolor) y TOMAS por versión (clip, segundo, velocidad, zoom, foco, `cy` del subtítulo). Reusa `hero`, `ingred` y `end` de `editor.py`. Música suave en los dolores y con ritmo desde que aparece el frasco.
- **Estilo novela:** "look of a modern Latin American telenovela… shallow depth of field, soft dramatic key light". Sale muy bien, pero las escenas de noche quedan oscuras: aclarar con `eq=gamma` solo en esos tramos.
- **Estilo 3D:** "clearly mature, about 52" salió de 65–70 años (abuela). Para 45–55 pedir "about 45, only a few gray strands, youthful face, no deep wrinkles".
- **Revisión de dolores (otra vez):** en la novela el puño salió con bultos, como deformado; en 3D la uña se abrió con el interior rojo. Arreglo sin créditos: encuadrar fuera lo raro o cambiar la toma por la reacción de la persona (su cara al notarlo + el sonido). **No retocar píxeles:** recolorear el rojo de la uña falló 3 veces (mancha pálida, recuadro gris, bloques blancos en las sombras). Nunca dejar pasar algo que parezca herida o deformidad.
- **Primer cuadro:** sin transición `flash` en la primera toma (deja el cuadro 0 en blanco). El título va sobre el pecho o la bata (y 1120), no arriba, cuando la cara está en el tercio superior.
- **Menopausia (cumplimiento):** se nombra como etapa, en general; dolores como cambios ("pérdida de cabello", "articulaciones rígidas"); nada de depresión ni "solución"; el producto solo "apoya" y la frase de cierre es un dato de la etiqueta ("Fórmula completa, hecha en Estados Unidos").

## 4. Armado final con editor.py (costo $0)

`ejemplos-de-codigo/colageno/editor.py`. Para otro producto, copia la carpeta y cambia `VIDEOS`, `PACK`, precios y textos.
- **Tomas:** cada línea de voz lleva sus tomas (`src`, `t`, `sp`, `z`, `f`, `tr`, `shake`, `snap`). Los clips de Buzzy se cortan en pedazos de 0.5–1.2 s.
- **Tomas dibujadas:** `hero` (el frasco cae con rebote), `ingred` (etiquetas que saltan con la voz), `vs` (pantalla partida), `mapa` (marcas sobre una persona) y `end` (precios animados).
- **Subtítulos:** misma cantidad de palabras que la voz, con `*palabra*` en amarillo. Evita emojis compuestos (🙅‍♀️, 💇‍♀️): se parten.
- **Revisión antes de entregar:**
  - hoja de cuadros (`fps=2,tile`) mirando que nada tape el producto ni los textos (zona y 300–1420);
  - Whisper (Groq) para confirmar que la voz se entiende sobre la música;
  - portada del cuadro del gancho.
- **Entrega:** `trabajos/<producto>/PARA-SUBIR/`. El usuario sube los archivos a Ads Manager.
