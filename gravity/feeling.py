"""Which feeling is on a face, as code sees it: a guess to sort pictures by, never a verdict (a look decides).

Two small models: the expression model (16 MB, EmotiEffLib, Apache 2.0; `install.py` fetches it) for the feeling, and, when the
face mover is set up (docs/installation.md), its points model (MIT): 203 points of the face, for how far the mouth and the
eyes are open and how long the face is. Without them the feeling is simply not named."""
import cv2
import numpy as np

from . import config
from .pictures import faces

NAMES = ['anger', 'smirk', 'disgust', 'fear', 'grin', 'calm', 'sad', 'shock']       # the model's order, in Gravity's words
WANTED = ('shock', 'anger', 'grin', 'fear', 'sad', 'smirk', 'disgust', 'calm')

_sess = {}


def _session(path):
    if path not in _sess:
        import onnxruntime as ort
        ort.set_default_logger_severity(3)
        _sess[path] = ort.InferenceSession(path, providers=['CPUExecutionProvider'])
    return _sess[path]


def guess(img, box=None):
    """{'feeling': 'anger', 'sure': 0.91, 'all': {...}} for the biggest face (or the one in `box`); {} when it cannot tell."""
    model = config.expression_model()
    if not model:
        return {}
    if box is None:
        f = faces(img, side=min(1280, max(img.shape[:2])))
        if not f:
            return {}
        box = f[0]['box']
    x, y, w, h = box
    crop = img[max(0, int(y - .05 * h)):int(y + h * 1.05), max(0, int(x - .08 * w)):int(x + w * 1.08), :3]
    if not crop.size:
        return {}
    c = cv2.resize(crop[..., ::-1], (224, 224), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    c = (c - [.485, .456, .406]) / [.229, .224, .225]
    s = _session(model)
    o = s.run(None, {s.get_inputs()[0].name: c.transpose(2, 0, 1)[None].astype(np.float32)})[0][0][:8]
    p = np.exp(o - o.max())
    p /= p.sum()
    k = int(p.argmax())
    return {'feeling': NAMES[k], 'sure': round(float(p[k]), 2), 'all': {n: round(float(v), 2) for n, v in zip(NAMES, p)}}


def _crop(img, pts, size, scale, up=-0.1):
    """A straightened square around the face (turned so that the eyes are level), and the way back."""
    if len(pts) == 5:
        eyes, mouth = (pts[0] + pts[1]) / 2, (pts[3] + pts[4]) / 2
    else:
        eyes, mouth = pts[[6, 18, 0, 12, 30, 42, 24, 36]].mean(0), (pts[48] + pts[66]) / 2
    d = (mouth - eyes) / (np.linalg.norm(mouth - eyes) + 1e-6)
    turn = np.array([[d[1], -d[0]], [d[0], d[1]]], np.float32)            # across, down
    q = (pts - pts.mean(0)) @ turn.T
    lo, hi = q.min(0), q.max(0)
    s = float((hi - lo).max())
    c = (lo + hi) / 2 + np.array([0, up * s])
    k = size / (s * scale)
    M = np.zeros((2, 3), np.float32)
    M[:, :2] = turn * k
    M[:, 2] = size / 2 - k * c - M[:, :2] @ pts.mean(0)
    return cv2.warpAffine(img, M, (size, size), flags=cv2.INTER_LINEAR), cv2.invertAffineTransform(M)


def points(img, five=None):
    """203 points of the biggest face (or of the one with these five points), or None (no points model, no face)."""
    model = config.points_model()
    if not model:
        return None
    if five is None:
        f = faces(img, side=min(1280, max(img.shape[:2])))
        if not f:
            return None
        five = f[0]['points']
    s = _session(model)
    pts, scale = np.asarray(five, np.float32), 3.4
    rgb = np.ascontiguousarray(img[..., :3][..., ::-1])
    for _ in range(4):
        c, back = _crop(rgb, pts, 224, scale)
        o = s.run(None, {s.get_inputs()[0].name: (c.astype(np.float32) / 255).transpose(2, 0, 1)[None]})[2]
        pts = (np.c_[o[0].reshape(-1, 2) * 224, np.ones(203)] @ back.T).astype(np.float32)
        scale = 1.5
    return pts


def face_area(img, five):
    """Where the face itself is, brows to chin (0 or 1 for every dot): from the points model, else an oval from eyes and mouth."""
    H, W = img.shape[:2]
    out = np.zeros((H, W), np.uint8)
    p = points(img, five)
    if p is not None:
        cv2.fillConvexPoly(out, cv2.convexHull(p).round().astype(np.int32), 1)
        return out
    eyes, mouth = (five[0] + five[1]) / 2, (five[3] + five[4]) / 2
    em = float(np.linalg.norm(mouth - eyes))
    c, turn = eyes * 0.3 + mouth * 0.7, np.degrees(np.arctan2(*(five[1] - five[0])[::-1]))
    cv2.ellipse(out, (int(c[0]), int(c[1])), (int(em * 0.85), int(em * 1.05)), turn, 0, 360, 1, -1)
    return out


def turned(five):
    """How far a head is turned to our right, in degrees, roughly (from the nose between the eyes; measured on heads the mover
    turned by a known amount). Good for comparing two heads, not for one alone."""
    across = five[1] - five[0]
    across = across / (np.linalg.norm(across) + 1e-6)
    eyes, mouth = (five[0] + five[1]) / 2, (five[3] + five[4]) / 2
    return float((five[2] - eyes) @ across / (np.linalg.norm(mouth - eyes) + 1e-6)) * 100


def shape_of(pts):
    """What the points say, sizes in parts of the face so that a small and a big picture compare: how far the mouth and the
    eyes are open, how wide the mouth is, how long the lower face is."""
    def far(a, b):
        return float(np.linalg.norm(pts[a] - pts[b]))
    eyes = [pts[[0, 6, 12, 18]].mean(0), pts[[24, 30, 36, 42]].mean(0)]
    across = float(np.linalg.norm(eyes[1] - eyes[0])) + 1e-6
    up = np.mean(eyes, 0)
    chin = pts[max(range(108, 145), key=lambda k: float(np.linalg.norm(pts[k] - up)))]
    nose = pts[[199]].mean(0)
    return {'mouth_open': round(far(90, 102) / (far(48, 66) + 1e-6), 2),
            'eyes_open': round((far(6, 18) / (far(0, 12) + 1e-6) + far(30, 42) / (far(24, 36) + 1e-6)) / 2, 2),
            'mouth_wide': round(far(48, 66) / across, 2),
            'jaw': round(float(np.linalg.norm(chin - nose)) / across, 2)}


def look(img, box=None, five=None):
    """Everything code can say about the feeling on one face, for the sheet and for choosing."""
    out = guess(img, box)
    out.pop('all', None)
    p = points(img, five)
    if p is not None:
        out.update(shape_of(p))
    return out
