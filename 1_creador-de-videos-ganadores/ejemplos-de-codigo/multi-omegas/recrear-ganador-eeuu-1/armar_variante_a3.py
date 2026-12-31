"""Arma una copia del reel con otra toma A3 ("yo quiero…").

uso: python armar_variante_a3.py <carpeta-variante> <a3.mp4 de 8,0 s> <a3-palabras.json>

- copia reel/ (sin los mp4 pesados de build/) a <carpeta-variante>
- vuelve a unir los 13 clips de voz con la nueva A3 en el 3.er lugar (offset 16 s, así no se corre nada)
  y deja talk.mp4 a -16 LUFS (loudnorm en dos pasadas)
- cambia las palabras de 16–24 s en build/words.whisper.json por las de la nueva A3
- ajusta la toma 3 y los emojis 🙋‍♂️ 🍊 🍓 a las palabras nuevas
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REEL = AQUI / "reel"
CLIPS = ["clip1-A1", "clip3-A2", None, "clip5-A4", "clip6-A5", "clip8-A6", "clip14-A7",
         "clip15-A8", "clip16-A9", "clip17-A10", "clip18-A11", "clip19-A12", "clip20-A13"]
A3_OFFSET = 16.0
A3_LARGO = 8.0
FF = "ffmpeg"


def copiar_reel(destino: Path) -> None:
    if destino.exists():
        shutil.rmtree(destino)
    ignorar = shutil.ignore_patterns("*.mp4", "snap", "snaps")
    shutil.copytree(REEL, destino, ignore=ignorar)
    # los b-roll sí hacen falta (están en assets/broll, son mp4)
    shutil.copytree(REEL / "assets" / "broll", destino / "assets" / "broll", dirs_exist_ok=True)


def unir_voz(destino: Path, a3: Path) -> None:
    entradas = []
    for c in CLIPS:
        entradas += ["-i", str(a3 if c is None else AQUI / "clips-veo-originales" / f"{c}.mp4")]
    filtro = ""
    for i in range(len(CLIPS)):
        filtro += (f"[{i}:v]scale=1080:1920:flags=lanczos,fps=30,setsar=1,format=yuv420p,"
                   f"trim=0:{A3_LARGO},setpts=PTS-STARTPTS[v{i}];" if i == 2 else
                   f"[{i}:v]scale=1080:1920:flags=lanczos,fps=30,setsar=1,format=yuv420p[v{i}];")
        filtro += (f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,"
                   f"atrim=0:{A3_LARGO},asetpts=PTS-STARTPTS[a{i}];" if i == 2 else
                   f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];")
    filtro += "".join(f"[v{i}][a{i}]" for i in range(len(CLIPS)))
    filtro += f"concat=n={len(CLIPS)}:v=1:a=1[v][a]"
    unida = destino / "build" / "voz-unida.mp4"
    subprocess.run([FF, "-v", "error", "-y", *entradas, "-filter_complex", filtro, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-g", "30",
                    "-c:a", "aac", "-b:a", "256k", str(unida)], check=True)
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(unida), "-vn", "-af",
                        "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr, re.S).group(0))
    af = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:"
          f"linear=true,aresample=48000")
    subprocess.run([FF, "-v", "error", "-y", "-i", str(unida), "-c:v", "copy", "-af", af, "-c:a", "aac",
                    "-b:a", "256k", "-movflags", "+faststart", str(destino / "assets" / "talk.mp4")], check=True)
    print("voz unida, LUFS de entrada", m["input_i"])


def cambiar_palabras(destino: Path, palabras_a3: Path) -> list:
    p = destino / "build" / "words.whisper.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    nuevas = json.loads(palabras_a3.read_text(encoding="utf-8"))
    fuera = lambda s: s["start"] < A3_OFFSET - 0.05 or s["start"] >= A3_OFFSET + A3_LARGO
    segs = [s for s in d["segments"] if fuera(s)]
    agregados = []
    for s in nuevas["segments"]:
        ws = [{**w, "start": round(w["start"] + A3_OFFSET, 3), "end": round(w["end"] + A3_OFFSET, 3)}
              for w in s["words"]]
        seg = {"id": 0, "start": ws[0]["start"], "end": ws[-1]["end"],
               "text": " " + " ".join(w["word"].strip() for w in ws), "words": ws}
        agregados.append(seg)
    segs = sorted(segs + agregados, key=lambda s: s["start"])
    for i, s in enumerate(segs):
        s["id"] = i
    d["segments"] = segs
    d["text"] = "".join(s["text"] for s in segs)
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return [w for s in agregados for w in s["words"]]


def ajustar_reel(destino: Path, palabras: list) -> None:
    p = destino / "reel.json"
    r = json.loads(p.read_text(encoding="utf-8"))
    fin = palabras[-1]["end"]
    r["takes"][2] = {"a": A3_OFFSET, "b": round(fin + 0.3, 2), "note": f"A3 variante {destino.name}"}

    def primera(texto, desde=0.0):
        for w in palabras:
            if texto in w["word"].lower() and w["start"] >= desde:
                return w
        raise SystemExit(f"no encuentro '{texto}' en la nueva A3")

    quiero = primera("quiero")
    naranja = primera("naranja")
    fresa = primera("fresa")
    tiempos = {"🙋‍♂️": (quiero["start"], naranja["start"] - 0.6),
               "🍊": (naranja["start"], fresa["start"] - 0.5),
               "🍓": (fresa["start"], round(fin + 0.3, 2))}
    for b in r["beats"]:
        if b.get("type") == "emoji" and b.get("emoji") in tiempos:
            a, z = tiempos[b["emoji"]]
            b["at"], b["to"] = round(a, 2), round(max(z, a + 0.6), 2)
    p.write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
    print("toma 3:", r["takes"][2], "| emojis:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in tiempos.items()})


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    destino, a3, palabras = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve()
    largo = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  str(a3)], capture_output=True, text=True).stdout)
    if largo < A3_LARGO - 0.05:
        raise SystemExit(f"la A3 dura {largo:.2f} s; tiene que durar {A3_LARGO} s")
    copiar_reel(destino)
    unir_voz(destino, a3)
    ajustar_reel(destino, cambiar_palabras(destino, palabras))


if __name__ == "__main__":
    main()
