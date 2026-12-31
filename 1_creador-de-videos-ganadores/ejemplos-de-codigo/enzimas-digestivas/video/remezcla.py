import sys, site
from pathlib import Path
sys.path.append(site.getusersitepackages())
sys.path.insert(0, str(Path(__file__).parent))
sys.argv = ['armar.py']
import armar
armar.mezclar()
armar.m.unir(armar.BD / 'video_mudo.mp4', armar.BD / 'mezcla.wav', armar.BD / armar.os.environ.get('SALIDA', 'final.mp4'))
print('remezcla lista', round(armar.TOTAL, 2))
