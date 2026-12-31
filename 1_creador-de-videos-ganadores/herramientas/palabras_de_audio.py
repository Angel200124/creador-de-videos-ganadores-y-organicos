"""Saca palabras.json de un audio o video ya hablado (clip de Flow, voz de celular…) con Whisper local, gratis.

  python palabras_de_audio.py clip.mp4 [palabras.json] [--modelo medium] [--pista "Marca, WhatsApp"]

La primera vez baja el modelo (medium ≈ 1,5 GB). Ojo: Whisper suele marcar la PRIMERA palabra
0,3 a 0,7 s tarde; si el subtítulo inicial entra tarde, corrija su "a" a mano.
"""
import argparse
from pathlib import Path

from comun import guardar_palabras


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("archivo"), a.add_argument("salida", nargs="?")
    a.add_argument("--modelo", default="medium"), a.add_argument("--pista", default=None), a.add_argument("--idioma", default="es")
    o = a.parse_args()
    from faster_whisper import WhisperModel
    segs, _ = WhisperModel(o.modelo, device="cpu", compute_type="int8").transcribe(
        o.archivo, language=o.idioma, word_timestamps=True, initial_prompt=o.pista, vad_filter=False)
    palabras = [{"w": w.word.strip(), "a": round(w.start, 3), "b": round(w.end, 3)} for s in segs for w in s.words]
    salida = Path(o.salida) if o.salida else Path(o.archivo).with_name(Path(o.archivo).stem + "-palabras.json")
    guardar_palabras(salida, palabras)
    print(f"listo: {salida}\n" + " ".join(p["w"] for p in palabras))


if __name__ == "__main__":
    main()
