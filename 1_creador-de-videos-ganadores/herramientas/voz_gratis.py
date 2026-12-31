"""Voz GRATIS (Edge TTS) con el tiempo exacto de cada palabra.

  python voz_gratis.py guion.txt voz.mp3 [--voz es-EC-LuisNeural] [--ritmo +8%] [--tono +0Hz]

Deja voz.mp3 y voz-palabras.json. Voces que usamos: es-EC-AndreaNeural (mujer), es-EC-LuisNeural (hombre),
es-MX-JorgeNeural, es-MX-DaliaNeural. Lista completa: `edge-tts --list-voices`.
Si da error 403: `pip install -U edge-tts` (7.3.1 o más nuevo lo corrige).
"""
import argparse
import asyncio
from pathlib import Path

import edge_tts

from comun import duracion, guardar_palabras


async def hablar(texto, voz, ritmo, tono):
    audio, palabras = b"", []
    async for parte in edge_tts.Communicate(texto, voz, rate=ritmo, pitch=tono, boundary="WordBoundary").stream():
        if parte["type"] == "audio":
            audio += parte["data"]
        elif parte["type"] == "WordBoundary":
            a = parte["offset"] / 1e7
            palabras.append({"w": parte["text"], "a": round(a, 3), "b": round(a + parte["duration"] / 1e7, 3)})
    return audio, palabras


def con_puntuacion(texto, palabras):
    """Edge entrega las palabras sin comas ni puntos; se recuperan del guion para cortar bien los subtítulos."""
    trozos, i, salida = texto.split(), 0, []
    limpio = lambda s: "".join(c for c in s.lower() if c.isalnum())
    for p in palabras:
        for j in range(i, min(i + 4, len(trozos))):
            if limpio(trozos[j]) == limpio(p["w"]):
                salida.append({**p, "w": trozos[j]})
                i = j + 1
                break
        else:
            salida.append(p)
    return salida


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("guion"), a.add_argument("salida")
    a.add_argument("--voz", default="es-EC-AndreaNeural"), a.add_argument("--ritmo", default="+8%"), a.add_argument("--tono", default="+0Hz")
    o = a.parse_args()
    texto = " ".join(Path(o.guion).read_text(encoding="utf-8").split())
    audio, palabras = asyncio.run(hablar(texto, o.voz, o.ritmo, o.tono))
    if not palabras:
        raise SystemExit("Edge no devolvió tiempos de palabra. Actualice: pip install -U edge-tts")
    salida = Path(o.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_bytes(audio)
    guardar_palabras(salida.with_name(salida.stem + "-palabras.json"), con_puntuacion(texto, palabras))
    print(f"listo: {salida} · {duracion(salida):.1f} s · {len(palabras)} palabras")


if __name__ == "__main__":
    main()
