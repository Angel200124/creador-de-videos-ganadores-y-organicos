"""Instala el kit de videos en esta computadora.

  python instalar.py                  skills, repositorios, Python, motor orgánico y CapCut por código
  python instalar.py --programas      además instala con winget lo que falte (ffmpeg, Node, Git, Chrome)
  python instalar.py --conectores     además agrega los conectores MCP a Claude Code
  python instalar.py --completo       además prepara rea-video (~420 MB) para desarmar videos virales
  python instalar.py --solo-skills    solo copia las skills de este kit (no baja nada)
  python instalar.py --revisar        no cambia nada: dice qué está listo y qué falta

Se puede repetir sin miedo. Si ya tenía una skill con el mismo nombre y distinta, la anterior se guarda en
~/.claude/respaldo-skills-kit/<fecha>/ antes de poner la nueva.
"""
import argparse
import filecmp
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

KIT = Path(__file__).resolve().parent
CLAUDE = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
SKILLS, REPOS = CLAUDE / "skills", CLAUDE / "video-repos"
MOTOR = KIT / "2_videos-organicos" / "organico" / "motor"
WIN = os.name == "nt"
AVISOS = []

PROGRAMAS = {  # comando: (para qué, id de winget)
    "ffmpeg": ("cortar y unir video", "Gyan.FFmpeg"),
    "node": ("motor orgánico, Remotion y animaciones", "OpenJS.NodeJS.LTS"),
    "git": ("bajar los repositorios", "Git.Git"),
}

# Repositorios de otras personas: se bajan de su dueño, en la versión que probamos.
# (nombre, url, versión, {skill: carpeta dentro del repositorio})
FUENTES = [
    ("claude-animation-skills", "https://github.com/artemnovitckii/claude-animation-skills",
     "e225238a715e5533c0c8f1579eb159a2b849760a", {s: f"skills/{s}" for s in ("stick-figure", "sims", "vox", "low-poly")}),
    ("explainer-video", "https://github.com/doorlessai/explainer-video",
     "204b6bec0b8b6e8050a1fccdfd36e2de9a115537", {"explainer-video": "skills/explainer-video"}),
    ("line-art-animation", "https://github.com/JDhruv14/line-art-animation",
     "f9be468823ce9efa763be038dca1a90077d2404e", {"line-art-animation": "skills/line-art-animation"}),
    ("papercraft", "https://github.com/xikhar/papercraft",
     "d47993ebd53cb26e9ea9ad8af4a145ef8bfe033b", {"papercraft": "skills/papercraft"}),
    ("rea-video", "https://github.com/JuneYaooo/rea-video",
     "52d2e0a2007272dc565961aba6fd198feba99139", {"rea-video": "skills/rea-video"}),
    ("shorts-studio-skills", "https://github.com/fahniazz/shorts-studio-skills",
     "63b9d9f9f1d3b43b1cd6a882bb12efff76cc15ee", {}),
    ("ghost-editor", "https://github.com/kurbaitaev/ghost-editor",
     "d686153377a24b6cc77b16314b81367cef5dd330", {"ghost-editor": "."}),
    ("video-shotcraft", "https://github.com/Vincentwei1021/video-shotcraft",
     "43bd349a136651865ecfa6ea1cf012f6e957d304", {"video-shotcraft": "."}),
    ("remotion-skills", "https://github.com/remotion-dev/skills",
     "82b4a2d87e24bab5384976b91a8aa2ed3da4162a", {"remotion-best-practices": "skills/remotion-best-practices"}),
    ("seedance", "https://github.com/beshuaxian/higgsfield-seedance2-jineng",
     "83dcb10ee38c9694ac0f455ec55a62f2be3b8a14",
     {"seedance-social-hook": "skills/11-social-hook", "seedance-ecommerce-ad": "skills/07-ecommerce-ad",
      "seedance-product-360": "skills/09-product-360", "seedance-3d-cgi": "skills/02-3d-cgi",
      "seedance-motion-design-ad": "skills/06-motion-design-ad"}),
    ("VectCutAPI", "https://github.com/sun-guannan/VectCutAPI",
     "5ae379b241d3d0a0f703e3095f3f0f96bd263ee4", {}),
]
NODE_REPOS = ("explainer-video", "line-art-animation", "video-shotcraft")
CONECTORES = {"apify": "https://mcp.apify.com", "meta-ads": "https://mcp.facebook.com/ads",
              "firecrawl": "https://mcp.firecrawl.dev/v2/mcp-oauth", "buzzy": "https://mcp.buzzy.now/mcp"}


# ---------- utilidades ----------
def titulo(t):
    print(f"\n=== {t} ===", flush=True)


def ok(t):
    print(f"  ok     {t}", flush=True)


def aviso(t):
    AVISOS.append(t)
    print(f"  AVISO  {t}", flush=True)


def correr(cmd, donde=None, limite=1800):
    """Devuelve (salió bien, últimas líneas). En Windows npm y claude son .cmd: se busca su ruta completa."""
    exe = shutil.which(str(cmd[0])) or str(cmd[0])
    try:
        r = subprocess.run([exe, *map(str, cmd[1:])], cwd=donde, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=limite)
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, str(e)
    return r.returncode == 0, (r.stdout + r.stderr).strip()[-600:]


def informar(resultado, nombre):
    """Imprime ok o guarda el aviso con el error."""
    bien, error = resultado
    ok(nombre) if bien else aviso(f"{nombre} falló: {error[-300:]}")
    return bien


def chrome():
    rutas = [shutil.which("chrome"), shutil.which("google-chrome"),
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    rutas += [Path(os.environ.get(v, "C:/")) / "Google/Chrome/Application/chrome.exe"
              for v in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
    return next((str(r) for r in rutas if r and Path(r).exists()), None)


def iguales(a, b):
    """Misma lista de archivos con el mismo contenido."""
    def lista(d):
        return sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    la = lista(a)
    return la == lista(b) and all(filecmp.cmp(a / f, b / f, shallow=False) for f in la)


def es_enlace(p):
    return p.is_symlink() or (hasattr(p, "is_junction") and p.is_junction())


def quitar_enlace(p):
    """Quita solo el enlace; lo que está al otro lado no se toca."""
    p.unlink() if p.is_symlink() else os.rmdir(p)


def insistir(accion, *args):
    """El antivirus o el indexador de Windows ocupan un archivo recién copiado unos instantes: esperar y repetir."""
    for espera in (0.3, 1, 2, 4, None):
        try:
            return accion(*args)
        except PermissionError:
            if espera is None:
                raise
            time.sleep(espera)


def borrar(carpeta):
    try:
        if carpeta.exists():
            insistir(shutil.rmtree, carpeta)
    except OSError:
        print(f"  (quedó una carpeta temporal que puede borrar: {carpeta})")


def respaldar(destino):
    carpeta = CLAUDE / "respaldo-skills-kit" / time.strftime("%Y-%m-%d_%H%M%S")
    carpeta.mkdir(parents=True, exist_ok=True)
    insistir(os.rename, destino, carpeta / destino.name)
    print(f"  la anterior «{destino.name}» quedó en {carpeta}")


def python_de(venv):
    return venv / ("Scripts/python.exe" if WIN else "bin/python")


def pip(python, *args):
    return correr([python, "-m", "pip", "install", "--disable-pip-version-check", *args], limite=3600)


# ---------- pasos ----------
def paso_programas(instalar):
    titulo("Programas")
    ok(f"Python {sys.version.split()[0]}")
    if sys.version_info[:2] != (3, 12):
        aviso(f"Probado con Python 3.12; aquí hay {sys.version_info[0]}.{sys.version_info[1]}. Si pip falla, instale 3.12.")
    faltan = {c: v for c, v in PROGRAMAS.items() if not shutil.which(c)}
    if not chrome():
        faltan["chrome"] = ("Google Flow y dibujar los videos orgánicos", "Google.Chrome")
    for c in [*PROGRAMAS, "chrome"]:
        if c not in faltan:
            ok(c)
    for c, (uso, wid) in faltan.items():
        if not (instalar and WIN and shutil.which("winget")):
            aviso(f"Falta {c} ({uso}). Instálelo con: winget install -e --id {wid}")
            continue
        print(f"  instalando {c} ({uso})…", flush=True)
        bien, error = correr(["winget", "install", "-e", "--id", wid,
                              "--accept-package-agreements", "--accept-source-agreements"])
        aviso(f"{c} instalado: CIERRE la terminal, ábrala de nuevo y repita el instalador" if bien
              else f"No pude instalar {c}: {error[-160:]}")
    if not shutil.which("claude"):
        aviso("No encuentro el comando «claude» (Claude Code). Se instala desde claude.com/claude-code")


def paso_skills():
    titulo("Skills del kit")
    SKILLS.mkdir(parents=True, exist_ok=True)
    fichas, nuevas = sorted(KIT.glob("*/skills/*/SKILL.md")), 0
    for origen in (f.parent for f in fichas):
        temporal = SKILLS.parent / f".kit-{os.getpid()}-{origen.name}"
        shutil.copytree(origen, temporal, ignore=shutil.ignore_patterns("__pycache__"))
        for archivo in (a for a in temporal.rglob("*") if a.suffix in (".md", ".py")):
            texto = archivo.read_text(encoding="utf-8")
            if "{{KIT}}" in texto:
                archivo.write_text(texto.replace("{{KIT}}", KIT.as_posix()), encoding="utf-8", newline="\n")
        destino = SKILLS / origen.name
        if es_enlace(destino):
            quitar_enlace(destino)
        elif destino.exists():
            if iguales(temporal, destino):
                borrar(temporal)
                continue
            respaldar(destino)
        insistir(os.rename, temporal, destino)
        nuevas += 1
    ok(f"{len(fichas)} skills en {SKILLS} ({nuevas} nuevas o cambiadas)")


def bajar(nombre, url, version):
    destino = REPOS / nombre
    if (destino / ".git").exists():
        bien, actual = correr(["git", "rev-parse", "HEAD"], destino)
        if not (bien and actual == version):
            aviso(f"{nombre}: ya lo tenía en otra versión; lo dejo como está")
        return destino
    if destino.exists():
        aviso(f"{nombre}: la carpeta {destino} existe y no es un repositorio; no la toco")
        return None
    destino.mkdir(parents=True)
    for cmd in (["git", "init", "-q"], ["git", "remote", "add", "origin", url],
                ["git", "fetch", "-q", "--depth", "1", "origin", version], ["git", "checkout", "-q", "FETCH_HEAD"]):
        bien, error = correr(cmd, destino)
        if not bien:
            aviso(f"{nombre}: no se pudo bajar ({error[-160:]}). Borre {destino} y repita el instalador")
            return None
    return destino


def enlazar(origen, destino):
    """Enlace a la skill del repositorio; si Windows no deja, copia."""
    if es_enlace(destino):
        quitar_enlace(destino)
    elif destino.exists():
        if iguales(origen, destino):
            return
        respaldar(destino)
    try:
        if WIN:
            import _winapi
            _winapi.CreateJunction(str(origen), str(destino))
        else:
            destino.symlink_to(origen, target_is_directory=True)
    except OSError:
        shutil.copytree(origen, destino, ignore=shutil.ignore_patterns(".git", "node_modules"))


def paso_repositorios():
    titulo("Repositorios de video (se bajan de su autor)")
    if not shutil.which("git"):
        return aviso("Sin git no puedo bajar los repositorios")
    REPOS.mkdir(parents=True, exist_ok=True)
    for nombre, url, version, skills in FUENTES:
        repo = bajar(nombre, url, version)
        if not repo:
            continue
        for skill, dentro in skills.items():
            origen = (repo / dentro).resolve()
            if (origen / "SKILL.md").exists():
                enlazar(origen, SKILLS / skill)
            else:
                aviso(f"{nombre}: no encuentro la skill {dentro}")
        ok(nombre + (f" → {', '.join('/' + s for s in skills)}" if skills else ""))
    for nombre in NODE_REPOS:
        repo = REPOS / nombre
        if (repo / "package.json").exists() and not (repo / "node_modules").exists() and shutil.which("npm"):
            informar(correr(["npm", "install", "--no-audit", "--no-fund", "--ignore-scripts"], repo),
                     f"dependencias de {nombre}")


def paso_python():
    titulo("Librerías de Python (la primera vez tarda unos minutos)")
    informar(pip(sys.executable, "-r", KIT / "requirements.txt"), "requirements.txt")


def paso_motor():
    titulo("Motor de videos orgánicos")
    if (MOTOR / "node_modules" / "three").exists():
        ok("three.js")
    elif shutil.which("npm"):
        informar(correr(["npm", "ci", "--no-audit", "--no-fund"], MOTOR), "three.js")
    else:
        aviso("Sin Node no puedo instalar three.js")
    if shutil.which("ffmpeg"):
        informar(correr([sys.executable, "-X", "utf8", MOTOR / "material" / "preparar_clips.py"]), "clips de ejemplo")
    else:
        aviso("Sin ffmpeg no puedo preparar los clips")


def paso_capcut():
    titulo("CapCut por código (VectCutAPI)")
    repo = REPOS / "VectCutAPI"
    if not repo.exists():
        return aviso("VectCutAPI no se bajó; la skill capcut-videos no funcionará")
    config = repo / "config.json"
    if not config.exists():
        datos = {"draft_profile": "jianying_pro_10", "is_upload_draft": False, "port": 9001}
        config.write_text(json.dumps(datos, indent=2), encoding="utf-8")
    if not python_de(repo / ".venv").exists():
        if not informar(correr([sys.executable, "-m", "venv", repo / ".venv"]), "entorno de VectCutAPI"):
            return
    informar(pip(python_de(repo / ".venv"), "-r", repo / "requirements.txt"), "VectCutAPI")


def paso_completo():
    titulo("rea-video (desarmar videos virales, ~420 MB)")
    repo = REPOS / "rea-video"
    if not repo.exists():
        return aviso("rea-video no se bajó")
    if not python_de(repo / ".venv").exists():
        if not informar(correr([sys.executable, "-m", "venv", repo / ".venv"]), "entorno de rea-video"):
            return
    informar(pip(python_de(repo / ".venv"), "-e", repo), "rea-video")


def paso_archivos():
    titulo("Sus archivos")
    for origen, destino in ((".env.example", ".env"), ("MARCA.ejemplo.md", "MARCA.md")):
        if (KIT / destino).exists():
            ok(destino)
        else:
            shutil.copy(KIT / origen, KIT / destino)
            print(f"  creado {destino}: llénelo")
    for c in ("mi-marca", "productos", "trabajos"):
        (KIT / c).mkdir(exist_ok=True)
    if not (KIT / "mi-marca" / "logo.png").exists():
        aviso(f"Ponga su logo (PNG sin fondo) en {KIT / 'mi-marca' / 'logo.png'}")


def paso_conectores():
    titulo("Conectores de Claude Code")
    if not shutil.which("claude"):
        return aviso("Sin el comando claude no puedo agregar los conectores")
    for nombre, url in CONECTORES.items():
        if correr(["claude", "mcp", "get", nombre], limite=90)[0]:
            ok(f"{nombre} (ya estaba)")
            continue
        informar(correr(["claude", "mcp", "add", "--transport", "http", "--scope", "user", nombre, url], limite=90),
                 f"{nombre}: falta entrar con SU cuenta (/mcp dentro de Claude)")
    print("  Higgsfield, Canva y Adobe se conectan en claude.ai > Configuración > Conectores. Ver conectores/README.md")


# ---------- revisión ----------
class Revision:
    def __init__(self):
        self.faltan, self.opcional = [], []

    def ver(self, bien, nombre, obligatorio=True):
        print(f"  {'ok    ' if bien else 'FALTA ' if obligatorio else 'opcional'} {nombre}")
        if not bien:
            (self.faltan if obligatorio else self.opcional).append(nombre)

    def skills(self, nombres, de_quien):
        sin = [s for s in nombres if not (SKILLS / s / "SKILL.md").exists()]
        self.ver(not sin, f"{len(nombres) - len(sin)} de {len(nombres)} {de_quien}" + (f"; faltan: {', '.join(sin)}" if sin else ""))

    def paquetes(self):
        from importlib import metadata
        for linea in (KIT / "requirements.txt").read_text(encoding="utf-8").splitlines():
            if "==" not in linea:
                continue
            paquete, version = linea.split("==")
            try:
                puesta = metadata.version(paquete)
            except metadata.PackageNotFoundError:
                self.ver(False, paquete)
                continue
            self.ver(True, f"{paquete} {puesta}" + ("" if puesta == version else f" (probado con {version})"))


def revisar():
    """Comprueba sin cambiar nada. Devuelve cuántas cosas obligatorias faltan."""
    r = Revision()
    titulo("Programas")
    for c in PROGRAMAS:
        r.ver(bool(shutil.which(c)), c)
    r.ver(bool(chrome()), "Google Chrome")
    r.ver(bool(shutil.which("claude")), "Claude Code (comando claude)", False)
    titulo("Skills")
    r.skills(sorted(p.parent.name for p in KIT.glob("*/skills/*/SKILL.md")), "del kit")
    r.skills([s for f in FUENTES for s in f[3]], "de otros autores")
    titulo("Python")
    r.paquetes()
    titulo("Motor orgánico y CapCut")
    r.ver((MOTOR / "node_modules" / "three").exists(), "three.js")
    mp4 = list((MOTOR / "material" / "clips").glob("*.mp4"))
    r.ver(bool(mp4) and all(any(m.with_suffix("").glob("*.jpg")) for m in mp4), f"{len(mp4)} clips preparados")
    r.ver(python_de(REPOS / "VectCutAPI" / ".venv").exists(), "VectCutAPI (CapCut por código)")
    r.ver(python_de(REPOS / "rea-video" / ".venv").exists(), "rea-video (python instalar.py --completo)", False)
    titulo("Sus datos")
    r.ver((KIT / "MARCA.md").exists(), "MARCA.md")
    r.ver((KIT / "mi-marca" / "logo.png").exists(), "mi-marca/logo.png", False)
    env = (KIT / ".env").read_text(encoding="utf-8") if (KIT / ".env").exists() else ""
    r.ver(any(x.startswith("ELEVENLABS_API_KEY=") and len(x) > 25 for x in env.splitlines()), "clave de ElevenLabs", False)
    print(f"\n{'FALTA: ' + '; '.join(r.faltan) if r.faltan else 'TODO LO OBLIGATORIO ESTÁ LISTO'}")
    if r.opcional:
        print("Opcional pendiente: " + "; ".join(r.opcional))
    return len(r.faltan)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for nombre in ("programas", "conectores", "completo", "solo-skills", "revisar"):
        a.add_argument(f"--{nombre}", action="store_true")
    o = a.parse_args()
    if o.revisar:
        sys.exit(1 if revisar() else 0)
    if not o.solo_skills:
        paso_programas(o.programas)
    paso_skills()
    paso_archivos()
    if not o.solo_skills:
        paso_repositorios()
        paso_python()
        paso_motor()
        paso_capcut()
        if o.completo:
            paso_completo()
        if o.conectores:
            paso_conectores()
    titulo("Resumen")
    print("\n".join(f"  - {x}" for x in AVISOS) if AVISOS else "  Sin avisos.")
    print("\nAhora: 1) llene MARCA.md  2) cierre y abra Claude en esta carpeta"
          "\n       3) pegue el texto de PROMPT-PARA-EL-CLAUDE-DE-MI-HERMANO.md"
          "\nComprobar cuando quiera: python instalar.py --revisar")


if __name__ == "__main__":
    main()
