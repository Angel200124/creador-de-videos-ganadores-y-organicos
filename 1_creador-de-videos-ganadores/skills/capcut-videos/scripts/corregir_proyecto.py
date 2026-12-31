"""Deja un proyecto creado por VectCutAPI listo para abrir en CapCut 9.x de Windows.

CapCut rechaza el proyecto ("proviene de una ruta inusual") o lo abre vacío cuando:
  - draft_meta_info.json no tiene ruta, nombre ni id;
  - los medios apuntan a la carpeta temporal dfd_* de VectCutAPI;
  - solo se corrige el draft_content.json de la raíz: CapCut 9.x lee la copia de
    Timelines/<id>/ (y hay respaldos .bak / template*.tmp con la misma línea de tiempo).
Este script corrige TODAS las copias, rehace la ficha tomando como molde un
proyecto real del usuario, separa el id del proyecto del id de la línea de tiempo
y pone el nombre de la línea de tiempo en español.

Uso:  python corregir_proyecto.py "CLAUDE <nombre>"
Solo toca carpetas cuyo nombre empieza con CLAUDE. CapCut debe estar cerrado.
"""
import copy
import glob
import json
import os
import re
import sys
import time
import uuid

DRAFTS_DIR = os.path.expandvars(r"%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft")
SAFE_PREFIX = "CLAUDE "
# Solo "CLAUDE " + caracteres válidos en un nombre de carpeta de Windows (sin \ / : * ? " < > | [ ]).
VALID_NAME = re.compile(r"CLAUDE [^\\/:*?\"<>|\[\]\x00-\x1f]+")
MEDIA_KINDS = {"videos": "video", "audios": "audio", "images": "image"}
CONTENT_NAMES = ("draft_content.json", "draft_content.json.bak", "template.tmp", "template-2.tmp")
TIMELINE_NAME = "Línea de tiempo 01"


def safe_project_dir(project_name):
    """Ruta de un proyecto CLAUDE … o ValueError. Protege los proyectos del usuario.

    Rechaza '..', nombres que no empiezan exactamente con "CLAUDE ", rutas que salen de la
    carpeta de CapCut y nombres que en disco (NTFS no distingue mayúsculas) son otra carpeta.
    """
    if (not VALID_NAME.fullmatch(project_name or "") or ".." in project_name
            or project_name != project_name.rstrip(" .")):
        raise ValueError(f'Nombre no permitido: "{project_name}". Debe ser "CLAUDE <nombre>" sin \\ / : * ? " < > | [ ] ni ".."')
    root = os.path.realpath(DRAFTS_DIR)
    folder = os.path.realpath(os.path.join(root, project_name))
    if os.path.dirname(folder) != root or not os.path.basename(folder).startswith(SAFE_PREFIX):
        raise ValueError(f'"{project_name}" apunta fuera de los proyectos CLAUDE')
    if os.path.isdir(root):
        for entry in os.listdir(root):
            if entry.casefold() == project_name.casefold() and entry != project_name:
                raise ValueError(f'Ya existe la carpeta "{entry}" (mismo nombre con otras mayúsculas): usar otro nombre')
    return folder


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, data):
    """Escritura atómica: un corte a mitad no deja el JSON roto."""
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, path)


def new_id():
    return str(uuid.uuid4()).upper()


def find_reference_project():
    """Devuelve (carpeta, meta, content) de un proyecto real del usuario que CapCut sí abre."""
    for name in sorted(os.listdir(DRAFTS_DIR), reverse=True):
        folder = os.path.join(DRAFTS_DIR, name)
        meta_path = os.path.join(folder, "draft_meta_info.json")
        content_path = os.path.join(folder, "draft_content.json")
        if name.casefold().startswith("claude") or not os.path.isfile(meta_path) or not os.path.isfile(content_path):
            continue
        meta = read_json(meta_path)
        if meta.get("draft_fold_path"):
            return folder, meta, read_json(content_path)
    raise RuntimeError("No hay ningún proyecto real del usuario para usar de molde")


def existing_draft_id(project_name):
    """Usa el id que CapCut ya asignó en root_meta_info.json, si existe."""
    root_path = os.path.join(DRAFTS_DIR, "root_meta_info.json")
    if os.path.isfile(root_path):
        for entry in read_json(root_path).get("all_draft_store", []):
            if entry.get("draft_name") == project_name and entry.get("draft_id"):
                return entry["draft_id"]
    return new_id()


def timeline_copies(folder):
    """Todas las copias de la línea de tiempo (raíz y Timelines/<id>/) que tienen contenido."""
    paths = [os.path.join(folder, n) for n in CONTENT_NAMES]
    for tl_dir in glob.glob(os.path.join(glob.escape(folder), "Timelines", "*")):
        if os.path.isdir(tl_dir):
            paths += [os.path.join(tl_dir, n) for n in CONTENT_NAMES]
    copies = []
    for path in paths:
        if not os.path.isfile(path):
            continue
        try:
            data = read_json(path)
        except (ValueError, UnicodeDecodeError):
            continue
        if data.get("materials") and data.get("duration"):
            copies.append((path, data))
    return copies


def _inside(path, folder_norm):
    try:
        return os.path.commonpath([os.path.normcase(os.path.abspath(path)), folder_norm]) == folder_norm
    except ValueError:  # otra unidad de disco
        return False


def relink_media(content, folder):
    """Repunta al archivo copiado en assets/<tipo>/ todo medio que no esté dentro del proyecto
    (p. ej. la carpeta temporal dfd_* de VectCutAPI, que se borra después)."""
    fixed = []
    folder_norm = os.path.normcase(os.path.abspath(folder))
    for key, sub in MEDIA_KINDS.items():
        for item in content.get("materials", {}).get(key, []):
            path = item.get("path") or ""
            if not path:
                continue
            if _inside(path, folder_norm) and os.path.exists(path):
                continue
            name = os.path.basename(path.replace("\\", "/"))
            # Las imágenes van en materials.videos (tipo photo) pero se copian en assets/image.
            candidates = [os.path.join(folder, "assets", s, name) for s in (sub, "image", "video", "audio")]
            candidate = next((c for c in candidates if os.path.exists(c)), None)
            if candidate is None:
                if os.path.exists(path):
                    continue  # medio externo que VectCutAPI no copió: se deja donde está
                raise FileNotFoundError(f"Falta el medio {name} en assets/")
            item["path"] = candidate.replace("\\", "/")
            fixed.append(os.path.basename(candidate))
    return fixed


def fix_timeline_copies(folder, ref_content):
    copies = timeline_copies(folder)
    if not copies:
        raise RuntimeError("El proyecto no tiene línea de tiempo con contenido")
    fixed = set()
    for path, data in copies:
        fixed.update(relink_media(data, folder))
        for key in ("platform", "last_modified_platform"):
            if key in ref_content:
                data[key] = copy.deepcopy(ref_content[key])
        write_json(path, data)
    return copies[0][1], sorted(fixed), len(copies)


def fix_project_files(folder, ref_folder):
    """Separa el id del proyecto del de la línea de tiempo y pone el nombre en español."""
    for project_path in glob.glob(os.path.join(glob.escape(folder), "Timelines", "project.json*")):
        if project_path.endswith(".tmp"):
            continue
        project = read_json(project_path)
        if project.get("id") == project.get("main_timeline_id"):
            project["id"] = new_id()
        ref_project = os.path.join(ref_folder, "Timelines", "project.json")
        if os.path.isfile(ref_project):
            project["config"] = copy.deepcopy(read_json(ref_project).get("config", project.get("config")))
        for timeline in project.get("timelines", []):
            if "name" in timeline:
                timeline["name"] = TIMELINE_NAME
        write_json(project_path, project)
    layout_path = os.path.join(folder, "timeline_layout.json")
    if os.path.isfile(layout_path):
        layout = read_json(layout_path)
        for dock in layout.get("dockItems", []):
            dock["timelineNames"] = [TIMELINE_NAME for _ in dock.get("timelineNames", [])]
        write_json(layout_path, layout)


def folder_size(folder):
    total = 0
    for root, _dirs, files in os.walk(folder):
        total += sum(os.path.getsize(os.path.join(root, f)) for f in files)
    return total


def build_meta(ref_meta, content, folder, project_name):
    now_us = int(time.time() * 1_000_000)
    meta = copy.deepcopy(ref_meta)
    meta.update({
        "draft_fold_path": folder.replace("\\", "/"),
        "draft_root_path": DRAFTS_DIR.replace("\\", "/"),
        "draft_name": project_name,
        "draft_id": existing_draft_id(project_name),
        "draft_cover": "draft_cover.jpg" if os.path.isfile(os.path.join(folder, "draft_cover.jpg")) else "",
        "tm_duration": content.get("duration", 0),
        "tm_draft_create": now_us,
        "tm_draft_modified": now_us,
        "draft_timeline_materials_size_": folder_size(folder),
    })
    if isinstance(meta.get("draft_materials"), list):
        meta["draft_materials"] = [{**m, "value": []} for m in meta["draft_materials"]]
    return meta


def arreglar(project_name):
    """Corrige el proyecto CLAUDE … y devuelve un resumen. Lo llama armar_capcut.py."""
    folder = safe_project_dir(project_name)
    if not os.path.isdir(folder):
        raise FileNotFoundError(f"No existe el proyecto {folder}")
    ref_folder, ref_meta, ref_content = find_reference_project()
    content, fixed, n_copies = fix_timeline_copies(folder, ref_content)
    fix_project_files(folder, ref_folder)
    for lock in glob.glob(os.path.join(glob.escape(folder), "**", ".locked"), recursive=True):
        os.remove(lock)
    write_json(os.path.join(folder, "draft_meta_info.json"), build_meta(ref_meta, content, folder, project_name))
    return (f"OK {project_name}: {n_copies} copias de la línea de tiempo, "
            f"medios repuntados={len(fixed)}, duración={content.get('duration', 0) / 1e6:.1f}s")


def main():
    if len(sys.argv) != 2:
        print('Uso: python corregir_proyecto.py "CLAUDE <nombre>"')
        return 2
    try:
        print(arreglar(sys.argv[1]))
    except (OSError, RuntimeError, ValueError, KeyError) as error:
        print(f"ERROR: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
