# Arma el video UGC "5 frascos → 1" (10 oct) sobre el clip de Buzzy clips/frascos.mp4, con las piezas del editor del
# colágeno (buzzy-v2/editar_buzzy.py y editor.py). Qué hace:
#   - voz: hasta el barrido de los frascos (8.5 s) queda la voz original de ella. Desde ahí Seedance dijo "uno solgo" y
#     "Novecas" (Whisper sin pista, 2 modelos, 4 pasadas): ese tramo lleva voz nueva de Edge (es-EC) con música y efectos
#     propios. La última frase ("pagas al recibir") cae sobre la pantalla final.
#   - gancho: en el primer cuadro (0–0.7 s) se acerca la cámara a la cara y la uña arrancada, para que no se vean los
#     nudillos doblados (un solo dedo levantado se podía leer como una seña grosera).
#   - toma de cerca de la uña (2.92–3.96 s): en el clip de Buzzy la uña quedaba entera y lo que se abría era la piel
#     del dedo, como una herida (lo vio el usuario). Se reemplaza por la uña que se quiebra en el anillo de una lata, del
#     clip buzzy-v2/clips/unas-gancho-v2.mp4 (ahí sí se parte la uña y salta el pedazo).
#   - los otros 5 frascos: la IA les escribió letras inventadas; se suaviza la fila de atrás como si estuviera fuera de foco.
#   - subtítulos, texto del gancho, logo, fila de precios con 3 x $40 resaltado y pantalla final "5 tipos en 1 cápsula".
# Costo: US$ 0. Uso: python anuncios/colageno/buzzy-v3/editar_v3.py [prueba]   ("prueba" solo saca cuadros de revisión)
import json, subprocess, sys, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'buzzy-v2'))
import editar_buzzy as eb  # noqa: E402

ed = eb.ed
W, H, FPS, SR, FF = ed.W, ed.H, ed.FPS, ed.SR, ed.FF
CLIP, TMP, OUT = AQUI / 'clips' / 'frascos.mp4', AQUI / 'tmp', AQUI.parent / 'PARA-SUBIR'
# Reemplazo de tomas por cuadros (los dos clips van a 24 fps): (cuadro inicial, cuadro final, otro clip, su cuadro inicial).
LATA = AQUI.parent / 'buzzy-v2' / 'clips' / 'unas-gancho-v2.mp4'
INSERTOS = [(70, 95, LATA, 9)]  # la uña se quiebra en el cuadro 19 de la lata → segundo 3.33 del video
CLIP_IMAGEN = AQUI / 'tmp' / 'frascos-imagen.mp4'  # el clip con los reemplazos (solo imagen; el audio sale de CLIP)
NOMBRE = 'frascos'

DUR = 15.04      # duración del clip de Buzzy
CIERRE = 2.6     # pantalla final
CORTE = 8.50     # hasta aquí va el audio de Buzzy (termina "…cada mañana" y el barrido)
MUSICA_DESDE = 7.98  # el corte al barrido: ahí entra la música
GUION_1 = '¡Otra uña rota… ya no aguanto! Se rompen con todo… y el cabello igual. …y yo tomando cinco frascos distintos cada mañana.'
# Voz nueva: (segundo, texto). "|" = micro pausa ("en [Marca]" de corrido suena "en Ovexa", lección de las gomitas).
# La 2.ª frase arranca en el corte a las cápsulas (10.22 s) para que su subtítulo no quede sobre la etiqueta.
VOZ_NUEVA = [(8.62, 'Ahora es uno solo:'), (10.20, 'cinco tipos de colágeno en una cápsula.'),
             (12.47, 'Pídelo por WhatsApp en | [Marca]: envío gratis, pagas al recibir.')]
T_CTA = 12.47
GANCHO, GANCHO_HASTA = 'A *muchas* nos pasa 😩', 2.6
EMOJIS = {'aguanto': '😩', 'igual': '💔', 'manana': '🙄', 'capsula': '✨', 'gratis': '🚚'}
eb.CORTAS |= {'uno', 'cabello'}  # para que no se partan "Ahora es uno / solo" ni "y el cabello / igual"
eb.CLAVE = {'rota', 'rompen', 'cabello', 'cinco', 'solo', 'colageno', 'capsula', 'whatsapp', 'marca', 'gratis', 'recibir'}
# Cortes del clip (24 fps): 2.92 uña en la lata · 3.96 cepillo · 5.08 los 5 frascos · 6.33 selfie con pastillas ·
# 8.00 barrido · 8.83 nuestro frasco · 10.25 cápsulas · 11.46 toma agua · 13.38 selfie con el frasco.
# En la lata se acerca la cámara a la uña: deja fuera las letras inventadas de abajo y el nudillo de arriba (esa mano
# se ve mayor que la de ella) y le da empuje al quiebre.
REENCUADRES = [(0.0, 0.70, 1.55, 1.45, 0.5, 0.36), (2.917, 3.958, 1.40, 1.48, 0.5, 0.52)]
FUERA_DE_FOCO = [(5.083, 6.333), (8.0, 8.833)]  # tomas donde se leen las etiquetas inventadas de los otros frascos
# Altura del subtítulo según el segundo en que arranca (por defecto 1300), para no tapar las pastillas, la etiqueta,
# las cápsulas ni el logo: 5 frascos → sobre la manga; selfie con pastillas → entre el mentón y la palma; nuestro
# frasco → sobre el cuello negro del frasco; cápsulas → entre el mentón y la palma.
SUB_Y = [(5.07, 6.32, 1420), (6.32, 7.98, 1220), (7.98, 8.60, 1420), (8.60, 10.22, 470), (10.22, 11.43, 1150),
         (T_CTA, 99, 1285)]
SFX = [(0.02, 'crack', 0.45), (3.31, 'crack', 0.75), (7.85, 'whoosh', 0.4), (8.86, 'impact', 0.45), (9.32, 'ding', 0.3),
       (T_CTA, 'pop', 0.4), (DUR - 0.03, 'impact', 0.5), (DUR + 0.15, 'ding', 0.45), (DUR + 0.5, 'pop', 0.45),
       (DUR + 0.7, 'pop', 0.45), (DUR + 0.95, 'pop', 0.45)]


# ---------------------------------------------------------------- audio
def leer_audio(ruta, desde=0.0, dura=None):
    cmd = [FF, '-hide_banner', '-loglevel', 'error', '-ss', f'{desde}']
    cmd += (['-t', f'{dura}'] if dura else []) + ['-i', str(ruta), '-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.int16).astype(np.float64) / 32768


def guardar_wav(ruta, x, sr=SR):
    with wave.open(str(ruta), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def rms_voz(x):
    fuerte = x[np.abs(x) > 0.03]
    return float(np.sqrt(np.mean(fuerte ** 2))) if len(fuerte) else 1e-6


_estado = {}


def preparar():
    """Mezcla de audio completa (clip + pantalla final) y subtítulos ya dibujados."""
    if _estado:
        return _estado
    TMP.mkdir(parents=True, exist_ok=True)
    total = DUR + CIERRE
    n = int(total * SR)
    # 1) Voz original de ella hasta el barrido.
    orig = leer_audio(CLIP, 0, CORTE)
    orig = orig / max(1e-6, np.max(np.abs(orig))) * 0.9
    f = int(0.10 * SR)
    orig[-f:] *= np.linspace(1, 0, f)
    wav1 = TMP / f'{NOMBRE}-p1.wav'
    if not wav1.exists():
        guardar_wav(wav1, orig)
    datos = eb.transcribir(wav1, GUION_1)
    print(f'  Whisper oyó (tramo original): {datos.get("text", "").strip()}')
    pals = eb.palabras_con_tiempo(datos, GUION_1)
    # 2) Voz nueva desde el frasco. Los tiempos por palabra salen de Edge (exactos).
    nueva = np.zeros(n)
    fin_ant = 0.0
    for t0, texto in VOZ_NUEVA:
        t0 = max(t0, fin_ant + 0.10)
        piezas, desde, hueco = [], t0, np.zeros(int(0.07 * SR))
        for trozo in texto.split('|'):
            trozo = trozo.strip()
            audio, tiempos = ed.voz(trozo)
            tokens = trozo.split()
            if len(tokens) != len(tiempos):
                tokens = [w for _, _, w in tiempos]
            pals += [(tok, desde + a, desde + b) for tok, (a, b, _) in zip(tokens, tiempos)]
            piezas += [audio, hueco]
            desde += (len(audio) + len(hueco)) / SR
        a = np.concatenate(piezas[:-1])
        i = int(t0 * SR)
        m = min(len(a), n - i)
        nueva[i:i + m] += a[:m]
        fin_ant = t0 + len(a) / SR
        print(f'  voz nueva {t0:5.2f}-{fin_ant:5.2f}  {texto}')
    assert fin_ant < total - 0.4, f'la voz termina en {fin_ant:.2f} s y el video dura {total:.2f} s'
    nueva *= rms_voz(orig) / rms_voz(nueva)  # mismo volumen de voz en las dos mitades
    voz = np.zeros(n)
    voz[:len(orig)] += orig
    voz += nueva
    # 3) Música desde el barrido (baja mientras hablan) y efectos.
    i0 = int(MUSICA_DESDE * SR)
    mus = ed.musica(total - MUSICA_DESDE + 0.5)[:n - i0]
    mus = mus / max(1e-6, np.max(np.abs(mus)))
    k = int(0.25 * SR)
    hay_voz = np.convolve(np.abs(voz[i0:]) > 0.02, np.ones(k) / k, mode='same') > 0.05
    nivel = np.convolve(np.where(hay_voz, 0.15, 0.30), np.ones(k) / k, mode='same')  # cambios suaves de volumen
    mus *= nivel
    mus[:k] *= np.linspace(0, 1, k)
    mus[-int(0.6 * SR):] *= np.linspace(1, 0, int(0.6 * SR))
    mezcla = voz.copy()
    mezcla[i0:] += mus
    for t0, tipo, vol in SFX:
        s = eb.crack() if tipo == 'crack' else ed.sfx(tipo)
        i = int(t0 * SR)
        m = min(len(s), n - i)
        mezcla[i:i + m] += vol * s[:m]
    mezcla = mezcla / max(1e-6, np.max(np.abs(mezcla))) * 0.92
    # 4) Subtítulos (solo mientras dura el clip: la pantalla final trae su propio texto).
    subs = [(t, a, min(b, DUR), ed.render_caption(t, 88)) for t, a, b in eb.subtitulos(pals, EMOJIS) if a < DUR - 0.6]  # uno que dure menos de 0.6 s parpadea
    (TMP / f'{NOMBRE}-subs.txt').write_text('\n'.join(f'{a:5.2f}-{b:5.2f}  {t}' for t, a, b, _ in subs), encoding='utf-8')
    _estado.update(mezcla=mezcla, subs=subs, gancho=ed.render_caption(GANCHO, 96))
    return _estado


# ---------------------------------------------------------------- imagen
def fuera_de_foco(fr, y_fin=0.50, pluma=0.05, radio=10):
    """Suaviza la franja de arriba (la fila de frascos del fondo) con un borde degradado, como poca profundidad de campo."""
    if 'mascara' not in ed._cache:
        y = np.arange(H) / H
        col = np.clip((y_fin - y) / pluma, 0, 1) * 255
        ed._cache['mascara'] = Image.fromarray(np.repeat(col[:, None], W, axis=1).astype(np.uint8), 'L')
    return Image.composite(fr.filter(ImageFilter.GaussianBlur(radio)), fr, ed._cache['mascara'])


def fila_precios():
    """1 x $20 · 3 x $40 (grande, magenta) · 2 x $30, centrada."""
    if 'fila_v3' not in ed._cache:
        c = Image.new('RGBA', (W, 200))
        p3 = ed.pastilla('3 x $40', 66, ed.MAGENTA, (255, 255, 255), pad=(40, 14))
        p1 = ed.pastilla('1 x $20', 42, ed.CREMA, ed.PLUM, pad=(30, 14))
        p2 = ed.pastilla('2 x $30', 42, ed.CREMA, ed.PLUM, pad=(30, 14))
        c.alpha_composite(p3, ((W - p3.width) // 2, 0))
        c.alpha_composite(p1, ((W - p3.width) // 2 - p1.width + 12, (p3.height - p1.height) // 2))
        c.alpha_composite(p2, ((W + p3.width) // 2 - 12, (p3.height - p2.height) // 2))
        ed._cache['fila_v3'] = c.crop(c.getbbox())
    return ed._cache['fila_v3']


PRECIOS_Y = 1445  # centro de la fila de precios durante el cierre de WhatsApp


def cuadro(fr, t, demo=False):
    st = preparar()
    if any(a <= t < b for a, b in FUERA_DE_FOCO):
        fr = fuera_de_foco(fr)
    for t0, t1, z0, z1, fx, fy in REENCUADRES:
        if t0 <= t < t1:
            fr = ed.encuadre(fr, z0 + (z1 - z0) * (t - t0) / (t1 - t0), fx, fy)
    fr = fr.convert('RGBA')
    fr.alpha_composite(ed.logo(250), (36, 300))
    if t >= T_CTA:
        u = (t - T_CTA) / 0.3
        ed.pegar_escalado(fr, fila_precios(), W / 2, PRECIOS_Y, ed.pop(u) if u < 1 else 1.0)
    if t < GANCHO_HASTA:
        u = t / 0.18
        ed.pegar_escalado(fr, st['gancho'], W / 2, 470, ed.pop(u) if u < 1 else 1.0)
    activos = [s for s in st['subs'] if s[1] <= t < s[2]]
    if demo and not activos:
        activos = [min(st['subs'], key=lambda s: abs(s[1] - t))]
    for texto, t0, t1, img in activos:
        u = (t - t0) / 0.14
        y = next((yy for a, b, yy in SUB_Y if a <= t0 < b), 1300)
        ed.pegar_escalado(fr, img, W / 2, y, ed.pop(u) if 0 <= u < 1 else 1.0)
    return fr


def cierre(t):
    """Pantalla final: logo, "5 tipos de colágeno en 1 cápsula", el frasco real y los precios con 3 x $40 primero."""
    if 'cierre_v3' not in ed._cache:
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
        ed._cache['v3_frasco'] = fr.resize((round(fr.width * 0.66), round(fr.height * 0.66)), Image.LANCZOS)
        ed._cache['cierre_v3'] = f
        ed._cache['v3_titulo'] = ed.pastilla('5 tipos de colágeno en 1 cápsula', 50, ed.PLUM, (255, 255, 255), pad=(34, 14))
        ed._cache['v3_p3'] = ed.pastilla('3 x $40', 100, ed.MAGENTA, (255, 255, 255), pad=(56, 16))
        ed._cache['v3_p1'] = ed.pastilla('1 x $20', 52, ed.CREMA, ed.PLUM)
        ed._cache['v3_p2'] = ed.pastilla('2 x $30', 52, ed.CREMA, ed.PLUM)
        ed._cache['v3_envio'] = ed.render_caption('🚚 Envío *GRATIS* · Pagas al recibir', 56)
    c = ed._cache['cierre_v3'].copy()
    ed.pegar_escalado(c, ed._cache['v3_titulo'], W // 2, 500, ed.pop(t / 0.3) if t < 0.3 else 1.0)
    fr = ed._cache['v3_frasco']
    c.alpha_composite(fr, ((W - fr.width) // 2, int(570 + 8 * np.sin(t * 3))))
    ed.pegar_escalado(c, ed._cache['v3_p3'], W // 2, 1285, ed.pop((t - 0.15) / 0.3) if t < 0.45 else 1.0)
    ed.pegar_escalado(c, ed._cache['v3_p1'], 300, 1420, ed.pop((t - 0.5) / 0.25) if t < 0.75 else 1.0)
    ed.pegar_escalado(c, ed._cache['v3_p2'], 780, 1420, ed.pop((t - 0.7) / 0.25) if t < 0.95 else 1.0)
    if t > 0.1:  # entra enseguida: la voz dice "envío gratis, pagas al recibir" sobre esta pantalla
        u = min(1, (t - 0.1) / 0.3)
        env = ed._cache['v3_envio']
        c.alpha_composite(env, ((W - env.width) // 2, int(1520 + 60 * (1 - ed.ease_out(u)))))
    return c


def clip_imagen():
    """Arma (una vez) el clip de imagen con las tomas reemplazadas de INSERTOS."""
    if CLIP_IMAGEN.exists() and CLIP_IMAGEN.stat().st_mtime > Path(__file__).stat().st_mtime:
        return CLIP_IMAGEN
    TMP.mkdir(parents=True, exist_ok=True)
    fuentes, partes, desde = [CLIP], [], 0
    def tramo(k, a, b):
        fin = f':end_frame={b}' if b else ''
        partes.append(f'[{k}:v]trim=start_frame={a}{fin},setpts=PTS-STARTPTS,scale=720:1280,setsar=1[p{len(partes)}]')
    for a, b, otro, a2 in INSERTOS:
        tramo(0, desde, a)
        fuentes.append(otro)
        tramo(len(fuentes) - 1, a2, a2 + (b - a))
        desde = b
    tramo(0, desde, None)
    filtro = ';'.join(partes) + ';' + ''.join(f'[p{i}]' for i in range(len(partes))) + f'concat=n={len(partes)}:v=1:a=0[v]'
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', *[x for f in fuentes for x in ('-i', str(f))],
                    '-filter_complex', filtro, '-map', '[v]', '-r', '24', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast',
                    '-pix_fmt', 'yuv420p', str(CLIP_IMAGEN)], check=True)
    return CLIP_IMAGEN


def cuadro_del_clip(t):
    p = subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-ss', f'{t}', '-i', str(clip_imagen()), '-frames:v', '1', '-vf',
                        f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}', '-f', 'rawvideo',
                        '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True)
    return Image.frombytes('RGB', (W, H), p.stdout)


def prueba(tiempos):
    """Hoja con cuadros ya editados (y la pantalla final) para revisar posiciones antes de armar el video."""
    cuadros = [(f'{t:.2f}s', cuadro(cuadro_del_clip(t), t).convert('RGB')) for t in tiempos]
    cuadros.append(('cierre', cierre(2.0).convert('RGB')))
    a, h = 360, 640
    cols = 6
    hoja = Image.new('RGB', (a * cols, h * -(-len(cuadros) // cols)), 'black')
    for k, (rotulo, im) in enumerate(cuadros):
        im = im.resize((a, h), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        # Zona que se pierde en el feed 4:5 (arriba y abajo) y donde va la interfaz de Reels (abajo).
        d.line((0, 285 * h // H, a, 285 * h // H), fill=(0, 255, 255))
        d.line((0, 1635 * h // H, a, 1635 * h // H), fill=(0, 255, 255))
        d.rectangle((0, h - 22, 70, h), fill='black')
        d.text((4, h - 18), rotulo, fill='yellow')
        hoja.paste(im, (a * (k % cols), h * (k // cols)))
    hoja.save(TMP / 'prueba.jpg', quality=88)
    print(f'prueba: {TMP / "prueba.jpg"}')


def armar():
    st = preparar()
    video = TMP / f'{NOMBRE}-video.mp4'
    enc = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                            '-crf', '18', '-pix_fmt', 'yuv420p', str(video)], stdin=subprocess.PIPE)
    k = 0
    for fr in eb.leer_cuadros(clip_imagen()):
        if k / FPS >= DUR:
            break
        enc.stdin.write(cuadro(fr, k / FPS).convert('RGB').tobytes())
        k += 1
    for i in range(round(CIERRE * FPS)):
        enc.stdin.write(ed.aplicar_transicion(cierre(i / FPS), 'flash', i).convert('RGB').tobytes())
    enc.stdin.close()
    enc.wait()
    print(f'  video: {k / FPS:.2f} s de clip + {CIERRE} s de cierre')
    wav = TMP / f'{NOMBRE}-audio.wav'
    guardar_wav(wav, st['mezcla'])
    OUT.mkdir(exist_ok=True)
    salida = OUT / f'buzzy-{NOMBRE}.mp4'
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(video), '-i', str(wav), '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-c:a', 'aac', '-b:a', '160k', '-ar', str(SR), '-ac', '2',
                    '-shortest', '-movflags', '+faststart', str(salida)], check=True)
    portada = OUT / f'portada-buzzy-{NOMBRE}.jpg'
    cuadro(cuadro_del_clip(0.0), 0.3).convert('RGB').save(portada, quality=92)
    print(f'Listo: {salida}\nPortada: {portada}')


if __name__ == '__main__':
    if sys.argv[1:] == ['prueba']:
        prueba([0.0, 0.5, 1.3, 2.3, 2.95, 3.2, 3.4, 3.6, 3.9, 4.5, 5.7, 7.0, 8.3, 9.0, 9.8, 10.8, 12.8])
    else:
        armar()
