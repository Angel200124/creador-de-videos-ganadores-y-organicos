# Piezas gráficas del video de enzimas: subtítulos, chips, contador, tarjetas de precio y logo.
# Todo se dibuja aquí encima del video, así los textos nunca salen deformados por la IA.
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import math

W, H = 1080, 1920
AQUI = Path(__file__).parent
RAIZ = AQUI.parents[3]
F_NEGRA = 'C:/Windows/Fonts/ariblk.ttf'
F_CAP = 'C:/Windows/Fonts/framd.ttf'   # Franklin Gothic Medium: distinta a la de los videos anteriores
F_BOLD = 'C:/Windows/Fonts/arialbd.ttf'
MENTA, CORAL, TINTA = (61, 245, 176), (255, 92, 92), (10, 28, 32)
ROJO_ETIQ = (150, 28, 44)
SAFE_T, SAFE_B = 285, 1520
_cache = {}


def fuente(ruta, t):
    k = (ruta, t)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(ruta, t)
    return _cache[k]


def ease_back(x, s=1.9):
    x = max(0.0, min(1.0, x)) - 1
    return x * x * ((s + 1) * x + s) + 1


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def logo(ancho):
    k = ('logo', ancho)
    if k not in _cache:
        im = Image.open(RAIZ / 'mi-marca' / 'logo.png').convert('RGBA')
        _cache[k] = im.resize((ancho, int(im.height * ancho / im.width)), Image.LANCZOS)
    return _cache[k]


def frasco(alto):
    k = ('frasco', alto)
    if k not in _cache:
        im = Image.open(AQUI / 'refs' / 'frasco_real.png').convert('RGBA')
        _cache[k] = im.resize((int(im.width * alto / im.height), alto), Image.LANCZOS)
    return _cache[k]


def texto_borde(tam, partes, fuente_ruta=F_CAP, t=78, borde=9):
    """partes: [(texto, color)] en una línea. Devuelve RGBA recortado."""
    f = fuente(fuente_ruta, t)
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    ancho = sum(d0.textlength(p, font=f) for p, _ in partes) + borde * 2 + 8
    alto = int(t * 1.32) + borde * 2
    im = Image.new('RGBA', (int(ancho), alto), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = borde + 4
    for p, c in partes:
        d.text((x, borde), p, font=f, fill=c + (255,), stroke_width=borde, stroke_fill=(0, 0, 0, 255))
        x += d0.textlength(p, font=f)
    return im


def subtitulo(lienzo, palabras, activa, y, progreso=1.0, t=78):
    """palabras: lista de (texto, color_resaltado|None). La activa se ve en su color y un poco más grande."""
    if not palabras:
        return
    f = fuente(F_CAP, t)
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    # parte en líneas para no salir de la zona segura
    lineas, actual, ancho = [], [], 0
    for i, (p, c) in enumerate(palabras):
        a = d0.textlength(p + ' ', font=f)
        if ancho + a > 880 and actual:
            lineas.append(actual)
            actual, ancho = [], 0
        actual.append((i, p, c))
        ancho += a
    if actual:
        lineas.append(actual)
    alto_l = int(t * 1.2)
    yy = y - alto_l * (len(lineas) - 1)
    esc = 0.86 + 0.14 * ease_back(progreso)
    for ln in lineas:
        partes = []
        for i, p, c in ln:
            col = (c or MENTA) if i == activa else (255, 255, 255)
            if c and i != activa:
                col = c
            partes.append((p + ' ', col))
        im = texto_borde(None, partes, t=t)
        if esc != 1:
            im = im.resize((max(1, int(im.width * esc)), max(1, int(im.height * esc))), Image.BICUBIC)
        lienzo.alpha_composite(im, (int((W - im.width) / 2), int(yy + (alto_l - im.height) / 2)))
        yy += alto_l


def pildora(texto, color=(255, 255, 255), fondo=TINTA, t=56, pad=(34, 18), radio=None, icono=None, f=F_NEGRA):
    fnt = fuente(f, t)
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    a = d0.textlength(texto, font=fnt)
    extra = int(t * 1.05) if icono == 'reloj' else 0
    w, h = int(a + pad[0] * 2 + extra), int(t * 1.25 + pad[1] * 2)
    S = 3
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=(radio or h // 2) * S, fill=fondo + (240,))
    im = im.resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.text((pad[0] + extra, pad[1] - int(t * 0.1)), texto, font=fnt, fill=color + (255,))
    return im


def reloj(tam, hora_frac, color=(255, 255, 255), fondo=TINTA):
    """Reloj analógico; hora_frac en horas (8.0, 18.0). Las agujas giran cuando cambia."""
    S = 3
    n = tam * S
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, n - 1, n - 1), fill=fondo + (240,))
    d.ellipse((n * .06, n * .06, n * .94, n * .94), outline=color + (255,), width=int(n * .05))
    c = n / 2
    am = math.radians(((hora_frac % 12) / 12) * 360 - 90)
    mm = math.radians(((hora_frac % 1)) * 360 - 90)
    d.line((c, c, c + math.cos(am) * n * .22, c + math.sin(am) * n * .22), fill=color + (255,), width=int(n * .06))
    d.line((c, c, c + math.cos(mm) * n * .33, c + math.sin(mm) * n * .33), fill=color + (255,), width=int(n * .04))
    d.ellipse((c - n * .04, c - n * .04, c + n * .04, c + n * .04), fill=color + (255,))
    return im.resize((tam, tam), Image.LANCZOS)


def pegar_centro(lienzo, im, cx, cy, esc=1.0, alpha=1.0, rot=0):
    if esc <= 0.01 or alpha <= 0.01:
        return
    if esc != 1:
        im = im.resize((max(1, int(im.width * esc)), max(1, int(im.height * esc))), Image.BICUBIC)
    if rot:
        im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.getchannel('A').point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    # recorte seguro a los bordes del lienzo
    bx, by = max(0, -x), max(0, -y)
    if bx or by:
        im = im.crop((bx, by, im.width, im.height))
        x, y = max(0, x), max(0, y)
    if x >= W or y >= H:
        return
    im = im.crop((0, 0, min(im.width, W - x), min(im.height, H - y)))
    lienzo.alpha_composite(im, (x, y))


def tarjeta_precio(qty, precio, destacada=False):
    """Tarjeta con 1, 2 o 3 frascos reales y el precio grande."""
    w, h = 300, 430
    S = 3
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fondo = (255, 255, 255) if not destacada else MENTA
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=34 * S, fill=fondo + (250,))
    im = im.resize((w, h), Image.LANCZOS)
    alto_f = 190
    fr = frasco(alto_f)
    sep = int(fr.width * 0.42)
    total = fr.width + sep * (qty - 1)
    x0 = (w - total) // 2
    for i in range(qty):
        im.alpha_composite(fr, (x0 + i * sep, 26))
    d = ImageDraw.Draw(im)
    tq = f'{qty} x'
    fq = fuente(F_NEGRA, 46)
    d.text(((w - d.textlength(tq, font=fq)) / 2, 226), tq, font=fq, fill=TINTA + (255,))
    fp = fuente(F_NEGRA, 96)
    tp = f'${precio}'
    d.text(((w - d.textlength(tp, font=fp)) / 2, 284), tp, font=fp, fill=TINTA + (255,))
    return im
