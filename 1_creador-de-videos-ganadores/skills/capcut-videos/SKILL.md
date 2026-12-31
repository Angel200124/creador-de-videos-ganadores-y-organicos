---
name: capcut-videos
description: Arma videos de anuncio directo en CapCut por código, sin capturas de pantalla - cortes dinámicos, subtítulos palabra por palabra con Whisper, gancho, precio, cierre, logo, voz y música bajo la voz, con efectos y animaciones de CapCut. Úsala cuando el usuario pida editar, montar o armar un video en CapCut, subtítulos estilo TikTok, o "déjamelo en CapCut para retocar".
---

> **Carpeta del kit:** `{{KIT}}`. Las rutas de esta skill salen de ahí. `herramientas/`, `plantillas/`, `conocimiento/` y `ejemplos-de-codigo/` están en `{{KIT}}/1_creador-de-videos-ganadores/`; `MARCA.md`, `productos/` y `trabajos/`, en la raíz.

# CapCut — editar por código

Claude escribe un **plan JSON**; `armar_capcut.py` lo convierte en un proyecto de CapCut 9.9 que el usuario abre, revisa, retoca y exporta. **No se usan capturas de pantalla** (gastan muchos tokens). El usuario mira el resultado y cuenta lo que ve.

## Rutas
| Qué | Dónde |
|---|---|
| Scripts | `~/.claude/skills/capcut-videos/scripts/` (`armar_capcut.py`, `subtitulos_palabras.py`, `corregir_proyecto.py`, `estilos.py`) |
| Plan de ejemplo | `~/.claude/skills/capcut-videos/plan_ejemplo.json` (cambiar las rutas) |
| VectCutAPI (motor) | `~/.claude/video-repos/VectCutAPI` (lo baja `instalar.py`; otra carpeta: variable `VECTCUT_DIR`) (perfil `jianying_pro_10` en `config.json`; no cambiarlo) |
| Python para armar | `~/.claude/video-repos/VectCutAPI/.venv/Scripts/python` |
| Python para subtítulos | `python` del sistema (faster-whisper 1.2.1, modelo `medium`, se baja la primera vez (~1,5 GB)) |
| Proyectos de CapCut | `%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft\` |
| Logo | el de `MARCA.md` (PNG sin fondo, ~1200×420) |

## Flujo
1. **Material:** tomas propias (celular), clips de Flow/Higgsfield ya generados, packshot, voz (Edge TTS `es-EC-AndreaNeural`/`LuisNeural` → Piper) y música. Medir duraciones con ffprobe antes de cortar: `ffprobe -v error -show_entries format=duration -of csv=p=0 archivo`.
2. **Subtítulos:** `python scripts/subtitulos_palabras.py voz.mp3 palabras.json --guion guion.txt`. Tarda ~2 min por minuto de voz. Si dice "REVISAR pronunciación", corregir la voz antes de seguir.
3. **Plan JSON:** guardarlo junto al anuncio, en `trabajos/<producto>/capcut/plan_<version>.json`. Ver el formato abajo.
4. **Validar:** `…/.venv/Scripts/python scripts/armar_capcut.py plan.json --solo-validar`.
5. **CapCut cerrado:** el script se niega si CapCut está abierto, porque su autoguardado pisa el proyecto. Pedir al usuario que lo cierre; no matarlo sin permiso.
6. **Armar:** `…/.venv/Scripts/python scripts/armar_capcut.py plan.json`. Debe terminar con `OK CLAUDE …: 7 copias…, medios repuntados=N`. Para rehacer el mismo proyecto: `--reemplazar` (solo para nombres CLAUDE). Antes de armar conviene `--solo-validar`: revisa el nombre, los archivos, tomas que se pisan en la misma pista y velocidades ≤ 0. Si algo falla a mitad, el script borra lo que alcanzó a crear y devuelve el proyecto anterior (respaldo temporal en `VectCutAPI/_respaldos_claude/`); el mensaje empieza con `NO SE ARMÓ`.
7. **Usuario:** abre CapCut; el proyecto aparece en Inicio. Revisa, retoca y exporta (1080×1920, 30 fps). El exportado va a `trabajos/<producto>/PARA-SUBIR/`.
8. **Control de calidad del exportado:** una sola hoja de contactos `ffmpeg -i v.mp4 -vf "fps=1/2,scale=480:-1,tile=3x3" hoja.png` y leer esa imagen. Más Whisper sobre el exportado si cambió la voz.

## Formato del plan
```json
{
  "proyecto": "CLAUDE gomitas v7",          // SIEMPRE empieza con "CLAUDE "
  "efectos": "capcut",                       // efectos de CapCut internacional (por defecto)
  "videos": [                                // pista principal, una toma detrás de otra
    {"archivo": "C:/…/toma1.mp4", "inicio": 0.5, "duracion": 1.0},
    {"archivo": "C:/…/toma2.mp4", "inicio": 2, "fin": 3.2, "transicion": "Pull_in", "transicion_s": 0.3},
    {"archivo": "C:/…/broll.mp4", "duracion": 1, "pista": "broll", "en": 4.0, "escala": 0.6, "y": -0.3}
  ],
  "imagenes": [{"archivo": "C:/…/packshot.png", "en": 9, "fin": 12, "escala": 0.7, "animacion": "Zoom_In"}],
  "audios": [
    {"archivo": "C:/…/voz.mp3", "pista": "voz", "en": 0, "volumen": 1.0},
    {"archivo": "C:/…/musica.mp3", "pista": "musica", "fin": 15, "volumen_db": -20, "fade_in_s": 0.5, "fade_out_s": 1.0}
  ],
  "textos": [
    {"texto": "¿TU HIJO NO PARA?", "estilo": "gancho", "en": 0, "fin": 2.2},
    {"texto": "2 × $30", "estilo": "precio", "en": 9, "duracion": 2.5},
    {"texto": "Pídelo por WhatsApp: envío gratis y pagas al recibir", "estilo": "cierre", "en": 12, "fin": 15}
  ],
  "subtitulos": {"archivo": "C:/…/palabras.json", "palabras_por_bloque": 2,
                 "resaltar": ["marca", "gratis", "calma"], "hasta_s": 12},
  "logo": {"archivo": "C:/…/logo.png", "cierre_desde": 12}
}
```
- **Tiempos** en segundos. En `videos`, `inicio`/`fin` son el tramo del clip original y `en` es dónde cae en la línea de tiempo. Si se omite `en`, la toma va pegada a la anterior de la misma pista.
- **Posición:** `x`/`y` de -1 a 1, donde +1 es arriba. En textos conviene `"y_pct": 0.22`, que significa 22 % desde arriba. Otros ajustes van en `"cambios": {parámetro de add_text_impl: valor}`.
- **Estilos** (en `estilos.py`): `gancho` (11, tercio de arriba), `subtitulo` (7,5, al 74 %), `destacado` (amarillo, para las palabras de `resaltar`), `precio` (placa magenta), `cierre` (placa morada), `etiqueta` (chica, arriba). Las líneas se parten solas. Todos llevan borde o placa y sombra.
- **Logo:** chico arriba a la izquierda hasta `cierre_desde` y grande desde ahí hasta el final, como pide el usuario.
- **Audio:** `volumen_db` convierte decibeles. Música −18 a −22 dB bajo la voz; sola, −8 dB. La voz va a 1.0. Fundido de salida de la música entre 0,8 y 1,2 s.
- **Efectos válidos** (nombres de CapCut internacional):
  - **Transiciones:** `Pull_in`, `Pull_Out`, `Woosh`, `Flash`, `White_Flash`, `Blur`, `Radial_Blur`, `Horizontal_Blur`, `Slide`, `Wipe_Left`, `Wipe_Up`, `Glitch`, `RGB_Glitch`, `Shake_3`, `Twinkle_Zoom`, `Dissolve`, `Black_Fade`, `Mix`. Hay 116; ver `pyJianYingDraft.CapCut_Transition_type`.
  - **Entrada de texto:** `Pop_Up`, `Bounce_In`, `Zoom_In`, `Typewriter`, `Fade_In`, `Slide_Up`, `Blur`, `Spring`, `Boing`, `Mini_Zoom`.
  - **Salida de texto:** `Fade_Out`, `Zoom_Out`, `Pop_Down`, `Slide_Down`.
  - **Entrada de imagen:** `Zoom_In`, `Zoom_Out`, `Mini_Zoom`, `Slide_Up`, `Shake_1`, `Rotate`.

## Estándar profesional (cada video)
- **Gancho de 0 a 2 s:** 3 cortes y texto de gancho grande arriba. El primer cuadro provoca una pregunta: acción en curso, conflicto visible o prueba visible.
- **Ritmo:** tomas de 0,5 a 1,2 s con movimiento. Una transición cada 3 o 4 cortes, no en todos; el corte seco es lo normal. Las transiciones fuertes (Glitch, Flash) solo en el giro.
- **Subtítulos:** palabra por palabra (de 1 a 3 palabras), en MAYÚSCULAS, con las palabras clave en amarillo. Que no choquen con el texto de cierre: `hasta_s` = inicio del cierre.
- **Producto:** entra en el giro, nunca en el segundo 0. Momento héroe del frasco real. El packshot va como tarjeta sobre fondo desenfocado; nunca la foto con la sábana a pantalla completa.
- **Zonas seguras:** texto entre el 15 y el 85 % del alto. El tercio de arriba queda libre en los últimos 3 s para el logo grande.
- **Cierre de voz:** "Pídelo por WhatsApp a [Marca]: envío gratis y pagas al recibir."
- **Distinto al anterior:** cambiar estilo, música, paleta, transiciones y cierre. Decirlo en una tabla antes de armar.
- **No tapar marcas de agua** (Flow "Made with Veo", etc.) con logo ni texto.

## Errores conocidos
- **Primera vez en una computadora:** abrir CapCut, crear un proyecto cualquiera con un video y cerrarlo. El corrector usa un proyecto real como molde; sin ninguno, falla.
- **"Proviene de una ruta inusual"** al abrir: faltó el corrector. Correr `python scripts/corregir_proyecto.py "CLAUDE <nombre>"` con CapCut cerrado.
- **El proyecto no aparece:** CapCut estaba abierto. Que lo cierre y lo vuelva a abrir.
- **"Unsupported transition type":** el nombre no existe en CapCut internacional. Usar uno de la lista.
- **Los efectos se ven distintos o no cargan en CapCut:** los ids de CapCut internacional están probados en la estructura, pero hay que mirarlos en pantalla la primera vez. Si fallan, `"efectos": "jianying"` o quitarlos y ponerlos a mano.
