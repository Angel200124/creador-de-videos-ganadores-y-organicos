# Conectores, cuentas y programas

Un conector le da a Claude acceso a una herramienta **con la cuenta de quien lo usa**. Este kit no trae cuentas, claves ni créditos: cada persona entra con las suyas.

## 1. Se agregan solos con `INSTALAR.cmd`
Después, dentro de Claude Code escriba `/mcp`, elija cada uno y entre con su cuenta.

| Conector | Para qué | Dirección | ¿Hace falta? |
|---|---|---|---|
| `apify` | bajar reels, TikToks y anuncios públicos para investigar | `https://mcp.apify.com` | recomendado (crédito gratis mensual) |
| `meta-ads` | leer sus campañas y resultados | `https://mcp.facebook.com/ads` | solo si pauta |
| `firecrawl` | leer páginas web de competidores | `https://mcp.firecrawl.dev/v2/mcp-oauth` | opcional |
| `buzzy` | videos de una pasada (Seedance, Kling) | `https://mcp.buzzy.now/mcp` | opcional, de pago |

A mano: `claude mcp add --transport http --scope user apify https://mcp.apify.com`

## 2. Se conectan en claude.ai
claude.ai → Configuración → Conectores. Luego aparecen también en Claude Code.

| Conector | Para qué | ¿Hace falta? |
|---|---|---|
| **Higgsfield** | imágenes, Seedance, Genjutsu (cambiar el producto en un video), voces | recomendado, de pago |
| Canva | portadas y piezas | opcional |
| Adobe for creativity | quitar fondo, cambiar tamaño, mejorar voz | opcional |
| Notion, Gmail, Shopify, Zapier | organización y tienda | no son para video |

## 3. Navegador
| Qué | Para qué |
|---|---|
| **Claude in Chrome** (extensión) | manejar Google Flow y la Biblioteca de Anuncios. **Necesaria para `flow-videos`** |
| **Google Flow** — flow.google.com | imágenes Nano Banana y clips Veo 3.1 Lite. ~50 créditos gratis al día; Google AI Pro trae más |
| ChatGPT | imágenes con los prompts maestros |
| ElevenLabs | voz comercial (plan Starter o mayor). Clave en `.env` |
| Biblioteca de Anuncios de Meta | encontrar ganadores: facebook.com/ads/library |

## 4. Programas de la computadora
| Programa | Cómo se instala | Para qué |
|---|---|---|
| Python 3.12, Node LTS, Git, ffmpeg, Chrome | `INSTALAR.cmd` | todo |
| Claude Code | claude.com/claude-code | todo |
| CapCut (probado con 9.9) | capcut.com | solo para `capcut-videos`; cerrarlo antes de que Claude escriba el proyecto |
| Windows-MCP | opcional, con `uv` | que Claude vea el escritorio; da mucho acceso, actívelo solo si lo necesita |

## 5. Plugins opcionales de Claude Code
- **ECC** (`affaan-m/ECC`, MIT): skills de programación y video. En Claude Code: `/plugin marketplace add affaan-m/ECC` y `/plugin install ecc@ecc`. Es grande; los videos no lo necesitan.
- **context-mode**: ahorra conversación con archivos largos. No es necesario.

## Orden para empezar sin gastar
1. `INSTALAR.cmd`  2. Claude in Chrome + Google Flow con su cuenta de Google  3. voz gratis  4. un anuncio de prueba. Pague Higgsfield o ElevenLabs cuando ya sepa qué toma le falta.

## Seguridad
- Las claves van solo en `.env`, que Git ignora.
- Revise en `/mcp` lo que está conectado y quite lo que no use.
- `meta-ads` puede cambiar campañas reales: pida solo lectura hasta que confíe.
