"""Efectos de sonido hechos por código: gratis, propios y sin problemas de licencia.

  python efectos.py carpeta      crea whoosh, pop, ding, kaching, tick, impact y riser (.wav)
"""
import sys
import wave
from pathlib import Path

import numpy as np

SR = 48000


def _t(s):
    return np.arange(int(s * SR)) / SR


def _tono(f, s, caida):
    t = _t(s)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * caida)


def _ruido(s, semilla=7):
    return np.random.default_rng(semilla).standard_normal(int(s * SR))


def _paso_bajo(x, corte):
    """Filtro de un polo con corte variable (número o arreglo)."""
    k = 1 - np.exp(-2 * np.pi * np.broadcast_to(corte, x.shape) / SR)
    y, acc = np.empty_like(x), 0.0
    for i in range(len(x)):
        acc += k[i] * (x[i] - acc)
        y[i] = acc
    return y


def whoosh(s=0.45):
    u = _t(s) / s
    return _paso_bajo(_ruido(s), 300 + 5200 * np.sin(np.pi * u) ** 2) * np.sin(np.pi * u) ** 1.6


def pop():
    t = _t(0.12)
    return np.sin(2 * np.pi * (420 * t + 1800 * t ** 2)) * np.exp(-t * 38)


def ding():
    return _tono(1568, 1.1, 4.2) + 0.5 * _tono(3136, 1.1, 6) + 0.25 * _tono(4704, 1.1, 9)


def kaching():
    a = np.zeros(int(1.2 * SR))
    for ini, f in ((0.0, 2093), (0.09, 2794), (0.09, 4186)):
        n = _tono(f, 1.0, 5.5)
        i = int(ini * SR)
        a[i:i + len(n)] += n
    c = _ruido(0.05) * np.exp(-_t(0.05) * 90)
    a[:len(c)] += 0.5 * c
    return a


def tick():
    t = _t(0.05)
    return np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 140)


def impact():
    t = _t(0.9)
    g = np.sin(2 * np.pi * (48 * t + 30 * (1 - np.exp(-t * 18)) / 18 * 6)) * np.exp(-t * 5.5)
    c = _paso_bajo(_ruido(0.9), 900) * np.exp(-t * 26)
    return g + 0.8 * c


def riser(s=1.4):
    u = _t(s) / s
    return _paso_bajo(_ruido(s), 200 + 6000 * u ** 2) * u ** 2 + 0.3 * np.sin(2 * np.pi * (220 * _t(s) + 260 * _t(s) ** 2)) * u ** 2


EFECTOS = {"whoosh": whoosh, "pop": pop, "ding": ding, "kaching": kaching, "tick": tick, "impact": impact, "riser": riser}


def crear(nombre, ruta):
    """nombre admite variantes tipo 'pop-1.wav': cuenta lo que va antes del guion."""
    base = Path(nombre).stem.split("-")[0]
    if base not in EFECTOS:
        raise SystemExit(f"No existe el efecto '{nombre}'. Hay: {', '.join(EFECTOS)}")
    x = EFECTOS[base]()
    x = (x / np.max(np.abs(x)) * 0.8 * 32767).astype(np.int16)
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes(x.tobytes())
    return Path(ruta)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    carpeta = Path(sys.argv[1])
    carpeta.mkdir(parents=True, exist_ok=True)
    for n in EFECTOS:
        print(crear(n, carpeta / f"{n}-1.wav"))
