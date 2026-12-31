"""His real head into a drawn scene. The picture model draws a person only as a lookalike, so the scene is drawn with
a stand-in whose head faces the same way as his photo, and his WHOLE cut-out head is set over it here: sized and
turned by the eyes, nose and mouth, faded at the jaw so the drawn neck stays, cut at the sides so no hand or shoulder
comes along, coloured and lit like the drawn face. After that: one soft pass of the model over the whole picture
(`python run.py blend`, strength 0.25) and `--core` to set his true eyes, nose and mouth back.

What fails (tested): only the inner face pasted (looks pasted), a turned stand-in under a frontal photo, anything
held in front of the face.

Four switches for a cleaner join (settings "headset", or the command's own words). All off = exactly as before:
  shirt    the photo's own collar and shirt are taken out of the head's cut-out by their colour
  soft     the fade at the jaw starts higher and is longer, and so is the one at the sides
  fingers  drawn fingers that lie on the hair stay in front of it (a stand-in with his hands on his head)
  colour   how much of the drawn face's colour goes onto the real one: 0.75 as before; 0.4 for a small head in strongly
           coloured light (with 0.75 it turned blue)
And one that lights the head like the body (0.4.0, the normal way now; off = as before):
  light    the stand-in's drawn face says from which side the scene's light comes, how strong and in which colour; the real
           head loses its own light and gets that one, hair and ears too. Then the same sharpness and the same grain as the
           drawn body, and a little of the background's colour at the edge. `lit()` says how it is measured.
           What it cannot do: throw a hard shadow (of the nose, of a hand) that the photo doesn't have, or invent a shine."""
import cv2
import numpy as np

from . import origin
from .pictures import face_points, read, write


AS_BEFORE = (0.80, 0.16, 1.55, 0.2)       # where the jaw's fade starts and how long it is; the same for the sides
SOFT = (0.50, 0.34, 2.1, 0.6)


def shirt_of(him, points):
    """Where the photo's own shirt is (0 or 1 for every dot): not the colour of his skin, from the mouth down, and in one piece
    with what lies under the chin. So grey hair at the ears and a beard stay his."""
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
    cloth = ((off > 14) & (along > -em * 0.1)).astype(np.uint8)
    cloth = cv2.morphologyEx(cloth, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, piece = cv2.connectedComponents(cloth)
    low = np.unique(piece[(along > em) & (cloth > 0)])
    cloth = np.isin(piece, low[low > 0]).astype(np.uint8)
    side = max(3, int(em * 0.08) | 1)
    return cv2.dilate(cloth, np.ones((side, side), np.uint8))


def fingers_over(scene, rgb, eyes, down, em, xx, yy):
    """A hand of the drawn body that lies on the hair stays in front of it (0..1 for every dot): skin in the drawn scene,
    hair in the real head, above the brows."""
    dark = cv2.cvtColor(rgb, cv2.COLOR_BGR2GRAY) < 95
    b, g, r = [scene[..., k].astype(np.int32) for k in range(3)]
    skin = (r > 115) & (r - b > 38) & (r >= g)
    up = ((xx - eyes[0]) * down[0] + (yy - eyes[1]) * down[1]) < -em * 0.55
    f = cv2.morphologyEx((dark & skin & up).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    f = cv2.GaussianBlur(cv2.dilate(f, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 2.0)
    return np.clip(f, 0, 1)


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
    out = h * gain * np.exp(np.clip(more * rest[0], -1.2, 0.5))[..., None]
    out = np.where(out > 0.8, 0.8 + 0.2 * np.tanh((out - 0.8) / 0.2), out)                # no burnt-out cheek
    return np.clip(out, 0, 1) ** (1 / 2.2) * 255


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
    al *= np.clip(1 - (along - chin) / (em * chin_fade), 0, 1)             # the drawn neck and shirt stay
    side_c = np.abs((xx - c[0]) * down[1] - (yy - c[1]) * down[0])
    al *= np.clip(1 - (side_c - eye_d * side_at) / (eye_d * side_fade), 0, 1)       # only the head: no hand or shoulder
    al = cv2.GaussianBlur(cv2.erode(al, np.ones((3, 3), np.uint8)), (0, 0), 1.0)
    if fingers:
        al *= 1 - fingers_over(scene, rgb, eyes, down, em, xx, yy)
    # the light: the colours and the big light-and-shadow shapes of the drawn face, onto his face
    core_m = np.zeros((H, W), np.uint8)
    ang = np.degrees(np.arctan2(*(ps[1] - ps[0])[::-1]))
    cv2.ellipse(core_m, (int(c[0]), int(c[1])), (int(eye_d * 0.95), int(em * 1.25)), ang, 0, 360, 255, -1)
    m = core_m > 0
    if light:
        ball = _ball(xx, yy, eyes, mouth, (ps[1] - ps[0]) / eye_d, eye_d, em)
        rgb2, lens = same_lens(lit(rgb, scene, ball, m, colour), scene, m)
        edge = np.clip(cv2.GaussianBlur(1 - al, (0, 0), eye_d * 0.10) * 1.6, 0, 1)[..., None] * al[..., None]       # the air around him
        near = cv2.GaussianBlur(scene.astype(np.float32), (0, 0), eye_d * 0.25)
        rgb2 = 255 - (255 - rgb2) * (1 - edge * near / 255 * 0.22)
        _finish(out_path, rgb2, al, scene, core, final, c, eye_d, em, ang, his_path)
        print(f'{out_path}: his head set in and lit like the body ({lens}); the face is {int(eye_d * 2.3)} px wide in the scene')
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
