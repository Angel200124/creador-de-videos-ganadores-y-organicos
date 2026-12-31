"""Después de build.mjs: en los clips 5-10 (la mamá sostiene el frasco) los
subtítulos van justo bajo el mentón para no tapar la etiqueta plateada.

Uso: python ajustar_subtitulos.py   (en la carpeta reel/, después de cada build)
"""
import re
import sys
from pathlib import Path

INICIO_CLIP5 = 30.77      # segundo de edición donde empieza el clip 5
HEROE = (31.33, 33.73)     # tarjeta del frasco real (broll): subtítulos debajo
Y_MENTON = 955             # bajo el mentón, encima de la tapa del frasco
Y_HEROE = 1360             # bajo la tarjeta del frasco
TAMANO = 88
# ventanas (segundos de edición) donde un cartel ya muestra la palabra: sin subtítulo
OCULTAR = [(0.0, 2.4), (54.45, 56.3)]

html_path = Path(__file__).with_name("index.html")
html = html_path.read_text(encoding="utf-8")
patron = re.compile(
    r'(<div id="tcg\d+" class="tc-block[^"]*?)( tc-backed)?(" style="top:)(\d+)(px;font-size:)(\d+)(px[^"]*" data-start=")([\d.]+)(" data-duration=")([\d.]+)'
)
cambios = 0


def ajustar(m):
    global cambios
    inicio, dur = float(m.group(8)), float(m.group(10))
    fin = inicio + dur
    if any(inicio < b and fin > a and min(fin, b) - max(inicio, a) > 0.25 * dur for a, b in OCULTAR):
        cambios += 1
        return f"{m.group(1)}{m.group(2) or ''}{m.group(3)}{m.group(4)}{m.group(5)}{m.group(6)}px;display:none{m.group(7)[2:]}{m.group(8)}{m.group(9)}{m.group(10)}"
    if inicio < INICIO_CLIP5 - 0.01:
        return m.group(0)
    if m.group(2):  # el colocador lo bajó para esquivar un cartel: se respeta
        return m.group(0)
    y = Y_HEROE if inicio < HEROE[1] and fin > HEROE[0] else Y_MENTON
    cambios += 1
    return f"{m.group(1)}{m.group(3)}{y}{m.group(5)}{TAMANO}{m.group(7)}{m.group(8)}{m.group(9)}{m.group(10)}"


nuevo = patron.sub(ajustar, html)
if cambios == 0:
    sys.exit("No se encontró ningún bloque de subtítulos para ajustar; revisar index.html")
html_path.write_text(nuevo, encoding="utf-8")
print(f"subtítulos ajustados: {cambios}")
