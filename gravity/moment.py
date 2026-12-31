"""What can be said about one frame of him, beside its sharpness and its feeling (GR-002, phase 5a): do his eyes look at the viewer or to the side, is something
bright mirrored in his glasses, is his mouth caught in the middle of a word while the rest of the face is calm. For the sheet of best frames (cover.py).

It needs the small points model that comes with the face mover (docs/installation.md); without it nothing is said. Each answer is given only where
the numbers are clear, else nothing: "" is no "good". Where the marks come from: docs/research.md, "Which frame of him"."""
import cv2
import numpy as np

from . import feeling

ASIDE = 18                   # eyes and head together this far to one side (roughly degrees), both the same way: he looks past the viewer
AT_US = 0.09                 # the dark of the eye this near to the middle (a part of the eye's width), the head turned under FACING degrees,
FACING = 16                  # and both together under STRAIGHT: over it he often looks up past the camera, and nothing is said
STRAIGHT = 10
AWAKE = 0.30                 # eyes narrower than this look down or are about to close
MIRROR = 0.018               # this share of both lenses is bright and colourless: a screen or a lamp in the glasses
TALKING = 0.15               # the mouth is open this far, a part of its width


def _eye(img, p, a, b):
    """Where the dark of one eye lies between its corners (-0.5 to 0.5 as we see it, 0 = the middle), or None for a closed or covered eye."""
    c0, c1 = p[a], p[b]
    w = float(np.linalg.norm(c1 - c0))
    if w < 12:                                            # too small to say
        return None
    r = (c1 - c0) / w
    M = np.zeros((2, 3), np.float32)
    M[0, :2], M[1, :2] = r * 100 / w, np.array([-r[1], r[0]]) * 100 / w
    M[:, 2] = np.array([80, 50]) - M[:, :2] @ ((c0 + c1) / 2)
    s = cv2.warpAffine(img, M, (160, 100), flags=cv2.INTER_AREA if w > 100 else cv2.INTER_LINEAR)
    ring = (np.c_[p[a:a + 24], np.ones(24)] @ M.T).astype(np.float32)
    m = cv2.erode(cv2.fillConvexPoly(np.zeros((100, 160), np.uint8), cv2.convexHull(ring).round().astype(np.int32), 1), np.ones((3, 3), np.uint8)) > 0
    if m.sum() < 700:
        return None
    g = cv2.GaussianBlur(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY), (0, 0), 2).astype(np.float32)
    low, high = np.percentile(g[m], 12), np.percentile(g[m], 90)
    if high - low < 25:                                   # no white of the eye to tell it from
        return None
    return (float(np.nonzero(m & (g <= low + 8))[1].mean()) - 80) / 100


def eyes(img, five, p):
    """('camera' | 'side' | '', the number behind it: + = to our right)."""
    both = [v for v in (_eye(img, p, 0, 12), _eye(img, p, 24, 36)) if v is not None]
    if not both:
        return '', None
    dark, head = float(np.mean(both)) + 0.03, feeling.turned(five)         # looking straight at us the dark sits a little to our left (measured)
    way = dark * 100 + head
    if abs(way) >= ASIDE and dark * head > 0 and abs(dark) > AT_US:
        return 'side', round(way)
    if abs(dark) <= AT_US and abs(head) <= FACING and abs(way) < STRAIGHT:
        return 'camera', round(way)
    return '', round(way)


def mirror(img, five, p):
    """The share of the two lenses that is bright and colourless: a screen, a window or a lamp in the glasses. The white of the eye does not count."""
    e = float(np.linalg.norm(five[1] - five[0]))
    x0, y0 = [max(0, int(v)) for v in five[:2].min(0) - e * 0.8]
    x1, y1 = [int(v) for v in five[:2].max(0) + e * 0.8]
    k = min(1.0, 160 / e)                                 # small enough to be quick
    s = cv2.resize(img[y0:y1, x0:x1], None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    if s.size == 0:
        return 0.0
    q, f, e = (p - [x0, y0]) * k, (five - [x0, y0]) * k, e * k
    lab = cv2.cvtColor(s, cv2.COLOR_BGR2LAB).astype(np.float32)
    yy, xx = np.mgrid[0:s.shape[0], 0:s.shape[1]].astype(np.float32)
    down = (f[3] + f[4]) / 2 - (f[0] + f[1]) / 2
    down = down / max(float(np.linalg.norm(down)), 1e-6)
    right = np.array([down[1], -down[0]])
    skin = np.zeros(s.shape[:2], bool)
    for a in (0, 1):
        c = f[a] * 0.45 + f[a + 3] * 0.55
        skin |= np.hypot(xx - c[0], yy - c[1]) < e * 0.12
    if not skin.any():
        return 0.0
    tone = np.median(lab[skin], axis=0)
    lens, white = np.zeros(s.shape[:2], bool), np.zeros(s.shape[:2], np.uint8)
    for a in (0, 24):
        c = q[a:a + 24].mean(0)
        x, y = ((xx - c[0]) * right[0] + (yy - c[1]) * right[1]) / e, ((xx - c[0]) * down[0] + (yy - c[1]) * down[1]) / e
        lens |= (x / 0.46) ** 2 + ((y - 0.03) / 0.36) ** 2 < 1
        cv2.fillConvexPoly(white, cv2.convexHull(q[a:a + 24].astype(np.float32)).round().astype(np.int32), 1)
    white = cv2.dilate(white, np.ones((max(3, int(e * 0.03) | 1),) * 2, np.uint8)) > 0
    face = cv2.fillConvexPoly(np.zeros(s.shape[:2], np.uint8), cv2.convexHull(q.astype(np.float32)).round().astype(np.int32), 1)
    face = cv2.dilate(face, np.ones((max(3, int(e * 0.12) | 1),) * 2, np.uint8)) > 0              # not the wall beside a turned face
    bright = (lab[..., 0] > tone[0] * 1.12) & (lab[..., 2] < tone[2] - 9) & lens & face
    n, mark = cv2.connectedComponents(cv2.morphologyEx(bright.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)))
    out = 0
    for v in range(1, n):
        piece = mark == v
        if (piece & white).sum() < 0.6 * piece.sum():                                             # what lies in the eye is its own white
            out += int(piece.sum())
    return float(out / max(1, lens.sum()))


def look(img, five):
    """{'eyes', 'gaze', 'mirror', 'mouth', 'wide', 'open'} for the face with these five points; {} without the points model."""
    five = np.asarray(five, np.float32)
    p = feeling.points(img, five)
    if p is None:
        return {}
    s = feeling.shape_of(p)
    where, gaze = eyes(img, five, p) if s['eyes_open'] >= AWAKE else ('down', None)
    return {'eyes': where, 'gaze': gaze, 'mirror': round(mirror(img, five, p), 3), 'mouth': s['mouth_open'], 'wide': s['mouth_wide'], 'open': s['eyes_open']}


def mid_word(rows):
    """Marks the frames where the mouth is open as in a word, without a smile, and the eyes are no wider open than usual in this video ("word": true).
    Compared with his own other frames: how far eyes are open is not the same for two people. (The brows are left out: a nod moves them as much as a feeling.)"""
    seen = [r for r in rows if r.get('open') is not None]
    if len(seen) < 4:
        return rows
    front = [r for r in seen if r.get('eyes') == 'camera']               # a look down or aside narrows the eyes too: compared among looks at the viewer
    usual = {k: float(np.median([r[k] for r in (front if len(front) >= 4 else seen)])) for k in ('open', 'wide')}
    for r in seen:
        r['word'] = bool(r['mouth'] >= TALKING and r['open'] < usual['open'] * 1.12 and r['wide'] < usual['wide'] * 1.10 and r.get('feeling') != 'grin')
    return rows


def worth(r):
    """How much a frame's own mark is worth after this: a glance aside or down, a mirrored screen and a half word each make it a weaker cover."""
    m = max(0.0, (r.get('mirror') or 0) - 0.01)
    return {'side': 0.72, 'down': 0.55}.get(r.get('eyes'), 1.0) * (1 - min(0.35, m * 5)) * (0.80 if r.get('word') else 1.0)


def words(r):
    """The same in a few words, for the sheet."""
    out = [{'camera': 'eyes to us', 'side': 'eyes aside', 'down': 'eyes down'}.get(r.get('eyes'), '')]
    out += ['glasses mirror' if round(r.get('mirror') or 0, 2) >= MIRROR else '', 'mid-word' if r.get('word') else '',
            {'blurred': 'hand blurred', 'soft': 'hand soft'}.get(r.get('hand'), '')]
    return ', '.join(w for w in out if w)
