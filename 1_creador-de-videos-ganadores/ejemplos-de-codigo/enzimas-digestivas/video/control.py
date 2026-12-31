# Control de calidad del video final: voz, cuadros y volumen. No gasta créditos.
import sys, site
from pathlib import Path
sys.path.append(site.getusersitepackages())
sys.path.insert(0, str(Path(__file__).parent))
import av, numpy as np
from PIL import Image, ImageDraw
import herramientas as h
from faster_whisper import WhisperModel

r = sys.argv[1]
c = av.open(r)
v = c.streams.video[0]
dur = c.duration / 1e6
print('duracion', round(dur, 2), 'tamano', v.width, v.height, 'fps', float(v.average_rate), 'MB', round(Path(r).stat().st_size / 1e6, 1))
pasos = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else list(np.arange(0.5, dur, 2.0))
objetivos = sorted(pasos)
tomas, i = [], 0
for f in c.decode(v):
    if i < len(objetivos) and f.time >= objetivos[i]:
        im = f.to_image().resize((270, 480))
        ImageDraw.Draw(im).text((6, 6), f'{objetivos[i]:.1f}', fill='yellow')
        tomas.append(im)
        i += 1
filas = [tomas[k:k + 10] for k in range(0, len(tomas), 10)]
m = Image.new('RGB', (280 * 10, 490 * len(filas)), 'white')
for j, fi in enumerate(filas):
    for k, im in enumerate(fi):
        m.paste(im, (k * 280, j * 490))
m.save(Path(__file__).parent / 'build' / 'control.jpg', quality=86)
a = h.audio16k(r)
print('volumen rms dB', round(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9), 1), 'pico', round(float(np.abs(a).max()), 3))
s, _ = WhisperModel('medium', device='cpu', compute_type='int8').transcribe(a, language='es', beam_size=5)
print(' '.join(x.text.strip() for x in s))
