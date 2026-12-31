---
name: piloto-organico
description: Hacer contenido orgánico para una marca (reels, TikTok, shorts) de principio a fin y gratis - buscar lo que funciona, escribir guiones, montar el video por código con fotos y clips reales, voz y sonido, revisarlo y dejarlo en el panel para que el usuario apruebe. Úsala cuando pida "más videos orgánicos", "la semana siguiente", "ideas para reels", o mejorar un video del panel. No es para anuncios pagados ni videos con actores IA (eso es flow-videos).
---

> **Carpeta del kit:** `{{KIT}}`. Las rutas de esta skill salen de ahí. `herramientas/`, `plantillas/`, `conocimiento/` y `ejemplos-de-codigo/` están en `{{KIT}}/1_creador-de-videos-ganadores/`; `MARCA.md`, `productos/` y `trabajos/`, en la raíz.

# Piloto orgánico

Base: la carpeta `{{KIT}}/2_videos-organicos/organico/`. Leer antes `2_videos-organicos/CLAUDE.md` y `MARCA.md`.

## Regla número uno
La primera tanda se rechazó: "se ven bien pero no veo que tengan algún sentido con nuestros productos". **Todo video gira alrededor de un producto de la tienda**, que se ve en la mano, en uso o en primer plano. La historia nace del problema que ese producto toca, no de un tema suelto con el producto pegado al final.

## Primero el dolor
"La idea es atacar dolores y situaciones que viven los padres día a día y traerles los productos que les dan soluciones", "mostrar todo tipo de dolores". Elegir de `organico/guiones/BANCO-DE-DOLORES.md` (24, con primera frase, producto y estilo). Orden: dolor en vivo → lo que ya intentó → producto resolviéndolo → un llamado. Guion aprobado antes de renderizar el video completo.

## Herramientas de escena (US$ 0)
Repos en `~/.claude/video-repos/`; sus skills quedan enlazadas en `~/.claude/skills`. Todo se dibuja por código en la computadora. Se usan para el DOLOR; el producto siempre va con foto o clip real.
- **Antes de renderizar (sims, vox, low-poly):** `export HYPERFRAMES_BROWSER_PATH="C:/Program Files/Google/Chrome/Application/chrome.exe"`; en Windows el navegador propio de HyperFrames puede no arrancar.
- **`/sims`** (la mejor para dolores): casa vista desde arriba, barras que se vacían, mensaje. Escena propia lista: `motor/escenas/no-se-duerme/` (papá, niño a escala .6, cara `happy`, reloj); copiarla para otras. Comando: `PYTHONUTF8=1 python ~/.claude/skills/sims/build.py X.sims.json --snap 0.6,2.2`. OJO: `pose()` fija la posición del personaje en metros del mundo; no olvidar `renderer.render`. Usar la estrella propia, no el rombo verde (es de The Sims), ni nombrar el juego.
- **`/papercraft`**: libro de cuento en papel (miedo a la oscuridad). `capture.py <proyecto> clip:timeline=10,30 --size reel --audio`. Copiar `assets/lib` y `examples` dentro del proyecto y poner `"papercraft/": "./"` en el importmap.
- **`explainer-video`**: 133 estilos, vertical en ~5 s de render: `node ~/.claude/video-repos/explainer-video/core/cli.mjs render <estilo> --aspect 9:16 --out a.mp4`. Útiles: `casually-minimal-doodle` (muñecos), `domino-chain-3d`, `receipt-expose-scroll` (factura), `quiz-countdown-hook`.
- **`/low-poly`, `/vox`**: probadas con imágenes. **`/stick-figure`**: pide un modelo de voz de ~1 GB; no la hemos probado. **`line-art-animation`**: exportar con `CHROME="C:/Program Files/Google/Chrome/Application/chrome.exe"`.
- **`rea-video`**: desarma un video viral toma por toma: `~/.claude/video-repos/rea-video/.venv/Scripts/rea-video decompose v.mp4 -o dir --no-vlm --no-asr --no-ocr --no-packaging --no-stems --lang en` (~1 min). Sin modelo de visión dice "IA" aunque sea real: mirar `storyboard.jpg`. No hace falta instalar ChatCut (patrocinador).
- No instaladas: ComfyUI, ACE Music y Voicebox (piden tarjeta gráfica NVIDIA), Popost, Cinecode, HyperFrames, Manim, Blender MCP, Scarlet, NeonClipping. three.js, Remotion y FFmpeg ya estaban.

## Escenas del dolor DENTRO de nuestro motor : usar esto primero
Grabar con las skills de arriba es lento y no sigue la voz; se copió su estilo al motor (`motor/videos/<id>.js`), con cada gesto pegado a la palabra. Ejemplos para copiar, NO repetir el mismo estilo dos días seguidos:
- **Casa de videojuego 3D**: `lib/casa.js` → videos 1 y 5. **Muñecos de palitos**: `lib/palitos.js` → video 2. **Cartulina recortada** (función `pieza`): video 3. **Dibujo de línea** que se dibuja solo: video 4. **Celular/galería**: video 6. **Pelea de píxeles por asaltos**: video 7. **Globos que se amontonan** sobre foto real: video 8.
- `E.T('palabra', n)`: n empieza en 1 y cuenta en TODO el guion; si se agrega una línea antes, revisar las palabras repetidas (falló en 4 y 6).
- En `semana-N.json`: `voz` (voz del video), `voces` (por línea: voz, tono, ritmo) y `pausas` (segundos tras una línea). Voces gratis que sirven: Ava, es-EC-LuisNeural, es-MX-JorgeNeural; niño = es-EC-AndreaNeural +60Hz −4%. Evitar que el niño diga "¿jugamos?" (se entiende una mala palabra); usar "¿vamos a jugar?".
- Prueba rápida `python hacer.py <id> --cuadro 1,2.5,…` (~7 s); completo ~100 s; varios en cola, no a la vez. Entregar: `python revisar.py --entregar <id>…`.

## Los cinco pasos
1. **Ideas.** Producto primero, luego la escena de casa donde aparece. Fuentes: `python tendencias/buscar_tendencias.py`, `rutina/resultados.md`, lo que preguntan los clientes (sin datos personales).
2. **Guion** en `guiones/semana-N.json` (copiar la forma de `semana-2.json`).
   - Skill `instagram-skills`: lo que más pesa son los envíos, los guardados y aguantar los primeros 3 segundos. Fórmulas que usamos: contraria ("No le dé esta gomita"), "me pasa igual" (la hora de dormir), prueba visual (la letra se borra), cuento con giro (el monstruo), emoción (usted no sale en las fotos).
   - Primera frase de 2 a 8 palabras. 19 a 25 segundos. La última frase pide UNA cosa: enviar a alguien concreto, guardar o contestar. El final empalma con el inicio.
   - De usted. Solo lo que dice la etiqueta o la ficha: nada de curar, dormir mejor ni notas mejores. Precios solo si el usuario los confirmó.
   - Personajes con su voz: `"voces": {"0": {"voz":…, "tono":"+38Hz", "ritmo":…}}`.
3. **Voz:** `python motor/voz.py` (edge-tts, gratis).
   **Video:** `motor/videos/<id>.js`. Dos motores; `hacer.py` elige solo según lo que importe la escena:
   - **`lib/real.js` (el preferido):** `foto(n)` = foto real con profundidad y cámara 3D; `clip(n, cuadros)` = clip real; `linea([...])` = cortes con `barrido`, `sube`, `zoom`, `flash`, `funde`; `subtitulos` por palabra (`borde`, `caja`, `cinta`, `suave`); `producto` = recorte. `lib/papel.js` para trazos que se dibujan. `funde` entre dos fotos se ve doble: casi siempre conviene `barrido` o `zoom`.
   - `lib/nucleo.js`: escenas dibujadas en 3D.
   - Material: `motor/material/fotos` (12, con `-prof.jpg`) y `motor/material/clips` (18). Foto nueva: `python motor/profundidad.py <modelo.onnx> motor/material/fotos nombre=ruta` (Depth Anything V2 small, onnx).
   - Música en `sonido.py`: cuna, reloj, espacio, madera, limpio, juego, andes, piano, misterio, pop, tarde. `ambiente` pone el sonido real del clip (solo si nadie habla en él).
   - `python motor/hacer.py <id> --hoja 24` previa; `--cuadro 1.2,5` cuadros; sin opciones, video final (unos 2 min, reanudable). Si se corta la conexión con Chrome, repite solo ese trozo; si se cierra del todo, volver a correrlo: sigue donde quedó. Si falta la voz, la crea con la gratuita.
   - No editar `lib/` con un render en marcha: invalida los trozos.
4. **Revisión:** ver la hoja de contactos (textos sin tapar caras ni sellos de la etiqueta, bordes dobles por exceso de `dol`), luego `python motor/revisar.py --entregar <id>…` (formato, volumen, voz contra guion, cuadros congelados) que copia a `listos-para-subir`. Zona segura: 250 px arriba, 320 abajo, 120 a la derecha. El producto siempre igual al real. El usuario aprueba en `ABRIR PANEL.cmd`.
5. **Seguir.** Reponer `guiones/ideas-siguientes.json`. La rutina de noche está en `rutina/piloto-noche.md`; no encenderla sin su sí.

## Formatos que ya funcionaron (reels virales estudiados)
Elegir uno por video y no repetirlo dos días seguidos:
- **Respuestas tapadas** (Karla Zorola, 4 M): tabla visible desde el segundo 0, celdas tapadas con "?", se destapan con la palabra dicha, el porqué en una frase, la última fila es el llamado. Ejemplos: `videos/8-no-le-diga.js` (tabla) y `videos/2-no-le-de-esta-gomita.js` (tres casillas + ficha final para guardar).
- **Lista con números vacíos** (Karla, 145 mil): 1 a 7 en blanco que se van llenando; cierra con "¿cuál le cuesta más?".
- **"Esto es para…"** (MiAlma, 11 mil compartidos): la primera frase nombra a la persona a quien enviarlo; palabras chicas y gigantes mezcladas.
- **La voz del hijo abre** (Baby Sign, 670 mil): "¡Mami, …!", se ve al niño haciéndolo, rótulo que nombra lo que se ve, alivio para los papás.
- **Un mundo de objetos** (Tecnologiadescubierta, 403 mil): una sola metáfora física de principio a fin.
- **Dos personajes conversan** (Ramiro Cubria): arranca en medio de un problema.
Siempre: sin saludo, producto en pantalla, un solo llamado, y la idea sale de una pregunta real de clientes.

Voz: Ava dice en inglés una palabra española suelta al inicio ("Bicicleta."); ponerle artículo ("La bicicleta."). Nada de efectos fuertes debajo de la primera frase: `revisar.py` lo detecta.

## Reglas
- Nunca publicar ni programar en redes sin que lo pida.
- Cada video con otra idea visual, otra paleta, otra música, otros subtítulos y otro cierre. Nada de plantilla.
- Con 16 GB de memoria van bien dos renders a la vez; con 8 GB, uno. No cerrar procesos ajenos.
- No gastar créditos sin permiso.
