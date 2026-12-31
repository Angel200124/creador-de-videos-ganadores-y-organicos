"""Convierte cada clip .mp4 de material/clips en la carpeta de cuadros que lee el motor (clips/<nombre>/001.jpg…, 24 por segundo).

  python motor/material/preparar_clips.py              prepara los que falten
  python motor/material/preparar_clips.py nuevo.mp4    agrega un clip suyo (lo copia, saca su audio y lo prepara)

El .mp4 es lo que se guarda en GitHub; las carpetas de cuadros se pueden borrar y volver a crear.
"""
import pathlib
import shutil
import subprocess
import sys

CLIPS = pathlib.Path(__file__).resolve().parent / "clips"


def ff(*args):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode == 0, r.stderr[-400:]


def preparar(mp4):
    carpeta = CLIPS / mp4.stem
    if carpeta.exists() and any(carpeta.glob("*.jpg")):
        return len(list(carpeta.glob("*.jpg"))), False
    carpeta.mkdir(exist_ok=True)
    bien, error = ff("-i", mp4, "-vf", "fps=24", "-q:v", 2, carpeta / "%03d.jpg")
    if not bien:
        shutil.rmtree(carpeta)
        raise SystemExit(f"{mp4.name}: {error}")
    return len(list(carpeta.glob("*.jpg"))), True


def agregar(ruta):
    origen, destino = pathlib.Path(ruta), CLIPS / (pathlib.Path(ruta).stem + ".mp4")
    if not origen.exists():
        raise SystemExit(f"No existe: {origen}")
    if destino.exists() and destino.resolve() != origen.resolve():
        raise SystemExit(f"Ya hay un clip llamado {destino.name}: cambie el nombre del nuevo.")
    bien, error = ff("-i", origen, "-an", "-vf", "fps=24,scale=1080:-2", "-c:v", "libx264", "-crf", 18, "-pix_fmt", "yuv420p", destino)
    if not bien:
        raise SystemExit(error)
    ff("-i", origen, "-vn", "-ac", 1, "-ar", 48000, CLIPS / f"{destino.stem}.wav")   # sin audio no pasa nada


def main():
    for ruta in sys.argv[1:]:
        agregar(ruta)
    nuevos = 0
    for mp4 in sorted(CLIPS.glob("*.mp4")):
        n, nuevo = preparar(mp4)
        nuevos += nuevo
        print(f"{'preparado' if nuevo else 'ya estaba'}: {mp4.stem} ({n} cuadros)")
    print(f"listo: {nuevos} clips nuevos")


if __name__ == "__main__":
    main()
