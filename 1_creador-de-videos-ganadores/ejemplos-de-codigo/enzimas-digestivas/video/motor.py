# Motor de montaje: lee tomas, aplica movimiento y transiciones cuadro por cuadro, mezcla voz, música y efectos.
# No gasta créditos. El guion de montaje (qué toma, cuándo, qué texto) vive en armar.py.
import subprocess, sys, site, wave
from pathlib import Path
sys.path.append(site.getusersitepackages())
import numpy as np
import av
import imageio_ffmpeg
from PIL import Image, ImageFilter

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS, SR = 1080, 1920, 30, 48000
AQUI = Path(__file__).parent


class Lector:
    """Entrega cuadros 1080x1920 de un tramo de video, ya a 30 fps. Rellena sin deformar si el origen no es 9:16 exacto."""

    def __init__(self, ruta, ini, dur, vel=1.0):
        vf = f'setpts=PTS/{vel},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}'
        cmd = [FF, '-v', 'error', '-ss', f'{ini:.3f}', '-t', f'{dur * vel + 0.5:.3f}', '-i', str(ruta), '-vf', vf,
               '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.ult = None

    def siguiente(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3:
            self.ult = Image.frombuffer('RGB', (W, H), b, 'raw', 'RGB', 0, 1)
        return self.ult

    def cerrar(self):
        self.p.stdout.close()
        self.p.kill()


def encuadre(im, z=1.0, fx=0.5, fy=0.5, dx=0, dy=0):
    """Zoom hacia un punto de interés más un desplazamiento en píxeles (sacudida)."""
    if z <= 1.0001 and dx == 0 and dy == 0:
        return im
    z = max(z, 1.0)
    cw, ch = W / z, H / z
    x = min(max(0, fx * W - cw / 2 + dx / z), W - cw)
    y = min(max(0, fy * H - ch / 2 + dy / z), H - ch)
    return im.transform((W, H), Image.EXTENT, (x, y, x + cw, y + ch), Image.BICUBIC)


def separar_rgb(im, px):
    if px < 1:
        return im
    r, g, b = im.split()
    r = r.transform((W, H), Image.AFFINE, (1, 0, -px, 0, 1, 0))
    b = b.transform((W, H), Image.AFFINE, (1, 0, px, 0, 1, 0))
    return Image.merge('RGB', (r, g, b))


def destello(im, a):
    if a <= 0:
        return im
    return Image.blend(im, Image.new('RGB', (W, H), (255, 255, 255)), min(1, a))


def desenfoque_zoom(im, fuerza):
    """Barrido radial de transición: varias copias escaladas mezcladas."""
    if fuerza <= 0.002:
        return im
    arr = np.asarray(im, dtype=np.float32)
    n = 5
    for i in range(1, n):
        z = 1 + fuerza * i / n
        arr += np.asarray(encuadre(im, z), dtype=np.float32)
    return Image.fromarray((arr / n).astype('uint8'))


def desenfoque_vertical(im, fuerza):
    """Barrido tipo whip vertical."""
    if fuerza < 2:
        return im
    arr = np.asarray(im, dtype=np.float32)
    n = 6
    acc = arr.copy()
    for i in range(1, n):
        acc += np.roll(arr, int(fuerza * i / n), axis=0)
    return Image.fromarray((acc / n).astype('uint8'))


_vig = {}


def recuerdo(im, a):
    """Mirada de recuerdo: bordes difuminados, tono cálido, leve brillo. a de 0 a 1."""
    if a <= 0:
        return im
    if 'm' not in _vig:
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * .46) / (H / 2)) ** 2)
        _vig['m'] = np.clip((d - 0.62) / 0.55, 0, 1)[..., None].astype(np.float32)
    b = im.filter(ImageFilter.GaussianBlur(26))
    A = np.asarray(im, dtype=np.float32)
    B = np.asarray(b, dtype=np.float32)
    m = _vig['m'] * a
    out = A * (1 - m) + (B * 0.62 + np.array([70, 42, 18], dtype=np.float32) * 0.38) * m
    glow = np.asarray(im.resize((270, 480)).filter(ImageFilter.GaussianBlur(10)).resize((W, H)), dtype=np.float32)
    out = out * (1 - 0.14 * a) + glow * 0.14 * a + np.array([10, 4, -6], dtype=np.float32) * a
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'))


_grano = None


def grano_telefono(im, seed, fuerza=4.0):
    """Ruido muy fino para esconder el suavizado del reescalado y que se sienta cámara de teléfono."""
    global _grano
    if _grano is None:
        rs = np.random.RandomState(7)
        _grano = rs.normal(0, 1, (H, W, 1)).astype(np.float32)
    k = (seed * 137) % (H // 2)
    g = np.roll(np.roll(_grano, k, axis=0), k * 3 % W, axis=1)
    return Image.fromarray(np.clip(np.asarray(im, dtype=np.float32) + g * fuerza, 0, 255).astype('uint8'))


def nitidez(im):
    return im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=55, threshold=2))


class Salida:
    def __init__(self, ruta):
        cmd = [FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
               '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', str(ruta)]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        self.n = 0

    def poner(self, im):
        self.p.stdin.write(im.convert('RGB').tobytes())
        self.n += 1

    def cerrar(self):
        self.p.stdin.close()
        self.p.wait()


# ------------------------------------------------------------- audio
def leer_audio(ruta):
    c = av.open(str(ruta))
    a = c.streams.audio[0]
    r = av.AudioResampler(format='flt', layout='mono', rate=SR)
    s = []
    for f in c.decode(a):
        for g in r.resample(f):
            s.append(g.to_ndarray().ravel())
    return np.concatenate(s).astype(np.float32)


def audio_veloz(ruta, sp, tmp):
    """Audio del clip acelerado sin cambiar el tono."""
    if abs(sp - 1) < 0.001:
        return leer_audio(ruta)
    sal = Path(tmp) / f'{Path(ruta).stem}_{sp}.wav'
    subprocess.run([FF, '-y', '-v', 'error', '-i', str(ruta), '-vn', '-af', f'atempo={sp}', '-ac', '1', '-ar', str(SR), str(sal)], check=True)
    return leer_audio(sal)


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-7)


def normalizar(x, db=-16.0):
    return x * (10 ** ((db - rms_db(x)) / 20))


def compresor(x, umbral=0.25, razon=3.0):
    env = np.abs(x)
    k = 512
    env = np.convolve(env, np.ones(k) / k, mode='same')
    g = np.ones_like(x)
    m = env > umbral
    g[m] = (umbral + (env[m] - umbral) / razon) / env[m]
    return x * g


def poner(pista, s, t, vol=1.0):
    i = int(t * SR)
    if i >= len(pista) or i < 0:
        return
    n = min(len(s), len(pista) - i)
    pista[i:i + n] += s[:n] * vol


def escribir_wav(ruta, x):
    pico = np.max(np.abs(x)) + 1e-6
    if pico > 0.97:
        x = x * (0.97 / pico)
    with wave.open(str(ruta), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype('<i2').tobytes())


def unir(video, audio, salida):
    subprocess.run([FF, '-y', '-v', 'error', '-i', str(video), '-i', str(audio), '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-ac', '2', '-ar', '44100', '-c:a', 'aac', '-profile:a', 'aac_low', '-b:a', '192k',
                    '-shortest', '-movflags', '+faststart', str(salida)], check=True)
