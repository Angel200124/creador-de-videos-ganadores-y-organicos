"""Ordena y revisa los clips bajados de Google Flow según el plan de tomas.

tomas.txt: una línea por toma, en orden.
  - Toma con voz: la frase que debe decir, en escritura normal (la marca bien escrita, no como suena).
  - Toma sin voz: empieza con "-" y sigue una descripción corta ("- frasco girando").

Las tomas con voz se emparejan escuchando cada video con Whisper. Las tomas sin voz
se asignan en el orden en que se descargaron. Copia todo como clip1.mp4 ... clipN.mp4.

Uso:
  python ordenar_clips.py <tomas.txt> <carpeta_destino> [--minutos 30] [--origen <carpeta>]
"""
import argparse
import difflib
import glob
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from faster_whisper import WhisperModel

FF = imageio_ffmpeg.get_ffmpeg_exe()
PARECIDO_MINIMO = 0.80   # por debajo, revisar el clip o regenerarlo
PARECIDO_NINGUNO = 0.40  # por debajo, ningún video dice esa frase
PALABRAS_VOZ = 3         # un clip con menos palabras oídas cuenta como "sin voz"
# Palabras que Whisper escribe distinto aunque el clip las diga bien. Agregar aquí las de su marca.
EQUIVALENTES = {"lunecsa": "lunexa", "luneksa": "lunexa", "omegas": "omega", "3": "tres",
                "kits": "kids"}


def norm(texto: str) -> list[str]:
    t = unicodedata.normalize("NFD", texto.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return [EQUIVALENTES.get(p, p) for p in re.findall(r"[a-z0-9]+", t)]


def escuchar(modelo, ruta: str) -> list[str]:
    raw = subprocess.run([FF, "-i", ruta, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True).stdout
    if not raw:
        return []  # clip sin pista de audio
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, _ = modelo.transcribe(audio, language="es", vad_filter=True)  # numpy: no abre archivos aquí
    return norm(" ".join(s.text for s in segs))


def ficha(ruta: str) -> str:
    err = subprocess.run([FF, "-i", ruta], capture_output=True, text=True).stderr
    dur = re.search(r"Duration: ([\d:.]+)", err)
    res = re.search(r"\b(\d{3,4})x(\d{3,4})\b", err)
    return f"{dur.group(1) if dur else '?'} · {res.group(0) if res else '?'}"


def leer_tomas(ruta: str) -> list[tuple[int, bool, str]]:
    lineas = [l.strip() for l in Path(ruta).read_text(encoding="utf-8").splitlines() if l.strip()]
    return [(i, not l.startswith("-"), l.lstrip("- ").strip()) for i, l in enumerate(lineas, 1)]


def emparejar_voz(tomas, oidos):
    """Toma con voz -> video no usado que más se le parece."""
    usados, res = set(), {}
    for i, con_voz, texto in tomas:
        if not con_voz:
            continue
        esperado = norm(texto)
        cands = [(difflib.SequenceMatcher(a=esperado, b=o, autojunk=False).ratio(), v)
                 for v, o in oidos.items() if v not in usados and len(o) >= PALABRAS_VOZ]
        parecido, mejor = max(cands) if cands else (0.0, None)
        if mejor is not None and parecido >= PARECIDO_NINGUNO:
            usados.add(mejor)
        else:
            mejor = None
        res[i] = (mejor, parecido)
    return res, usados


def informe(tomas, voz, mudas, oidos, destino: Path):
    for i, con_voz, texto in tomas:
        video, parecido = voz.get(i, (None, 0.0)) if con_voz else (mudas.get(i), None)
        if video is None:
            print(f"clip{i}: FALTA — {'ningún video dice esta frase' if con_voz else 'no hay más videos sin voz'}"
                  f" ({texto[:60]})")
            continue
        shutil.copy(video, destino / f"clip{i}.mp4")
        base = f"{ficha(video)} · {os.path.basename(video)}"
        if con_voz:
            marca = "OK" if parecido >= PARECIDO_MINIMO else "REVISAR"
            print(f"clip{i}: {marca} parecido {parecido:.2f} · {base}")
            print(f"   oído: {' '.join(oidos[video])}")
            no_oidas = [p for p in norm(texto) if p not in oidos[video]]
            if no_oidas:
                print(f"   no se oyó: {', '.join(no_oidas)}")
        else:
            aviso = f" · OJO, se oye voz: {' '.join(oidos[video])[:80]}" if oidos[video] else ""
            print(f"clip{i}: sin voz ({texto[:40]}) · {base}{aviso}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tomas")
    ap.add_argument("destino")
    ap.add_argument("--minutos", type=float, default=30)
    ap.add_argument("--origen", default=os.path.expanduser(r"~\Downloads"))
    a = ap.parse_args()

    tomas = leer_tomas(a.tomas)
    limite = time.time() - a.minutos * 60
    videos = sorted((f for f in glob.glob(os.path.join(a.origen, "*.mp4")) if os.path.getmtime(f) >= limite),
                    key=os.path.getmtime)
    if not videos:
        sys.exit(f"No hay .mp4 de los últimos {a.minutos:.0f} min en {a.origen}")
    print(f"{len(videos)} videos recientes; {len(tomas)} tomas")

    modelo = WhisperModel("medium", compute_type="int8")
    oidos = {v: escuchar(modelo, v) for v in videos}
    voz, usados = emparejar_voz(tomas, oidos)
    libres = [v for v in videos if v not in usados]  # en orden de descarga
    mudas = dict(zip((i for i, con_voz, _ in tomas if not con_voz), libres))
    usados |= set(mudas.values())

    destino = Path(a.destino)
    destino.mkdir(parents=True, exist_ok=True)
    informe(tomas, voz, mudas, oidos, destino)
    sobrantes = [os.path.basename(v) for v in videos if v not in usados]
    if sobrantes:
        print("sin usar:", ", ".join(sobrantes))
    print("carpeta:", destino)


if __name__ == "__main__":
    main()
