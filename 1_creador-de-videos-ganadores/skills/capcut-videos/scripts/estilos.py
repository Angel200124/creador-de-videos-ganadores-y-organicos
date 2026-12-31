"""Estilos de texto TU MARCA para CapCut (lienzo 1080x1920, 9:16).

Coordenadas de CapCut: transform_y va en "medios lienzos": +1 es el borde de arriba,
-1 el de abajo, 0 el centro. Para pasar de "% desde arriba" a transform_y:
    transform_y = 1 - 2 * porcentaje
Zonas seguras (capcut-director): texto entre 15 % y 85 % de alto; subtítulos al 75 %.
"""

MORADO = "#8B1E5C"
MAGENTA = "#C2185B"
CREMA = "#FFF6F0"
AMARILLO = "#FFD400"
BLANCO = "#FFFFFF"
NEGRO = "#000000"


def y_desde_arriba(porcentaje: float) -> float:
    """0.22 (22 % desde arriba) -> 0.56 en coordenadas de CapCut."""
    return round(1 - 2 * porcentaje, 3)


_SOMBRA = {"shadow_enabled": True, "shadow_color": NEGRO, "shadow_alpha": 0.9,
           "shadow_distance": 5.0, "shadow_angle": -45.0}
_BORDE = {"border_color": NEGRO, "border_alpha": 1.0}

# Cada estilo: parámetros de add_text_impl + "pista" (capa) + "max_letras" por línea.
ESTILOS = {
    # Frase del gancho, primeros 2 s, tercio de arriba.
    "gancho": {"font_size": 11.0, "font_color": BLANCO, "bold": True, "border_width": 45.0,
               "transform_y": y_desde_arriba(0.24), "line_spacing": 0.28,
               "intro_animation": "Pop_Up", "intro_duration": 0.25,
               "pista": "texto_gancho", "max_letras": 14, **_SOMBRA, **_BORDE},
    # Subtítulo palabra por palabra estilo TikTok.
    "subtitulo": {"font_size": 7.5, "font_color": BLANCO, "bold": True, "border_width": 40.0,
                  "transform_y": y_desde_arriba(0.74), "line_spacing": 0.25,
                  "intro_animation": "Pop_Up", "intro_duration": 0.12,
                  "pista": "subs", "max_letras": 18, **_SOMBRA, **_BORDE},
    # Palabra clave dentro de los subtítulos (mismo lugar, otro color).
    "destacado": {"font_size": 8.2, "font_color": AMARILLO, "bold": True, "border_width": 45.0,
                  "transform_y": y_desde_arriba(0.74), "line_spacing": 0.25,
                  "intro_animation": "Pop_Up", "intro_duration": 0.12,
                  "pista": "subs", "max_letras": 18, **_SOMBRA, **_BORDE},
    # Precio o promo en placa magenta.
    "precio": {"font_size": 12.0, "font_color": BLANCO, "bold": True,
               "background_color": MAGENTA, "background_alpha": 1.0, "background_round_radius": 0.35,
               "transform_y": y_desde_arriba(0.5), "line_spacing": 0.25,
               "intro_animation": "Bounce_In", "intro_duration": 0.3,
               "pista": "texto_precio", "max_letras": 14, **_SOMBRA},
    # Cierre: "Pídelo por WhatsApp…", placa morada sobre el tercio de abajo.
    "cierre": {"font_size": 8.0, "font_color": BLANCO, "bold": True,
               "background_color": MORADO, "background_alpha": 0.95, "background_round_radius": 0.3,
               "transform_y": y_desde_arriba(0.66), "line_spacing": 0.3,
               "intro_animation": "Slide_Up", "intro_duration": 0.3,
               "pista": "texto_cierre", "max_letras": 20, **_SOMBRA},
    # Etiqueta chica (p. ej. "Sugar free", "100 mg").
    "etiqueta": {"font_size": 5.5, "font_color": BLANCO, "bold": True,
                 "background_color": NEGRO, "background_alpha": 0.55, "background_round_radius": 0.4,
                 "transform_y": y_desde_arriba(0.18), "line_spacing": 0.25,
                 "intro_animation": "Fade_In", "intro_duration": 0.2,
                 "pista": "texto_etiqueta", "max_letras": 24},
}

# Logo real: chico arriba a la izquierda todo el video, grande al cierre.
LOGO_CHICO = {"scale_x": 0.22, "scale_y": 0.22, "transform_x": -0.68, "transform_y": y_desde_arriba(0.11),
              "pista": "logo"}
LOGO_GRANDE = {"scale_x": 0.6, "scale_y": 0.6, "transform_x": 0.0, "transform_y": y_desde_arriba(0.3),
               "pista": "logo_cierre", "intro_animation": "Zoom_In", "intro_animation_duration": 0.4}


def partir_lineas(texto: str, max_letras: int) -> str:
    """Corta el texto en líneas de hasta max_letras sin partir palabras (CapCut no corta solo)."""
    if "\n" in texto:
        return texto
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = f"{actual} {palabra}".strip()
        if len(prueba) > max_letras and actual:
            lineas.append(actual)
            actual = palabra
        else:
            actual = prueba
    if actual:
        lineas.append(actual)
    return "\n".join(lineas)
