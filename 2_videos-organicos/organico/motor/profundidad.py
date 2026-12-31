"""Mapa de profundidad de una foto (Depth Anything V2 small, Apache-2.0, gratis, en CPU).
  python profundidad.py <modelo.onnx> <carpeta_salida> nombre=ruta [nombre=ruta ...]
Deja <nombre>.jpg y <nombre>-prof.jpg (blanco = cerca). Con eso la foto se mueve en 2.5D."""
import sys
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

LADO_MAX = 2336
MEDIA, DESVIO = np.array([.485, .456, .406]), np.array([.229, .224, .225])


def leer(ruta: str) -> np.ndarray:
    im = cv2.imdecode(np.fromfile(ruta, np.uint8), cv2.IMREAD_COLOR)
    if im is None:
        raise SystemExit(f"No se pudo leer {ruta}")
    k = min(1, LADO_MAX / max(im.shape[:2]))
    return cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else im


def profundidad(sesion: ort.InferenceSession, im: np.ndarray) -> np.ndarray:
    alto, ancho = im.shape[:2]
    k = 686 / max(alto, ancho)
    red = cv2.resize(im, (round(ancho * k / 14) * 14, round(alto * k / 14) * 14), interpolation=cv2.INTER_AREA)
    x = ((red[..., ::-1] / 255 - MEDIA) / DESVIO).transpose(2, 0, 1)[None].astype(np.float32)
    d = sesion.run(None, {"pixel_values": x})[0][0]
    a, b = np.percentile(d, [.5, 99.5])
    d = np.clip((d - a) / (b - a), 0, 1).astype(np.float32)
    # se agranda un poco lo cercano para que el borde del sujeto no se estire
    d = cv2.dilate(d, np.ones((5, 5)))
    return cv2.GaussianBlur(cv2.resize(d, (ancho // 2, alto // 2), interpolation=cv2.INTER_CUBIC), (0, 0), 2.2)


def guardar(ruta: Path, im: np.ndarray) -> None:
    cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 94])[1].tofile(str(ruta))


def main() -> None:
    modelo, salida, *pares = sys.argv[1:]
    sesion = ort.InferenceSession(modelo, providers=["CPUExecutionProvider"])
    for par in pares:
        nombre, ruta = par.split("=", 1)
        im = leer(ruta)
        guardar(Path(salida) / f"{nombre}.jpg", im)
        guardar(Path(salida) / f"{nombre}-prof.jpg", np.clip(profundidad(sesion, im) * 255, 0, 255).astype(np.uint8))
        print(nombre, im.shape[:2], flush=True)


if __name__ == "__main__":
    main()
