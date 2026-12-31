# Arma el anuncio final de enzimas: une las 4 escenas y las animaciones con transiciones, subtítulos, sonidos y precios.
# Uso: python -I armar.py [segundo_ini segundo_fin]  (con rango saca solo cuadros de revisión)
import difflib, json, sys, site
from pathlib import Path
sys.path.append(site.getusersitepackages())
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import motor as m
import piezas as p
import importlib, os
_g = importlib.import_module(os.environ.get('GUION', 'guion_montaje'))
SEG, TEXTOS, EVENTOS_SFX, SP = _g.SEG, _g.TEXTOS, _g.EVENTOS_SFX, _g.SP
from guion_montaje import RESALTE

AQUI = Path(__file__).parent
CL, SF, BD = AQUI / 'clips', AQUI / 'sfx', AQUI / 'build'
W, H, FPS, SR = m.W, m.H, m.FPS, m.SR
ORIG = {}


def _norm(w):
    w = w.lower().strip('.,:;?!¿¡')
    for x, y in zip('áéíóúñ', 'aeioun'):
        w = w.replace(x, y)
    return w


def palabras(src):
    """Texto escrito por nosotros con tiempos de Whisper: lo que coincide toma su tiempo; lo demás se reparte entre vecinos."""
    if src in ORIG:
        return ORIG[src]
    ws = json.load(open(BD / f'{src}.json', encoding='utf-8'))
    tx = TEXTOS[src].split()
    sm = difflib.SequenceMatcher(None, [_norm(w) for w in tx], [_norm(w[2]) for w in ws], autojunk=False)
    ini = [None] * len(tx)
    fin = [None] * len(tx)
    for bl in sm.get_matching_blocks():
        for k in range(bl.size):
            ini[bl.a + k], fin[bl.a + k] = ws[bl.b + k][0], ws[bl.b + k][1]
    anc = [(0, ws[0][0])] + [(k, v) for k, v in enumerate(ini) if v is not None] + [(len(tx), ws[-1][1])]
    xs = [c for c, _ in anc]
    ys = [v for _, v in anc]
    out = []
    for k, w in enumerate(tx):
        a0 = ini[k] if ini[k] is not None else float(np.interp(k, xs, ys))
        b0 = fin[k] if fin[k] is not None else float(np.interp(k + 1, xs, ys))
        out.append([a0, max(b0, a0 + 0.05), w])
    ORIG[src] = out
    return out


# ---------- línea de tiempo
t = 0.0
for s in SEG:
    s['t0'] = t
    s['sp'] = SP.get(s['src'], 1.0)
    s['dur'] = (s['b'] - s['a']) / s['sp']
    t += s['dur']
TOTAL = t


def grupos():
    """Subtítulos: grupos de hasta 3 palabras, con tiempos del video final."""
    out = []
    for s in SEG:
        if s.get('cap') is False:
            continue
        ws = [w for w in palabras(s['src']) if s['a'] - 0.02 <= (w[0] + w[1]) / 2 < min(s['b'], s.get('cap_hasta', 99))]
        cur = []
        for i, w in enumerate(ws):
            tx = w[2]
            cur.append(((w[0] - s['a']) / s['sp'] + s['t0'], (w[1] - s['a']) / s['sp'] + s['t0'], tx))
            fin = tx[-1] in '.,:;?!' or len(cur) == s.get('capn', 3) or i == len(ws) - 1
            if fin:
                out.append(dict(ini=cur[0][0], fin=cur[-1][1], ws=cur, y=s.get('cap_y', 1400)))
                cur = []
    for a, b in zip(out, out[1:]):
        a['fin'] = min(a['fin'] + 0.12, b['ini'])
    return out


GR = grupos()


def dibujar_sub(l, tg):
    for g in GR:
        if g['ini'] <= tg < g['fin'] + 0.05:
            act = 0
            for i, w in enumerate(g['ws']):
                if tg >= w[0]:
                    act = i
            pals = []
            for w in g['ws']:
                limpio = w[2].lower().strip('.,:;?!¿¡')
                pals.append((w[2], RESALTE.get(limpio)))
            p.subtitulo(l, pals, act, g['y'], (tg - g['ini']) / 0.12)
            return


FONDOS = {}


def cuadro_seg(s, lect, pip_lect, n, seed):
    ts = n / FPS
    im = lect.siguiente()
    tr = ts / max(s['dur'], 0.01)
    z0, z1 = s.get('z', (1.02, 1.08))
    z = z0 + (z1 - z0) * tr
    fx, fy = s.get('f', (0.5, 0.42))
    # golpe de zoom al entrar
    if s.get('snap'):
        z *= 1 + 0.22 * max(0, 1 - ts / 0.18) ** 2
    dx = dy = 0
    if s.get('shake') and ts < 0.3:
        am = s['shake'] * (1 - ts / 0.3)
        dx, dy = am * np.sin(ts * 91), am * np.cos(ts * 73)
    im = m.encuadre(im, z, fx, fy, dx, dy)
    if s.get('nitido', True):
        im = m.nitidez(im)
    im = m.grano_telefono(im, seed, s.get('grano', 3.0))
    if s.get('rec'):
        a = s['rec'] if ts < s['dur'] - 0.25 else s['rec'] * max(0, (s['dur'] - ts) / 0.25)
        im = m.recuerdo(im, a)
    # transición de entrada
    tr_in = s.get('tr')
    if tr_in == 'flash' and ts < 0.14:
        im = m.destello(im, 1 - ts / 0.14)
    elif tr_in == 'whip' and ts < 0.13:
        im = m.desenfoque_vertical(im, 260 * (1 - ts / 0.13))
    elif tr_in == 'zoom' and ts < 0.16:
        im = m.desenfoque_zoom(im, 0.28 * (1 - ts / 0.16))
    elif tr_in == 'rgb' and ts < 0.2:
        im = m.separar_rgb(im, 26 * (1 - ts / 0.2))
    elif tr_in == 'recuerdo' and ts < 0.32:
        k = 1 - ts / 0.32
        im = m.desenfoque_zoom(im, 0.3 * k)
        im = m.separar_rgb(im, 22 * k)
        im = m.destello(im, k * 0.85)
    # salida con barrido
    if s.get('tr_out') == 'zoom' and s['dur'] - ts < 0.12:
        im = m.desenfoque_zoom(im, 0.25 * (1 - (s['dur'] - ts) / 0.12))
    l = im.convert('RGBA')
    if pip_lect is not None:
        pipi = pip_lect.siguiente()
        pip(l, pipi, ts, s)
    return l


_mc = {}


def pip(l, im, ts, s):
    """Ventana redonda con la presentadora hablando mientras se ve la animación."""
    d = 300
    if 'm' not in _mc:
        S = 3
        ma = Image.new('L', (d * S, d * S), 0)
        ImageDraw.Draw(ma).ellipse((0, 0, d * S - 1, d * S - 1), fill=255)
        _mc['m'] = ma.resize((d, d), Image.LANCZOS)
        an = Image.new('RGBA', (d + 16, d + 16), (0, 0, 0, 0))
        S2 = Image.new('RGBA', ((d + 16) * 3, (d + 16) * 3), (0, 0, 0, 0))
        ImageDraw.Draw(S2).ellipse((0, 0, (d + 16) * 3 - 1, (d + 16) * 3 - 1), fill=p.MENTA + (255,))
        _mc['aro'] = S2.resize((d + 16, d + 16), Image.LANCZOS)
    fx, fy, zz = s.get('pip_f', (0.5, 0.22, 0.56))
    cw = int(W * zz)
    x0 = int(min(max(0, W * fx - cw / 2), W - cw))
    y0 = int(min(max(0, H * fy - cw / 2), H - cw))
    c = im.crop((x0, y0, x0 + cw, y0 + cw)).resize((d, d), Image.BICUBIC).convert('RGBA')
    c.putalpha(_mc['m'])
    e = p.ease_back(min(1, ts / 0.25))
    cx, cy = s.get('pip_xy', (870, 440))
    if e > 0.02:
        p.pegar_centro(l, _mc['aro'], cx, cy, e)
        p.pegar_centro(l, c, cx, cy, e)


def render(rango=None):
    sal = None if rango else m.Salida(BD / 'video_mudo.mp4')
    idx = 0
    guardados = []
    for s in SEG:
        nf = round((s['t0'] + s['dur']) * FPS) - round(s['t0'] * FPS)
        s['nf'] = nf
        if rango and (s['t0'] + nf / FPS < rango[0] or s['t0'] > rango[1]):
            idx += nf
            continue
        vis = s.get('vis')
        if vis:
            lect = m.Lector(CL / vis['file'], vis.get('ini', 0), nf / FPS, vis.get('vel', 1.0) * s['sp'])
            pl = m.Lector(CL / f"{s['src']}.mp4", s['a'], nf / FPS, s['sp']) if s.get('pip') else None
        else:
            lect = m.Lector(CL / f"{s['src']}.mp4", s['a'], nf / FPS, s['sp'])
            pl = None
        for n in range(nf):
            tg = s['t0'] + n / FPS
            l = cuadro_seg(s, lect, pl, n, idx)
            if s.get('over'):
                s['over'](l, n / FPS * s['sp'], s)
            dibujar_sub(l, tg)
            if not s.get('sin_logo'):
                l.alpha_composite(p.logo(230), (42, 292))
            if rango:
                if rango[0] <= tg <= rango[1] and (idx % rango[2] == 0):
                    guardados.append((tg, l.convert('RGB').resize((270, 480))))
            else:
                sal.poner(l)
            idx += 1
        lect.cerrar()
        if pl:
            pl.cerrar()
    if rango:
        filas = [guardados[i:i + 10] for i in range(0, len(guardados), 10)]
        hoja = Image.new('RGB', (280 * 10, 490 * len(filas)), 'white')
        for j, f in enumerate(filas):
            for i, (tg, im) in enumerate(f):
                ImageDraw.Draw(im).text((6, 6), f'{tg:.2f}', fill='yellow')
                hoja.paste(im, (i * 280, j * 490))
        hoja.save(BD / 'revision.jpg', quality=88)
        print('hoja', len(guardados))
    else:
        sal.cerrar()
        print('cuadros', sal.n, 'duracion', sal.n / FPS)


def mezclar():
    n = int(TOTAL * SR) + SR
    voz, sfx = np.zeros(n, np.float32), np.zeros(n, np.float32)
    cache = {}
    for s in SEG:
        if s['src'] not in cache:
            cache[s['src']] = m.audio_veloz(CL / f"{s['src']}.mp4", s['sp'], BD)
        a = cache[s['src']][int(s['a'] / s['sp'] * SR):int(s['b'] / s['sp'] * SR)].copy()
        f = int(0.006 * SR)
        if len(a) > 2 * f:
            a[:f] *= np.linspace(0, 1, f)
            a[-f:] *= np.linspace(1, 0, f)
        vol = s.get('gan', 1.0)
        # iguala volumen entre escenas
        m.poner(voz, a, s['t0'], vol)
    # normaliza por escena para que no salte el volumen
    for src in cache:
        bloques = [s for s in SEG if s['src'] == src]
        d = m.rms_db(np.concatenate([voz[int(s['t0'] * SR):int((s['t0'] + s['dur']) * SR)] for s in bloques]))
        g = 10 ** ((-17.5 - d) / 20)
        for s in bloques:
            voz[int(s['t0'] * SR):int((s['t0'] + s['dur']) * SR)] *= g
    voz = m.compresor(voz, 0.16, 2.5)
    for nom, tt, vol in EVENTOS_SFX(SEG):
        x = m.leer_audio(SF / f'{nom}.mp3')
        x = m.normalizar(x, -18)
        m.poner(sfx, x, tt, vol)
    mus = m.leer_audio(SF / 'tonight-hiphop.mp3')
    mus = np.resize(mus, n)
    mus = m.normalizar(mus, -20)
    # baja música cuando ella habla; silencio antes del golpe del recuerdo
    env = np.abs(voz)
    k = int(0.15 * SR)
    env = np.convolve(env, np.ones(k) / k, mode='same')
    duck = np.where(env > 0.012, 0.30, 0.62)
    duck = np.convolve(duck, np.ones(k) / k, mode='same')
    for ini, fin in [(s['t0'] + s['mute'][0], s['t0'] + s['mute'][1]) for s in SEG if s.get('mute')]:
        duck[int(ini * SR):int(fin * SR)] = 0
    mix = voz + sfx + mus * duck
    fin = int(TOTAL * SR)
    mix = mix[:fin]
    mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))
    m.escribir_wav(BD / 'mezcla.wav', mix)


if __name__ == '__main__':
    print('duración', round(TOTAL, 2))
    if len(sys.argv) > 2:
        render((float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 6))
    else:
        render()
        mezclar()
        m.unir(BD / 'video_mudo.mp4', BD / 'mezcla.wav', BD / os.environ.get('SALIDA', 'final.mp4'))
        print('listo', BD / 'final.mp4')
