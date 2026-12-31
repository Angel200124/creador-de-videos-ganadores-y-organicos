# Guion y master prompt para UN clip suelto de 8 segundos

Para un anuncio completo de 15 a 28 s, con varios clips, mandan `../CLAUDE.md` y las plantillas.

Veo genera clips de **8 segundos**. Eso no es "un anuncio corto", es un formato propio con
sus propias reglas — nada de estructura clásica (problema→agitación→solución→CTA), no cabe.
Repasa esto con el usuario (aunque sea resumido) antes de escribir el master prompt, y
aplícalo al construirlo.

## Las 5 reglas que importan en 8 segundos

1. **El producto entra en los primeros 1-2 segundos.** Si el gancho visual no es el
   producto mismo (o algo que lo insinúe con fuerza), se pierde el clip: no hay tiempo de
   "calentar" a la audiencia como en un anuncio de 30s.
2. **Un solo mensaje, no dos.** "Envío gratis" + "comenta para más info" ya son dos ideas —
   está bien porque son complementarias y cortas, pero no añadas una tercera (precio,
   descuento, urgencia) o el espectador no retiene ninguna.
3. **Texto en pantalla siempre, audio es un plus.** La mayoría ve reels/stories sin sonido
   al principio. El mensaje clave (oferta + CTA) tiene que leerse sin necesidad de oír la
   voz en off — la voz refuerza, no reemplaza.
4. **Guion de voz corto de verdad.** A ritmo natural de habla, 8 segundos son ~18-22
   palabras en español. Si el guion no cabe hablado con calma, Veo lo acelera o lo corta a
   mitad de frase — cuenta las palabras antes de mandar el prompt.
5. **CTA único y accionable dentro del clip.** "Comenta X para más información" funciona
   mejor que "visita nuestra web" en redes sociales, porque no saca a la persona de la app
   y genera el dato de contacto (comentario) que se puede seguir por DM.

## Formato según destino

| Destino | Aspect ratio | Notas |
|---|---|---|
| Reels / TikTok / Stories | `9:16` | el que casi siempre conviene para venta directa en Ecuador/LatAm |
| Feed de Instagram/Facebook | `9:16` o `1:1` | vertical sigue rindiendo mejor que cuadrado en 2026 |
| YouTube / web / anuncio de escritorio | `16:9` | úsalo solo si el destino final es horizontal |

Pregunta al usuario dónde va a publicar el video **antes** de fijar el aspect ratio — no lo
asumas si no lo ha dicho.

## Iterar sin quemar presupuesto

- Prueba primero el encuadre con una **imagen** (casi gratis). El clip se genera solo cuando la
  imagen ya está bien.
- La API de Google para Veo se apagó el 22 oct 2026: Veo se usa desde Google Flow (skill `flow-videos`).
- Si el usuario quiere probar 2-3 ganchos distintos (p. ej. "producto girando" vs. "mano
  sosteniendo el producto" vs. "escena del problema"), dile el coste de cada intento adicional
  antes de lanzarlos — no generes variantes extra sin que lo pida.

## Checklist antes de escribir el master prompt

Antes de generar, confirma con el usuario (o infiérelo del contexto si ya está claro):
- [ ] ¿Qué UNA cosa quiere que el espectador haga al terminar el clip? (CTA)
- [ ] ¿Dónde se va a publicar? (define aspect ratio)
- [ ] ¿Hay alguna oferta/dato que tenga que aparecer exacto (precio, envío, cupón)? Cítalo
      literal en el prompt — no dejes que el modelo lo invente ni lo aproxime.
- [ ] ¿Tiene fotos reales del producto? Úsalas como referencia en vez de describir el producto de memoria — la fidelidad de
      marca importa más que la creatividad libre en un video de venta.
