# Arma "El motor" (video 3 de gomitas, 14 oct 2026; guion aprobado por el usuario): la estructura del ganador sin el diagnóstico.
# Estilo propio, distinto de Mateo y Sofi: subtítulos karaoke como los del ganador (blanco y la palabra que suena en amarillo),
# pastillas azul noche, banderita de Ecuador, piano "espacial" y tarjeta final de noche estrellada. Voz Edge es-EC-LuisNeural.
# v2 (15 oct, el usuario: "tiene mucha pausa y el frasco está difuminado"): montaje por planos sin silencios (cada frase
# empieza al terminar la anterior y sus planos duran lo que dura la frase), acercamientos de golpe, el frasco de la
# cocina sin difuminar (la IA lo hizo fiel a la etiqueta real) y 2 tomas del frasco real en pantalla completa.
# Sale en 9:16 (Reels e Historias) y en 1:1 (feed, como el ganador), con el mismo audio. Todo local, US$ 0.
# Uso: python anuncios/gomitas/video-motor/editar_motor.py [prueba]
import math, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.stdout.reconfigure(encoding="utf-8")
DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DIR.parent / 'historia-mateo'))
import editar_historias as eh  # noqa: E402
from editar_historias import W, H, FPS, SR, FF, F_BLACK, PRECIOS, texto_img, pegar, pop, logo, foto_frasco, voz, grupos, sfx, difuminar  # noqa: E402

eh.VOZ = 'es-EC-LuisNeural'  # voz de hombre: Mateo y Sofi tienen voz de mujer
eh.TMP = TMP = DIR / 'armado'
CLIPS, OUT = DIR / 'clips', DIR / 'PARA-SUBIR'
PARTES = {'p1': CLIPS / 'parte1.mp4', 'p2': CLIPS / 'parte2.mp4'}
BANDERA = DIR / 'bandera-ecuador.png'  # sacada del propio ganador (escudo incluido)
# El frasco real: la foto limpia (la misma de la tarjeta final) y la foto del usuario con el frasco plateado en la mano.
FOTOS_FRASCO = {'packshot': eh.FRASCO, 'mano': DIR.parent / 'real' / 'foto-real-frasco.jpg'}
Q = 1080             # lado del video 1:1
Y0 = (H - Q) // 2    # el cuadrado del centro del 9:16 empieza aquí
AMARILLO, NOCHE = (255, 214, 0), (22, 30, 82)
FIN_TARJETA = 3.5
GAP = 0.1            # silencio entre frases (antes ~1 s: el usuario lo sintió lento)

# Cada frase con sus planos. Plano de video: (parte, desde, hasta, acercamiento), segundos del clip de Buzzy (cortes reales:
# parte1 carita 0–5,1 · aula 5,1–10 · pantallitas 10–15 · tareas 15–20 · noche 20–25,2 · papá 25,2–30; parte2 motor 0–11 ·
# destello 11 · cocina 11,8–17,1 · desayuno 17,1–19,2 · cuento 19,2–22,3 · cohete 22,3–25,75 · celular 25,75–30).
# Un plano de video puede llevar (…, acercamiento, centro x 0–1, centro y 0–1, 'frasco'): 'frasco' baja el subtítulo
# para no tapar la etiqueta. Plano ('frasco', foto, segundos): la foto limpia del frasco como tarjeta que salta sobre la
# cocina desenfocada (no a pantalla completa: ahí se le leen las letritas que inventó la IA). La foto del frasco en la
# mano del usuario se veía mal en grande (15 oct: "horrible esa foto así en el video"): no se usa en el video.
# Los planos de video se reparten lo que dura la frase.
CFG = dict(
    rapidez='+10%',
    lineas=[
        ('Esto es lo que pasa en la cabecita de un niño que no puede quedarse quieto.', [('p1', 0.0, 2.2, 1.0), ('p1', 2.2, 5.1, 1.18)]),
        ('En clase quiere poner atención… pero cualquier ruido o dibujo se lo lleva.', [('p1', 5.2, 7.6, 1.0), ('p1', 7.6, 10.0, 1.2)]),
        ('Es como tener muchas ventanas abiertas en la mente, todas al mismo tiempo.', [('p1', 10.05, 12.6, 1.0), ('p1', 12.6, 14.9, 1.15)]),
        ('Y mientras más le dicen «¡quédate quieto!», más se frustra.', [('p1', 15.0, 16.8, 1.0), ('p1', 16.8, 19.9, 1.18)]),
        ('Hasta de noche, su cabecita sigue encendida.', [('p1', 20.3, 25.1, 1.0)]),
        ('Pero no es que no quiera: es que tiene un motor muy potente por dentro.', [('p1', 25.3, 27.6, 1.0), ('p1', 27.6, 29.95, 1.15)]),
        ('Un motor lleno de energía y creatividad… que a veces va tan rápido que cuesta frenarlo.',
         [('p2', 0.0, 2.0, 1.0), ('p2', 2.9, 5.0, 1.0), ('p2', 6.6, 8.4, 1.0), ('p2', 8.9, 10.7, 1.0)]),
        ('En su rutina, su papá sumó las Kids Gummies de magnesio sabor frambuesa.',
         [('p2', 10.9, 11.35, 1.0), ('p2', 12.0, 13.7, 1.0), ('frasco', 'packshot', 1.8), ('p2', 14.6, 16.0, 1.0)]),
        ('El magnesio contribuye al funcionamiento normal del sistema nervioso.', [('p2', 12.3, 15.3, 1.6, 0.70, 0.74, 'frasco'), ('p2', 16.0, 17.1, 1.0)]),
        ('Una en el desayuno y otra antes de dormir, desde los 2 años.', [('p2', 17.15, 19.1, 1.0), ('p2', 19.2, 22.3, 1.0)]),
        ('Un niño inquieto no es malcriado: tiene una chispa enorme.', [('p2', 22.33, 24.0, 1.0), ('p2', 24.0, 25.74, 1.12)]),
        ('Pídelas por WhatsApp a [Marca]: envío gratis y pagas al recibir.', [('p2', 25.8, 30.0, 1.0)]),
    ],
    # Texto arriba: (frase desde, frase hasta, texto), por número de frase (0 = la primera).
    arriba=[(0, 0, 'Niños que no se quedan quietos ⚡'), (4, 4, '🌙'), (7, 7, 'Sabor frambuesa 🍓'), (8, 8, 'Así es el frasco que le llega 📦'),
            (9, 9, '1 en el desayuno · 1 antes de dormir'), (11, 11, 'Envío GRATIS · pagas al recibir')],
    # Efectos al empezar una frase: (frase, tipo). La toma del frasco real suena con "pop".
    efectos=[(0, 'chispas'), (1, 'whoosh'), (2, 'zoom'), (3, 'whoosh'), (5, 'whoosh'), (6, 'motor'), (7, 'whoosh'), (9, 'whoosh'), (11, 'whoosh')],
    calma=[4],  # la noche: baja la música en esa frase
    portada=1.2,
    # Letras inventadas por la IA (parte, desde, hasta, caja en el clip 720x1280): el título del libro y la pantalla del celular.
    borrar=[('p2', 19.17, 22.34, (80, 850, 450, 1140)), ('p2', 25.75, 30.1, (0, 700, 230, 960))])


# ---------------------------------------------------------------- piezas del estilo
def karaoke(palabras, activa, tam=76):
    """Subtítulo como el del ganador: mayúsculas blancas con borde oscuro; la palabra que suena, en amarillo."""
    f = eh.fuente(F_BLACK, tam)
    txt = [p.upper() for p in palabras]
    esp = f.getlength(' ')
    anchos = [f.getlength(p) for p in txt]
    im = Image.new('RGBA', (int(sum(anchos) + esp * (len(txt) - 1)) + 40, int(tam * 1.7)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 20
    for i, p in enumerate(txt):
        d.text((x, 12), p, font=f, fill=AMARILLO if i == activa else (255, 255, 255), stroke_width=7, stroke_fill=(10, 10, 24))
        x += anchos[i] + esp
    im = im.crop(im.getbbox())
    return im if im.width <= W - 90 else im.resize((W - 90, int(im.height * (W - 90) / im.width)), Image.LANCZOS)


def pastilla_noche(texto):
    t = texto_img(texto, F_BLACK, 56, AMARILLO)
    pw, ph = t.width + 80, t.height + 44
    im = Image.new('RGBA', (pw + 20, ph + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((10, 10, pw + 10, ph + 10), radius=ph // 2, fill=(*NOCHE, 235), outline=(*AMARILLO, 255), width=4)
    im.alpha_composite(t, (10 + (pw - t.width) // 2, 10 + (ph - t.height) // 2))
    return im


def bandera(ancho):
    b = Image.open(BANDERA).convert('RGBA')
    b = b.resize((ancho, int(b.height * ancho / b.width)), Image.LANCZOS)
    im = Image.new('RGBA', (b.width + 8, b.height + 8), (255, 255, 255, 255))  # filo blanco, como una calcomanía
    im.alpha_composite(b, (4, 4))
    return im


def cielo(ancho, alto, semilla=5):
    """Fondo de noche estrellada (el mundo del primer cuadro), para la tarjeta final."""
    y = np.linspace(0, 1, alto)[:, None, None]
    arriba, abajo = np.array([12, 18, 58]), np.array([40, 32, 110])
    a = (arriba * (1 - y) + abajo * y) * np.ones((1, ancho, 1))
    im = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(semilla)
    for _ in range(int(ancho * alto / 9000)):
        x, yy, r = rng.integers(0, ancho), rng.integers(0, alto), rng.uniform(1.2, 4.2)
        col = (255, 200, 120, 230) if rng.random() < 0.3 else (170, 210, 255, 230)
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=col)
    return im.filter(ImageFilter.GaussianBlur(0.8))


_cielos = {}


def precio(i):
    a, b = PRECIOS[i]
    grande = i == 1
    fondo, color = (AMARILLO, NOCHE) if grande else ((255, 255, 255), NOCHE)
    tam = 104 if grande else 74
    t1, t2 = texto_img(a, F_BLACK, int(tam * 0.55), color), texto_img(b, F_BLACK, tam, color)
    ancho, alto = max(t1.width, t2.width) + 70, t1.height + t2.height + 60
    tag = Image.new('RGBA', (ancho + 20, alto + 20), (0, 0, 0, 0))
    ImageDraw.Draw(tag).rounded_rectangle((10, 10, ancho + 10, alto + 10), radius=36, fill=(*fondo, 255))
    tag.alpha_composite(t1, (10 + (ancho - t1.width) // 2, 34))
    tag.alpha_composite(t2, (10 + (ancho - t2.width) // 2, 34 + t1.height + 10))
    return tag


def tarjeta(t, cuadrada=False):
    """Tarjeta final animada: frasco real grande, precios (el 2 x $30 más grande), envío, logo y bandera."""
    ancho, alto = (Q, Q) if cuadrada else (W, H)
    if (ancho, alto) not in _cielos:
        _cielos[(ancho, alto)] = cielo(ancho, alto)
    im = _cielos[(ancho, alto)].copy()
    envio = texto_img('🚚 Envío GRATIS · Pagas al recibir', F_BLACK, 50 if cuadrada else 56, (255, 255, 255))
    if cuadrada:
        pegar(im, foto_frasco(420, -3), 300, 520, pop((t - 0.05) / 0.4))
        for i in range(3):
            pegar(im, precio(i), 800, (230, 500, 770)[i], 0.82 * pop((t - 0.35 - 0.12 * i) / 0.4))
        pegar(im, envio, Q / 2, 985, pop((t - 0.9) / 0.4))
        pegar(im, logo(220), 150, 70, pop((t - 1.1) / 0.4))
        im.alpha_composite(bandera(120), (Q - 150, 40))
    else:
        pegar(im, foto_frasco(600, -3), W / 2, 770, pop((t - 0.05) / 0.4))
        for i in range(3):
            pegar(im, precio(i), W / 2 + (i - 1) * 330, 1420, pop((t - 0.35 - 0.12 * i) / 0.4), giro=(-4, 0, 4)[i])
        pegar(im, envio, W / 2, 1660, pop((t - 0.9) / 0.4))
        pegar(im, logo(330), W / 2, 1800, pop((t - 1.1) / 0.4))
        im.alpha_composite(bandera(150), (W - 200, 300))
    return im


# ---------------------------------------------------------------- audio sintetizado (sin derechos)
_pn = {}


def piano(f, dur=2.4):
    k = (round(f, 2), dur)
    if k not in _pn:
        t = np.arange(int(dur * SR)) / SR
        s = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-1.5 * t) + 0.2 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-3 * t)
        _pn[k] = np.minimum(1, t / 0.008) * s * np.exp(-1.6 * t)
    return _pn[k]


def colchon(fs, dur):
    t = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * t) + np.sin(2 * np.pi * f * 1.004 * t) for f in fs) / (2 * len(fs))
    return s * np.minimum(1, t / 0.8) * np.minimum(1, (dur - t) / 0.8)


def musica_espacial(dur, calma=()):
    """Piano en arpegio sobre un colchón grave (Rem – Sib – Fa – Do), 84 bpm: más ágil que la primera versión."""
    n = int(dur * SR) + 2 * SR
    out = np.zeros(n)

    def poner(s, t0, vol):
        i = int(t0 * SR)
        m = min(len(s), n - i)
        if m > 0:
            out[i:i + m] += vol * s[:m]
    tiempo = 60 / 84
    acordes = [(146.83, 174.61, 220.0), (116.54, 146.83, 174.61), (174.61, 220.0, 261.63), (130.81, 164.81, 196.0)]
    for c in range(int(dur / (4 * tiempo)) + 1):
        ac, t0 = acordes[c % 4], c * 4 * tiempo
        poner(colchon([f / 2 for f in ac], 4 * tiempo + 0.6), t0, 0.12)
        for j, idx in enumerate((0, 1, 2, 1, 0, 2, 1, 2)):  # corcheas
            poner(piano(ac[idx] * 2, 1.8), t0 + j * tiempo / 2, 0.075 if j % 2 else 0.09)
    out = out[:int(dur * SR)]
    for a, b, vol in calma:
        out[int(a * SR):int(b * SR)] *= vol
    return out


def efecto(tipo):
    if tipo != 'chispas':
        return sfx(tipo)
    t = np.arange(int(0.9 * SR)) / SR
    out = np.zeros(len(t))
    rng = np.random.default_rng(4)
    for _ in range(14):  # destellitos agudos al azar
        t0, f = rng.uniform(0, 0.7), rng.uniform(2200, 4200)
        i = int(t0 * SR)
        tt = t[:len(t) - i]
        out[i:] += np.sin(2 * np.pi * f * tt) * np.exp(-28 * tt)
    return 0.12 * out


# ---------------------------------------------------------------- planos
def leer_tramo(ruta, desde, dur):
    """Cuadros de un tramo del clip, ya en 1080x1920 a 30 cuadros/s. Si el clip se acaba, repite el último."""
    n = max(1, round(dur * FPS))
    p = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-ss', f'{desde:.3f}', '-i', str(ruta), '-t', f'{dur + 0.2:.3f}',
                          '-vf', f'scale={W}:{H}:flags=lanczos,fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)  # al cortar el tramo, ffmpeg se queja del tubo cerrado
    tam, ultimo, k = W * H * 3, None, 0
    while k < n:
        b = p.stdout.read(tam)
        if len(b) < tam:
            break
        ultimo = Image.frombytes('RGB', (W, H), b).convert('RGBA')
        yield ultimo
        k += 1
    p.stdout.close()
    p.wait()
    for _ in range(n - k):
        yield ultimo


def acercar(fr, z, cx=None, cy=None):
    """Recorta y agranda (acercamiento de cámara): al centro, o hacia el punto (cx, cy) dado en fracción del cuadro."""
    if z <= 1.001:
        return fr
    w, h = W / z, H / z
    x0 = (W - w) / 2 if cx is None else min(max(cx * W - w / 2, 0), W - w)
    y0 = (H - h) * 0.42 if cy is None else min(max(cy * H - h / 2, 0), H - h)
    return fr.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))


_fotos = {}


def foto_cubre(nombre):
    """La foto del frasco real cubriendo todo el 9:16 (recorta lo que sobra a los lados o arriba y abajo)."""
    if nombre not in _fotos:
        f = Image.open(FOTOS_FRASCO[nombre]).convert('RGBA')
        k = max(W / f.width, H / f.height)
        f = f.resize((math.ceil(f.width * k), math.ceil(f.height * k)), Image.LANCZOS)
        x0, y0 = (f.width - W) // 2, (f.height - H) // 2
        _fotos[nombre] = f.crop((x0, y0, x0 + W, y0 + H))
    return _fotos[nombre]


_fondo_cocina = None


def fondo_cocina():
    """La cocina del clip, desenfocada y un poco más oscura, para que el frasco resalte encima."""
    global _fondo_cocina
    if _fondo_cocina is None:
        fr = next(leer_tramo(PARTES['p2'], 12.4, 0.05)).filter(ImageFilter.GaussianBlur(28))
        fr.alpha_composite(Image.new('RGBA', (W, H), (40, 20, 10, 70)))
        _fondo_cocina = fr
    return _fondo_cocina


def tarjeta_frasco(nombre, ancho=640):
    """La foto limpia del frasco con esquinas redondeadas, borde blanco y sombra."""
    f = Image.open(FOTOS_FRASCO[nombre]).convert('RGBA')
    f = f.resize((ancho, int(f.height * ancho / f.width)), Image.LANCZOS)
    b = 14
    im = Image.new('RGBA', (f.width + 2 * b + 80, f.height + 2 * b + 80), (0, 0, 0, 0))
    sombra = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((44, 54, 44 + f.width + 2 * b, 54 + f.height + 2 * b), radius=48, fill=(0, 0, 0, 150))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(im).rounded_rectangle((40, 40, 40 + f.width + 2 * b, 40 + f.height + 2 * b), radius=48, fill=(255, 255, 255, 255))
    mascara = Image.new('L', f.size, 0)
    ImageDraw.Draw(mascara).rounded_rectangle((0, 0, f.width - 1, f.height - 1), radius=38, fill=255)
    im.paste(f, (40 + b, 40 + b), mascara)
    return im


def cuadros_frasco(nombre, dur):
    """El frasco salta sobre la cocina desenfocada (con destello y brillitos) y queda flotando, acercándose despacio."""
    fondo, carta = fondo_cocina(), tarjeta_frasco(nombre)
    rng = np.random.default_rng(7)
    brillos = [(rng.uniform(140, W - 140), rng.uniform(380, 1560), rng.uniform(0, 1), rng.uniform(5, 12)) for _ in range(16)]
    n = round(dur * FPS)
    for k in range(n):
        u, s = k / max(1, n - 1), k / FPS
        fr = fondo.copy()
        d = ImageDraw.Draw(fr)
        for x, y, fase, r in brillos:  # brillitos que titilan alrededor
            a = max(0.0, math.sin(2 * math.pi * (s * 1.6 + fase)))
            if a > 0.05:
                rr = r * (0.6 + 0.4 * a)
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 236, 170, int(200 * a)))
        pegar(fr, carta, W / 2, 960 - 12 * math.sin(math.pi * u), pop(s / 0.35) * (1 + 0.04 * u), giro=-2 + 2 * u)
        if k < 0.15 * FPS:
            fr.alpha_composite(Image.new('RGBA', (W, H), (255, 250, 235, int(220 * (1 - k / (0.15 * FPS))))))
        yield fr


def planear(cfg):
    """Voz frase por frase (sin silencios) y los planos de cada frase con su duración. → (lineas, planos, subs, total)"""
    lineas, planos, subs, t = [], [], [], 0.0
    for i, (texto, tomas) in enumerate(cfg['lineas']):
        datos, pal = voz(texto, cfg['rapidez'])
        dur = len(datos) / SR + GAP
        lineas.append((t, t + dur, datos))
        gs = grupos(pal)
        for j, g in enumerate(gs):
            a = t + g[0][0]
            b = t + (gs[j + 1][0][0] if j + 1 < len(gs) else g[-1][1] + 0.2)
            subs.append((a, b, [(t + pa, karaoke([p for _, _, p in g], k)) for k, (pa, _, _) in enumerate(g)]))
        # Los planos del frasco duran lo suyo; los de video se reparten el resto según lo que da cada uno.
        fijo = sum(tm[2] for tm in tomas if tm[0] == 'frasco')
        video = [tm for tm in tomas if tm[0] != 'frasco']
        resto = max(0.4 * len(video), dur - fijo)
        disp = [tm[2] - tm[1] for tm in video]
        reparto = [resto * d / sum(disp) for d in disp]
        if any(r > d + 0.01 for r, d in zip(reparto, disp)):
            print(f'  ⚠ frase {i + 1}: faltan {resto - sum(disp):.2f} s de video (se repite el último cuadro)')
        it = iter(reparto)
        for tm in tomas:
            d = tm[2] if tm[0] == 'frasco' else next(it)
            planos.append((t, d, i, tm))
            t += d
    return lineas, planos, subs, t


# ---------------------------------------------------------------- armado
def codificador(ancho, alto, ruta):
    return subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ancho}x{alto}',
                             '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                             str(ruta)], stdin=subprocess.PIPE)


def armar(prueba=False):
    cfg = CFG
    TMP.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    lineas, planos, subs, dur_video = planear(cfg)
    inicio = [a for a, _, _ in lineas]
    fin = [b for _, b, _ in lineas]
    print(f'  video sin la tarjeta: {dur_video:.1f} s ({len(planos)} planos)')
    arriba = [(inicio[a], fin[b], pastilla_noche(tx)) for a, b, tx in cfg['arriba']]
    lg9, lg1, bd9, bd1 = logo(210), logo(170), bandera(150), bandera(120)
    v9, v1 = TMP / 'motor-9x16.mp4', TMP / 'motor-1x1.mp4'
    enc9, enc1 = codificador(W, H, v9), codificador(Q, Q, v1)
    hojas, k = [], 0
    en_frasco = [(t0, t0 + d) for t0, d, _, tm in planos if tm[0] == 'frasco' or tm[-1] == 'frasco']

    def capas(fr, t, cuadrada, subtitulos=True):
        """Logo, bandera, texto arriba y subtítulo sobre un cuadro (9:16 o 1:1). Las portadas van sin subtítulo."""
        if cuadrada:
            fr.alpha_composite(lg1, (28, 28))
            fr.alpha_composite(bd1, (Q - 150, 34))
        else:
            fr.alpha_composite(lg9, (40, 300))
            fr.alpha_composite(bd9, (W - 200, 300))
        for a, b, im in arriba:
            if a <= t < b:
                pegar(fr, im, (Q if cuadrada else W) / 2, 175 if cuadrada else 480, pop((t - a) / 0.25))
        # Sobre el frasco real el subtítulo baja, debajo de la etiqueta.
        frasco = any(a <= t < b for a, b in en_frasco)
        cy = (990 if frasco else 910) if cuadrada else (1600 if frasco else 1330)
        for a, b, varias in subs if subtitulos else []:
            if a <= t < b:
                im = next((im for tp, im in reversed(varias) if t >= tp), varias[0][1])
                pegar(fr, im, (Q if cuadrada else W) / 2, cy, pop((t - a) / 0.15))

    for t0, d, _, tm in planos:
        if tm[0] == 'frasco':
            cuadros = cuadros_frasco(tm[1], d)
        else:
            parte, desde, _, z, *punto = tm
            cx, cy = (punto[0], punto[1]) if len(punto) >= 2 else (None, None)
            cuadros = leer_tramo(PARTES[parte], desde, d)
        for j, fr in enumerate(cuadros):
            t = k / FPS
            if tm[0] != 'frasco':
                ts = desde + j / FPS  # segundo del clip de Buzzy
                for p, a, b, caja in cfg['borrar']:
                    if p == parte and a <= ts < b:
                        difuminar(fr, caja, W / 720)
                golpe = 1 + 0.06 * max(0.0, 1 - j / (0.2 * FPS))  # cada plano entra con un golpe de zoom
                fr = acercar(fr, z * golpe, cx, cy)
            cuad = fr.crop((0, Y0, W, Y0 + Q))
            if prueba is None and abs(t - cfg['portada']) < 0.5 / FPS:  # portadas con logo, bandera y nota, sin subtítulo
                for base, cuadrada, nombre in ((fr.copy(), False, '9x16'), (cuad.copy(), True, '1x1')):
                    capas(base, t, cuadrada, subtitulos=False)
                    base.convert('RGB').save(OUT / f'portada-motor-{nombre}.jpg', quality=92)
            capas(fr, t, False)
            capas(cuad, t, True)
            enc9.stdin.write(fr.convert('RGB').tobytes())
            enc1.stdin.write(cuad.convert('RGB').tobytes())
            if prueba and k % 15 == 0:
                hojas.append(fr.convert('RGB').resize((270, 480)))
            k += 1
    dur_clip = k / FPS
    for j in range(int(FIN_TARJETA * FPS)):
        t = j / FPS
        f9, f1 = tarjeta(t), tarjeta(t, cuadrada=True)
        enc9.stdin.write(f9.convert('RGB').tobytes())
        enc1.stdin.write(f1.convert('RGB').tobytes())
        if prueba and j % 15 == 0:
            hojas.append(f9.convert('RGB').resize((270, 480)))
    for e in (enc9, enc1):
        e.stdin.close()
        e.wait()
    total = dur_clip + FIN_TARJETA
    # Audio: voz + música con ducking + efectos (el mismo para los dos tamaños)
    n = int(total * SR)
    pv = np.zeros(n)
    for t0, _, datos in lineas:
        i = int(t0 * SR)
        m = min(len(datos), n - i)
        pv[i:i + m] += datos[:m]
    env = np.convolve(np.abs(pv), np.ones(4800) / 4800, mode='same')
    calma = [(inicio[i], fin[i], 0.45) for i in cfg['calma']]
    mus = musica_espacial(total, calma) * (1 - 0.5 * np.clip(env / 0.03, 0, 1))
    mus[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))
    fx = np.zeros(n)
    marcas = [(inicio[i], tipo) for i, tipo in cfg['efectos']] + [(a, 'pop') for a, _ in en_frasco] + [(dur_clip, 'chispas')]
    for t0, tipo in marcas:
        s = efecto(tipo)
        i = int(t0 * SR)
        m = min(len(s), n - i)
        fx[i:i + m] += s[:m]
    mezcla = 1.3 * pv + 0.5 * mus + 0.55 * fx
    mezcla = mezcla / max(1e-6, np.max(np.abs(mezcla))) * 0.92
    wav = TMP / 'motor-audio.wav'
    with wave.open(str(wav), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mezcla * 32767).astype(np.int16).tobytes())
    for v, nombre in ((v9, 'gomitas-motor-9x16.mp4'), (v1, 'gomitas-motor-1x1.mp4')):
        subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(v), '-i', str(wav), '-c:v', 'copy',
                        '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9', '-c:a', 'aac', '-b:a', '160k', '-ar', str(SR), '-ac', '2',
                        '-shortest', '-movflags', '+faststart', str(OUT / nombre)], check=True)
    if hojas:
        cols = 8
        hoja = Image.new('RGB', (cols * 270, math.ceil(len(hojas) / cols) * 480), (0, 0, 0))
        for i, h in enumerate(hojas):
            hoja.paste(h, ((i % cols) * 270, (i // cols) * 480))
        hoja.save(TMP / 'motor-hoja.jpg', quality=82)
    print(f'Listo: gomitas-motor-9x16.mp4 y gomitas-motor-1x1.mp4 ({total:.1f} s)')


if __name__ == '__main__':
    armar(prueba=True if 'prueba' in sys.argv else None)
