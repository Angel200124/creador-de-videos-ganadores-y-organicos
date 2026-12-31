"""Quién mueve la boca: para cada cara (detectada en el primer cuadro) mide el movimiento
de la zona de la boca cada 0,1 s y dibuja una tira de bocas.

  python revisar_bocas.py clip.mp4 salida.jpg [t0 t1]

Sirve para saber si en un clip con dos personas habla la que debe. Usa el detector de caras YuNet que baja la skill
ghost-editor; otra ruta: variable YUNET_MODEL."""
import os
import sys
import cv2
import numpy as np

if len(sys.argv) < 3:
    raise SystemExit(__doc__)
clip, out = sys.argv[1], sys.argv[2]
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
t1 = float(sys.argv[4]) if len(sys.argv) > 4 else 8.0
cap = cv2.VideoCapture(clip)
fps = cap.get(cv2.CAP_PROP_FPS) or 24
frames = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    frames.append(f)
MODEL = os.environ.get("YUNET_MODEL") or os.path.expanduser(
    "~/.claude/skills/ghost-editor/library/models/face_detection_yunet_2023mar.onnx")
if not frames:
    raise SystemExit(f"No pude leer {clip}")
if not os.path.exists(MODEL):
    raise SystemExit(f"Falta el detector de caras: {MODEL}. Instale ghost-editor (instalar.py).")
H0, W0 = frames[0].shape[:2]
yn = cv2.FaceDetectorYN.create(MODEL, "", (W0, H0), 0.5)


def detect(img):
    _, d = yn.detect(img)
    if d is None:
        return []
    res = []
    for r in d:
        if r[2] < 40:
            continue
        mx, my = (r[10] + r[12]) / 2, (r[11] + r[13]) / 2
        w = r[2]
        # caja centrada en la boca
        res.append((int(mx - w * 0.35), int(my - w * 0.22), int(w * 0.7), int(w * 0.44)))
    return sorted(res, key=lambda b: b[0])


faces = detect(frames[0])
if not faces:
    raise SystemExit("No hay caras en el primer cuadro: no hay bocas que revisar.")
print("caras en el cuadro 0 (izq->der):", faces)
step = max(1, int(round(fps / 10)))
tracks = [list(b) for b in faces]
act = [[] for _ in faces]
strips = [[] for _ in faces]
times = []
prev = [None] * len(faces)
for i in range(0, len(frames), step):
    t = i / fps
    f = frames[i]
    det = detect(f)
    for k, tb in enumerate(tracks):
        cx, cy = tb[0] + tb[2] / 2, tb[1] + tb[3] / 2
        best = min(det, key=lambda b: (b[0] + b[2] / 2 - cx) ** 2 + (b[1] + b[3] / 2 - cy) ** 2, default=None)
        if best is not None and abs(best[0] + best[2] / 2 - cx) < tb[2] * 0.6 and abs(best[1] + best[3] / 2 - cy) < tb[3] * 0.6:
            tracks[k] = [int(0.6 * a + 0.4 * b) for a, b in zip(tb, best)]
        x, y, w, h = tracks[k]
        m = f[max(0,y): y + h, max(0,x): x + w]
        m = cv2.resize(m, (90, 60))
        gm = cv2.cvtColor(m, cv2.COLOR_BGR2GRAY).astype(float)
        a = 0.0 if prev[k] is None else float(np.abs(gm - prev[k]).mean())
        prev[k] = gm
        act[k].append(a)
        if t0 <= t <= t1 and (i // step) % 2 == 0:
            strips[k].append(m)
    times.append(t)
for k in range(len(faces)):
    line = " ".join(f"{v:4.1f}" for v in act[k])
    print(f"cara {k} x={faces[k][0]}: media {np.mean(act[k]):.1f}")
# promedio por medio segundo
print("t     " + " ".join(f"cara{k}" for k in range(len(faces))))
for s in np.arange(0, times[-1], 0.5):
    idx = [j for j, t in enumerate(times) if s <= t < s + 0.5]
    print(f"{s:4.1f}  " + "  ".join(f"{np.mean([act[k][j] for j in idx]):5.1f}" for k in range(len(faces))))
rows = [np.hstack(s) for s in strips if s]
if rows:
    wmax = max(r.shape[1] for r in rows)
    rows = [np.pad(r, ((0, 4), (0, wmax - r.shape[1]), (0, 0))) for r in rows]
    cv2.imwrite(out, np.vstack(rows))
