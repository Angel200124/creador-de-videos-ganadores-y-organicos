# Arma el video de Candela "La usas tres días… y al cajón" (12 oct 2026). El clip de Buzzy (clips/candela-3d.mp4, 20 s, 3D,
# sin voz ni texto) solo pone la imagen; aquí van la voz (Edge es-EC-AndreaNeural), los subtítulos, el frasco real (toma
# "hero"), el "nivel de calentamiento" de la etiqueta, los ingredientes, el logo TU MARCA y los precios.
# Usa las piezas de ../colageno/editor.py (tomas por línea de voz). Guion aprobado por el usuario el 12 oct
# (MASTER-PROMPTS-CANDELA.md §3.1); precios 1 x $25 y 2 x $35. Costo: US$ 0.
# Uso: python anuncios/crema-candela/editar_candela.py [cajon|piel] [prueba] [voz=piper]
import base64, difflib, hashlib, json, math, os, re, shutil, subprocess, sys, unicodedata, urllib.request, uuid, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'colageno'))
import editor as ed  # noqa: E402

W, H, FPS, SR, FF = ed.W, ed.H, ed.FPS, ed.SR, ed.FF
ed.VOZ, ed.RAPIDEZ = 'es-EC-AndreaNeural', '+8%'
ed.CLIPS, ed.TMP = AQUI / 'clips', AQUI / 'tmp'
PACK = AQUI / 'referencias' / 'frasco-recortado.png'  # el frasco de la foto del usuario, en limpio y ya sin fondo
OUT = AQUI / 'PARA-SUBIR'
# Plan B de precio (15 oct): con CANDELA_DOS=30 los 4 videos salen con "2 x $30" en la tarjeta final, en
# PARA-SUBIR/plan-b-2x30, sin pisar los aprobados. Para que la voz sea la misma (Piper, ya guardada), usar voz=piper.
DOS = os.environ.get('CANDELA_DOS', '35')
if DOS != '35':
    OUT = AQUI / 'PARA-SUBIR' / f'plan-b-2x{DOS}'
CLIP = 'candela-3d.mp4'
BLANCO = (255, 255, 255)

# ---------------------------------------------------------------- guion y tomas
# vo: lo que dice la voz ("|" = micro pausa). pausa: silencio después de la línea. caps: subtítulos con el mismo número de
# palabras que la voz (*amarillo*). En la toma hero, nivel=segundos → ahí sale el rótulo "NIVEL DE CALENTAMIENTO".
# Tomas: src (clip dentro de clips/) · t (segundo de inicio) · sp (velocidad) · z (zoom inicio→fin) · f (foco x, y) ·
# w (peso dentro de la línea) · tr (cut|whip|flash) · rotulo (texto, altura) · sfx [(segundo, tipo)] · cy (altura del subtítulo).
INGRED = dict(kind='ingred', w=2.4, tr='flash', cy=470,
              badges=[('Extracto de café', 4), ('Centella asiática', 5), ('Árnica', 7), ('Jengibre', 9)])
# clips/candela-3d.mp4 (24 fps). Cortes: 0–2.54 cajón (desde arriba, se cierra, salta un tubo) · 2.54 suspiro en el espejo ·
# 3.71 crema en el brazo (gris) · 4.54 frasco con telaraña (gris) · 5.38 fundido · 6.54 espejo · 7.96 frasco rojo ·
# 10.29 masaje sentada · 12.58 mano en la cadera · 14.29 pantorrilla de noche · 15.12 lavamanos · 16.0 vestido · 17.9 celular.
# No se usan: 1.65–2.5 (el tubo en primer plano trae letras inventadas) ni el vestido (ahí el personaje parece una niña);
# del celular solo van las manos.
GUION = [
    dict(id='gancho', vo='La usas tres días… no sientes nada… y al cajón.', pausa=0.25,
         caps=['La usas', '*tres días*…', 'no sientes *nada*…', '¡y al *cajón*! 🙄'],
         shots=[dict(src=CLIP, t=0.0, sp=0.85, z=(1.0, 1.08), f=(0.5, 0.5), snap=True, w=1.1),
                dict(src=CLIP, t=2.6, sp=0.9, z=(1.0, 1.08), f=(0.5, 0.4), w=0.85),
                dict(src=CLIP, t=0.95, sp=0.55, z=(1.0, 1.1), f=(0.5, 0.55), w=1.25, shake=7, rotulo=('Crema n.º 6', 370),
                     sfx=[(0.3, 'impact')])]),
    dict(id='dejas', vo='Si no la sientes, la dejas.', pausa=0.25,
         caps=['Si no la *sientes*,', 'la *dejas* 😩'],
         shots=[dict(src=CLIP, t=3.75, sp=0.7, z=(1.0, 1.08), f=(0.5, 0.5), tr='whip', w=1.1, rotulo=('Día 1', 370)),
                dict(src=CLIP, t=4.58, sp=0.7, z=(1.25, 1.45), f=(0.42, 0.62), w=1.0, rotulo=('Día 10', 370))]),
    dict(id='giro', vo='Esta sí se siente.', pausa=0.75, pos='top', cy=430,
         caps=['*Esta* sí', 'se *siente* 🔥'],
         shots=[dict(kind='hero', tr='flash', nivel=0.7)]),
    dict(id='calor', vo='Candela: crema para estrías y celulitis, con sensación de calor desde el primer masaje.', pausa=0.3,
         caps=['*Candela*:', 'crema para', 'estrías y celulitis,', 'con sensación', 'de *calor* 🔥', 'desde el', '*primer masaje*'],
         shots=[dict(src=CLIP, t=8.0, sp=1.0, z=(1.0, 1.06), f=(0.5, 0.5), tr='whip', w=1.35, cy=1420),
                dict(src=CLIP, t=9.3, sp=0.8, z=(1.0, 1.06), f=(0.5, 0.5), w=1.25, cy=1420),
                dict(src=CLIP, t=10.4, sp=0.75, z=(1.0, 1.06), f=(0.5, 0.5), w=1.3, cy=1440),
                dict(src=CLIP, t=11.4, sp=0.6, z=(1.06, 1.14), f=(0.5, 0.55), w=1.8, cy=1440)]),
    dict(id='rutina', vo='Cinco minutos después de la ducha, mañana y noche.', pausa=0.3,
         caps=['*5 minutos*', 'después de la ducha,', '*mañana* ☀️', 'y *noche* 🌙'],
         shots=[dict(src=CLIP, t=12.62, sp=0.62, z=(1.0, 1.08), f=(0.5, 0.5), tr='whip', w=2.6, cy=1460),
                dict(src=CLIP, t=14.33, sp=0.55, z=(1.0, 1.06), f=(0.5, 0.5), w=1.43, cy=800)]),
    dict(id='apoya', vo='Ayuda a mejorar la apariencia y la textura de tu piel.', pausa=0.3,
         caps=['Ayuda a mejorar', 'la *apariencia*', 'y la *textura*', 'de tu piel 💜'],
         shots=[dict(src=CLIP, t=15.16, sp=0.8, z=(1.0, 1.08), f=(0.5, 0.5), tr='whip', w=1.0), INGRED]),
    dict(id='cta', vo='Pídela por WhatsApp en | [Marca]: envío gratis, pagas al recibir.', pausa=1.9, cy=1250,
         caps=['Pídela por *WhatsApp*', 'en *[Marca]*:', 'envío *gratis*,', 'pagas al recibir'],
         shots=[dict(src=CLIP, t=18.2, sp=0.85, z=(2.0, 2.1), f=(0.5, 0.665), tr='whip', w=1.85),
                dict(kind='end', tr='flash', w=4.12)]),
]
GIRO = 'giro'  # desde esta línea cambia la música (suave → con ritmo)

# ---------------------------------------------------------------- video 2: "Cuando la piel se ve así" (idea del usuario, 12 oct)
# Guion aprobado en GUION-VIDEO-2.md. clips/candela-piel-3d.mp4 (12 s) trae solo las escenas nuevas; el frasco, el masaje con
# el resplandor y el cajón salen del clip del video 1.
CLIP2 = 'candela-piel-3d.mp4'
# clips/candela-piel-3d.mp4 (24 fps). Cortes: 0 muslo con la mano · 1.58 espinilla, el dedo deja una raya · 2.88 cara y vestido ·
# 4.25 espejo con la falda · 5.96 crema en la pierna · 8.38 sale por la puerta · 10.92 celular.
# No se usa la crema en la pierna (5.96–8.38): ahí la piel sale lisa y brillante, y junto al gancho sería un antes/después.
# En este clip ella lleva el cabello suelto: del clip del video 1 (moño) solo van tomas sin cara (cajón, frasco, resplandor).
INGRED2 = dict(kind='ingred', w=1.9, tr='flash', cy=470,
               badges=[('Extracto de café', 6), ('Centella asiática', 8), ('Árnica', 9), ('Jengibre', 11)])
GUION_PIEL = [
    dict(id='gancho', vo='Cuando la piel de las piernas se ve así…', pausa=0.3,
         caps=['Cuando la *piel*', 'de las piernas', 'se ve *así*… 😕'],
         shots=[dict(src=CLIP2, t=0.05, sp=0.8, z=(1.0, 1.1), f=(0.45, 0.55), snap=True, w=1.15, cy=620, rotulo=('Celulitis', 370)),
                dict(src=CLIP2, t=1.65, sp=0.9, z=(1.0, 1.08), f=(0.5, 0.5), w=1.0, cy=1470, rotulo=('Piel sin brillo', 370))]),
    # "no sientes nada" y no "ni se sienten": con la voz local esa frase no se entendía sobre la música (Whisper).
    dict(id='cremas', vo='Y con las cremas de siempre no sientes nada.', pausa=0.25,
         caps=['…y con las *cremas*', 'de siempre', 'no sientes *nada* 🙄'],
         shots=[dict(src=CLIP2, t=2.95, sp=0.9, z=(1.0, 1.08), f=(0.5, 0.4), w=0.8),
                dict(src=CLIP, t=0.0, sp=0.8, z=(1.0, 1.1), f=(0.5, 0.5), tr='whip', w=0.9),
                dict(src=CLIP, t=0.95, sp=0.6, z=(1.0, 1.1), f=(0.5, 0.55), w=0.6, shake=6, sfx=[(0.2, 'impact')])]),
    # "Conoce" y no "Llegó": la voz local (acento argentino) dice la "ll" como "sh" y Whisper oyó "Quedó Candela".
    dict(id='giro', vo='Conoce Candela.', pausa=1.0, pos='top', cy=430,
         caps=['Conoce *Candela* 🔥'],
         shots=[dict(kind='hero', tr='flash', nivel=0.7)]),
    dict(id='calor', vo='Sientes el calor al aplicarla.', pausa=0.35,
         caps=['Sientes el *calor* 🔥', 'al aplicarla'],
         shots=[dict(src=CLIP, t=8.3, sp=1.2, z=(1.0, 1.06), f=(0.5, 0.5), tr='whip', w=0.8, cy=1420),
                dict(src=CLIP, t=11.3, sp=0.7, z=(1.75, 1.85), f=(0.5, 0.70), w=1.1, cy=1470)]),
    dict(id='mejora', pausa=0.3,
         vo='Con masaje diario, ayuda a mejorar visiblemente la apariencia de la celulitis y deja la piel suave y con brillo.',
         caps=['Con *masaje diario*,', 'ayuda a mejorar', 'visiblemente', 'la *apariencia*', 'de la celulitis',
               'y deja la piel', '*suave* y con *brillo* ✨'],
         shots=[dict(src=CLIP, t=12.75, sp=0.75, z=(1.65, 1.72), f=(0.55, 0.70), tr='whip', w=1.5, cy=1480),
                INGRED2,
                dict(src=CLIP2, t=8.5, sp=0.85, z=(1.0, 1.08), f=(0.5, 0.4), tr='whip', w=2.1)]),
    dict(id='cta', vo='Pídela por WhatsApp en | [Marca]: envío gratis, pagas al recibir.', pausa=1.9, cy=1430,
         caps=['Pídela por *WhatsApp*', 'en *[Marca]*:', 'envío *gratis*,', 'pagas al recibir'],
         shots=[dict(src=CLIP2, t=10.98, sp=0.6, z=(1.0, 1.06), f=(0.5, 0.5), tr='whip', w=1.85),
                dict(kind='end', tr='flash', w=4.12)]),
]
VIDEOS = {'cajon': ('candela-cajon-3d', GUION), 'piel': ('candela-piel-3d', GUION_PIEL)}
ELEGIDO = next((a for a in sys.argv[1:] if a in VIDEOS), 'cajon')
SALIDA, GUION = VIDEOS[ELEGIDO]


# ---------------------------------------------------------------- voz y música
# Voz: primero Edge (gratis, da el tiempo de cada palabra). El 12 oct el servicio de Edge rechazó la conexión (403), así
# que hay un respaldo: Gemini TTS (GEMINI_API_KEY del .env raíz, menos de un centavo por video) y los tiempos por palabra
# con Whisper de Groq (gratis, GROQ_API_KEY del mismo .env), igual que en ../colageno/buzzy-v2/editar_buzzy.py.
ENV_RAIZ, ENV_BOT = ed.RAIZ / '.env', ed.RAIZ / '.env'
VOZ_GEMINI, MODELO_TTS, TEMPO = 'Laomedeia', 'gemini-3.8-flash-tts', 1.06
# Tercer respaldo (12 oct: Gemini devolvió 402, saldo prepago agotado): Piper, voz neuronal local y gratis
# (pip install piper-tts; voces en ~/.cache/piper-voces, de huggingface.co/rhasspy/piper-voices).
# Voz: es_AR-daniela-high (clara y con buen ritmo; acento argentino suave). La mexicana, es_MX-claude-high, es más
# neutra pero lenta, dice "estrías" como "estridas" y con las pausas del gancho Whisper no logró alinearla.
VOZ_PIPER, ESCALA_PIPER, DICCION = 'respaldo_mujer/es_AR-daniela-high', 1.1, {'WhatsApp': 'guásap', '…': '.'}  # '…' → punto: hace la pausa
FORZAR = next((a.split('=')[1] for a in sys.argv if a.startswith('voz=')), '')  # p. ej. voz=piper
MOTOR = {}


def _clave(env, nombre):
    for linea in env.read_text(encoding='utf-8').splitlines():
        m = re.match(rf'\s*{nombre}\s*=\s*(.+)', linea)
        if m and m.group(1).strip():
            return m.group(1).strip().strip('"').strip("'")
    sys.exit(f'Falta {nombre} en {env}')


def norm(p):
    p = unicodedata.normalize('NFD', p.lower())
    return ''.join(c for c in p if c.isalnum() and unicodedata.category(c) != 'Mn')


def _leer_wav(wav):
    with wave.open(str(wav)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def _whisper(wav, guion):
    cache = wav.with_suffix('.json')
    if cache.exists():
        return json.loads(cache.read_text(encoding='utf-8'))
    campos = [('model', 'whisper-large-v3'), ('language', 'es'), ('response_format', 'verbose_json'),
              ('timestamp_granularities[]', 'word'), ('prompt', guion)]
    borde = uuid.uuid4().hex
    cuerpo = b''.join(f'--{borde}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in campos)
    cuerpo += (f'--{borde}\r\nContent-Disposition: form-data; name="file"; filename="{wav.name}"\r\n'
               f'Content-Type: audio/wav\r\n\r\n').encode() + wav.read_bytes() + f'\r\n--{borde}--\r\n'.encode()
    req = urllib.request.Request('https://api.groq.com/openai/v1/audio/transcriptions', data=cuerpo, method='POST',
                                 headers={'Authorization': f'Bearer {_clave(ENV_BOT, "GROQ_API_KEY")}',
                                          'User-Agent': 'editor-videos/1.0',
                                          'Content-Type': f'multipart/form-data; boundary={borde}'})
    with urllib.request.urlopen(req, timeout=120) as r:
        datos = json.loads(r.read().decode('utf-8'))
    cache.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding='utf-8')
    return datos


def voz_gemini(texto):
    """Voz de Gemini para una línea. Devuelve (audio a 48 kHz, [(t0, t1, palabra)]) con las palabras del guion."""
    clave = hashlib.md5(f'{VOZ_GEMINI}{TEMPO}{texto}'.encode()).hexdigest()[:10]
    crudo, wav = ed.TMP / f'vg-{clave}-crudo.wav', ed.TMP / f'vg-{clave}.wav'
    if not wav.exists():
        cuerpo = {'contents': [{'parts': [{'text': texto}]}],
                  'generationConfig': {'responseModalities': ['AUDIO'],
                                       'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': VOZ_GEMINI}}}}}
        req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{MODELO_TTS}:generateContent',
                                     data=json.dumps(cuerpo).encode(),
                                     headers={'x-goog-api-key': _clave(ENV_RAIZ, 'GEMINI_API_KEY'), 'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=120) as r:
            resp = json.load(r)
        crudo.write_bytes(base64.b64decode(next(p['inlineData']['data'] for p in resp['candidates'][0]['content']['parts']
                                                if 'inlineData' in p)))
        # A 48 kHz, un poco más ágil y sin los silencios de los extremos (así los tiempos de Whisper ya son los finales).
        subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(crudo), '-af',
                        f'atempo={TEMPO},silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,'
                        'areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse',
                        '-ar', str(SR), '-ac', '1', str(wav)], check=True)
    return _leer_wav(wav), _alinear(wav, texto)


def voz_piper(texto):
    """Voz local de Piper (sin internet ni saldo) para una línea. Devuelve (audio a 48 kHz, [(t0, t1, palabra)])."""
    dicho = texto
    for escrito, sonido in DICCION.items():  # Piper lee "WhatsApp" letra por letra: se le escribe como suena
        dicho = dicho.replace(escrito, sonido)
    dicho = re.sub(r'\.\s+(\w)', lambda m: '. ' + m.group(1).upper(), dicho)  # tras el punto, mayúscula: así hace la pausa
    clave = hashlib.md5(f'{VOZ_PIPER}{ESCALA_PIPER}{dicho}'.encode()).hexdigest()[:10]
    crudo, wav = ed.TMP / f'vp-{clave}-crudo.wav', ed.TMP / f'vp-{clave}.wav'
    if not wav.exists():
        from piper import PiperVoice, SynthesisConfig
        if 'piper' not in MOTOR:
            MOTOR['piper'] = PiperVoice.load(str(Path.home() / '.cache' / 'piper-voces' / f'{VOZ_PIPER}.onnx'))
        with wave.open(str(crudo), 'wb') as wf:
            MOTOR['piper'].synthesize_wav(dicho, wf, syn_config=SynthesisConfig(length_scale=ESCALA_PIPER))
        subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(crudo), '-af',
                        'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,'
                        'areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse',
                        '-ar', str(SR), '-ac', '1', str(wav)], check=True)
    return _leer_wav(wav), _alinear(wav, texto)


def _alinear(wav, texto):
    """Tiempo de cada palabra del guion dentro de `wav`, según Whisper."""
    tokens = texto.split()

    def intento(datos):
        oidas = [(w['word'].strip(), float(w['start']), float(w['end'])) for w in datos.get('words', []) if w['word'].strip()]
        sm = difflib.SequenceMatcher(None, [norm(t) for t in tokens], [norm(w) for w, _, _ in oidas], autojunk=False)
        tiempos = [None] * len(tokens)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
                for k in range(i2 - i1):
                    tiempos[i1 + k] = oidas[j1 + k][1:]
            elif tag == 'replace' and j2 > j1:  # reparte el tramo oído entre las palabras del guion
                s, e = oidas[j1][1], oidas[j2 - 1][2]
                for k in range(i2 - i1):
                    tiempos[i1 + k] = (s + (e - s) * k / (i2 - i1), s + (e - s) * (k + 1) / (i2 - i1))
        for i, t in enumerate(tiempos):  # palabras que Whisper no oyó: entre las vecinas
            if t is None:
                prev = next((tiempos[j][1] for j in range(i - 1, -1, -1) if tiempos[j]), 0.0)
                nxt = next((tiempos[j][0] for j in range(i + 1, len(tiempos)) if tiempos[j]), prev + 0.3)
                tiempos[i] = (prev, max(prev + 0.05, nxt))
        return sm.ratio(), tiempos, ' '.join(w for w, _, _ in oidas)

    r, tiempos, oido = intento(_whisper(wav, texto))
    if r < 0.8:  # a veces el guion de ayuda confunde a Whisper (12 oct: devolvió "Si te sientes bien,"): va otra vez sin guion
        copia = wav.with_name(wav.stem + '-singuion.wav')
        if not copia.exists():
            shutil.copy(wav, copia)
        r2, t2, o2 = intento(_whisper(copia, ''))
        if r2 > r:
            r, tiempos, oido = r2, t2, o2
    if r < 0.8:
        print(f'  ojo: Whisper oyó distinto ({r:.2f}): {oido}')
    return [(s, e, tok) for tok, (s, e) in zip(tokens, tiempos)]


def voz(texto):
    """Elige el motor de voz una sola vez (el primero que responda) y lo usa en todo el video."""
    if 'motor' not in MOTOR:
        # Gemini queda fuera: es de pago.
        for nombre, f in (('edge', ed.voz), ('piper', voz_piper)):
            if FORZAR and nombre != FORZAR:
                continue
            try:
                f('Hola.')
                MOTOR['motor'] = nombre
                break
            except Exception as e:
                print(f'  voz {nombre} no disponible ({type(e).__name__}: {str(e)[:60]})')
        else:
            sys.exit('Ningún motor de voz respondió')
        print(f'  voz: {MOTOR["motor"]}')
    return dict(edge=ed.voz, gemini=voz_gemini, piper=voz_piper)[MOTOR['motor']](texto)


def voz_linea(texto, pausa):
    """Voz de una línea con sus micro pausas ("|") y el silencio final. Devuelve (audio, [(t0, t1, palabra)])."""
    voz('Hola.') if 'motor' not in MOTOR else None
    if MOTOR['motor'] != 'edge':  # Gemini y Piper leen la línea entera de una vez (partirla les cambia la entonación)
        texto = ' '.join(texto.replace('|', ' ').split())
    piezas, palabras, desde, hueco = [], [], 0.0, np.zeros(int(0.07 * SR), dtype=np.float32)
    for trozo in texto.split('|'):
        audio, pals = voz(trozo.strip())
        palabras += [(desde + a, desde + b, p) for a, b, p in pals]
        piezas += [audio / max(1e-6, np.max(np.abs(audio))) * 0.9, hueco]
        desde += (len(audio) + len(hueco)) / SR
    audio = np.concatenate(piezas[:-1] + [np.zeros(int(pausa * SR), dtype=np.float32)])
    return audio, palabras


def musica_suave(dur, bpm=84):
    """Base tranquila para la parte del dolor: acordes largos (Am–F–C–G) y notas sueltas tipo piano, sin batería."""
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
        nota = (np.sin(2 * np.pi * f * tn) + 0.4 * np.sin(4 * np.pi * f * tn)) * np.exp(-3.2 * tn) * np.minimum(1, tn / 0.008)
        i = int(b * beat * SR)
        m = min(len(nota), n - i)
        out[i:i + m] += 0.16 * nota[:m]
    return out[:int(dur * SR)]


# ---------------------------------------------------------------- piezas gráficas
def frasco(alto=640):
    """El frasco real de Candela (etiqueta de la foto del usuario), recortado."""
    if ('cd_frasco', alto) not in ed._cache:
        im = Image.open(PACK).convert('RGBA')
        ed._cache[('cd_frasco', alto)] = im.resize((round(im.width * alto / im.height), alto), Image.LANCZOS)
    return ed._cache[('cd_frasco', alto)]


def fondo():
    """Fondo claro para que el frasco rojo resalte: crema al centro, rosado y ciruela en los bordes."""
    if 'cd_fondo' not in ed._cache:
        y = np.linspace(0, 1, H)[:, None]
        x = np.linspace(0, 1, W)[None, :]
        r = np.sqrt((x - 0.5) ** 2 + ((y - 0.52) * 1.5) ** 2)
        c1, c2, c3 = np.array([255, 250, 244]), np.array([250, 200, 216]), np.array(ed.PLUM)
        t = np.clip(r / 0.85, 0, 1)[..., None]
        img = np.where(t < 0.55, c1 + (c2 - c1) * (t / 0.55), c2 + (c3 - c2) * ((t - 0.55) / 0.45))
        ed._cache['cd_fondo'] = Image.fromarray(img.astype(np.uint8), 'RGB').convert('RGBA')
    return ed._cache['cd_fondo']


def llama(tam, encendida):
    clave = ('cd_llama', tam, encendida)
    if clave not in ed._cache:
        im = Image.new('RGBA', (int(tam * 1.4), int(tam * 1.4)))
        ImageDraw.Draw(im).text((im.width / 2, im.height / 2), '🔥', font=ed.fuente(ed.F_EMO, tam), anchor='mm', embedded_color=True)
        if not encendida:
            gris = ImageOps.grayscale(im.convert('RGB')).convert('RGBA')
            gris.putalpha(im.split()[3].point(lambda a: int(a * 0.45)))
            im = gris
        ed._cache[clave] = im
    return ed._cache[clave]


def nivel(t):
    """Rótulo de la etiqueta: "NIVEL DE CALENTAMIENTO" con cinco llamas; se encienden tres, una por una (3 de 5)."""
    if 'cd_nivel' not in ed._cache:
        f = ed.fuente(ed.F_CAP, 48)
        texto = 'NIVEL DE CALENTAMIENTO'
        w, h = int(f.getlength(texto)) + 110, 236
        im = Image.new('RGBA', (w + 40, h + 46))
        sombra = Image.new('RGBA', im.size)
        ImageDraw.Draw(sombra).rounded_rectangle((20, 28, 20 + w, 28 + h), 44, fill=(0, 0, 0, 110))
        im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((20, 20, 20 + w, 20 + h), 44, fill=ed.PLUM + (240,), outline=BLANCO + (255,), width=4)
        d.text((20 + w / 2, 20 + 52), texto, font=f, fill=BLANCO, anchor='mm')
        ed._cache['cd_nivel'] = im
    im = ed._cache['cd_nivel'].copy()
    for i in range(5):
        t_on = 0.25 + 0.2 * i
        enc = i < 3 and t > t_on
        u = (t - t_on) / 0.18
        ed.pegar_escalado(im, llama(92, enc), im.width / 2 + (i - 2) * 108, 20 + 156, ed.pop(u) if enc and u < 1 else 1.0)
    return im


def grafico(sh, t, dur, ini_linea, palabras):
    """Tomas dibujadas: hero (el frasco real cae y rebota), ingred (extractos de la etiqueta), end (precios)."""
    kind = sh['kind']
    if kind == 'end':
        return cierre(t)
    c = fondo().copy()
    fr = frasco(600 if kind == 'hero' else 500)
    cx, cy_fin = W // 2, (880 if sh.get('nivel') else 1010)
    if kind == 'hero' and sh.get('drop', True):
        u = min(1, t / 0.55)
        cy = -500 + (cy_fin + 500) * ed.ease_bounce(u)
        rot = -12 * (1 - ed.ease_out(u))
    else:
        cy, rot = cy_fin + 10 * math.sin(t * 3), 0
    sw = int(fr.width * 0.82 * (1 - min(0.6, max(0, cy_fin - cy) / 1600)))
    sombra = Image.new('RGBA', (sw + 80, 140))
    ImageDraw.Draw(sombra).ellipse((40, 40, 40 + sw, 100), fill=(70, 0, 35, 110))
    c.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(16)), (int(cx - sw / 2 - 40), int(cy_fin + fr.height / 2 - 62)))
    im = fr
    if kind == 'hero' and 0.6 < t < 1.15:
        im = ed.brillo(fr, (t - 0.6) / 0.55)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    if kind == 'hero':
        ed.destellos(c, t - 0.5, cx, cy_fin, 11)
        if sh.get('nivel') and t > sh['nivel']:  # el rótulo de la etiqueta, debajo del frasco
            u = (t - sh['nivel']) / 0.2
            ed.pegar_escalado(c, nivel(t - sh['nivel']), cx, 1345, ed.pop(u) if u < 1 else 1.0)
    if kind == 'ingred':
        lugares = [(300, 640), (790, 700), (290, 1350), (800, 1400)]
        for k, (texto, idx) in enumerate(sh['badges']):
            t_pal = palabras[min(idx, len(palabras) - 1)][0] if palabras else 0.3 * k
            u = (t + sh['_desde'] - t_pal) / 0.22
            if u > 0:
                p = ed.pastilla(texto, 54, ed.MAGENTA, BLANCO)
                x, y = lugares[k % len(lugares)]
                x = min(max(x, p.width / 2 + 20), W - p.width / 2 - 20)
                ed.pegar_escalado(c, p, x, y, ed.pop(u) if u < 1 else 1.0)
    c.alpha_composite(ed.logo(), (40, 300))
    return c


def cierre(t):
    """Pantalla final: logo TU MARCA, el frasco real y los precios (2 x $35 primero), envío gratis y pago al recibir."""
    c = ed._cache
    if 'cd_cierre' not in c:
        f = Image.new('RGBA', (W, H), ed.CREMA + (255,))
        halo = Image.new('RGBA', (W, H))
        ImageDraw.Draw(halo).ellipse((90, 520, W - 90, 1240), fill=ed.MAGENTA + (60,))
        f.alpha_composite(halo.filter(ImageFilter.GaussianBlur(120)))
        d = ImageDraw.Draw(f)
        d.rectangle((0, 0, W, 285), fill=ed.PLUM)
        d.rectangle((0, H - 285, W, H), fill=ed.PLUM)
        lg = ed.logo(330)
        f.alpha_composite(lg, ((W - lg.width) // 2, 300))
        c['cd_cierre'] = f
        c['cd_titulo'] = ed.pastilla('Crema corporal con efecto calor', 48, ed.PLUM, BLANCO, pad=(34, 14))
        c['cd_p2'] = ed.pastilla(f'2 x ${DOS}', 104, ed.MAGENTA, BLANCO, pad=(56, 16))
        c['cd_seg'] = ed.pastilla('La segunda por solo $10 más', 46, BLANCO, ed.PLUM, pad=(34, 14))
        c['cd_p1'] = ed.pastilla('1 x $25', 54, ed.CREMA, ed.PLUM)
        c['cd_envio'] = ed.render_caption('🚚 Envío *GRATIS* · Pagas al recibir', 54)
    im = c['cd_cierre'].copy()
    ed.pegar_escalado(im, c['cd_titulo'], W // 2, 505, ed.pop(t / 0.3) if t < 0.3 else 1.0)
    fr = frasco(500)
    im.alpha_composite(fr, ((W - fr.width) // 2, int(575 + 8 * math.sin(t * 3))))
    ed.pegar_escalado(im, c['cd_p2'], W // 2, 1195, ed.pop((t - 0.15) / 0.3) if t < 0.45 else 1.0)
    ed.pegar_escalado(im, c['cd_seg'], W // 2, 1322, ed.pop((t - 0.5) / 0.25) if t < 0.75 else 1.0)
    ed.pegar_escalado(im, c['cd_p1'], W // 2, 1425, ed.pop((t - 0.7) / 0.25) if t < 0.95 else 1.0)
    if t > 0.95:
        u = min(1, (t - 0.95) / 0.3)
        env = c['cd_envio']
        im.alpha_composite(env, ((W - env.width) // 2, int(1500 + 60 * (1 - ed.ease_out(u)))))
    return im


ed.grafico = grafico  # las tomas dibujadas de editor.py (hero, ingred, end) usan estas


# ---------------------------------------------------------------- armado
def plan():
    """Tiempos de cada línea, subtítulos ya dibujados y duración total."""
    if 'cd_plan' in ed._cache:
        return ed._cache['cd_plan']
    lineas, t = [], 0.0
    for ln in GUION:
        audio, palabras = voz_linea(ln['vo'], ln['pausa'])
        dur = len(audio) / SR
        lineas.append(dict(ln, ini=t, dur=dur, audio=audio, palabras=palabras))
        t += dur
    subs = []
    for ln in lineas:
        fin_voz = ln['ini'] + ln['dur'] - ln['pausa'] + 0.25
        for texto, t0, t1 in ed.caption_tiempos(ln['caps'], ln['palabras'], ln['ini'], fin_voz):
            subs.append((t0, t1, ed.render_caption(texto, 96 if ln.get('pos') == 'top' else 90), ln.get('pos', 'bottom'), ln))
    ed._cache['cd_plan'] = (lineas, subs, t)
    return ed._cache['cd_plan']


def cuadros():
    """Genera (t, cuadro RGBA, eventos de sonido) de todo el video."""
    lineas, subs, total = plan()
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
            if kind == 'hero' and sh.get('nivel'):
                eventos += [(t_toma + sh['nivel'] + 0.25 + 0.2 * i, 'pop') for i in range(3)]
            if kind == 'ingred':
                for _, idx in sh['badges']:
                    tp = ln['palabras'][min(idx, len(ln['palabras']) - 1)][0]
                    if tp >= desde - 0.05:
                        eventos.append((ln['ini'] + tp, 'pop'))
            if kind == 'end':
                eventos += [(t_toma + 0.15, 'ding'), (t_toma + 0.5, 'pop'), (t_toma + 0.7, 'pop')]
            if sh.get('rotulo'):
                eventos.append((t_toma + 0.04, 'pop'))
            eventos += [(t_toma + dt, tipo) for dt, tipo in sh.get('sfx', [])]
            caida = kind == 'hero' and sh.get('drop', True)
            for k, fr in enumerate(ed.cuadros_toma(sh, n, ln['ini'], ln['palabras'])):
                tg, tl = k_global / FPS, k / FPS
                fr = ed.aplicar_transicion(fr, tr, k)
                amp = sh.get('shake', 0) * (1 - k / max(1, n)) if not caida else (14 * max(0, 1 - abs(tl - 0.5) / 0.2) if tl > 0.45 else 0)
                fr = ed.sacudir(fr, amp, k, li * 10 + si)
                if kind == 'clip':
                    fr.alpha_composite(ed.logo(), (40, 300))
                    if sh.get('rotulo'):
                        texto, cy_r = sh['rotulo']
                        p = ed.pastilla(texto, 64, ed.MAGENTA, BLANCO, pad=(42, 16))
                        ed.pegar_escalado(fr, p, W / 2, cy_r, ed.pop(tl / 0.2) if tl < 0.2 else 1.0)
                if kind != 'end':
                    for t0, t1, img, pos, linea in subs:
                        if t0 <= tg < t1:
                            u = (tg - t0) / 0.16
                            cy = sh.get('cy', linea.get('cy', 560 if pos == 'top' else 1250))
                            ed.pegar_escalado(fr, img, W / 2, cy, ed.pop(u) if u < 1 else 1.0)
                yield tg, fr, None
                k_global += 1
            desde += n / FPS
    yield total, None, eventos


def audio(eventos):
    lineas, _, total = plan()
    n = int(total * SR)
    pista_voz = np.zeros(n)
    for ln in lineas:
        i = int(ln['ini'] * SR)
        m = min(len(ln['audio']), n - i)
        pista_voz[i:i + m] += ln['audio'][:m]
    env = np.convolve(np.abs(pista_voz), np.ones(4800) / 4800, mode='same')
    duck = 1 - 0.55 * np.clip(env / 0.03, 0, 1)
    # Música: suave en el dolor; desde el giro (cae el frasco), con ritmo.
    t_giro = next(ln['ini'] for ln in lineas if ln['id'] == GIRO)
    i_giro, f = int(t_giro * SR), int(0.5 * SR)
    suave = musica_suave(total)[:n]
    ritmo = np.zeros(n)
    r = ed.musica(total - t_giro + 0.5)[:n - i_giro]
    ritmo[i_giro:i_giro + len(r)] = r
    sube = np.clip((np.arange(n) - (i_giro - f // 2)) / f, 0, 1)
    mus = suave / max(1e-6, np.max(np.abs(suave))) * 0.75 * (1 - sube) + ritmo / max(1e-6, np.max(np.abs(ritmo))) * 0.55 * sube
    mus *= duck
    mus[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))
    fx = np.zeros(n)
    for t0, tipo in eventos:
        s = ed.sfx(tipo)
        i = max(0, int(t0 * SR))
        m = min(len(s), n - i)
        if m > 0:
            fx[i:i + m] += s[:m]
    mezcla = 1.25 * pista_voz + mus + 0.45 * fx
    return mezcla / max(1e-6, np.max(np.abs(mezcla))) * 0.92


def armar(nombre=None):
    nombre = nombre or SALIDA
    ed.TMP.mkdir(parents=True, exist_ok=True)
    video = ed.TMP / f'{nombre}-video.mp4'
    enc = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                            '-crf', '18', '-pix_fmt', 'yuv420p', str(video)], stdin=subprocess.PIPE)
    eventos, portada, total = [], None, 0.0
    for tg, fr, ev in cuadros():
        if fr is None:
            eventos, total = ev, tg
            break
        if portada is None and tg >= 0.75:
            portada = fr.convert('RGB')
        enc.stdin.write(fr.convert('RGB').tobytes())
    enc.stdin.close()
    enc.wait()
    wav = ed.TMP / f'{nombre}-audio.wav'
    with wave.open(str(wav), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((audio(eventos) * 32767).astype(np.int16).tobytes())
    OUT.mkdir(exist_ok=True)
    salida = OUT / f'{nombre}.mp4'
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(video), '-i', str(wav), '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-c:a', 'aac', '-b:a', '160k', '-ar', str(SR), '-ac', '2',
                    '-shortest', '-movflags', '+faststart', str(salida)], check=True)
    portada.save(OUT / f'portada-{nombre}.jpg', quality=92)
    print(f'Listo: {salida} ({total:.1f} s)')


def prueba(cada=0.6):
    """Hoja con un cuadro editado cada `cada` segundos, con las líneas de la zona segura del feed (y 285 y 1635)."""
    elegidos, sig = [], 0.0
    for tg, fr, _ in cuadros():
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
    hoja.save(ed.TMP / f'prueba-{SALIDA}.jpg', quality=88)
    lineas, _, total = plan()
    for ln in lineas:
        print(f'  {ln["ini"]:5.2f}-{ln["ini"] + ln["dur"]:5.2f}  {ln["vo"]}')
    print(f'prueba: {ed.TMP / f"prueba-{SALIDA}.jpg"} · total {total:.1f} s')


if __name__ == '__main__':
    (prueba if 'prueba' in sys.argv else armar)()
