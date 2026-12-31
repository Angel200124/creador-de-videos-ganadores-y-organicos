"""Voz de ElevenLabs con el tiempo de cada palabra. GASTA créditos: solo con el sí del usuario.

  python voz_eleven.py guion.txt carpeta_salida nombre=voice_id [nombre=voice_id ...]

La clave va en el .env de la raíz (ELEVENLABS_API_KEY) y nunca se imprime.
Ajustes por variable de entorno: STAB=0.45 STYLE=0.35 SPEED=1.0
Para anuncios hace falta un plan de pago: el plan gratis de ElevenLabs no permite uso comercial.
"""
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from comun import clave, guardar_palabras

API = "https://api.elevenlabs.io/v1"
MODELO = "eleven_multilingual_v2"


def ajustes():
    return {"stability": float(os.environ.get("STAB", 0.45)), "similarity_boost": 0.8,
            "style": float(os.environ.get("STYLE", 0.35)), "use_speaker_boost": True,
            "speed": float(os.environ.get("SPEED", 1.0))}


def generar(texto, voice_id):
    cuerpo = json.dumps({"text": texto, "model_id": MODELO, "voice_settings": ajustes()}).encode()
    req = urllib.request.Request(f"{API}/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_128",
                                 data=cuerpo, method="POST",
                                 headers={"xi-api-key": clave("ELEVENLABS_API_KEY"), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}") from None


def palabras(alineacion):
    """Convierte la alineación por letra en palabras con inicio y fin."""
    lista, actual, t0, ult = [], "", None, 0.0
    tiempos = zip(alineacion["characters"], alineacion["character_start_times_seconds"], alineacion["character_end_times_seconds"])
    for letra, a, b in tiempos:
        if letra.isspace():
            if actual:
                lista.append({"w": actual, "a": round(t0, 3), "b": round(ult, 3)})
            actual, t0 = "", None
            continue
        t0 = a if t0 is None else t0
        actual, ult = actual + letra, b
    if actual:
        lista.append({"w": actual, "a": round(t0, 3), "b": round(ult, 3)})
    return lista


def main():
    if len(sys.argv) < 4 or any("=" not in p for p in sys.argv[3:]):
        raise SystemExit(__doc__)
    texto, salida = Path(sys.argv[1]).read_text(encoding="utf-8").strip(), Path(sys.argv[2])
    salida.mkdir(parents=True, exist_ok=True)
    fallos = 0
    for par in sys.argv[3:]:
        nombre, vid = par.split("=", 1)
        try:
            datos = generar(texto, vid)
        except RuntimeError as e:
            fallos += 1
            print(f"{nombre}: FALLO {e}")
            continue
        (salida / f"{nombre}.mp3").write_bytes(base64.b64decode(datos["audio_base64"]))
        lista = palabras(datos["alignment"])
        guardar_palabras(salida / f"{nombre}-palabras.json", lista)
        print(f"{nombre}: {lista[-1]['b']:.1f} s, {len(lista)} palabras")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
