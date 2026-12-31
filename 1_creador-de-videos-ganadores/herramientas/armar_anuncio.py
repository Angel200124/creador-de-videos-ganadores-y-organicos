"""Arma un anuncio vertical 1080x1920 a partir de clips, una voz y un plan `proyecto.json`.

  python armar_anuncio.py trabajos/<producto>/<video>/proyecto.json            final
  python armar_anuncio.py .../proyecto.json --rapido                           prueba rápida
  python armar_anuncio.py .../proyecto.json --tiempos                          solo muestra cuándo se dice cada palabra

Hace: cortes con zoom pegados a la palabra, tarjetas de texto, subtítulos palabra por palabra, logo chico y logo
grande al cierre, precio, línea legal, música baja, efectos y volumen final a -16 LUFS.
Las rutas del plan son relativas a la carpeta del plan (o absolutas). Ejemplo comentado: herramientas/ejemplo/.

Los tiempos ("en", "hasta") pueden ser segundos (4.1) o una palabra de la voz: "@relajarse" es el momento en que
se dice; "@gomitas#2" es la segunda vez que se dice; "@gratis+0.3" le suma 0,3 s.
"""
import argparse
import json
import re
import shutil
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import efectos as sonidos
from comun import FPS, FUENTES, H, RAIZ, W, correr, duracion, tiene_audio

SFX_GHOST = Path.home() / ".claude" / "skills" / "ghost-editor" / "library" / "sfx"
COLORES = {"tarjeta_fondo": "#FFF6F0", "tarjeta_texto": "#8B1E5C", "cierre_fondo": "#C2185B", "cierre_texto": "#FFFFFF",
           "resaltado": "#FFE14D"}
AIRE_FINAL = 1.2
F_NEGRA, F_BOLD, F_EMOJI = "seguibl.ttf", "segoeuib.ttf", "seguiemj.ttf"


# ---------- utilidades ----------
def plano(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if c.isalnum())


def rgb(hexa, alfa=255):
    h = hexa.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (alfa,)


def tiempo(valor, palabras):
    """Número, o "@palabra[#n][+s|-s]" → segundos."""
    if isinstance(valor, (int, float)):
        return float(valor)
    m = re.fullmatch(r"@([^#+\-]+)(?:#(\d+))?([+-][\d.]+)?", valor.strip())
    if not m:
        raise SystemExit(f"Tiempo mal escrito: {valor!r}")
    n = int(m[2] or 1)
    veces = [p["a"] for p in palabras if plano(p["w"]) == plano(m[1])]
    if len(veces) < n:
        raise SystemExit(f"La voz no dice {m[1]!r} {n} vez/veces. Mire los tiempos con --tiempos.")
    return max(0.0, veces[n - 1] + float(m[3] or 0))


def fuente(nombre, tam):
    ruta = FUENTES / nombre
    return ImageFont.truetype(str(ruta if ruta.exists() else FUENTES / "arialbd.ttf"), tam)


def es_emoji(ch):
    return ord(ch) >= 0x2190 and ch not in "·…"


def medir(dib, linea, f_txt, f_emo):
    return sum(dib.textlength(c, font=f_emo if es_emoji(c) else f_txt) for c in linea if c != "\ufe0f")


def escribir(dib, x, y, linea, f_txt, f_emo, color):
    """Letra a letra, para que los emoji salgan a color."""
    for c in linea:
        if c == "\ufe0f":
            continue
        f = f_emo if es_emoji(c) else f_txt
        dib.text((x, y + (4 if es_emoji(c) else 0)), c, font=f, fill=color, embedded_color=es_emoji(c))
        x += dib.textlength(c, font=f)


# ---------- plan ----------
class Plan:
    def __init__(self, ruta):
        self.dir = ruta.resolve().parent
        self.d = json.loads(ruta.read_text(encoding="utf-8"))
        self.build = self.dir / "build"
        self.build.mkdir(exist_ok=True)
        self.color = {**COLORES, **self.d.get("colores", {})}
        self.palabras = json.loads(self.ruta(self.d["palabras"]).read_text(encoding="utf-8")) if self.d.get("palabras") else []
        self.voz = self.ruta(self.d["voz"]) if self.d.get("voz") else None
        self.musica = self.ruta(self.d["musica"]) if self.d.get("musica") else None
        self.logo = self.ruta(self.d["logo"]) if self.d.get("logo") else self._logo_marca()
        self.clips = self.ruta(self.d.get("clips", "clips"), exige=False)
        self.fin = self.d.get("fin") or round(duracion(self.voz) + AIRE_FINAL, 2)
        self.cierre = self.d.get("cierre")
        self.t_cierre = self.t(self.cierre["en"]) if self.cierre else self.fin
        self.cortes = [self._corte(c) for c in self.d["cortes"]]
        self._revisar()

    def ruta(self, r, exige=True):
        p = Path(r)
        p = p if p.is_absolute() else self.dir / p
        if exige and not p.exists():
            raise SystemExit(f"No existe: {p}")
        return p

    def _logo_marca(self):
        p = RAIZ / "mi-marca" / "logo.png"
        if not p.exists():
            print(f"AVISO: sin logo. Ponga su logo en {p} o la ruta en \"logo\".")
            return None
        return p

    def t(self, v):
        return tiempo(v, self.palabras)

    def _corte(self, c):
        z = c.get("zoom", [1.0, 1.06])
        return {"clip": self._clip(c["clip"]), "desde": float(c.get("desde", 0)), "en": self.t(c["en"]), "z": z,
                "c": c.get("centro", [0.5, 0.5]), "audio": c.get("audio", False)}

    def _clip(self, nombre):
        for p in (self.clips / nombre, self.clips / f"{nombre}.mp4", self.dir / nombre):
            if p.is_file():
                return p
        raise SystemExit(f"Falta el clip '{nombre}' en {self.clips}")

    def _revisar(self):
        en = [c["en"] for c in self.cortes]
        if not en or en[0] > 0.01:
            raise SystemExit("El primer corte debe empezar en 0 (\"en\": 0).")
        if en != sorted(en) or len(set(en)) != len(en):
            raise SystemExit(f"Los cortes deben ir en orden y sin repetir tiempo: {en}")
        if en[-1] >= self.fin:
            raise SystemExit(f"El último corte ({en[-1]}) empieza después del final ({self.fin}).")
        for c, sig in zip(self.cortes, en[1:] + [self.fin]):
            sobra = duracion(c["clip"]) - c["desde"] - (sig - c["en"])
            if sobra < -0.04:
                raise SystemExit(f"{c['clip'].name} no alcanza: le faltan {-sobra:.2f} s desde {c['desde']}. "
                                 "Baje \"desde\" o agregue otro corte.")


# ---------- imágenes ----------
def lona():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def tarjeta(p, n, t):
    """Tarjeta con borde, centrada. El tamaño baja solo si no cabe."""
    im, d = lona()
    lineas = t["texto"] if isinstance(t["texto"], list) else [t["texto"]]
    tam, yc = t.get("tam", 70), t.get("y", 360)
    while True:
        f_txt, f_emo = fuente(F_NEGRA, tam), fuente(F_EMOJI, int(tam * 0.86))
        anchos = [medir(d, l, f_txt, f_emo) for l in lineas]
        if max(anchos) + 70 <= W - 80 or tam <= 34:
            break
        tam -= 4
    alto = int(tam * 1.18)
    bw, bh = max(anchos) + 70, alto * len(lineas) + 44
    x0, y0 = (W - bw) / 2, yc - bh / 2
    borde = rgb(p.color["tarjeta_texto"])
    d.rounded_rectangle([x0 + 6, y0 + 10, x0 + bw + 6, y0 + bh + 10], 34, fill=(0, 0, 0, 90))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 34, fill=rgb(p.color["tarjeta_fondo"], 245), outline=borde, width=6)
    for i, (l, a) in enumerate(zip(lineas, anchos)):
        escribir(d, (W - a) / 2, y0 + 18 + i * alto, l, f_txt, f_emo, borde)
    ruta = p.build / f"tarjeta{n:02d}.png"
    im.save(ruta)
    return ruta


def con_logo(p, ancho, xy):
    im, d = lona()
    logo = Image.open(p.logo).convert("RGBA")
    logo = logo.resize((ancho, max(1, int(logo.height * ancho / logo.width))), Image.LANCZOS)
    im.alpha_composite(logo, ((W - ancho) // 2 if xy[0] is None else xy[0], xy[1]))
    return im, d


def png_logo_chico(p):
    """Logo chico arriba a la izquierda y línea legal abajo, durante el video."""
    im, d = con_logo(p, 300, (40, 60)) if p.logo else lona()
    legal = p.d.get("legal", "")
    if legal:
        f = fuente(F_BOLD, 30)
        x = (W - d.textlength(legal, font=f)) / 2
        d.text((x, 1620), legal, font=f, fill=(255, 255, 255, 235), stroke_width=2, stroke_fill=(0, 0, 0, 170))
    im.save(p.build / "fijo.png")
    return p.build / "fijo.png"


def png_cierre(p):
    """Logo grande + tarjeta de precio y envío."""
    capas = []
    if p.logo:
        im, _ = con_logo(p, 620, (None, 100))
        im.save(p.build / "cierre-logo.png")
        capas.append((p.build / "cierre-logo.png", p.t_cierre))
    lineas = [l for l in (p.cierre.get("precio"), p.cierre.get("linea")) if l]
    if lineas:
        im, d = lona()
        tams = [76 if i == 0 and len(lineas) > 1 else 46 for i in range(len(lineas))]
        fs = [(fuente(F_NEGRA, t), fuente(F_EMOJI, int(t * .86))) for t in tams]
        ancho = min(W - 100, max(medir(d, l, *f) for l, f in zip(lineas, fs)) + 90)
        alto = sum(int(t * 1.5) for t in tams) + 60
        x0, y0 = (W - ancho) / 2, p.cierre.get("y", 345)
        d.rounded_rectangle([x0 + 6, y0 + 10, x0 + ancho + 6, y0 + alto + 10], 40, fill=(0, 0, 0, 110))
        d.rounded_rectangle([x0, y0, x0 + ancho, y0 + alto], 40, fill=rgb(p.color["cierre_fondo"], 250))
        y = y0 + 28
        for l, f, t in zip(lineas, fs, tams):
            escribir(d, (W - medir(d, l, *f)) / 2, y, l, *f, rgb(p.color["cierre_texto"]))
            y += int(t * 1.5)
        im.save(p.build / "cierre-precio.png")
        capas.append((p.build / "cierre-precio.png", p.t(p.cierre.get("precio_en", p.t_cierre))))
    return capas


# ---------- subtítulos ----------
def ass_tiempo(t):
    cs = round(max(t, 0) * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def grupos(palabras, maximo=3):
    lista, actual = [], []
    for q in palabras:
        actual.append(q)
        if q["w"][-1] in ",.?!:;…" or len(actual) == maximo:
            lista.append(actual)
            actual = []
    return lista + ([actual] if actual else [])


def subtitulos(p):
    """Grupos de hasta 3 palabras; la que se está diciendo va grande y en color."""
    op = p.d.get("subtitulos", {})
    hasta, y, tam = p.t(op.get("hasta", p.t_cierre)), op.get("y", 1290), op.get("tam", 84)
    r, g_, b = rgb(p.color["resaltado"])[:3]
    activo = rf"{{\c&H{b:02X}{g_:02X}{r:02X}&\fscx112\fscy112}}"
    eventos = []
    lista = grupos(p.palabras)
    for n, g in enumerate(lista):
        sig = lista[n + 1][0]["a"] if n + 1 < len(lista) else p.fin
        for i, q in enumerate(g):
            fin = min(g[i + 1]["a"] if i + 1 < len(g) else min(q["b"] + 0.12, sig), hasta)
            if fin - q["a"] < 0.01:
                continue
            txt = " ".join((activo + w + r"{\r}") if j == i else w
                           for j, w in enumerate(re.sub(r"[¿¡{}]", "", x["w"]).rstrip(",.?!:;…") for x in g))
            eventos.append(f"Dialogue: 0,{ass_tiempo(q['a'])},{ass_tiempo(fin)},Sub,,0,0,0,,{{\\an5\\pos({W // 2},{y})}}{txt}")
    cab = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
           "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           f"Style: Sub,Segoe UI Black,{tam},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    (p.build / "subs.ass").write_text(cab + "\n".join(eventos) + "\n", encoding="utf-8")


# ---------- video ----------
def base(p, rapido):
    lista = []
    fines = [c["en"] for c in p.cortes[1:]] + [p.fin]
    # Los cortes caen en un cuadro exacto: así la suma no se desfasa de la voz.
    q = lambda t: round(t * FPS)
    for k, (c, fin) in enumerate(zip(p.cortes, fines)):
        n = q(fin) - q(c["en"])
        dur, (z0, z1), (cx, cy) = n / FPS, c["z"], c["c"]
        z = f"({z0}+({z1 - z0})*t/{dur:.3f})"
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},"
              f"scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame:flags=lanczos,"
              f"crop={W}:{H}:'(iw-{W})*{cx}':'(ih-{H})*{cy}',setsar=1,unsharp=5:5:0.5:5:5:0.0,"
              f"tpad=stop_mode=clone:stop_duration=0.2,format=yuv420p")
        salida = p.build / f"corte{k:02d}.mp4"
        correr(["-ss", c["desde"], "-i", c["clip"], "-an", "-vf", vf, "-frames:v", n, "-c:v", "libx264",
                "-preset", "veryfast" if rapido else "medium", "-crf", "16", salida])
        lista.append(f"file '{salida.name}'")
    (p.build / "cortes.txt").write_text("\n".join(lista), encoding="utf-8")
    correr(["-f", "concat", "-safe", "0", "-i", "cortes.txt", "-c", "copy", "base.mp4"], cwd=p.build)


def capas(p):
    pngs = [(tarjeta(p, n, t), p.t(t["en"]), p.t(t.get("hasta", p.t_cierre)), True) for n, t in enumerate(p.d.get("tarjetas", []))]
    if p.cierre:
        pngs += [(r, a, p.fin, True) for r, a in png_cierre(p)]
    pngs.append((png_logo_chico(p), 0.0, p.t_cierre, False))
    for r, a, b, _ in pngs:
        if b - a < 0.2:
            raise SystemExit(f"{r.name}: dura {b - a:.2f} s (de {a:.2f} a {b:.2f}). Revise \"en\" y \"hasta\".")
    return pngs


def sonidos_plan(p):
    lista = []
    for e in p.d.get("efectos", []):
        propio, nombre = p.dir / e["archivo"], Path(e["archivo"]).name
        if propio.is_file():
            r = propio
        elif (SFX_GHOST / nombre).is_file():
            r = SFX_GHOST / nombre
        else:
            r = sonidos.crear(nombre, p.build / f"sfx-{Path(nombre).stem}.wav")
        lista.append((r, p.t(e["en"]), e.get("volumen", 0.35)))
    return lista


def final(p, rapido, salida):
    f = FUENTES / F_NEGRA
    if f.exists():
        shutil.copy(f, p.build / F_NEGRA)
    ent, fc, audio, v = ["-i", "base.mp4"], [], [], "[0:v]"
    n = 1
    for k, (png, a, b, anima) in enumerate(capas(p)):
        ent += ["-loop", "1", "-framerate", FPS, "-t", f"{b - a:.3f}", "-i", png]
        d = b - a
        funde = "" if not anima else ",fade=in:st=0:d=0.14:alpha=1" + (f",fade=out:st={d - 0.12:.3f}:d=0.12:alpha=1" if b < p.fin else "")
        fc.append(f"[{n}:v]format=rgba{funde},setpts=PTS-STARTPTS+{a}/TB[p{k}]")
        y = f"'if(lt(t-{a},0.16),45*(1-(t-{a})/0.16),0)'" if anima else "0"
        fc.append(f"{v}[p{k}]overlay=0:{y}:eof_action=pass:enable='between(t,{a},{b})'[v{k}]")
        v, n = f"[v{k}]", n + 1
    fc.append(f"{v}subtitles=subs.ass:fontsdir=.,format=yuv420p[vout]")

    def pista(archivo, filtro, extra=()):
        nonlocal n
        ent.extend([*extra, "-i", archivo])
        nombre = f"[a{n}]"
        fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,{filtro}{nombre}")
        audio.append(nombre)
        n += 1

    if p.voz:
        pista(p.voz, "volume=1.0")
    fines = [c["en"] for c in p.cortes[1:]] + [p.fin]
    for c, fin in zip(p.cortes, fines):
        if c["audio"]:
            if not tiene_audio(c["clip"]):
                raise SystemExit(f"El corte de {c['clip']} pide \"audio\": true, pero ese clip no tiene sonido. Quite esa opción.")
            ms, d = int(c["en"] * 1000), fin - c["en"]
            vol = c["audio"] if isinstance(c["audio"], (int, float)) and c["audio"] is not True else 1.0
            pista(c["clip"], f"atrim=0:{d:.3f},afade=t=in:d=0.02,afade=t=out:st={max(0, d - .03):.3f}:d=0.03,volume={vol},adelay={ms}|{ms}",
                  ("-ss", c["desde"]))
    if p.musica:
        pista(p.musica, f"atrim=0:{p.fin},volume={p.d.get('volumen_musica', 0.13)},afade=t=in:d=0.6,"
                        f"afade=t=out:st={p.fin - 1.2:.2f}:d=1.2", ("-stream_loop", "-1"))
    for r, t, vol in sonidos_plan(p):
        pista(r, f"volume={vol},adelay={int(t * 1000)}|{int(t * 1000)}")
    if not audio:
        raise SystemExit("El plan no tiene sonido: ponga \"voz\", \"musica\" o \"audio\": true en algún corte.")
    fc.append("".join(audio) + f"amix=inputs={len(audio)}:normalize=0:duration=longest,apad,atrim=0:{p.fin},"
                               "loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
    (p.build / "grafo.txt").write_text(";\n".join(fc), encoding="utf-8")
    correr([*ent, "-/filter_complex" if _ffmpeg_nuevo() else "-filter_complex_script", "grafo.txt", "-map", "[vout]", "-map", "[aout]",
            "-t", p.fin, "-r", FPS, "-c:v", "libx264", "-preset", "veryfast" if rapido else "slow", "-crf", "18",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", salida], cwd=p.build)


def _ffmpeg_nuevo():
    """ffmpeg 7.1 cambió -filter_complex_script por -/filter_complex."""
    import subprocess
    from comun import ffmpeg
    m = re.search(r"ffmpeg version n?(\d+)\.(\d+)", subprocess.run([ffmpeg(), "-version"], capture_output=True, text=True).stdout)
    return bool(m) and (int(m[1]), int(m[2])) >= (7, 1)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("proyecto"), a.add_argument("--rapido", action="store_true"), a.add_argument("--tiempos", action="store_true")
    o = a.parse_args()
    ruta = Path(o.proyecto)
    if o.tiempos:
        d = json.loads(ruta.read_text(encoding="utf-8"))
        for q in json.loads((ruta.resolve().parent / d["palabras"]).read_text(encoding="utf-8")):
            print(f"{q['a']:6.2f}  {q['w']}")
        return
    p = Plan(ruta)
    salida = p.ruta(p.d.get("salida", "build/anuncio.mp4"), exige=False)
    salida.parent.mkdir(parents=True, exist_ok=True)
    subtitulos(p)
    base(p, o.rapido)
    final(p, o.rapido, salida)
    print(f"listo: {salida} · {duracion(salida):.1f} s · {len(p.cortes)} cortes")


if __name__ == "__main__":
    main()
