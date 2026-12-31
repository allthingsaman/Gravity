"""The builder of 0.4.0 (compose.py and words.py as they were on 31 Dec 2026), kept so that a test can say: with the new switches off,
today's builder gives the same picture, dot for dot. Not used by Gravity itself."""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from gravity import config
from gravity.pictures import faces, read, screen

STYLES = {                     # letters, bar (None = no bar, letters with an edge)
    'yellow-bar': ((10, 10, 10), (255, 214, 0, 255)),
    'black-bar': ((255, 255, 255), (14, 14, 14, 255)),
    'white-bar': ((14, 14, 14), (250, 250, 250, 255)),
    'red-bar': ((255, 255, 255), (214, 26, 26, 255)),
    'outline': ((255, 255, 255), None),
    'outline-yellow': ((255, 214, 0), None),
}


def _box(text, size, style, font_path, H):
    fill, back = STYLES[style]
    try:
        f = ImageFont.truetype(font_path, size)
    except OSError:                      # the font file is not on this computer: PIL's own, so nothing stops
        f = ImageFont.load_default(size)
    l, t, r, b = f.getbbox(text)
    if back:
        pad = int(size * 0.10 + H * 0.0075)        # small words get a little more room in their bar
        w, h = r - l + pad * 2, b - t + int(pad * 1.5)
        box = Image.new('RGBA', (w + 24, h + 24), (0, 0, 0, 0))
        dr = ImageDraw.Draw(box)
        dr.rounded_rectangle((12, 12, w + 12, h + 12), radius=int(size * 0.14), fill=back)
        dr.text((12 + pad - l, 12 + int(pad * 0.75) - t), text, font=f, fill=fill)
    else:
        edge = max(3, int(size * 0.07))
        w, h = r - l + edge * 2, b - t + edge * 2
        box = Image.new('RGBA', (w + 24, h + 24), (0, 0, 0, 0))
        ImageDraw.Draw(box).text((12 + edge - l, 12 + edge - t), text, font=f, fill=fill, stroke_width=edge, stroke_fill=(8, 8, 8))
        box = _no_holes(box, edge)
    return box


def _no_holes(box, edge):
    """The picture behind the words must not look through between two bars of a letter (an E next to a G): gaps narrower than
    the dark edge are dark too. The outside of the words stays as it was."""
    k = edge // 2 * 2 + 1
    a = ImageOps.expand(box.split()[3], k, 0)
    a = a.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.MinFilter(k))
    under = Image.new('RGBA', box.size, (8, 8, 8, 0))
    under.putalpha(ImageOps.crop(a, k))
    return Image.alpha_composite(under, box)


def put_all(img, words, tilt=3, font=None):
    """Draws the words on the picture (in place). Returns where each landed: text, box (x, y, w, h), letter height."""
    W, H = img.size
    font_path = font or config.settings().get('font')
    placed = []
    for w in words:
        style = w.get('style', 'yellow-bar')
        if style not in STYLES:
            raise SystemExit(f'The word style "{style}" does not exist. The styles are: {", ".join(STYLES)}.')
        size = int(H * w.get('size', 0.12))
        box = _box(w['text'], size, style, w.get('font') or font_path, H)
        rr = box.rotate(w.get('tilt', tilt), expand=True, resample=Image.BICUBIC)
        x, y = int(W * w['at'][0]), int(H * w['at'][1])
        sh = Image.new('RGBA', rr.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 170), mask=rr.split()[3])
        sh = sh.filter(ImageFilter.GaussianBlur(12))
        img.paste(sh, (x + 10, y + 16), sh)
        img.paste(rr, (x, y), rr)
        placed.append({'text': w['text'], 'box': [x, y, rr.size[0], rr.size[1]], 'letters': size})
    return placed


def sheet(size, lines, font=None):
    """A white sheet with printed lines, as a picture (blue, green, red), for the "print" layer. Each line: "text", "at" (its middle from
    the top, 0 to 1), "size" (the letters' height, a part of the sheet's height), "colour", "font", "align" ("left", "right"; else in the
    middle), "wide" (never wider than this part of the sheet), or "rule": true for a printed line across."""
    W, H = size
    img = Image.new('RGB', (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    for k in lines:
        y, colour = H * k.get('at', 0.5), tuple(k.get('colour') or (30, 30, 34))
        if k.get('rule'):
            d.rectangle((W * 0.07, y - H * 0.004, W * 0.93, y + H * 0.004), fill=colour)
            continue
        px, most = max(6, int(H * k.get('size', 0.1))), W * k.get('wide', 0.88)
        while True:
            try:
                f = ImageFont.truetype(k.get('font') or font or config.settings().get('font'), px)
            except OSError:
                f = ImageFont.load_default(px)
            l, t, r, b = f.getbbox(k['text'])
            if r - l <= most or px <= 6:
                break
            px = max(6, int(px * min(0.98, most / (r - l))))
        x = {'left': W * 0.07, 'right': W * 0.93 - (r - l)}.get(k.get('align'), (W - (r - l)) / 2)
        d.text((x - l, y - (t + b) / 2), k['text'], font=f, fill=colour)
    return np.asarray(img)[..., ::-1].copy()


class Frame:
    """What the layers share: the size, the light's colour, the picture so far and what was measured on the way."""

    def __init__(self, recipe, folder):
        self.folder = Path(folder)
        self.W, self.H = recipe.get('size') or config.settings()['size']
        r, g, b = recipe.get('light') or [77, 255, 107]
        self.light = np.array([b, g, r], np.float32) / max(r, g, b, 1)
        self.yy, self.xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        self.pic = np.zeros((self.H, self.W, 3), np.float32)
        self.facts = {'size': [self.W, self.H], 'faces': [], 'words': []}

    def file(self, name):
        p = Path(name)
        p = p if p.is_absolute() else self.folder / p
        if not p.exists():
            raise SystemExit(f'The recipe names a picture that is not there: {p}')
        return p


def _prepare(img, L):
    """Crop (parts of the picture: left, top, right, bottom) and mirror, as the layer asks."""
    if L.get('crop'):
        x0, y0, x1, y1 = L['crop']
        h, w = img.shape[:2]
        img = img[int(h * y0):int(h * y1), int(w * x0):int(w * x1)]
    if L.get('mirror'):
        img = cv2.flip(img, 1)
    return img


def _spot(F, at, size):
    return np.exp(-(((F.xx - F.W * at[0]) / (F.W * size[0])) ** 2 + ((F.yy - F.H * at[1]) / (F.H * size[1])) ** 2))


def backdrop(F, L):
    """The background. With "shapes" (the default) only the light-and-dark shapes of the picture are kept (smoke,
    clouds, a room far out of focus) in one deep colour: it gives depth and never competes. A flat colour behind a
    person looks like a green screen; shapes do not."""
    W, H = F.W, F.H
    tone = np.array((L.get('tone') or [0.58, 0.92, 0.60])[::-1], np.float32)
    level = L.get('level', 0.20)
    if not L.get('picture'):
        bg = np.ones((H, W, 3), np.float32) * tone * level
    else:
        src = _prepare(read(F.file(L['picture'])), L)
        bg = cv2.resize(src, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        if L.get('shapes', True):
            g = cv2.GaussianBlur(cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY), (0, 0), L.get('blur', 7))
            g = np.clip((g - cv2.GaussianBlur(g, (0, 0), 160)) * L.get('strength', 2.2) + level, 0.02, 1)
            bg = g[..., None] * tone
        else:
            if L.get('blur'):
                bg = cv2.GaussianBlur(bg, (0, 0), L['blur'])
            bg = bg * L.get('brightness', 1.0)
    sp = L.get('spot', {'at': [0.25, 0.34], 'size': [0.26, 0.50], 'floor': 0.38, 'gain': 0.80})
    if sp:      # a little light where the main face or thing is, dark at the edges
        bg *= (sp.get('floor', 0.38) + sp.get('gain', 0.80) * _spot(F, sp['at'], sp['size']))[..., None]
    F.pic = bg


def picture(F, L):
    """A real picture set into the frame: sized by "width" (or "height"), one point of it ("anchor", for example an
    eye) put at a place of the frame, its edges faded where it should melt into what is under it."""
    W, H = F.W, F.H
    mk = _prepare(read(F.file(L['picture'])), L)
    s = (W * L['width']) / mk.shape[1] if L.get('width') else (H * L.get('height', 1.0)) / mk.shape[0]
    interp = cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC
    mk = cv2.resize(mk, (int(mk.shape[1] * s), int(mk.shape[0] * s)), interpolation=interp).astype(np.float32) / 255
    mh, mw = mk.shape[:2]
    anchor = L.get('anchor', [0.5, 0.5])
    ax, ay = anchor[0] * mw, anchor[1] * mh
    at = L.get('at', [0.5, 0.5])
    align = L.get('align')
    x0 = W - mw if align == 'right' else 0 if align == 'left' else int(W * at[0] - ax)
    y0 = int(H * at[1] - ay)
    layer = np.zeros((H, W, 3), np.float32)
    la = np.zeros((H, W), np.float32)
    xs, xe, ys, ye = max(0, x0), min(W, x0 + mw), max(0, y0), min(H, y0 + mh)
    if xe <= xs or ye <= ys:
        raise SystemExit(f'The picture {L["picture"]} would sit outside the frame: check "at", "anchor" and "width".')
    layer[ys:ye, xs:xe] = mk[ys - y0:ye - y0, xs - x0:xe - x0]
    la[ys:ye, xs:xe] = 1
    xr, yr = np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)
    start = L.get('fade_start', 0.02)
    if L.get('fade_left'):
        la *= (np.clip((xr - (x0 + W * start)) / (W * L['fade_left']), 0, 1) ** 1.4)[None, :]
    if L.get('fade_right'):
        la *= (np.clip(((x0 + mw - W * start) - xr) / (W * L['fade_right']), 0, 1) ** 1.4)[None, :]
    if L.get('fade_top'):
        la *= (np.clip((yr - (y0 + H * start)) / (H * L['fade_top']), 0, 1) ** 1.4)[:, None]
    if L.get('fade_bottom'):
        la *= (np.clip(((y0 + mh - H * start) - yr) / (H * L['fade_bottom']), 0, 1) ** 1.4)[:, None]
    la = cv2.GaussianBlur(la, (0, 0), 6)
    if L.get('cutout'):              # a character cut out of its still (python run.py cut): only that shape is laid in
        cut = read(F.file(L['cutout']), cv2.IMREAD_UNCHANGED)
        if cut.ndim != 3 or cut.shape[2] != 4:
            raise SystemExit(f'{L["cutout"]} is not a cut-out (it has no see-through part). Make it with: python run.py cut')
        ca = cv2.resize(_prepare(cut, L)[..., 3], (mw, mh), interpolation=interp)
        ca = cv2.GaussianBlur(cv2.erode(ca, np.ones((5, 5), np.uint8)), (0, 0), 1.6).astype(np.float32) / 255
        shape = np.zeros((H, W), np.float32)
        shape[ys:ye, xs:xe] = ca[ys - y0:ye - y0, xs - x0:xe - x0]
        la *= shape
    layer = layer * L.get('brightness', 1.0)
    if L.get('saturation') is not None:
        g = cv2.cvtColor(np.clip(layer, 0, 1), cv2.COLOR_BGR2GRAY)[..., None]
        layer = g + (layer - g) * L['saturation']
    if L.get('toward_light'):        # the scene's colour laid over the picture's own, so two stills share one air
        g = cv2.cvtColor(np.clip(layer, 0, 1), cv2.COLOR_BGR2GRAY)[..., None]
        k = L['toward_light']
        layer = layer * (1 - k) + g * F.light * 1.15 * k
    layer = np.clip((layer - 0.5) * L.get('contrast', 1.0) + 0.5, 0, 1)
    F.pic = layer * la[..., None] + F.pic * (1 - la[..., None])
    px, py = x0 + ax, y0 + ay
    r = np.sqrt((F.xx - px) ** 2 + (F.yy - py) ** 2)
    for gl in L.get('glow') or []:       # light that comes out of the anchor point (a glowing eye, a lamp)
        F.pic = screen(F.pic, (np.exp(-(r / (W * gl['size'])) ** 2) * gl['strength'])[..., None] * F.light)
    F.facts.setdefault('anchors', []).append({'picture': L['picture'], 'at': [round(px), round(py)]})
    if L.get('has_face'):
        F.facts['faces'].append({'who': L.get('who', 'a face in ' + L['picture']), 'from': 'picture'})


def light(F, L):
    """A pool of light painted on the picture so far: "dodge" makes what is there brighter (a face that sits too
    dark), "lift" opens its shadows, "shade" makes a part darker, "screen" adds coloured light (the scene's colour on
    a cheek)."""
    sp = _spot(F, L['at'], L['size'])[..., None] * L.get('strength', 0.2)
    mode = L.get('mode', 'dodge')
    if mode == 'dodge':
        F.pic = np.clip(F.pic * (1 + sp), 0, 1)
    elif mode == 'lift':                 # opens the shadows more than the lights (both eyes of a half-lit face)
        F.pic = np.clip(F.pic, 0, 1) ** (1 - np.clip(sp, 0, 0.8))
    elif mode == 'shade':                # makes a part darker (a room that competes with the face)
        F.pic = F.pic * (1 - np.clip(sp, 0, 1))
    else:
        col = np.array(L['colour'][::-1], np.float32) / 255 if L.get('colour') else F.light
        F.pic = screen(F.pic, np.clip(sp, 0, 1) * col)


def person(F, L):
    """The owner (or anyone photographed apart): the photo and its cut-out, made to belong in the scene.
    The order is the craft handbook's: brightness first, then colour, then the light of the scene (the far side of
    the face a little darker, the scene's colour on the near side and on the edge that faces the light), the
    background's colour wrapped around the edges, a soft shadow behind. Never a hard outline all around: that is
    what makes a cut-out look pasted."""
    W, H, xx, yy, LIGHT = F.W, F.H, F.xx, F.yy, F.light
    him = read(F.file(L['picture']))
    cut = read(F.file(L['cutout']), cv2.IMREAD_UNCHANGED)
    if cut.ndim != 3 or cut.shape[2] != 4:
        raise SystemExit(f'{L["cutout"]} is not a cut-out (it has no see-through part). Make it with: python run.py cut')
    pts = faces(him)
    if not pts:
        raise SystemExit(f'I could not find a face in {L["picture"]}.')
    pts = pts[0]['points']
    eye_d = np.linalg.norm(pts[1] - pts[0])
    c = (pts[0] + pts[1]) / 2 * 0.45 + (pts[3] + pts[4]) / 2 * 0.55
    k = (W * L.get('eye_distance', 0.100)) / eye_d         # the face's size: the distance between the eyes
    cx, cy = W * L['at'][0], H * L['at'][1]
    d = -1.0 if L.get('light_from', 'right') == 'left' else 1.0
    A = np.array([[k, 0, cx - c[0] * k], [0, k, cy - c[1] * k]], np.float32)
    interp = cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC
    h_rgb = cv2.warpAffine(him, A, (W, H), flags=interp, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
    h_al = cv2.warpAffine(cut[..., 3], A, (W, H), flags=interp, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
    h_al = cv2.GaussianBlur(cv2.erode(h_al, np.ones((5, 5), np.uint8)), (0, 0), 1.6)     # the edge pulled in a little and softened; the body runs on to the frame's edge
    ed = eye_d * k
    mouth = (pts[3] + pts[4]) / 2 * k + A[:, 2]
    # the cloth's own colour, from the chest just above where the hands begin (so a painted-over part is not a black block)
    band = (h_al > 0.9) & (yy > mouth[1] + ed * 1.40) & (yy < mouth[1] + ed * 1.65) & (np.abs(xx - mouth[0]) < ed * 1.2)
    tone = np.median(h_rgb[band], axis=0) if band.sum() > 50 and not L.get('cloth') else np.array(L.get('cloth', [0.035, 0.035, 0.04]), np.float32)
    cloth = np.zeros_like(h_rgb) + tone.astype(np.float32)
    if L.get('hide_mic'):            # a clip-on mic on the collar: painted over with the shirt's dark cloth
        mic = np.zeros((H, W), np.float32)
        cv2.ellipse(mic, (int(mouth[0] + ed * 0.05), int(mouth[1] + ed * 1.55)), (int(ed * 0.36), int(ed * 0.42)), 0, 0, 360, 1, -1)
        mic = cv2.GaussianBlur(mic, (0, 0), ed * 0.05)[..., None]
        h_rgb = h_rgb * (1 - mic) + cloth * mic
    if L.get('hide_hands'):          # hands low in the frame, cut by its edge: the same cloth over them
        hands = ((yy > mouth[1] + ed * 1.82) & (np.abs(xx - mouth[0]) < ed * 2.7)).astype(np.float32)
        hands = cv2.GaussianBlur(hands, (0, 0), ed * 0.10)[..., None]
        h_rgb = h_rgb * (1 - hands) + cloth * hands
    # skin a little smoother before anything sharpens it (pores and video noise turn to speckles otherwise)
    sm8 = cv2.bilateralFilter((h_rgb * 255).astype(np.uint8), 0, 26, ed * 0.035).astype(np.float32) / 255
    fz = np.exp(-(((xx - cx) / (ed * 1.45)) ** 2 + ((yy - cy) / (ed * 1.8)) ** 2))[..., None]
    calm = np.maximum(0.6 * fz, 0.75 * np.clip((yy - (mouth[1] + ed * 0.9)) / (ed * 0.5), 0, 1)[..., None])    # the face a little, the clothes more (video noise)
    h_rgb = h_rgb * (1 - calm) + sm8 * calm
    # brightness and contrast for the scene
    b, ct = L.get('brightness', 1.04), L.get('contrast', 1.14)
    h_rgb = np.clip((h_rgb * b - 0.45) * ct + 0.45, 0, 1)
    g = cv2.cvtColor(h_rgb, cv2.COLOR_BGR2GRAY)[..., None]
    h_rgb = g + (h_rgb - g) * L.get('saturation', 1.02)
    # the face is what people look at: a little brighter, warmer and crisper than the rest (dodge, not smoothing)
    fc = np.exp(-(((xx - cx) / (ed * 1.25)) ** 2 + ((yy - cy) / (ed * 1.55)) ** 2))[..., None]
    loc = cv2.GaussianBlur(h_rgb, (0, 0), ed * 0.10)
    h_rgb = np.clip(h_rgb + fc * L.get('face_crisp', 0.18) * (h_rgb - loc), 0, 1)
    h_rgb = np.clip(h_rgb * (1 + L.get('face_lift', 0.16) * fc) * (1 + fc * np.array([-0.03, 0.0, 0.05], np.float32)), 0, 1)
    g2 = cv2.cvtColor(h_rgb, cv2.COLOR_BGR2GRAY)[..., None]
    h_rgb = np.clip(g2 + (h_rgb - g2) * (1 + 0.14 * fc), 0, 1)
    # the scene's light comes from one side: the far side of the face falls into shadow, its colour touches the near
    side = np.tanh((xx - cx) * d / (ed * 1.15))
    sh = L.get('side_shade', 0.24)
    h_rgb *= (1 - sh + sh * side)[..., None]
    h_rgb = screen(h_rgb, (np.clip(side, 0, 1) * L.get('side_light', 0.20))[..., None] * LIGHT * g * 1.6)
    # an edge light only on the edges that face the light, soft and wide
    soft = cv2.GaussianBlur(h_al, (0, 0), 5)
    rim = h_al * np.clip(soft - np.roll(soft, int(-16 * d), axis=1), 0, 1) * 1.6
    rim = cv2.GaussianBlur(rim, (0, 0), 7)
    rim *= np.clip((H * 0.80 - yy) / (H * 0.15), 0, 1)              # none low on the body
    h_rgb = screen(h_rgb, (rim * L.get('edge_light', 0.16))[..., None] * LIGHT)
    bloom = cv2.GaussianBlur(rim, (0, 0), 22)
    # the background's colour wraps a little around the edges
    wrap = cv2.GaussianBlur(F.pic, (0, 0), 14)
    inner = np.clip(cv2.GaussianBlur(1 - h_al, (0, 0), 7) * 2.0, 0, 1) * h_al
    h_rgb = screen(h_rgb, wrap * inner[..., None] * L.get('wrap', 0.30))
    # a soft dark shape behind, so the person stands off what is behind
    shadow = cv2.GaussianBlur(np.roll(h_al, int(40 * d), axis=1), (0, 0), 60)[..., None]
    pic = F.pic * (1 - L.get('shadow', 0.55) * shadow)       # in a bright scene (a sky) set it low: there it is a dirty cloud
    pic = h_rgb * h_al[..., None] + pic * (1 - h_al[..., None])
    F.pic = screen(pic, (bloom * L.get('edge_glow', 0.03))[..., None] * LIGHT)
    F.facts['faces'].append({'who': L.get('who', 'the owner'), 'from': 'person', 'centre': [round(cx), round(cy)],
                             'eye_distance': round(ed), 'height': round(ed * 2.9)})


def finish(F, f):
    """Once over everything, so all the pieces share one look: clarity, the light's colour in the shadows, contrast,
    dark corners, a little grain (it hides the joins)."""
    W, H, pic = F.W, F.H, F.pic
    wide = cv2.GaussianBlur(pic, (0, 0), W * 0.012)
    pic = np.clip(pic + f.get('clarity', 0.22) * (pic - wide), 0, 1)
    fine = cv2.GaussianBlur(pic, (0, 0), 1.6)
    pic = np.clip(pic + f.get('sharpness', 0.22) * (pic - fine), 0, 1)
    lum = cv2.cvtColor(pic, cv2.COLOR_BGR2GRAY)[..., None]
    pic = pic + (1 - lum) ** 2 * F.light * 0.028 * f.get('shadow_colour', 1.0)      # the light's colour in the shadows
    pic = np.clip((pic - 0.5) * f.get('contrast', 1.06) + 0.5, 0, 1)
    dd = np.sqrt(((F.xx - W * 0.5) / (W * 0.66)) ** 2 + ((F.yy - H * 0.45) / (H * 0.74)) ** 2)
    pic *= (1 - f.get('dark_corners', 0.55) * np.clip(dd - 0.70, 0, 1) ** 1.4)[..., None]
    grain = f.get('grain', 0.012)
    if grain:
        pic = np.clip(pic + np.random.default_rng(7).normal(0, grain, (H, W)).astype(np.float32)[..., None], 0, 1)
    F.pic = pic


def printed(F, L):
    """Letters and lines printed on a blank paper, sign or board that is in the picture already (the picture model cannot write). They
    lie in the thing's own four corners, and only make it darker: its folds, shade and grain stay on top of the ink. `bend`: a bent paper,
    the middle of every line lies lower than its ends by this part of the sheet's height (below 0: higher). `fingers`: a thumb on the
    paper stays in front of the letters."""
    if len(L.get('corners') or []) != 4:
        raise SystemExit('A "print" layer needs the four "corners" of the paper: top left, top right, bottom right, bottom left (0 to 1).')
    to = np.array([[x * F.W, y * F.H] for x, y in L['corners']], np.float32)
    w = int(max(np.linalg.norm(to[1] - to[0]), np.linalg.norm(to[2] - to[3])))
    h = int(max(np.linalg.norm(to[3] - to[0]), np.linalg.norm(to[2] - to[1])))
    ink = sheet((max(w, 8), max(h, 8)), L.get('lines') or [], L.get('font'))
    if L.get('bend'):
        yy, xx = np.mgrid[0:ink.shape[0], 0:ink.shape[1]].astype(np.float32)
        down = L['bend'] * ink.shape[0] * (1 - (2 * xx / ink.shape[1] - 1) ** 2)
        ink = cv2.remap(ink, xx, yy - down, cv2.INTER_LINEAR, borderValue=(255, 255, 255))
    M = cv2.getPerspectiveTransform(np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32), to)
    ink = cv2.warpPerspective(ink, M, (F.W, F.H), flags=cv2.INTER_AREA, borderValue=(255, 255, 255)).astype(np.float32) / 255
    ink = cv2.GaussianBlur(ink, (0, 0), L.get('soft', 0.8))
    if L.get('fingers'):
        sheet = cv2.fillConvexPoly(np.zeros((F.H, F.W), np.uint8), to.round().astype(np.int32), 1) > 0
        little = float(np.median(F.pic[sheet])) * 0.04                      # skin is much redder than the paper under the same light
        r = cv2.GaussianBlur(((F.pic[..., 2] + little) / (F.pic[..., 0] + little)).astype(np.float32), (0, 0), 1.5)
        skin = ((r > np.median(r[sheet]) * 1.35) & sheet).astype(np.uint8)
        k = np.ones((max(3, F.W // 500 | 1),) * 2, np.uint8)
        skin = cv2.morphologyEx(cv2.morphologyEx(skin, cv2.MORPH_OPEN, k), cv2.MORPH_CLOSE, k)
        ink = 1 - (1 - ink) * (1 - cv2.GaussianBlur(cv2.dilate(skin, k).astype(np.float32), (0, 0), 1.0))[..., None]
    F.pic = F.pic * (1 - (1 - ink) * L.get('strength', 0.92))
    F.facts.setdefault('printed', []).append([str(k.get('text', '')) for k in L.get('lines') or []])


KINDS = {'backdrop': backdrop, 'picture': picture, 'person': person, 'light': light, 'print': printed}


def build(recipe, folder, with_words=True):
    """Returns the finished picture (a PIL image) and the facts measured while building."""
    if isinstance(recipe, (str, Path)):
        folder = folder or Path(recipe).parent
        recipe = json.loads(Path(recipe).read_text(encoding='utf-8'))
    F = Frame(recipe, folder)
    for n, L in enumerate(recipe.get('layers') or [], 1):
        if L.get('kind') not in KINDS:
            raise SystemExit(f'Layer {n} has the kind "{L.get("kind")}". The kinds are: {", ".join(KINDS)}.')
        KINDS[L['kind']](F, L)
    finish(F, recipe.get('finish') or {})
    img = Image.fromarray(cv2.cvtColor((np.clip(F.pic, 0, 1) * 255).astype(np.uint8), cv2.COLOR_BGR2RGB))
    if with_words and recipe.get('words'):
        F.facts['words'] = put_all(img, recipe['words'], recipe.get('tilt', 3), recipe.get('font'))
    return img, F.facts
