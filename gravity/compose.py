"""The picture builder: a thumbnail from a recipe (thumbnail.json), layer by layer, the way a designer works:
the background first, then the pictures, then the person made to belong (brightness, colour, the scene's light, the
background's colour on the edges), then ONE finish over everything, and the words last.

Every picture in a recipe is a real picture (a film's official still, the owner's own photo). Nothing here draws.

A recipe:
{
  "size": [2560, 1440],             or "shape": "vertical" for a cover (9:16, 2160 x 3840)
  "light": [77, 255, 107],          the colour of the scene's light (red, green, blue)
  "layers": [ {"kind": "backdrop" | "picture" | "person" | "light" | "print", ...}, ... ],   bottom first
  "finish": {...},                  optional: the numbers of the last grade
  "words": [ {"text": "...", "style": "yellow-bar", "size": 0.165, "at": [0.035, 0.64]}, ... ],
  "tilt": 3,
  "one_picture": true               one light, one grain, one black for all layers (one.py); without it the picture is as before
}
Places and sizes are parts of the frame (0 to 1), so a recipe works at any size. docs/recipes.md explains each key.
"""
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from . import air, config, glow as glow_mod, one, shape as shape_mod, shelf as shelf_mod, words as words_mod
from .pictures import faces, read, screen


class Stopped(Exception):
    """A build nobody waits for any more (the page: he changed something else meanwhile)."""


class Frame:
    """What the layers share: the size, the light's colour, the picture so far and what was measured on the way."""

    def __init__(self, recipe, folder, wide=None, shelf=None):
        """`wide`: build it this many dots wide instead of its real size (the page to finish by hand): every brush gets smaller with it."""
        self.folder, self.shelf = Path(folder), shelf
        self.W, self.H = shape_mod.size(recipe, config.settings()['size'])
        self.part, full = (wide / self.W if wide else 1), (self.W, self.H)                        # how large it is built, 1 = its real size
        if wide:
            self.W, self.H = wide, max(1, round(self.H * self.part))
        self.wide, self.dot = shape_mod.unit(self.W, self.H), shape_mod.dots(*full) * self.part   # a thumbnail: its width, and 1
        r, g, b = recipe.get('light') or [77, 255, 107]
        self.light = np.array([b, g, r], np.float32) / max(r, g, b, 1)
        self.yy, self.xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        self.pic = np.zeros((self.H, self.W, 3), np.float32)
        self.facts = {'size': [self.W, self.H], 'faces': [], 'words': []}
        self.shapes = []            # for the guards: what each layer covers (small), and where its picture ends
        self.behind = None         # a real picture as the backdrop: the faces in it
        self.meets = []             # photos that fade into another photo
        self.ground = None          # the colour of a graphic cover's ground
        self.guard, self.quick, self.still = False, False, None
        self.one, self.laid = one.parts(recipe), []         # what makes it one picture, and for it: what each layer covers, full size

    def file(self, name):
        p = Path(name)
        p = p if p.is_absolute() else self.folder / p
        if not p.exists():
            raise SystemExit(f'The recipe names a picture that is not there: {p}')
        return p

    def go_on_or_stop(self):
        if self.still is not None and not self.still():
            raise Stopped()

    def keep(self, key, make):
        """Made now, or taken from the shelf (shelf.py) when there is one."""
        return self.shelf.keep(key, make) if self.shelf is not None else make()

    def read(self, name, flags=cv2.IMREAD_COLOR):
        p = self.file(name)
        return self.keep(('read', shelf_mod.stamp(p), flags) if self.shelf is not None else None, lambda: read(p, flags))

    def photo(self, L, crop=True):
        """A layer's photo, cropped and mirrored as it asks, without colour speckles."""
        how = {'crop': L.get('crop') if crop else None, 'mirror': L.get('mirror')}
        make = lambda: _calm(self, _prepare(self.read(L['picture']), how))
        if self.shelf is None:
            return _told(self, *make())
        return _told(self, *self.keep(('photo', shelf_mod.stamp(self.file(L['picture'])), str(how), bool(self.one.get('speckles'))), make))

    def seen_in(self, L, img):
        """The faces in a layer's photo."""
        key = ('inside', shelf_mod.stamp(self.file(L['picture'])), str(L.get('crop')), bool(L.get('mirror'))) if self.shelf is not None else None
        return self.keep(key, lambda: faces(img, least=0.6))

    def state(self):
        """Everything the layers so far have left, to go on from here another time."""
        import copy
        return {'pic': self.pic, 'facts': copy.deepcopy(self.facts), 'shapes': list(self.shapes), 'behind': self.behind, 'meets': list(self.meets),
                'laid': [dict(L) for L in self.laid], 'ground': self.ground}

    def go_on(self, s):
        import copy
        self.pic, self.facts, self.shapes, self.behind = s['pic'], copy.deepcopy(s['facts']), list(s['shapes']), s['behind']
        self.meets, self.laid, self.ground = list(s['meets']), [dict(L) for L in s['laid']], s['ground']


def _k(F, n):
    """A brush of n dots, as wide on a cover as on a thumbnail (always an odd number)."""
    return np.ones((int(round((n - 1) * F.dot / 2)) * 2 + 1,) * 2, np.uint8)


def _fill(src, W, H, at=None):
    """A picture behind a cover fills it: made as large as it has to be and cut at the sides, never squeezed. `at`: which part stays."""
    h, w = src.shape[:2]
    k = max(W / w, H / h)
    cw, ch, (ax, ay) = W / k, H / k, at or (0.5, 0.5)
    x, y = min(max(0.0, ax * w - cw / 2), w - cw), min(max(0.0, ay * h - ch / 2), h - ch)
    x0, y0 = int(round(x)), int(round(y))
    return cv2.resize(src[y0:y0 + max(1, int(round(ch))), x0:x0 + max(1, int(round(cw)))], (W, H), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)


def _prepare(img, L):
    """Crop (parts of the picture: left, top, right, bottom) and mirror, as the layer asks."""
    if L.get('crop'):
        x0, y0, x1, y1 = L['crop']
        h, w = img.shape[:2]
        img = img[int(h * y0):int(h * y1), int(w * x0):int(w * x1)]
    if L.get('mirror'):
        img = cv2.flip(img, 1)
    return img


def _calm(F, img):
    """The colour speckles of a dark still, out before it is laid in (one.py). Returns (the picture, how strong they were)."""
    return one.calm_colour(img) if F.one.get('speckles') else (img, 0)


def _told(F, img, much):
    if much >= one.SPECKLED:
        F.facts['speckles'] = max(F.facts.get('speckles', 0), round(much * 255, 2))
    return img


def _lay(F, L, shape, photo=True):
    """Keeps what a layer covers for the one finish at the end."""
    if F.one.get('finish'):
        F.laid.append({'kind': L['kind'], 'who': L.get('who') or ('the owner' if L['kind'] == 'person' else L.get('picture') or 'the background'), 'al': shape, 'photo': photo})


def _covers(F, L, shape, edges, **more):
    """Keeps what a layer covers, half as large as the guards look, and the frame's coordinates of its picture's edges."""
    small = cv2.resize(shape, (640, max(1, round(640 * F.H / F.W))), interpolation=cv2.INTER_AREA)
    F.shapes.append({'layer': L, 'shape': small, 'edges': [float(v) for v in edges], **more})


def _meets(F, L, layer, la):
    """Two photos that fade into each other are kept for the guards' question: how much there is to see in each, where they meet."""
    sides = [s for s in ('top', 'bottom', 'left', 'right') if L.get('fade_' + s) and not (s == 'bottom' and L.get('ground'))]
    if not F.guard or not sides or L.get('cutout'):
        return
    a, both = air.small(la, F.W, F.H), []
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]] / np.array(a.shape, np.float32)[:, None, None]
    c = np.array([(yy * a).sum(), (xx * a).sum()]) / max(a.sum(), 1e-6)
    for i in (layer, F.pic):
        g = cv2.cvtColor(np.clip(air.small(i, F.W, F.H), 0, 1).astype(np.float32), cv2.COLOR_BGR2GRAY)
        both.append(np.abs(cv2.GaussianBlur(g, (0, 0), 2) - cv2.GaussianBlur(g, (0, 0), 14)))
    for s in sides:
        m = (a > 0.1) & (a < 0.9) & {'top': yy < c[0], 'bottom': yy > c[0], 'left': xx < c[1], 'right': xx > c[1]}[s]
        if m.sum() > 200:
            F.meets.append({'who': L.get('who') or L['picture'], 'side': s, 'own': round(float(both[0][m].mean()), 4), 'under': round(float(both[1][m].mean()), 4)})


def person_place(pts, L, W, H):
    """Where a person layer puts its photo: (the map photo -> frame, the scale, the eyes' distance in the photo)."""
    eye_d = np.linalg.norm(pts[1] - pts[0])
    c = (pts[0] + pts[1]) / 2 * 0.45 + (pts[3] + pts[4]) / 2 * 0.55
    k = (W * L.get('eye_distance', 0.100)) / eye_d         # the face's size: the distance between the eyes
    cx, cy = W * L['at'][0], H * L['at'][1]
    return np.array([[k, 0, cx - c[0] * k], [0, k, cy - c[1] * k]], np.float32), k, eye_d


def _around(F, L, al, hold=None):
    """The light around a figure of a graphic cover, on what lies under it (glow.py). Only when the layer asks for it."""
    g = glow_mod.wanted(L)
    if g:
        F.pic, colour = glow_mod.around(F.pic, al, g, min(F.W, F.H), F.light, hold)
        F.facts.setdefault('glow', []).append({'who': L.get('who') or ('the owner' if L['kind'] == 'person' else L['picture']), 'colour': colour,
                                               'strength': round(g['strength'], 2), 'width': round(g['width'], 2)})


def _spot(F, at, size):
    return np.exp(-(((F.xx - F.W * at[0]) / (F.W * size[0])) ** 2 + ((F.yy - F.H * at[1]) / (F.H * size[1])) ** 2))


def backdrop(F, L):
    """The background. With "shapes" (the default) only the light-and-dark shapes of the picture are kept (smoke,
    clouds, a room far out of focus) in one deep colour: it gives depth and never competes. A flat colour behind a
    person looks like a green screen; shapes do not."""
    W, H = F.W, F.H
    if L.get('colour'):              # a graphic cover's ground: one colour with depth (glow.py)
        F.pic, F.ground = glow_mod.ground(W, H, F.xx, F.yy, L), np.array(L['colour'][::-1], np.float32) / 255
        return _lay(F, L, np.ones((H, W), np.float32), False)
    tone = np.array((L.get('tone') or [0.58, 0.92, 0.60])[::-1], np.float32)
    level = L.get('level', 0.20)
    if not L.get('picture'):
        bg = np.ones((H, W, 3), np.float32) * tone * level
    else:
        src = F.photo(L)
        tall = shape_mod.tall(W, H)
        bg = (_fill(src, W, H, L.get('anchor')) if tall else cv2.resize(src, (W, H), interpolation=cv2.INTER_CUBIC)).astype(np.float32) / 255
        if L.get('shapes', True):
            g = cv2.GaussianBlur(cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY), (0, 0), L.get('blur', 7) * F.dot)
            g = np.clip((g - cv2.GaussianBlur(g, (0, 0), 160 * F.dot)) * L.get('strength', 2.2) + level, 0.02, 1)
            bg = g[..., None] * tone
        else:
            if L.get('blur'):
                bg = cv2.GaussianBlur(bg, (0, 0), L['blur'] * F.dot)
            bg = bg * L.get('brightness', 1.0)
    sp = L.get('spot', {'at': [0.25, 0.34], 'size': [0.26, 0.50], 'floor': 0.38, 'gain': 0.80})
    if sp:      # a little light where the main face or thing is, dark at the edges
        bg *= (sp.get('floor', 0.38) + sp.get('gain', 0.80) * _spot(F, sp['at'], sp['size']))[..., None]
    F.pic = bg
    if F.guard and L.get('picture') and not L.get('shapes', True):
        F.behind = {'layer': L, 'shape': np.ones(air.small(bg, W, H).shape[:2], np.float32), 'faces': air.inside((np.clip(bg, 0, 1) * 255).astype(np.uint8), (0, 0, W, H), W, H)}
    _lay(F, L, np.ones((H, W), np.float32), bool(L.get('picture')) and not L.get('shapes', True))


def _downwards(F, L, mk, high, y0):
    """The picture keeps its own ground: under its last row it goes on, down to the frame's edge, as a wet street shows what stands above it: its
    own light and colours, softer and darker the further down. So nothing has to fade into another photo. "ground": true, or {"soft": how soft
    the lowest part is, "dark": how much light is left there, "from": where in the frame it begins to get softer}."""
    g = L['ground'] if isinstance(L['ground'], dict) else {}
    need = F.H - (y0 + mk.shape[0])
    if need > 0:
        mk = cv2.copyMakeBorder(mk, 0, need, 0, 0, cv2.BORDER_REFLECT)
    n = mk.shape[0]
    start = g['from'] * F.H - y0 if g.get('from') is not None else high - 0.02 * F.H
    end = max(start + 1, F.H - y0)
    deep = np.clip((np.arange(n, dtype=np.float32) - start) / (end - start), 0, 1)
    out, most, last = mk, g.get('soft', 0.030) * F.wide, 0.0
    for k, at in enumerate((0.05, 0.16, 0.36, 0.70)):        # four softer and softer copies, one melting into the next
        sigma = most * (0.12, 0.30, 0.60, 1.0)[k]
        soft = cv2.GaussianBlur(mk[max(0, int(start) - int(3 * sigma)):], (0, 0), sigma)
        w = np.clip((deep - last) / (at - last), 0, 1)[:, None, None]
        w = w * w * (3 - 2 * w)
        full = np.concatenate([mk[:n - soft.shape[0]], soft])
        out, last = out * (1 - w) + full * w, at
    dark = g.get('dark', 0.55)
    return out * (1 - (1 - dark) * np.clip(deep * 2.2, 0, 1) ** 0.8)[:, None, None].astype(np.float32)


def _toned(F, L, layer):
    """A still's own numbers: brightness, saturation, the scene's colour over it, contrast."""
    layer = layer * L.get('brightness', 1.0)
    if L.get('saturation') is not None:
        g = cv2.cvtColor(np.clip(layer, 0, 1), cv2.COLOR_BGR2GRAY)[..., None]
        layer = g + (layer - g) * L['saturation']
    if L.get('toward_light'):        # the scene's colour laid over the picture's own, so two stills share one air
        g = cv2.cvtColor(np.clip(layer, 0, 1), cv2.COLOR_BGR2GRAY)[..., None]
        k = L['toward_light']
        layer = layer * (1 - k) + g * F.light * 1.15 * k
    return np.clip((layer - 0.5) * L.get('contrast', 1.0) + 0.5, 0, 1)


def picture(F, L):
    """A real picture set into the frame: sized by "width" (or "height"), one point of it ("anchor", for example an
    eye) put at a place of the frame, its edges faded where it should melt into what is under it, or going on downwards on its own "ground"."""
    W, H = F.W, F.H
    src = F.read(L['picture'])
    mk = _prepare(src, L)
    ground = bool(L.get('ground')) and not L.get('cutout')
    high = mk.shape[0]
    mk = F.photo({**L, 'crop': [*L['crop'][:3], 1.0]} if ground and L.get('crop') else L)        # what the crop left away under it is the best ground there is
    s = (W * L['width']) / mk.shape[1] if L.get('width') else (H * L.get('height', 1.0)) / high
    interp = cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC
    whole = (lambda v: int(np.ceil(v - 1e-6))) if ground else int       # a ground reaches the frame's edge to the last dot
    mk = cv2.resize(mk, (whole(mk.shape[1] * s), whole(mk.shape[0] * s)), interpolation=interp).astype(np.float32) / 255
    mh, mw = mk.shape[:2]
    high = int(high * s)
    anchor = L.get('anchor', [0.5, 0.5])
    ax, ay = anchor[0] * mw, anchor[1] * high
    at = L.get('at', [0.5, 0.5])
    align = L.get('align')
    x0 = W - mw if align == 'right' else 0 if align == 'left' else int(W * at[0] - ax)
    y0 = int(H * at[1] - ay)
    if ground:
        if y0 > 0 and not L.get('fade_top'):          # and a little more sky over it: its top part made longer, up to the frame's edge
            t = min(high // 2, 2 * y0)
            mk = np.concatenate([cv2.resize(mk[:t], (mw, t + y0), interpolation=cv2.INTER_CUBIC), mk[t:]])
            ay, high, y0 = ay + y0, high + y0, 0
        mk = _downwards(F, L, mk, high, y0)
        mh = mk.shape[0]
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
    sinks = None
    if L.get('fade_bottom') and not ground:
        sinks = (np.clip(((y0 + mh - H * start) - yr) / (H * L['fade_bottom']), 0, 1) ** 1.4)[:, None]
        la *= sinks
    la = cv2.GaussianBlur(la, (0, 0), 6 * F.dot)
    if L.get('cutout'):              # a character cut out of its still (python run.py cut): only that shape is laid in
        cut = F.read(L['cutout'], cv2.IMREAD_UNCHANGED)
        if cut.ndim != 3 or cut.shape[2] != 4:
            raise SystemExit(f'{L["cutout"]} is not a cut-out (it has no see-through part). Make it with: python run.py cut')
        ca = cv2.resize(_prepare(cut, L)[..., 3], (mw, mh), interpolation=interp)
        ca = cv2.GaussianBlur(cv2.erode(ca, _k(F, 5)), (0, 0), 1.6 * F.dot).astype(np.float32) / 255
        if F.one.get('edge'):
            layer[ys:ye, xs:xe] = one.own_edge(mk, ca, F.wide * 0.004)[ys - y0:ye - y0, xs - x0:xe - x0]
        shape = np.zeros((H, W), np.float32)
        shape[ys:ye, xs:xe] = ca[ys - y0:ye - y0, xs - x0:xe - x0]
        la *= shape
    end = y0 + (high if ground else mh)
    _covers(F, L, la, (x0, y0, x0 + mw, y0 + mh), faces=air.inside(_prepare(src, L), (x0, y0, x0 + mw, end), W, H, F.seen_in(L, _prepare(src, L)))[:1 if L.get('cutout') else 4] if F.guard else [])
    layer = _toned(F, L, layer)
    if L.get('cutout') and F.one.get('light'):
        found = faces((layer * 255).astype(np.uint8), side=1280)
        if found:
            pts = found[0]['points']
            layer, done = one.light_person(layer, la, pts, one.place_light(F.pic, pts.mean(0), max(W, H) * 0.5), F.dot, L.get('place_light', 1.0),
                                           one.gentle(F.file(L['picture']), False))
            F.facts.setdefault('light', []).append({'who': L.get('who', L['picture']), **done})
    _lay(F, L, la)
    _meets(F, L, layer, la)
    _around(F, L, la, sinks)
    F.pic = layer * la[..., None] + F.pic * (1 - la[..., None])
    px, py = x0 + ax, y0 + ay
    r = np.sqrt((F.xx - px) ** 2 + (F.yy - py) ** 2)
    for gl in L['glow'] if isinstance(L.get('glow'), list) else []:       # light that comes out of the anchor point (a glowing eye, a lamp)
        F.pic = screen(F.pic, (np.exp(-(r / (W * gl['size'])) ** 2) * gl['strength'])[..., None] * F.light)
    F.facts.setdefault('anchors', []).append({'picture': L['picture'], 'at': [round(px), round(py)]})
    if L.get('has_face'):
        F.facts['faces'].append({'who': L.get('who', 'a face in ' + L['picture']), 'from': 'picture'})


def light(F, L):
    """A pool of light painted on the picture so far: "dodge" makes what is there brighter (a face that sits too
    dark), "lift" opens its shadows, "shade" makes a part darker, "screen" adds coloured light (the scene's colour on
    a cheek), "away" takes a small spot of light out (a lamp's mirror image in the camera, beside a face)."""
    sp = _spot(F, L['at'], L['size'])[..., None] * L.get('strength', 0.2)
    mode = L.get('mode', 'dodge')
    if mode == 'dodge':
        F.pic = np.clip(F.pic * (1 + sp), 0, 1)
    elif mode == 'lift':                 # opens the shadows more than the lights (both eyes of a half-lit face)
        F.pic = np.clip(F.pic, 0, 1) ** (1 - np.clip(sp, 0, 0.8))
    elif mode == 'shade':                # makes a part darker (a room that competes with the face)
        k = np.clip(sp, 0, 1)
        F.pic = F.pic * (1 - k) if F.ground is None else F.pic * (1 - k) + F.ground * glow_mod.DEEP * k         # on a coloured ground never to grey: into the ground
    elif mode == 'away':                 # the spot takes the brightness and colour of what lies around it; its own grain stays
        far = _spot(F, L['at'], [v * 1.6 for v in L['size']])[..., None]
        around, wide = np.clip((0.5 - far) * 4, 0, 1), max(F.W * L['size'][0], F.H * L['size'][1]) * 0.9
        fill = cv2.GaussianBlur(F.pic * around, (0, 0), wide) / np.maximum(cv2.GaussianBlur(around, (0, 0), wide), 1e-4)[..., None]
        grain = np.clip(F.pic - cv2.GaussianBlur(F.pic, (0, 0), 1.5 * F.dot), -0.03, 0.03)
        k = np.clip(_spot(F, L['at'], L['size'])[..., None] * 2.2, 0, 1) * min(L.get('strength', 1.0), 1.0)
        F.pic = np.clip(F.pic * (1 - k) + (fill + grain) * k, 0, 1)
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
    him = F.photo(L, crop=False)
    cut = F.read(L['cutout'], cv2.IMREAD_UNCHANGED)
    if cut.ndim != 3 or cut.shape[2] != 4:
        raise SystemExit(f'{L["cutout"]} is not a cut-out (it has no see-through part). Make it with: python run.py cut')
    if L.get('mirror'):
        cut = cv2.flip(cut, 1)
    pts = F.keep(('faces', shelf_mod.stamp(F.file(L['picture'])), bool(L.get('mirror'))) if F.shelf is not None else None, lambda: faces(him))
    if not pts:
        raise SystemExit(f'I could not find a face in {L["picture"]}.')
    pts = pts[0]['points']
    A, k, eye_d = person_place(pts, L, W, H)
    cx, cy = W * L['at'][0], H * L['at'][1]
    d = -1.0 if L.get('light_from', 'right') == 'left' else 1.0
    interp = cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC
    h_rgb = cv2.warpAffine(him, A, (W, H), flags=interp, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
    h_al = cv2.warpAffine(cut[..., 3], A, (W, H), flags=interp, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
    h_al = cv2.GaussianBlur(cv2.erode(h_al, _k(F, 5)), (0, 0), 1.6 * F.dot)     # the edge pulled in a little and softened; the body runs on to the frame's edge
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
    if config.settings().get('keep_hands', True) and not F.quick:        # never a hand (it turns to wax), and nothing at all in a photo that is soft already
        from . import guards
        calm = calm * guards.spare(h_rgb, h_al, pts @ A[:, :2].T + A[:, 2])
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
    if F.one.get('edge'):
        h_rgb = one.own_edge(h_rgb, h_al, F.wide * 0.004)
    own, place = {k: L.get(k, v) for k, v in (('side_shade', 0.24), ('side_light', 0.20), ('edge_light', 0.16), ('edge_glow', 0.03), ('wrap', 0.30))}, None
    if F.one.get('light'):           # the light is measured in the place he stands in; numbers of his own count only where the place has no clear side
        place = one.place_light(F.pic, (cx, cy), max(W, H) * 0.5)
        own = {k: L.get(k, 0) if place['strength'] <= 0 and k != 'wrap' else 0 for k in own}
    # the scene's light comes from one side: the far side of the face falls into shadow, its colour touches the near
    side = np.tanh((xx - cx) * d / (ed * 1.15))
    sh = own['side_shade']
    h_rgb *= (1 - sh + sh * side)[..., None]
    h_rgb = screen(h_rgb, (np.clip(side, 0, 1) * own['side_light'])[..., None] * LIGHT * g * 1.6)
    # an edge light only on the edges that face the light, soft and wide
    soft = cv2.GaussianBlur(h_al, (0, 0), 5 * F.dot)
    rim = h_al * np.clip(soft - np.roll(soft, int(-16 * F.dot * d), axis=1), 0, 1) * 1.6
    rim = cv2.GaussianBlur(rim, (0, 0), 7 * F.dot)
    low, melt = (cy + ed * 2.0, ed * 0.85) if shape_mod.tall(W, H) else (H * 0.80, H * 0.15)
    rim *= np.clip((low - yy) / melt, 0, 1)                         # none low on the body
    h_rgb = screen(h_rgb, (rim * own['edge_light'])[..., None] * LIGHT)
    bloom = cv2.GaussianBlur(rim, (0, 0), 22 * F.dot)
    # the background's colour wraps a little around the edges
    wrap = cv2.GaussianBlur(F.pic, (0, 0), 14 * F.dot)
    inner = np.clip(cv2.GaussianBlur(1 - h_al, (0, 0), 7 * F.dot) * 2.0, 0, 1) * h_al
    h_rgb = screen(h_rgb, wrap * inner[..., None] * own['wrap'])
    if place:
        h_rgb, done = one.light_person(h_rgb, h_al, pts @ A[:, :2].T + A[:, 2], place, F.dot, L.get('place_light', 1.0), one.gentle(F.file(L['picture']), True))
        F.facts.setdefault('light', []).append({'who': L.get('who', 'the owner'), **done})
    # a soft dark shape behind, so the person stands off what is behind
    shadow = cv2.GaussianBlur(np.roll(h_al, int(40 * F.dot * d), axis=1), (0, 0), 60 * F.dot)[..., None]
    pic = F.pic * (1 - L.get('shadow', 0 if glow_mod.wanted(L) else 0.55) * shadow)       # in a bright scene (a sky) set it low: there it is a dirty cloud
    if glow_mod.wanted(L):
        F.pic = pic
        _around(F, L, h_al)
        pic = F.pic
    pic = h_rgb * h_al[..., None] + pic * (1 - h_al[..., None])
    F.pic = screen(pic, (bloom * own['edge_glow'])[..., None] * LIGHT)
    _lay(F, L, h_al)
    painted = mouth[1] + ed * 1.82 if L.get('hide_hands') else H        # from here down the cloth lies over him
    _covers(F, L, h_al, (A[0, 2], A[1, 2], him.shape[1] * k + A[0, 2], him.shape[0] * k + A[1, 2]), painted=float(painted), map=A,
            faces=air.inside(him, (A[0, 2], A[1, 2], him.shape[1] * k + A[0, 2], him.shape[0] * k + A[1, 2]), W, H, F.seen_in({**L, 'crop': None}, him))[:1] if F.guard else [])
    F.facts['faces'].append({'who': L.get('who', 'the owner'), 'from': 'person', 'centre': [round(cx), round(cy)],
                             'eye_distance': round(ed), 'height': round(ed * 2.9)})


def finish(F, f):
    """Once over everything, so all the pieces share one look: clarity, the light's colour in the shadows, contrast,
    dark corners, a little grain (it hides the joins)."""
    W, H, pic = F.W, F.H, F.pic
    wide = cv2.GaussianBlur(pic, (0, 0), F.wide * 0.012)
    pic = np.clip(pic + f.get('clarity', 0.22) * (pic - wide), 0, 1)
    fine = cv2.GaussianBlur(pic, (0, 0), 1.6 * F.dot)
    pic = np.clip(pic + f.get('sharpness', 0.22) * (pic - fine), 0, 1)
    lum = cv2.cvtColor(pic, cv2.COLOR_BGR2GRAY)[..., None]
    pic = pic + (1 - lum) ** 2 * F.light * 0.028 * f.get('shadow_colour', 1.0)      # the light's colour in the shadows
    pic = np.clip((pic - 0.5) * f.get('contrast', 1.06) + 0.5, 0, 1)
    dd = np.sqrt(((F.xx - W * 0.5) / (W * 0.66)) ** 2 + ((F.yy - H * 0.45) / (H * 0.74)) ** 2)
    pic *= (1 - f.get('dark_corners', 0.55) * np.clip(dd - 0.70, 0, 1) ** 1.4)[..., None]
    grain = f.get('grain', 0.012)
    if F.laid:                       # the same black and the same grain in every layer, instead of one grain over all of them
        pic, F.facts['finish'] = one.same_finish(pic, F.laid, F.dot, grain, part=F.part)
    elif grain:
        pic = np.clip(pic + np.random.default_rng(7).normal(0, grain * F.part, (H, W)).astype(np.float32)[..., None], 0, 1)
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
    ink = words_mod.sheet((max(w, 8), max(h, 8)), L.get('lines') or [], L.get('font'))
    if L.get('bend'):
        yy, xx = np.mgrid[0:ink.shape[0], 0:ink.shape[1]].astype(np.float32)
        down = L['bend'] * ink.shape[0] * (1 - (2 * xx / ink.shape[1] - 1) ** 2)
        ink = cv2.remap(ink, xx, yy - down, cv2.INTER_LINEAR, borderValue=(255, 255, 255))
    M = cv2.getPerspectiveTransform(np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32), to)
    ink = cv2.warpPerspective(ink, M, (F.W, F.H), flags=cv2.INTER_AREA, borderValue=(255, 255, 255)).astype(np.float32) / 255
    ink = cv2.GaussianBlur(ink, (0, 0), L.get('soft', 0.8) * F.part)
    if L.get('fingers'):
        sheet = cv2.fillConvexPoly(np.zeros((F.H, F.W), np.uint8), to.round().astype(np.int32), 1) > 0
        little = float(np.median(F.pic[sheet])) * 0.04                      # skin is much redder than the paper under the same light
        r = cv2.GaussianBlur(((F.pic[..., 2] + little) / (F.pic[..., 0] + little)).astype(np.float32), (0, 0), 1.5 * F.part)
        skin = ((r > np.median(r[sheet]) * 1.35) & sheet).astype(np.uint8)
        k = np.ones((max(3, F.W // 500 | 1),) * 2, np.uint8)
        skin = cv2.morphologyEx(cv2.morphologyEx(skin, cv2.MORPH_OPEN, k), cv2.MORPH_CLOSE, k)
        ink = 1 - (1 - ink) * (1 - cv2.GaussianBlur(cv2.dilate(skin, k).astype(np.float32), (0, 0), 1.0))[..., None]
    F.pic = F.pic * (1 - (1 - ink) * L.get('strength', 0.92))
    F.facts.setdefault('printed', []).append([str(k.get('text', '')) for k in L.get('lines') or []])


def grey(F, L):
    """Takes the colour out of everything laid so far. What is laid after it keeps its own: the one thing in colour is all a viewer sees. For a thing
    inside a still: the still, then this, then the thing's cut-out once more at the same place."""
    k = L.get('strength', 1.0)
    g = cv2.cvtColor(np.clip(F.pic, 0, 1).astype(np.float32), cv2.COLOR_BGR2GRAY)[..., None]
    g = (g * L.get('brightness', 1.0) - 0.5) * L.get('contrast', 1.0) + 0.5
    F.pic = np.clip(F.pic * (1 - k) + g * np.array((L.get('tone') or [1, 1, 1])[::-1], np.float32) * k, 0, 1)


def strips_of(L):
    return [s for s in L.get('strips') or [] if not s.get('hide')]


def strip_cells(F, L):
    """The corners of every strip in dots, and the box around each: [(corners, (x0, y0, x1, y1))]. Side by side, or under each other ("rows")."""
    x0, y0, x1, y1 = L.get('box') or [0, 0, 1, 1]
    x0, y0, x1, y1 = x0 * F.W, y0 * F.H, x1 * F.W, y1 * F.H
    each, rows = strips_of(L), bool(L.get('rows'))
    if len(each) < 2:
        raise SystemExit('A "strips" layer needs two or more pictures in "strips".')
    parts = np.cumsum([0.0] + [float(s.get('wide', 1)) for s in each])
    parts /= parts[-1]
    half, lean, out = L.get('gap', 0.006) * F.wide / 2, L.get('lean', 0) * F.wide / 2, []
    (a, b), end = (y0, y1) if rows else (x0, x1), F.H if rows else F.W
    for n in range(len(each)):
        near, far = a + (b - a) * parts[n], a + (b - a) * parts[n + 1]
        n0, n1 = (near + half + lean, near + half - lean) if n or a > 1 else (near, near)          # an edge that is the frame's own stands straight
        f0, f1 = (far - half + lean, far - half - lean) if n < len(each) - 1 or b < end - 1 else (far, far)
        c = [(x0, n0), (x1, n1), (x1, f1), (x0, f0)] if rows else [(n0, y0), (f0, y0), (f1, y1), (n1, y1)]
        c = np.array(c, np.float32)
        out.append((c, (*c.min(0), *c.max(0))))
    return out


def strip_place(s, cell, w, h):
    """Where a strip's photo (w x h) lies: (scale, left, top). It always fills its strip: "size" 1 = just so, 1.4 = closer; its "anchor" goes to the
    place "at" of the strip as far as the photo reaches."""
    x0, y0, x1, y1 = cell
    k = max((x1 - x0) / w, (y1 - y0) / h) * max(1.0, float(s.get('size', 1)))
    (ax, ay), (px, py) = s.get('anchor') or (0.5, 0.4), s.get('at') or (0.5, 0.45)
    x, y = x0 + (x1 - x0) * px - ax * w * k, y0 + (y1 - y0) * py - ay * h * k
    return k, float(np.clip(x, x1 - w * k, x0)), float(np.clip(y, y1 - h * k, y0))


def _inside(F, corners):
    """A shape with straight edges, soft by one dot (0 to 1)."""
    m = np.zeros((F.H, F.W), np.uint8)
    cv2.fillConvexPoly(m, (corners * 16).round().astype(np.int32), 255, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255


def strips(F, L):
    """Pictures in strips side by side ("1 against N"): each photo fills its strip, a thin dark line between them, the lines leaning when asked."""
    cells = strip_cells(F, L)
    dark = np.array((L.get('line') or [10, 10, 12])[::-1], np.float32) / 255
    first, last, line = cells[0][0], cells[-1][0], L.get('gap', 0.006) * F.wide
    band = L.get('gap', 0.006) >= air.BAND
    out = np.array([first[0], first[1], last[2], last[3]] if L.get('rows') else [first[0], last[1], last[2], first[3]])      # all of them together, with a line around
    out += np.array([[0, -line], [0, -line], [0, line], [0, line]] if L.get('rows') else [[-line, 0], [line, 0], [line, 0], [-line, 0]], np.float32)
    under = _inside(F, out)
    F.pic = F.pic * (1 - under[..., None]) + dark * under[..., None]
    for n, (s, (corners, cell)) in enumerate(zip(strips_of(L), cells)):
        s = {**{k: L[k] for k in ('brightness', 'saturation', 'contrast', 'toward_light') if k in L}, **s, 'kind': 'picture'}
        img = F.photo(s)
        h, w = img.shape[:2]
        k, x, y = strip_place(s, cell, w, h)
        img = cv2.resize(img, (max(1, int(round(w * k))), max(1, int(round(h * k)))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        img = cv2.warpAffine(img, np.float32([[1, 0, x], [0, 1, y]]), (F.W, F.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        la = _inside(F, corners)
        _covers(F, s, la, (x, y, x + w * k, y + h * k), held=True, cell=cell, bands=(bool(L.get('rows')), n > 0, n < len(cells) - 1) if band else None,
                faces=air.inside(_prepare(F.read(s['picture']), s), (x, y, x + w * k, y + h * k), F.W, F.H, F.seen_in(s, _prepare(F.read(s['picture']), s)))[:4] if F.guard else [])
        layer = _toned(F, s, img.astype(np.float32) / 255)
        _lay(F, s, la)
        F.pic = layer * la[..., None] + F.pic * (1 - la[..., None])
        if s.get('has_face'):
            F.facts['faces'].append({'who': s.get('who', 'a face in ' + s['picture']), 'from': 'picture'})


KINDS = {'backdrop': backdrop, 'picture': picture, 'person': person, 'light': light, 'print': printed, 'grey': grey, 'strips': strips}


def _all(F, seen):
    """What every layer covers and how much of it is seen, a real picture at the very back included."""
    shapes = ([F.behind] if F.behind else []) + F.shapes
    return shapes, seen(shapes)


def _marks(F, recipe):
    """For the shelf: one mark for the picture up to each layer. Two builds with the same mark have the same picture there."""
    names = {str(L[k]) for L in recipe.get('layers') or [] for k in ('picture', 'cutout') if L.get(k)} | \
        {str(s[k]) for L in recipe.get('layers') or [] for s in L.get('strips') or [] for k in ('picture', 'cutout') if s.get(k)}
    files = {n: shelf_mod.stamp(F.file(n)) for n in names}
    mark, out = hashlib.sha1(json.dumps([F.W, F.H, F.part, F.quick, F.guard, recipe.get('light'), F.one], sort_keys=True).encode()), []
    for L in recipe.get('layers') or []:
        used = [files[str(q[k])] for q in (L, *(L.get('strips') or [])) for k in ('picture', 'cutout') if q.get(k)]
        mark.update(json.dumps([L, used], sort_keys=True).encode())
        out.append(('layer', mark.hexdigest()))
    return out


def _layers(F, recipe):
    """All layers, bottom first. With a shelf: only from the first one that changed since a build before."""
    layers = recipe.get('layers') or []
    marks, first = _marks(F, recipe) if F.shelf is not None else [], 0
    for n in range(len(marks), 0, -1):
        if (s := F.shelf.get(marks[n - 1])) is not None:
            F.go_on(s)
            first = n
            break
    for n, L in enumerate(layers[first:], first + 1):
        F.go_on_or_stop()
        if L.get('kind') not in KINDS:
            raise SystemExit(f'Layer {n} has the kind "{L.get("kind")}". The kinds are: {", ".join(KINDS)}.')
        if not L.get('hide'):
            KINDS[L['kind']](F, L)
        if marks:
            F.shelf.put(marks[n - 1], F.state(), F.pic.nbytes + (F.laid[-1]['al'].nbytes if F.laid else 0))
    return marks[-1:]


def _finished(F, recipe, mark):
    """The layers with their one finish as a picture; with a shelf only once for the same layers (a new word changes nothing under it)."""
    how = recipe.get('finish') or {}
    key = ('finished', mark[0], json.dumps(how, sort_keys=True)) if mark else None
    if key and (hit := F.shelf.get(key)) is not None:
        img, F.facts['finish'] = hit
        if F.facts['finish'] is None:
            del F.facts['finish']
        return Image.fromarray(img)
    F.go_on_or_stop()
    finish(F, how)
    img = cv2.cvtColor((np.clip(F.pic, 0, 1) * 255).astype(np.uint8), cv2.COLOR_BGR2RGB)
    if key:
        F.shelf.put(key, (img, F.facts.get('finish')))
    return Image.fromarray(img)


def build(recipe, folder, with_words=True, guard=False, wide=None, shelf=None, quick=False, still=None, shapes=None):
    """Returns the finished picture (a PIL image) and the facts measured while building. `guard`: the guards look at it too, before
    the words are on it (facts "guards"); they measure, the picture is the same. "air": only the air is measured.
    For the page to finish by hand: `wide` = built this many dots wide, the same steps with smaller brushes; `shelf` = what stays the same is taken from
    there; `quick` = a look while something is dragged: the hands are not searched for; `still` = asked between two steps, False stops it (Stopped); `shapes` = a list
    that gets what every layer covers."""
    if isinstance(recipe, (str, Path)):
        folder = folder or Path(recipe).parent
        recipe = json.loads(Path(recipe).read_text(encoding='utf-8'))
    F = Frame(recipe, folder, wide, shelf)
    F.guard, F.quick, F.still = bool(guard), quick, still
    glow_mod.refuse(recipe, F.one)
    img = _finished(F, recipe, _layers(F, recipe))
    if shapes is not None:
        shapes += F.shapes
    if guard:
        from . import guards
    if guard is True:
        bare = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)
        F.facts['guards'] = guards.look(F, bare)
    masks = []
    if with_words and recipe.get('words'):
        F.facts['words'] = words_mod.put_all(img, [w for w in recipe['words'] if not w.get('hide')], recipe.get('tilt', 0 if shape_mod.tall(F.W, F.H) else 3),
                                             recipe.get('font'), bool(F.one), masks, F.part)
    if guard:
        F.facts['air'] = air.measure(*_all(F, guards._seen), masks, F.W, F.H)
    return img, F.facts
