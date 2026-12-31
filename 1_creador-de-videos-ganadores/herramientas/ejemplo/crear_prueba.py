"""Crea 3 clips de colores y la voz gratuita para probar armar_anuncio.py sin gastar nada: python crear_prueba.py"""
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from comun import correr  # noqa: E402

(AQUI / "clips").mkdir(exist_ok=True)
for nombre, color in (("a", "0x2563EB"), ("b", "0xDB2777"), ("c", "0x059669")):
    correr(["-f", "lavfi", "-i", f"color={color}:s=720x1280:r=24:d=8", "-vf",
            "drawgrid=w=120:h=120:t=3:c=white@0.4,hue=H=0.25*t", "-pix_fmt", "yuv420p", AQUI / "clips" / f"{nombre}.mp4"])
subprocess.run([sys.executable, str(AQUI.parent / "voz_gratis.py"), str(AQUI / "guion.txt"), str(AQUI / "voz.mp3")], check=True)
print("listo: clips/a.mp4, b.mp4, c.mp4 y voz.mp3. Ahora: armar_anuncio.py proyecto.json")
