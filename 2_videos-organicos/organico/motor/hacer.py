"""Hace un video a partir de su escena.
  python hacer.py <id>                 video final (render + sonido + mezcla)
  python hacer.py <id> --hoja [n]      hoja de contactos rápida de n cuadros (12)
  python hacer.py <id> --cuadro 1.5,3  cuadros sueltos en calidad final, lado a lado
  python hacer.py <id> --solo-sonido   rehace solo el sonido sobre la imagen ya hecha
"""
import io, json, os, pathlib, subprocess, sys, threading, time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent            # 2_videos-organicos (para usar las fotos y letras de la web)
FPS, SUB = 30, 8
REINTENTOS = 5                       # cortes seguidos entre Chrome y este programa antes de rendirse
COLGADO = 9                          # código de salida: Chrome dejó de responder, se puede repetir


class Servidor(SimpleHTTPRequestHandler):
    cuadros, ffmpeg, latido = {}, None, 0.0
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".webp": "image/webp"}

    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(RAIZ), **k)

    def do_POST(self):
        datos = self.rfile.read(int(self.headers["Content-Length"]))
        Servidor.latido = time.time(); u = urlparse(self.path)
        if u.path == "/cuadro":
            Servidor.cuadros[parse_qs(u.query)["n"][0]] = datos
        else:
            Servidor.ffmpeg.stdin.write(datos)
        self.send_response(200); self.send_header("Content-Length", "0"); self.end_headers()

    def log_message(self, *a):
        pass


def vigilar(limite=300):
    """Si en 5 minutos no llega ningún cuadro, Chrome se colgó: salir para poder repetir."""
    while True:
        time.sleep(10)
        if Servidor.latido and time.time() - Servidor.latido > limite:
            print("COLGADO: Chrome no responde", flush=True); os._exit(COLGADO)


def pagina(vid):
    """Los videos «cine» (fotos y clips reales) usan lib/real.js; los dibujados en 3D, lib/nucleo.js."""
    return "pagina-real" if "lib/real.js" in (AQUI / "videos" / f"{vid}.js").read_text(encoding="utf-8") else "pagina"


def abrir(vid):
    from playwright.sync_api import sync_playwright
    if not Servidor.latido:
        threading.Thread(target=vigilar, daemon=True).start()
    Servidor.latido = time.time()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Servidor)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    p = sync_playwright().start()
    nav = p.chromium.launch(channel="chrome", headless=True, args=["--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"])
    pag = nav.new_page(viewport={"width": 540, "height": 960})
    avisos = []
    pag.on("console", lambda m: avisos.append(m.text) if m.type in ("error", "warning") else None)
    pag.on("pageerror", lambda e: avisos.append(str(e)))
    pag.set_default_timeout(0)
    pag.goto(f"http://127.0.0.1:{srv.server_port}/organico/motor/{pagina(vid)}.html?v={vid}")
    fin = time.time() + 240
    while time.time() < fin:
        if pag.evaluate("window.fallo||''"):
            sys.exit("FALLO: " + pag.evaluate("window.fallo"))
        if pag.evaluate("!!window.listo"):
            break
        time.sleep(0.2)
    else:
        print("La escena no cargó. " + " | ".join(avisos[:5]), flush=True); os._exit(COLGADO)
    cerrar = lambda: (nav.close(), p.stop(), srv.shutdown())
    return pag, cerrar, avisos


def hoja(vid, tiempos, sub, salida, ancho, columnas):
    from PIL import Image, ImageDraw
    esperar_memoria()
    pag, cerrar, avisos = abrir(vid)
    dura = pag.evaluate("info.dura")
    if isinstance(tiempos, int):
        tiempos = [dura * (i + 0.5) / tiempos for i in range(tiempos)]
    h = ancho * 16 // 9; n = len(tiempos)
    lona = Image.new("RGB", (ancho * min(columnas, n), h * -(-n // columnas)))
    for i, t in enumerate(tiempos):
        pag.evaluate("([t,s,n])=>cuadro(t,s,n)", [t, sub, "x"])
        im = Image.open(io.BytesIO(Servidor.cuadros["x"])).convert("RGB").resize((ancho, h), Image.LANCZOS)
        ImageDraw.Draw(im).text((6, 4), f"{t:.2f}", fill=(255, 0, 255))
        lona.paste(im, (i % columnas * ancho, i // columnas * h)); lona.save(salida, quality=90)
    print(salida, lona.size, "avisos:", list(dict.fromkeys(avisos))[:4], flush=True)
    cerrar()


def ram_libre():
    """MB libres de memoria (Windows)."""
    import ctypes
    class M(ctypes.Structure):
        _fields_ = [("l", ctypes.c_ulong), ("carga", ctypes.c_ulong)] + [(c, ctypes.c_ulonglong) for c in "abcdefg"]
    m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.b // 2**20


def esperar_memoria(minimo=220):
    while (m := ram_libre()) < minimo:
        print(f"memoria baja ({m} MB): espero", flush=True); time.sleep(15)


def codificador(ruta):
    return subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", "-threads", "4",
         "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(ruta)], stdin=subprocess.PIPE)


def huella(vid, carpeta):
    """Si cambia la escena, el motor o la voz, los trozos viejos ya no sirven."""
    import hashlib
    h = hashlib.sha256(str(SUB).encode())
    for f in (AQUI / "videos" / f"{vid}.js", AQUI / "lib" / "nucleo.js", AQUI / "lib" / "real.js", AQUI / "lib" / "papel.js", AQUI / "lib" / "casa.js", AQUI / "lib" / f"{pagina(vid)}.js", carpeta / "tiempos.json"):
        h.update(f.read_bytes())
    return h.hexdigest()[:12]


def filmar(vid, carpeta, trozo=60):
    """Dibuja por trozos de 2 s. Si se corta, repite ese trozo; si se cierra, al volver a correrlo sigue donde iba."""
    from playwright.sync_api import Error as ErrorDeChrome
    dura = json.loads((carpeta / "tiempos.json").read_text(encoding="utf-8"))["dura"]; n = round(dura * FPS)
    dest = carpeta / ("trozos-" + huella(vid, carpeta)); dest.mkdir(exist_ok=True)
    partes = [(a, min(n, a + trozo), dest / f"{a:05d}.mp4") for a in range(0, n, trozo)]
    t0 = time.time(); cortes = 0
    while faltan := [p for p in partes if not p[2].exists()]:
        esperar_memoria()
        pag, cerrar, avisos = abrir(vid)
        (carpeta / "sonidos.json").write_text(json.dumps(pag.evaluate("info"), ensure_ascii=False), encoding="utf-8")
        try:
            for a, b, f in faltan:
                tmp = f.with_suffix(".tmp.mp4"); Servidor.ffmpeg = codificador(tmp)
                pag.evaluate("([a,b,s])=>filmar(a,b,s)", [a, b, SUB])
                Servidor.ffmpeg.stdin.close()
                if Servidor.ffmpeg.wait():
                    sys.exit("ffmpeg falló")
                tmp.replace(f); cortes = 0; print(f"{vid} {b}/{n} cuadros, {time.time() - t0:.0f} s", flush=True)
        except ErrorDeChrome as e:
            cortes += 1; Servidor.ffmpeg.kill(); Servidor.ffmpeg.wait()
            if cortes >= REINTENTOS:
                raise
            print(f"{vid}: se cortó en el cuadro {a} ({str(e).splitlines()[0]}). Repito ese trozo.", flush=True)
        cerrar()
        if avisos:
            print("avisos:", list(dict.fromkeys(avisos))[:4])
    lista = dest / "lista.txt"; lista.write_text("".join(f"file '{f.name}'\n" for *_, f in partes), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", str(lista), "-c", "copy", str(carpeta / "imagen.mp4")], check=True)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    vid = sys.argv[1]; carpeta = AQUI / "salida" / vid
    if not (carpeta / "tiempos.json").exists():      # la imagen se mueve con la voz: sin ella no hay video
        print("Falta la voz: la creo con la gratuita (voz.py)", flush=True)
        subprocess.run([sys.executable, str(AQUI / "voz.py"), vid], check=True)
    if "--hoja" in sys.argv:
        i = sys.argv.index("--hoja"); n = int(sys.argv[i + 1]) if len(sys.argv) > i + 1 else 12
        return hoja(vid, n, 2, carpeta / "hoja.jpg", 270, 6)
    if "--cuadro" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--cuadro") + 1].split(",")]
        return hoja(vid, ts, SUB, carpeta / "cuadros.jpg", 540, 4)
    if "--solo-sonido" not in sys.argv:
        filmar(vid, carpeta)
    Servidor.latido = float('inf')      # el sonido no manda cuadros
    import sonido
    sonido.mezclar(carpeta)


if __name__ == "__main__":
    main()
