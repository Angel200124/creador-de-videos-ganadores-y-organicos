# Guion de montaje: qué toma va, en qué segundos del clip original, con qué transición, gráficos y sonidos.
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import piezas as p

MENTA, CORAL, TINTA = p.MENTA, p.CORAL, p.TINTA
ORO = (255, 200, 70)

TEXTOS = {
    'c1_mini': 'Son las ocho de la mañana y tu estómago se ve así. Pero a las seis de la tarde no se ve así, sino así. Y no es grasa, porque la grasa no aparece después de un almuerzo.',
    'r51': 'Comes arroz y te inflas. Menestra, te inflas. Un vaso de leche, te inflas.',
    'r42': 'Y terminas con blusa ancha, llena llena de gases y días sin ir al baño.',
    'r53': 'A veces no no necesitas otra dieta. Necesitas algo que te ayude a digerir lo que comes.',
    'r44': 'Para eso están estas enzimas digestivas: dieciséis enzimas en una cápsula.',
    'r55': 'Ayudan a digerir la carne, la leche, leche, lo frito, y así con cada comida.',
    'r46': 'Y sus prebióticos alimentan las bacterias buenas, junto con probióticos que apoyan tu intestino.',
    'r47': 'Para vencer esa hinchazón y decirle adiós a la incomodidad después de comer.',
    'r48': 'Imagínate almorzar y seguir sintiéndote como en la mañana.',
    'c4_mini': 'Para vencer esa hinchazón y decirle adiós a la incomodidad después de comer. Imagínate almorzar y seguir sintiéndote como en la mañana. Encuéntralo con nosotros: uno por veinte, dos por treinta, tres por cuarenta. Pídelo por WhatsApp a [Marca]: envío gratis y pagas al recibir.',
}

RESALTE = {
    'grasa': CORAL, 'inflas': CORAL, 'gases': CORAL, 'baño': CORAL, 'ancha': CORAL, 'hinchazón': CORAL, 'incomodidad': CORAL,
    'dieta': CORAL, 'enzimas': MENTA, 'digestivas': MENTA, 'digerir': MENTA, 'dieciséis': MENTA, 'prebióticos': ORO, 'probióticos': MENTA,
    'buenas': MENTA, 'gratis': MENTA, 'recibir': MENTA, 'whatsapp': MENTA, 'marca': MENTA, 'veinte': MENTA, 'treinta': MENTA, 'cuarenta': MENTA,
    'ocho': MENTA, 'seis': CORAL, 'mañana': MENTA, 'tarde': CORAL,
}


# ------------------------------------------------------------- gráficos
def hora(l, ts, txt, h0, h1=None, color=None, dur_giro=0.55, entra=0.0):
    x = ts - entra
    if x < 0:
        return
    e = p.ease_back(min(1, x / 0.22))
    hh = h0 if h1 is None else h0 + (h1 - h0) * p.ease_out(min(1, x / dur_giro))
    pil = p.pildora(txt, color=color or (255, 255, 255), t=50, pad=(26, 12))
    cl = p.reloj(92, hh, color=color or (255, 255, 255))
    p.pegar_centro(l, cl, 762, 366, e)
    p.pegar_centro(l, pil, 762 + 46 + pil.width / 2 + 8 - 6, 366, e)


def h8(l, ts, s):
    hora(l, ts, '8:00 AM', 8.0, entra=0.1 if s.get('primera') else 0, color=MENTA)


def h8b(l, ts, s):
    hora(l, ts, '8:00 AM', 8.0, color=MENTA)


def h18(l, ts, s):
    hora(l, ts, '6:00 PM', 8.0, 18.0, color=CORAL)


def h18_q(l, ts, s):
    hora(l, ts, '6:00 PM', 18.0, color=CORAL)


def palabra_pop(l, ts, txt, t0, color=TINTA, fondo=CORAL, y=1150, t=86, fin=None):
    x = ts - t0
    if x < 0 or (fin is not None and ts > fin):
        return
    e = p.ease_back(min(1, x / 0.16), 2.6)
    pil = p.pildora(txt, color=color, fondo=fondo, t=t, pad=(40, 16))
    p.pegar_centro(l, pil, 540, y, e, rot=-3)


def chip(l, ts, t0, izq, der, col, y):
    x = ts - t0
    if x < 0:
        return
    e = p.ease_back(min(1, x / 0.2))
    a = p.pildora(izq, color=TINTA, fondo=col, t=54, pad=(24, 14), f=p.F_NEGRA)
    b = p.pildora(der, color=(255, 255, 255), t=54, pad=(24, 14), f=p.F_CAP)
    w = a.width + b.width + 8
    im = Image.new('RGBA', (w, max(a.height, b.height)), (0, 0, 0, 0))
    im.alpha_composite(a, (0, 0))
    im.alpha_composite(b, (a.width + 8, 0))
    p.pegar_centro(l, im, 540 + (1 - e) * -140, y, max(0.01, e))


def brillo(im, prog):
    """Barrido de luz sobre el frasco real."""
    if not 0 < prog < 1:
        return im
    w, h = im.size
    capa = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    x = int(-w * .5 + prog * w * 2)
    d.polygon([(x, 0), (x + 70, 0), (x + 70 - h // 3, h), (x - h // 3, h)], fill=(255, 255, 255, 120))
    capa = capa.filter(ImageFilter.GaussianBlur(10))
    capa.putalpha(Image.fromarray((np.asarray(capa.getchannel('A'), dtype=np.float32) * (np.asarray(im.getchannel('A'), dtype=np.float32) / 255)).astype('uint8')))
    out = im.copy()
    out.alpha_composite(capa)
    return out


def frasco_heroe(l, ts, s):
    t0 = 1.05
    x = ts - t0
    if x < 0:
        return
    e = p.ease_back(min(1, x / 0.32), 1.5)
    f = brillo(p.frasco(730), (x - 0.25) / 0.7)
    sombra = Image.new('RGBA', (f.width + 120, f.height + 120), (0, 0, 0, 0))
    sombra.alpha_composite(f.point(lambda v: v) if False else Image.merge('RGBA', (*[Image.new('L', f.size, 0)] * 3, f.getchannel('A').point(lambda v: int(v * .55)))), (60, 60))
    sombra = sombra.filter(ImageFilter.GaussianBlur(26))
    y = 1030 + (1 - e) * 1000
    p.pegar_centro(l, sombra, 305, y + 18)
    p.pegar_centro(l, f, 305, y)


def contador(l, ts, s):
    x = ts - 0.05
    if x < 0:
        return
    n = int(round(16 * p.ease_out(min(1, x / 0.65))))
    e = p.ease_back(min(1, x / 0.16))
    pil = p.pildora(f'{n} ENZIMAS', color=TINTA, fondo=MENTA, t=92, pad=(44, 18))
    p.pegar_centro(l, pil, 540, 450, e)


CH1 = [(1.52, 'PROTEASA', 'carne', 1030), (2.52, 'LACTASA', 'leche', 1140)]


def est1(l, ts, s):
    for t0, a, b, y in CH1:
        chip(l, ts, t0, a, b, MENTA, y)


def est2(l, ts, s):
    for t0, a, b, y in CH1:
        chip(l, ts + 9, t0, a, b, MENTA, y)
    chip(l, ts, 0.3, 'LIPASA', 'lo frito', MENTA, 1250)


def prebio(l, ts, s):
    chip(l, ts, 0.62, '150 mg', 'prebióticos', ORO, 1030)
    chip(l, ts, 2.42, 'alimentan', 'bacterias buenas', MENTA, 1140)
    chip(l, ts, 4.72, '1B UFC', 'probióticos', MENTA, 1250)


def _tarjetas(l, ts, y, esc, apar):
    xs = [190, 540, 890]
    data = [(1, 20, False), (2, 30, True), (3, 40, False)]
    for i, (q, pr, dest) in enumerate(data):
        x = ts - apar[i]
        if x < 0:
            continue
        e = p.ease_back(min(1, x / 0.2), 2.4)
        p.pegar_centro(l, p.tarjeta_precio(q, pr, dest), xs[i], y, esc * e * (1.06 if dest else 1))


def cierre1(l, ts, s):
    _tarjetas(l, ts, 1185, 0.9, (1.2, 2.38, 3.16))


def cierre2(l, ts, s):
    _tarjetas(l, ts + 9, 1245, 0.6, (0, 0, 0))
    x = ts - 1.9
    if x >= 0:
        p.pegar_centro(l, p.pildora('ENVÍO GRATIS', color=TINTA, fondo=MENTA, t=40, pad=(24, 12)), 300, 1420, p.ease_back(min(1, x / .18)))
    x = ts - 2.85
    if x >= 0:
        p.pegar_centro(l, p.pildora('PAGAS AL RECIBIR', t=40, pad=(24, 12)), 735, 1420, p.ease_back(min(1, x / .18)))


_leg = {}


def legal(l):
    if 'i' not in _leg:
        _leg['i'] = p.texto_borde(None, [('Suplemento alimenticio. Escenas recreadas.', (255, 255, 255))], fuente_ruta=p.F_BOLD, t=30, borde=4)
    l.alpha_composite(_leg['i'], ((1080 - _leg['i'].width) // 2, 1492))


def cierre3(l, ts, s):
    capa = l.convert('RGB').filter(ImageFilter.GaussianBlur(16)).convert('RGBA')
    capa.alpha_composite(Image.new('RGBA', l.size, TINTA + (165,)))
    l.paste(capa)
    e = p.ease_back(min(1, ts / .25), 1.4)
    p.pegar_centro(l, p.logo(560), 540, 500, e)
    _tarjetas(l, 9, 830, 1.0, (0, 0, 0))
    p.pegar_centro(l, p.pildora('ENVÍO GRATIS', color=TINTA, fondo=MENTA, t=62), 540, 1130)
    p.pegar_centro(l, p.pildora('PAGAS AL RECIBIR', t=62), 540, 1255)
    p.pegar_centro(l, p.pildora('Pídelo por WhatsApp', color=(255, 255, 255), fondo=(18, 140, 90), t=48, f=p.F_BOLD), 540, 1370)
    legal(l)


def imag8(l, ts, s):
    hora(l, ts, '8:00 AM', 8.0, color=MENTA)


def con_legal(fn):
    def w(l, ts, s):
        fn(l, ts, s)
        legal(l)
    return w


# ------------------------------------------------------------- tomas
CIERRE_INI = 7.1
SEG = [
    # GANCHO
    dict(src='c1_mini', a=0.0, b=2.08, z=(1.0, 1.1), f=(.5, .46), over=h8, primera=True, cap_y=1440),
    dict(src='c1_mini', a=2.08, b=3.71, vis=dict(file='c1_25.mp4', ini=2.5, vel=0.87), z=(1.05, 1.16), f=(.5, .5), tr='whip', over=h8b, cap_y=1440),
    dict(src='c1_mini', a=3.71, b=5.92, z=(1.08, 1.0), f=(.5, .42), tr='zoom', over=h8b, cap_y=1440, mute=(1.75, 2.2)),
    dict(src='c1_mini', a=5.92, b=7.92, z=(1.14, 1.0), f=(.5, .55), tr='recuerdo', rec=0.8, shake=20, over=h18, cap_y=1440),
    dict(src='c1_mini', a=7.92, b=8.95, z=(1.0, 1.14), f=(.5, .55), tr='whip', over=h18_q, cap=False),
    dict(src='c1_mini', a=9.55, b=9.83, z=(1.14, 1.18), f=(.5, .55), over=h18_q),
    dict(src='c1_mini', a=9.83, b=11.25, z=(1.0, 1.06), f=(.5, .34), tr='rgb', shake=14, over=h18_q, cap_y=1400),
    dict(src='c1_mini', a=11.25, b=14.05, z=(1.26, 1.34), f=(.5, .3), tr='zoom', over=h18_q, cap_y=1400),
]


def pops(*items):
    def f(l, ts, sg):
        for tx, t0 in items:
            palabra_pop(l, ts, tx, t0)
    return f


SEG += [
    # DOLOR: voz de r51 (se entiende "te inflas"), imagen de r41 (720p, ella comiendo, sin labios a la vista)
    dict(src='r51', a=0.0, b=2.42, vis=dict(file='r41.mp4', ini=0.0), z=(1.04, 1.14), f=(.5, .34), tr='whip', over=pops(('ARROZ', 0.85)), capn=5,
         ev=[('whoosh-fast', -.28, .4), ('ui-message-pop', .85, .7), ('water-bubble', 1.76, 1.0)]),
    dict(src='r51', a=3.05, b=5.0, vis=dict(file='r41.mp4', ini=3.0), z=(1.16, 1.06), f=(.5, .34), tr='zoom', over=pops(('MENESTRA', 0.13)), capn=5,
         ev=[('transition-snap', -.03, .7), ('ui-message-pop', .13, .9), ('water-bubble', 1.29, 1.2)]),
    dict(src='r51', a=5.45, b=8.04, vis=dict(file='r41.mp4', ini=5.45), z=(1.04, 1.16), f=(.5, .36), tr='whip', over=pops(('LECHE', 0.85)), capn=5,
         ev=[('swoosh-quick', -.03, .7), ('ui-message-pop', .85, .9), ('water-bubble', 1.75, 1.2), ('hit-fast-exciting', 1.9, .35)]),
    dict(src='r42', a=0.0, b=1.42, z=(1.0, 1.1), f=(.5, .42), tr='rgb', ev=[('whoosh-fast', -.05, .6)]),
    dict(src='r42', a=1.42, b=2.46, z=(1.08, 1.16), f=(.5, .46), tr='whip', ev=[('swoosh-quick', -.03, .6)]),
    dict(src='r42', a=2.72, b=3.21, z=(1.16, 1.22), f=(.5, .46)),
    dict(src='r42', a=3.21, b=5.8, z=(1.02, 1.12), f=(.5, .34), tr='zoom', ev=[('transition-snap', -.03, .6)]),
    dict(src='r53', a=0.0, b=0.62, z=(1.0, 1.02), f=(.5, .4), tr='flash', shake=12, capn=6, ev=[('camera-shutter-hard', 0, .5), ('vinyl-scratch-small', .02, .4)]),
    dict(src='r53', a=0.92, b=2.75, z=(1.02, 1.07), f=(.5, .4), capn=6),
    dict(src='r53', a=2.75, b=7.02, z=(1.0, 1.1), f=(.5, .36), tr='zoom', ev=[('transition-snap', -.03, .6)]),
    # PRODUCTO
    dict(src='r44', a=0.0, b=2.6, z=(1.0, 1.05), f=(.5, .3), tr='flash', over=frasco_heroe, cap_y=1465,
         ev=[('air-whoosh-powerful', 0.75, .6), ('bass-hit-short', 1.3, 1.0), ('shimmer-sparkle-sweep', 1.25, .8)]),
    dict(src='r44', a=2.6, b=4.72, vis=dict(file='r44.mp4', ini=4.71, vel=0.62), z=(1.0, 1.1), f=(.5, .5), tr='whip', over=contador, cap_y=1400,
         ev=[('swoosh-quick', -.22, .35), ('chime-crystal', 1.05, .45)]),
    # ANIMACION: por dentro del cuerpo, con ella en la ventana redonda
    dict(src='r55', a=0.0, b=3.5, vis=dict(file='anim_estomago.mp4', ini=0.0), pip=True, pip_f=(.5, .3, .6), z=(1.18, 1.3), f=(.5, .34), tr='recuerdo', nitido=False, grano=1.5, over=est1, cap_y=1430,
         ev=[('air-whoosh-powerful', -.1, .8), ('stardust-swish', 0, .4), ('liquid-bubble', 1.52, 1.0), ('liquid-bubble', 2.52, 1.0)]),
    dict(src='r55', a=4.25, b=7.05, vis=dict(file='anim_estomago.mp4', ini=3.5, vel=1.6), pip=True, pip_f=(.5, .3, .6), z=(1.3, 1.14), f=(.5, .36), nitido=False, grano=1.5, over=est2, cap_y=1430,
         ev=[('liquid-bubble', .3, 1.0), ('sparkle-touch', 1.3, .6)]),
    dict(src='r46', a=0.0, b=8.0, vis=dict(file='anim_intestino25.mp4', ini=0.0, vel=0.875), pip=True, pip_f=(.5, .3, .6), z=(1.06, 1.2), f=(.55, .45), tr='zoom', nitido=False, grano=1.5, over=prebio, cap_y=1430,
         ev=[('whoosh-fast', -.08, .7), ('pop-electric', .62, .7), ('pop-electric', 2.42, .7), ('pop-electric', 4.72, .7), ('sparkle-touch', 3.0, .5)]),
    # ALIVIO
    dict(src='r47', a=0.0, b=5.9, z=(1.0, 1.14), f=(.5, .32), tr='flash', ev=[('transition-snap', -.03, .6), ('sparkle-touch', .1, .5)]),
    dict(src='r48', a=0.0, b=3.05, z=(1.0, 1.1), f=(.5, .34), tr='whip', ev=[('swoosh-quick', -.03, .6)]),
    dict(src='r48', a=3.05, b=4.4, vis=dict(file='c1_25.mp4', ini=2.5), z=(1.05, 1.15), f=(.5, .5), tr='flash', over=imag8, cap_y=1440, ev=[('shimmer-sparkle-sweep', 0, .6), ('clock-tick-single', 0, .9)]),
    # OFERTA
    dict(src='c4_mini', a=CIERRE_INI, b=11.12, z=(1.0, 1.04), f=(.5, .26), tr='whip', over=con_legal(cierre1), cap_y=1390,
         ev=[('whoosh-fast', -.05, .7), ('chime-crystal', 1.2, .8), ('chime-crystal', 2.38, .9), ('chime-crystal', 3.16, 1.0)]),
    dict(src='c4_mini', a=11.12, b=15.08, z=(1.13, 1.16), f=(.5, .64), tr='zoom', over=con_legal(cierre2), cap_y=1385, cap_hasta=12.95,
         ev=[('transition-snap', -.03, .7), ('ui-message-pop', .55, 1.0), ('pop-electric', 1.9, .8), ('pop-electric', 2.85, .8)]),
    dict(src='c4_mini', a=15.08, b=16.9, vis=dict(file='c4_mini.mp4', ini=14.7), z=(1.0, 1.0), tr='flash', cap=False, sin_logo=True, over=cierre3,
         ev=[('bass-hit-short', 0, .9), ('sparkle-touch', .05, .7)]),
]

# sonidos del gancho
SEG[0]['ev'] = [('impact-zoom-quick', 0, .5), ('clock-tick-single', .1, .9)]
SEG[1]['ev'] = [('swoosh-quick', -.03, .7)]
SEG[2]['ev'] = [('transition-snap', -.03, .6), ('clock-tick-single', 1.2, .5)]
SEG[3]['ev'] = [('tape-rewind-fast', -.42, .9), ('bass-hit-short', 0, 1.1), ('clock-knob-spin', .02, .9), ('heartbeat-single', .95, .55)]
SEG[4]['ev'] = [('whoosh-fast', -.05, .6), ('heartbeat-single', .3, .6)]
SEG[6]['ev'] = [('vinyl-scratch-small', -.02, .8), ('impact-zoom-quick', 0, .45)]
SEG[7]['ev'] = [('transition-snap', -.03, .6)]


def EVENTOS_SFX(SEG):
    out = []
    for s in SEG:
        for nom, dt, vol in s.get('ev', []):
            out.append((nom, s['t0'] + dt / s.get('sp', 1.0), vol))
    return out


# Velocidad de las frases que salieron pausadas (conserva el tono de la voz)
SP = {'r51': 1.12, 'r42': 1.1, 'r53': 1.18, 'r44': 1.1, 'r55': 1.12, 'r46': 1.2, 'r47': 1.2, 'r48': 1.12}
