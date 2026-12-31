"""Pone el nombre de su marca en los videos orgánicos de ejemplo, el panel y los guiones.

  python poner_marca.py "Mi Marca" mimarca     (nombre y hashtag sin #)

Se puede repetir para cambiarla. El logo va aparte, en mi-marca/logo.png, y lo demás en MARCA.md."""
import json
import re
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
BASE = KIT / "2_videos-organicos" / "organico"
ESTADO = KIT / ".marca-actual.json"
TIPOS = {".js", ".json", ".html", ".md", ".cmd", ".py"}
IGNORAR = {"node_modules", "salida", "listos-para-subir", "clips"}


def archivos():
    return [p for p in sorted(BASE.rglob("*")) if p.is_file() and p.suffix in TIPOS and not IGNORAR & set(p.relative_to(BASE).parts)]


def patron(texto: str) -> str:
    return rf"(?<!\w){re.escape(texto)}(?!\w)"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    marca, etiqueta = sys.argv[1].strip(), sys.argv[2].strip().lstrip("#").lower()
    if not re.fullmatch(r"[\w .+-]{2,40}", marca) or not re.fullmatch(r"\w{2,40}", etiqueta):
        raise SystemExit("La marca solo puede llevar letras, números, espacios, punto, + y -. El hashtag, sin espacios.")
    antes = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {"marca": "TU MARCA", "etiqueta": "tumarca"}
    cambios = {}
    for p in archivos():
        texto = p.read_bytes().decode("utf-8")
        nuevo, a = re.subn(patron(antes["marca"]), lambda _: marca, texto)
        nuevo, b = re.subn("#" + re.escape(antes["etiqueta"]) + r"\b", lambda _: "#" + etiqueta, nuevo)
        if a + b:
            cambios[p] = (nuevo, a + b)
    total = sum(n for _, n in cambios.values())
    if "veces" in antes and total != antes["veces"]:
        print(f"OJO: antes había {antes['veces']} menciones de «{antes['marca']}» y ahora {total}. Revise los guiones después.")
    for p, (nuevo, n) in cambios.items():
        p.write_bytes(nuevo.encode("utf-8"))
        print(f"  {n:2}  {p.relative_to(KIT)}")
    ESTADO.write_text(json.dumps({"marca": marca, "etiqueta": etiqueta, "veces": total}, ensure_ascii=False), encoding="utf-8")
    print(f"Listo: {total} menciones cambiadas a «{marca}» y #{etiqueta}.")


if __name__ == "__main__":
    main()
