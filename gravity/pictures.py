"""Small picture helpers used everywhere: reading and writing (any path, any letters), finding a face, sheets."""
from pathlib import Path

import cv2
import numpy as np

from . import config


def read(path, flags=cv2.IMREAD_COLOR):
    data = np.fromfile(str(path), np.uint8)
    img = cv2.imdecode(data, flags)
    if img is None:
        raise SystemExit(f'This is not a picture I can open: {path}')
    return img


def write(path, img, quality=93):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ext = path.suffix.lower()
    args = [cv2.IMWRITE_JPEG_QUALITY, quality] if ext in ('.jpg', '.jpeg') else []
    ok, buf = cv2.imencode(ext, img, args)
    if not ok:
        raise SystemExit(f'Could not save {path}')
    buf.tofile(str(path))
    return path


def grow_shape(shape, small, big):
    """A cut-out's shape enlarged together with its picture: made larger softly, then drawn to the edges the enlarged picture has (a guided
    filter), only where the shape has an edge. `small`: the picture before, `big`: after."""
    H, W = big.shape[:2]
    a = cv2.resize(shape, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    n = max(1.0, W / small.shape[1])
    r = int(round(2 * n)) * 2 + 1
    g = cv2.cvtColor(big[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    mean = lambda x: cv2.blur(x, (r, r))
    mg = mean(g)
    fine = a
    for _ in range(3):                                   # each round the shape follows the picture's edge more closely
        ma = mean(fine)
        k = (mean(g * fine) - mg * ma) / (mean(g * g) - mg * mg + 2e-4)
        fine = np.clip(mean(k) * g + mean(ma - k * mg), 0, 1)
    fine = np.clip((fine - 0.1) / 0.8, 0, 1)             # the thin veil a guided filter leaves on both sides of an edge
    edge = cv2.GaussianBlur(cv2.dilate(((a > 0.03) & (a < 0.97)).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), n)
    return (np.clip(a * (1 - edge) + fine * edge, 0, 1) * 255).round().astype(np.uint8)


def faces(img, least=0.6, side=640):
    """Every face in the picture, biggest first: {'box': (x, y, w, h), 'points': 5 points (right eye, left eye, nose,
    mouth corners, as the finder gives them), 'sure': 0..1}. `side`: the longest side it is searched at."""
    h, w = img.shape[:2]
    s = side / max(h, w)
    small = cv2.resize(img[..., :3], (max(1, int(w * s)), max(1, int(h * s))))
    d = cv2.FaceDetectorYN.create(config.face_model(), '', (small.shape[1], small.shape[0]), least, 0.3, 50)
    found = d.detect(small)[1]
    out = []
    for r in (found if found is not None else []):
        out.append({'box': tuple(float(v) / s for v in r[:4]), 'points': r[4:14].reshape(5, 2) / s, 'sure': float(r[14])})
    return sorted(out, key=lambda f: -f['box'][2] * f['box'][3])


def face_points(img):
    f = faces(img)
    if not f:
        raise SystemExit('I could not find a face in that picture. Use one where the face is clear and looks at the camera.')
    return f[0]['points']


def screen(a, b):
    return 1 - (1 - a) * (1 - b)


def sheet(tiles, cols, size=(640, 360), labels=None):
    """Pictures side by side in rows, each made the same size, with a small label on each."""
    out = []
    for i, t in enumerate(tiles):
        t = cv2.resize(t[..., :3], size, interpolation=cv2.INTER_AREA)
        if labels:
            cv2.putText(t, str(labels[i]), (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
            cv2.putText(t, str(labels[i]), (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)
        out.append(t)
    while len(out) % cols:
        out.append(np.zeros_like(out[0]))
    return np.vstack([np.hstack(out[i:i + cols]) for i in range(0, len(out), cols)])
