# Montaje de la versión de lujo (presentadora y casa aprobadas por el usuario, 4 nov).
# Reutiliza gráficos, animación y sonidos de guion_montaje.py. Los tiempos son del clip original.
from PIL import Image, ImageFilter
import piezas as p
from guion_montaje import (RESALTE, MENTA, ORO, h8, h8b, h18, h18_q, imag8, palabra_pop, brillo, chip, _tarjetas, legal, cierre3, con_legal, est1, est2, prebio)

TEXTOS = {
    'l61': 'Son las ocho de la mañana y tu estómago se ve así. Pero a las seis de la tarde no se ve así. Sino así. Y no es grasa, porque la grasa no aparece después de un almuerzo.',
    'r51': 'Comes arroz y te inflas. Menestra, te inflas. Un vaso de leche, te inflas.',
    'r42': 'Y terminas con blusa ancha, llena llena de gases y días sin ir al baño.',
    'l70': 'A veces no necesitas otra dieta, necesitas algo que te ayude a digerir lo que comes.',
    'l71': 'Para eso están estas enzimas digestivas. Dieciséis enzimas en una cápsula.',
    'l65': 'Ayudan a digerir la carne, la leche, leche, lo frito, y así con cada comida.',
    'l66': 'Y sus prebióticos alimentan las bacterias buenas, junto con probióticos que apoyan tu intestino.',
    'r47': 'Para vencer esa hinchazón y decirle adiós a la incomodidad después de comer.',
    'l68': 'Imagínate almorzar y seguir sintiéndote como en la mañana.',
    'l69': 'Encuéntralo con nosotros: uno por veinte, dos por treinta, tres por cuarenta. Pídelo por WhatsApp a [Marca]: envío gratis y pagas al recibir.',
}
SP = {'r51': 1.12, 'r42': 1.1, 'l70': 1.12, 'l71': 1.15, 'l65': 1.1, 'l66': 1.15, 'r47': 1.12, 'l68': 1.08}


def pops(*items):
    def f(l, ts, sg):
        for tx, t0 in items:
            palabra_pop(l, ts, tx, t0)
    return f


def frasco_heroe(l, ts, s):
    x = ts - 1.05
    if x < 0:
        return
    e = p.ease_back(min(1, x / 0.32), 1.5)
    f = brillo(p.frasco(640), (x - 0.25) / 0.7)
    negro = Image.new('L', f.size, 0)
    somb = Image.merge('RGBA', (negro, negro, negro, f.getchannel('A').point(lambda v: int(v * .55))))
    lienzo = Image.new('RGBA', (f.width + 120, f.height + 120), (0, 0, 0, 0))
    lienzo.alpha_composite(somb, (60, 60))
    lienzo = lienzo.filter(ImageFilter.GaussianBlur(26))
    y = 880 + (1 - e) * 1100
    p.pegar_centro(l, lienzo, 290, y + 18)
    p.pegar_centro(l, f, 290, y)


def contador(l, ts, s):
    x = ts - 0.05
    if x < 0:
        return
    n = int(round(16 * p.ease_out(min(1, x / 0.65))))
    pil = p.pildora(f'{n} ENZIMAS', color=p.TINTA, fondo=MENTA, t=92, pad=(44, 18))
    p.pegar_centro(l, pil, 540, 410, p.ease_back(min(1, x / 0.16)))


def cierre1(l, ts, s):
    _tarjetas(l, ts, 1185, 0.9, (1.45, 2.55, 3.6))


def cierre2(l, ts, s):
    _tarjetas(l, ts + 9, 1270, 0.52, (0, 0, 0))
    x = ts - 2.3
    if x >= 0:
        p.pegar_centro(l, p.pildora('ENVÍO GRATIS', color=p.TINTA, fondo=MENTA, t=40, pad=(24, 12)), 300, 1436, p.ease_back(min(1, x / .18)))
    x = ts - 3.65
    if x >= 0:
        p.pegar_centro(l, p.pildora('PAGAS AL RECIBIR', t=40, pad=(24, 12)), 735, 1436, p.ease_back(min(1, x / .18)))


ANIM = dict(nitido=False, grano=1.5, pip=True, pip_f=(.5, .32, .62))

SEG = [
    # GANCHO. Los primeros planos del abdomen son acercamientos de la toma mediana.
    dict(src='l61', a=0.1, b=2.0, z=(1.0, 1.08), f=(.5, .46), over=h8, primera=True, cap_y=1440,
         ev=[('impact-zoom-quick', 0, .5), ('clock-tick-single', .1, .9)]),
    dict(src='l61', a=2.0, b=3.0, z=(1.62, 1.8), f=(.52, .66), tr='whip', over=h8b, cap_y=1440, ev=[('swoosh-quick', -.03, .7)]),
    dict(src='l61', a=3.7, b=5.85, z=(1.08, 1.0), f=(.5, .42), tr='zoom', over=h8b, cap_y=1440, mute=(1.7, 2.15),
         ev=[('transition-snap', -.03, .6), ('clock-tick-single', 1.2, .5)]),
    dict(src='l61', a=6.25, b=7.15, vis=dict(file='l91.mp4', ini=0.1), z=(1.08, 1.0), f=(.5, .55), tr='recuerdo', rec=0.8, shake=20, over=h18, cap=False,
         ev=[('tape-rewind-fast', -.42, .9), ('bass-hit-short', 0, 1.1), ('clock-knob-spin', .02, .9)]),
    dict(src='l61', a=9.25, b=10.12, vis=dict(file='l91.mp4', ini=1.6), z=(1.45, 1.6), f=(.5, .63), tr='whip', over=h18_q, cap_y=1440,
         ev=[('whoosh-fast', -.08, .4), ('heartbeat-single', .05, .5)]),
    dict(src='l61', a=10.42, b=11.5, z=(1.0, 1.05), f=(.5, .3), tr='rgb', shake=14, over=h18_q, cap_y=1420,
         ev=[('vinyl-scratch-small', -.1, .6)]),
    dict(src='l61', a=11.5, b=14.05, z=(1.24, 1.32), f=(.5, .26), tr='zoom', over=h18_q, cap_y=1420, ev=[('transition-snap', -.12, .4)]),
    # DOLOR: voz que ya se entiende, imagen nueva
    dict(src='r51', a=0.55, b=2.25, vis=dict(file='l62.mp4', ini=0.2), z=(1.03, 1.12), f=(.5, .32), tr='whip', over=pops(('ARROZ', 0.4)), capn=5, cap_y=1440,
         ev=[('whoosh-fast', -.3, .4), ('ui-message-pop', .4, .7), ('water-bubble', 1.39, 1.0)]),
    dict(src='r51', a=3.25, b=4.85, vis=dict(file='l62.mp4', ini=2.3), z=(1.14, 1.05), f=(.5, .32), tr='zoom', over=pops(('MENESTRA', 0.05)), capn=5, cap_y=1440,
         ev=[('transition-snap', -.1, .5), ('ui-message-pop', .05, .7), ('water-bubble', 1.31, 1.0)]),
    dict(src='r51', a=5.7, b=7.7, vis=dict(file='l62.mp4', ini=4.92), z=(1.03, 1.14), f=(.5, .34), tr='whip', over=pops(('LECHE', 0.76)), capn=5, cap_y=1440,
         ev=[('swoosh-quick', -.1, .5), ('ui-message-pop', .76, .7), ('water-bubble', 1.72, 1.0), ('hit-fast-exciting', 1.85, .3)]),
    dict(src='r42', a=0.2, b=2.2, vis=dict(file='l63.mp4', ini=0.0, vel=0.58), z=(1.0, 1.08), f=(.5, .42), tr='rgb', ev=[('whoosh-fast', -.2, .4)]),
    dict(src='r42', a=2.35, b=2.62, vis=dict(file='l63.mp4', ini=1.3), z=(1.06, 1.08), f=(.5, .4), tr='whip', ev=[('swoosh-quick', -.1, .4)]),
    dict(src='r42', a=2.95, b=3.95, vis=dict(file='l63.mp4', ini=1.6), z=(1.08, 1.14), f=(.5, .4)),
    dict(src='r42', a=3.95, b=5.8, vis=dict(file='l63.mp4', ini=3.3), z=(1.02, 1.1), f=(.5, .32), tr='zoom', ev=[('transition-snap', -.08, .5)]),
    dict(src='l70', a=0.2, b=2.55, z=(1.0, 1.07), f=(.5, .36), tr='flash', shake=12, capn=6, ev=[('camera-shutter-hard', 0, .5), ('vinyl-scratch-small', .02, .4)]),
    dict(src='l70', a=2.92, b=6.7, z=(1.0, 1.08), f=(.5, .32), tr='zoom', cap_y=1420, ev=[('transition-snap', -.1, .5)]),
    # PRODUCTO
    dict(src='l71', a=0.2, b=2.75, z=(1.0, 1.03), f=(.5, .3), tr='flash', cap_y=1420,
         ev=[('sparkle-touch', 2.45, .35)]),
    dict(src='l71', a=3.4, b=6.75, vis=dict(file='l92.mp4', ini=0.0, vel=0.95), z=(1.0, 1.06), f=(.5, .55), tr='whip', over=contador, cap_y=1420,
         ev=[('swoosh-quick', -.25, .35), ('chime-crystal', 1.5, .45)]),
    # ANIMACIÓN
    dict(src='l65', a=0.1, b=3.2, vis=dict(file='anim_estomago.mp4', ini=0.0), z=(1.18, 1.3), f=(.5, .34), tr='recuerdo', over=est1, cap_y=1430, **ANIM,
         ev=[('air-whoosh-powerful', -.1, .7), ('stardust-swish', 0, .35), ('liquid-bubble', 1.5, 1.0), ('liquid-bubble', 2.5, 1.0)]),
    dict(src='l65', a=4.1, b=6.9, vis=dict(file='anim_estomago.mp4', ini=3.5, vel=1.6), z=(1.3, 1.14), f=(.5, .36), over=est2, cap_y=1430, **ANIM,
         ev=[('liquid-bubble', .3, 1.0), ('sparkle-touch', 1.3, .5)]),
    dict(src='l66', a=0.0, b=7.75, vis=dict(file='anim_intestino25.mp4', ini=0.0, vel=0.875), z=(1.06, 1.2), f=(.55, .45), tr='zoom', over=prebio, cap_y=1430, **ANIM,
         ev=[('whoosh-fast', -.2, .5), ('pop-electric', .66, .6), ('pop-electric', 2.62, .6), ('pop-electric', 4.78, .6), ('sparkle-touch', 3.0, .4)]),
    # ALIVIO: voz que se entiende mejor, imagen nueva
    dict(src='r47', a=0.35, b=5.6, vis=dict(file='l67.mp4', ini=0.2), z=(1.0, 1.12), f=(.5, .3), tr='flash', ev=[('transition-snap', -.1, .5), ('sparkle-touch', .1, .4)]),
    dict(src='l68', a=0.2, b=3.35, z=(1.0, 1.08), f=(.5, .3), tr='whip', ev=[('swoosh-quick', -.1, .5)]),
    dict(src='l68', a=3.35, b=4.45, vis=dict(file='l61.mp4', ini=0.5), z=(1.62, 1.72), f=(.52, .66), tr='flash', over=imag8, cap_y=1440,
         ev=[('shimmer-sparkle-sweep', 0, .5), ('clock-tick-single', 0, .8)]),
    # OFERTA
    dict(src='l69', a=0.1, b=4.75, z=(1.0, 1.04), f=(.5, .24), tr='whip', over=con_legal(cierre1), cap_y=1390,
         ev=[('whoosh-fast', -.05, .5), ('chime-crystal', 1.45, .6), ('chime-crystal', 2.55, .7), ('chime-crystal', 3.6, .8)]),
    dict(src='l69', a=5.0, b=9.85, z=(1.0, 1.03), f=(.5, .3), tr='zoom', over=con_legal(cierre2), cap_y=1390, cap_hasta=7.2,
         ev=[('transition-snap', -.03, .5), ('ui-message-pop', .7, .8), ('pop-electric', 2.3, .7), ('pop-electric', 3.65, .7)]),
    dict(src='l69', a=9.85, b=11.65, vis=dict(file='l69.mp4', ini=9.4), z=(1.0, 1.0), tr='flash', cap=False, sin_logo=True, over=cierre3,
         ev=[('bass-hit-short', 0, .8), ('sparkle-touch', .05, .6)]),
]


def EVENTOS_SFX(SEG):
    return [(nom, s['t0'] + dt / s.get('sp', 1.0), vol) for s in SEG for nom, dt, vol in s.get('ev', [])]
