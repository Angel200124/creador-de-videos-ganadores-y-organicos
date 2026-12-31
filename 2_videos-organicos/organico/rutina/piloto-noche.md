# Piloto de la noche (PREPARADO, SIN ACTIVAR)

Cada madrugada se busca lo que funciona y se dejan borradores; por la mañana el usuario solo aprueba.
No hay ninguna tarea programada. Se enciende solo si el usuario lo pide.

## Qué haría
1. `python tendencias/buscar_tendencias.py` (gratis, no usa cuentas ni claves). Si no cambió nada útil, termina con una línea.
2. Lee los comentarios o números que el usuario haya dejado en `rutina/resultados.md`. Sin datos no inventa conclusiones.
3. Si quedan menos de 3 videos aprobados sin publicar, escribe hasta 3 guiones en `guiones/semana-N.json` y repone `guiones/ideas-siguientes.json`.
4. Hace voz, previa y video final por código, y los deja en el panel como **pendientes**.

## Qué no hace nunca
- Publicar, programar ni contestar comentarios.
- Gastar créditos (ElevenLabs, Higgsfield, Flow, claves de pago).
- Usar datos de clientes o copiar videos ajenos: de lo que funciona toma el tema, no las imágenes ni el texto.
- Detener programas que no abrió. Si falta memoria, espera.

## Para encenderla
La computadora debe quedar prendida. Consume tokens del plan de Claude cada noche: conviene 2 noches por semana (domingo y miércoles), que alcanzan para 7 videos.
