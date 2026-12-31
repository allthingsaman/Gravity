"""The guards: a broken face is stopped before the owner sees it ("my face got cut and blurred, so I didn't use that", 28 Dec 2026).

Code looks at everything that is laid in as it is (his photo, a film's real still, a game character's frame), first at the pictures the
recipe names, then at the built thumbnail without its words:

  head    a bite out of the head's outline, or its top cut off; hair as dark as its ground (there the cut-out model guesses)
  face    the face is blurred at the size it is seen
  hand    a hand is blurred (moved while the photo was taken)
  end     the photo ends before the frame does: its last row would be stretched into streaks, or a body ends in the air
  light   a dark face in front of something brighter
  ground  a photo that fades out over another photo (a sign whose feet dissolve over a city)

Each finding is one of: "stop" (it is not a thumbnail yet), "ask" (code can be wrong here: caps, helmets, long hair, arms around the
head; the blind critic answers it), "ok". Settings "guards": false = they only tell, and stop nothing. Where the marks come from:
docs/research.md, "The guards' marks"."""
import cv2
import numpy as np

from . import config, shape as shape_mod
from .pictures import faces, read

LOOK_W = 1280                # sharpness is measured at this width: more than any screen shows a thumbnail (a cover: 720 wide, shape.look)
FACE_SOFT, FACE_ASK = 1.90, 2.02    # a face's crispness: 504 faces on other channels' thumbnails, 1.4 % lie under 1.90, 5 % under 2.08
HAND_SOFT = 1.88             # a hand's: every hand under it was blurred by moving, every still hand lay over it (35 hands of one recording)
HAND_BLURRED = 1.82          # under it a hand on a whole frame is smeared for every eye; from here to HAND_SOFT it is only soft (21 hands of three recordings)
BITE, BITE_ASK = 0.25, 0.16  # the deepest dent in the head's outline, in eye-to-mouth lengths: 34 whole heads 0.02 to 0.13, the broken one 0.47
CROWN = 1.15                 # the head's top over the eyes, in the same lengths: whole heads 1.35 and more
SQUARE = 61                  # degrees: a corner on the head with a long straight piece under it (90 = a box). 32 of 35 good cut-outs lie under it (29 to 56)
LIKE_GROUND = 0.35           # this share of the outline has the ground's own colour: the model could not see where the hair ends
DARK, DARKER = 40, 10        # a face this dark (0 to 100), and this much darker than what is behind it
U = 60                       # dots for one eye-to-mouth length in the upright copy of a head
RANK = {'stop': 0, 'ask': 1, 'ok': 2}
_palm = {}


def on():
    return bool(config.settings().get('guards', True))


# ---- the measures

def crisp(grey, mask, q=90):
    """How crisp the crispest edges in `mask` are, in the direction where they are softest (a hand that moved is sharp along its way and
    soft across it). A clean step gives about 2.8, a blurred face 1.6. 0 = nothing to measure."""
    g = grey.astype(np.float32)
    fine, wide = [[cv2.Sobel(cv2.GaussianBlur(g, (0, 0), s), cv2.CV_32F, x, y) / 8 for x, y in ((1, 0), (0, 1))] for s in (0.7, 2.5)]
    much = np.hypot(*wide)
    if mask.sum() < 200:
        return 0.0
    edge = mask & (much >= max(1.0, np.percentile(much[mask], 60)))
    ratio, way = np.hypot(*fine) / np.maximum(much, 1e-3), np.arctan2(wide[1], wide[0]) % np.pi
    out = []
    for k in range(4):
        here = edge & (np.abs((way - k * np.pi / 4 + np.pi / 2) % np.pi - np.pi / 2) < np.pi / 4 * 0.75)
        if here.sum() >= 60:
            out.append(float(np.percentile(ratio[here], q)))
    return min(out) if out else 0.0


def lengths(points):
    """(the middle between the eyes, the way down the face, the eye-to-mouth length): it stays the same when a head turns to the side."""
    eyes, mouth = (points[0] + points[1]) / 2, (points[3] + points[4]) / 2
    u = float(np.linalg.norm(mouth - eyes))
    return eyes, (mouth - eyes) / max(u, 1e-3), u


def upright(img, shape, points, one=U):
    """The head turned upright and made one size (the eyes at x 4, y 4.5 lengths of `one` dots): the picture and the shape of its cut-out."""
    eyes, down, u = lengths(points)
    k, right = one / max(u, 1e-3), np.array([down[1], -down[0]])
    A = np.zeros((2, 3), np.float32)
    A[0, :2], A[1, :2] = right * k, down * k
    A[:, 2] = np.array([4 * one, 4.5 * one]) - A[:, :2] @ eyes
    if k < 0.7:                                          # much smaller: averaged first, or thin hair turns into dots
        size = (max(1, int(img.shape[1] * k)), max(1, int(img.shape[0] * k)))
        img, shape = cv2.resize(img, size, interpolation=cv2.INTER_AREA), cv2.resize(shape, size, interpolation=cv2.INTER_AREA)
        A[:, :2] /= k
    return cv2.warpAffine(img, A, (8 * one, 7 * one)), cv2.warpAffine(shape, A, (8 * one, 7 * one))


def head(img, shape, points):
    """The head's outline above the ears: {'bite', 'crown', 'wide', 'chord', 'ground'} or None when the shape has no head there."""
    im, a = upright(img[..., :3], shape, points)
    cx, cy = 4 * U, int(4.5 * U)
    end = int(cy + 0.35 * U)                             # the ears; under them the neck and the shoulders are dents of their own
    m = cv2.morphologyEx((a > 127).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    m[end:] = 0
    _, marks = cv2.connectedComponents(m)
    if not marks[cy, cx]:
        return None
    m = (marks == marks[cy, cx]).astype(np.uint8)
    line = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len).reshape(-1, 2)
    corners = np.sort(cv2.convexHull(line.astype(np.int32), returnPoints=False).ravel())
    bite, chord = 0.0, 0.0
    for i, j in zip(corners, list(corners[1:]) + [corners[0] + len(line)]):
        if j - i < 3:
            continue
        p = line[np.arange(i, j + 1) % len(line)].astype(np.float64)
        v = p[-1] - p[0]
        n = np.linalg.norm(v)
        if n < 3:
            continue
        deep = np.abs(v[0] * (p[:, 1] - p[0, 1]) - v[1] * (p[:, 0] - p[0, 0])) / n
        deep[p[:, 1] >= end - 3] = 0
        if deep.max() > bite:
            bite, chord = float(deep.max()), float(n)
    ys, xs = np.nonzero(m)
    return {'bite': bite / U, 'chord': chord / U, 'crown': (cy - int(ys.min())) / U, 'wide': int(xs.max() - xs.min()) / U,
            'ground': _like_ground(im, m, cy)}


def _way(p):
    """The direction of a piece of outline (from its first dot to its last) and how far its dots lie off a straight line."""
    q = p - p.mean(0)
    w, v = np.linalg.eigh(q.T @ q)
    d = v[:, 1] if v[:, 1] @ (p[-1] - p[0]) >= 0 else -v[:, 1]
    return d, float(np.sqrt(max(w[0], 0) / len(p)))


def square(img, shape, points):
    """The squarest corner on each side of the head's outline that has a long straight piece running down the head under it: [(degrees, x, y;
    in eye-to-mouth lengths from the middle of the eyes)], the squarest first. Hair has corners (a tuft), and a head has straight sides; both
    together look like a piece of something else: 90 = as a box has it."""
    one = 2 * U                                          # finer than the dents: the step may be a twentieth of a head
    _, a = upright(img[..., :3], shape, points, one)
    cx, cy = 4 * one, int(4.5 * one)
    end = int(cy + 0.35 * one)
    m = cv2.morphologyEx((a > 127).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m[end:] = 0
    _, marks = cv2.connectedComponents(m)
    if not marks[cy, cx]:
        return []
    m = (marks == marks[cy, cx]).astype(np.uint8)
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len).reshape(-1, 2).astype(np.float64)
    c = np.r_[c, c[:1]]                                  # one dot a step along the line, a little smoothed
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    n = int(far[-1])
    q = np.c_[np.interp(np.arange(n), far, c[:, 0]), np.interp(np.arange(n), far, c[:, 1])]
    k = cv2.getGaussianKernel(9, 1.5).ravel()
    q = np.c_[[np.convolve(np.r_[q[-4:, j], q[:, j], q[:4, j]], k, 'valid') for j in (0, 1)]].T
    best = {}
    for i in np.flatnonzero(q[:, 1] < cy - 0.3 * one):
        for way in (1, -1):
            long = q[(i + way * np.arange(3, int(0.75 * one))) % n]
            if long[:, 1].max() >= end - 3 or long[-1, 1] - long[0, 1] < 0.6 * one:
                continue
            down, off = _way(long)
            if off > 0.025 * one or down[1] < 0.906:     # not straight, or more than 25 degrees off the head's own upright
                continue
            across, off = _way(q[(i - way * np.arange(int(0.09 * one), 2, -1)) % n])
            if off > 0.02 * one:
                continue
            turn = float(np.degrees(np.arccos(np.clip(across @ down, -1, 1))))
            side = q[i, 0] < cx
            if side not in best or abs(turn - 90) < abs(best[side][0] - 90):
                best[side] = turn, float(q[i, 0] / one - 4), float(q[i, 1] / one - 4.5)
    return sorted(best.values(), key=lambda c: abs(c[0] - 90))


def _apart(img, points, corner):
    """How far the light on both sides of such a corner lies apart in the finished picture (0 to 100): dark hair in front of a dark ground
    shows no corner."""
    eyes, down, u = lengths(points)
    at = eyes + (np.array([down[1], -down[0]]) * corner[1] + down * corner[2]) * u
    into = eyes - down * u * 0.3 - at
    into = into / max(float(np.linalg.norm(into)), 1e-3) * u * 0.11
    L = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)[..., 0] / 2.55
    r, out = max(2, int(u * 0.05)), []
    for x, y in (at + into, at - into):
        piece = L[max(0, int(y) - r):max(0, int(y) + r + 1), max(0, int(x) - r):max(0, int(x) + r + 1)]
        if not piece.size:
            return 0.0                                   # outside the frame
        out.append(float(piece.mean()))
    return abs(out[0] - out[1])


def _like_ground(im, m, cy):
    """The share of the head's outline where just inside and just outside have the same colour."""
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    far, near = np.ones((17, 17), np.uint8), np.ones((5, 5), np.uint8)
    inside, outside = cv2.erode(m, near) - cv2.erode(m, far), cv2.dilate(m, far) - cv2.dilate(m, near)

    def mean(w):
        w = w.astype(np.float32)
        return cv2.GaussianBlur(lab * w[..., None], (0, 0), 6) / np.maximum(cv2.GaussianBlur(w, (0, 0), 6), 1e-3)[..., None]
    apart = np.linalg.norm(mean(inside) - mean(outside), axis=2)
    edge = (cv2.dilate(m, np.ones((3, 3), np.uint8)) - m) > 0
    edge[int(cy + 0.3 * U):] = False
    return float((apart[edge] < 12).mean()) if edge.any() else 0.0


def light(img, points):
    """(the face's light, the light around the head), 0 to 100; None when the head fills the picture."""
    L = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) / 2.55
    eyes, down, u = lengths(points)
    right, c = np.array([down[1], -down[0]]), eyes + down * u * 0.35
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]].astype(np.float32)
    x = ((xx - c[0]) * right[0] + (yy - c[1]) * right[1]) / u
    y = ((xx - c[0]) * down[0] + (yy - c[1]) * down[1]) / u
    face = (x / 0.85) ** 2 + (y / 1.15) ** 2 < 1
    ring = ((x / 2.0) ** 2 + ((y + 0.25) / 2.55) ** 2 > 1) & ((x / 3.0) ** 2 + ((y + 0.25) / 3.5) ** 2 < 1) & (y < 0.6)
    if ring.sum() < 200 or not face.any():
        return None
    return float(L[face].mean()), float(np.median(L[ring]))


def skin(img, points):
    """Where the picture has the colour of this face's own skin."""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    apart = float(np.linalg.norm(points[1] - points[0]))
    look = np.zeros(img.shape[:2], bool)
    for c in ((points[0] + points[3]) / 2, (points[1] + points[4]) / 2, (points[0] + points[1]) / 2 - np.array([0, apart * 0.6])):
        look |= (xx - c[0]) ** 2 + (yy - c[1]) ** 2 < (apart * 0.16) ** 2          # both cheeks and the forehead
    if not look.any():
        return np.zeros(img.shape[:2], bool)
    m = np.median(lab[look], axis=0)
    return (np.hypot(lab[..., 1] - m[1], lab[..., 2] - m[2]) < 9) & (lab[..., 0] > m[0] * 0.4)


def palms(img):
    """Boxes (x, y, w, h) around the hands, from the small hand finder (settings "tools" -> "hand_finder"; [] without it). The steps are
    those of its page in OpenCV's model collection (Apache 2.0)."""
    path = config.hand_model()
    if not path:
        return []
    if path not in _palm:
        import onnxruntime as ort
        spots = [((x + 0.5) / n, (y + 0.5) / n) for n, each in ((24, 2), (12, 6)) for y in range(n) for x in range(n) for _ in range(each)]
        _palm[path] = ort.InferenceSession(path, providers=['CPUExecutionProvider']), np.array(spots, np.float64)
    model, spots = _palm[path]
    h, w = img.shape[:2]
    k = 192 / max(h, w)
    small = cv2.resize(img[..., :3], (max(1, int(w * k)), max(1, int(h * k))))
    top, left = (192 - small.shape[0]) // 2, (192 - small.shape[1]) // 2
    x = cv2.copyMakeBorder(small, top, 192 - small.shape[0] - top, left, 192 - small.shape[1] - left, cv2.BORDER_CONSTANT)
    where, sure = model.run(None, {model.get_inputs()[0].name: cv2.cvtColor(x, cv2.COLOR_BGR2RGB).astype(np.float32)[None] / 255})
    sure = 1 / (1 + np.exp(-sure[0, :, 0].astype(np.float64)))
    c = (where[0, :, :2] / 192 + spots) * max(h, w) - np.array([left, top]) / k
    s = where[0, :, 2:4] / 192 * max(h, w)
    boxes = np.concatenate([c - s / 2, s], 1)
    good = np.flatnonzero(sure >= 0.5)
    keep = cv2.dnn.NMSBoxes(boxes[good].tolist(), sure[good].tolist(), 0.5, 0.3) if len(good) else []
    return [tuple(float(v) for v in boxes[good[int(i)]]) for i in np.array(keep).reshape(-1)]


def hands(img, shape, points):
    """[(mask, surely a hand)]: bare skin under the chin, in the cut-out's shape. Sure when the small hand finder says so too: without it
    an arm or a shoulder looks the same to code."""
    yy = np.mgrid[0:img.shape[0], 0:img.shape[1]][0]
    apart = float(np.linalg.norm(points[1] - points[0]))
    m = skin(img, points) & (yy > (points[3][1] + points[4][1]) / 2 + apart * 1.1)
    if shape is not None:
        m &= shape > 200
    m = cv2.morphologyEx(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, marks, stat, _ = cv2.connectedComponentsWithStats(m)
    found, out = palms(img), []
    chin = int((points[3][1] + points[4][1]) / 2 + apart * 1.1) + 1
    nose, neck = points[2][0], np.zeros(img.shape[1], bool)
    neck[max(0, int(nose - apart)):max(0, int(nose + apart))] = True
    for j in range(1, n):
        if stat[j, 4] < (apart * 0.6) ** 2:
            continue
        one = marks == j
        sure = any(one[int(max(0, y)):int(y + h), int(max(0, x)):int(x + w)].mean() > 0.3 for x, y, w, h in found if w > 1 and h > 1
                   and y + h > 0 and x + w > 0 and y < img.shape[0] and x < img.shape[1])
        if sure or not (one[chin:chin + 6] & neck).any():      # skin that begins right under the chin is his neck
            out.append((one, sure))
    return out


def soft_hand(img, points):
    """A hand on a whole frame of a video, before anything is cut out: 'blurred' (it moved), 'soft' (near the mark: look), '' = sharp, or no hand is
    seen for sure. Only what the small hand finder calls a hand counts: without a cut-out, a wall can have the colour of skin. About 0.1 s."""
    if not config.hand_model():
        return ''
    small = cv2.resize(img[..., :3], shape_mod.look(img.shape[1], img.shape[0], LOOK_W), interpolation=cv2.INTER_AREA)
    grey, points = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY), np.asarray(points, np.float32) * small.shape[1] / img.shape[1]
    c = [crisp(grey, cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) for m, sure in hands(small, None, points) if sure]
    c = min((v for v in c if v > 0), default=9)
    return 'blurred' if c < HAND_BLURRED else 'soft' if c < HAND_SOFT else ''


# ---- the findings

def _say(kind, how, who, what, fix='', number=None, mark=None):
    return {'guard': kind, 'how': how, 'who': who, 'what': what, 'fix': fix, 'number': None if number is None else round(float(number), 3), 'mark': mark}


def of_head(img, shape, points, who, seen=None):
    """What the outline of a cut-out head says. `seen`: (the finished picture, the head's points in it), when there is one."""
    h = head(img, shape, points)
    if h is None:
        return [_say('head', 'stop', who, 'the cut-out has no head where the face is', 'cut it out again (python run.py cut), from the first picture')]
    out = []
    again = 'cut the FIRST picture (not an enlarged or brightened copy) and enlarge the cut-out afterwards; still bitten: another picture, with something lighter behind the hair'
    arms = h['wide'] > 4.2 or h['chord'] > 2.6           # wider than any head: arms, a hood, long hair, somebody else
    if h['bite'] >= BITE_ASK:
        how = 'stop' if h['bite'] >= BITE and not arms else 'ask'
        out.append(_say('head', how, who, f'a dent in the outline of the head, {h["bite"]:.2f} of the eye-to-mouth length deep'
                        + (' (arms, long hair or a hat? then it is fine)' if how == 'ask' else ': a piece of the head is missing, or a piece of the room hangs on it'), again, h['bite'], BITE))
    if h['crown'] < CROWN:
        out.append(_say('head', 'stop', who, f'the top of the head is missing: it ends {h["crown"]:.2f} eye-to-mouth lengths over the eyes', again, h['crown'], CROWN))
    for c in square(img, shape, points):
        if SQUARE <= c[0] <= 180 - SQUARE and (seen is None or _apart(*seen, c) >= 12):
            out.append(_say('head', 'ask', who, f'a square corner on the {"left" if c[1] < 0 else "right"} of the head ({c[0]:.0f} degrees, 90 is a box) with a straight '
                            'edge under it: is it hair, or does it look like a piece of something else?', 'let that side go into a dark ground of its own colour, or '
                            'take another picture; a corner that the first picture does not have comes from the cut', c[0], SQUARE))
    if h['ground'] >= LIKE_GROUND:
        out.append(_say('head', 'ask', who, f'{h["ground"]:.0%} of the head\'s outline has the colour of what was behind it: the cut-out model guessed there. Is all the hair there?',
                        'look at the first picture beside the cut-out; hair missing: another picture', h['ground'], LIKE_GROUND))
    return out or [_say('head', 'ok', who, 'the head is whole', '', h['bite'], BITE)]


def of_face(img, box, who, photo=''):
    """The face's sharpness at the size it is seen (`img` is LOOK_W wide, or the photo at that size)."""
    x, y, w, h = [int(v) for v in box]
    m = np.zeros(img.shape[:2], bool)
    m[max(0, y):y + h, max(0, x):x + w] = True
    c = crisp(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), m)
    fix = 'another photo, or the same one from its first, larger file; sharpening a blurred face does not bring it back'
    if c < FACE_SOFT:
        return _say('face', 'stop', who, f'the face is blurred{photo} ({c:.2f}, the mark is {FACE_SOFT})', fix, c, FACE_SOFT)
    if c < FACE_ASK:
        return _say('face', 'ask', who, f'the face is a little soft{photo} ({c:.2f}): does it look blurred at full size?', fix, c, FACE_SOFT)
    return _say('face', 'ok', who, f'the face is sharp ({c:.2f})', '', c, FACE_SOFT)


def of_hands(img, shape, points, who, photo=''):
    grey, out = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), []
    for m, sure in hands(img, shape, points):
        c = crisp(grey, cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
        ys, xs = np.nonzero(m)
        side = 'left' if xs.mean() < points[2][0] else 'right'
        if 0 < c < HAND_SOFT:
            out.append(_say('hand', 'stop' if sure else 'ask', who, f'the hand on the {side} is blurred{photo} ({c:.2f}, the mark is {HAND_SOFT})' if sure else
                            f'the bare skin on the {side} is soft{photo} ({c:.2f}): is it a blurred hand?',
                            'another photo where the hands hold still, or lay him lower so that the hands are out of the frame', c, HAND_SOFT))
    return out


def soft_photo(img, points):
    """A photo that is soft already: the smoothing of skin and cloth stays off for it (compose.person)."""
    x, y = points.min(0) - np.ptp(points, axis=0) * 0.5
    x1, y1 = points.max(0) + np.ptp(points, axis=0) * 0.5
    m = np.zeros(img.shape[:2], bool)
    m[max(0, int(y)):int(y1), max(0, int(x)):int(x1)] = True
    c = crisp(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), m)
    return 0 < c < FACE_ASK


def spare(img, shape, points):
    """For compose.person: where the smoothing may go (1) and where not (0): never on a hand, and nowhere in a photo that is soft already.
    `img` 0 to 1 and `shape`, both as large as the frame."""
    H, W = shape.shape
    size = shape_mod.look(W, H, LOOK_W)
    k = size[0] / W
    small = cv2.resize((np.clip(img, 0, 1) * 255).astype(np.uint8), size, interpolation=cv2.INTER_AREA)
    s = cv2.resize((shape * 255).astype(np.uint8), (small.shape[1], small.shape[0]), interpolation=cv2.INTER_AREA)
    if soft_photo(small, points * k):
        return np.zeros((H, W, 1), np.float32)
    away = np.zeros(small.shape[:2], np.float32)
    for m, _ in hands(small, s, points * k):
        away = np.maximum(away, cv2.dilate(m.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32))
    return (1 - cv2.resize(cv2.GaussianBlur(away, (0, 0), 3), (W, H), interpolation=cv2.INTER_LINEAR))[..., None]


def _seen(shapes):
    """How much of each layer is still seen under the ones above it."""
    out, over = [], None
    for s in reversed(shapes):
        free = 1 if over is None else 1 - over
        out.append(s['shape'] * free)
        over = s['shape'] if over is None else 1 - (1 - over) * (1 - s['shape'])
    return out[::-1]


def _laid(F, s):
    """The layer's own photo and cut-out, laid where the builder lays them, at the size the guards look at."""
    from . import compose
    L, size = s['layer'], shape_mod.look(F.W, F.H, LOOK_W)
    k = size[0] / F.W
    img = compose._prepare(read(F.file(L['picture'])), L)
    cut = compose._prepare(read(F.file(L['cutout']), cv2.IMREAD_UNCHANGED), L)[..., 3] if L.get('cutout') else None
    x0, y0, x1, y1 = s['edges']
    times = (x1 - x0) / img.shape[1] * k

    def put(a, line):
        if times < 0.7:
            a = cv2.resize(a, (max(1, round(a.shape[1] * times)), max(1, round(a.shape[0] * times))), interpolation=cv2.INTER_AREA)
        t = times if times >= 0.7 else 1.0
        return cv2.warpAffine(a, np.array([[t, 0, x0 * k], [0, t, y0 * k]], np.float32), size, flags=cv2.INTER_CUBIC if t > 1 else cv2.INTER_LINEAR,
                              borderMode=line)
    return img, cut, put(img, cv2.BORDER_REPLICATE), None if cut is None else put(cut, cv2.BORDER_REPLICATE)


def _ends(F, s, seen, img, who):
    """The photo's own edges inside the frame, where a body goes on over them."""
    H, W = F.H, F.W
    k = seen.shape[1] / W
    x0, y0, x1, y1 = s['edges']
    out, person = [], s['layer'].get('kind') == 'person'
    for name, at, room, whole in (('left', x0, x0, W), ('right', x1, W - x1, W), ('top', y0, y0, H), ('bottom', y1, H - y1, H)):
        if room < whole * 0.0015 or at < 0 or at > whole:
            continue
        i = int(np.clip(at * k + (3 if name in ('left', 'top') else -4), 0, (seen.shape[1] if whole == W and name in ('left', 'right') else seen.shape[0]) - 1))
        row = seen[:, i] if name in ('left', 'right') else seen[i]
        on = row > 0.55
        if on.mean() < 0.02:
            continue
        per = (at if name in ('right', 'bottom') else at) / whole
        where = f'the photo ends at {per:.0%} of the {"width" if name in ("left", "right") else "height"} ({name})'
        fix = {'bottom': 'move him lower ("at") or make him larger ("eye_distance", "height"), so that the frame\'s edge cuts the body',
               'top': 'move it up or make it larger, so that the frame\'s edge cuts it'}.get(name, 'move it to the side or make it larger, so that the frame\'s edge cuts it')
        if not person:
            cut = bool(s['layer'].get('cutout'))
            if cut or on.mean() > 0.10:
                out.append(_say('end', 'stop' if cut else 'ask', who, where + (': the body ends in a straight line in the air' if cut else
                                ': a straight edge of the still is seen'), fix if cut else fix + f', or let it melt ("fade_{name}")', per, 1.0))
            continue
        far = H if name in ('left', 'right') else W
        streak = _streaks(img, name, at, on[np.arange(far) * len(on) // far])
        out.append(_say('end', 'stop', who, where + ' and its last row is stretched into streaks', fix, streak, STREAK) if streak >= STREAK else
                   _say('end', 'ok', who, where + '; what goes on there is plain cloth, no streaks are seen', '', streak, STREAK))
    return out


MELT, THERE, HALF = 0.015, 0.008, 0.030   # how much there is to see where a photo fades out: in itself, in the photo under it, and so much that something is rubbed out


def grounds(meets):
    """A question for every photo that fades out over another one: each has to have its own ground."""
    out = []
    for m in meets:
        if m['own'] >= MELT and m['under'] >= THERE:
            what = 'the picture fades out over another photo: do you see two places melting into each other, something that stands on nothing?'
        elif m['own'] >= HALF:
            what = 'the picture fades out where there is still something to see: is a thing half rubbed out there?'
        else:
            continue
        side = {'top': 'at the top', 'bottom': 'at the bottom', 'left': 'on the left', 'right': 'on the right'}[m['side']]
        fix = '"ground": true instead of "fade_bottom": the picture goes on downwards by itself, and nothing else is needed under it' if m['side'] == 'bottom' else \
            f'no "fade_{m["side"]}": make it larger or move it until the frame\'s edge cuts it'
        out.append(_say('ground', 'ask', m['who'], f'{side} {what}', fix, m['own'], MELT))
    return out


STREAK = 2.5                 # how strong the stretched lines are (0 to 255): plain cloth 0.0, his patterned shirt of 28 Dec 20.3


def _streaks(img, name, at, on):
    """The lines a stretched last row leaves: they run straight to the frame's edge. Measured across them, without the grain."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    if name in ('left', 'right'):
        g = g.T
    band = g[int(np.ceil(at)) + 1:] if name in ('right', 'bottom') else g[:max(1, int(at) - 1)]
    on = cv2.erode(on.astype(np.uint8)[None], np.ones((1, 73), np.uint8))[0] > 0      # the body's own edge going on is no streak
    if band.shape[0] < 1 or on.sum() < 20:
        return 0.0
    line = band.mean(0)
    fine = line - cv2.GaussianBlur(line[None], (0, 0), 12)[0]
    grain = float((band - line).std()) / np.sqrt(band.shape[0])
    return float(np.sqrt(max(0.0, float(fine[on[:len(fine)]].std()) ** 2 - grain ** 2)))


def look(F, img):
    """Everything the guards have to say about a built thumbnail (`img`: without its words). `F`: the builder's frame."""
    size = shape_mod.look(F.W, F.H, LOOK_W)
    k = size[0] / F.W
    small = cv2.resize(img, size, interpolation=cv2.INTER_AREA)
    h, w = small.shape[:2]
    short = min(h, w)
    out, owners, before = grounds(getattr(F, 'meets', [])), [], {}
    for s, seen in zip(F.shapes, _seen(F.shapes)):
        L = s['layer']
        first, cut, laid, shape = _laid(F, s)
        seen = cv2.resize(seen, (w, h), interpolation=cv2.INTER_LINEAR)
        person = L.get('kind') == 'person'
        found = faces(laid, least=0.6)[:1 if person or L.get('cutout') else 3]
        who = L.get('who') or ('the owner' if person else f'the face in {L["picture"]}' if found else L['picture'])
        out += [] if s.get('held') else _ends(F, s, cv2.resize(seen, (s['shape'].shape[1], s['shape'].shape[0]), interpolation=cv2.INTER_AREA), img, who)
        for f in found:
            c = f['points'].mean(0)
            if not (0 <= c[0] < w and 0 <= c[1] < h) or seen[int(c[1]), int(c[0])] < 0.5 or f['box'][3] < short * 0.10:
                continue
            owners.append((who, f['box']))
            if shape is not None:
                own = faces(first, least=0.6)
                if own:
                    out += of_head(first, cut, own[0]['points'], who, (small, f['points']))
            before[who] = of_face(laid, f['box'], who, ' in the photo, at the size it has here')
            if shape is not None:
                free = np.where(seen > 0.5, shape, 0).astype(np.uint8)
                free[int(s.get('painted', F.H) * k):] = 0
                out += of_hands(laid, free, f['points'], who, ' in the photo')
    for f in faces(small, least=0.7)[:4]:
        if f['box'][3] < short * 0.14:
            continue
        c = f['points'].mean(0)
        who = next((n for n, (x, y, bw, bh) in owners if x < c[0] < x + bw and y < c[1] < y + bh), 'a face in the picture')
        now, was = of_face(small, f['box'], who), before.pop(who, None)
        if was and was['how'] == 'stop' and now['how'] != 'stop':      # soft in the photo, and the finish made it look sharper: a pair of eyes decides
            now = dict(was, how='ask', what=was['what'] + f', in the finished picture {now["number"]:.2f}. Does it look blurred at full size?')
        elif was and was['how'] == 'stop':
            now['what'] += ': it was soft in the photo already'
        out.append(now)
        out += _lit(small, f['points'], who)
    out += before.values()                               # a face the finder does not see any more in the finished picture
    return sorted(_once(out), key=lambda f: RANK[f['how']])


def of_picture(img):
    """A finished picture without a recipe (made by hand, or older than the guards): its faces, and nothing about cut-outs."""
    small = cv2.resize(img[..., :3], shape_mod.look(img.shape[1], img.shape[0], LOOK_W), interpolation=cv2.INTER_AREA)
    out = []
    for n, f in enumerate([f for f in faces(small, least=0.7)[:4] if f['box'][3] >= min(small.shape[:2]) * 0.14], 1):
        out += [of_face(small, f['box'], f'face {n}')] + _lit(small, f['points'], f'face {n}')
    return sorted(out, key=lambda f: RANK[f['how']])


def _lit(small, points, who):
    l = light(small, points)
    if l is None:
        return []
    if l[0] < DARK and l[0] < l[1] - DARKER:
        return [_say('light', 'stop' if l[0] < DARK - 10 else 'ask', who, f'the face is dark ({l[0]:.0f} of 100) in front of something brighter ({l[1]:.0f})',
                     'a "light" layer over the face (mode "lift", then "dodge"), or "shade" over what is behind it', l[0], DARK)]
    return [_say('light', 'ok', who, f'the face is lit ({l[0]:.0f} of 100, behind it {l[1]:.0f})', '', l[0], DARK)]


def _once(found):
    """One line for one thing: the face blurred in the photo and in the result is the same news."""
    best = {}
    for f in found:
        key = (f['guard'], f['who'], f['what'].split(' is ')[0] if f['guard'] in ('hand', 'end') else '', f['guard'] == 'ground' and f['what'][:12], f['how'] == 'ask' and ('colour' in f['what'], 'square' in f['what'] and f['what'][:30]))
        if key not in best or RANK[f['how']] < RANK[best[key]['how']]:
            best[key] = f
    return list(best.values())


def tell(found, say=print):
    """Prints what they found. Returns True when the thumbnail may go on."""
    bad = [f for f in found if f['how'] == 'stop']
    for f in found:
        if f['how'] == 'ok':
            continue
        say(f'  {"STOP" if f["how"] == "stop" else "LOOK"} {f["who"]}: {f["what"]}' + (f'\n       -> {f["fix"]}' if f['fix'] else ''))
    good = sorted({f['who'] for f in found if f['how'] == 'ok'} - {f['who'] for f in found if f['how'] != 'ok'})
    if good:
        say('  ok   ' + ', '.join(good) + ': whole, sharp and lit')
    return not bad


def questions(found):
    """What the blind critic has to answer: only where code is not sure."""
    return [f'{f["who"]}: {f["what"]}' for f in found if f['how'] == 'ask']


def photo(path, cutout=None, say=print):
    """A photo before it is used: may it be laid in? Judged as if its face were half as high as a thumbnail."""
    img = read(path, cv2.IMREAD_UNCHANGED)
    shape = img[..., 3] if img.ndim == 3 and img.shape[2] == 4 else None
    if cutout:
        shape = read(cutout, cv2.IMREAD_UNCHANGED)[..., 3]
    img = img[..., :3] if img.ndim == 3 else cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    f = faces(img)
    if not f:
        say(f'{path}: no face found')
        return []
    who, f = getattr(path, 'name', str(path)), f[0]
    out = of_head(img, shape, f['points'], who) if shape is not None else []
    k = 360 / f['box'][3]                               # half the height of a 1280 x 720 picture
    small = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    s = None if shape is None else cv2.resize(shape, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_AREA)
    out.append(of_face(small, [v * k for v in f['box']], who))
    out += of_hands(small, s, f['points'] * k, who)
    if shape is not None and (shape[-1] > 127).mean() > 0.02:
        below = (img.shape[0] - f['points'][:, 1].mean()) / f['box'][3]
        out.append(_say('end', 'ok', who, f'the photo ends {below:.1f} face heights under the face: the frame\'s bottom edge has to come before that', '', below))
    out = sorted(out, key=lambda q: RANK[q['how']])
    say(f'{path}:')
    tell(out, say)
    for q in out:
        if q['how'] == 'ok' and q['guard'] in ('end', 'face'):
            say(f'       {q["what"]}')
    return out
