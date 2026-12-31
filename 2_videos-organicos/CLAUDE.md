# Videos orgánicos (reels, TikTok, shorts)

Videos que se ganan las vistas sin pagar. Se dibujan y montan **por código en esta computadora, a costo cero**. Skill principal: `piloto-organico` (léala completa antes de empezar). Marca y límites: `../MARCA.md`.

## Orden de trabajo
1. **Investigar.** `python tendencias/buscar_tendencias.py`, `rutina/resultados.md` y las preguntas reales de clientes sin datos personales. Skills: `social`, `content-strategy`, `customer-research`, `instagram-skills`.
2. **Elegir el dolor** en `organico/guiones/BANCO-DE-DOLORES.md`. Si su tienda no es de niños, haga primero su propio banco con la misma forma: situación, primera frase, producto, estilo.
3. **Guion** en `organico/guiones/semana-N.json` (copiar la forma de `semana-2.json`). Mostrarlo y esperar aprobación antes de renderizar completo.
4. **Voz → escena → previa → final**, dentro de `organico/motor/`:
   `python voz.py` → `videos/<id>.js` → `python hacer.py <id> --cuadro 1,3` → `python hacer.py <id> --hoja 24` → `python hacer.py <id>`
5. **Revisar y entregar:** `python revisar.py --entregar <id>` deja el video en `organico/listos-para-subir/`.
6. **Aprobar:** el usuario abre `organico/ABRIR PANEL.cmd` (http://127.0.0.1:8791).
7. **Publicar:** lo hace el usuario con `organico/COMO PUBLICAR.md`.
8. **Aprender:** anotar guardados, envíos y retención en `organico/rutina/resultados.md`. El tema que gana se repite con otra idea visual.

## Qué hay
| Carpeta | Contenido |
|---|---|
| `organico/motor/videos/` | 22 escenas hechas, para copiar técnicas. Los guiones de 8 están en `guiones/semana-2.json` y los de las otras 14 en `guiones/anteriores/` |
| `organico/motor/lib/` | `real.js` (fotos y clips), `casa.js` (casa 3D), `palitos.js`, `papel.js`, `nucleo.js` |
| `organico/motor/material/` | 12 fotos y 18 clips **de ejemplo** hechos con IA |
| `organico/motor/sonido.py` | música y efectos propios |
| `web/img/producto/` | fotos de producto de ejemplo: **reemplácelas por las suyas** |

`python ../poner_marca.py "Mi Marca" mimarca` cambia el nombre en guiones, videos y panel.

## Reglas
- **Primero el dolor; el producto lo resuelve.** Cada video gira alrededor de un producto de la tienda, visible y real. Un video bonito que no tiene que ver con el producto no sirve.
- Dolor en vivo → lo que ya intentó → producto → **un** llamado (enviar a alguien, guardar o responder).
- Primera frase de 2 a 8 palabras, 19 a 25 s, sin saludo.
- Cada video con otro estilo, paleta, música, subtítulos y cierre.
- Productos infantiles: se le habla a los **papás**. No se piden datos de niños ni se usan sus fotos sin permiso de los padres.
- Solo lo que la etiqueta respalda. Nada de curar ni de prometer notas o sueño.
- De un viral se toma el tema y el formato; nunca sus imágenes, su audio ni su texto.
- Nada se publica, programa ni responde en redes sin que el usuario lo pida. La rutina de noche viene **apagada**.
- 8 GB de memoria: un render a la vez. 16 GB: dos.
