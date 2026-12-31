# Arma "Menopausia: lo que casi nadie explica" (10 oct) en dos versiones, novela y 3D, con el MISMO guion y la misma voz de
# hombre explicativa (Edge es-EC-LuisNeural). Los clips de Buzzy (clips/novela.mp4, que es novela-buzzy.mp4 con las escenas
# de noche aclaradas, y clips/3d-buzzy.mp4; 20 s, sin voz) solo
# ponen la imagen; aquí van la voz, los subtítulos, los números de los dolores, el frasco real (toma "hero"), los
# ingredientes, los precios y el cierre. Usa las piezas de ../editor.py (tomas por línea de voz).
# Guion aprobado por el usuario: guion-menopausia.md §5b. Costo: US$ 0.
# Uso: python anuncios/colageno/buzzy-v4/editar_v4.py [novela|3d] [prueba]
import math, subprocess, sys, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
import editor as ed  # noqa: E402

W, H, FPS, SR, FF = ed.W, ed.H, ed.FPS, ed.SR, ed.FF
ed.VOZ, ed.RAPIDEZ = 'es-EC-LuisNeural', '+4%'
ed.CLIPS, ed.TMP = AQUI / 'clips', AQUI / 'tmp'
ed.PACK = AQUI.parent / '_archivo-buzzy-v1' / 'referencias-frasco-packshot.png'
OUT = AQUI.parent / 'PARA-SUBIR'
LATA = '../../buzzy-v2/clips/unas-gancho-v2.mp4'  # la uña que se quiebra en el anillo de una lata (ya revisada)

# ---------------------------------------------------------------- guion (igual en las dos versiones)
# vo: lo que dice la voz ("|" = micro pausa). pausa: silencio después de la línea. caps: subtítulos con el mismo número
# de palabras que la voz (*amarillo*). num: número del dolor. titulo: muestra el título arriba durante la línea.
GUION = [
    dict(id='gancho', vo='La menopausia no son solo los calores.', pausa=0.35, titulo=True, cy=1400,
         caps=['La *menopausia*', 'no son solo', 'los *calores* 🔥']),
    dict(id='cabello', vo='Pérdida de cabello.', pausa=0.30, num=1, caps=['Pérdida de *cabello*']),
    dict(id='piel', vo='Piel reseca.', pausa=0.30, num=2, caps=['*Piel* reseca']),
    dict(id='unas', vo='Uñas frágiles.', pausa=0.30, num=3, caps=['*Uñas* frágiles']),
    dict(id='articulaciones', vo='Articulaciones rígidas.', pausa=0.30, num=4, caps=['*Articulaciones*\nrígidas']),
    dict(id='cansancio', vo='Cansancio insoportable.', pausa=0.45, num=5, caps=['*Cansancio*\ninsoportable']),
    dict(id='marca', vo='Megneta, cinco en uno: te cuidas desde adentro.', pausa=0.30, pos='top',
         caps=['*Megneta*,', '*5 en 1*:', 'te cuidas', 'desde *adentro* 💜']),
    dict(id='formula', vo='Cinco tipos de colágeno en una sola cápsula, con biotina, zinc y vitamina C.', pausa=0.30,
         caps=['*5 tipos*', 'de colágeno', 'en una sola *cápsula*,', 'con biotina,', 'zinc y vitamina C ✨']),
    # Solo en la versión 3D (clips/3d-bienestar.mp4): ella activa y arreglada. No es un antes/después ni promete resultados.
    dict(id='bienestar', vo='Apoya tu piel, tu cabello y tus articulaciones, para que sigas activa.', pausa=0.30,
         caps=['Apoya tu *piel*,', 'tu *cabello*', 'y tus *articulaciones*,', 'para que sigas *activa* 💜']),
    dict(id='usa', vo='Fórmula completa, hecha en Estados Unidos.', pausa=0.35,
         caps=['*Fórmula completa*,', 'hecha en', 'Estados Unidos ✅']),
    dict(id='cta', vo='Pídelo por WhatsApp en | [Marca]: envío gratis y pago contra entrega.', pausa=1.7, cy=1000,
         caps=['Pídelo por *WhatsApp*', 'en *[Marca]*:', 'envío *gratis*', 'y pago contra entrega']),
]
TITULO = '*MENOPAUSIA*\nlo que casi nadie explica'
TITULO_Y = 1120  # sobre la bata o el cuello: arriba taparía la cara en la toma de la refrigeradora
GIRO = 'marca'  # desde esta línea cambia la música (suave → con ritmo)

# ---------------------------------------------------------------- tomas de cada versión (por id de línea)
# src: clip dentro de clips/ · t: segundo de inicio · sp: velocidad · z: zoom inicio→fin · f: foco (x, y) · w: peso ·
# cy: altura del subtítulo en esa toma (por defecto la de la línea).
INGRED = dict(kind='ingred', w=1.6, tr='flash', cy=1525, badges=[('Tipo I · II · III · V · X', 0), ('+ Biotina', 9), ('+ Zinc', 10),
                                                         ('+ Vitamina C', 12)])
UNA_LATA = dict(src=LATA, t=0.375, sp=0.70, z=(1.40, 1.48), f=(0.5, 0.52), sfx=[(0.56, 'crack')])  # se quiebra a los 0.58 s
TOMAS = {
    # clips/novela.mp4 (24 fps). Cortes: 1.04 primer plano · 3.33 cepillo · 5.54 crema · 7.75 sofá · 9.88 ropa ·
    # 12.58 cápsulas · 13.96 agua · 16.12 frasco junto a la cara · 17.38 celular.
    'novela': {
        'gancho': [dict(src='novela.mp4', t=0.0, sp=1.0, z=(1.0, 1.06), f=(0.5, 0.45), w=0.9),
                   dict(src='novela.mp4', t=1.1, sp=1.0, z=(1.0, 1.08), f=(0.5, 0.4), w=1.9)],
        # Solo el cepillo: después enfoca la cara con un susto exagerado que no va con el tono.
        'cabello': [dict(src='novela.mp4', t=3.36, sp=0.58, z=(1.05, 1.15), f=(0.5, 0.55))],
        # La IA dibujó el puño de arriba con bultos (parece una mano deformada): se encuadra solo el antebrazo reseco.
        'piel': [dict(src='novela.mp4', t=6.9, sp=0.6, z=(1.70, 1.76), f=(0.706, 0.706))],
        'unas': [UNA_LATA],
        'articulaciones': [dict(src='novela.mp4', t=7.8, sp=1.0, z=(1.0, 1.08), f=(0.5, 0.5))],
        'cansancio': [dict(src='novela.mp4', t=10.2, sp=1.0, z=(1.05, 1.15), f=(0.55, 0.4))],
        'marca': [dict(kind='hero', tr='flash', w=1.5),
                  dict(src='novela.mp4', t=12.62, sp=0.85, z=(1.0, 1.06), f=(0.5, 0.5), tr='whip')],
        'formula': [dict(src='novela.mp4', t=14.0, sp=0.9, z=(1.0, 1.08), f=(0.5, 0.45), w=1.1), INGRED],
        'usa': [dict(src='novela.mp4', t=16.16, sp=0.6, z=(1.0, 1.06), f=(0.5, 0.45), w=1.2, tr='whip'),
                dict(src='novela.mp4', t=17.42, sp=1.0, z=(1.0, 1.05), f=(0.5, 0.5), w=0.8)],
        'cta': [dict(src='novela.mp4', t=18.7, sp=0.7, z=(1.05, 1.12), f=(0.5, 0.42), w=1.85),
                dict(kind='end', tr='flash', w=4.6)],
    },
    # clips/3d-buzzy.mp4 (24 fps). Cortes: 3.46 cepillo · 5.25 crema · 6.96 uña · 8.83 sofá · 11.0 ropa · 12.42 cápsulas ·
    # 13.75 agua · 15.79 frasco junto a la cara · 18.25 celular.
    '3d': {
        'gancho': [dict(src='3d-buzzy.mp4', t=0.3, sp=1.0, z=(1.0, 1.08), f=(0.5, 0.42))],
        'cabello': [dict(src='3d-buzzy.mp4', t=3.75, sp=0.8, z=(1.05, 1.12), f=(0.55, 0.6))],
        # Solo el inicio: después junta las manos junto a la cara y sonríe.
        'piel': [dict(src='3d-buzzy.mp4', t=5.28, sp=0.6, z=(1.10, 1.18), f=(0.45, 0.55))],
        # La IA partió la uña con el interior rojo, como una herida, y recolorearla dejó manchas (3 intentos): no se
        # muestra la rotura. Va la mano golpeando la mesa (uñas enteras, hasta 7.53 s) y luego la cara de ella al notarlo
        # (se encuadra la mitad de arriba; las yemas quedan fuera), con el chasquido en el corte.
        'unas': [dict(src='3d-buzzy.mp4', t=7.0, sp=0.9, z=(1.50, 1.56), f=(0.72, 0.62), w=0.6, cy=1450),
                 dict(src='3d-buzzy.mp4', t=7.75, sp=0.85, z=(1.70, 1.78), f=(0.42, 0.27), w=1.0, sfx=[(0.0, 'crack')])],
        'articulaciones': [dict(src='3d-buzzy.mp4', t=8.86, sp=1.0, z=(1.0, 1.08), f=(0.5, 0.5))],
        'cansancio': [dict(src='3d-buzzy.mp4', t=11.03, sp=0.68, z=(1.05, 1.15), f=(0.55, 0.42))],
        'marca': [dict(kind='hero', tr='flash', w=1.5),
                  dict(src='3d-buzzy.mp4', t=12.45, sp=0.8, z=(1.0, 1.06), f=(0.5, 0.5), tr='whip')],
        'formula': [dict(src='3d-buzzy.mp4', t=13.8, sp=0.9, z=(1.0, 1.08), f=(0.5, 0.45), w=1.1, cy=1560), INGRED],
        # clips/3d-bienestar.mp4 (8 s; cortes 2.38 cabello · 5.04 parque): ella activa y arreglada, en el orden de la frase
        # (piel, cabello, movimiento). En el espejo se acerca la cámara para dejar fuera unos frascos lilas del mesón.
        'bienestar': [dict(src='3d-bienestar.mp4', t=0.8, sp=1.0, z=(1.08, 1.15), f=(0.5, 0.38), w=1.2, tr='flash'),
                      dict(src='3d-bienestar.mp4', t=3.3, sp=1.0, z=(1.15, 1.22), f=(0.5, 0.40), w=0.85),
                      dict(src='3d-bienestar.mp4', t=5.1, sp=1.0, z=(1.0, 1.06), f=(0.5, 0.5), w=2.9, cy=1560)],
        'usa': [dict(src='3d-buzzy.mp4', t=15.85, sp=0.72, z=(1.0, 1.06), f=(0.5, 0.45), tr='whip', cy=1560)],
        'cta': [dict(src='3d-buzzy.mp4', t=18.3, sp=0.85, z=(1.05, 1.12), f=(0.5, 0.45), w=1.85),
                dict(kind='end', tr='flash', w=4.6)],
    },
}


# ---------------------------------------------------------------- voz
def voz_linea(texto, pausa):
    """Voz de una línea con sus micro pausas ("|") y el silencio final. Devuelve (audio, [(t0, t1, palabra)])."""
    piezas, palabras, desde, hueco = [], [], 0.0, np.zeros(int(0.07 * SR), dtype=np.float32)
    for trozo in texto.split('|'):
        audio, pals = ed.voz(trozo.strip())
        palabras += [(desde + a, desde + b, p) for a, b, p in pals]
        piezas += [audio / max(1e-6, np.max(np.abs(audio))) * 0.9, hueco]
        desde += (len(audio) + len(hueco)) / SR
    audio = np.concatenate(piezas[:-1] + [np.zeros(int(pausa * SR), dtype=np.float32)])
    return audio, palabras


def crack():
    """Chasquido seco y corto (uña que se quiebra)."""
    t = np.arange(int(0.12 * SR)) / SR
    r = np.random.default_rng(11).standard_normal(len(t))
    agudo = r - np.convolve(r, np.ones(6) / 6, mode='same')
    s = agudo * np.exp(-95 * t)
    return 1.6 * s / np.max(np.abs(s))


def musica_suave(dur, bpm=76):
    """Base tranquila para la parte de los dolores: acordes largos (Am–F–C–G) y notas sueltas tipo piano, sin batería."""
    n = int(dur * SR) + SR
    out = np.zeros(n)
    beat = 60 / bpm
    acordes = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (130.81, 164.81, 196.0), (196.0, 246.94, 293.66)]
    for b in range(int(dur / beat) + 2):
        ac = acordes[(b // 4) % 4]
        if b % 4 == 0:
            ta = np.arange(int(4 * beat * SR)) / SR
            pad = sum(np.sin(2 * np.pi * f * ta) + 0.25 * np.sin(4 * np.pi * f * ta) for f in ac)
            pad *= np.minimum(1, ta / 0.6) * np.exp(-0.45 * ta)
            i = int(b * beat * SR)
            m = min(len(pad), n - i)
            out[i:i + m] += 0.10 * pad[:m]
        tn = np.arange(int(1.6 * SR)) / SR
        f = ac[b % 3] * 2
        nota = (np.sin(2 * np.pi * f * tn) + 0.4 * np.sin(4 * np.pi * f * tn) + 0.15 * np.sin(6 * np.pi * f * tn)) * np.exp(-3.2 * tn)
        nota *= np.minimum(1, tn / 0.008)
        i = int(b * beat * SR)
        m = min(len(nota), n - i)
        out[i:i + m] += 0.16 * nota[:m]
    return out[:int(dur * SR)]


# ---------------------------------------------------------------- piezas gráficas
def cierre(t):
    """Pantalla final: logo, "5 tipos de colágeno en 1 cápsula", el frasco real y los precios con 3 x $40 primero."""
    c = ed._cache
    if 'v4_fondo' not in c:
        f = Image.new('RGBA', (W, H), ed.CREMA + (255,))
        halo = Image.new('RGBA', (W, H))
        ImageDraw.Draw(halo).ellipse((90, 520, W - 90, 1260), fill=ed.MAGENTA + (70,))
        f.alpha_composite(halo.filter(ImageFilter.GaussianBlur(120)))
        d = ImageDraw.Draw(f)
        d.rectangle((0, 0, W, 285), fill=ed.PLUM)
        d.rectangle((0, H - 285, W, H), fill=ed.PLUM)
        lg = ed.logo(330)
        f.alpha_composite(lg, ((W - lg.width) // 2, 300))
        fr = ed.frasco()
        c['v4_frasco'] = fr.resize((round(fr.width * 0.66), round(fr.height * 0.66)), Image.LANCZOS)
        c['v4_fondo'] = f
        c['v4_titulo'] = ed.pastilla('5 tipos de colágeno en 1 cápsula', 50, ed.PLUM, (255, 255, 255), pad=(34, 14))
        c['v4_p3'] = ed.pastilla('3 x $40', 100, ed.MAGENTA, (255, 255, 255), pad=(56, 16))
        c['v4_p1'] = ed.pastilla('1 x $20', 52, ed.CREMA, ed.PLUM)
        c['v4_p2'] = ed.pastilla('2 x $30', 52, ed.CREMA, ed.PLUM)
        c['v4_envio'] = ed.render_caption('🚚 Envío *GRATIS* · Pago contra entrega', 54)
    im = c['v4_fondo'].copy()
    ed.pegar_escalado(im, c['v4_titulo'], W // 2, 500, ed.pop(t / 0.3) if t < 0.3 else 1.0)
    fr = c['v4_frasco']
    im.alpha_composite(fr, ((W - fr.width) // 2, int(570 + 8 * math.sin(t * 3))))
    ed.pegar_escalado(im, c['v4_p3'], W // 2, 1285, ed.pop((t - 0.15) / 0.3) if t < 0.45 else 1.0)
    ed.pegar_escalado(im, c['v4_p1'], 300, 1420, ed.pop((t - 0.5) / 0.25) if t < 0.75 else 1.0)
    ed.pegar_escalado(im, c['v4_p2'], 780, 1420, ed.pop((t - 0.7) / 0.25) if t < 0.95 else 1.0)
    if t > 0.1:
        u = min(1, (t - 0.1) / 0.3)
        env = c['v4_envio']
        im.alpha_composite(env, ((W - env.width) // 2, int(1520 + 60 * (1 - ed.ease_out(u)))))
    return im


ed.cierre = cierre  # la toma dibujada "end" de editor.py usa esta pantalla


def insignia(num):
    """Círculo magenta con el número del dolor."""
    clave = ('v4_num', num)
    if clave not in ed._cache:
        r = 62
        im = Image.new('RGBA', (2 * r + 40, 2 * r + 40))
        sombra = Image.new('RGBA', im.size)
        ImageDraw.Draw(sombra).ellipse((20, 26, 20 + 2 * r, 26 + 2 * r), fill=(0, 0, 0, 110))
        im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(8)))
        d = ImageDraw.Draw(im)
        d.ellipse((20, 20, 20 + 2 * r, 20 + 2 * r), fill=ed.MAGENTA + (255,), outline=(255, 255, 255, 255), width=5)
        d.text((20 + r, 20 + r - 4), str(num), font=ed.fuente(ed.F_CAP, 84), fill=(255, 255, 255), anchor='mm')
        ed._cache[clave] = im
    return ed._cache[clave]


# ---------------------------------------------------------------- armado
def plan(nombre):
    """Tiempos de cada línea, subtítulos ya dibujados y la lista de tomas con su número de cuadros."""
    lineas, t = [], 0.0
    for ln in GUION:
        if ln['id'] not in TOMAS[nombre]:  # línea que esa versión no usa (p. ej. 'bienestar' en la novela)
            continue
        audio, palabras = voz_linea(ln['vo'], ln['pausa'])
        dur = len(audio) / SR
        lineas.append(dict(ln, ini=t, dur=dur, audio=audio, palabras=[(a, b, p) for a, b, p in palabras],
                           shots=TOMAS[nombre][ln['id']]))
        t += dur
    subs = []
    for ln in lineas:
        fin_voz = ln['ini'] + ln['dur'] - ln['pausa'] + 0.25
        for texto, t0, t1 in ed.caption_tiempos(ln['caps'], ln['palabras'], ln['ini'], fin_voz):
            subs.append((t0, t1, ed.render_caption(texto, 96 if ln.get('pos') == 'top' else 90), ln.get('pos', 'bottom'), ln))
    return lineas, subs, t


def cuadros(nombre):
    """Genera (t, cuadro RGBA, eventos de sonido) de todo el video."""
    lineas, subs, total = plan(nombre)
    titulo = ed.render_caption(TITULO, 92)
    eventos, k_global = [(0.0, 'whoosh')], 0
    for li, ln in enumerate(lineas):
        pesos = [s.get('w', 1.0) for s in ln['shots']]
        n_linea = round((ln['ini'] + ln['dur']) * FPS) - round(ln['ini'] * FPS)
        ns = [round(n_linea * p / sum(pesos)) for p in pesos]
        ns[-1] = n_linea - sum(ns[:-1])
        desde = 0.0
        for si, (sh, n) in enumerate(zip(ln['shots'], ns)):
            sh = dict(sh, _desde=desde)
            t_toma, tr, kind = ln['ini'] + desde, sh.get('tr', 'cut'), sh.get('kind', 'clip')
            if tr == 'whip':
                eventos.append((t_toma - 0.12, 'whoosh'))
            if tr == 'flash' and li > 0:
                eventos.append((t_toma, 'impact'))
            if kind == 'hero' and sh.get('drop', True):
                eventos.append((t_toma + 0.42, 'impact'))
            if kind == 'ingred':
                for _, idx in sh['badges']:
                    tp = ln['palabras'][min(idx, len(ln['palabras']) - 1)][0]
                    if tp >= desde - 0.05:
                        eventos.append((ln['ini'] + tp, 'pop'))
            if kind == 'end':
                eventos += [(t_toma + 0.15, 'ding'), (t_toma + 0.5, 'pop'), (t_toma + 0.7, 'pop'), (t_toma + 0.95, 'pop')]
            if ln.get('num') and si == 0:
                eventos.append((t_toma + 0.02, 'pop'))
            eventos += [(t_toma + dt, tipo) for dt, tipo in sh.get('sfx', [])]
            caida = kind == 'hero' and sh.get('drop', True)
            for k, fr in enumerate(ed.cuadros_toma(sh, n, ln['ini'], ln['palabras'])):
                tg = k_global / FPS
                fr = ed.aplicar_transicion(fr, tr, k)
                amp = sh.get('shake', 0) * (1 - k / max(1, n)) if not caida else (14 * max(0, 1 - abs(k / FPS - 0.5) / 0.2) if k / FPS > 0.45 else 0)
                fr = ed.sacudir(fr, amp, k, li * 10 + si)
                if kind == 'clip':
                    fr.alpha_composite(ed.logo(), (40, 300))
                if kind != 'end':
                    if ln.get('titulo'):
                        u = (tg - ln['ini']) / 0.18
                        ed.pegar_escalado(fr, titulo, W / 2, TITULO_Y, ed.pop(u) if u < 1 else 1.0)
                    for t0, t1, img, pos, linea in subs:
                        if t0 <= tg < t1:
                            u = (tg - t0) / 0.16
                            cy = sh.get('cy', linea.get('cy', 560 if pos == 'top' else 1250))
                            ed.pegar_escalado(fr, img, W / 2, cy, ed.pop(u) if u < 1 else 1.0)
                            if linea.get('num'):
                                ed.pegar_escalado(fr, insignia(linea['num']), W / 2, cy - 175, ed.pop(u) if u < 1 else 1.0)
                yield tg, fr, None
                k_global += 1
            desde += n / FPS
    yield total, None, eventos


def audio(nombre, eventos):
    lineas, _, total = plan(nombre)
    n = int(total * SR)
    pista_voz = np.zeros(n)
    for ln in lineas:
        i = int(ln['ini'] * SR)
        m = min(len(ln['audio']), n - i)
        pista_voz[i:i + m] += ln['audio'][:m]
    env = np.convolve(np.abs(pista_voz), np.ones(4800) / 4800, mode='same')
    duck = 1 - 0.55 * np.clip(env / 0.03, 0, 1)
    # Música: suave en los dolores; desde el giro (aparece el frasco), con ritmo.
    t_giro = next(ln['ini'] for ln in lineas if ln['id'] == GIRO)
    i_giro, f = int(t_giro * SR), int(0.5 * SR)
    suave = musica_suave(total)[:n]
    ritmo = np.zeros(n)
    r = ed.musica(total - t_giro + 0.5)[:n - i_giro]
    ritmo[i_giro:i_giro + len(r)] = r
    mezcla_mus = np.zeros(n)
    sube = np.clip((np.arange(n) - (i_giro - f // 2)) / f, 0, 1)
    mezcla_mus += suave / max(1e-6, np.max(np.abs(suave))) * 0.75 * (1 - sube)
    mezcla_mus += ritmo / max(1e-6, np.max(np.abs(ritmo))) * 0.55 * sube
    mezcla_mus *= duck
    mezcla_mus[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))
    fx = np.zeros(n)
    for t0, tipo in eventos:
        s = crack() if tipo == 'crack' else ed.sfx(tipo)
        i = max(0, int(t0 * SR))
        m = min(len(s), n - i)
        if m > 0:
            fx[i:i + m] += s[:m]
    mezcla = 1.25 * pista_voz + mezcla_mus + 0.45 * fx
    return mezcla / max(1e-6, np.max(np.abs(mezcla))) * 0.92


def armar(nombre):
    ed.TMP.mkdir(parents=True, exist_ok=True)
    video = ed.TMP / f'{nombre}-video.mp4'
    enc = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                            '-crf', '18', '-pix_fmt', 'yuv420p', str(video)], stdin=subprocess.PIPE)
    eventos, portada = [], None
    for tg, fr, ev in cuadros(nombre):
        if fr is None:
            eventos, total = ev, tg
            break
        if portada is None and tg >= 0.4:
            portada = fr.convert('RGB')
        enc.stdin.write(fr.convert('RGB').tobytes())
    enc.stdin.close()
    enc.wait()
    wav = ed.TMP / f'{nombre}-audio.wav'
    with wave.open(str(wav), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((audio(nombre, eventos) * 32767).astype(np.int16).tobytes())
    OUT.mkdir(exist_ok=True)
    salida = OUT / f'menopausia-{nombre}.mp4'
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(video), '-i', str(wav), '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-c:a', 'aac', '-b:a', '160k', '-ar', str(SR), '-ac', '2',
                    '-shortest', '-movflags', '+faststart', str(salida)], check=True)
    portada.save(OUT / f'portada-menopausia-{nombre}.jpg', quality=92)
    print(f'Listo: {salida} ({total:.1f} s)')


def prueba(nombre, cada=0.9):
    """Hoja con un cuadro editado cada `cada` segundos, con las líneas de la zona segura del feed (y 285 y 1635)."""
    elegidos, sig = [], 0.0
    for tg, fr, _ in cuadros(nombre):
        if fr is None:
            break
        if tg >= sig:
            elegidos.append((tg, fr.convert('RGB')))
            sig += cada
    a, h, cols = 300, 533, 8
    hoja = Image.new('RGB', (a * cols, h * -(-len(elegidos) // cols)), 'black')
    for k, (tg, im) in enumerate(elegidos):
        im = im.resize((a, h), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        d.line((0, 285 * h // H, a, 285 * h // H), fill=(0, 255, 255))
        d.line((0, 1635 * h // H, a, 1635 * h // H), fill=(0, 255, 255))
        d.rectangle((0, h - 20, 62, h), fill='black')
        d.text((4, h - 17), f'{tg:.1f}s', fill='yellow')
        hoja.paste(im, (a * (k % cols), h * (k // cols)))
    ed.TMP.mkdir(parents=True, exist_ok=True)
    hoja.save(ed.TMP / f'prueba-{nombre}.jpg', quality=88)
    lineas, _, total = plan(nombre)
    for ln in lineas:
        print(f'  {ln["ini"]:5.2f}-{ln["ini"] + ln["dur"]:5.2f}  {ln["vo"]}')
    print(f'prueba: {ed.TMP / f"prueba-{nombre}.jpg"} · total {total:.1f} s')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != 'prueba']
    for nombre in (args or list(TOMAS)):
        (prueba if 'prueba' in sys.argv else armar)(nombre)
