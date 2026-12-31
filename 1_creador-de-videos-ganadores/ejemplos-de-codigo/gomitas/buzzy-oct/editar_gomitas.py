# Arma los 2 videos de Buzzy de las gomitas (9 oct) con el editor del colágeno (buzzy-v2/editar_buzzy.py):
#   - subtítulos sincronizados con la voz (Whisper), gancho arriba, logo TU MARCA chico;
#   - cierre de WhatsApp con el logo y los precios ABAJO, en una tarjeta crema (en estos clips la cara de la mamá
#     queda en el tercio de arriba), con 3 x $40 resaltado (usuario: "mostremos más la promo de 3 por 40");
#   - pantalla final con la foto de stock (frasco real + muchos detrás) y los 3 precios;
# Uso: python editar_gomitas.py [pedido|tareas]   (sin argumento arma lo que tenga clip)
import json, math, subprocess, sys, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'colageno' / 'buzzy-v2'))
import editar_buzzy as eb  # noqa: E402

ed = eb.ed
W, H, FPS, SR, FF = ed.W, ed.H, ed.FPS, ed.SR, ed.FF
eb.CLIPS, eb.TMP, eb.OUT = AQUI / 'clips', AQUI / 'tmp', AQUI / 'PARA-SUBIR'
CTA = 'Pídelas por WhatsApp en [Marca]: envío gratis, pagas al recibir.'
eb.VIDEOS = {
    'pedido': dict(
        guion='Mamita, así llegan las gomitas de magnesio Kids. Sabor frambuesa: ¡se las pide solito! '
              'El magnesio contribuye al funcionamiento normal del sistema nervioso. ' + CTA,
        gancho='Llegó el *pedido* 📦', hasta=1.6,  # a los 1.6 s el frasco sube y el texto taparía la etiqueta
        emojis={'solito': '😋', 'nervioso': '✨', 'recibir': '🚚'},
        cta_desde=11.0,
        # 1.6–4.3 s: el frasco sube y ella lo muestra a cámara (la etiqueta llena el centro): subtítulo bien abajo.
        sub_y=[(1.6, 4.3, 1660)]),
    'tareas': dict(
        guion='¿Se distrae con todo cuando hace las tareas? Se sienta, se levanta… y la tarea sigue ahí. '
              'El magnesio contribuye a la función psicológica normal. ' + CTA,
        gancho='Hora de *tareas*… 😩', hasta=1.9,
        emojis={'tareas': '📚', 'ahi': '😓', 'normal': '✨', 'recibir': '🚚'},
        cta_desde=10.46, sub_cta_y=1440, sub_y=[(7.4, 10.4, 1700), (10.4, 11.08, 900)],  # en el cierre el frasco está en el escritorio y en su mano: subtítulo más abajo
        # La voz de Seedance dijo "distrate" y "magnismio" (Whisper sin pista, 2 modelos): se le pone voz nueva de Edge
        # (es-EC, gratis) con música y efectos propios; la imagen de Buzzy se queda igual. Original: clips/tareas-buzzy.mp4.
        revoz=[(0.15, '¿Se distrae con todo cuando hace las tareas?'), (3.45, 'Se sienta, se levanta… y la tarea sigue ahí.'),
               (7.45, 'El magnesio contribuye a la función psicológica normal.'),  # el frasco aparece a los 7.42 s
               (10.5, 'Pídelas por WhatsApp en | [Marca]: envío gratis, pagas al recibir.')],  # | = micro pausa: "en [Marca]" sonaba "en Ovexa"
        golpes=[0.05, 0.19, 0.33, 0.47, 0.61, 0.75, 0.89, 1.03, 1.17],  # el lápiz que golpea la mesa
        cortes=[1.29, 1.92, 3.33, 4.42, 5.42, 6.08, 7.42, 10.46, 11.08, 12.67, 13.38], destello=7.42,
        # La camiseta del niño trae un escudo con un panda parecido al de la etiqueta: se acerca la cámara para dejarlo fuera.
        reencuadres=[(1.92, 2.54, 1.40, 1.45, 0.35, 0.40), (2.54, 3.33, 1.35, 1.40, 0.50, 0.30),
                     (4.42, 4.96, 1.60, 1.65, 0.35, 0.45)],
        # En la toma de la puerta (3.33–4.42 s) el niño se acerca y el escudo cruza el cuadro: se difumina siguiéndolo.
        difuminar=[[(3.45, 0.62, 0.615), (3.55, 0.64, 0.615), (3.75, 0.74, 0.615), (3.95, 0.80, 0.65), (4.15, 0.85, 0.565),
                    (4.42, 0.94, 0.54)]]),
}
eb.CLAVE = {'gomitas', 'magnesio', 'kids', 'frambuesa', 'solito', 'whatsapp', 'marca', 'gratis', 'recibir', 'nervioso',
            'distrae', 'tareas', 'tarea', 'psicologica', 'llegan'}
eb.CORTAS |= {'las', 'los'}
SUB_CTA_Y = 1030      # subtítulos durante el cierre de WhatsApp (entre la cara y la tarjeta de precios)
STOCK = AQUI / 'foto-stock.png'


def precios_fila(y, grande=76, chico=46):
    """1 x $20 · 3 x $40 (grande, magenta) · 2 x $30 en una fila centrada; devuelve una capa RGBA."""
    c = Image.new('RGBA', (W, H))
    p3 = ed.pastilla('3 x $40', grande, ed.MAGENTA, (255, 255, 255), pad=(44, 14))
    p1 = ed.pastilla('1 x $20', chico, ed.CREMA, ed.PLUM)
    p2 = ed.pastilla('2 x $30', chico, ed.CREMA, ed.PLUM)
    c.alpha_composite(p3, ((W - p3.width) // 2, y))
    c.alpha_composite(p1, ((W - p3.width) // 2 - p1.width + 10, y + (p3.height - p1.height) // 2))
    c.alpha_composite(p2, ((W + p3.width) // 2 - 10, y + (p3.height - p2.height) // 2))
    return c


def capa_cta(panel=False):
    """Tarjeta crema abajo (sobre la mesa) con el logo grande y los precios."""
    if ('cta_gomitas',) not in ed._cache:
        c = Image.new('RGBA', (W, H))
        caja = (80, 1560, W - 80, 1872)
        sombra = Image.new('RGBA', (W, H))
        ImageDraw.Draw(sombra).rounded_rectangle((caja[0], caja[1] + 10, caja[2], caja[3] + 10), 44, fill=(0, 0, 0, 80))
        c.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(14)))
        ImageDraw.Draw(c).rounded_rectangle(caja, 44, fill=ed.CREMA + (245,))
        lg = ed.logo(380)
        c.alpha_composite(lg, ((W - lg.width) // 2, 1582))
        c.alpha_composite(precios_fila(1730))
        ed._cache[('cta_gomitas',)] = c
    return ed._cache[('cta_gomitas',)]


def difuminar(fr, claves, t, r=62):
    """Difumina un círculo que sigue los puntos (t, x, y) interpolados (x, y de 0 a 1), p. ej. un escudo en la ropa."""
    ts = [c[0] for c in claves]
    x = np.interp(t, ts, [c[1] for c in claves]) * W
    y = np.interp(t, ts, [c[2] for c in claves]) * H
    caja = tuple(int(v) for v in (x - 2 * r, y - 2 * r, x + 2 * r, y + 2 * r))
    trozo = fr.crop(caja).filter(ImageFilter.GaussianBlur(16))
    mascara = Image.new('L', trozo.size, 0)
    ImageDraw.Draw(mascara).ellipse((r, r, 3 * r, 3 * r), fill=255)
    fr = fr.copy()
    fr.paste(trozo, caja[:2], mascara.filter(ImageFilter.GaussianBlur(10)))
    return fr


def cuadro_editado(nombre, fr, t, demo=False):
    """Igual que en el colágeno, pero los subtítulos del cierre van al medio (la tarjeta de precios está abajo)."""
    cfg, st = eb.VIDEOS[nombre], eb.preparar(nombre)
    for claves in cfg.get('difuminar', []):
        if claves[0][0] <= t <= claves[-1][0]:
            fr = difuminar(fr, claves, t)
    for t0, t1, z0, z1, fx, fy in cfg.get('reencuadres', []):
        if t0 <= t < t1:
            fr = ed.encuadre(fr, z0 + (z1 - z0) * (t - t0) / (t1 - t0), fx, fy)
    fr = fr.convert('RGBA')
    if t < st['t_cta']:
        fr.alpha_composite(ed.logo(250), (36, 270))
    else:
        u = (t - st['t_cta']) / 0.35
        capa = capa_cta()
        if u < 1:
            capa = capa.copy()
            capa.putalpha(capa.split()[3].point(lambda a: int(a * min(1, u * 1.4))))
        fr.alpha_composite(capa)
    if t < cfg['hasta']:
        u = t / 0.18
        ed.pegar_escalado(fr, st['gancho'], W / 2, eb.GANCHO_Y, ed.pop(u) if u < 1 else 1.0)
    activos = [s for s in st['subs'] if s[1] <= t < s[2]]
    if demo and not activos:
        activos = [min(st['subs'], key=lambda s: abs(s[1] - t))]
    for texto, t0, t1, img, lado in activos:
        u = (t - t0) / 0.14
        y = cfg.get('sub_cta_y', SUB_CTA_Y) if t0 >= st['t_cta'] - 0.05 else (eb.SUB_Y if lado > 0 else eb.SUB_ARRIBA_Y)
        y = next((yy for a, b, yy in cfg.get('sub_y', []) if a <= t0 < b), y)
        ed.pegar_escalado(fr, img, W / 2, y, ed.pop(u) if 0 <= u < 1 else 1.0)
    return fr


def cierre(t):
    """Pantalla final: la foto de stock (frasco real con muchos detrás), el logo y los precios con 3 x $40 primero."""
    if 'cierre_gomitas' not in ed._cache:
        foto = Image.open(STOCK).convert('RGB')
        ancho = round(foto.width * H / foto.height)
        foto = foto.resize((ancho, H), Image.LANCZOS)
        cx = round(0.50 * ancho)
        f = foto.crop((cx - W // 2, 0, cx + W // 2, H)).convert('RGBA')
        velo = Image.new('L', (W, H), 0)
        for y in range(820):
            velo.paste(int(170 * (1 - y / 820) ** 1.3), (0, y, W, y + 1))
        capa = Image.new('RGBA', (W, H), ed.CREMA + (0,))
        capa.putalpha(velo)
        f.alpha_composite(capa)
        lg = ed.logo(400)
        f.alpha_composite(lg, ((W - lg.width) // 2, 110))
        ed._cache['cierre_gomitas'] = f
        ed._cache['g_p3'] = ed.pastilla('3 x $40', 120, ed.MAGENTA, (255, 255, 255), pad=(60, 16))
        ed._cache['g_ahorro'] = ed.pastilla('Ahorras $20', 46, ed.PLUM, (255, 255, 255), pad=(30, 10))
        ed._cache['g_p1'] = ed.pastilla('1 x $20', 54, ed.CREMA, ed.PLUM)
        ed._cache['g_p2'] = ed.pastilla('2 x $30', 54, ed.CREMA, ed.PLUM)
        ed._cache['g_envio'] = ed.render_caption('🚚 Envío *GRATIS* · Pagas al recibir', 58)
    c = ed._cache['cierre_gomitas'].copy()
    ed.pegar_escalado(c, ed._cache['g_p3'], W // 2, 370, ed.pop((t - 0.1) / 0.3) if t < 0.4 else 1.0)
    ed.pegar_escalado(c, ed._cache['g_ahorro'], W // 2, 500, ed.pop((t - 0.35) / 0.25) if t < 0.6 else 1.0)
    ed.pegar_escalado(c, ed._cache['g_p1'], 330, 620, ed.pop((t - 0.55) / 0.25) if t < 0.8 else 1.0)
    ed.pegar_escalado(c, ed._cache['g_p2'], 750, 620, ed.pop((t - 0.7) / 0.25) if t < 0.95 else 1.0)
    if t > 0.95:
        u = min(1, (t - 0.95) / 0.3)
        env = ed._cache['g_envio']
        c.alpha_composite(env, ((W - env.width) // 2, int(1700 + 60 * (1 - ed.ease_out(u)))))
    return c


eb.capa_cta, eb.cuadro_editado, ed.cierre = capa_cta, cuadro_editado, cierre


def golpe_lapiz():
    """Toque seco de lápiz sobre madera: clic agudo muy corto con un poco de cuerpo."""
    t = np.arange(int(0.05 * SR)) / SR
    r = np.random.default_rng(3).standard_normal(len(t))
    agudo = r - np.convolve(r, np.ones(5) / 5, mode='same')
    return 0.7 * agudo * np.exp(-160 * t) + 0.3 * np.sin(2 * np.pi * 900 * t) * np.exp(-90 * t)


def revoz(nombre):
    """Pone voz nueva (Edge es-EC) + música + efectos sobre la imagen del clip de Buzzy y la deja como clips/<nombre>.mp4."""
    cfg = eb.VIDEOS[nombre]
    original, salida = eb.CLIPS / f'{nombre}-buzzy.mp4', eb.CLIPS / f'{nombre}.mp4'
    if not original.exists():
        salida.rename(original)
    r = subprocess.run([FF, '-hide_banner', '-i', str(original)], capture_output=True, text=True)
    hms = next(l for l in r.stderr.splitlines() if 'Duration' in l).split('Duration:')[1].split(',')[0].strip()
    dur = sum(float(x) * m for x, m in zip(hms.split(':'), (3600, 60, 1)))
    n = int(dur * SR)
    voz = np.zeros(n)
    ed.TMP.mkdir(parents=True, exist_ok=True)
    fin_ant, palabras = 0.0, []
    for t0, texto in cfg['revoz']:
        t0 = max(t0, fin_ant + 0.12)
        hueco = np.zeros(int(0.07 * SR))
        piezas, desde = [], t0
        for x in texto.split('|'):
            audio, pals = ed.voz(x.strip())
            palabras += [{'word': w, 'start': desde + a0, 'end': desde + a1} for a0, a1, w in pals]
            piezas += [audio, hueco]
            desde += (len(audio) + len(hueco)) / SR
        a = np.concatenate(piezas[:-1])
        i = int(t0 * SR)
        m = min(len(a), n - i)
        voz[i:i + m] += a[:m] / max(1e-6, np.max(np.abs(a)))
        fin_ant = t0 + len(a) / SR
        print(f'  voz {t0:5.2f}-{fin_ant:5.2f}  {texto}')
    if fin_ant > dur - 0.2:
        print(f'  OJO: la voz termina en {fin_ant:.2f} s y el clip dura {dur:.2f} s')
    musica = ed.musica(dur)[:n]
    musica /= max(1e-6, np.max(np.abs(musica)))
    hay_voz = np.convolve(np.abs(voz) > 0.02, np.ones(int(0.25 * SR)) / int(0.25 * SR), mode='same') > 0.05
    musica *= np.where(hay_voz, 0.16, 0.30)  # baja la música mientras habla
    efectos = np.zeros(n)
    def poner(s, t0, vol):
        i = int(t0 * SR)
        if 0 <= i < n:
            m = min(len(s), n - i)
            efectos[i:i + m] += vol * s[:m]
    for t0 in cfg.get('golpes', []):
        poner(golpe_lapiz(), t0, 0.55)
    for t0 in cfg.get('cortes', []):
        poner(ed.sfx('whoosh'), t0 - 0.2, 0.35)
    if cfg.get('destello'):
        poner(ed.sfx('ding'), cfg['destello'] + 0.05, 0.5)
    mezcla = 0.92 * voz + musica + efectos
    mezcla = mezcla / max(1e-6, np.max(np.abs(mezcla))) * 0.92
    wav = eb.TMP / f'{nombre}-revoz.wav'
    eb.TMP.mkdir(parents=True, exist_ok=True)
    with wave.open(str(wav), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mezcla * 32767).astype(np.int16).tobytes())
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(original), '-i', str(wav), '-map', '0:v',
                    '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', str(salida)], check=True)
    # Los tiempos por palabra salen de Edge (exactos): se guardan donde el editor busca la transcripción de Whisper.
    (eb.TMP / f'{nombre}.wav').unlink(missing_ok=True)
    (eb.TMP / f'{nombre}.json').write_text(json.dumps({'text': ' '.join(w['word'] for w in palabras), 'words': palabras},
                                                      ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'  voz nueva: {salida}')


if __name__ == '__main__':
    eb.OUT.mkdir(exist_ok=True)
    for nombre in (sys.argv[1:] or [n for n in eb.VIDEOS if (eb.CLIPS / f'{n}.mp4').exists()]):
        if eb.VIDEOS[nombre].get('revoz') and not (eb.CLIPS / f'{nombre}-buzzy.mp4').exists():
            revoz(nombre)
        eb.armar(nombre)
