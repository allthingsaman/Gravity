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
           coloured light (with 0.75 it turned blue)"""
import cv2
import numpy as np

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


def set_head(scene_path, his_path, cut_path, out_path, grow=1.05, core=None, final=None, shirt=False, soft=False,
             fingers=False, colour=0.75):
    """`soft` may also be the four numbers themselves (AS_BEFORE, SOFT)."""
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
    out = rgb2 * al[..., None] + scene * (1 - al[..., None])
    write(out_path, out.astype(np.uint8))
    if core and final:          # after the blending pass: his true eyes, nose and mouth set back softly
        hz = cv2.resize(read(core), (W, H)).astype(np.float32)
        inner = np.zeros((H, W), np.uint8)
        cv2.ellipse(inner, (int(c[0]), int(c[1])), (int(eye_d * 0.82), int(em * 1.05)), ang, 0, 360, 255, -1)
        s = cv2.GaussianBlur(inner.astype(np.float32) / 255, (0, 0), eye_d * 0.18)[..., None] * 0.85 * al[..., None]
        write(final, (out * s + hz * (1 - s)).astype(np.uint8))
    print(f'{out_path}: his head set in; the face is {int(eye_d * 2.3)} px wide in the scene')
