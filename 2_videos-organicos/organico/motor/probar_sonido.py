"""Comprueba que todos los efectos y las 7 músicas suenan sin errores, sin saturar y afinados."""
import re, pathlib, time
import numpy as np, sonido as S
r = np.random.default_rng(1)
for t in sorted(set(re.findall(r'tipo == "(\w+)"', pathlib.Path("sonido.py").read_text(encoding="utf-8")))):
    x = S.efecto(t, r); assert np.isfinite(x).all() and np.abs(x).max() > .02, t
    assert abs(x[-1]) < .05 * np.abs(x).max() + 1e-3, f"{t} termina con chasquido {x[-1]:.3f}"
def tono(x):
    x = x[2000:2000 + 16384] * np.hanning(16384); e = np.abs(np.fft.rfft(x, 1 << 18)); f = np.fft.rfftfreq(1 << 18, 1 / S.SR); g = (f > 150) & (f < 1200); return f[g][e[g].argmax()]
for n, f in (("kalimba", S.kalimba), ("cuerda", lambda m: S.cuerda(m, 1.2, .45, r)), ("celesta", S.celesta), ("siku", lambda m: S.siku(m, 1.2, r))):
    print(n, [round(1200 * np.log2(tono(f(m)) / S.hz(m))) for m in (60, 65, 72)], "centésimas")
for e, b, t in (("cuna", 96, 60), ("reloj", 112, 57), ("espacio", 76, 62), ("madera", 104, 55), ("limpio", 100, 53), ("juego", 118, 60), ("andes", 100, 57)):
    a = time.time(); m = S.musica(dict(estilo=e, bpm=b, tono=t, semilla=3), 8); print(e, "pico/rms", round(np.abs(m).max(), 1), f"{time.time()-a:.1f} s"); assert np.isfinite(m).all()
