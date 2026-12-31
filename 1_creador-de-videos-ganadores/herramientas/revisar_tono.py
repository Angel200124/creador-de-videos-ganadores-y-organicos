"""Volumen y tono de la voz cada 0,1 s: sirve para descubrir que un "niño" salió con voz de adulto.

  python revisar_tono.py clip.mp4

Guía: hombre 85–180 Hz · mujer 165–255 Hz · niño 250–500 Hz. 0 Hz = silencio o ruido.
"""
import subprocess
import sys

import numpy as np

from comun import ffmpeg

SR = 16000

if len(sys.argv) != 2:
    raise SystemExit(__doc__)
r = subprocess.run([ffmpeg(), "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True)
if r.returncode:
    raise SystemExit(r.stderr.decode("utf-8", "replace"))
a = np.frombuffer(r.stdout, dtype=np.int16).astype(float) / 32768
paso, ventana = int(0.1 * SR), int(0.04 * SR)
for i in range(0, len(a) - ventana, paso):
    x = a[i:i + ventana]
    db, f0 = 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 0
    if db > -38:
        x = x - x.mean()
        c = np.correlate(x, x, "full")[ventana - 1:]
        lo, hi = int(SR / 650), int(SR / 80)
        k = lo + np.argmax(c[lo:hi])
        f0 = SR / k if c[k] > 0.3 * c[0] else 0
    print(f"{i / SR:4.1f}s {db:4.0f} dB {int(f0):3d} Hz")
