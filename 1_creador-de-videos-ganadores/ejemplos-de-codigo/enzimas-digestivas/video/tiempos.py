# Tiempos por palabra con Whisper medium y tramos con voz. No gasta créditos.
import sys, site, json
from pathlib import Path
sys.path.append(site.getusersitepackages())
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import herramientas as h
from faster_whisper import WhisperModel

m = WhisperModel('medium', device='cpu', compute_type='int8')
for n in sys.argv[1:]:
    a = h.audio16k(f'clips/{n}.mp4')
    seg, _ = m.transcribe(a, language='es', word_timestamps=True, beam_size=5)
    ws = [(float(w.start), float(w.end), w.word.strip()) for s in seg for w in s.words]
    json.dump(ws, open(f'build/{n}.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(n, ' '.join(f'{w}[{x:.2f}]' for x, _, w in ws))
    k = 800
    e = np.array([np.sqrt((a[i:i + k] ** 2).mean()) for i in range(0, len(a) - k, k)])
    v = e > 0.02
    tr, ini = [], None
    for i, x in enumerate(v):
        if x and ini is None:
            ini = i
        if not x and ini is not None:
            if i - ini > 2:
                tr.append((round(ini * .05, 2), round(i * .05, 2)))
            ini = None
    print('   voz', tr)
