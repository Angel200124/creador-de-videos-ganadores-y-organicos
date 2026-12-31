"""Arma un proyecto de CapCut a partir de un plan JSON, sin tocar la pantalla.

Uso (con el Python de VectCutAPI):
    ~/.claude/video-repos/VectCutAPI/.venv/Scripts/python armar_capcut.py plan.json [--reemplazar] [--solo-validar]

El plan describe tomas, textos, subtítulos palabra por palabra, logo, voz y música
(ver plan_ejemplo.json y SKILL.md). El script:
  1. valida el plan (nombre "CLAUDE …" seguro, archivos, solapes, CapCut cerrado);
  2. arma la línea de tiempo con VectCutAPI usando los efectos de CapCut internacional;
  3. guarda el proyecto en la carpeta de CapCut y corre el corrector (corregir_proyecto);
  4. borra la carpeta temporal de VectCutAPI.
Si algo falla, borra lo que alcanzó a crear y, con --reemplazar, devuelve el proyecto anterior.
Nunca toca proyectos cuyo nombre no empiece con "CLAUDE " (lo garantiza safe_project_dir).
"""
import argparse
import csv
import importlib
import io
import json
import os
import shutil
import subprocess
import sys

from corregir_proyecto import safe_project_dir

VECTCUT = os.environ.get("VECTCUT_DIR") or os.path.expanduser(os.path.join("~", ".claude", "video-repos", "VectCutAPI"))
FFMPEG_BIN = os.path.dirname(shutil.which("ffmpeg") or "")
SCRIPTS = os.path.dirname(os.path.abspath(__file__))
RESPALDOS = os.path.join(VECTCUT, "_respaldos_claude")
MODULOS_EFECTOS = ("add_video_track", "add_image_impl", "add_text_impl", "add_audio_track")
CAPA_PRINCIPAL, CAPA_EXTRA, CAPA_IMAGEN, CAPA_LOGO = 1, 2, 10, 20
MIN_BLOQUE_S = 0.15
HUECO_QUE_SE_RELLENA_S = 0.25
TOLERANCIA_S = 0.001


# ---------- validación ----------

def capcut_abierto() -> bool:
    proceso = subprocess.run(["tasklist", "/NH", "/FO", "CSV"], capture_output=True, text=True, errors="ignore")
    if proceso.returncode != 0:
        raise RuntimeError("No se pudo revisar si CapCut está abierto (tasklist falló)")
    nombres = {fila[0].lower() for fila in csv.reader(io.StringIO(proceso.stdout)) if fila}
    return "capcut.exe" in nombres


def con_rutas_absolutas(plan, base):
    """Copia del plan con todas las rutas de archivos absolutas (el script luego cambia de carpeta)."""
    def absoluta(ruta):
        return os.path.abspath(os.path.join(base, ruta)) if ruta else ruta
    nuevo = dict(plan)
    for clave in ("videos", "imagenes", "audios"):
        nuevo[clave] = [{**item, "archivo": absoluta(item.get("archivo", ""))} for item in plan.get(clave, [])]
    for clave in ("subtitulos", "logo"):
        if plan.get(clave):
            nuevo[clave] = {**plan[clave], "archivo": absoluta(plan[clave].get("archivo", ""))}
    return nuevo


def archivos_del_plan(plan):
    for clave in ("videos", "imagenes", "audios"):
        for item in plan.get(clave, []):
            yield item.get("archivo", "")
    for clave in ("subtitulos", "logo"):
        if plan.get(clave):
            yield plan[clave].get("archivo", "")


def tramos_de_tomas(plan):
    """(pista, en, fin_en_linea) de cada toma, igual que agregar_tomas."""
    cursores = {}
    for toma in plan.get("videos", []):
        pista = toma.get("pista", "main")
        inicio = float(toma.get("inicio", 0))
        fin = float(toma["fin"]) if "fin" in toma else inicio + float(toma.get("duracion", 0))
        velocidad = float(toma.get("velocidad", 1.0)) or 1.0
        en = float(toma.get("en", cursores.get(pista, 0.0)))
        cursores[pista] = en + (fin - inicio) / velocidad
        yield pista, en, cursores[pista]


def solapes(tramos):
    """Mensajes de error si dos tramos de la misma pista se pisan (pyJianYingDraft no lo permite)."""
    por_pista, errores = {}, []
    for pista, en, fin in tramos:
        por_pista.setdefault(pista, []).append((en, fin))
    for pista, lista in por_pista.items():
        lista.sort()
        for (en1, fin1), (en2, _fin2) in zip(lista, lista[1:]):
            if en2 < fin1 - TOLERANCIA_S:
                errores.append(f"En la pista '{pista}' se pisan {en1:.2f}–{fin1:.2f} s y el que empieza en {en2:.2f} s")
    return errores


def validar(plan, reemplazar):
    errores = []
    nombre = plan.get("proyecto", "")
    try:
        carpeta = safe_project_dir(nombre)
        if os.path.isdir(carpeta) and not reemplazar:
            errores.append(f'Ya existe "{nombre}" en CapCut. Usar otro nombre o --reemplazar')
    except ValueError as error:
        errores.append(str(error))
    if not plan.get("videos"):
        errores.append("El plan no tiene tomas en 'videos'")
    for archivo in archivos_del_plan(plan):
        if not archivo or not os.path.isfile(archivo):
            errores.append(f"No existe el archivo: {archivo or '(vacío)'}")
    for i, toma in enumerate(plan.get("videos", [])):
        if "fin" not in toma and "duracion" not in toma:
            errores.append(f"La toma {i + 1} necesita 'fin' o 'duracion'")
        if float(toma.get("velocidad", 1.0)) <= 0:
            errores.append(f"La toma {i + 1} tiene velocidad ≤ 0")
    errores += solapes(tramos_de_tomas(plan))
    from estilos import ESTILOS
    tramos_texto = []
    for t in plan.get("textos", []):
        estilo = t.get("estilo", "gancho")
        if estilo not in ESTILOS:
            errores.append(f"Estilo desconocido '{estilo}'. Hay: {', '.join(ESTILOS)}")
            continue
        en = float(t["en"])
        fin = float(t["fin"]) if "fin" in t else en + float(t.get("duracion", 0))
        tramos_texto.append((t.get("pista", ESTILOS[estilo]["pista"]), en, fin))
    errores += solapes(tramos_texto)
    return errores


# ---------- armado ----------

def preparar_entorno():
    os.chdir(VECTCUT)
    for ruta in (VECTCUT, SCRIPTS):  # SCRIPTS queda primero: sus módulos ganan
        while ruta in sys.path:
            sys.path.remove(ruta)
        sys.path.insert(0, ruta)
    os.environ["PATH"] = FFMPEG_BIN + os.pathsep + os.environ.get("PATH", "")


def usar_efectos_capcut():
    """VectCutAPI elige los efectos de Jianying salvo que IS_CAPCUT_ENV sea True."""
    for nombre in MODULOS_EFECTOS:
        importlib.import_module(nombre).IS_CAPCUT_ENV = True


def duracion_medio(ruta):
    salida = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ruta],
                            capture_output=True, text=True)
    try:
        return float(salida.stdout.strip())
    except ValueError:
        return None


def volumen(item, defecto=1.0):
    if "volumen_db" in item:
        return round(10 ** (float(item["volumen_db"]) / 20), 4)
    return float(item.get("volumen", defecto))


def agregar_tomas(plan, draft_id):
    from add_video_track import add_video_track
    capas = {}
    for toma, (pista, en, _fin_linea) in zip(plan["videos"], tramos_de_tomas(plan)):
        capas.setdefault(pista, CAPA_PRINCIPAL if pista == "main" else CAPA_EXTRA + len(capas))
        inicio = float(toma.get("inicio", 0))
        fin = float(toma["fin"]) if "fin" in toma else inicio + float(toma["duracion"])
        escala = float(toma.get("escala", 1.0))
        add_video_track(video_url=toma["archivo"], start=inicio, end=fin, target_start=en,
                        draft_id=draft_id, track_name=pista, relative_index=capas[pista],
                        speed=float(toma.get("velocidad", 1.0)), volume=volumen(toma, 0.0),
                        scale_x=escala, scale_y=escala,
                        transform_x=float(toma.get("x", 0)), transform_y=float(toma.get("y", 0)),
                        transition=toma.get("transicion"),
                        transition_duration=float(toma.get("transicion_s", 0.3)))
    return max(fin for _p, _e, fin in tramos_de_tomas(plan))


def agregar_imagenes(plan, draft_id):
    from add_image_impl import add_image_impl
    for i, img in enumerate(plan.get("imagenes", [])):
        escala = float(img.get("escala", 1.0))
        add_image_impl(image_url=img["archivo"], start=float(img["en"]), end=float(img["fin"]),
                       draft_id=draft_id, track_name=img.get("pista", f"imagen_{i + 1}"),
                       relative_index=CAPA_IMAGEN + i, scale_x=escala, scale_y=escala,
                       transform_x=float(img.get("x", 0)), transform_y=float(img.get("y", 0)),
                       intro_animation=img.get("animacion"),
                       intro_animation_duration=float(img.get("animacion_s", 0.4)))


def agregar_logo(plan, draft_id, fin_total):
    from add_image_impl import add_image_impl
    from estilos import LOGO_CHICO, LOGO_GRANDE
    logo = plan.get("logo")
    if not logo:
        return
    cierre = min(float(logo.get("cierre_desde", fin_total - 3.0)), fin_total)
    cierre = max(cierre, 0.0)
    for desde, hasta, conf, capa in ((0.0, cierre, LOGO_CHICO, CAPA_LOGO),
                                     (cierre, fin_total, LOGO_GRANDE, CAPA_LOGO + 1)):
        if hasta - desde < MIN_BLOQUE_S:
            continue
        extra = {k: v for k, v in conf.items() if k != "pista"}
        add_image_impl(image_url=logo["archivo"], start=desde, end=hasta, draft_id=draft_id,
                       track_name=conf["pista"], relative_index=capa, **extra)


def agregar_audios(plan, draft_id, fin_total):
    from add_audio_track import add_audio_track
    from draft_cache import DRAFT_CACHE
    for i, aud in enumerate(plan.get("audios", [])):
        pista = aud.get("pista", f"audio_{i + 1}")
        inicio, en = float(aud.get("inicio", 0)), float(aud.get("en", 0))
        if "fin" in aud:
            fin = float(aud["fin"])
        else:  # sin "fin": que no pase del final del video
            total = duracion_medio(aud["archivo"])
            fin = min(inicio + fin_total - en, total) if total else None
        add_audio_track(audio_url=aud["archivo"], start=inicio, end=fin, target_start=en,
                        draft_id=draft_id, volume=volumen(aud), track_name=pista)
        entrada, salida = float(aud.get("fade_in_s", 0)), float(aud.get("fade_out_s", 0))
        if entrada or salida:
            script = DRAFT_CACHE[draft_id]
            segmento = script.tracks[pista].segments[-1]
            segmento.add_fade(int(entrada * 1e6), int(salida * 1e6))
            script.materials.audio_fades.append(segmento.fade)


def texto_con_estilo(texto, estilo_nombre, cambios=None):
    from estilos import ESTILOS, partir_lineas
    params = dict(ESTILOS[estilo_nombre])
    params.update(cambios or {})
    max_letras = params.pop("max_letras")
    pista = params.pop("pista")
    return partir_lineas(texto, max_letras), pista, params


def poner_texto(draft_id, texto, en, fin, estilo, pista=None, cambios=None):
    from add_text_impl import add_text_impl
    contenido, pista_estilo, params = texto_con_estilo(texto, estilo, cambios)
    duracion = fin - en
    for clave in ("intro_duration", "outro_duration"):
        if clave in params:
            params[clave] = min(params[clave], round(duracion * 0.4, 3))
    add_text_impl(text=contenido, start=en, end=fin, draft_id=draft_id,
                  track_name=pista or pista_estilo, **params)


def agregar_textos(plan, draft_id):
    from estilos import y_desde_arriba
    for t in plan.get("textos", []):
        en = float(t["en"])
        fin = float(t["fin"]) if "fin" in t else en + float(t["duracion"])
        cambios = dict(t.get("cambios", {}))
        if "y_pct" in t:
            cambios["transform_y"] = y_desde_arriba(float(t["y_pct"]))
        if "color" in t:
            cambios["font_color"] = t["color"]
        if "tamano" in t:
            cambios["font_size"] = float(t["tamano"])
        poner_texto(draft_id, t["texto"], en, fin, t.get("estilo", "gancho"), t.get("pista"), cambios)


def bloques_de_palabras(palabras, por_bloque):
    """Agrupa palabras de a 'por_bloque' y corta en signos de puntuación."""
    bloque = []
    for p in palabras:
        bloque.append(p)
        ultimo = p["palabra"].rstrip()[-1:]
        if len(bloque) >= por_bloque or (ultimo and ultimo in ".,;:!?¿¡"):
            yield bloque
            bloque = []
    if bloque:
        yield bloque


def agregar_subtitulos(plan, draft_id, fin_total):
    conf = plan.get("subtitulos")
    if not conf:
        return 0
    with open(conf["archivo"], encoding="utf-8") as f:
        palabras = sorted((p for p in json.load(f)["palabras"] if p.get("palabra", "").strip()),
                          key=lambda p: p["inicio"])
    desfase = float(conf.get("desfase_s", 0))
    hasta = min(float(conf.get("hasta_s", fin_total)), fin_total)
    resaltar = {r.lower() for r in conf.get("resaltar", [])}
    bloques = list(bloques_de_palabras(palabras, int(conf.get("palabras_por_bloque", 2))))
    puestos, fin_previo = 0, 0.0
    for i, bloque in enumerate(bloques):
        en = max(round(bloque[0]["inicio"] + desfase, 3), fin_previo)
        fin = bloque[-1]["fin"] + desfase
        if i + 1 < len(bloques):
            siguiente = bloques[i + 1][0]["inicio"] + desfase
            fin = siguiente if siguiente - fin < HUECO_QUE_SE_RELLENA_S else min(fin, siguiente)
        fin = round(min(fin, hasta), 3)
        if fin - en < MIN_BLOQUE_S:
            continue
        texto = " ".join(p["palabra"].strip(" .,;:") for p in bloque)
        if conf.get("mayusculas", True):
            texto = texto.upper()
        limpio = {p["palabra"].strip(" .,;:!?¿¡").lower() for p in bloque}
        estilo = "destacado" if limpio & resaltar else conf.get("estilo", "subtitulo")
        poner_texto(draft_id, texto, en, fin, estilo, pista="subs")
        fin_previo = fin
        puestos += 1
    return puestos


def construir(plan):
    """Línea de tiempo + guardado en CapCut. Devuelve (draft_id, resumen)."""
    from create_draft import get_or_create_draft
    from save_draft_impl import save_draft_impl

    lienzo = plan.get("lienzo", {"ancho": 1080, "alto": 1920})
    if plan.get("efectos", "capcut") == "capcut":
        usar_efectos_capcut()
    draft_id, _script = get_or_create_draft(width=lienzo["ancho"], height=lienzo["alto"])
    try:
        fin_total = agregar_tomas(plan, draft_id)
        agregar_imagenes(plan, draft_id)
        agregar_logo(plan, draft_id, fin_total)
        agregar_audios(plan, draft_id, fin_total)
        agregar_textos(plan, draft_id)
        n_subs = agregar_subtitulos(plan, draft_id, fin_total)
        resultado = save_draft_impl(draft_id, project_name=plan["proyecto"])
        if not resultado.get("draft_url"):  # VectCutAPI dice success aunque falle
            raise RuntimeError(f"VectCutAPI no pudo guardar: {resultado}")
        return draft_id, f"tomas={len(plan['videos'])} textos={len(plan.get('textos', []))} subtítulos={n_subs}"
    finally:
        shutil.rmtree(os.path.join(VECTCUT, draft_id), ignore_errors=True)


def armar(plan):
    """Arma con respaldo: si falla, borra lo creado y devuelve el proyecto anterior."""
    import corregir_proyecto
    carpeta = safe_project_dir(plan["proyecto"])
    respaldo = os.path.join(RESPALDOS, os.path.basename(carpeta))
    if os.path.isdir(carpeta):
        shutil.rmtree(respaldo, ignore_errors=True)
        os.makedirs(RESPALDOS, exist_ok=True)
        shutil.move(carpeta, respaldo)
    try:
        _draft_id, resumen = construir(plan)
        with open(os.path.join(carpeta, "draft_content.json"), encoding="utf-8") as f:
            json.load(f)  # que el proyecto haya quedado escrito y legible
        mensaje = corregir_proyecto.arreglar(plan["proyecto"])
    except Exception:
        if os.path.isdir(carpeta):
            shutil.rmtree(carpeta, ignore_errors=True)
        if os.path.isdir(respaldo):
            shutil.move(respaldo, carpeta)
        raise
    shutil.rmtree(respaldo, ignore_errors=True)
    return f"{mensaje} | {resumen}"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Plan JSON -> proyecto de CapCut")
    parser.add_argument("plan")
    parser.add_argument("--reemplazar", action="store_true", help="pisar un proyecto CLAUDE … existente")
    parser.add_argument("--solo-validar", action="store_true")
    args = parser.parse_args()
    with open(args.plan, encoding="utf-8") as f:
        plan = con_rutas_absolutas(json.load(f), os.path.dirname(os.path.abspath(args.plan)))
    errores = validar(plan, args.reemplazar)
    if not args.solo_validar and capcut_abierto():
        errores.append("CapCut está abierto: pedir al usuario que lo cierre (su autoguardado pisaría el proyecto)")
    if errores:
        print("NO SE ARMÓ:\n- " + "\n- ".join(errores))
        return 1
    if args.solo_validar:
        print(f"Plan válido: {plan['proyecto']}")
        return 0
    preparar_entorno()
    try:
        print(armar(plan))
    except Exception as error:  # se informa en una línea; el proyecto anterior ya quedó restaurado
        print(f"NO SE ARMÓ ({type(error).__name__}): {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
