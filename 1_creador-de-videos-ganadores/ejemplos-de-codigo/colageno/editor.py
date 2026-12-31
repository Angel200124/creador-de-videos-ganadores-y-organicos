# Editor dinámico v2 para los videos del colágeno (usuario, 8 oct: "están muy quietos").
# Lo que cambia frente a armar.py, según la guía de video vertical de marketing-skills y las skills de Seedance de GitHub
# (higgsfield-seedance2-jineng: e-commerce ad y social hook):
#   - Tomas de 0.5–1.2 s (antes 5 s), cada una con movimiento: zoom continuo, paneo, cámara lenta o rápida, espejo.
#   - Gancho de 2 s con 3 cortes, zoom de golpe, sacudida y destello; transiciones de barrido (whip) con desenfoque.
#   - Subtítulos estilo TikTok (blanco con borde negro, sin caja) sincronizados con la voz palabra por palabra.
#   - Toma "hero": el frasco real cae con rebote, golpe de cámara y brillo; los ingredientes salen como insignias.
#   - Cierre animado: los precios aparecen uno a uno (1×$20 · 2×$30 · 3×$40) y "Envío GRATIS · Pagas al recibir".
#   - Sonido: música de fondo generada aquí (sin derechos de autor), whoosh en cada barrido, golpe, pops y "ding".
# Textos dentro de y 300–1420 (feed 4:5 y la zona segura de Reels/TikTok). Costo: US$ 0 (voz de Edge, todo local).
# Uso: python anuncios/colageno/editor.py [polvo|mananas|senoras]   (sin argumento arma todos)
import asyncio, hashlib, math, random, subprocess, sys, wave
from pathlib import Path
import numpy as np
import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

DIR = Path(__file__).resolve().parent
RAIZ = DIR.parents[2]
CLIPS, TMP, OUT = DIR / 'clips', DIR / 'armado' / 'v2', DIR / 'PARA-SUBIR'
FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS, SR = 1080, 1920, 30, 48000
VOZ, RAPIDEZ = 'es-EC-AndreaNeural', '+12%'
PLUM, MAGENTA, CREMA, AMARILLO = (139, 30, 92), (194, 24, 91), (255, 246, 240), (255, 214, 64)
F_CAP, F_EMO = 'C:/Windows/Fonts/seguibl.ttf', 'C:/Windows/Fonts/seguiemj.ttf'
LOGO = RAIZ / 'mi-marca' / 'logo.png'
PACK = DIR / 'referencias-frasco-packshot.png'
MANO = DIR / 'referencia-frasco-mano.jpg'
COCINA = DIR / 'referencia-cocina.png'
random.seed(7)
_cache = {}

# ---------------------------------------------------------------- guiones
# Cada línea: voz (vo), subtítulos (caps: mismos tokens-palabra que la voz, *resaltado* en amarillo; \n = salto),
# posición de subtítulos (top/bottom) y tomas (peso relativo w dentro de la línea).
# Tomas: src (clip o foto), t (segundo de inicio en el clip), sp (velocidad), z (zoom inicio→fin), f (foco x,y 0–1),
# snap (arranca 35 % más cerca y se abre de golpe), tr (cut|whip|flash), shake (px), flip, kind (clip|hero|ingred|end).
VIDEOS = {
    'polvo': [
        dict(vo='¿Sigues peleando con el colágeno en polvo?', pos='top',
             caps=['¿Sigues peleando', 'con el colágeno', 'en *polvo*? 😩'],
             shots=[dict(src='polvo.mp4', t=0.0, sp=1.4, z=(1.25, 1.45), f=(0.5, 0.42), snap=True, tr='flash'),
                    dict(src='polvo.mp4', t=2.0, sp=1.2, z=(1.55, 1.75), f=(0.5, 0.36), tr='whip', shake=6),
                    dict(src='polvo.mp4', t=3.7, sp=1.3, z=(1.1, 1.3), f=(0.5, 0.5), shake=10, w=0.8)]),
        dict(vo='Grumos que no se deshacen, sabor raro, y a batir todos los días.',
             caps=['*Grumos*', 'que no se deshacen,', 'sabor *raro*…', '¡y a batir', 'todos los días! 🙄'],
             shots=[dict(src='polvo.mp4', t=0.6, sp=0.55, z=(1.9, 2.1), f=(0.5, 0.42)),
                    dict(src='polvo.mp4', t=2.2, sp=0.7, z=(1.7, 1.5), f=(0.5, 0.38), flip=True, tr='whip'),
                    dict(src='polvo.mp4', t=1.0, sp=2.2, z=(1.3, 1.55), f=(0.5, 0.45), shake=8)]),
        dict(vo='Mejor pásate a cápsulas.', pos='top', caps=['Mejor pásate', 'a *cápsulas* 💊'],
             shots=[dict(kind='vs', tr='flash', w=1.1),
                    dict(src='capsulas_mano.mp4', t=0.0, sp=0.5, z=(1.45, 1.2), f=(0.55, 0.42), tr='whip', w=1.2),
                    dict(src='capsulas_mano.mp4', t=1.7, sp=0.8, z=(1.2, 1.4), f=(0.55, 0.62))]),
        dict(vo='Colágeno Péptidos Megneta: cinco tipos de colágeno, en una sola cápsula.', pos='top',
             caps=['Colágeno *Péptidos*', 'Megneta:', '*5 tipos*', 'de colágeno,', 'en 1 sola cápsula ✨'],
             shots=[dict(kind='hero', tr='flash', w=1.7),
                    dict(src=COCINA, z=(1.0, 1.22), f=(0.42, 0.6), tr='whip')]),
        dict(vo='Con biotina, vitamina C, zinc y ácido hialurónico.', pos='top', caps=['*Todo en uno* 💜'],
             shots=[dict(kind='ingred', badges=[('Tipo I · II · III · V · X', 0), ('+ Biotina', 1), ('+ Vitamina C', 2),
                                                 ('+ Zinc', 4), ('+ Ácido hialurónico', 6)])]),
        dict(vo='Tres al día con un vaso de agua, y listo.', caps=['*3 al día*', 'con un vaso de agua,', '¡y listo! ✅'],
             shots=[dict(src='capsulas_mano.mp4', t=2.3, sp=0.9, z=(1.25, 1.45), f=(0.55, 0.6), tr='whip'),
                    dict(src=MANO, z=(1.08, 1.3), f=(0.52, 0.5), shake=4)]),
        dict(vo='Apoya el cuidado de tu piel, cabello, uñas y articulaciones.',
             caps=['Apoya el cuidado', 'de tu *piel*,', '*cabello*, *uñas*', 'y *articulaciones* 💜'],
             shots=[dict(src=COCINA, z=(1.35, 1.1), f=(0.42, 0.62), tr='whip'),
                    dict(src=MANO, z=(1.3, 1.05), f=(0.5, 0.4), flip=False),
                    dict(kind='hero', drop=False)]),
        dict(vo='Envío gratis y pagas al recibir. ¡Dos por treinta!', caps=[], shots=[dict(kind='end', tr='flash')]),
    ],
    'mananas': [
        dict(vo='¿Tomas colágeno todas las mañanas?', pos='top', caps=['¿Tomas *colágeno*', 'todas las mañanas? 😱'],
             shots=[dict(src='capsulas_mano.mp4', t=0.0, sp=0.6, z=(1.3, 1.5), f=(0.55, 0.45), snap=True, tr='flash'),
                    dict(src=COCINA, z=(1.5, 1.75), f=(0.45, 0.6), tr='whip', shake=6)]),
        dict(vo='Entonces necesitas saber esto.', pos='top', caps=['Entonces necesitas', 'saber *esto* 👇'],
             shots=[dict(src=MANO, z=(1.0, 1.45), f=(0.5, 0.45), shake=7, tr='flash')]),
        dict(vo='Muchos traen un solo tipo de colágeno, y en polvo.', caps=['Muchos traen', '*1 solo* tipo', 'de colágeno,', '¡y en *polvo*! 😬'],
             shots=[dict(src='polvo.mp4', t=0.2, sp=1.3, z=(1.3, 1.5), f=(0.5, 0.42), tr='whip'),
                    dict(src='polvo.mp4', t=2.1, sp=0.8, z=(1.75, 1.95), f=(0.5, 0.36)),
                    dict(src='polvo.mp4', t=3.8, sp=1.4, z=(1.1, 1.3), f=(0.5, 0.5), shake=10, w=0.8)]),
        dict(vo='Este trae cinco: tipo uno, dos, tres, cinco y diez.', pos='top', caps=['Este trae *5*:'],
             shots=[dict(kind='hero', tr='flash', w=0.9),
                    dict(kind='ingred', w=1.6, badges=[('Tipo I', 4), ('Tipo II', 5), ('Tipo III', 6), ('Tipo V', 7), ('Tipo X', 9)])]),
        dict(vo='Más biotina, vitamina C, zinc y ácido hialurónico, en cápsulas.', pos='top', caps=['*Todo en uno* 💜'],
             shots=[dict(kind='ingred', w=2.4, badges=[('+ Biotina', 1), ('+ Vitamina C', 2), ('+ Zinc', 4), ('+ Ácido hialurónico', 6)]),
                    dict(src='capsulas_mano.mp4', t=0.4, sp=0.5, z=(1.4, 1.2), f=(0.55, 0.45), tr='whip', w=0.7)]),
        dict(vo='Tres al día, y listo.', caps=['*3 al día*,', '¡y listo! ✅'],
             shots=[dict(src='capsulas_mano.mp4', t=2.4, sp=0.9, z=(1.2, 1.4), f=(0.55, 0.62), tr='whip'),
                    dict(src=COCINA, z=(1.15, 1.0), f=(0.45, 0.6))]),
        dict(vo='Envío gratis y pagas al recibir. ¡Dos por treinta!', caps=[], shots=[dict(kind='end', tr='flash')]),
    ],
    'senoras': [
        dict(vo='Señoras, ¿sabían esto?', pos='top', caps=['🚨 Señoras,', '¿sabían *esto*?'],
             shots=[dict(src=DIR / 'clips' / 'personaje3d.png', z=(1.75, 2.0), f=(0.5, 0.3), snap=True, tr='flash'),
                    dict(src=DIR / 'clips' / 'personaje3d.png', z=(1.25, 1.4), f=(0.5, 0.42), flip=True, tr='whip', shake=5)]),
        dict(vo='El cuerpo tiene varios tipos de colágeno, cada uno en un lugar distinto.', pos='top',
             caps=['El cuerpo tiene', '*varios tipos*', 'de colágeno,', 'cada uno en', 'un lugar distinto 🧬'],
             shots=[dict(src=DIR / 'clips' / 'personaje3d.png', z=(1.0, 1.15), f=(0.5, 0.5), tr='whip'),
                    dict(kind='hero', w=1.1)]),
        dict(vo='El uno y el tres, en la piel. El dos y el diez, en las articulaciones. Y el cinco, en el cabello.', caps=[],
             shots=[dict(kind='mapa', src=DIR / 'clips' / 'personaje3d.png', tr='whip',
                         marcas=[('Tipo I y III · Piel', 1, (790, 830)), ('Tipo II y X · Articulaciones', 9, (650, 1180)),
                                 ('Tipo V · Cabello', 18, (560, 470))])]),
        dict(vo='Muchos suplementos traen uno solo. Este trae los cinco, en una cápsula.', pos='top',
             caps=['Muchos suplementos', 'traen *1 solo*…', 'este trae los *5*,', 'en 1 cápsula ✨'],
             shots=[dict(src='polvo.mp4', t=0.5, sp=1.2, z=(1.4, 1.6), f=(0.5, 0.42), tr='whip', w=0.8),
                    dict(kind='hero', tr='flash', w=1.4)]),
        dict(vo='Con biotina, vitamina C, zinc y ácido hialurónico.', pos='top', caps=['*Todo en uno* 💜'],
             shots=[dict(kind='ingred', badges=[('Tipo I · II · III · V · X', 0), ('+ Biotina', 1), ('+ Vitamina C', 2),
                                                 ('+ Zinc', 4), ('+ Ácido hialurónico', 6)])]),
        dict(vo='Tres cápsulas al día, y listo.', caps=['*3 cápsulas* al día,', '¡y listo! ✅'],
             shots=[dict(src='capsulas_mano.mp4', t=0.2, sp=0.6, z=(1.4, 1.2), f=(0.55, 0.45), tr='whip'),
                    dict(src=MANO, z=(1.0, 1.15), f=(0.5, 0.5))]),
        dict(vo='Envío gratis y pagas al recibir. ¡Dos por treinta!', caps=[], shots=[dict(kind='end', tr='flash')]),
    ],
}

# ---------------------------------------------------------------- utilidades
def ease_out(u):
    return 1 - (1 - u) ** 3


def ease_bounce(u):
    n, d = 7.5625, 2.75
    if u < 1 / d:
        return n * u * u
    if u < 2 / d:
        u -= 1.5 / d
        return n * u * u + 0.75
    if u < 2.5 / d:
        u -= 2.25 / d
        return n * u * u + 0.9375
    u -= 2.625 / d
    return n * u * u + 0.984375


def pop(u):
    """Escala de aparición: 0.4 → 1.12 → 1.0 en u ∈ [0, 1]."""
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return 0.4 + 0.72 * ease_out(min(1, u / 0.6)) if u < 0.6 else 1.12 - 0.12 * ease_out((u - 0.6) / 0.4)


def cover(im, w=W, h=H):
    s = max(w / im.width, h / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


# ---------------------------------------------------------------- voz con tiempos por palabra
async def _tts(texto, mp3):
    com = edge_tts.Communicate(texto, VOZ, rate=RAPIDEZ, boundary='WordBoundary')
    palabras = []
    with open(mp3, 'wb') as f:
        async for ch in com.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                palabras.append((ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7, ch['text']))
    return palabras


def voz(texto):
    clave = hashlib.md5(f'{VOZ}{RAPIDEZ}{texto}'.encode()).hexdigest()[:10]
    mp3, wav, txt = TMP / f'vo-{clave}.mp3', TMP / f'vo-{clave}.wav', TMP / f'vo-{clave}.txt'
    if not wav.exists():
        palabras = asyncio.run(_tts(texto, mp3))
        txt.write_text('\n'.join(f'{a}\t{b}\t{p}' for a, b, p in palabras), encoding='utf-8')
        subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(mp3), '-ar', str(SR), '-ac', '1', str(wav)], check=True)
    palabras = [(float(a), float(b), p) for a, b, p in (l.split('\t') for l in txt.read_text(encoding='utf-8').splitlines() if l)]
    with wave.open(str(wav)) as w:
        datos = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    # Recorta el silencio final (Edge deja ~0.3 s) para que el ritmo sea apretado.
    fin = len(datos)
    while fin > 0 and abs(datos[fin - 1]) < 0.003:
        fin -= 1
    return datos[:fin + int(0.06 * SR)], palabras


# ---------------------------------------------------------------- texto
_fuentes = {}


def fuente(ruta, tam):
    if (ruta, tam) not in _fuentes:
        _fuentes[(ruta, tam)] = ImageFont.truetype(ruta, tam)
    return _fuentes[(ruta, tam)]


def es_emoji(ch):
    o = ord(ch)
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF or o in (0xFE0F, 0x200D)


def trozos(linea):
    """'sabor *raro*… 😩' → [(texto, amarillo, emoji)]."""
    out = []
    for i, parte in enumerate(linea.split('*')):
        buf, emo = '', None
        for ch in parte:
            e = es_emoji(ch)
            if emo is not None and e != emo and buf:
                out.append((buf, i % 2 == 1, emo))
                buf = ''
            buf, emo = buf + ch, e
        if buf:
            out.append((buf, i % 2 == 1, emo))
    return out


def ancho_linea(linea, tam):
    return sum((fuente(F_EMO, int(tam * 0.85)) if emo else fuente(F_CAP, tam)).getlength(t) for t, _, emo in trozos(linea))


def render_caption(texto, tam=92):
    """Subtítulo estilo TikTok: blanco con borde negro grueso, palabras clave en amarillo. Devuelve RGBA recortado."""
    lineas = texto.split('\n')
    tam = min(tam, *(int(tam * (W - 180) / max(1, ancho_linea(l, tam))) for l in lineas))
    borde = max(6, tam // 9)
    alto_l = int(tam * 1.18)
    im = Image.new('RGBA', (W, alto_l * len(lineas) + 2 * borde + 20))
    d = ImageDraw.Draw(im)
    for n, linea in enumerate(lineas):
        x = (W - ancho_linea(linea, tam)) / 2
        y = borde + 10 + n * alto_l + tam
        for t, amarillo, emo in trozos(linea):
            if emo:
                fe = fuente(F_EMO, int(tam * 0.85))
                d.text((x, y), t, font=fe, anchor='ls', embedded_color=True)
                x += fe.getlength(t)
            else:
                f = fuente(F_CAP, tam)
                d.text((x, y), t, font=f, anchor='ls', fill=AMARILLO if amarillo else 'white', stroke_width=borde, stroke_fill='black')
                x += f.getlength(t)
    sombra = Image.new('RGBA', im.size)
    sombra.paste((0, 0, 0, 110), mask=im.split()[3])
    sombra = sombra.filter(ImageFilter.GaussianBlur(10))
    base = Image.new('RGBA', im.size)
    base.alpha_composite(sombra, (0, 6))
    base.alpha_composite(im)
    return base.crop(base.getbbox())


def pastilla(texto, tam=54, fondo=(255, 255, 255), color=PLUM, pad=(38, 20)):
    clave = ('pastilla', texto, tam, fondo, color, pad)
    if clave in _cache:
        return _cache[clave]
    f = fuente(F_CAP, tam)
    w = int(f.getlength(texto)) + 2 * pad[0]
    h = int(tam * 1.25) + 2 * pad[1]
    im = Image.new('RGBA', (w + 30, h + 30))
    sombra = Image.new('RGBA', im.size)
    ImageDraw.Draw(sombra).rounded_rectangle((15, 21, 15 + w, 21 + h), h // 2, fill=(0, 0, 0, 90))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((15, 15, 15 + w, 15 + h), h // 2, fill=fondo + (255,))
    d.text((15 + w / 2, 15 + h / 2), texto, font=f, fill=color, anchor='mm')
    _cache[clave] = im
    return im


def pegar_escalado(lienzo, im, cx, cy, escala):
    if escala <= 0.01:
        return
    w, h = max(1, int(im.width * escala)), max(1, int(im.height * escala))
    lienzo.alpha_composite(im.resize((w, h), Image.BILINEAR), (int(cx - w / 2), int(cy - h / 2)))


# ---------------------------------------------------------------- recursos gráficos


def frasco():
    if 'frasco' not in _cache:
        im = Image.open(PACK).convert('RGB')
        marca = (255, 0, 255)
        for xy in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
            ImageDraw.floodfill(im, xy, marca, thresh=18)
        a = np.array(im)
        alfa = np.where((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255), 0, 255).astype(np.uint8)
        rgba = Image.fromarray(np.dstack([a, alfa]), 'RGBA')
        rgba = rgba.crop(rgba.getbbox())
        alto = 900
        _cache['frasco'] = rgba.resize((round(rgba.width * alto / rgba.height), alto), Image.LANCZOS)
    return _cache['frasco']


def fondo_hero():
    """Degradado ciruela → magenta con un halo claro detrás del frasco y burbujas suaves (bokeh)."""
    if 'fondo' not in _cache:
        y = np.linspace(0, 1, H)[:, None]
        x = np.linspace(0, 1, W)[None, :]
        r = np.sqrt((x - 0.5) ** 2 + ((y - 0.52) * 1.6) ** 2)
        c1, c2, c3 = np.array([255, 228, 242]), np.array(MAGENTA), np.array([70, 10, 50])
        t = np.clip(r / 0.75, 0, 1)[..., None]
        img = np.where(t < 0.5, c1 + (c2 - c1) * (t / 0.5), c2 + (c3 - c2) * ((t - 0.5) / 0.5))
        base = Image.fromarray(img.astype(np.uint8), 'RGB').convert('RGBA')
        bok = Image.new('RGBA', (W, H))
        d = ImageDraw.Draw(bok)
        rnd = random.Random(3)
        for _ in range(26):
            cx, cy, rr = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(18, 70)
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(255, 255, 255, rnd.randint(25, 60)))
        base.alpha_composite(bok.filter(ImageFilter.GaussianBlur(6)))
        _cache['fondo'] = base
    return _cache['fondo']


def brillo(frasco_im, u):
    """Franja de luz diagonal que cruza el frasco (u: 0→1), recortada a su silueta."""
    w, h = frasco_im.size
    banda = Image.new('L', (w, h))
    d = ImageDraw.Draw(banda)
    x = -w * 0.6 + u * w * 2.2
    d.polygon([(x, 0), (x + w * 0.22, 0), (x + w * 0.22 - h * 0.35, h), (x - h * 0.35, h)], fill=150)
    banda = banda.filter(ImageFilter.GaussianBlur(18))
    banda = ImageChops.multiply(banda, frasco_im.split()[3])
    luz = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    luz.putalpha(banda)
    out = frasco_im.copy()
    out.alpha_composite(luz)
    return out


def destellos(lienzo, t, cx, cy, semilla):
    rnd = random.Random(semilla)
    d = ImageDraw.Draw(lienzo)
    for k in range(9):
        t0 = 0.05 * k
        u = (t - t0) / 0.45
        if not 0 <= u <= 1:
            continue
        x = cx + rnd.uniform(-330, 330)
        y = cy + rnd.uniform(-470, 420)
        r = 26 * math.sin(math.pi * u)
        d.polygon([(x, y - r), (x + r * 0.25, y - r * 0.25), (x + r, y), (x + r * 0.25, y + r * 0.25), (x, y + r),
                   (x - r * 0.25, y + r * 0.25), (x - r, y), (x - r * 0.25, y - r * 0.25)], fill=(255, 255, 255, 230))


def logo(ancho=200):
    if ('logo', ancho) not in _cache:
        im = Image.open(LOGO).convert('RGBA')
        _cache[('logo', ancho)] = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
    return _cache[('logo', ancho)]


# ---------------------------------------------------------------- tomas
def leer_clip(ruta, t, sp, n):
    """n cuadros del clip desde t, a velocidad sp, ya al tamaño del lienzo (cover)."""
    cmd = [FF, '-hide_banner', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', str(ruta), '-vf',
           f'setpts=PTS/{sp},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=bicubic,crop={W}:{H}',
           '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    cuadros = [Image.frombytes('RGB', (W, H), raw[i * W * H * 3:(i + 1) * W * H * 3]) for i in range(len(raw) // (W * H * 3))]
    while len(cuadros) < n:  # el clip se acabó: congela el último cuadro
        cuadros.append(cuadros[-1])
    return cuadros


def foto(ruta):
    if ruta not in _cache:
        _cache[ruta] = cover(Image.open(ruta).convert('RGB'))
    return _cache[ruta]


def encuadre(im, z, fx, fy):
    cw, ch = W / z, H / z
    x = min(max(fx * W - cw / 2, 0), W - cw)
    y = min(max(fy * H - ch / 2, 0), H - ch)
    return im.resize((W, H), Image.BILINEAR, box=(x, y, x + cw, y + ch))


def cuadros_toma(sh, n, ini_linea, palabras):
    """Genera los n cuadros RGBA de una toma (sin subtítulos)."""
    kind = sh.get('kind', 'clip')
    if kind in ('hero', 'ingred', 'end'):
        return [grafico(sh, i / FPS, n / FPS, ini_linea, palabras) for i in range(n)]
    if kind == 'vs':
        return toma_vs(n)
    if kind == 'mapa':
        return toma_mapa(sh, n, palabras)
    src = sh['src']
    fuente_cuadros = leer_clip(CLIPS / src, sh.get('t', 0), sh.get('sp', 1.0), n) if isinstance(src, str) else [foto(src)] * n
    z0, z1 = sh.get('z', (1.0, 1.15))
    fx, fy = sh.get('f', (0.5, 0.5))
    out = []
    for i, im in enumerate(fuente_cuadros):
        u = i / max(1, n - 1)
        z = z0 + (z1 - z0) * u
        if sh.get('snap') and i < 7:
            z *= 1 + 0.35 * (1 - i / 7) ** 2
        fr = encuadre(im, z, fx, fy)
        if sh.get('flip'):
            fr = ImageOps.mirror(fr)
        out.append(fr.convert('RGBA'))
    return out


def grafico(sh, t, dur, ini_linea, palabras):
    """Tomas dibujadas: hero (frasco cae y rebota), ingred (insignias), end (precios)."""
    kind = sh['kind']
    if kind == 'end':
        return cierre(t)
    c = fondo_hero().copy()
    fr = frasco()
    cx, cy_fin = W // 2, 1010
    if kind == 'hero' and sh.get('drop', True):
        u = min(1, t / 0.55)
        cy = -600 + (cy_fin + 600) * ease_bounce(u)
        rot = -14 * (1 - ease_out(u))
    else:
        cy, rot = cy_fin + 10 * math.sin(t * 3), 0
    # Sombra en el piso
    alto_sobre = max(0, cy_fin - cy)
    sw = int(420 * (1 - min(0.6, alto_sobre / 1600)))
    sombra = Image.new('RGBA', (sw + 80, 140))
    ImageDraw.Draw(sombra).ellipse((40, 40, 40 + sw, 100), fill=(40, 0, 25, 120))
    c.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(16)), (int(cx - sw / 2 - 40), int(cy_fin + 420)))
    im = fr
    if kind == 'hero' and 0.6 < t < 1.15:
        im = brillo(fr, (t - 0.6) / 0.55)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    if kind == 'hero':
        destellos(c, t - 0.5, cx, cy_fin, 11)
    if kind == 'ingred':
        lugares = [(260, 760), (820, 900), (250, 1060), (830, 1200), (300, 1370), (790, 1400)]
        for k, (texto, idx) in enumerate(sh['badges']):
            t_pal = palabras[min(idx, len(palabras) - 1)][0] if palabras else 0.3 * k
            u = (t + sh['_desde'] - t_pal) / 0.22
            if u > 0:
                p = pastilla(texto)
                x, y = lugares[k % len(lugares)]
                x = min(max(x, p.width / 2 + 20), W - p.width / 2 - 20)  # que no se salga del borde
                pegar_escalado(c, p, x, y, pop(u) if u < 1 else 1.0)
    c.alpha_composite(logo(), (40, 300))
    return c


def cierre(t):
    """Cierre animado: logo, frasco que flota, precios que aparecen uno a uno y envío gratis."""
    if 'cierre_fondo' not in _cache:
        f = Image.new('RGBA', (W, H), CREMA + (255,))
        halo = Image.new('RGBA', (W, H))
        ImageDraw.Draw(halo).ellipse((90, 380, W - 90, 1220), fill=MAGENTA + (70,))
        f.alpha_composite(halo.filter(ImageFilter.GaussianBlur(120)))
        d = ImageDraw.Draw(f)
        d.rectangle((0, 0, W, 285), fill=PLUM)
        d.rectangle((0, H - 285, W, H), fill=PLUM)
        lg = logo(360)
        f.alpha_composite(lg, ((W - lg.width) // 2, 305))
        fr = frasco()
        _cache['frasco_chico'] = fr.resize((round(fr.width * 0.74), round(fr.height * 0.74)), Image.LANCZOS)
        _cache['cierre_fondo'] = f
        _cache['p1'] = pastilla('1 x $20', 54, CREMA, PLUM)
        _cache['p2'] = pastilla('2 x $30', 104, MAGENTA, (255, 255, 255), pad=(56, 18))
        _cache['p3'] = pastilla('3 x $40', 54, CREMA, PLUM)
        _cache['envio'] = render_caption('🚚 Envío *GRATIS* · Pagas al recibir', 58)
    c = _cache['cierre_fondo'].copy()
    fr = _cache['frasco_chico']
    c.alpha_composite(fr, ((W - fr.width) // 2, int(440 + 8 * math.sin(t * 3))))
    pegar_escalado(c, _cache['p2'], W // 2, 1250, pop((t - 0.15) / 0.3) if t < 0.45 else 1.0)
    pegar_escalado(c, _cache['p1'], 290, 1395, pop((t - 0.5) / 0.25) if t < 0.75 else 1.0)
    pegar_escalado(c, _cache['p3'], 790, 1395, pop((t - 0.7) / 0.25) if t < 0.95 else 1.0)
    if t > 0.95:
        u = min(1, (t - 0.95) / 0.3)
        env = _cache['envio']
        c.alpha_composite(env, ((W - env.width) // 2, int(1530 + 60 * (1 - ease_out(u)))))
    return c


def toma_vs(n):
    """Pantalla partida: polvo (apagado, ❌) contra cápsulas (brillante, ✅) y un VS que salta al centro."""
    izq = leer_clip(CLIPS / 'polvo.mp4', 1.2, 0.8, n)
    der = leer_clip(CLIPS / 'capsulas_mano.mp4', 0.6, 0.6, n)
    if 'vs' not in _cache:
        _cache['vs'] = render_caption('VS', 150)
        _cache['no'] = render_caption('❌ Polvo', 70)
        _cache['si'] = render_caption('✅ Cápsulas', 70)
    out = []
    for i in range(n):
        c = Image.new('RGBA', (W, H))
        a = encuadre(izq[i], 1.7, 0.5, 0.45).crop((W // 4, 0, W // 4 + W // 2, H))
        a = ImageOps.grayscale(a).convert('RGB')
        b = encuadre(der[i], 1.5, 0.55, 0.5).crop((W // 4, 0, W // 4 + W // 2, H))
        c.paste(a, (0, 0))
        c.paste(b, (W // 2, 0))
        ImageDraw.Draw(c).rectangle((W // 2 - 5, 0, W // 2 + 5, H), fill=(255, 255, 255, 255))
        t = i / FPS
        pegar_escalado(c, _cache['no'], W // 4, 1250, pop(t / 0.25) if t < 0.25 else 1.0)
        pegar_escalado(c, _cache['si'], 3 * W // 4, 1250, pop((t - 0.15) / 0.25) if t < 0.4 else 1.0)
        pegar_escalado(c, _cache['vs'], W // 2, 930, pop((t - 0.05) / 0.3) if t < 0.35 else 1.0 + 0.04 * math.sin(t * 12))
        c.alpha_composite(logo(), (40, 300))
        out.append(c)
    return out


def toma_mapa(sh, n, palabras):
    """La protagonista con marcas sobre su cuerpo (piel, articulaciones, cabello): al decir cada una, la cámara viaja hacia
    esa parte y se acerca; la marca salta ahí mismo y sigue al cuerpo mientras la cámara se mueve."""
    base = foto(sh['src'])
    marcas = [(texto, palabras[min(idx, len(palabras) - 1)][0] if palabras else 0, xy) for texto, idx, xy in sh['marcas']]
    claves = [(0.0, (0.5, 0.48), 1.0)] + [(tp, (xy[0] / W, xy[1] / H), 1.45) for _, tp, xy in marcas]
    out = []
    for i in range(n):
        t = i / FPS + sh['_desde']
        k = max(j for j, (tk, _, _) in enumerate(claves) if tk <= t) if t >= 0 else 0
        (_, f0, z0), (tk, f1, z1) = claves[max(0, k - 1)], claves[k]
        u = ease_out(min(1, (t - tk) / 0.45)) if k else 1
        fx, fy = f0[0] + (f1[0] - f0[0]) * u, f0[1] + (f1[1] - f0[1]) * u
        z = z0 + (z1 - z0) * u + 0.04 * (t - tk)
        cw, ch = W / z, H / z
        x0 = min(max(fx * W - cw / 2, 0), W - cw)
        y0 = min(max(fy * H - ch / 2, 0), H - ch)
        c = base.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)).convert('RGBA')
        for texto, tp, (x, y) in marcas:
            uu = (t - tp) / 0.22
            if uu <= 0:
                continue
            sx, sy = (x - x0) * W / cw, (y - y0) * H / ch
            if not (60 < sx < W - 60 and 330 < sy < 1450):
                continue  # esa parte del cuerpo quedó fuera de cuadro
            p = pastilla(texto, 54, MAGENTA, (255, 255, 255))
            sx = min(max(sx, p.width / 2 + 20), W - p.width / 2 - 20)
            pegar_escalado(c, p, sx, sy, pop(uu) if uu < 1 else 1.0)
        c.alpha_composite(logo(), (40, 300))
        out.append(c)
    return out


# ---------------------------------------------------------------- efectos de transición
def aplicar_transicion(fr, tr, k):
    """k: cuadro dentro de la toma. whip: entra barriendo desde la derecha con desenfoque; flash: destello blanco."""
    if tr == 'whip' and k < 6:
        a = np.asarray(fr.convert('RGB')).astype(np.float32)
        dx = int(W * 0.45 * (1 - k / 6) ** 2)
        acum = np.zeros_like(a)
        for s in range(6):
            acum += np.roll(a, dx + s * max(4, dx // 8), axis=1)
        return Image.fromarray((acum / 6).astype(np.uint8)).convert('RGBA')
    if tr == 'flash' and k < 4:
        blanco = Image.new('RGBA', fr.size, (255, 255, 255, 255))
        return Image.blend(fr, blanco, 0.85 * (1 - k / 4))
    return fr


def sacudir(fr, amp, k, semilla):
    if not amp:
        return fr
    rnd = random.Random(semilla * 1000 + k)
    dx, dy = rnd.uniform(-amp, amp), rnd.uniform(-amp, amp)
    return fr.transform(fr.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.BILINEAR)


# ---------------------------------------------------------------- audio (todo sintetizado aquí, sin derechos)
def sfx(tipo):
    n = int(SR * {'whoosh': 0.45, 'pop': 0.14, 'ding': 0.9, 'impact': 0.5}[tipo])
    t = np.arange(n) / SR
    rnd = np.random.default_rng(5)
    if tipo == 'whoosh':
        ruido = rnd.standard_normal(n)
        k = np.ones(18) / 18
        ruido = np.convolve(ruido, k, mode='same') - np.convolve(ruido, np.ones(160) / 160, mode='same')
        env = np.sin(np.pi * np.clip(t / 0.45, 0, 1)) ** 2
        return 0.5 * ruido * env
    if tipo == 'pop':
        f = 1400 - 6000 * t
        return 0.45 * np.sin(2 * np.pi * np.cumsum(np.maximum(f, 300)) / SR) * np.exp(-38 * t)
    if tipo == 'ding':
        return 0.32 * (np.sin(2 * np.pi * 1318 * t) * np.exp(-5 * t) + 0.5 * np.sin(2 * np.pi * 1976 * t) * np.exp(-7 * t))
    if tipo == 'impact':
        f = 140 * np.exp(-6 * t) + 38
        golpe = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-7 * t)
        return 0.8 * golpe + 0.15 * rnd.standard_normal(n) * np.exp(-60 * t)


def musica(dur, bpm=118):
    """Base pop suave: bombo en cada tiempo, palmas en 2 y 4, hi-hat en corcheas, bajo y acordes (Am–F–C–G)."""
    n = int(dur * SR) + SR
    out = np.zeros(n)
    beat = 60 / bpm
    rnd = np.random.default_rng(1)
    def poner(señal, t0, vol):
        i = int(t0 * SR)
        if i >= n:
            return
        m = min(len(señal), n - i)
        out[i:i + m] += vol * señal[:m]
    tk = np.arange(int(0.35 * SR)) / SR
    bombo = np.sin(2 * np.pi * np.cumsum(110 * np.exp(-18 * tk) + 45) / SR) * np.exp(-9 * tk)
    th = np.arange(int(0.06 * SR)) / SR
    hat = rnd.standard_normal(len(th))
    hat = (hat - np.convolve(hat, np.ones(4) / 4, mode='same')) * np.exp(-70 * th)
    tc = np.arange(int(0.2 * SR)) / SR
    palma = rnd.standard_normal(len(tc)) * np.exp(-25 * tc)
    palma = np.convolve(palma, np.ones(6) / 6, mode='same')
    acordes = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (130.81, 164.81, 196.0), (196.0, 246.94, 293.66)]
    bajos = [110.0, 87.31, 65.41, 98.0]
    nb = int(dur / beat) + 2
    for b in range(nb):
        t0 = b * beat
        poner(bombo, t0, 0.55)
        if b % 2 == 1:
            poner(palma, t0, 0.22)
        poner(hat, t0 + beat / 2, 0.10)
        poner(hat, t0, 0.06)
        if b % 4 == 0:
            ac = acordes[(b // 4) % 4]
            ta = np.arange(int(4 * beat * SR)) / SR
            pad = sum(np.sin(2 * np.pi * f * ta) + 0.3 * np.sin(4 * np.pi * f * ta) for f in ac)
            pad *= np.minimum(1, ta / 0.08) * np.exp(-0.6 * ta)
            poner(pad, t0, 0.035)
        tb = np.arange(int(beat * 0.9 * SR)) / SR
        f = bajos[(b // 4) % 4]
        poner(np.sin(2 * np.pi * f * tb) * np.exp(-3 * tb), t0, 0.16)
    return out[:int(dur * SR)]


# ---------------------------------------------------------------- armado
def caption_tiempos(caps, palabras, ini, fin):
    """Cada subtítulo arranca en su primera palabra (mismo conteo de palabras que la voz) y dura hasta el siguiente."""
    if not caps:
        return []
    cuenta = [sum(1 for tok in c.replace('\n', ' ').split() if any(ch.isalnum() for ch in tok)) for c in caps]
    out, idx = [], 0
    for c, k in zip(caps, cuenta):
        t0 = ini + (palabras[min(idx, len(palabras) - 1)][0] if palabras else 0)
        out.append([c, t0, None])
        idx += k
    for i in range(len(out)):
        out[i][2] = out[i + 1][1] if i + 1 < len(out) else fin
    out[0][1] = min(out[0][1], ini + 0.05)
    return out


def armar(nombre):
    TMP.mkdir(parents=True, exist_ok=True)
    lineas = VIDEOS[nombre]
    voces, t = [], 0.0
    for ln in lineas:
        datos, palabras = voz(ln['vo'])
        dur = len(datos) / SR + (0.55 if ln['shots'][0].get('kind') == 'end' else 0.12)
        if ln['shots'][0].get('kind') == 'end':
            dur = max(dur, 2.6)
        voces.append((t, datos, palabras, dur))
        t += dur
    total = t
    print(f'{nombre}: {total:.1f} s, {sum(len(l["shots"]) for l in lineas)} tomas')
    # Subtítulos ya dibujados
    subs = []
    for ln, (ini, _, palabras, dur) in zip(lineas, voces):
        for texto, t0, t1 in caption_tiempos(ln.get('caps', []), palabras, ini, ini + dur):
            subs.append((t0, t1, render_caption(texto, 100 if ln.get('pos') == 'top' else 90), ln.get('pos', 'bottom')))
    eventos = [(0.0, 'whoosh')]
    enc = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                            '-crf', '19', '-pix_fmt', 'yuv420p', str(TMP / f'{nombre}-video.mp4')], stdin=subprocess.PIPE)
    cuadro_global = 0
    for li, (ln, (ini, _, palabras, dur)) in enumerate(zip(lineas, voces)):
        pesos = [s.get('w', 1.0) for s in ln['shots']]
        n_linea = round((ini + dur) * FPS) - round(ini * FPS)
        ns = [round(n_linea * p / sum(pesos)) for p in pesos]
        ns[-1] = n_linea - sum(ns[:-1])
        desde = 0.0
        for si, (sh, n) in enumerate(zip(ln['shots'], ns)):
            sh = dict(sh, _desde=desde)
            t_toma = ini + desde
            tr = sh.get('tr', 'cut')
            if tr == 'whip':
                eventos.append((t_toma - 0.12, 'whoosh'))
            if tr == 'flash' and li > 0:
                eventos.append((t_toma, 'impact'))
            if sh.get('kind') == 'hero' and sh.get('drop', True):
                eventos.append((t_toma + 0.42, 'impact'))
            if sh.get('kind') == 'ingred':
                for k, (_, idx) in enumerate(sh['badges']):
                    tp = palabras[min(idx, len(palabras) - 1)][0] if palabras else 0.3 * k
                    if tp >= desde - 0.05:
                        eventos.append((ini + tp, 'pop'))
            if sh.get('kind') == 'vs':
                eventos += [(t_toma + 0.05, 'pop'), (t_toma + 0.2, 'pop')]
            if sh.get('kind') == 'mapa':
                eventos += [(ini + (palabras[min(idx, len(palabras) - 1)][0] if palabras else 0), 'pop') for _, idx, _ in sh['marcas']]
            if sh.get('kind') == 'end':
                eventos += [(t_toma + 0.15, 'ding'), (t_toma + 0.5, 'pop'), (t_toma + 0.7, 'pop'), (t_toma + 0.95, 'pop')]
            cuadros = cuadros_toma(sh, n, ini, palabras)
            caida = sh.get('kind') == 'hero' and sh.get('drop', True)
            for k, fr in enumerate(cuadros):
                tg = cuadro_global / FPS
                fr = aplicar_transicion(fr, tr, k)
                amp = sh.get('shake', 0) * (1 - k / max(1, n)) if not caida else (14 * max(0, 1 - abs(k / FPS - 0.5) / 0.2) if k / FPS > 0.45 else 0)
                fr = sacudir(fr, amp, k, li * 10 + si)
                if sh.get('kind') not in ('hero', 'ingred', 'end', 'vs', 'mapa'):
                    fr.alpha_composite(logo(), (40, 300))
                for t0, t1, img, pos in subs:
                    if t0 <= tg < t1:
                        u = (tg - t0) / 0.16
                        cy = 560 if pos == 'top' else 1250
                        pegar_escalado(fr, img, W / 2, cy, pop(u) if u < 1 else 1.0)
                enc.stdin.write(fr.convert('RGB').tobytes())
                cuadro_global += 1
            desde += n / FPS
    enc.stdin.close()
    enc.wait()
    # Audio: música con "ducking" bajo la voz + voz + efectos.
    n = int(total * SR)
    pista_voz = np.zeros(n)
    for ini, datos, _, _ in voces:
        i = int(ini * SR)
        m = min(len(datos), n - i)
        pista_voz[i:i + m] += datos[:m]
    env = np.convolve(np.abs(pista_voz), np.ones(4800) / 4800, mode='same')
    duck = 1 - 0.55 * np.clip(env / 0.03, 0, 1)
    mus = musica(total) * duck
    mus[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))
    fx = np.zeros(n)
    for t0, tipo in eventos:
        s = sfx(tipo)
        i = max(0, int(t0 * SR))
        m = min(len(s), n - i)
        if m > 0:
            fx[i:i + m] += s[:m]
    mezcla = 1.25 * pista_voz + 0.55 * mus + 0.6 * fx
    mezcla = mezcla / max(1e-6, np.max(np.abs(mezcla))) * 0.92
    wav = TMP / f'{nombre}-audio.wav'
    with wave.open(str(wav), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mezcla * 32767).astype(np.int16).tobytes())
    salida = OUT / f'video-{nombre}.mp4'
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(TMP / f'{nombre}-video.mp4'), '-i', str(wav),
                    '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9', '-c:a', 'aac', '-b:a', '160k', '-ar', str(SR),
                    '-ac', '2', '-shortest', '-movflags', '+faststart', str(salida)], check=True)
    print(f'Listo: {salida.name}')


if __name__ == '__main__':
    for nombre in (sys.argv[1:] or list(VIDEOS)):
        armar(nombre)
