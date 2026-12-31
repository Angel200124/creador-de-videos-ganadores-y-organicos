# Arma los 2 videos de historia de las gomitas (14 oct 2026, guiones aprobados por el usuario):
#   mateo — "La cabecita de Mateo" (subtítulos en tiras de cuaderno, caja de música, tarjeta de cuaderno)
#   sofi  — "Peques a mil por hora" (burbujas de dibujo, cuerdas alegres, tarjeta coral)
# Cada uno se ve y suena distinto a los anteriores (regla del usuario). Voz: Edge es-EC-AndreaNeural (edge-tts 7.3.1).
# Todo local, US$ 0. Uso: python anuncios/gomitas/historia-mateo/editar_historias.py mateo|sofi [prueba]
import asyncio, hashlib, math, subprocess, sys, unicodedata, wave
from pathlib import Path
import numpy as np
import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.stdout.reconfigure(encoding="utf-8")

DIR = Path(__file__).resolve().parent
RAIZ = DIR.parents[3]
CLIPS, TMP, OUT = DIR / 'clips', DIR / 'armado', DIR / 'PARA-SUBIR'
FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS, SR = 1080, 1920, 30, 48000
VOZ = 'es-EC-AndreaNeural'
LOGO = RAIZ / 'mi-marca' / 'logo.png'
FRASCO = RAIZ / 'productos' / 'gomitas' / 'fotos' / 'frasco.jpg'
F_PRINT, F_PRINT_B = 'C:/Windows/Fonts/segoepr.ttf', 'C:/Windows/Fonts/segoeprb.ttf'
F_BLACK, F_EMO = 'C:/Windows/Fonts/seguibl.ttf', 'C:/Windows/Fonts/seguiemj.ttf'
PRECIOS = [('1 x', '$20'), ('2 x', '$30'), ('3 x', '$40')]

# Voz: (segundo en que empieza, texto). Texto arriba: (desde, hasta, texto). Efectos: (segundo, tipo).
VIDEOS = {
    'mateo': dict(
        clip='mateo.mp4', rapidez='+4%', estilo='cuaderno', musica='cajita',
        voz=[(0.25, 'Así se siente la cabecita de Mateo cuando le dicen: «¡Concéntrate!»'),
             (3.2, 'Él quiere quedarse quieto, quiere terminar la tarea…'),
             (6.7, '…pero su cabeza va más rápido que él.'),
             (10.2, 'Y de noche, su cuerpo quiere descansar, pero su cabeza sigue prendida.'),
             (14.1, 'Hasta que su mamá entendió: no necesitaba más presión… necesitaba paciencia y una rutina tranquila.'),
             (19.2, 'Y en esa rutina ahora están sus gomitas de magnesio sabor frambuesa:'),
             (22.6, 'el magnesio contribuye al funcionamiento normal del sistema nervioso.'),
             (27.0, 'Pídelas por WhatsApp a [Marca]: envío gratis y pagas al recibir.')],
        arriba=[(0.0, 3.0, '«¡Concéntrate!» 😩'), (3.0, 10.0, 'Todos los días lo mismo…'),
                (10.0, 14.0, 'De noche tampoco para 🌙'), (14.0, 17.5, 'Paciencia y rutina 💛'),
                (17.5, 22.5, 'Sabor frambuesa 🍓'), (26.8, 30.0, 'Envío GRATIS · pagas al recibir')],
        efectos=[(0.0, 'whoosh'), (17.5, 'campana')], destello=17.5,
        # Altura de los subtítulos donde el centro tapa la cara (gancho) o la etiqueta (frasco en primer plano).
        subs_y=[(0.0, 3.25, 1730), (17.3, 19.4, 1800)], portada=1.3,
        # La IA copió el medallón de la etiqueta (con letras inventadas) en el polo: se difumina (coordenadas del clip 720x1280).
        borrar=[(3.1, 6.15, (318, 868, 398, 975)), (6.1, 9.95, (352, 722, 428, 818)), (18.8, 22.25, (382, 945, 515, 1115), 'relleno'),
                (22.2, 26.1, (545, 885, 622, 1000))],
        frase_final='A veces no es que no quiera…\nes que necesita paciencia 💛'),
    'sofi': dict(
        clip='sofi.mp4', rapidez='+8%', estilo='burbuja', musica='cuerdas',
        voz=[(0.2, '¿Por qué hay peques que viven a mil por hora?'),
             (3.2, 'Imagina tener veinte ventanas abiertas en la cabeza… todas al mismo tiempo.'),
             (8.1, 'Y un motorcito que no quiere apagarse…'),
             (12.0, '…ni siquiera a la hora de dormir.'),
             (15.0, 'Por eso, su mamá eligió algo rico para ella:'),
             (18.3, 'las Kids Gummies de magnesio sabor frambuesa. El magnesio contribuye a la función psicológica normal.', '+14%'),
             (24.3, 'Una en el desayuno y otra antes de dormir, desde los 2 años.'),
             (27.2, 'Pídelas por WhatsApp a [Marca]: envío gratis y pagas al recibir.')],
        arriba=[(0.0, 3.0, '¿Peques a mil por hora? 🏎️'), (3.0, 8.0, '20 ventanas abiertas 🧠'), (12.0, 15.0, '🌙'),
                (18.0, 23.0, 'Sabor frambuesa 🍓'), (23.0, 27.0, '1 en el desayuno · 1 antes de dormir'),
                (27.0, 30.0, 'Envío GRATIS · pagas al recibir')],
        efectos=[(0.0, 'whoosh'), (3.0, 'zoom'), (8.0, 'motor'), (18.0, 'pop')], destello=18.0,
        subs_y=[(0.0, 3.1, 1760), (17.8, 19.0, 1800)], portada=1.5, nota_y=490,
        # Letras inventadas por la IA: letrero del trencito, título del libro y pantalla del celular.
        borrar=[(8.0, 11.84, (50, 686, 212, 760), 'tapar'), (23.88, 26.63, (200, 960, 700, 1180)), (26.62, 27.85, (200, 730, 490, 1100)),
                (27.85, 28.3, (305, 690, 485, 1010))],
        frase_final=''),
    # Versión corta: quita el tramo del medio donde más gente se iba.
    'mateo-corto': dict(
        clip='mateo.mp4', segmentos=[(0.0, 6.125), (13.667, 30.05)], rapidez='+10%', estilo='cuaderno', musica='cajita',
        voz=[(0.25, 'Así se siente la cabecita de Mateo cuando le dicen: «¡Concéntrate!»'),
             (3.7, 'Quiere quedarse quieto… pero su cabeza va más rápido.'),
             (6.75, 'Su mamá entendió: necesitaba paciencia.'),
             (9.4, 'Y en su rutina, sus gomitas de magnesio sabor frambuesa:'),
             (12.6, 'el magnesio contribuye al funcionamiento normal del sistema nervioso.'),
             (18.45, 'Pídelas por WhatsApp a [Marca]: envío gratis y pagas al recibir.')],
        arriba=[(0.0, 3.3, '«¡Concéntrate!» 😩'), (3.3, 6.1, 'Todos los días lo mismo…'), (6.1, 9.3, 'Paciencia y rutina 💛'),
                (9.3, 14.6, 'Frambuesa 🍓 2 x $30'), (14.6, 18.4, 'Desde los 2 años ✔️'),
                (18.4, 22.5, 'Envío GRATIS · pagas al recibir')],
        efectos=[(0.0, 'whoosh'), (9.29, 'campana')], destello=9.29, calma=[],
        subs_y=[(0.0, 3.25, 1730), (9.2, 11.9, 1800)], portada=1.3,
        borrar=[(3.1, 6.12, (318, 868, 398, 975)), (11.26, 14.71, (382, 945, 515, 1115), 'relleno'),
                (14.66, 18.56, (545, 885, 622, 1000))],
        frase_final='A veces no es que no quiera…\nes que necesita paciencia 💛'),
}
FIN_TARJETA = 4.0

# ---------------------------------------------------------------- texto con emojis
_f = {}


def fuente(ruta, tam):
    if (ruta, tam) not in _f:
        _f[(ruta, tam)] = ImageFont.truetype(ruta, tam)
    return _f[(ruta, tam)]


def es_emoji(ch):
    return ord(ch) >= 0x2190 and unicodedata.category(ch) in ('So', 'Sk', 'Mn', 'Cf') or ord(ch) in (0xFE0F, 0x200D)


def partes(linea):
    out, act, emo = [], '', None
    for ch in linea:
        e = es_emoji(ch)
        if emo is None or e == emo:
            act += ch
        else:
            out.append((act, emo))
            act = ch
        emo = e
    if act:
        out.append((act, emo))
    return out


def texto_img(texto, ruta, tam, color, interlinea=1.12):
    """Texto (con emojis a color y saltos \\n) en una imagen RGBA recortada."""
    lineas = texto.split('\n')
    f, fe = fuente(ruta, tam), fuente(F_EMO, int(tam * 0.92))
    medidas = []
    for ln in lineas:
        ancho = sum((fe if e else f).getlength(p) for p, e in partes(ln))
        medidas.append(ancho)
    alto_l = int(tam * 1.45)
    im = Image.new('RGBA', (int(max(medidas)) + 20, int(alto_l * (len(lineas) - 1) * interlinea + alto_l) + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(lineas):
        x = (im.width - medidas[i]) / 2
        y = int(i * alto_l * interlinea)
        for p, e in partes(ln):
            if e:
                d.text((x, y + tam * 0.12), p, font=fe, embedded_color=True)
                x += fe.getlength(p)
            else:
                d.text((x, y), p, font=f, fill=color)
                x += f.getlength(p)
    return im.crop(im.getbbox() or (0, 0, 1, 1))


def pegar(lienzo, im, cx, cy, escala=1.0, giro=0.0):
    if escala <= 0.01:
        return
    if giro:
        im = im.rotate(giro, resample=Image.BICUBIC, expand=True)
    if abs(escala - 1) > 0.01:
        im = im.resize((max(1, int(im.width * escala)), max(1, int(im.height * escala))), Image.LANCZOS)
    lienzo.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def pop(u):
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    e = 1 - (1 - min(1, u / 0.6)) ** 3
    return 0.5 + 0.62 * e if u < 0.6 else 1.12 - 0.12 * (1 - (1 - (u - 0.6) / 0.4) ** 3)


# ---------------------------------------------------------------- piezas de cada estilo
def tira_cuaderno(texto):
    """Subtítulo: tira de hoja de cuaderno (papel crema, renglón celeste, margen rojo, letra a mano azul)."""
    t = texto_img(texto, F_PRINT_B, 64, (31, 58, 147))
    pw, ph = t.width + 120, t.height + 60
    im = Image.new('RGBA', (pw + 24, ph + 24), (0, 0, 0, 0))
    sombra = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rectangle((16, 18, pw + 16, ph + 18), fill=(0, 0, 0, 90))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, pw + 8, ph + 8), fill=(255, 252, 240, 255))
    for y in range(8 + 44, ph + 8, 44):
        d.line((8, y, pw + 8, y), fill=(160, 205, 235, 255), width=2)
    d.line((8 + 58, 8, 8 + 58, ph + 8), fill=(226, 92, 92, 255), width=3)
    im.alpha_composite(t, (8 + 80, 8 + 26))
    return im


def nota_adhesiva(texto):
    t = texto_img(texto, F_PRINT_B, 58, (70, 50, 10))
    pw, ph = max(t.width + 90, 360), t.height + 70
    im = Image.new('RGBA', (pw + 30, ph + 30), (0, 0, 0, 0))
    sombra = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rectangle((18, 20, pw + 18, ph + 20), fill=(0, 0, 0, 80))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).rectangle((10, 10, pw + 10, ph + 10), fill=(255, 226, 92, 255))
    im.alpha_composite(t, (10 + (pw - t.width) // 2, 10 + (ph - t.height) // 2))
    return im


def burbuja(texto, fondo=(255, 255, 255), borde=(255, 111, 97), color=(40, 40, 70), tam=66):
    """Subtítulo: burbuja de dibujo redondeada con borde coral y colita."""
    t = texto_img(texto, F_BLACK, tam, color)
    pw, ph = t.width + 90, t.height + 56
    im = Image.new('RGBA', (pw + 40, ph + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 14, pw + 14, ph + 14), radius=ph // 2, fill=(*borde, 255))
    d.polygon([(pw // 2 - 18, ph + 8), (pw // 2 + 28, ph + 8), (pw // 2 - 8, ph + 58)], fill=(*borde, 255))
    d.rounded_rectangle((22, 22, pw + 6, ph + 6), radius=ph // 2 - 8, fill=(*fondo, 255))
    d.polygon([(pw // 2 - 10, ph + 2), (pw // 2 + 18, ph + 2), (pw // 2 - 4, ph + 42)], fill=(*fondo, 255))
    im.alpha_composite(t, (14 + (pw - t.width) // 2, 14 + (ph - t.height) // 2))
    return im


def pastilla_coral(texto):
    return burbuja(texto, fondo=(255, 111, 97), borde=(255, 255, 255), color=(255, 255, 255), tam=60)


def logo(ancho=210):
    im = Image.open(LOGO).convert('RGBA')
    return im.resize((ancho, int(im.height * ancho / im.width)), Image.LANCZOS)


def foto_frasco(ancho=520, giro=4):
    """El frasco real como foto pegada: borde blanco, sombra y dos cintas."""
    f = Image.open(FRASCO).convert('RGBA')
    f = f.resize((ancho, int(f.height * ancho / f.width)), Image.LANCZOS)
    b = 22
    im = Image.new('RGBA', (f.width + 2 * b + 60, f.height + 2 * b + 60), (0, 0, 0, 0))
    sombra = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rectangle((40, 44, 40 + f.width + 2 * b, 44 + f.height + 2 * b), fill=(0, 0, 0, 110))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(12)))
    ImageDraw.Draw(im).rectangle((30, 30, 30 + f.width + 2 * b, 30 + f.height + 2 * b), fill=(255, 255, 255, 255))
    im.alpha_composite(f, (30 + b, 30 + b))
    cinta = Image.new('RGBA', (170, 54), (250, 240, 200, 170))
    im.alpha_composite(cinta.rotate(-12, expand=True), (40, 4))
    im.alpha_composite(cinta.rotate(14, expand=True), (im.width - 220, 0))
    return im.rotate(giro, resample=Image.BICUBIC, expand=True)


def tarjeta_precios(estilo, u):
    """Fila de 3 precios; el 2 x $30 más grande. u = avance de la animación (0–1)."""
    capa = Image.new('RGBA', (W, 420), (0, 0, 0, 0))
    for i, (a, b) in enumerate(PRECIOS):
        k = pop((u - 0.15 * i) / 0.45)
        if k <= 0:
            continue
        grande = i == 1
        if estilo == 'cuaderno':
            fondo, color = ((226, 60, 60), (255, 255, 255)) if grande else ((255, 252, 240), (31, 58, 147))
        else:
            fondo, color = ((255, 111, 97), (255, 255, 255)) if grande else ((255, 255, 255), (40, 120, 200))
        tam = 104 if grande else 74
        t1 = texto_img(a, F_BLACK, int(tam * 0.55), color)
        t2 = texto_img(b, F_BLACK, tam, color)
        ancho, alto = max(t1.width, t2.width) + 70, t1.height + t2.height + 60
        tag = Image.new('RGBA', (ancho + 20, alto + 20), (0, 0, 0, 0))
        ImageDraw.Draw(tag).rounded_rectangle((10, 10, ancho + 10, alto + 10), radius=36, fill=(*fondo, 255),
                                              outline=(31, 58, 147) if estilo == 'cuaderno' and not grande else None, width=4)
        tag.alpha_composite(t1, (10 + (ancho - t1.width) // 2, 34))
        tag.alpha_composite(t2, (10 + (ancho - t2.width) // 2, 34 + t1.height + 10))
        pegar(capa, tag, W / 2 + (i - 1) * 330, 210, k, giro=(-4, 0, 4)[i])
    return capa


def fondo_tarjeta(estilo):
    if estilo == 'cuaderno':
        im = Image.new('RGBA', (W, H), (255, 252, 240, 255))
        d = ImageDraw.Draw(im)
        for y in range(160, H, 66):
            d.line((0, y, W, y), fill=(170, 210, 236, 255), width=3)
        d.line((128, 0, 128, H), fill=(226, 92, 92, 255), width=4)
        return im
    im = Image.new('RGBA', (W, H), (255, 140, 120, 255))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(3)
    for _ in range(70):
        x, y, r = rng.integers(0, W), rng.integers(0, H), rng.integers(8, 22)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 120) if rng.random() < 0.5 else (120, 200, 255, 160))
    return im


def tarjeta_final(cfg, t):
    """Tarjeta final animada: frase, frasco real, precios, envío y logo grande."""
    est = cfg['estilo']
    im = fondo_tarjeta(est)
    if cfg['frase_final']:
        pegar(im, texto_img(cfg['frase_final'], F_PRINT_B, 64, (31, 58, 147)), W / 2, 300, pop(t / 0.5))
    pegar(im, foto_frasco(470 if est == 'cuaderno' else 500, 4 if est == 'cuaderno' else -3), W / 2, 830 if cfg['frase_final'] else 760,
          pop((t - 0.15) / 0.5))
    im.alpha_composite(tarjeta_precios(est, (t - 0.5) / 1.2), (0, 1180))
    envio = texto_img('🚚 Envío GRATIS · Pagas al recibir', F_BLACK, 56, (31, 58, 147) if est == 'cuaderno' else (255, 255, 255))
    pegar(im, envio, W / 2, 1640, pop((t - 1.2) / 0.5))
    pegar(im, logo(330), W / 2, 1790, pop((t - 1.4) / 0.5))
    return im


# ---------------------------------------------------------------- voz
async def _tts(texto, mp3, rapidez):
    com = edge_tts.Communicate(texto, VOZ, rate=rapidez, boundary='WordBoundary')
    palabras = []
    with open(mp3, 'wb') as f:
        async for ch in com.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                palabras.append((ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7, ch['text']))
    return palabras


def voz(texto, rapidez):
    clave = hashlib.md5(f'{VOZ}{rapidez}{texto}'.encode()).hexdigest()[:10]
    mp3, wav, txt = TMP / f'vo-{clave}.mp3', TMP / f'vo-{clave}.wav', TMP / f'vo-{clave}.txt'
    if not wav.exists():
        pal = asyncio.run(_tts(texto, mp3, rapidez))
        txt.write_text('\n'.join(f'{a}\t{b}\t{p}' for a, b, p in pal), encoding='utf-8')
        subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(mp3), '-ar', str(SR), '-ac', '1', str(wav)], check=True)
    pal = [(float(a), float(b), p) for a, b, p in (l.split('\t') for l in txt.read_text(encoding='utf-8').splitlines() if l)]
    with wave.open(str(wav)) as w:
        datos = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    fin = len(datos)
    while fin > 0 and abs(datos[fin - 1]) < 0.003:
        fin -= 1
    return datos[:fin + int(0.05 * SR)], pal


def grupos(palabras, maximo=3):
    """Subtítulos de 2–3 palabras; corta antes en comas y puntos."""
    out, act = [], []
    for a, b, p in palabras:
        act.append((a, b, p))
        if len(act) >= maximo or p[-1:] in ',.:;?!…»':
            out.append(act)
            act = []
    if act:
        out.append(act)
    return out


# ---------------------------------------------------------------- audio sintetizado (sin derechos)
def nota(f, dur, tipo):
    t = np.arange(int(dur * SR)) / SR
    if tipo == 'campanita':
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t)) * np.exp(-3.2 * t)
    # Cuerda pulsada (Karplus-Strong) para el estilo alegre.
    n = int(SR / f)
    rnd = np.random.default_rng(int(f))
    buf = rnd.uniform(-1, 1, n)
    out = np.zeros(len(t))
    for i in range(len(t)):
        out[i] = buf[i % n]
        buf[i % n] = 0.5 * (buf[i % n] + buf[(i + 1) % n]) * 0.994
    return out


_notas = {}


def nota_c(f, dur, tipo):
    k = (round(f, 2), dur, tipo)
    if k not in _notas:
        _notas[k] = nota(f, dur, tipo)
    return _notas[k]


def musica(dur, estilo, calma=()):
    n = int(dur * SR) + SR
    out = np.zeros(n)

    def poner(s, t0, vol):
        i = int(t0 * SR)
        m = min(len(s), n - i)
        if m > 0:
            out[i:i + m] += vol * s[:m]
    if estilo == 'cajita':
        bpm, acordes = 78, [(261.63, 329.63, 392.0, 523.25), (220.0, 261.63, 329.63, 440.0), (174.61, 220.0, 261.63, 349.23), (196.0, 246.94, 293.66, 392.0)]
        paso = 60 / bpm / 2
        for k in range(int(dur / paso) + 1):
            ac = acordes[(k // 8) % 4]
            f = ac[[0, 1, 2, 3, 2, 1, 2, 3][k % 8]] * 2
            poner(nota_c(f, 1.6, 'campanita'), k * paso, 0.10)
            if k % 8 == 0:
                poner(nota_c(ac[0], 2.6, 'campanita'), k * paso, 0.08)
    else:
        bpm, acordes = 112, [(196.0, 246.94, 293.66), (261.63, 329.63, 392.0), (293.66, 369.99, 440.0), (196.0, 246.94, 293.66)]
        tiempo = 60 / bpm
        for k in range(int(dur / tiempo) + 1):
            ac = acordes[(k // 4) % 4]
            for j, f in enumerate(ac):
                poner(nota_c(f, 0.9, 'cuerda'), k * tiempo + j * 0.012, 0.11 if k % 2 == 0 else 0.07)
            if k % 2 == 1:
                tc = np.arange(int(0.15 * SR)) / SR
                palma = np.random.default_rng(k).standard_normal(len(tc)) * np.exp(-30 * tc)
                poner(np.convolve(palma, np.ones(5) / 5, mode='same'), k * tiempo, 0.05)
    out = out[:int(dur * SR)]
    for t0, t1, vol in calma:  # baja la música en tramos (la noche)
        i0, i1 = int(t0 * SR), int(t1 * SR)
        out[i0:i1] *= vol
    return out


def sfx(tipo):
    t = np.arange(int(SR * {'whoosh': 0.45, 'zoom': 0.7, 'motor': 1.2, 'pop': 0.15, 'campana': 1.8}[tipo])) / SR
    rnd = np.random.default_rng(9)
    if tipo in ('whoosh', 'zoom'):
        r = rnd.standard_normal(len(t))
        r = np.convolve(r, np.ones(14) / 14, mode='same') - np.convolve(r, np.ones(140) / 140, mode='same')
        return 0.45 * r * np.sin(np.pi * np.clip(t / t[-1], 0, 1)) ** 2
    if tipo == 'motor':
        f = 55 + 70 * np.clip(t / 0.5, 0, 1)
        saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
        return 0.22 * saw * np.exp(-1.2 * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 22 * t))
    if tipo == 'pop':
        f = 1300 - 5000 * t
        return 0.4 * np.sin(2 * np.pi * np.cumsum(np.maximum(f, 300)) / SR) * np.exp(-34 * t)
    return 0.3 * (np.sin(2 * np.pi * 1046.5 * t) * np.exp(-2.5 * t) + 0.6 * np.sin(2 * np.pi * 1568 * t) * np.exp(-3.5 * t))


# ---------------------------------------------------------------- armado
def leer_clip(ruta):
    p = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-i', str(ruta), '-vf',
                          f'scale={W}:{H}:flags=lanczos,fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    tam = W * H * 3
    while True:
        b = p.stdout.read(tam)
        if len(b) < tam:
            break
        yield Image.frombytes('RGB', (W, H), b).convert('RGBA')
    p.wait()


def clip_de(nombre, cfg):
    """El clip de Buzzy tal cual, o (si la versión trae `segmentos`) solo esos tramos pegados, a la misma resolución."""
    if not cfg.get('segmentos'):
        return CLIPS / cfg['clip']
    corte = TMP / f'{nombre}-clip.mp4'
    tramos = ''.join(f'[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];' for i, (a, b) in enumerate(cfg['segmentos']))
    unir = ''.join(f'[v{i}]' for i in range(len(cfg['segmentos']))) + f'concat=n={len(cfg["segmentos"])}:v=1:a=0[v]'
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(CLIPS / cfg['clip']), '-filter_complex', tramos + unir,
                    '-map', '[v]', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', str(corte)], check=True)
    return corte


def difuminar(fr, caja, escala, modo='blur', color=None):
    x0, y0, x1, y1 = (int(v * escala) for v in caja)
    zona = fr.crop((x0, y0, x1, y1))
    if modo == 'tapar':  # deja el letrero en blanco con su propio color
        a = np.asarray(zona.convert('RGB')).astype(np.float32)
        color = np.percentile(a.reshape(-1, 3), 75, axis=0)
        zona = Image.new('RGBA', zona.size, (*[int(c) for c in color], 255))
    elif modo == 'relleno':  # borra el escudo rellenándolo con la tela de alrededor (sigue la sombra; la mano no se toca)
        a = np.asarray(zona.convert('RGB')).astype(np.float32)
        r, g, bl = a[..., 0], a[..., 1], a[..., 2]
        piel_todo = (r > 120) & (r - bl > 35) & (r >= g)
        # Solo es mano la piel que entra desde el borde (la figura del medallón queda en el centro y se borra).
        piel = np.zeros_like(piel_todo)
        piel[0], piel[-1], piel[:, 0], piel[:, -1] = piel_todo[0], piel_todo[-1], piel_todo[:, 0], piel_todo[:, -1]
        for _ in range(400):
            crece = piel | np.roll(piel, 1, 0) | np.roll(piel, -1, 0) | np.roll(piel, 1, 1) | np.roll(piel, -1, 1)
            crece &= piel_todo
            if (crece == piel).all():
                break
            piel = crece
        borde = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
        bpiel = np.concatenate([piel_todo[0], piel_todo[-1], piel_todo[:, 0], piel_todo[:, -1]])
        tela = np.median(borde[~bpiel] if (~bpiel).sum() > 20 else borde, axis=0)
        escudo = (np.linalg.norm(a - tela, axis=2) > 26) & ~piel
        falta = escudo.copy()
        for radio in (6, 12, 24, 48):  # rellena por capas, del borde del escudo hacia el centro
            valido = (~falta).astype(np.float32)
            base = Image.fromarray((a * valido[..., None]).clip(0, 255).astype(np.uint8))
            num = np.asarray(base.filter(ImageFilter.GaussianBlur(radio))).astype(np.float32)
            den = np.asarray(Image.fromarray((valido * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radio))).astype(np.float32) / 255
            listo = falta & (den > 0.35)
            a[listo] = (num / np.maximum(den, 1e-3)[..., None])[listo]
            falta &= ~listo
        a[falta] = tela
        zona = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA').filter(ImageFilter.GaussianBlur(3))
    else:
        zona = zona.filter(ImageFilter.GaussianBlur(22))
    mascara = Image.new('L', zona.size, 0)
    if modo == 'tapar':
        ImageDraw.Draw(mascara).rounded_rectangle((2, 2, zona.width - 3, zona.height - 3), radius=zona.height // 3, fill=255)
        fr.paste(zona, (x0, y0), mascara.filter(ImageFilter.GaussianBlur(3)))
        return
    ImageDraw.Draw(mascara).ellipse((0, 0, zona.width - 1, zona.height - 1), fill=255)
    fr.paste(zona, (x0, y0), mascara.filter(ImageFilter.GaussianBlur(10)))


def armar(nombre, prueba=False):
    cfg = VIDEOS[nombre]
    TMP.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    # Voz y subtítulos
    lineas, subs, fin_prev = [], [], 0.0
    for i, (t_plan, texto, *rap) in enumerate(cfg['voz']):
        datos, pal = voz(texto, rap[0] if rap else cfg['rapidez'])
        t0 = max(t_plan, fin_prev + 0.12)  # si la anterior se alarga, esta se corre un poco (nunca se pisan)
        if t0 - t_plan > 0.6:
            print(f'  ⚠ línea {i + 1} se corre {t0 - t_plan:.2f} s de su plano')
        fin_prev = t0 + len(datos) / SR
        lineas.append((t0, datos))
        gs = grupos(pal)
        for j, g in enumerate(gs):
            a = t0 + g[0][0]
            b = t0 + (gs[j + 1][0][0] if j + 1 < len(gs) else g[-1][1] + 0.25)
            texto_g = ' '.join(p for _, _, p in g)
            subs.append((a, b, tira_cuaderno(texto_g) if cfg['estilo'] == 'cuaderno' else burbuja(texto_g)))
    arriba = [(a, b, nota_adhesiva(tx) if cfg['estilo'] == 'cuaderno' else pastilla_coral(tx)) for a, b, tx in cfg['arriba']]
    lg = logo()
    salida_v = TMP / f'{nombre}-video.mp4'
    enc = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                            str(salida_v)], stdin=subprocess.PIPE)
    k = 0
    hojas = []
    for fr in leer_clip(clip_de(nombre, cfg)):
        t = k / FPS
        for a, b, caja, *modo in cfg.get('borrar', []):
            if a <= t < b:
                difuminar(fr, caja, W / 720, *modo)
        if cfg.get('destello') and 0 <= t - cfg['destello'] < 0.3:
            blanco = Image.new('RGBA', (W, H), (255, 250, 235, int(200 * (1 - (t - cfg['destello']) / 0.3))))
            fr.alpha_composite(blanco)
        fr.alpha_composite(lg, (40, 300))
        for a, b, im in arriba:
            if a <= t < b:
                pegar(fr, im, 580 if cfg.get('nota_y') is None else W / 2, cfg.get('nota_y', 405), pop((t - a) / 0.25), giro=-3 if cfg['estilo'] == 'cuaderno' else 0)
        cy = next((y for a0, b0, y in cfg.get('subs_y', []) if a0 <= t < b0), 1330)
        if prueba is None and abs(t - cfg.get('portada', -9)) < 0.5 / FPS:  # portada: el cuadro con logo y nota, sin subtítulo
            limpio = fr.copy()
            limpio.convert('RGB').save(OUT / f'portada-{nombre}.jpg', quality=92)
        for a, b, im in subs:
            if a <= t < b:
                pegar(fr, im, W / 2, cy, pop((t - a) / 0.18), giro=-1.5 if cfg['estilo'] == 'cuaderno' else 0)
        enc.stdin.write(fr.convert('RGB').tobytes())
        if prueba and k % 15 == 0:
            hojas.append(fr.convert('RGB').resize((270, 480)))
        k += 1
    dur_clip = k / FPS
    for j in range(int(FIN_TARJETA * FPS)):
        t = j / FPS
        fr = tarjeta_final(cfg, t)
        enc.stdin.write(fr.convert('RGB').tobytes())
        if prueba and j % 15 == 0:
            hojas.append(fr.convert('RGB').resize((270, 480)))
    enc.stdin.close()
    enc.wait()
    total = dur_clip + FIN_TARJETA
    # Audio: voz + música con ducking + efectos
    n = int(total * SR)
    pv = np.zeros(n)
    for t0, datos in lineas:
        i = int(t0 * SR)
        m = min(len(datos), n - i)
        pv[i:i + m] += datos[:m]
    env = np.convolve(np.abs(pv), np.ones(4800) / 4800, mode='same')
    calma = cfg.get('calma', [(10.0, 14.0, 0.45)] if nombre == 'mateo' else [(12.0, 15.0, 0.4)])
    mus = musica(total, cfg['musica'], calma) * (1 - 0.5 * np.clip(env / 0.03, 0, 1))
    mus[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))
    fx = np.zeros(n)
    for t0, tipo in cfg['efectos'] + [(dur_clip, 'campana' if cfg['estilo'] == 'cuaderno' else 'pop')]:
        s = sfx(tipo)
        i = int(t0 * SR)
        m = min(len(s), n - i)
        fx[i:i + m] += s[:m]
    mezcla = 1.3 * pv + 0.5 * mus + 0.55 * fx
    mezcla = mezcla / max(1e-6, np.max(np.abs(mezcla))) * 0.92
    wav = TMP / f'{nombre}-audio.wav'
    with wave.open(str(wav), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mezcla * 32767).astype(np.int16).tobytes())
    salida = OUT / f'gomitas-{nombre}.mp4'
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(salida_v), '-i', str(wav), '-c:v', 'copy',
                    '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9', '-c:a', 'aac', '-b:a', '160k', '-ar', str(SR), '-ac', '2',
                    '-shortest', '-movflags', '+faststart', str(salida)], check=True)
    if hojas:
        cols = 8
        filas = math.ceil(len(hojas) / cols)
        hoja = Image.new('RGB', (cols * 270, filas * 480), (0, 0, 0))
        for i, h in enumerate(hojas):
            hoja.paste(h, ((i % cols) * 270, (i // cols) * 480))
        hoja.save(TMP / f'{nombre}-hoja.jpg', quality=82)
    print(f'Listo: {salida.name} ({total:.1f} s)')


if __name__ == '__main__':
    armar(sys.argv[1], prueba=True if 'prueba' in sys.argv else None)
