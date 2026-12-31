"""Piezas que comparten las herramientas: rutas, claves, ffmpeg y duración."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]          # raíz del kit
FUENTES = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
W, H, FPS = 1080, 1920, 30

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8")


def ffmpeg():
    if shutil.which("ffmpeg"):
        return shutil.which("ffmpeg")
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def correr(args, cwd=None):
    """Corre ffmpeg y se detiene con el error si falla."""
    r = subprocess.run([ffmpeg(), "-v", "error", "-y", *map(str, args)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=cwd)
    if r.returncode:
        raise SystemExit(f"ffmpeg falló:\n{r.stderr[-2000:]}")


def duracion(archivo):
    """Segundos de un audio o video."""
    r = subprocess.run([ffmpeg(), "-i", str(archivo)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if "Duration: " not in r.stderr or "Duration: N/A" in r.stderr:
        raise SystemExit(f"No pude leer la duración de {archivo}")
    h, m, s = r.stderr.split("Duration: ")[1].split(",")[0].split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def tiene_audio(archivo):
    r = subprocess.run([ffmpeg(), "-i", str(archivo)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return "Audio:" in r.stderr


def clave(nombre):
    """Lee una clave de la variable de entorno o del .env de la raíz. Nunca la imprime."""
    if os.environ.get(nombre):
        return os.environ[nombre]
    env = RAIZ / ".env"
    if env.exists():
        for linea in env.read_text(encoding="utf-8").splitlines():
            if linea.strip().startswith(nombre + "="):
                valor = linea.split("=", 1)[1].strip().strip('"')
                if valor:
                    return valor
    raise SystemExit(f"Falta {nombre}. Póngala en {env} (copie .env.example).")


def guardar_palabras(ruta, palabras):
    """palabras.json: [{"w": palabra, "a": inicio, "b": fin}]. Lo leen armar_anuncio.py y los subtítulos."""
    Path(ruta).write_text(json.dumps(palabras, ensure_ascii=False, indent=1), encoding="utf-8")
