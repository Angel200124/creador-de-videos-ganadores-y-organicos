"""Busca en YouTube los videos cortos que mejor funcionan en el tema de la tienda.

Gratis, sin cuenta y sin clave. Solo lee datos públicos (título, vistas, duración); no baja videos.

Uso:  python buscar_tendencias.py            (todas las búsquedas de temas.json)
Sale: tendencias/AAAA-MM-DD.json  y  tendencias/AAAA-MM-DD.md
"""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import urlencode

import yt_dlp

AQUI = Path(__file__).resolve().parent
DURACION_MAX_S = 95
RESULTADOS_POR_BUSQUEDA = 30
MAX_EN_INFORME = 60
HILOS = 3
# Filtros de la propia página de búsqueda de YouTube: videos cortos subidos este mes o este año.
FILTROS = {"este mes": "EgQIBBgB", "este año": "EgQIBRgB"}
OPCIONES = {"quiet": True, "no_warnings": True, "skip_download": True, "ignoreerrors": True,
            "extract_flat": True, "playlistend": RESULTADOS_POR_BUSQUEDA}


def buscar(pedido):
    """Una búsqueda. No se abre la ficha de cada video: YouTube lo frena con su control antibots y no se esquiva."""
    tema, periodo = pedido
    url = "https://www.youtube.com/results?" + urlencode({"search_query": tema["busqueda"], "sp": FILTROS[periodo]})
    with yt_dlp.YoutubeDL(OPCIONES) as y:
        datos = y.extract_info(url, download=False)
    return [
        {"id": e["id"], "tema": tema["nombre"], "periodo": periodo, "titulo": e.get("title") or "",
         "vistas": e.get("view_count") or 0, "canal": e.get("channel") or "", "duracion": e.get("duration") or 0}
        for e in ((datos or {}).get("entries") or [])
        if e and 0 < (e.get("duration") or 0) <= DURACION_MAX_S
    ]


def limpiar(texto):
    return re.sub(r"[|\n\r]", " ", texto)[:95]


def main():
    temas = json.loads((AQUI / "temas.json").read_text(encoding="utf-8"))
    pedidos = [(t, p) for p in FILTROS for t in temas]
    with ThreadPoolExecutor(HILOS) as grupo:
        resultados = list(grupo.map(buscar, pedidos))
    unicos = {}
    for lista in resultados:
        for v in lista:
            unicos.setdefault(v["id"], v)  # "este mes" va primero y gana si el video sale en los dos
    videos = sorted(unicos.values(), key=lambda v: -v["vistas"])
    if not videos:
        sys.exit("YouTube no devolvió nada: revise internet o actualice yt-dlp (python -m pip install -U yt-dlp)")
    hoy = date.today().isoformat()
    (AQUI / f"{hoy}.json").write_text(json.dumps(videos, ensure_ascii=False, indent=1), encoding="utf-8")
    recientes = [v for v in videos if v["periodo"] == "este mes"]
    informe = [f"# Lo que funciona en el tema, {hoy}", "",
               f"{len(videos)} videos cortos en {len(pedidos)} búsquedas públicas de YouTube."]
    for nombre, lista in (("Subidos este mes", recientes), ("Subidos este año", videos)):
        informe += ["", f"## {nombre}", "", "| Vistas | Dura | Tema | Video |", "|---|---|---|---|"]
        informe += [f"| {v['vistas']:,} | {v['duracion']:.0f} s | {v['tema']} | "
                    f"[{limpiar(v['titulo'])}](https://youtube.com/shorts/{v['id']}) · {limpiar(v['canal'])} |"
                    for v in lista[:MAX_EN_INFORME]]
    (AQUI / f"{hoy}.md").write_text("\n".join(informe) + "\n", encoding="utf-8")
    print(f"{len(videos)} videos ({len(recientes)} de este mes) -> {hoy}.md")


if __name__ == "__main__":
    main()
