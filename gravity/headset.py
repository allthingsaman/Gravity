"""His real head into a drawn scene. The picture model draws a person only as a lookalike, so the scene is drawn with
a stand-in whose head faces the same way as his photo, and his WHOLE cut-out head is set over it here: sized and
turned by the eyes, nose and mouth, faded at the jaw so the drawn neck stays, cut at the sides so no hand or shoulder
comes along, coloured and lit like the drawn face. After that: one soft pass of the model over the whole picture
(`python run.py blend`, strength 0.25) and `--core` to set his true eyes, nose and mouth back.

What fails (tested): only the inner face pasted (looks pasted), a turned stand-in under a frontal photo, anything
held in front of the face.

Four switches for a cleaner join (settings "headset", or the command's own words). All off = exactly as before:
  shirt    the photo's own collar and shirt are taken out of the head's cut-out by their colour (never a part of the face)
  soft     the fade at the jaw starts higher and is longer, and so is the one at the sides; with `shirt` his own jaw stays to its
           edge and the drawn neck and collar begin right there
  fingers  drawn hands on the hair stay in front of it with their sleeves, and the hair ends behind them
  colour   how much of the drawn face's colour goes onto the real one: 0.75 as before; 0.4 for a small head in strongly
           coloured light (with 0.75 it turned blue)
And one that lights the head like the body (0.4.0, the normal way now; off = as before):
  light    the stand-in's drawn face says from which side the scene's light comes, how strong and in which colour; the real
           head loses its own light and gets that one, hair and ears too. Then the same sharpness and the same grain as the
           drawn body, and a little of the background's colour at the edge. `lit()` says how it is measured.
           What it cannot do: throw a hard shadow (of the nose, of a hand) that the photo doesn't have, or invent a shine.

`twin` (after 0.4.0) is another way to the same end, and the surer one: the real figure is laid roughly into the scene BEFORE the
model draws, and that rough picture is its guide (`scene --edit --ref rough.png`). So the drawn man stands exactly where the real one
stood, with the same head, neck and collar. Then nothing has to be guessed: the light on the drawn twin goes over to the real head place
by place (`twin_light`), the skin gets ONE tint, never patches, and the join runs through the cloth where both look the same
(`_seam`). A thin cold line of light the game picture has on the skin goes first (`no_cold_edge`)."""
import cv2
import numpy as np

from . import feeling, origin
from .pictures import face_points, faces, read, write


AS_BEFORE = (0.80, 0.16, 1.55, 0.2)       # where the jaw's fade starts and how long it is; the same for the sides
SOFT = (0.50, 0.34, 2.1, 0.6)


def shirt_of(him, points):
    """Where the photo's own shirt is (0 or 1 for every dot): not the colour of his skin, from the mouth down, in one piece with
    what lies under the chin, and never inside the face itself (a cheek in shadow or in coloured light is no cloth). So grey hair at
    the ears and a beard stay his."""
    lab = cv2.cvtColor(him, cv2.COLOR_BGR2LAB).astype(np.float32)
    H, W = him.shape[:2]
    eyes, mouth = (points[0] + points[1]) / 2, (points[3] + points[4]) / 2
    em = float(np.linalg.norm(mouth - eyes))
    down = (mouth - eyes) / em
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    along = (xx - mouth[0]) * down[0] + (yy - mouth[1]) * down[1]
    across = np.abs((xx - mouth[0]) * down[1] - (yy - mouth[1]) * down[0])
    face = (along < -em * 0.15) & (along > -em * 0.9) & (across < em * 0.45)
    skin = [np.median(lab[..., ch][face]) for ch in (1, 2)]
    off = np.hypot(lab[..., 1] - skin[0], lab[..., 2] - skin[1])                       # how far from the skin's colour
    cloth = (off > 14) & (along > -em * 0.1)
    under = cloth & (along > em * 1.1)
    if under.sum() > 50:                                                               # nearer to the cloth's colour than to the skin's
        c = [np.median(lab[..., ch][under]) for ch in (1, 2)]
        cloth &= np.hypot(lab[..., 1] - c[0], lab[..., 2] - c[1]) < off * 1.5
    side = max(3, int(em * 0.08) | 1)
    small = max(3, int(em * 0.03) | 1)
    his = cv2.erode(feeling.face_area(him, points), np.ones((small, small), np.uint8)) > 0
    cloth = cv2.morphologyEx((cloth & ~his).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, piece = cv2.connectedComponents(cloth)
    low = np.unique(piece[(along > em) & (cloth > 0)])
    cloth = np.isin(piece, low[low > 0]).astype(np.uint8)
    return (cv2.dilate(cloth, np.ones((side, side), np.uint8)) > 0) & ~his


def _like(lab, where, far, dark):
    """Every dot in the colour of a sampled place (0 or 1), not much darker than it."""
    tone = [np.median(lab[..., ch][where]) for ch in range(3)] if where.any() else [0, 999, 999]
    return (np.hypot(lab[..., 1] - tone[1], lab[..., 2] - tone[2]) < far) & (lab[..., 0] > tone[0] * dark)


def fingers_over(scene, al, face, eyes, down, em, xx, yy):
    """A hand of the drawn body that lies on the hair stays in front of it, and so does its sleeve (0..1 for every dot): the drawn skin
    above the ears that comes in from outside the real head. The stand-in's own forehead (`face`: its brows to its chin) and
    loose spots are no hand, and neither is a sky in the colour of skin (too large)."""
    lab = cv2.cvtColor(scene, cv2.COLOR_BGR2LAB).astype(np.float32)
    along = (xx - eyes[0]) * down[0] + (yy - eyes[1]) * down[1]
    across = (xx - eyes[0]) * down[1] - (yy - eyes[1]) * down[0]

    skin = _like(lab, (along > em * 0.15) & (along < em * 0.75) & (np.abs(across) < em * 0.4), 17, 0.2)       # its shadow side too
    brow = across[(face > 0) & (along < em * 0.3)]
    lo, hi = (brow.min(), brow.max()) if brow.size else (-em * 0.75, em * 0.75)
    mid, half = (lo + hi) / 2, (hi - lo) / 2 + em * 0.05
    own = ((across - mid) / half) ** 4 + (np.minimum(along, 0) / (em * 1.05)) ** 4 < 1          # his forehead has round corners
    skin &= (along < -em * 0.2) & ~own
    k = np.ones((max(3, int(em * 0.03) | 1),) * 2, np.uint8)
    close = np.ones((max(5, int(em * 0.10) | 1),) * 2, np.uint8)

    def from_outside(m, near=None, most=8):
        m = cv2.morphologyEx(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, k), cv2.MORPH_CLOSE, close)
        n, piece = cv2.connectedComponents(m)
        good = np.unique(piece[((al < 0.05) if near is None else near) & (m > 0)])
        return np.isin(piece, [v for v in good if v > 0 and (em * 0.18) ** 2 < (piece == v).sum() < most * em ** 2])
    hand = from_outside(skin)
    if hand.any():
        sleeve = _like(lab, (along > em * 2.2) & (along < em * 3.2) & (np.abs(across) < em * 1.3), 16, 0.36)
        hand |= from_outside(sleeve & (along < em * 0.3) & ~own, cv2.dilate(hand.astype(np.uint8), close) > 0, 25)
    hand = hand.astype(np.uint8)
    cv2.drawContours(hand, cv2.findContours(hand, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, 1, -1)        # a shadow on the hand is no hole
    hand[own] = 0
    return np.clip(cv2.GaussianBlur(hand.astype(np.float32), (0, 0), max(1.2, em * 0.008)), 0, 1)


def beyond(hand, c):
    """What lies behind a hand, seen from the middle of the face: a hand that grips the hair ends the head there."""
    H, W = hand.shape
    far = int(np.hypot(max(c[0], W - c[0]), max(c[1], H - c[1]))) + 1
    size, at = (far, 2048), (float(c[0]), float(c[1]))
    rays = np.maximum.accumulate(cv2.warpPolar(hand.astype(np.float32), size, at, far, cv2.WARP_POLAR_LINEAR), axis=1)
    return np.clip(cv2.warpPolar(rays, (W, H), at, far, cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR), 0, 1)


def _ball(xx, yy, eyes, mouth, across, eye_d, em):
    """Which way every dot of a head looks, as if the head were an egg: to the side, down, toward us."""
    down = (mouth - eyes) / em
    mid = eyes + down * em * 0.25
    side = ((xx - mid[0]) * across[0] + (yy - mid[1]) * across[1]) / (eye_d * 1.45)
    low = ((xx - mid[0]) * down[0] + (yy - mid[1]) * down[1]) / (em * 2.1)
    far = np.sqrt(side ** 2 + low ** 2)
    k = 1 / np.maximum(1, far / 0.98)
    side, low = side * k, low * k
    return side, low, np.sqrt(np.clip(1 - side ** 2 - low ** 2, 0, 1))


def _light_on(ball):
    """The nine shapes a soft light can make on an egg (even, from a side, from above, from the front, and their mixtures)."""
    x, y, z = ball
    return np.stack([np.ones_like(x), x, y, z, x * y, x * z, y * z, x * x - y * y, 3 * z * z - 1], -1)


def _skin(img, ball, core):
    """The skin of a face: the colour of its middle, wherever on the head it is (not the hair, not the background)."""
    lab = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    mid = [np.median(lab[..., ch][core]) for ch in range(3)]
    near = np.hypot(lab[..., 1] - mid[1], lab[..., 2] - mid[2]) < 20
    x, y, z = ball
    return near & (lab[..., 0] > mid[0] * 0.35) & (z > 0.22) & (y > -0.62) & (y < 0.72)


def _shine(img, where, ball):
    """The light on a face, one colour at a time, fitted to its skin (eyes, brows, mouth and beard fall out as the dots that don't fit)."""
    B = _light_on(ball)[where]
    hold = np.diag([1, 1, 1, 1, 6, 6, 6, 6, 6]) * 2e-3               # the finer shapes only where the skin really shows them
    out = []
    for ch in range(3):
        y, keep, x = img[..., ch][where], np.ones(len(B), bool), None
        for _ in range(6):
            A = B[keep]
            x = np.linalg.solve(A.T @ A + hold * len(A), A.T @ y[keep])
            off = y - B @ x
            s = np.median(np.abs(off[keep])) * 1.5 + 1e-5
            keep = (off > -1.6 * s) & (off < 2.6 * s)
            if keep.sum() < 90:
                break
        out.append(x)
    return np.array(out)


def _spread(rest, where):
    """How contrasty a face is, its light taken away."""
    v = rest[where]
    return float(np.percentile(v, 84) - np.percentile(v, 16)) / 2 + 1e-4


def lit(head, scene, ball, core, colour=0.75):
    """The real head in the scene's light. Both faces are taken as an egg under a soft light (`_shine`); the head is divided by its
    own light and multiplied by the drawn one's. The side of the light goes over fully, its overall brightness and tint by
    `colour`, because a part of that is the stand-in's own skin. Then the same contrast."""
    h, s = [(np.clip(i, 0, 255).astype(np.float32) / 255) ** 2.2 for i in (head, scene)]
    sh, ss = _skin(head, ball, core), _skin(scene, ball, core)
    sh, ss = [m if m.sum() > 400 else core for m in (sh, ss)]
    seen = [(np.percentile(np.r_[ball[k][sh], ball[k][ss]], 2), np.percentile(np.r_[ball[k][sh], ball[k][ss]], 98)) for k in (0, 1)]
    x, y = [np.clip(ball[k], *seen[k]) for k in (0, 1)]                 # above the forehead the light is taken as at its edge
    B = _light_on((x, y, np.sqrt(np.clip(1 - x * x - y * y, 0, 1))))
    grey = np.array([0.114, 0.587, 0.299], np.float32)
    own, new = [np.maximum(B @ _shine(i, m, ball).T, 1e-4) for i, m in ((h, sh), (s, ss))]
    own, new = [np.maximum(f, 0.10 * np.median(f[core], 0)) for f in (own, new)]
    m_own, m_new = np.median(own[core], 0), np.median(new[core], 0)
    rest = [np.log(np.maximum(i @ grey, 2e-4) / (f @ grey)) for i, f in ((h, own), (s, new))]
    more = np.clip(_spread(rest[1], core) / _spread(rest[0], core), 0.8, 1.35) - 1
    gain = np.clip((new / m_new) / (own / m_own), 0.25, 2.2) * (m_new / np.maximum(m_own, 1e-3)) ** colour
    dark = np.clip(1 - (h @ grey) / 0.05, 0, 1)[..., None]                                 # what is black in the photo gets no light
    gain = gain * (1 - dark) + np.minimum(gain, 1) * dark
    out = h * gain * np.exp(np.clip(more * rest[0], -1.2, 0.12))[..., None]               # never a foggy eye
    out = np.where(out > 0.8, 0.8 + 0.2 * np.tanh((out - 0.8) / 0.2), out)                # no burnt-out cheek
    return np.clip(out, 0, 1) ** (1 / 2.2) * 255


def near_skin(head, scene, ball, core, eye_d, much=0.8):
    """What the egg missed: where both faces show skin, the large soft patches of light and colour go nearer to the drawn ones."""
    la, lb = [cv2.cvtColor(np.clip(i, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32) for i in (head, scene)]
    wa, wb = [(_skin(i, ball, core) & (cv2.dilate(core.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)).astype(np.float32) for i in (head, scene)]
    sig = eye_d * 0.32
    na, nb = [cv2.GaussianBlur(w, (0, 0), sig) + 1e-4 for w in (wa, wb)]
    where = np.clip(np.minimum(na, nb) * 2.2 - 0.15, 0, 1) * much
    for ch in range(3):
        off = cv2.GaussianBlur(lb[..., ch] * wb, (0, 0), sig) / nb - cv2.GaussianBlur(la[..., ch] * wa, (0, 0), sig) / na
        la[..., ch] += np.clip(off, -45, 45) * where * (1 if ch else np.clip(la[..., 0] / 90, 0, 1))              # a dark eye stays dark
    return cv2.cvtColor(np.clip(la, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)


def _fine(grey, where, s=1.0):
    """How sharp a part is: its finest detail beside its middle detail (so a contrasty picture is not taken for a sharp one)."""
    a = np.abs(grey - cv2.GaussianBlur(grey, (0, 0), s))[where].mean()
    b = np.abs(cv2.GaussianBlur(grey, (0, 0), s) - cv2.GaussianBlur(grey, (0, 0), s * 4))[where].mean()
    return float(a / (b + 1e-6))


def _grain(grey, where):
    """The noise in the calmest skin."""
    d = grey - cv2.GaussianBlur(grey, (0, 0), 1.0)
    v = np.sqrt(cv2.boxFilter(d * d, -1, (9, 9)))[where]
    return float(np.percentile(v, 15)) if v.size else 0.0


def same_lens(head, scene, core, seed=7):
    """The head as sharp and as grainy as the drawn body, never sharper by force. Returns it and what was done."""
    g = lambda i: cv2.cvtColor(np.clip(i, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    want, have, done = _fine(g(scene), core), _fine(g(head), core), 'as sharp as the body'
    if have > want * 1.12:
        steps = [0.4, 0.55, 0.7, 0.9, 1.1, 1.4, 1.8, 2.3, 3.0]
        s = min(steps, key=lambda k: abs(_fine(g(cv2.GaussianBlur(head, (0, 0), k)), core) - want))
        head, done = cv2.GaussianBlur(head, (0, 0), s), f'softened a little ({s} px) to the body\'s sharpness'
    elif have < want * 0.75:
        done = 'softer than the body: use `lift` on the head first'
    more = _grain(g(scene), core) ** 2 - _grain(g(head), core) ** 2
    if more > 0.05:
        head = head + np.random.default_rng(seed).normal(0, min(6.0, more ** 0.5 * 1.25), head.shape[:2]).astype(np.float32)[..., None]
    return np.clip(head, 0, 255), done


def _guided(g, d, w, r, eps):
    """`d` as a smooth function of `g`, only where `w` counts: it follows the edges of `g` and forgets the detail of `d`."""
    b = lambda x: cv2.blur(x, (2 * r + 1, 2 * r + 1))
    n = b(w) + 1e-4
    mg, md = b(g * w) / n, b(d * w) / n
    a = np.clip((b(g * d * w) / n - mg * md) / (b(g * g * w) / n - mg * mg + eps), 0, 3)
    c = md - a * mg
    return b(a * n) / b(n) * g + b(c * n) / b(n)


def twin_light(real, drawn, al, core, eye_d, much=1.0, tint=0.75):
    """The real head in the light the model gave to its own drawing of the very same head in the same place. Only the large soft shapes
    of light go over; the pores, the stubble and the wrinkles are the real ones. The colour goes over as one number for the whole head,
    measured on the middle of the face: a pink nose or a green cheek of the drawing stays behind."""
    k, grey = min(1.0, 48 / eye_d), np.array([0.114, 0.587, 0.299], np.float32)
    H, W = real.shape[:2]
    small = lambda i: cv2.resize(i.astype(np.float32), None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    line = lambda i: (np.clip(i, 0, 255).astype(np.float32) / 255) ** 2.2
    r, d, a, c = small(line(real)), small(line(drawn)), small(al), small(core) > 0.5
    e = eye_d * k
    lr, ld = [cv2.GaussianBlur(np.log(i @ grey + 0.004), (0, 0), max(0.6, e * 0.05)) for i in (r, d)]
    w = (a > 0.6) * np.exp(-((ld - lr - np.median((ld - lr)[c])) / 0.9) ** 2).astype(np.float32)          # where something else is drawn it doesn't count
    gain = np.clip(_guided(lr, ld, w.astype(np.float32), max(2, int(e * 0.30)), 0.02) - lr, -1.3, 1.3)
    gain = cv2.resize(np.exp(cv2.GaussianBlur(gain, (0, 0), e * 0.10) * much), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    seen = lambda i: i[c][(i[c] @ grey) > 1e-4]          # a quite black dot (a pupil, a deep shadow) has no colour to measure
    own, new = [np.median(i / (i @ grey)[:, None], 0) if len(i) else np.ones(3, np.float32) for i in (seen(r), seen(d))]
    t = (new / np.maximum(own, 1e-3)) ** tint
    out = line(real) * gain * (t / ((own * t) @ grey / (own @ grey)))
    out = np.where(out > 0.8, 0.8 + 0.2 * np.tanh((out - 0.8) / 0.2), out)
    return np.clip(out, 0, 1) ** (1 / 2.2) * 255


def _seam(real, scene, must, may):
    """Where the real picture ends and the drawn one begins: through places where both look the same. `must` is always real, outside
    `may` everything is drawn (0 or 1 for every dot)."""
    k = min(1.0, 900 / max(real.shape[:2]))
    s = lambda i, how=cv2.INTER_AREA: cv2.resize(i, None, fx=k, fy=k, interpolation=how)
    a, b = [s(np.clip(i, 0, 255).astype(np.uint8)).astype(np.float32) for i in (real, scene)]
    must_s, may_s = [s(m.astype(np.uint8), cv2.INTER_NEAREST) for m in (must, may)]
    masks = cv2.detail_GraphCutSeamFinder('COST_COLOR_GRAD').find([a, b], [(0, 0), (0, 0)], [may_s * 255, (1 - must_s) * 255])
    m = masks[0].get() if hasattr(masks[0], 'get') else masks[0]
    m = cv2.resize(m.astype(np.float32) / 255, real.shape[1::-1], interpolation=cv2.INTER_LINEAR)
    return np.maximum((m > 0.5).astype(np.float32), must.astype(np.float32)) * may


def no_cold_edge(img, points, figure):
    """A game picture often has a thin cold line of light on the edge of a nostril or under the jaw. In another scene that light has no
    lamp, and small it reads like a ring in the nose. Thin lines on the skin that are bluer than grey take the skin's own colour and
    brightness; the eyes, the mouth and anything wide (a grey beard, a blue scarf) stay. `figure`: where he is in the picture (0 or 1)."""
    eyes, mouth = (points[0] + points[1]) / 2, (points[3] + points[4]) / 2
    e, m = float(np.linalg.norm(points[1] - points[0])), float(np.linalg.norm(mouth - eyes))
    where = feeling.face_area(img, points).astype(np.uint8)
    where = cv2.dilate(where, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(m * 0.14) + 1,) * 2))
    where &= figure.astype(np.uint8)
    for q in points[:2]:
        cv2.ellipse(where, (int(q[0]), int(q[1])), (int(e * 0.34), int(e * 0.22)), 0, 0, 360, 0, -1)
    cv2.ellipse(where, (int(mouth[0]), int(mouth[1])), (int(np.linalg.norm(points[4] - points[3]) * 0.6) + 1, int(m * 0.22)), 0, 0, 360, 0, -1)
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    bright = np.median(lab[..., 0][(where > 0) & (lab[..., 2] > 134)]) if ((where > 0) & (lab[..., 2] > 134)).any() else 255
    cold = ((lab[..., 2] < 127) & (lab[..., 0] > bright * 0.55) & (where > 0)).astype(np.uint8)          # light, not the dark edge of the hair
    r = max(1, int(e * 0.07))
    round_ = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))
    thin = cold & (1 - cv2.dilate(cv2.morphologyEx(cold, cv2.MORPH_OPEN, round_(r)), round_(r)))
    thin = cv2.dilate(thin, round_(max(1, r // 2))) & where
    if not thin.any():
        return img
    skin = ((where > 0) & (thin == 0) & (lab[..., 2] > 134)).astype(np.float32)
    n = cv2.GaussianBlur(skin, (0, 0), e * 0.10)[..., None]
    near = cv2.GaussianBlur(lab * skin[..., None], (0, 0), e * 0.10) / (n + 1e-3)
    near[..., 0] = np.minimum(near[..., 0], lab[..., 0])
    s = cv2.GaussianBlur(thin.astype(np.float32), (0, 0), max(0.8, r * 0.35))[..., None] * np.clip(n * 20, 0, 1)
    return cv2.cvtColor(np.clip(lab * (1 - s) + near * s, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


def _face_at(img, at=None):
    """The five points of the biggest face, or of the one nearest to a place (parts of the picture, 0 to 1)."""
    found = faces(img, side=min(1280, max(img.shape[:2])))
    if not found:
        raise SystemExit('I could not find a face in that picture. Use one where the face is clear and looks at the camera.')
    if at is None:
        return found[0]['points']
    place = np.array([at[0] * img.shape[1], at[1] * img.shape[0]])
    return min(found, key=lambda f: float(np.linalg.norm(f['points'].mean(0) - place)))['points']


def set_twin(scene_path, his_path, cut_path, out_path, at=None, whole=False, much=1.0, tint=0.75, fingers=False, say=print):
    """The real head back over its own drawing (the module's text, `twin`). `whole`: the whole cut-out figure, not only the head: for one
    that nothing stands in front of. Several people in a scene: `at` says which face. `fingers`: the drawn hands on his head stay in front."""
    origin.head_may_be_set(his_path)
    scene, him, cut = read(scene_path), read(his_path), read(cut_path, cv2.IMREAD_UNCHANGED)
    H, W = scene.shape[:2]
    fs, fh = _face_at(scene, at), face_points(him)
    ps, ph = feeling.points(scene, fs), feeling.points(him, fh)
    if ps is None or ph is None:
        ps, ph = fs, fh
    him = no_cold_edge(him, fh, cut[..., 3] > 127)
    A, _ = cv2.estimateAffinePartial2D(ph.astype(np.float32), ps.astype(np.float32), method=cv2.LMEDS)
    eyes, mouth = (fs[0] + fs[1]) / 2, (fs[3] + fs[4]) / 2
    eye_d, em = float(np.linalg.norm(fs[1] - fs[0])), float(np.linalg.norm(mouth - eyes))
    off = float(np.median(np.linalg.norm(ph @ A[:, :2].T + A[:, 2] - ps, axis=1))) / em
    how = cv2.INTER_AREA if np.linalg.norm(A[0, :2]) < 0.6 else cv2.INTER_CUBIC
    put = lambda i, edge=cv2.BORDER_CONSTANT: cv2.warpAffine(i, A, (W, H), flags=how, borderMode=edge)
    rgb, al = put(him, cv2.BORDER_REFLECT), put(cut[..., 3]).astype(np.float32) / 255
    c, ang = eyes * 0.45 + mouth * 0.55, np.degrees(np.arctan2(*(fs[1] - fs[0])[::-1]))
    core = np.zeros((H, W), np.uint8)
    cv2.ellipse(core, (int(c[0]), int(c[1])), (int(eye_d * 0.95), int(em * 1.25)), ang, 0, 360, 1, -1)
    lit_ = twin_light(rgb, scene, al, core, max(eye_d, em * 0.8), much, tint)
    al = cv2.GaussianBlur(cv2.erode(al, np.ones((3, 3), np.uint8)), (0, 0), max(0.8, em * 0.006))
    if not whole:
        down = (mouth - eyes) / em
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        along = (xx - mouth[0]) * down[0] + (yy - mouth[1]) * down[1]
        cloth = put(shirt_of(him, fh).astype(np.uint8) * 255) > 127
        must = (al > 0.5) & (along < em * 0.95) & ~cloth                         # the head and the upper neck
        may = (al > 0.02) & (along < em * 2.3)
        if fingers:
            hand = fingers_over(scene, al, feeling.face_area(scene, fs), eyes, down, em, xx, yy)
            hand = np.maximum(hand, beyond(hand, c))
            must &= cv2.dilate(hand, np.ones((3, 3), np.uint8), iterations=max(2, int(em * 0.03))) < 0.05
            may &= hand < 0.5
            al = al * (1 - hand)
        m = _seam(lit_, scene, cv2.erode(must.astype(np.uint8), np.ones((3, 3), np.uint8)), may.astype(np.uint8))
        al = al * cv2.GaussianBlur(m, (0, 0), max(1.0, em * 0.02))
    _finish(out_path, lit_, al, scene, None, None, c, eye_d, em, ang, his_path)
    say(f'{out_path}: {"he" if whole else "his head"} set back over his own drawing, in its light; the face is {int(eye_d * 2.3)} px wide in the scene')
    if off > 0.05:
        say(f'LOOK: the drawing is not quite the same head (off by {off:.0%} of the face): another --seed, or say "keep both exactly as they are" in the words.')
    return off


def set_head(scene_path, his_path, cut_path, out_path, grow=1.05, core=None, final=None, shirt=False, soft=False,
             fingers=False, colour=0.75, light=False):
    """`soft` may also be the four numbers themselves (AS_BEFORE, SOFT)."""
    origin.head_may_be_set(his_path)
    chin_at, chin_fade, side_at, side_fade = soft if isinstance(soft, (tuple, list)) else SOFT if soft else AS_BEFORE
    scene, him, cut = read(scene_path), read(his_path), read(cut_path, cv2.IMREAD_UNCHANGED)
    H, W = scene.shape[:2]
    ps, ph = face_points(scene), face_points(him)
    A, _ = cv2.estimateAffinePartial2D(ph.astype(np.float32), ps.astype(np.float32), method=cv2.LMEDS)
    eyes, mouth = (ps[0] + ps[1]) / 2, (ps[3] + ps[4]) / 2
    c = eyes * 0.45 + mouth * 0.55
    eye_d, em = np.linalg.norm(ps[1] - ps[0]), np.linalg.norm(mouth - eyes)
    down = (mouth - eyes) / em
    A[:, :2] *= grow
    A[:, 2] = c + grow * (A[:, 2] - c)                      # a little bigger, around the face's middle
    interp = cv2.INTER_AREA if abs(A[0, 0]) < 0.6 else cv2.INTER_LANCZOS4
    if shirt:
        cut = cut.copy()
        cut[..., 3][shirt_of(him, ph) > 0] = 0
    rgb = cv2.warpAffine(him, A, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)
    al = cv2.warpAffine(cut[..., 3], A, (W, H), flags=cv2.INTER_AREA).astype(np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    along = (xx - mouth[0]) * down[0] + (yy - mouth[1]) * down[1]          # how far below the mouth, along the face
    side = np.abs((xx - mouth[0]) * down[1] - (yy - mouth[1]) * down[0])
    chin = em * (chin_at + 0.22 * np.clip(1 - side / (eye_d * 1.1), 0, 1))    # the jaw is lower in the middle
    fade = np.clip(1 - (along - chin) / (em * chin_fade), 0, 1)             # the drawn neck and shirt stay
    if soft and shirt:                                                     # his own jaw to its edge, beside and under it the drawn neck
        jaw = cv2.warpAffine(feeling.face_area(him, ph) * 255, A, (W, H), flags=cv2.INTER_AREA).astype(np.float32) / 255
        jaw = np.clip(cv2.GaussianBlur(jaw, (0, 0), em * 0.035) * 2 - 0.55, 0, 1)
        neck = np.clip(1 - (along - em * 0.02) / (em * 0.30), 0, 1)
        slab = cv2.cvtColor(scene, cv2.COLOR_BGR2LAB).astype(np.float32)
        collar = _like(slab, (along > em * 1.3) & (along < em * 2.3) & (side < em * 1.3), 9, 0.5) & (along > -em * 0.3)
        collar = cv2.morphologyEx(collar.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(np.float32)
        neck *= 1 - cv2.GaussianBlur(collar, (0, 0), 1.5)                  # the drawn collar lies in front of his neck
        fade = np.maximum(jaw, np.minimum(fade, neck))
    al *= fade
    side_c = np.abs((xx - c[0]) * down[1] - (yy - c[1]) * down[0])
    wide = eye_d
    if soft:            # the eyes of a turned head stand closer together, and the back of the head shows: above the mouth it is wider
        turned = max(eye_d, em) * (1 + min(abs(feeling.turned(ph)), 40) / 60)
        wide = eye_d + (max(turned, eye_d) - eye_d) * np.clip(0.5 - along / em, 0, 1)
    al *= np.clip(1 - (side_c - wide * side_at) / (wide * side_fade), 0, 1)       # only the head: no hand or shoulder
    al = cv2.GaussianBlur(cv2.erode(al, np.ones((3, 3), np.uint8)), (0, 0), 1.0)
    if fingers:
        hand = fingers_over(scene, al, feeling.face_area(scene, ps), eyes, down, em, xx, yy)
        al *= 1 - np.maximum(hand, beyond(hand, c))
    # the light: the colours and the big light-and-shadow shapes of the drawn face, onto his face
    core_m = np.zeros((H, W), np.uint8)
    ang = np.degrees(np.arctan2(*(ps[1] - ps[0])[::-1]))
    cv2.ellipse(core_m, (int(c[0]), int(c[1])), (int(eye_d * 0.95), int(em * 1.25)), ang, 0, 360, 255, -1)
    m = core_m > 0
    if light:
        ball = _ball(xx, yy, eyes, mouth, (ps[1] - ps[0]) / eye_d, eye_d, em)
        rgb2, lens = same_lens(near_skin(lit(rgb, scene, ball, m, colour), scene, ball, m, eye_d, min(0.8, colour + 0.05)), scene, m)
        edge = np.clip(cv2.GaussianBlur(1 - al, (0, 0), eye_d * 0.10) * 1.6, 0, 1)[..., None] * al[..., None]       # the air around him
        near = cv2.GaussianBlur(scene.astype(np.float32), (0, 0), eye_d * 0.25)
        rgb2 = 255 - (255 - rgb2) * (1 - edge * near / 255 * 0.22)
        _finish(out_path, rgb2, al, scene, core, final, c, eye_d, em, ang, his_path)
        print(f'{out_path}: his head set in and lit like the body ({lens}); the face is {int(eye_d * 2.3)} px wide in the scene')
        more = feeling.turned(ps) - feeling.turned(ph)
        if abs(more) >= 5:
            print(f'LOOK: the drawn head is turned about {abs(more):.0f} degrees more to our {"right" if more > 0 else "left"} than the real one: '
                  f'that shows. A game character\'s head can follow (feel ... --turn {-more:.0f}); else another --seed of the body, or another photo.')
        return
    la = cv2.cvtColor(rgb, cv2.COLOR_BGR2LAB).astype(np.float32)
    lb = cv2.cvtColor(scene, cv2.COLOR_BGR2LAB).astype(np.float32)
    k = colour
    for ch in range(3):
        sa, sb = la[..., ch][m].std() + 1e-6, lb[..., ch][m].std()
        mean = lb[..., ch][m].mean() * k + la[..., ch][m].mean() * (1 - k)
        la[..., ch] = (la[..., ch] - la[..., ch][m].mean()) * ((sb / sa) * k + 1 - k) + mean
    sig = eye_d * 0.45
    cf = core_m.astype(np.float32) / 255
    w = cv2.GaussianBlur(cf, (0, 0), sig) + 1e-4
    inside = cv2.GaussianBlur(cf, (0, 0), eye_d * 0.25)
    for ch in range(3):
        lowa = cv2.GaussianBlur(la[..., ch] * cf, (0, 0), sig) / w
        lowb = cv2.GaussianBlur(lb[..., ch] * cf, (0, 0), sig) / w
        la[..., ch] += (lowb - lowa) * inside * (0.8 if ch == 0 else 0.6) * (colour / 0.75)
    rgb2 = cv2.cvtColor(np.clip(la, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    _finish(out_path, rgb2, al, scene, core, final, c, eye_d, em, ang, his_path)
    print(f'{out_path}: his head set in; the face is {int(eye_d * 2.3)} px wide in the scene')


def _finish(out_path, rgb2, al, scene, core, final, c, eye_d, em, ang, his_path=None):
    H, W = scene.shape[:2]
    out = rgb2 * al[..., None] + scene * (1 - al[..., None])
    write(out_path, out.astype(np.uint8))
    if his_path is not None:
        origin.mark(out_path, **{'from': 'scene', 'face': str(his_path)})
    if core and final:          # after the blending pass: his true eyes, nose and mouth set back softly
        hz = cv2.resize(read(core), (W, H)).astype(np.float32)
        inner = np.zeros((H, W), np.uint8)
        cv2.ellipse(inner, (int(c[0]), int(c[1])), (int(eye_d * 0.82), int(em * 1.05)), ang, 0, 360, 255, -1)
        s = cv2.GaussianBlur(inner.astype(np.float32) / 255, (0, 0), eye_d * 0.18)[..., None] * 0.85 * al[..., None]
        write(final, (out * s + hz * (1 - s)).astype(np.uint8))
