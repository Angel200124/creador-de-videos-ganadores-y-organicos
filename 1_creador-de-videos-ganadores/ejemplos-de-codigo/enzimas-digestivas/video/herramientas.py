# Utilidades locales: hoja de cuadros y transcripción con Whisper. No gastan créditos.
import sys, site, subprocess, json
sys.path.append(site.getusersitepackages())
import av, numpy as np
from PIL import Image

def hoja(ruta, salida, n=8, alto=420):
    c = av.open(ruta); v = c.streams.video[0]
    cuadros = [f for f in c.decode(v)]
    tot = len(cuadros); dur = float(c.duration / 1e6); fr = []
    for i in range(n):
        f = cuadros[min(tot - 1, int(tot * (i + 0.5) / n))].to_image()
        fr.append(f.resize((int(f.width * alto / f.height), alto)))
    w = sum(f.width for f in fr) + 6 * (n - 1)
    m = Image.new('RGB', (w, alto), 'white'); x = 0
    for f in fr:
        m.paste(f, (x, 0)); x += f.width + 6
    m.save(salida, quality=88)
    print(ruta, 'dur', round(dur, 2), 'cuadros', tot, 'tam', v.width, v.height, 'fps', float(v.average_rate))

def audio16k(ruta):
    c = av.open(ruta); a = c.streams.audio[0]
    r = av.AudioResampler(format='flt', layout='mono', rate=16000); s = []
    for f in c.decode(a):
        for g in r.resample(f):
            s.append(g.to_ndarray().ravel())
    return np.concatenate(s).astype('float32')

def transcribir(ruta, modelo='small'):
    from faster_whisper import WhisperModel
    m = WhisperModel(modelo, device='cpu', compute_type='int8')
    seg, _ = m.transcribe(audio16k(ruta), language='es', word_timestamps=True, vad_filter=False)
    out = []
    for s in seg:
        for w in s.words:
            out.append((round(w.start, 2), round(w.end, 2), w.word.strip()))
    return out

if __name__ == '__main__':
    if sys.argv[1] == 'hoja':
        hoja(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 8)
    else:
        ws = transcribir(sys.argv[2])
        print(' '.join(w for _, _, w in ws).encode('ascii', 'replace').decode() if False else ' '.join(w for _, _, w in ws))
        json.dump(ws, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False) if len(sys.argv) > 3 else None
