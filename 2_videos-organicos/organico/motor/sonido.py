"""Música y efectos hechos con matemáticas (sin sonidos ajenos) y mezcla final con la voz.
  python sonido.py <id>      rehace el sonido y une con la imagen
Cada video elige un estilo de música distinto en su escena (musica.estilo)."""
import json, pathlib, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 48000
AQUI = pathlib.Path(__file__).resolve().parent
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def eje(d): return np.arange(int(d * SR)) / SR
def filtro(x, tipo, f, orden=2): return sosfilt(butter(orden, np.array(f) / (SR / 2), tipo, output="sos"), x)
def ruido(n, r): return r.standard_normal(n)
def poner(pista, x, t, vol=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= pista.shape[0]: return
    x = x[: pista.shape[0] - i]
    pista[i:i + len(x), 0] += x * vol * np.cos((pan + 1) * np.pi / 4) * 1.414
    pista[i:i + len(x), 1] += x * vol * np.sin((pan + 1) * np.pi / 4) * 1.414
def suavizar(x, a=0.004, s=0.02):
    n, m = int(a * SR), int(s * SR); x = x.copy()
    x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x


# ---------- instrumentos ----------
def kalimba(m, d=1.4):
    t = eje(d); f = hz(m)
    return suavizar((np.sin(2*np.pi*f*t) * np.exp(-t*3.4) + .28*np.sin(2*np.pi*f*5.4*t) * np.exp(-t*16) + .12*np.sin(2*np.pi*f*2*t) * np.exp(-t*7)), .002) * .5
def celesta(m, d=2.0):
    t = eje(d); f = hz(m)
    return suavizar(np.sin(2*np.pi*f*t + 1.2*np.exp(-t*6)*np.sin(2*np.pi*f*4*t)) * np.exp(-t*2.6), .002) * .4
def marimba(m, d=.9):
    t = eje(d); f = hz(m)
    return suavizar(np.sin(2*np.pi*f*t)*np.exp(-t*6.5) + .35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*20) + .08*np.sin(2*np.pi*f*9.6*t)*np.exp(-t*45), .002) * .55
def cuerda(m, d=1.2, brillo=.5, r=None, seda=.996):
    r = r or np.random.default_rng(1); f = hz(m); p = SR / f; n = int(p); N = int(d * SR)
    q = np.arange(n) / n; buf = np.interp(q, [0, .27, 1], [0, 1, 0]) - .5; z = filtro(ruido(n + 8, r), "low", min(20000, 1800 + brillo * 9000), 1)[8:]; buf = buf + z / (np.abs(z).max() + 1e-9) * .22; buf -= buf.mean()
    # Karplus-Strong por vueltas completas (rápido)
    out = np.empty(N + n); out[:n] = buf; ant = buf
    for i in range(n, N, n):
        ant = seda * (.5 + brillo * .3) * ant + seda * (.5 - brillo * .3) * np.roll(ant, 1); out[i:i + n] = ant[: len(out[i:i + n])]
    x = out[:N] * np.exp(-eje(d) * 1.4)[:N]
    k = f / (SR / (n + .5 - brillo * .3)); idx = np.arange(int(N / k) - 2) * k  # afina el redondeo del periodo
    return suavizar(np.interp(idx, np.arange(N), x), .001) * .5
def piano(m, d=2.2, fuerza=.6):
    t = eje(d); f = hz(m); x = np.zeros(len(t))
    for k in range(1, 9):
        fk = f*k*np.sqrt(1 + .0004*k*k)
        if fk < 9000: x += np.sin(2*np.pi*fk*t + k) * np.exp(-t*(1.1 + .55*k + f/900)) / k ** (2.1 - fuerza)
    golpe = filtro(ruido(len(t), np.random.default_rng(int(m))), "low", 900) * np.exp(-t*70) * .12
    return suavizar(x + golpe, .003, .12) * .45
def bajo(m, d=.5):
    t = eje(d); f = hz(m); return suavizar((np.sin(2*np.pi*f*t) + .25*np.sin(4*np.pi*f*t) + .08*np.sin(6*np.pi*f*t)) * np.exp(-t*3), .006, .04) * .6
def colchon(ms, d, r, corte=1100):
    t = eje(d); x = np.zeros(len(t))
    for m in ms:
        for c in (-.07, 0, .08):
            f = hz(m + c); fase = r.random()
            x += sum(np.sin(2*np.pi*(f*k*t + fase*k)) / k ** 1.5 for k in range(1, 6))
    x = filtro(x, "low", corte) / (len(ms) * 3); e = np.minimum(1, t / (d*.3)) * np.minimum(1, (d - t) / (d*.3)); return x * e * .5
def siku(m, d, r):
    t = eje(d); f = hz(m); vib = 1 + .004 * np.sin(2*np.pi*5.2*t) * np.minimum(1, t*3)
    ph = 2*np.pi*np.cumsum(f*vib)/SR; soplo = filtro(ruido(len(t), r), "band", [f*.9, min(f*2.4, 15000)]) * .22
    e = np.minimum(1, t/.05) * np.minimum(1, (d - t)/.09); ataque = 1 + 1.5*np.exp(-t*28)
    return (np.sin(ph) + .1*np.sin(3*ph) + .18*np.sin(2*ph) + soplo*ataque) * e * .36
def bombo(f=62, d=.5, r=None, parche=.25):
    t = eje(d); x = np.sin(2*np.pi*np.cumsum(f*(1 + 1.1*np.exp(-t*32)))/SR) * np.exp(-t*8)
    if r is not None: x += filtro(ruido(len(t), r), "low", 900) * np.exp(-t*40) * parche
    return suavizar(x, .001) * .9
def seda(d, r, f=(6000, 12000), caida=60):
    t = eje(d); return filtro(ruido(len(t), r), "band", f) * np.exp(-t*caida) * .3
def palma(r):
    x = np.zeros(int(.16*SR))
    for k in (0, .011, .021): b = seda(.12, r, (900, 3200), 45); i = int(k*SR); x[i:i+len(b)] += b[:len(x)-i]
    return x * 1.5
def chasquido(r): t = eje(.09); return (filtro(ruido(len(t), r), "band", [1700, 4200]) * np.exp(-t*70) + .5*np.sin(2*np.pi*2300*t)*np.exp(-t*90)) * .55


# ---------- efectos ----------
def barrido(d, a, b, r, forma=2.0):
    n = int(d*SR); t = np.linspace(0, 1, n); x = ruido(n, r); y = np.zeros(n); B = 24; L = n // B + 1
    for i in range(B):
        f = a * (b/a) ** (i/(B-1)); s = slice(i*L, min(n, (i+1)*L)); z = filtro(x, "band", [f*.7, min(f*1.4, 20000)], 1)
        y += z * np.clip(1 - np.abs(t*(B-1) - i), 0, 1)
    return y * np.sin(np.pi*t**(1/forma)) ** 2 * .5

def efecto(tipo, r, n=0):
    n = n or 0
    if tipo == "vaso":
        t = eje(.9); x = sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f, a, k in ((1830, .5, 9), (3270, .35, 13), (5120, .2, 20), (7400, .1, 30)))
        g = np.sin(2*np.pi*np.cumsum(420 + 260*np.sin(2*np.pi*9*t))/SR)*np.exp(-((t-.16)/.07)**2)*.3
        return suavizar(x + g, .001) * .55 + bombo(150, .9, r) * .5
    if tipo == "pop": t = eje(.16); return suavizar(np.sin(2*np.pi*np.cumsum(340 + 900*np.minimum(1, t/.07))/SR)*np.exp(-t*24), .002) * .7
    if tipo == "pato": t = eje(.26); f = 520 + 240*np.sin(np.pi*np.minimum(1, t/.2)); s = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)); return suavizar(filtro(s, "band", [800, 3600])*np.sin(np.pi*np.minimum(1, t/.24))**.6, .004) * .35
    if tipo == "pagina": return np.concatenate([barrido(.18, 1500, 6000, r), barrido(.12, 5000, 2200, r)*.7]) * 1.4
    if tipo == "aire": return barrido(.55, 300, 3800, r) * 1.5
    if tipo == "tarjeta": t = eje(.2); return suavizar(filtro(ruido(len(t), r), "band", [500, 3000])*np.exp(-t*45)*.8 + np.sin(2*np.pi*210*t)*np.exp(-t*32)*.6, .001)
    if tipo == "sello": x = bombo(95, .35, r, .9); t = eje(.35); return x + suavizar(filtro(ruido(len(t), r), "band", [900, 2600])*np.exp(-t*55)*.5, .001)
    if tipo == "salto": t = eje(.24); return suavizar(np.sin(2*np.pi*np.cumsum(260 + 420*t/.24)/SR)*np.sin(np.pi*t/.24), .004) * .35
    if tipo == "caja": x = bombo(120, .4, r, .8); y = efecto("tarjeta", r); x[:len(y)] += y; return x
    if tipo == "paso": return bombo(180, .14, r, .7) * .8
    if tipo == "campana": return celesta(79 + n, 1.6) + .5*np.pad(celesta(86 + n, 1.5), (int(.1*SR), 0))[:int(1.6*SR)]
    if tipo == "marcador":
        d = n or 1.0; t = eje(d); m = .35 + .65*np.abs(np.sin(2*np.pi*4.3*t)); return suavizar(filtro(ruido(len(t), r), "band", [2300, 5200])*m*.16 + np.sin(2*np.pi*np.cumsum(2500 + 500*np.sin(2*np.pi*4.3*t))/SR)*.012*m, .02, .06)
    if tipo == "lapiz":
        d = n or 1.0; t = eje(d); m = .25 + .75*np.abs(np.sin(2*np.pi*3.1*t))**.7; return suavizar(filtro(ruido(len(t), r), "band", [1800, 8000])*m*.2, .02, .08)
    if tipo == "tic": t = eje(.05); return suavizar((np.sin(2*np.pi*2900*t) + .6*np.sin(2*np.pi*4700*t))*np.exp(-t*120), .0005) * .5
    if tipo == "tac": t = eje(.06); return suavizar((np.sin(2*np.pi*2100*t) + .6*np.sin(2*np.pi*3500*t))*np.exp(-t*110), .0005) * .5
    if tipo == "interruptor": a = efecto("tac", r); b = efecto("tic", r)*.7; x = np.zeros(int(.16*SR)); x[:len(a)] += a; i = int(.05*SR); x[i:i+len(b)] += b; return x*1.6 + bombo(140, .16, r)*.4
    if tipo == "apagon": t = eje(.7); return suavizar(np.sin(2*np.pi*np.cumsum(520*np.exp(-t*3.6))/SR)*np.exp(-t*3), .004, .1) * .5
    if tipo == "estrellas":
        x = np.zeros(int(2.4*SR))
        for k in range(16): c = celesta(84 + int(r.choice([0, 2, 4, 7, 9, 12, 14, 16])), 1.1)*.3*r.uniform(.4, 1); i = int((k*.075 + r.uniform(0, .04))*SR); x[i:i+len(c)] += c[:len(x)-i]
        return x
    if tipo == "impacto": t = eje(1.6); return suavizar(np.sin(2*np.pi*np.cumsum(38 + 50*np.exp(-t*9))/SR)*np.exp(-t*2.6), .002, .2) * .9
    if tipo == "borrar": t = eje(n or .8); d = len(t)/SR; return suavizar(filtro(ruido(len(t), r), "band", [3500, 9000])*np.sin(np.pi*t/d)*.25, .03, .1) + suavizar(np.sin(2*np.pi*np.cumsum(1500 - 700*t/d)/SR)*np.sin(np.pi*t/d)*.04, .03, .1)
    if tipo == "motor": d = n or 1.6; t = eje(d); f = 58 + 16*np.sin(np.pi*t/d); s = 2*((np.cumsum(f)/SR) % 1) - 1; return suavizar(filtro(s, "low", 380)*np.sin(np.pi*t/d)**.7, .05, .2) * .34
    if tipo == "bocina": t = eje(.34); g = ((t < .12) | (t > .17)); s = np.sign(np.sin(2*np.pi*440*t)) + np.sign(np.sin(2*np.pi*554*t)); return suavizar(filtro(s*g, "low", 1900), .004) * .12
    if tipo == "puerta":
        x = np.zeros(int(.7*SR))
        for k in (0, .17, .34): b = bombo(165, .22, r, .9); i = int(k*SR); x[i:i+len(b)] += b[:len(x)-i]
        return x * .9
    if tipo == "timbre": x = np.zeros(int(1.9*SR)); a = celesta(76, 1.4); b = celesta(72, 1.5); x[:len(a)] += a; i = int(.36*SR); x[i:i+len(b)] += b[:len(x)-i]; return x * 1.2
    if tipo == "frasco": t = eje(.5); return bombo(130, .5, r, .5) + suavizar(sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f, a, k in ((890, .3, 22), (1420, .2, 28), (2350, .12, 36))), .001)
    if tipo == "gomita": t = eje(.2); return suavizar(np.sin(2*np.pi*np.cumsum(260 + 180*np.sin(2*np.pi*11*t)*np.exp(-t*12))/SR)*np.exp(-t*17), .003) * .6
    if tipo == "disco": x = np.concatenate([efecto("tic", r), np.zeros(int(.05*SR)), efecto("tac", r)]); return x + .5*np.pad(barrido(.08, 800, 2500, r), (0, max(0, len(x) - int(.08*SR))))[:len(x)]
    raise SystemExit(f"efecto desconocido: {tipo}")


# ---------- música (cada estilo es otro mundo sonoro) ----------
def musica(M, dura):
    r = np.random.default_rng(M.get("semilla", 1)); p = np.zeros((int(dura*SR), 2)); T = M["tono"]; N = 60 / M["bpm"]; est = M["estilo"]
    tot = int(dura / N) + 2; compas = lambda b, prog: prog[(b // 4) % len(prog)]
    if est == "cuna":        # caja de música traviesa, de puntillas
        prog = [(0, 4, 7), (9, 12, 16), (5, 9, 12), (7, 11, 14)]; mel = [16, 12, 14, 7, 9, 12, None, 7, 12, 14, 16, 19, 14, None, 11, 7]
        for b in range(tot):
            a = compas(b, prog); poner(p, cuerda(T - 12 + a[0] if b % 2 == 0 else T + a[1] - 12, .5, .25, r), b*N, .8)
            if b % 2: poner(p, cuerda(T + a[2] - 12, .35, .3, r), b*N, .5, .3)
            m = mel[b % 16]
            if m is not None: poner(p, celesta(T + 12 + m, 1.2), b*N, .42, -.25)
            if b % 4 == 3: poner(p, celesta(T + 12 + a[2], .8), (b + .5)*N, .25, .4)
            poner(p, seda(.05, r), (b + .5)*N, .25, .2)
    elif est == "reloj":     # tictac y bajo que camina
        prog = [(0, 3, 7), (8, 12, 15), (3, 7, 10), (10, 14, 17)]
        for b in range(tot):
            a = compas(b, prog); poner(p, efecto("tic" if b % 2 == 0 else "tac", r), b*N, .3, .15)
            poner(p, bajo(T - 24 + a[[0, 0, 2, 1][b % 4]], .4), b*N, .8)
            for k, q in enumerate((a[0], a[1], a[2], a[1] + 12)): poner(p, marimba(T + q, .5), (b + k/4)*N, .22 if k else .32, -.35 + k*.23)
            if b % 4 == 2: poner(p, chasquido(r), b*N, .45)
    elif est == "espacio":   # colchón y arpegio de cristal
        prog = [(0, 7, 14, 16), (5, 12, 16, 19), (9, 12, 16, 23), (7, 14, 17, 21)]
        for c in range(tot // 4 + 1): poner(p, colchon([T - 12 + q for q in compas(c*4, prog)], 4*N + 1.2, r, 900), c*4*N - .3 if c else 0, 1.1); poner(p, bajo(T - 24 + compas(c*4, prog)[0], 4*N), c*4*N, .6)
        for b in range(tot*2):
            a = compas(b//2, prog); poner(p, celesta(T + 12 + a[(b*3) % 4] + (12 if b % 7 == 3 else 0), 1.6), b*N/2, .28, np.sin(b*1.3)*.7)
    elif est == "madera":    # marimba soleada de escritorio
        prog = [(0, 4, 7), (5, 9, 12), (0, 4, 7), (7, 11, 14)]; rit = [0, None, 1, 2, None, 1, 2, 0]
        for b in range(tot*2):
            a = compas(b//2, prog); q = rit[b % 8]
            if q is not None: poner(p, marimba(T + 12 + a[q], .7), b*N/2, .5, -.2)
            if b % 4 == 0: poner(p, bajo(T - 12 + a[0], .5), b*N/2, .75)
            if b % 4 == 2: poner(p, palma(r), b*N/2, .32, .1)
            poner(p, seda(.05, r), b*N/2, .2 if b % 2 else .1, .35)
            if b % 16 in (6, 7, 14): poner(p, kalimba(T + 24 + a[(b//2) % 3]), b*N/2, .35, .4)
    elif est == "limpio":    # estudio: pulso redondo y seguro
        prog = [(0, 4, 7, 11), (9, 12, 16, 19), (5, 9, 12, 16), (7, 11, 14, 17)]
        for b in range(tot):
            a = compas(b, prog); poner(p, bombo(56, .3, None), b*N, .5)
            if b % 2: poner(p, chasquido(r), b*N, .35)
            if b % 4 == 0: poner(p, colchon([T + q for q in a], 4*N, r, 1500), b*N, .7)
            for k in (.5, .75): poner(p, kalimba(T + 12 + a[(b + int(k*4)) % 4], .8), (b + k)*N, .4, .3 if k > .6 else -.3)
            poner(p, bajo(T - 24 + a[0], .3), (b + (.5 if b % 4 == 3 else 0))*N, .7)
    elif est == "juego":     # cuerdas saltarinas tipo ukelele
        prog = [(0, 4, 7, 12), (7, 11, 14, 19), (9, 12, 16, 21), (5, 9, 12, 17)]; ras = [1, 0, 1, 1, 0, 1, 1, 1]
        for b in range(tot*2):
            a = compas(b//2, prog)
            if ras[b % 8]:
                for k, q in enumerate(a if b % 2 == 0 else a[::-1]): poner(p, cuerda(T + q, .45, .45, r, .994), b*N/2 + k*.011, .3, -.2 + k*.1)
            if b % 4 == 0: poner(p, bombo(70, .3, r), b*N/2, .5)
            if b % 4 == 2: poner(p, palma(r), b*N/2, .3)
            if b % 16 in (3, 5, 6, 11, 13): poner(p, marimba(T + 24 + a[(b*5) % 4], .5), b*N/2, .35, .4)
    elif est == "andes":     # charango, bombo y zampoña
        prog = [(0, 3, 7, 12), (3, 7, 10, 15), (10, 14, 17, 22), (0, 3, 7, 12)]; mel = [(12, 1), (15, .5), (14, .5), (12, 1), (10, 1), (7, 1.5), (10, .5), (12, 2), (15, 1), (17, .5), (15, .5), (14, 1), (10, 1), (12, 3), (None, 1)]
        for b in range(tot):
            a = compas(b, prog)
            for k in ((0, .5, .75) if b % 2 == 0 else (0, .25, .5, .75)):
                for i, q in enumerate(a): poner(p, cuerda(T + 12 + q, .32, .6, r, .993), (b + k)*N + i*.008, .19, .25)
            if b % 2 == 0: poner(p, bombo(58, .6, r, .5), b*N, .8); 
            if b % 4 == 3: poner(p, bombo(74, .35, r, .5), (b + .5)*N, .45)
            poner(p, bajo(T - 12 + a[0], .4), b*N, .4)
        b = 0
        while b*N < dura:
            for m, d in mel:
                if m is not None and b*N < dura: poner(p, siku(T + 12 + m, d*N*.95, r), b*N, .42, -.25)
                b += d
    elif est == "piano":     # piano solo, íntimo, que crece
        prog = [(0, 7, 12, 16), (-3, 4, 12, 16), (-7, 5, 9, 12), (-5, 2, 11, 14)]; mel = [19, None, 16, None, 14, 16, 12, None, 12, None, 14, 16, 14, None, 11, None]; orden = [0, 1, 2, 3, 2, 1, 2, 3]
        for b in range(tot*2):
            a = compas(b//2, prog); sube = min(1, .55 + b/(tot*2)*.6)
            poner(p, piano(T - 12 + a[orden[b % 8]] + (12 if orden[b % 8] else 0), 1.8, .35), b*N/2, .42*sube, -.3 + .1*orden[b % 8])
            if b % 8 == 0: poner(p, piano(T - 24 + a[0], 3.4, .4), b*N/2, .6*sube, -.2)
            m = mel[(b//2) % 16] if b % 2 == 0 and b >= 8 else None
            if m is not None: poner(p, piano(T + 12 + m, 2.4, .5), b*N/2, .62*sube, .25)
            if b % 8 == 0 and b >= 16: poner(p, colchon([T + q for q in a[1:]], 4*N + .8, r, 800), b*N/2, .8*sube)
    elif est == "misterio":  # de puntillas en la oscuridad, y luego se abre
        prog = [(0, 3, 7), (0, 3, 8), (-2, 2, 5), (-1, 2, 5)]; luz = M.get("luz", 1e9); claro = [(0, 4, 7), (5, 9, 12), (9, 12, 16), (7, 11, 14)]
        for b in range(tot*2):
            t0 = b*N/2; feliz = t0 >= luz; a = compas(b//2, claro if feliz else prog); q = [0, 1, 2, 1][b % 4]
            poner(p, cuerda(T - (0 if feliz else 12) + a[q], .28 if not feliz else .7, .3, r, .985 if not feliz else .995), t0, .5, -.2 + q*.2)
            if b % 8 == 0: poner(p, bajo(T - 24 + a[0], 1.2), t0, .9)
            if feliz: poner(p, celesta(T + 24 + a[(b*2 + b//4) % 3], 1.8), t0, .34, np.sin(b)*.7)
            if feliz and b % 8 == 0: poner(p, colchon([T + k for k in a], 4*N + .6, r, 1300), t0, .9)
            if not feliz and b % 8 == 5: poner(p, celesta(T + 12 + a[2] + 1, 1.4), t0, .28, .5)
    elif est == "pop":       # palmas, bombo a tierra y punteo brillante
        prog = [(0, 4, 7, 12), (9, 12, 16, 21), (5, 9, 12, 17), (7, 11, 14, 19)]; pun = [0, 2, 3, 2, 1, 2, 3, 1]
        for b in range(tot):
            a = compas(b, prog); poner(p, bombo(54, .32, r), b*N, .85)
            if b % 2: poner(p, palma(r), b*N, .42, .05); poner(p, chasquido(r), b*N, .3)
            poner(p, seda(.06, r), (b + .5)*N, .35, .3); poner(p, seda(.04, r), (b + .25)*N, .14, -.3); poner(p, seda(.04, r), (b + .75)*N, .14, -.3)
            for k in (0, .5) if b % 4 != 3 else (0, .5, .75): poner(p, bajo(T - 24 + a[0] + (12 if k == .5 else 0), .3), (b + k)*N, .8)
            for k in range(2): poner(p, cuerda(T + 12 + a[pun[(b*2 + k) % 8]], .5, .7, r, .994), (b + k/2)*N, .42, -.35 + .5*k)
            if b % 8 >= 4: poner(p, marimba(T + 24 + a[(b*3) % 4], .5), (b + .5)*N, .35, .4)
    elif est == "tarde":     # hip hop suave de tarde: piano eléctrico, caja y polvo
        prog = [(0, 4, 7, 11, 14), (9, 12, 16, 19, 23), (2, 5, 9, 12, 16), (7, 11, 14, 17, 21)]
        for b in range(tot):
            a = compas(b, prog)
            if b % 4 == 0:
                for i, q in enumerate(a): poner(p, celesta(T - 12 + q, 2.8), b*N + i*.018, .42, -.3 + i*.15)
            if b % 4 == 2:
                for i, q in enumerate(a[1:4]): poner(p, celesta(T - 12 + q, 1.4), (b + .5)*N + i*.012, .3, .2)
            if b % 4 in (0, 2): poner(p, bombo(52, .34, r), (b + (.5 if b % 4 == 2 else 0))*N, .9)
            if b % 2: poner(p, chasquido(r), b*N, .6)
            for k in (0, .56): poner(p, seda(.045, r), (b + k)*N, .22 if k else .34, .25)
            poner(p, bajo(T - 24 + a[0], .7), b*N, .8 if b % 4 == 0 else .35)
            if b % 8 in (5, 6): poner(p, kalimba(T + 12 + a[(b*2) % 5], 1.2), (b + .5)*N, .4, .4)
        p += np.stack([filtro(ruido(len(p), r), "band", [1500, 6000]) for _ in (0, 1)], 1) * .006
    # sala: un poco de eco
    t = eje(1.3); cola = np.stack([ruido(len(t), r)*np.exp(-t*4.6), ruido(len(t), r)*np.exp(-t*4.6)], 1); cola = np.stack([filtro(cola[:, i], "band", [250, 6000]) for i in (0, 1)], 1); cola /= np.sqrt((cola**2).sum(0))
    p += np.stack([fftconvolve(p[:, i], cola[:, i])[:len(p)] for i in (0, 1)], 1) * {"espacio": .5, "piano": .42, "misterio": .4}.get(est, .22)
    f = int(.9*SR); p[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    return p / (np.sqrt((p**2).mean()) + 1e-9)


def leer_voz(ruta):
    sr, v = wavfile.read(ruta); v = v.astype(np.float64) / (32768 if v.dtype == np.int16 else 1)
    if v.ndim > 1: v = v.mean(1)
    if sr != SR: v = np.interp(np.arange(int(len(v)*SR/sr))*sr/SR, np.arange(len(v)), v)
    return v

def pista_sonido(carpeta):
    info = json.loads((carpeta / "sonidos.json").read_text(encoding="utf-8")); dura = round(info["dura"]*30)/30; n = int(dura*SR)
    v = leer_voz(carpeta / "voz.wav"); v = np.pad(v, (0, max(0, n - len(v))))[:n]; v = filtro(v, "high", 75)
    hablado = np.abs(v) > .02; v = v / (np.sqrt((v[hablado]**2).mean()) + 1e-9) * .16
    env = filtro(np.abs(v), "low", 5, 1); env = np.clip(env / .07, 0, 1)
    m = musica(info["musica"], dura)[:n] * .040 * info["musica"].get("vol", 1) * (1 - .45*env[:, None])
    e = np.zeros((n, 2)); r = np.random.default_rng(5)
    for s in info["sonidos"]:
        x = efecto(s["tipo"], r, s.get("n") or 0); poner(e, x / (np.abs(x).max() + 1e-9), max(0, s["t"]), .17 * (s.get("vol") or 1), s.get("pan") or 0)
    for q in info.get("ambiente", []):  # sonido real grabado en el clip
        x = leer_voz(AQUI / "material" / "clips" / f"{q['clip']}.wav")[int(q.get("de", 0)*SR):][: int((q["b"] - q["a"])*SR)]; x = filtro(x, "high", 120)
        poner(e, suavizar(x / (np.sqrt((x**2).mean()) + 1e-9), .03, .12), q["a"], .045 * q.get("vol", 1))
    x = v[:, None] + m + e; x = np.tanh(x * 1.15) / 1.15
    wavfile.write(carpeta / "mezcla.wav", SR, (np.clip(x, -1, 1)*32767).astype(np.int16)); return dura

def mezclar(carpeta):
    dura = pista_sonido(carpeta); f = "loudnorm=I=-15:TP=-1.5:LRA=11"
    med = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(carpeta / "mezcla.wav"), "-af", f + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    j = json.loads(med[med.rindex("{"):med.rindex("}") + 1])
    f += f":measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
    sal = carpeta / f"{carpeta.name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(carpeta / "imagen.mp4"), "-i", str(carpeta / "mezcla.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{dura}", "-movflags", "+faststart", str(sal)], check=True)
    print(sal, f"{dura:.2f} s")


if __name__ == "__main__":
    mezclar(AQUI / "salida" / sys.argv[1])
