"""Música propia hecha por código: no es de nadie más, se puede usar en anuncios.

  python musica_gratis.py salida.wav segundos [estilo] [bpm] [semilla]

Estilos: cuna reloj espacio madera limpio juego andes piano misterio pop tarde.
Misma semilla = misma música. Usa el sintetizador del motor orgánico."""
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "2_videos-organicos" / "organico" / "motor"))
from sonido import SR, musica  # noqa: E402

ESTILOS = "cuna reloj espacio madera limpio juego andes piano misterio pop tarde".split()


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    salida, segundos = Path(sys.argv[1]), float(sys.argv[2])
    estilo = sys.argv[3] if len(sys.argv) > 3 else "pop"
    bpm = float(sys.argv[4]) if len(sys.argv) > 4 else 104
    semilla = int(sys.argv[5]) if len(sys.argv) > 5 else 7
    if estilo not in ESTILOS:
        raise SystemExit(f"Estilo desconocido: {estilo}. Hay: {', '.join(ESTILOS)}")
    x = musica({"estilo": estilo, "tono": 60, "bpm": bpm, "semilla": semilla, "vol": 1}, segundos)
    x = np.asarray(x) / max(1e-9, float(np.abs(x).max())) * 0.8
    salida.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(salida, SR, (x * 32767).astype(np.int16))
    print(f"{salida}  {len(x) / SR:.1f} s  {estilo}")


if __name__ == "__main__":
    main()
