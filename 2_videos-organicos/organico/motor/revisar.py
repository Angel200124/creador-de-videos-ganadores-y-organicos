"""Revisa los videos finales y, si pasan, los entrega.
  python revisar.py <id>…             solo revisa (medidas, volumen, cuadros negros, voz contra guion, hoja)
  python revisar.py --entregar <id>…  además copia a listos-para-subir con su texto
"""
import difflib, json, pathlib, re, shutil, subprocess, sys, unicodedata

AQUI = pathlib.Path(__file__).resolve().parent
LISTOS = AQUI.parent / "listos-para-subir"
VOLUMEN, MARGEN, PARECIDO = -15.0, 1.5, 0.93
NUMEROS = dict(zip("0 1 2 3 4 5 6 7 8 9 10 12 100".split(), "cero uno dos tres cuatro cinco seis siete ocho nueve diez doce cien".split()))


def correr(*a):
    r = subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(f"{a[0]}: {r.stderr[-300:]}")
    return r.stdout + r.stderr


def limpia(s):
    """Palabras comparables: sin tildes, números en letras y sin distinguir ge/je (Whisper escribe «6», «girafa», «basket» y «carate»)."""
    s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c)).replace("ge", "je").replace("gi", "ji").replace("basket", "basquet").replace("carate", "karate")
    return [NUMEROS.get(p, p) for p in re.sub(r"[^\w ]", " ", s).split()]


def guiones():
    g = AQUI.parent / "guiones"
    return {v["id"]: v for f in [*sorted(g.glob("anteriores/*.json")), *sorted(g.glob("semana-*.json"))] for v in json.loads(f.read_text(encoding="utf-8"))["videos"]}


def revisar(vid, guion, modelo):
    f = AQUI / "salida" / vid / f"{vid}.mp4"; malos = []
    d = json.loads(correr("ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate,pix_fmt,duration", "-of", "json", str(f)))["streams"]
    v = next(s for s in d if "width" in s); a = next(s for s in d if "width" not in s)
    dura = json.loads((f.parent / "tiempos.json").read_text(encoding="utf-8"))["dura"]
    if (v["width"], v["height"], v["r_frame_rate"], v["pix_fmt"], v["codec_name"], a["codec_name"]) != (1080, 1920, "30/1", "yuv420p", "h264", "aac"):
        malos.append(f"formato {v} {a}")
    if abs(float(v["duration"]) - dura) > 0.15 or abs(float(a["duration"]) - dura) > 0.15:
        malos.append(f"duración {v['duration']}/{a['duration']} contra {dura}")
    r = correr("ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-vf", "blackdetect=d=0.2:pix_th=0.04,freezedetect=n=-60dB:d=0.7", "-af", "ebur128=peak=true", "-f", "null", "-")
    vol = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); pico = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
    if abs(vol - VOLUMEN) > MARGEN or pico > -0.5:
        malos.append(f"volumen {vol} LUFS, pico {pico}")
    malos += [x for x in re.findall(r"black_start:[\d.]+ black_end:[\d.]+|freeze_start: [\d.]+", r)]
    dicho = limpia(" ".join(s.text for s in modelo.transcribe(str(f), language="es", beam_size=5)[0])); quiere = limpia(" ".join(guion.get("voz_texto") or guion["voz"]))
    igual = difflib.SequenceMatcher(None, quiere, dicho, autojunk=False).ratio()
    if igual < PARECIDO:
        malos.append(f"voz {igual:.2f}: " + " ".join(dicho))
    correr("ffmpeg", "-y", "-loglevel", "error", "-i", str(f), "-vf", f"fps=18/{dura},scale=216:-1,tile=9x2", "-frames:v", "1", "-q:v", "3", str(f.parent / "final.jpg"))
    print(f"{'MAL' if malos else 'OK '} {vid}: {float(v['duration']):.1f} s, {vol} LUFS, pico {pico}, voz {igual:.2f}, {f.stat().st_size / 1e6:.1f} MB", *malos, sep="\n     " if malos else " ", flush=True)
    return not malos


def main():
    from faster_whisper import WhisperModel
    entregar = "--entregar" in sys.argv; ids = [x for x in sys.argv[1:] if not x.startswith("--")]; g = guiones()
    modelo = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    bien = [i for i in ids if revisar(i, g[i], modelo)]
    if entregar:
        LISTOS.mkdir(exist_ok=True)
        for i in bien:
            shutil.copy2(AQUI / "salida" / i / f"{i}.mp4", LISTOS / f"{i}.mp4")
            (LISTOS / f"{i}.txt").write_text(g[i]["texto"] + "\n\n" + (g[i]["etiquetas"] if isinstance(g[i]["etiquetas"], str) else " ".join(g[i]["etiquetas"])) + "\n", encoding="utf-8")
    sys.exit(len(bien) != len(ids))


if __name__ == "__main__":
    main()
