# Plantilla 3 · Prompts de Google Flow para un anuncio completo

Orden: personajes → imágenes (casi gratis) → revisar → clips (10 créditos cada uno). Ver la skill `flow-videos`.

## Personajes (escribirlos una vez y copiarlos igual en todos los prompts)
- **Mamá:** latina de unos 34 años, pelo oscuro liso en cola alta, camiseta verde oliva, jeans, aretes pequeños dorados.
- **Niños:** dos hermanos de 6 y 8 años, pelo castaño corto, pijamas iguales azul marino.
- **Casa:** cocina luminosa, gabinetes blancos, mesón de madera clara.
Cada video nuevo cambia de persona, ropa y casa.

**Producto (se pega en todo prompt donde aparezca):**
> EXACTLY ONE bottle: the exact bottle from the reference image. The bottle keeps exactly the same shape, colors and label as the reference; do not invent any other bottle or label. This label belongs ONLY on that bottle.

**Final de todo prompt de imagen:** `Photorealistic vertical smartphone photo, UGC style, natural light, realistic skin texture, no text, no watermark, no logos added, no subtitles.`
**Final de todo prompt de video:** `Vertical 9:16 smartphone footage, photorealistic. No music, no subtitles, no on-screen text, no buttons, no app interface, no logos added.`

## Imágenes (Nano Banana, 9:16, 1 resultado)
| Id | Prompt |
|---|---|
| IMG-M | The mother stands in her bright kitchen, turned three-quarters toward a hallway, calling out with a big smile. She holds the open bottle in her left hand at chest height, the cap in her right hand. Medium shot, eye level. + producto |
| IMG-K | Long bright hallway. The two brothers run toward the camera, laughing, mid-stride, motion blur on their feet. Low eye level. No bottle. |
| IMG-F | Same kitchen. The mother crouches at the kids' height with the open bottle; the two brothers reach out their open hands, excited. Medium shot. + producto |
| IMG-H | Close-up: the mother's hand tips three gummies into two small open palms. Only hands visible. No label visible. |
| IMG-T | The mother sits at the kitchen island facing the camera, the bottle standing in front of her, label facing camera. Medium close-up, phone on a tripod, both hands free and visible. + producto |

## Clips con voz (Veo 3.1 Lite, 8 s, primer fotograma = la imagen)
Base: `Static tripod smartphone shot, no cuts. The same woman speaks natural Latin American Spanish, warm, energetic voice, natural pace, clear lip movements. She says: "…"`

| Clip | Imagen | Acción | Frase (≤ 20 palabras; marca escrita como suena) |
|---|---|---|---|
| A1 | IMG-M | Llama hacia el pasillo y luego mira a cámara | «¡Vengan por sus gomitas! … Así empieza la mañana en una casa con dos niños que no paran.» |
| A2 | IMG-F | Da una gomita a cada uno | «Se la comen sin pelear, porque saben a fruta.» |
| A3 | IMG-T | Gira el frasco hacia la cámara | «Tienen omega tres, vitaminas C y D, y zinc, que apoyan sus defensas.» |
| A4 | IMG-T | Cuenta las gomitas en la palma | «La dosis viene en la etiqueta: desde los cuatro años, cuatro al día.» |
| A5 | IMG-T | Saluda al final; tercio de arriba libre los últimos 3 s | «Pídalo por WhatsApp a [Marca]: envío gratis y paga al recibir.» |

La persona es una **actriz de IA**: habla del producto, no cuenta una experiencia que nunca vivió. Nada de «yo se las doy a mis hijos», «a mí me funcionó» ni opiniones inventadas. Las opiniones reales se usan con permiso de quien las dio.

## Clips sin voz (terminan con `Ambient sound only, nobody speaks.`)
| Clip | Prompt |
|---|---|
| B1 | The two brothers keep running toward the camera down the hallway, laughing, then run past it. Handheld, slight shake. |
| B2 | Sunny city park: an 8-year-old boy with a helmet rides a small bicycle past the camera. Seen from the side. |
| B3 | Close-up from above: a child's hand writes in a school notebook at a kitchen table. Only the hand visible. |
| B4 | Close-up on a wooden counter: a woman's hand tips gummies out of the bottle into her open palm, slow and natural. + producto |

## Lo que salió mal y cómo se arregló
- **Varios hablando en un clip:** Veo mueve la boca equivocada. Una sola persona habla por clip; de las demás se escribe `keep their lips pressed together`. Revisar con `revisar_bocas.py`.
- **Voz de adulto en un niño:** pedir `high-pitched young child voice` y comprobar con `revisar_tono.py`.
- **Manos de más:** `every hand belongs to a visible person and has five normal fingers`; mejor mostrar las caras que manos sueltas.
- **Más de 5 clips en un mensaje:** da error. Tandas de 4 a 5.
- **La frase no cabe:** 18–20 palabras por clip de 8 s.
