"""Revisión antes de entregar: hoja de contactos, formato, volumen, partes negras o congeladas y, si se pide, la voz.

  python revisar_anuncio.py video.mp4 [--guion guion.txt] [--cuadros 12]

Deja video-hoja.jpg (una sola imagen con todos los cuadros). Con --guion transcribe con Whisper y dice qué palabras no coinciden.
"""
import argparse
import difflib
import re
import subprocess
import unicodedata
from pathlib import Path

from comun import correr, duracion, ffmpeg

LUFS_MIN, LUFS_MAX, SEG_MAX = -18.5, -13.5, 60


def ff(args):
    return subprocess.run([ffmpeg(), "-hide_banner", *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace").stderr


def plano(t):
    t = unicodedata.normalize("NFD", t.lower())
    return re.findall(r"[a-z0-9]+", "".join(c for c in t if not unicodedata.combining(c)))


def voz_contra_guion(video, guion):
    from faster_whisper import WhisperModel
    segs, _ = WhisperModel("medium", device="cpu", compute_type="int8").transcribe(str(video), language="es")
    dicho, escrito = plano(" ".join(s.text for s in segs)), plano(Path(guion).read_text(encoding="utf-8"))
    difs = [f"guion «{' '.join(escrito[a:b])}» → se oye «{' '.join(dicho[c:d])}»"
            for op, a, b, c, d in difflib.SequenceMatcher(None, escrito, dicho).get_opcodes() if op != "equal"]
    return difflib.SequenceMatcher(None, escrito, dicho).ratio(), difs


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("video"), a.add_argument("--guion"), a.add_argument("--cuadros", type=int, default=12)
    o = a.parse_args()
    v = Path(o.video)
    dur, info, avisos = duracion(v), ff(["-i", v]), []
    linea = next((l for l in info.splitlines() if "Video:" in l), "")
    medida = re.search(r"(\d{3,4})x(\d{3,4})", linea)
    if not medida or (int(medida[1]), int(medida[2])) != (1080, 1920):
        avisos.append(f"no es 1080x1920: {medida and medida[0]}")
    if "yuv420p" not in linea:
        avisos.append("el color no es yuv420p: algunos celulares no lo abren")
    if dur > SEG_MAX:
        avisos.append(f"dura {dur:.0f} s: largo para un anuncio")
    if "Audio:" not in info:
        avisos.append("no tiene sonido")
    else:
        m = re.findall(r"I:\s+(-?[\d.]+) LUFS", ff(["-i", v, "-af", "ebur128", "-f", "null", "-"]))
        lufs = float(m[-1]) if m else -70
        print(f"volumen {lufs} LUFS")
        if not LUFS_MIN <= lufs <= LUFS_MAX:
            avisos.append(f"volumen {lufs} LUFS (lo normal es cerca de -16)")
    det = ff(["-i", v, "-vf", "blackdetect=d=0.2:pic_th=0.98,freezedetect=n=0.001:d=1.2", "-an", "-f", "null", "-"])
    avisos += [f"negro en {t} s" for t in re.findall(r"black_start:([\d.]+)", det)]
    avisos += [f"congelado desde {t} s" for t in re.findall(r"freeze_start: ([\d.]+)", det)]
    hoja, cols = v.with_name(v.stem + "-hoja.jpg"), 4
    correr(["-i", v, "-vf", f"fps={o.cuadros / dur:.5f},scale=270:-2,tile={cols}x{-(-o.cuadros // cols)}", "-frames:v", 1, "-q:v", 3, hoja])
    print(f"{v.name}: {dur:.1f} s · hoja: {hoja}")
    if o.guion:
        parecido, difs = voz_contra_guion(v, o.guion)
        print(f"voz contra guion: {parecido:.0%}")
        avisos += difs if parecido < 0.985 else []
    print("\n".join("REVISAR: " + x for x in avisos) if avisos else "SIN PROBLEMAS TÉCNICOS (falta mirar la hoja y oírlo)")


if __name__ == "__main__":
    main()
