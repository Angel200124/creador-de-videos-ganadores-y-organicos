# Kit de videos con Claude: anuncios ganadores y videos orgánicos

Todo lo que Claude Code necesita para crear videos verticales de venta en español: skills, conectores, programas, plantillas, lecciones y ejemplos. Hecho en Windows 11.

| Carpeta | Para qué sirve |
|---|---|
| **[1_creador-de-videos-ganadores](1_creador-de-videos-ganadores/CLAUDE.md)** | Anuncios pagados: encontrar un ganador, crear ganchos, guion, clips con IA, voz, edición y revisión |
| **[2_videos-organicos](2_videos-organicos/CLAUDE.md)** | Reels, TikTok y shorts dibujados por código, sin pagar nada, con panel para aprobar |
| **[PROMPT-PARA-EL-CLAUDE-DE-MI-HERMANO.md](PROMPT-PARA-EL-CLAUDE-DE-MI-HERMANO.md)** | El mensaje que se le pega a Claude para que sepa usar todo |
| [compartido](compartido/skills) | Skills que usan las dos partes |
| [conectores](conectores/README.md) | Qué conectar, para qué y qué cuesta |

## Instalar (Windows)
Necesita [Claude Code](https://claude.com/claude-code), unos 5 GB libres e internet. Tarda de 15 a 40 minutos, según la conexión.

1. Descargue: botón verde **Code → Download ZIP**, y descomprima en una carpeta fija, por ejemplo `C:\kit-videos`. O con Git: `git clone https://github.com/Angel200124/creador-de-videos-ganadores-y-organicos.git C:\kit-videos`
2. Doble clic en **`INSTALAR.cmd`**. Si dice que instaló un programa nuevo, cierre la ventana y ábralo otra vez.
3. Abra Claude Code **en esa carpeta**.
4. Copie el texto de [PROMPT-PARA-EL-CLAUDE-DE-MI-HERMANO.md](PROMPT-PARA-EL-CLAUDE-DE-MI-HERMANO.md) y péguelo.

Use una carpeta de nombre corto como esa: Windows falla con rutas muy largas («la ruta de acceso es demasiado larga»). Con el ZIP queda una carpeta dentro de otra; trabaje siempre en la que tiene `INSTALAR.cmd`.

No mueva la carpeta después: las skills guardan su ruta. Si la mueve, ejecute `INSTALAR.cmd` otra vez.
Si Windows muestra «Windows protegió su PC», es porque el archivo viene de internet: puede leerlo con el Bloc de notas antes de aceptarlo.

**Mac o Linux:** `python3 instalar.py --conectores` instala las skills y el motor, pero hay que poner los programas a mano y `capcut-videos` no está probada ahí.

**Comprobar:** `python instalar.py --revisar` dice qué está listo y qué falta. **Actualizar** (si lo bajó con Git): `git stash`, `git pull`, `git stash pop` y otra vez `INSTALAR.cmd`; así conserva su marca. O pídale a Claude: «actualiza el kit sin perder mi marca».

El instalador no borra sus skills: si había una con el mismo nombre, guarda la anterior en `~/.claude/respaldo-skills-kit/`.

## Qué trae
**Anuncios (18 skills):** ganchos-visuales, hook-design, pattern-router, reference-decode, visual-hook, prompt-preflight-qa · flow-videos, buzzy-anuncios, capcut-videos, remotion-ads · ads, ad-creative, competitors, competitor-profiling, cro, offers, pricing, mark-builds-brands.
**Orgánico (10):** piloto-organico, instagram-skills, social, content-strategy, community-marketing, influencer-marketing, launch, lead-magnets, marketing-ideas, referrals.
**Las dos (9):** claude-real-video, ai-media-gen, video, image, copywriting, copy-editing, customer-research, marketing-psychology, product-marketing.
**Se bajan de su autor (16):** ghost-editor, video-shotcraft, remotion-best-practices, rea-video, explainer-video, line-art-animation, papercraft, sims, vox, low-poly, stick-figure y cinco `seedance-*`.

Además: 10 herramientas de voz, música, edición y revisión; un motor propio con 22 videos de ejemplo; 5 plantillas; lecciones y precios de modelos.

## Qué NO trae, y por qué
- **Claves, cuentas y créditos.** Cada uno usa los suyos.
- **Datos de clientes, costos, ventas y campañas** de la tienda original.
- **Videos terminados y música de bancos:** su permiso no incluye repartirlos. En su lugar está `musica_gratis.py`, que crea música propia.
- **La skill de Veo por API de Google:** Google apagó esos modelos el 22 de octubre de 2026. Veo se usa desde Google Flow.

## Cuánto cuesta usarlo
Se puede empezar en **US$ 0** aparte de Claude: celular, ~50 créditos diarios de Google Flow, voz Edge y el motor por código. Lo de pago (Google AI Pro, Higgsfield, ElevenLabs, Buzzy) mejora o acelera. Detalle: [MODELOS-Y-COSTOS.md](1_creador-de-videos-ganadores/conocimiento/MODELOS-Y-COSTOS.md).

## Si algo falla
| Problema | Solución |
|---|---|
| «python no se reconoce» | Cierre todo, abra `INSTALAR.cmd` otra vez. Si sigue, instale Python 3.12 marcando «Add to PATH» |
| Claude no ve las skills | Cierre y abra Claude. Compruebe con `python instalar.py --revisar` |
| Voz con error 403 | `python -m pip install -U edge-tts` |
| Un video orgánico se corta a la mitad | El programa repite solo el trozo. Si se cerró, repita el comando: sigue donde quedó |
| CapCut no muestra el proyecto | CapCut debía estar cerrado al crearlo. Ciérrelo, repita y ábralo |
| `rea-video` no arranca | Es opcional: `python instalar.py --completo` (~420 MB) |

## Licencias
Lo propio es MIT. Lo de otros conserva su licencia: [LICENCIAS.md](LICENCIAS.md). Antes de pautar, revise el uso comercial de cada herramienta de IA.
