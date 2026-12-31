"""Panel de aprobación del contenido orgánico. Solo se abre en esta computadora (127.0.0.1).
No publica nada: guarda lo que usted aprueba y deja listo el video y el texto para programar."""
import json, pathlib, re, subprocess, sys, threading, webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

AQUI = pathlib.Path(__file__).resolve().parent
ORG = AQUI.parent
ESTADO, LISTOS, GUIONES = AQUI / "estado.json", ORG / "listos-para-subir", ORG / "guiones"
LETRAS = ORG.parent / "web" / "fonts"
PUERTO, ESTADOS = 8791, {"pendiente", "aprobado", "cambio", "publicado"}
candado = threading.Lock()


def leer(ruta, falta):
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else falta


def semanas():
    estado, sal = leer(ESTADO, {}), []
    for f in sorted(GUIONES.glob("semana-*.json"), key=lambda p: int(re.search(r"\d+", p.stem)[0])):
        d = leer(f, {})
        vids = [{k: v.get(k) for k in ("id", "dia", "tipo", "tema", "producto", "titular", "voz_texto", "texto", "etiquetas", "fecha", "hora")}
                | {"video": (LISTOS / f"{v['id']}.mp4").exists()} | estado.get(v["id"], {}) for v in d["videos"]]
        sal.append({"semana": d["semana"], "videos": vids})
    return {"semanas": sal, "ideas": leer(GUIONES / "ideas-siguientes.json", {"ideas": []})["ideas"]}


def validar(d):
    ids = {v["id"] for s in semanas()["semanas"] for v in s["videos"]}
    if d.get("id") not in ids or d.get("estado") not in ESTADOS:
        raise ValueError("video o estado desconocido")
    nota, fecha, hora = str(d.get("nota", ""))[:600], str(d.get("fecha", "")), str(d.get("hora", ""))
    if fecha:
        datetime.strptime(fecha, "%Y-%m-%d")
    if hora:
        datetime.strptime(hora, "%H:%M")
    return d["id"], {"estado": d["estado"], "nota": nota, "fecha": fecha, "hora": hora, "guardado": datetime.now().isoformat(timespec="minutes")}


class Panel(BaseHTTPRequestHandler):
    def responder(self, cod, cuerpo, tipo="application/json; charset=utf-8", extra=()):
        self.send_response(cod)
        for k, v in (("Content-Type", tipo), ("Content-Length", str(len(cuerpo))), ("Cache-Control", "no-store"), *extra):
            self.send_header(k, v)
        self.end_headers(); self.wfile.write(cuerpo)

    def propio(self):  # solo esta página puede hablar con el panel
        return self.headers.get("Host") in {f"127.0.0.1:{PUERTO}", f"localhost:{PUERTO}"}

    def do_GET(self):
        if not self.propio():
            return self.responder(403, b"{}")
        r = self.path.split("?")[0]
        if r == "/":
            return self.responder(200, (AQUI / "panel.html").read_bytes(), "text/html; charset=utf-8")
        if r == "/api/semanas":
            return self.responder(200, json.dumps(semanas(), ensure_ascii=False).encode())
        if m := re.fullmatch(r"/letra/([\w-]+\.woff2)", r):
            f = LETRAS / m[1]
            return self.responder(200, f.read_bytes(), "font/woff2") if f.exists() else self.responder(404, b"")
        if m := re.fullmatch(r"/video/([\w-]+)\.mp4", r):
            return self.video(LISTOS / f"{m[1]}.mp4")
        self.responder(404, b"{}")

    def video(self, f):
        if not f.exists():
            return self.responder(404, b"")
        datos = f.read_bytes(); n = len(datos); m = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        if not m:
            return self.responder(200, datos, "video/mp4", [("Accept-Ranges", "bytes")])
        a, b = int(m[1]), min(int(m[2] or n - 1), n - 1)
        if a > b:
            return self.responder(416, b"", "video/mp4", [("Content-Range", f"bytes */{n}")])
        self.responder(206, datos[a:b + 1], "video/mp4", [("Accept-Ranges", "bytes"), ("Content-Range", f"bytes {a}-{b}/{n}")])

    def do_POST(self):
        origen = self.headers.get("Origin", "")
        if not self.propio() or origen not in {f"http://127.0.0.1:{PUERTO}", f"http://localhost:{PUERTO}"}:
            return self.responder(403, b"{}")
        try:
            largo = int(self.headers.get("Content-Length", 0))
            if largo > 5000:
                raise ValueError("demasiado largo")
            d = json.loads(self.rfile.read(largo) or b"{}")
            if self.path == "/api/carpeta":
                if d.get("id") and (f := LISTOS / f"{re.sub(r'[^\w-]', '', d['id'])}.mp4").exists():
                    subprocess.Popen(["explorer", "/select,", str(f)])
                else:
                    subprocess.Popen(["explorer", str(LISTOS)])
                return self.responder(200, b'{"ok":true}')
            if self.path != "/api/estado":
                return self.responder(404, b"{}")
            vid, nuevo = validar(d)
            with candado:
                todo = {**leer(ESTADO, {}), vid: nuevo}
                tmp = ESTADO.with_suffix(".tmp"); tmp.write_text(json.dumps(todo, ensure_ascii=False, indent=1), encoding="utf-8"); tmp.replace(ESTADO)
            self.responder(200, json.dumps(nuevo, ensure_ascii=False).encode())
        except (ValueError, KeyError, TypeError) as e:
            self.responder(400, json.dumps({"error": str(e)}, ensure_ascii=False).encode())

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    url = f"http://127.0.0.1:{PUERTO}/"
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PUERTO), Panel)
    except OSError:
        print("El panel ya estaba abierto."); webbrowser.open(url); sys.exit()
    print(f"Panel abierto en {url}\nDeje esta ventana abierta mientras lo usa.")
    if "--sin-navegador" not in sys.argv:
        webbrowser.open(url)
    srv.serve_forever()
