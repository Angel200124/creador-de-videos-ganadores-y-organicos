"""Voz de un guion con el tiempo exacto de cada palabra.

  python voz.py <id|todos>               voz gratuita (Edge)
  python voz.py <id|todos> --silvara     voz ElevenLabs Silvara (GASTA créditos del plan: solo con el sí del usuario)

Deja en salida/<id>/ voz.wav y tiempos.json
"""
import asyncio
import base64
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import edge_tts

MOTOR = Path(__file__).resolve().parent
GUIONES = MOTOR.parent / "guiones"
ENV = MOTOR.parents[2] / ".env"        # .env en la raíz del kit
SILVARA = "n3yMmKmTfVCEM13Kk2lp"
VELOCIDAD = "+10%"
INICIO_S = 0.12        # la voz entra casi con el primer cuadro
PAUSA_S = 0.16         # aire entre frases
COLA_S = 1.1           # tiempo del cierre después de la última palabra
MUESTREO = 48000


def cargar_videos(carpeta=GUIONES):
    for archivo in sorted(carpeta.glob("semana-*.json")):
        datos = json.loads(archivo.read_text(encoding="utf-8"))
        for video in datos["videos"]:
            yield {**video, "voz": video.get("voz", datos["voz"])}


async def _edge(texto, voz, tono="+0Hz", ritmo=VELOCIDAD):
    audio, palabras = b"", []
    async for parte in edge_tts.Communicate(texto, voz, rate=ritmo, pitch=tono, boundary="WordBoundary").stream():
        if parte["type"] == "audio":
            audio += parte["data"]
        elif parte["type"] == "WordBoundary":
            palabras.append((parte["text"], parte["offset"] / 1e7, (parte["offset"] + parte["duration"]) / 1e7))
    return audio, palabras


def frase_edge(texto, voz):
    """voz: nombre, o {"voz","tono","ritmo"} para que hable otro personaje."""
    if isinstance(voz, dict):
        return asyncio.run(_edge(texto, voz["voz"], voz.get("tono", "+0Hz"), voz.get("ritmo", VELOCIDAD)))
    return asyncio.run(_edge(texto, voz))


def clave_eleven():
    """Variable de entorno ELEVENLABS_API_KEY o la línea del .env de la raíz del kit."""
    clave = os.environ.get("ELEVENLABS_API_KEY", "")
    if not clave and ENV.exists():
        clave = next((l.split("=", 1)[1].strip() for l in ENV.read_text(encoding="utf-8").splitlines()
                      if l.startswith("ELEVENLABS_API_KEY=")), "")
    if not clave:
        raise SystemExit(f"Falta ELEVENLABS_API_KEY en {ENV}. Sin --silvara la voz es gratuita (Edge).")
    return clave


def frase_silvara(texto, _voz):
    clave = clave_eleven()
    cuerpo = {"text": texto, "model_id": "eleven_multilingual_v2",
              "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.45, "speed": 1.12}}
    pedido = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{SILVARA}/with-timestamps",
                                    data=json.dumps(cuerpo).encode(),
                                    headers={"xi-api-key": clave, "Content-Type": "application/json"})
    with urllib.request.urlopen(pedido, timeout=120) as r:
        datos = json.loads(r.read())
    letras = datos["alignment"]
    palabras = []
    for m in re.finditer(r"\S+", "".join(letras["characters"])):
        palabras.append((m.group(), letras["character_start_times_seconds"][m.start()],
                         letras["character_end_times_seconds"][m.end() - 1]))
    return base64.b64decode(datos["audio_base64"]), palabras


def a_pcm(audio):
    return subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-ac", "1", "-ar", str(MUESTREO), "-f", "s16le", "-"],
                          input=audio, capture_output=True, check=True).stdout


def con_puntuacion(frase, palabras):
    """Devuelve las palabras tal como se escriben (con signos), con el tiempo que dio el motor."""
    escritas = [p for p in frase.split() if re.search(r"\w", p)]
    if len(escritas) != len(palabras):
        raise SystemExit(f"No coinciden las palabras de: {frase}\n{[p[0] for p in palabras]}")
    return [(e, a, b) for e, (_, a, b) in zip(escritas, palabras)]


def silencio(segundos):
    return b"\0\0" * round(segundos * MUESTREO)


def hacer(video, frase_a_voz):
    pcm, lineas, palabras = silencio(INICIO_S), [], []
    for i, frase in enumerate(video["voz_texto"]):
        audio, tiempos = frase_a_voz(frase, video.get("voces", {}).get(str(i), video["voz"]))
        crudo = a_pcm(audio)
        inicio = len(pcm) / 2 / MUESTREO
        tiempos = con_puntuacion(frase, tiempos)
        fin_habla = tiempos[-1][2]
        crudo = crudo[: 2 * round((fin_habla + 0.12) * MUESTREO)]  # quita el silencio que deja el motor al final
        palabras += [{"p": p, "a": round(inicio + a, 3), "b": round(inicio + b, 3), "l": i} for p, a, b in tiempos]
        lineas.append({"a": round(inicio + tiempos[0][1], 3), "b": round(inicio + fin_habla, 3), "texto": frase})
        pcm += crudo + silencio(video.get("pausas", {}).get(str(i), PAUSA_S))   # "pausas": aire a medida tras una frase
    dura = round(lineas[-1]["b"] + COLA_S, 2)
    carpeta = MOTOR / "salida" / video["id"]
    carpeta.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(MUESTREO), "-ac", "1", "-i", "-",
                    str(carpeta / "voz.wav")], input=pcm, check=True)
    (carpeta / "tiempos.json").write_text(json.dumps(
        {"id": video["id"], "titular": video["titular"], "dura": dura, "lineas": lineas, "palabras": palabras},
        ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{video['id']}: {dura} s, {len(palabras)} palabras")


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    motor = frase_silvara if "--silvara" in sys.argv else frase_edge
    elegidos = [v for v in cargar_videos() if sys.argv[1] in ("todos", v["id"])]
    elegidos = elegidos or [v for v in cargar_videos(GUIONES / "anteriores") if sys.argv[1] == v["id"]]
    if not elegidos:
        raise SystemExit(f"No existe el guion {sys.argv[1]}")
    if motor is frase_silvara:
        print("Créditos aproximados de ElevenLabs:", sum(len(" ".join(v["voz_texto"])) for v in elegidos))
    for v in elegidos:
        hacer(v, motor)


if __name__ == "__main__":
    main()
