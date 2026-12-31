"""Saca los tiempos de cada palabra de una voz (o video) para subtítulos estilo TikTok.

Uso (Python del sistema, que tiene faster-whisper 1.2.1 y el modelo medium en caché):
    python subtitulos_palabras.py voz.mp3 palabras.json [--modelo medium] [--guion guion.txt]

Escribe {"texto": "...", "palabras": [{"palabra": "Hola", "inicio": 0.12, "fin": 0.40}, ...]}
que armar_capcut.py usa en "subtitulos". Todo corre en la PC (nada sale a internet).
Con --guion compara lo que entendió Whisper con el guion y avisa las palabras distintas
(sirve para detectar pronunciaciones malas de la voz: "[Marca]", "magnesio", "gomitas").
"""
import argparse
import difflib
import json
import os
import re
import sys


def transcribir(ruta, modelo):
    from faster_whisper import WhisperModel
    try:  # solo el modelo ya descargado: nunca bajar 1,5 GB sin avisar
        whisper = WhisperModel(modelo, device="cpu", compute_type="int8", local_files_only=True)
    except Exception as error:
        raise RuntimeError(f"El modelo '{modelo}' de Whisper no está en la PC ({error}). "
                           "Pedir permiso al usuario antes de descargarlo.") from error
    segmentos, _info = whisper.transcribe(ruta, language="es", word_timestamps=True,
                                          vad_filter=True, beam_size=5)
    palabras = []
    for segmento in segmentos:
        for w in segmento.words or []:
            texto = w.word.strip()
            if texto:
                palabras.append({"palabra": texto, "inicio": round(w.start, 3), "fin": round(w.end, 3)})
    return palabras


def normalizar(texto):
    return re.findall(r"[a-záéíóúñü0-9]+", texto.lower())


def diferencias_con_guion(palabras, guion):
    oidas = normalizar(" ".join(p["palabra"] for p in palabras))
    esperadas = normalizar(guion)
    avisos = []
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, esperadas, oidas).get_opcodes():
        if op != "equal":
            avisos.append(f"guion: «{' '.join(esperadas[a1:a2])}» → se oye: «{' '.join(oidas[b1:b2])}»")
    return avisos


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Voz -> tiempos por palabra")
    parser.add_argument("audio")
    parser.add_argument("salida")
    parser.add_argument("--modelo", default="medium")
    parser.add_argument("--guion", help="archivo .txt con el texto que debía decir la voz")
    args = parser.parse_args()

    if not os.path.isfile(args.audio):
        print(f"ERROR: no existe el audio {args.audio}")
        return 1
    try:
        palabras = transcribir(args.audio, args.modelo)
    except (RuntimeError, OSError, ValueError) as error:
        print(f"ERROR: {error}")
        return 1
    if not palabras:
        print("ERROR: Whisper no encontró voz en el archivo")
        return 1
    texto = " ".join(p["palabra"] for p in palabras)
    with open(args.salida, "w", encoding="utf-8") as f:
        json.dump({"texto": texto, "palabras": palabras}, f, ensure_ascii=False, indent=1)
    print(f"OK {len(palabras)} palabras, {palabras[-1]['fin']:.1f} s → {args.salida}")
    print(f"Texto: {texto}")
    if args.guion:
        with open(args.guion, encoding="utf-8") as f:
            avisos = diferencias_con_guion(palabras, f.read())
        print("Igual al guion" if not avisos else "REVISAR pronunciación:\n- " + "\n- ".join(avisos))
    return 0


if __name__ == "__main__":
    sys.exit(main())
