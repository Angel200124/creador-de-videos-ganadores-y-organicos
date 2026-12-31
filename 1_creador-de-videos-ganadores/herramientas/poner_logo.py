"""Pone el logo real y la línea legal sobre un video YA terminado (sin tocar lo demás).

  python poner_logo.py entrada.mp4 salida.mp4 [--logo logo.png] [--legal "Suplemento alimenticio."] [--musica m.mp3] [--cierre 2.5]

Logo chico arriba a la izquierda todo el video y grande en los últimos --cierre segundos. Por defecto usa mi-marca/logo.png.
"""
import argparse
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from comun import FUENTES, RAIZ, correr, duracion

CHICO_ANCHO, CHICO_X, CHICO_Y = 230, 40, 240
GRANDE_ANCHO, GRANDE_Y = 760, 1060
LEGAL_Y, LEGAL_TAM = 1450, 27


def png_legal(texto, ruta):
    f = ImageFont.truetype(str(FUENTES / "arial.ttf"), LEGAL_TAM)
    c = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), texto, font=f)
    im = Image.new("RGBA", (c[2] - c[0] + 24, c[3] - c[1] + 16), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12, 6), texto, font=f, fill=(255, 255, 255, 235), stroke_width=2, stroke_fill=(0, 0, 0, 200))
    im.save(ruta)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("entrada"), a.add_argument("salida")
    a.add_argument("--logo", default=str(RAIZ / "mi-marca" / "logo.png")), a.add_argument("--legal", default="")
    a.add_argument("--musica"), a.add_argument("--db", type=float, default=-20), a.add_argument("--cierre", type=float, default=2.5)
    o = a.parse_args()
    for f in (o.entrada, o.logo, *([o.musica] if o.musica else [])):
        if not Path(f).exists():
            raise SystemExit(f"No existe: {f}")
    dur = duracion(o.entrada)
    t = round(dur - o.cierre, 2)
    with tempfile.TemporaryDirectory() as tmp:
        cmd = ["-i", o.entrada, "-loop", "1", "-framerate", "30", "-i", o.logo, "-loop", "1", "-framerate", "30", "-i", o.logo]
        f = (f"[1:v]scale={CHICO_ANCHO}:-1,format=rgba,fade=out:st={t - 0.25}:d=0.25:alpha=1[chico];"
             f"[2:v]scale={GRANDE_ANCHO}:-1,format=rgba,fade=in:st={t}:d=0.35:alpha=1[grande];"
             f"[0:v][chico]overlay={CHICO_X}:{CHICO_Y}:shortest=1[v1];"
             f"[v1][grande]overlay=(W-w)/2:{GRANDE_Y}:enable='gte(t,{t})':shortest=1[v2]")
        ultimo, n = "[v2]", 3
        if o.legal:
            png_legal(o.legal, Path(tmp) / "legal.png")
            cmd += ["-loop", "1", "-framerate", "30", "-i", Path(tmp) / "legal.png"]
            f += f";[v2][{n}:v]overlay=(W-w)/2:{LEGAL_Y}:shortest=1[v3]"
            ultimo, n = "[v3]", n + 1
        audio = "0:a?"
        if o.musica:
            cmd += ["-stream_loop", "-1", "-i", o.musica]
            f += (f";[{n}:a]volume={o.db}dB,afade=t=in:d=0.8,afade=t=out:st={dur - 1.5}:d=1.5,atrim=0:{dur}[bed];"
                  "[0:a][bed]amix=inputs=2:duration=first:normalize=0[a]")
            audio = "[a]"
        f += f";{ultimo}format=yuv420p[v]"
        correr([*cmd, "-filter_complex", f, "-map", "[v]", "-map", audio, "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                "-r", "30", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", dur, o.salida])
    print(f"listo: {o.salida} · {dur:.1f} s · logo grande desde {t}")


if __name__ == "__main__":
    main()
