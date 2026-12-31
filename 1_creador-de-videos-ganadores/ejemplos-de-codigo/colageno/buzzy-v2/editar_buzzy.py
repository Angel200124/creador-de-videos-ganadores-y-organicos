# Arma los videos de Buzzy v2 (9 oct). Cada clip de Seedance (15 s, con voz y música) pasa por estos pasos:
#   - subtítulos estilo TikTok sincronizados con la voz real (Groq Whisper, palabra por palabra);
#   - gancho escrito arriba en los primeros 2 s;
#   - logo TU MARCA chico arriba a la izquierda y, en el cierre de WhatsApp, logo grande y precios en el tercio de arriba;
#   - pantalla final de editor.py con el frasco real (la etiqueta nítida), los precios y "Envío GRATIS · Pagas al recibir".
# Las reglas están en .claude/skills/buzzy-anuncios. Costo: US$ 0; Whisper de Groq es gratis.
# Uso: python anuncios/colageno/buzzy-v2/editar_buzzy.py [polvo|unas|cremas]   (sin argumento arma los que tengan clip)
import difflib, json, re, subprocess, sys, unicodedata, wave
from pathlib import Path
import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
import editor as ed  # noqa: E402  (subtítulos, logo, cierre, música y efectos)

ed.PACK = AQUI.parent / '_archivo-buzzy-v1' / 'referencias-frasco-packshot.png'
CLIPS, TMP, OUT = AQUI / 'clips', AQUI / 'tmp', AQUI.parent / 'PARA-SUBIR'
W, H, FPS, SR, FF = ed.W, ed.H, ed.FPS, ed.SR, ed.FF
ENV = ed.RAIZ / '.env'
CIERRE = 2.3  # segundos de la pantalla final

# Guion esperado (ayuda a Whisper con "[Marca]" y "WhatsApp" y da la puntuación de los subtítulos).
CTA = 'Pídelo por WhatsApp en [Marca]: envío gratis, pagas al recibir.'
VIDEOS = {
    'polvo': dict(
        guion='¿Compraste colágeno para cuidarte… y terminó olvidado en la alacena? Grumos, sabor raro, y a batir cada día. '
              'En cápsulas es distinto: tres al día y listo. ' + CTA,
        gancho='¿Colágeno en *polvo*? 😩', hasta=2.0,
        emojis={'alacena': '😩', 'dia': '🙄', 'listo': '✅', 'recibir': '🚚'},
        # En la toma de la alacena (3.38–4.75 s) la IA puso un tarro morado parecido a nuestra etiqueta: se acerca la
        # cámara a la mitad izquierda (ella y el tarro blanco) para que ese tarro no salga.
        reencuadres=[(3.38, 4.75, 1.8, 1.92, 0.33, 0.5)]),
    'unas': dict(
        guion='Uñas que se quiebran… cabello sin brillo… piel reseca. Dales apoyo desde adentro: colágeno, biotina, zinc, '
              'vitamina C y ácido hialurónico… todo en una cápsula. ' + CTA,
        gancho='Esto le pasa\na *muchas* 👇', hasta=2.6,
        emojis={'reseca': '😩', 'adentro': '💜', 'capsula': '✨', 'recibir': '🚚'},
        # La voz va ~1 s detrás de la imagen. Se re-cronometra el arranque (la lata en cámara lenta, el cepillo,
        # la base) para que cada dolor salga cuando se nombra; desde el destello todo va igual, 0.35 s más tarde.
        # v2 del gancho (9 oct, revisado con visual-hook): la uña original nunca se rompía. Los primeros 1.95 s salen
        # ahora de unas-gancho-v2.mp4 (Buzzy): la uña cruje en el anillo de una lata sin marca a los ~0.4 s y luego se
        # ve el borde roto en primer plano.
        retime=[(0.15, 2.45, 1.95, 'unas-gancho-v2.mp4'), (1.08, 2.25, 1.65), (2.25, 3.25, 0.70), (3.95, 4.75, 0.80),
                (4.75, 14.75, 10.0)],
        # La IA le puso nuestra etiqueta a la lata de la solución: se encuadran solo los dedos y el anillo.
        reencuadres=[(8.20, 9.80, 2.0, 2.15, 0.5, 0.27)],
        sfx=[(0.60, 'crack')],
        cta_desde=12.56,
        sub_arriba=[(4.9, 7.45)]),  # toma del frasco: el subtítulo va arriba para no tapar la etiqueta
    'cremas': dict(
        guion='Muchas invierten en cremas, sérum y maquillaje… pero la piel también se cuida desde adentro. '
              'Cápsulas de colágeno que apoyan tu piel, cabello, uñas y articulaciones. ' + CTA,
        gancho='¿Tanta *crema*…\ny nada? 🤔', hasta=1.92,
        emojis={'maquillaje': '💄', 'adentro': '💜', 'articulaciones': '✨', 'recibir': '🚚'},
        # La voz arrancó a los 1.9 s: el audio se adelanta 0.85 s, y el video se corta donde termina la voz.
        # Así también queda fuera el final, donde ella muestra a cámara un celular con letras inventadas.
        adelanto_audio=0.85,
        # En la repisa de cremas (1.05–1.92 s) la IA puso nuestro frasco: se encuadra la parte izquierda.
        reencuadres=[(1.05, 1.92, 1.45, 1.55, 0.36, 0.5)],
        # En el cierre la IA escribió "EVÍO GRATIS / PAGAS AL RECIB" arriba (desde 11.3 s): lo tapa el panel crema
        # que va detrás del logo y los precios.
        cta_desde=10.85, cta_panel=True,  # entra antes para estar sólido cuando aparece ese texto (11.3 s)
        sub_arriba=[(3.5, 6.75)]),  # el frasco aparece y ella lo mira: el subtítulo va arriba para no tapar la etiqueta
}
# Palabras que van en amarillo (sin tildes, en minúscula).
CLAVE = {'colageno', 'polvo', 'capsulas', 'capsula', 'grumos', 'alacena', 'whatsapp', 'marca', 'gratis', 'recibir',
         'unas', 'cabello', 'piel', 'adentro', 'tres', 'listo', 'distinto', 'cremas', 'articulaciones', 'quiebran', 'brillo'}


def norm(p):
    p = unicodedata.normalize('NFD', p.lower())
    return ''.join(c for c in p if c.isalnum() and unicodedata.category(c) != 'Mn')


# ---------------------------------------------------------------- audio y Whisper
def extraer_audio(clip, wav):
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(clip), '-vn', '-ar', str(SR), '-ac', '1',
                    str(wav)], check=True)
    with wave.open(str(wav)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def transcribir(wav, guion):
    cache = wav.with_suffix('.json')
    if cache.exists():
        return json.loads(cache.read_text(encoding='utf-8'))
    import urllib.request, uuid
    clave = next(l.split('=', 1)[1].strip() for l in ENV.read_text(encoding='utf-8').splitlines() if l.startswith('GROQ_API_KEY='))
    campos = [('model', 'whisper-large-v3'), ('language', 'es'), ('response_format', 'verbose_json'),
              ('timestamp_granularities[]', 'word'), ('timestamp_granularities[]', 'segment'), ('prompt', guion)]
    borde = uuid.uuid4().hex
    cuerpo = b''.join(f'--{borde}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in campos)
    cuerpo += (f'--{borde}\r\nContent-Disposition: form-data; name="file"; filename="{wav.name}"\r\n'
               f'Content-Type: audio/wav\r\n\r\n').encode() + wav.read_bytes() + f'\r\n--{borde}--\r\n'.encode()
    req = urllib.request.Request('https://api.groq.com/openai/v1/audio/transcriptions', data=cuerpo, method='POST',
                                 headers={'Authorization': f'Bearer {clave}', 'User-Agent': 'editor-videos/1.0',
                                          'Content-Type': f'multipart/form-data; boundary={borde}'})
    with urllib.request.urlopen(req, timeout=120) as r:
        datos = json.loads(r.read().decode('utf-8'))
    cache.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding='utf-8')
    return datos


def palabras_con_tiempo(datos, guion):
    """Pone la puntuación y la ortografía del guion sobre los tiempos de Whisper. Si la voz se apartó mucho del guion,
    usa lo que dijo Whisper tal cual (corrigiendo [Marca] y WhatsApp)."""
    oidas = [(w['word'].strip(), float(w['start']), float(w['end'])) for w in datos.get('words', []) if w['word'].strip()]
    tokens = guion.split()
    a, b = [norm(t) for t in tokens], [norm(w) for w, _, _ in oidas]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    print(f'  parecido guion/voz: {sm.ratio():.2f}')
    if sm.ratio() < 0.75:
        arreglo = {'marca': '[Marca]', 'whatsapp': 'WhatsApp', 'guatsap': 'WhatsApp'}
        return [(arreglo.get(norm(w), w), s, e) for w, s, e in oidas]
    tiempos = [None] * len(tokens)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                tiempos[i1 + k] = oidas[j1 + k][1:]
        elif tag == 'replace' and j2 > j1:  # reparte el tramo oído entre las palabras del guion
            s, e = oidas[j1][1], oidas[j2 - 1][2]
            for k in range(i2 - i1):
                tiempos[i1 + k] = (s + (e - s) * k / (i2 - i1), s + (e - s) * (k + 1) / (i2 - i1))
    # Palabras del guion que Whisper no oyó: se interpolan entre vecinas.
    for i, t in enumerate(tiempos):
        if t is None:
            prev = next((tiempos[j][1] for j in range(i - 1, -1, -1) if tiempos[j]), 0.0)
            nxt = next((tiempos[j][0] for j in range(i + 1, len(tiempos)) if tiempos[j]), prev + 0.3)
            tiempos[i] = (prev, max(prev + 0.05, nxt))
    return [(tok, s, e) for tok, (s, e) in zip(tokens, tiempos)]


CORTAS = {'para', 'en', 'y', 'de', 'que', 'se', 'la', 'el', 'al', 'por', 'tu', 'sin', 'desde', 'con', 'a', 'es', 'una'}


def subtitulos(pals, emojis):
    """Agrupa de 1 a 4 palabras; corta en puntuación o en pausas y nunca deja colgada una palabra corta ("para",
    "en", "y"…) al final del grupo. Devuelve [(texto, t0, t1)]."""
    grupos, actual = [], []
    for i, (tok, s, e) in enumerate(pals):
        actual.append((tok, s, e))
        fin_frase = re.search(r'[,.:;?!…]$', tok)
        pausa = i + 1 < len(pals) and pals[i + 1][1] - e > 0.28
        lleno = len(actual) >= 4 or (len(actual) == 3 and norm(tok) not in CORTAS)
        if lleno or fin_frase or pausa or i + 1 == len(pals):
            grupos.append(actual)
            actual = []
    out, usados = [], set()
    for gi, g in enumerate(grupos):
        partes = []
        for tok, _, _ in g:
            limpio = tok.strip('¿?¡!,.:;…')
            partes.append(tok.replace(limpio, f'*{limpio}*') if norm(limpio) in CLAVE and limpio else tok)
        partes = [p.replace('…', '') for p in partes]
        partes[-1] = partes[-1].rstrip(',:;.')
        largo = sum(len(p.replace('*', '')) for p in partes) + len(partes) - 1
        if largo > 19 and len(partes) >= 3:  # en dos líneas para que no se achique la letra
            k = min(range(1, len(partes)), key=lambda j: abs(sum(len(p) for p in partes[:j]) - largo / 2))
            texto = ' '.join(partes[:k]) + '\n' + ' '.join(partes[k:])
        else:
            texto = ' '.join(partes)
        clave = norm(g[-1][0])
        if clave in emojis and clave not in usados:
            texto += ' ' + emojis[clave]
            usados.add(clave)
        t0 = g[0][1]
        t1 = grupos[gi + 1][0][1] if gi + 1 < len(grupos) else g[-1][2] + 0.4
        out.append((texto, t0, min(t1, g[-1][2] + 0.6)))
    return out


def crack():
    """Chasquido seco y corto (uña que se quiebra): ruido agudo con caída muy rápida y un segundo micro-chasquido."""
    t = np.arange(int(0.12 * SR)) / SR
    rnd = np.random.default_rng(11)
    r = rnd.standard_normal(len(t))
    agudo = r - np.convolve(r, np.ones(6) / 6, mode='same')
    s = agudo * np.exp(-95 * t)
    s[int(0.018 * SR):] += 0.5 * agudo[:len(s) - int(0.018 * SR)] * np.exp(-140 * t[:len(s) - int(0.018 * SR)])
    return 0.9 * s / np.max(np.abs(s))


# ---------------------------------------------------------------- piezas gráficas del cierre de WhatsApp
def capa_cta(panel=False):
    clave = ('cta', panel)
    if clave not in ed._cache:
        c = Image.new('RGBA', (W, H))
        if panel:  # tarjeta crema con sombra suave detrás del logo y los precios
            from PIL import ImageDraw, ImageFilter
            sombra = Image.new('RGBA', (W, H))
            ImageDraw.Draw(sombra).rounded_rectangle((100, 205, W - 100, 545), 44, fill=(0, 0, 0, 70))
            c.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(14)))
            ImageDraw.Draw(c).rounded_rectangle((100, 195, W - 100, 535), 44, fill=ed.CREMA + (255,))
        lg = ed.logo(430)
        c.alpha_composite(lg, ((W - lg.width) // 2, 225))
        p1 = ed.pastilla('1 x $20', 46, ed.CREMA, ed.PLUM)
        p2 = ed.pastilla('2 x $30', 76, ed.MAGENTA, (255, 255, 255), pad=(44, 14))
        p3 = ed.pastilla('3 x $40', 46, ed.CREMA, ed.PLUM)
        y = 385
        c.alpha_composite(p2, ((W - p2.width) // 2, y))
        c.alpha_composite(p1, ((W - p2.width) // 2 - p1.width + 10, y + (p2.height - p1.height) // 2))
        c.alpha_composite(p3, ((W + p2.width) // 2 - 10, y + (p2.height - p3.height) // 2))
        ed._cache[clave] = c
    return ed._cache[clave]


def leer_cuadros(clip):
    """Lee el clip cuadro a cuadro a 1080x1920 sin cargarlo entero en memoria."""
    p = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-i', str(clip), '-vf',
                          f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    tam = W * H * 3
    try:
        while True:
            raw = p.stdout.read(tam)
            if len(raw) < tam:
                break
            yield Image.frombytes('RGB', (W, H), raw)
    finally:  # si se deja de leer antes del final (video recortado), se cierra ffmpeg sin ruido
        p.kill()
        p.wait()


# ---------------------------------------------------------------- armado
ESTADO = {}


def preparar(nombre):
    """Audio, Whisper, subtítulos ya dibujados y el segundo en que arranca el cierre de WhatsApp."""
    if nombre in ESTADO:
        return ESTADO[nombre]
    cfg = VIDEOS[nombre]
    TMP.mkdir(parents=True, exist_ok=True)
    voz_clip = extraer_audio(CLIPS / f'{nombre}.mp4', TMP / f'{nombre}.wav')
    datos = transcribir(TMP / f'{nombre}.wav', cfg['guion'])
    print(f'  Whisper oyó: {datos.get("text", "").strip()}')
    pals = palabras_con_tiempo(datos, cfg['guion'])
    adelanto = cfg.get('adelanto_audio', 0.0)
    if adelanto:
        voz_clip = voz_clip[int(adelanto * SR):]
        pals = [(tok, s - adelanto, e - adelanto) for tok, s, e in pals]
    arriba = cfg.get('sub_arriba', [])
    subs = []
    for t, a, b in subtitulos(pals, cfg['emojis']):
        if any(x0 <= a < x1 for x0, x1 in arriba):  # arriba, un poco más chico (se marca con lado -1)
            subs.append((t, a, b, ed.render_caption(t, 78), -1))
        else:
            subs.append((t, a, b, ed.render_caption(t, 88), 1))
    (TMP / f'{nombre}-subs.txt').write_text('\n'.join(f'{a:5.2f}-{b:5.2f}  {t}' for t, a, b, _, _ in subs), encoding='utf-8')
    dur_clip = len(voz_clip) / SR
    t_cta = next((s for tok, s, _ in pals if norm(tok) == 'pidelo'), dur_clip - 4.0)  # arranca en "Pídelo"
    t_cta = cfg.get('cta_desde', t_cta)
    ESTADO[nombre] = dict(voz=voz_clip, dur=dur_clip, subs=subs, t_cta=t_cta, gancho=ed.render_caption(cfg['gancho'], 96),
                          video=video_retimed(nombre))
    return ESTADO[nombre]


def video_retimed(nombre):
    """Si el video tiene 'retime' [(desde, hasta, dura_salida[, otro_clip.mp4])], arma una copia con esos tramos a otra
    velocidad. Un 4.º valor toma ese tramo de otro clip de clips/ (p. ej. un gancho nuevo hecho en Buzzy)."""
    cfg, clip = VIDEOS[nombre], CLIPS / f'{nombre}.mp4'
    if not cfg.get('retime'):
        return clip
    salida = TMP / f'{nombre}-retime.mp4'
    fuentes = [clip] + sorted({CLIPS / t[3] for t in cfg['retime'] if len(t) > 3})
    partes = []
    for i, t in enumerate(cfg['retime']):
        a, b, d = t[:3]
        k = fuentes.index(CLIPS / t[3]) if len(t) > 3 else 0
        partes.append(f'[{k}:v]trim=start={a}:end={b},setpts=(PTS-STARTPTS)*{d / (b - a):.4f},'
                      f'scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,fps=24[v{i}]')
    n = len(cfg['retime'])
    filtro = ';'.join(partes) + ';' + ''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0,framerate=fps={FPS}[v]'
    entradas = [x for f in fuentes for x in ('-i', str(f))]
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', *entradas, '-filter_complex', filtro, '-map', '[v]',
                    '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', str(salida)], check=True)
    return salida


def cuadro_editado(nombre, fr, t, demo=False):
    """Pone sobre un cuadro del clip: reencuadre, logo o cierre de WhatsApp, gancho y subtítulo. demo=True muestra
    el gancho y el subtítulo más cercano aunque no toque, para revisar posiciones."""
    cfg, st = VIDEOS[nombre], preparar(nombre)
    for t0, t1, z0, z1, fx, fy in cfg.get('reencuadres', []):
        if t0 <= t < t1:
            fr = ed.encuadre(fr, z0 + (z1 - z0) * (t - t0) / (t1 - t0), fx, fy)
    fr = fr.convert('RGBA')
    if t < st['t_cta']:
        fr.alpha_composite(ed.logo(250), (36, 270))
    else:
        u = (t - st['t_cta']) / 0.35
        capa = capa_cta(cfg.get('cta_panel', False))
        if u < 1:  # entra con un fundido rápido
            capa = capa.copy()
            capa.putalpha(capa.split()[3].point(lambda a: int(a * min(1, u * 1.4))))
        fr.alpha_composite(capa)
    if t < cfg['hasta']:
        u = t / 0.18
        ed.pegar_escalado(fr, st['gancho'], W / 2, GANCHO_Y, ed.pop(u) if u < 1 else 1.0)
    activos = [s for s in st['subs'] if s[1] <= t < s[2]]
    if demo and not activos:
        activos = [min(st['subs'], key=lambda s: abs(s[1] - t))]
    for texto, t0, t1, img, lado in activos:
        u = (t - t0) / 0.14
        ed.pegar_escalado(fr, img, W / 2, SUB_Y if lado > 0 else SUB_ARRIBA_Y, ed.pop(u) if 0 <= u < 1 else 1.0)
    return fr


GANCHO_Y, SUB_Y, SUB_ARRIBA_Y = 470, 1300, 455


def armar(nombre):
    st = preparar(nombre)
    voz_clip, dur_clip = st['voz'], st['dur']
    print(f'{nombre}: clip {dur_clip:.1f} s + cierre {CIERRE} s · WhatsApp desde {st["t_cta"]:.1f} s')
    clip = st['video']
    enc = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                            '-crf', '18', '-pix_fmt', 'yuv420p', str(TMP / f'{nombre}-video.mp4')], stdin=subprocess.PIPE)
    k = 0
    for fr in leer_cuadros(clip):
        if k / FPS >= dur_clip:  # el video no pasa de donde termina el audio
            break
        enc.stdin.write(cuadro_editado(nombre, fr, k / FPS).convert('RGB').tobytes())
        k += 1
    n_cierre = round(CIERRE * FPS)
    for i in range(n_cierre):
        fr = ed.aplicar_transicion(ed.cierre(i / FPS), 'flash', i)
        enc.stdin.write(fr.convert('RGB').tobytes())
    enc.stdin.close()
    enc.wait()

    # Audio: el de Buzzy (voz + música) y, en el cierre, la base musical propia con golpe, "ding" y pops.
    dur_video = k / FPS
    n = int((dur_video + CIERRE) * SR)
    mezcla = np.zeros(n)
    m = min(len(voz_clip), int(dur_video * SR))
    pista = voz_clip[:m].copy()
    pista[-int(0.12 * SR):] *= np.linspace(1, 0.35, int(0.12 * SR))
    mezcla[:m] += pista / max(1e-6, np.max(np.abs(pista))) * 0.9
    i0 = int(dur_video * SR)
    cola = ed.musica(CIERRE + 0.2)[:n - i0]
    cola *= np.minimum(1, np.arange(len(cola)) / (0.05 * SR))
    cola[-int(0.6 * SR):] *= np.linspace(1, 0, int(0.6 * SR))
    mezcla[i0:i0 + len(cola)] += 0.45 * cola
    for t0, tipo in VIDEOS[nombre].get('sfx', []):  # efectos puntuales sobre el clip (p. ej. el crack de la uña)
        s = crack() if tipo == 'crack' else ed.sfx(tipo)
        i = int(t0 * SR)
        mm = min(len(s), n - i)
        mezcla[i:i + mm] += 0.7 * s[:mm]
    for t0, tipo in [(dur_video - 0.05, 'impact'), (dur_video + 0.15, 'ding'), (dur_video + 0.5, 'pop'),
                     (dur_video + 0.7, 'pop'), (dur_video + 0.95, 'pop')]:
        s = ed.sfx(tipo)
        i = int(t0 * SR)
        mm = min(len(s), n - i)
        mezcla[i:i + mm] += 0.55 * s[:mm]
    mezcla = mezcla / max(1e-6, np.max(np.abs(mezcla))) * 0.92
    wav = TMP / f'{nombre}-audio.wav'
    with wave.open(str(wav), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mezcla * 32767).astype(np.int16).tobytes())
    salida = OUT / f'buzzy-{nombre}.mp4'
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(TMP / f'{nombre}-video.mp4'), '-i', str(wav),
                    '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-c:a', 'aac', '-b:a', '160k', '-ar', str(SR),
                    '-ac', '2', '-shortest', '-movflags', '+faststart', str(salida)], check=True)
    print(f'Listo: {salida}')


if __name__ == '__main__':
    for nombre in (sys.argv[1:] or [n for n in VIDEOS if (CLIPS / f'{n}.mp4').exists()]):
        armar(nombre)
