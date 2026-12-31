"""It must look like ONE picture (GR-002, phase 5a). What a critic saw in four finished pictures: every part was good, and still one could see that they came
from different cameras. A recipe with `"one_picture": true` gets, in this order:

  speckles  red, green and blue dots in the dark parts of a noisy still go, before it is laid in: only the colour, the brightness of every dot stays
  edge      the old room's colour at the soft edge of a cut-out (hair) becomes the hair's own
  light     a person gets the light of the place: the side away from it darker and a little cooler, a weak edge in the light's colour only where the
            outline faces it, faded out before the middle. No clear light side in the background: nothing is done. Never light all around
  ground    a picture laid over another photo goes on downwards by itself (compose.picture, "ground")
  finish    the same grain in every layer (as much and as coarse as in the main one), the same depth of black, the same colour in the shadows

Only brightness and colour change, never a shape: no face, no hair and no hand is moved or painted. A real actor from a film's still gets the grain, the
colour and a gentle shade on one side, no edge of light. Without the word in the recipe nothing here runs: the picture is as before, dot for dot."""
import cv2
import numpy as np

from . import config, origin

PARTS = ('speckles', 'edge', 'light', 'finish')
GREY = np.array([0.114, 0.587, 0.299], np.float32)
SPECKLED = 0.34 / 255        # colour noise in the dark parts: a dark film still 0.45 to 0.66, a clean one 0.04, a phone's and a game's picture under 0.25
STEPS = (0.7, 1.4, 2.8)      # grain is measured in three sizes: finer than 0.7 dots, up to 1.4, up to 2.8
ZONES = (0.05, 0.14, 0.30, 0.55)     # and in four brightnesses, because film grain is weak in the black
MOST = np.array([6.0, 4.5, 2.6], np.float32) / 255          # never more grain than this is put on
THIN = np.array([1.5, 1.0, 0.5], np.float32) / 255          # and this much always, times the recipe's own "grain" / 0.012
EDGE = 0.95                  # how strong the edge of light is at its strongest dot
CLEAR = 1.55                 # the place is this many times brighter on one side than on the other: then it has a light side


def parts(recipe):
    """Which parts are on for a recipe: {} without the word, or when settings "one_picture" is false."""
    want = recipe.get('one_picture')
    if not want or not config.settings().get('one_picture', True):
        return {}
    return {k: True for k in PARTS} if want is True else {k: bool(want.get(k, True)) for k in PARTS}


def _soft(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


# ---- the colour speckles of a dark still

def _spread(band, where, q=25):
    v = np.sqrt(np.maximum(cv2.boxFilter(band * band, -1, (15, 15)), 0))[where]
    return float(np.percentile(v, q)) if v.size else 0.0


def speckled(img):
    """How strong the colour noise is in the dark parts of a picture (0 to 255 as 0 to 1), in the calmest quarter of them."""
    x = img[..., :3].astype(np.float32) / 255
    y = x @ GREY
    dark = cv2.GaussianBlur(y, (0, 0), 6)
    dark = (dark > 0.015) & (dark < 0.25)
    if dark.sum() < 4000:
        return 0.0
    out = []
    for c in (x[..., 0] - y, x[..., 2] - y):
        out.append(_spread(cv2.GaussianBlur(c, (0, 0), 0.7) - cv2.GaussianBlur(c, (0, 0), 2.8), dark) / 1.15)
    return max(out)


def calm_colour(img):
    """The picture without colour speckles in its dark parts (8 bit in, 8 bit out, a see-through part stays). Returns (picture, how strong they were);
    a clean picture comes back untouched."""
    much = speckled(img)
    if much < SPECKLED:
        return img, much
    x = img[..., :3].astype(np.float32) / 255
    y = x @ GREY
    w = 1 - _soft(cv2.GaussianBlur(y, (0, 0), 4), 0.28, 0.55)
    r, eps = 21, (much * 7) ** 2                          # a real change of colour is larger than the noise: it stays (a red cape beside black)
    new = []
    for c in (x[..., 0] - y, x[..., 2] - y):
        g = cv2.GaussianBlur(c, (0, 0), 3)
        m = cv2.blur(g, (r, r))
        a = np.maximum(cv2.blur(g * g, (r, r)) - m * m, 0)
        a = a / (a + eps)
        calm = cv2.blur(a, (r, r)) * g + cv2.blur((1 - a) * m, (r, r))
        new.append(c * (1 - w) + calm * w)
    b, red = new
    g = -(GREY[0] * b + GREY[2] * red) / GREY[1]          # the three together still make the same brightness
    out = np.stack([b, g, red], -1)
    low = out.min(-1)
    fit = np.where(low < -y, y / np.maximum(-low, 1e-6), 1.0)          # no colour under zero: less colour there, never another brightness
    out = np.clip((y[..., None] + out * fit[..., None]) * 255 + 0.5, 0, 255).astype(np.uint8)
    return (np.dstack([out, img[..., 3:]]) if img.shape[2] == 4 else out), much


# ---- the soft edge of a cut-out

def own_edge(rgb, al, one):
    """At the soft edge of a cut-out the old room still shines through the hair. There the colour of the solid part beside it is taken, with the
    dot's own fine light and shade. `one`: a length in dots (how far a strand may lie from solid hair)."""
    solid = (al > 0.96).astype(np.float32)
    near, there = np.zeros_like(rgb), np.zeros_like(al)
    for s in (one * 0.4, one, one * 2.5):                 # the nearest solid part first
        n = cv2.GaussianBlur(solid, (0, 0), s)
        c = cv2.GaussianBlur(rgb * solid[..., None], (0, 0), s) / np.maximum(n, 1e-4)[..., None]
        w = np.clip(n * 12, 0, 1) * (1 - there)
        near, there = near + c * w[..., None], there + w
    near = near / np.maximum(there, 1e-4)[..., None]
    lum, base = rgb @ GREY, near @ GREY
    keep = np.clip(lum - cv2.GaussianBlur(lum, (0, 0), one * 0.5), -0.10, 0.10)
    take = _soft(1 - al, 0.03, 0.55) * np.clip(there, 0, 1)
    take = take * _soft(np.abs(lum - base) + np.abs(rgb - near).max(-1) * 0.5, 0.02, 0.10)       # where it has that colour already nothing changes
    return np.clip(rgb * (1 - take[..., None]) + np.clip(near + keep[..., None], 0, 1) * take[..., None], 0, 1)


# ---- the light of the place

def place_light(pic, at, reach):
    """Where the light of a finished background comes from, seen from a place in it (`at`, in dots; `reach`: how far around, in dots).
    {'way': (to the right, down), 'times': how much brighter that side is, 'strength': 0 to 1, 'colour': blue green red with the largest 1}.
    'air': the colour of the whole place beside grey. strength 0 = no clear side."""
    H, W = pic.shape[:2]
    k = 200 / max(H, W)
    s = cv2.resize(np.clip(pic, 0, 1).astype(np.float32), (max(8, round(W * k)), max(8, round(H * k))), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), 200 * 0.018) ** 2.2                # as light adds up; a small lamp in the picture is not the sun
    y = s @ GREY + 1e-5
    yy, xx = np.mgrid[0:s.shape[0], 0:s.shape[1]].astype(np.float32)
    dx, dy = xx - at[0] * k, yy - at[1] * k
    far = np.hypot(dx, dy) + 1e-3
    w = np.exp(-(far / (reach * k)) ** 2) * np.clip(far / (reach * k * 0.2), 0, 1)
    even = np.array([(w * dx / far).sum(), (w * dy / far).sum()]) / w.sum()            # a place near the frame's edge sees more of one side
    way = np.array([(w * y * dx / far).sum(), (w * y * dy / far).sum()]) / (w * y).sum() - even
    much = float(np.linalg.norm(way))
    way = way / max(much, 1e-6)
    along = (dx * way[0] + dy * way[1]) / far
    to, off = w * np.clip(along, 0, 1), w * np.clip(-along, 0, 1)
    times = float((to * y).sum() / max(to.sum(), 1e-6) / max((off * y).sum() / max(off.sum(), 1e-6), 1e-5))
    lit = to * (y >= np.percentile(y[to > to.max() * 0.2], 75)) if (to > to.max() * 0.2).any() else to
    c = (s * lit[..., None]).sum((0, 1)) / max(lit.sum(), 1e-6)
    c = (c / max(c.max(), 1e-6)) ** (1 / 2.2)
    strength = 0.0
    if times >= CLEAR and abs(way[0]) >= 0.3:             # light from straight above or below has no side
        strength = float(np.clip(np.log2(times) / 2.2, 0.35, 1))
    air = (s * w[..., None]).sum((0, 1)) / w.sum()
    air = np.clip((air / max(float(air @ GREY), 1e-5)) ** (1 / 2.2), 0.6, 1.5)
    return {'way': (float(way[0]), float(way[1])), 'times': times, 'strength': strength, 'colour': c.astype(np.float32), 'air': air.astype(np.float32)}


def own_light(rgb, points, way):
    """How much brighter the face is already on the side the light comes from, in doublings (0.3 = a fifth brighter); below 0: his own light comes
    from the other side."""
    yy, xx = np.mgrid[0:rgb.shape[0], 0:rgb.shape[1]]
    apart = float(np.linalg.norm(points[1] - points[0]))
    out = []
    for eye, mouth in ((0, 3), (1, 4)):
        c = points[eye] * 0.42 + points[mouth] * 0.58 + (points[eye] - points[1 - eye]) * 0.10
        m = (xx - c[0]) ** 2 + (yy - c[1]) ** 2 < (apart * 0.17) ** 2
        v = (rgb[m] @ GREY) if m.any() else np.ones(1, np.float32)
        out.append((c[0], float(np.median(v)) ** 2.2 + 1e-4))
    out.sort()
    more = np.log2(out[1][1] / out[0][1])                 # the right cheek (as we see it) beside the left
    return float(more if way[0] > 0 else -more)


def light_person(rgb, al, points, place, dot=1.0, much=1.0, gentle=False):
    """A cut-out person in the light of the place. `points`: the five points of the face in the frame. `gentle` (a real actor from a still): only the
    shade, and less of it. Returns (picture, what was done)."""
    s = place['strength'] * much
    done = {'from': 'right' if place['way'][0] > 0 else 'left', 'times': round(place['times'], 2), 'strength': round(s, 2), 'shade': 0.0, 'edge': 0.0}
    if s <= 0:
        return rgb, done
    H, W = al.shape
    ed = float(np.linalg.norm(points[1] - points[0]))
    c = (points[0] + points[1]) / 2 * 0.45 + (points[3] + points[4]) / 2 * 0.55
    way, colour = np.array(place['way'], np.float32), place['colour']
    own = own_light(rgb, points, way)
    done['own'] = round(own, 2)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # the side away from the light: as much as he does not have already
    side = np.sign(way[0]) * (xx - c[0]) / (ed * 1.45)
    want = (0.32 if gentle else 0.75) * s                 # in doublings of light, as the camera's f-stops
    shade = float(np.clip(want - max(own, 0) * 0.8, 0, want))
    dark = 2.0 ** (-shade * _soft(-side, -0.25, 1.15) / 2.2)
    cool = _soft(-side, -0.1, 1.2) * shade * 0.10
    out = rgb * dark[..., None] * np.stack([1 + cool * 0.5, 1 + 0 * cool, 1 - cool], -1)
    tint = place['air'] ** (0.12 if gentle else 0.28)     # the place's own colour lies on everything in it, a little
    out = out * tint / float(tint @ GREY)
    done['shade'] = round(1 - 2.0 ** (-shade / 2.2), 2)
    if gentle:
        return np.clip(out, 0, 1), done
    # the weak warm edge: only where the outline faces the light, strongest at the rim, nothing left in the middle
    small = 1 / max(1.0, ed / 60)
    a = cv2.resize(al, None, fx=small, fy=small, interpolation=cv2.INTER_AREA)
    a = cv2.copyMakeBorder(a, 60, 60, 60, 60, cv2.BORDER_REPLICATE)                    # the frame's edge is no outline of his
    e = ed * small
    soft = cv2.GaussianBlur(a, (0, 0), e * 0.16)
    gx, gy = -cv2.Sobel(soft, cv2.CV_32F, 1, 0), -cv2.Sobel(soft, cv2.CV_32F, 0, 1)
    size = np.hypot(gx, gy)
    faces_it = np.clip(((gx * way[0] + gy * way[1]) / np.maximum(size, 1e-5) - 0.30) / 0.70, 0, 1) * np.clip(size / max(size.max() * 0.25, 1e-5), 0, 1)
    solid = (a > 0.5).astype(np.uint8)
    deep = cv2.distanceTransform(solid, cv2.DIST_L2, 5)
    rim = cv2.GaussianBlur(faces_it, (0, 0), e * 0.06) * np.exp(-(deep / (e * 0.30)) ** 1.3)
    rim = cv2.resize(rim[60:-60, 60:-60], (W, H), interpolation=cv2.INTER_CUBIC)
    rim = np.clip(rim, 0, 1) * al * _soft(side, -0.15, 0.75)                            # and never on the far half of him
    rim = rim * (1 - 0.55 * _soft((yy - c[1]) / ed, 1.6, 3.2))                          # less on the body than on the head
    deepc = colour ** 1.8                                 # a thin edge shows the light's colour stronger than the sky it comes from
    lum = out @ GREY
    strand = np.clip(lum / np.maximum(cv2.GaussianBlur(lum, (0, 0), ed * 0.035), 0.02) - 0.55, 0, 1.6)      # hair catches it strand by strand
    out = out * (1 + (EDGE * s * rim)[..., None] * (0.15 + 0.85 * deepc))
    out = out + (EDGE * 0.60 * s * rim * strand)[..., None] * deepc * (1 - np.clip(out, 0, 1))
    # and a breath of it on the cheek that looks that way
    warm = _soft(side, 0.25, 1.1) * al
    out = out * (1 + (0.10 * s * warm)[..., None] * (colour / max(float(colour @ GREY), 0.2)))
    out = np.where(out > 0.86, 0.86 + 0.14 * np.tanh((out - 0.86) / 0.14), out)         # never a burnt line
    done['edge'] = round(float(EDGE * s), 2)
    return np.clip(out, 0, 1), done


def gentle(path, person):
    """True for a real actor from a film's still (and for anyone nobody knows): the shade only. The owner and a game's character get the edge too."""
    o = origin.of(path)['from']
    return o == 'film' or (not person and o not in ('owner', 'game'))


# ---- one finish

def _bands(y, dot):
    b = [y] + [cv2.GaussianBlur(y, (0, 0), s * dot) for s in STEPS]
    return [b[k] - b[k + 1] for k in range(3)]


def _zone(light):
    """For every dot its share in each of the four brightnesses."""
    out = []
    for k, z in enumerate(ZONES):
        up = _soft(light, ZONES[k - 1], z) if k else 1
        down = 1 - _soft(light, z, ZONES[k + 1]) if k < 3 else 1
        out.append(up * down)
    return out


def grain_of(y, where, dot=1.0):
    """The grain of a part of a picture: a table, brightness by size (0 to 1); None in a brightness it hardly has."""
    light = cv2.GaussianBlur(y, (0, 0), 6 * dot)
    bands, out = _bands(y, dot), []
    n = int(round(7 * dot)) * 2 + 1
    local = [np.sqrt(np.maximum(cv2.boxFilter(b * b, -1, (n, n)), 0)) for b in bands]
    edges = (0.015, 0.09, 0.21, 0.42, 0.80)
    for lo, hi in zip(edges, edges[1:]):
        m = where & (light >= lo) & (light < hi)
        out.append([float(np.percentile(v[m], 25)) for v in local] if m.sum() > max(3000, 0.02 * where.sum()) else None)
    return out


def _filled(table):
    """The brightnesses it hardly has, from the nearest one (grain is weaker in the black)."""
    usual, have = np.array([0.45, 0.75, 1.0, 1.0]), [k for k in range(4) if table[k] is not None]
    if not have:
        return np.zeros((4, 3), np.float32)
    return np.array([table[k] if table[k] is not None else np.array(table[min(have, key=lambda h: abs(h - k))]) * usual[k] / usual[min(have, key=lambda h: abs(h - k))]
                     for k in range(4)], np.float32)


_answers = {}


def _noise(shape, dot, seed=7):
    """Three layers of grain, each of one size, and how strongly each is measured in the three sizes."""
    rng = np.random.default_rng(seed)

    def one(shape, k):
        n = rng.standard_normal(shape, np.float32)
        lo, hi = (0, *STEPS)[k] * dot, STEPS[k] * dot
        n = (cv2.GaussianBlur(n, (0, 0), lo) if lo else n) - cv2.GaussianBlur(n, (0, 0), hi)
        return n / n.std()
    key = round(dot, 3)
    if key not in _answers:
        flat = np.ones((700, 700), bool)
        w = int(round(7 * dot)) * 2 + 1
        _answers[key] = np.array([[np.percentile(np.sqrt(np.maximum(cv2.boxFilter(b * b, -1, (w, w)), 0))[flat], 25) for b in _bands(one((700, 700), k), dot)]
                                  for k in range(3)], np.float64) ** 2
    return [one(shape, k) for k in range(3)], _answers[key]


def _needs(missing, answers):
    """How much of each grain size brings the missing amounts (all as strengths squared, never below 0)."""
    x = np.maximum(missing, 0) / np.maximum(np.diag(answers), 1e-9)
    for _ in range(60):
        x = x * np.maximum(missing, 0) / np.maximum(x @ answers, 1e-12)
    return np.sqrt(x)


def visible(layers):
    """How much of each layer is seen under those above it (0 to 1 for every dot), and which one is the main one: the photo that is seen most."""
    over, seen = None, []
    for L in reversed(layers):
        a = L['al']
        seen.append(a if over is None else a * (1 - over))
        over = a if over is None else 1 - (1 - over) * (1 - a)
    seen = seen[::-1]
    photos = [n for n, L in enumerate(layers) if L['photo']]
    main = max(photos, key=lambda n: float(seen[n].mean()) * (0.5 if L_person(layers[n]) else 1)) if photos else None
    return seen, main


def L_person(layer):
    return layer['kind'] == 'person'


def same_finish(pic, layers, dot=1.0, grain=0.012, seed=7, part=1):
    """The last step: black, shadow colour and grain of the main photo for every layer. `layers`: bottom first, each {'kind', 'who', 'al' (0 to 1, as
    large as the picture), 'photo': a real picture or only shapes}. Returns (picture, facts). `part` below 1: the picture is built smaller than it is;
    then its grain is finer than its dots and stays out."""
    pic = pic.astype(np.float32)
    seen, main = visible(layers)
    facts = []
    if main is None:
        return pic, facts
    y = pic @ GREY
    calm = cv2.GaussianBlur(y, (0, 0), 3 * dot)
    room = [cv2.erode((s > 0.9).astype(np.uint8), np.ones((int(9 * dot) | 1,) * 2, np.uint8)) > 0 for s in seen]
    enough = [m.sum() > 0.004 * m.size for m in room]

    def black(n):
        v = calm[room[n]][::7]
        return float(np.percentile(v, 3))

    def tint(n):
        m = room[n] & (calm < np.percentile(calm[room[n]][::7], 25))
        c = pic[m].mean(0) if m.any() else np.ones(3, np.float32)
        return c / max(float(c @ GREY), 0.02)
    if enough[main]:
        b0, t0 = black(main), np.clip(tint(main), 0.55, 1.6)
        t0 = t0 / float(t0 @ GREY)
        for n, s in enumerate(seen):
            if n == main or not enough[n]:
                continue
            lift = float(np.clip(b0 - black(n), 0, 0.045)) if layers[n]['photo'] else 0.0
            low = (1 - _soft(calm, 0.0, 0.34)) * s * (0.38 if layers[n]['photo'] else 0.2)          # only the shadows take the main one's colour
            pic = pic * (1 - low[..., None]) + (y[..., None] * t0) * low[..., None]
            if lift > 0.006:
                pic = pic + (lift * np.exp(-calm / 0.13) * s)[..., None] * t0
            layers[n]['lift'] = lift
    pic = np.clip(pic, 0, 1)
    if enough[main]:                 # a person's clothes may be the strongest colour in the picture, but not by far
        c = cv2.GaussianBlur(pic.max(-1) - pic.min(-1), (0, 0), 3 * dot)
        most = max(0.36, float(np.percentile(c[room[main]][::7], 98)))
        for n, s in enumerate(seen):
            if L_person(layers[n]) and n != main:
                k = 1 - s * (1 - np.where(c > most, (most + (c - most) * 0.55) / np.maximum(c, 1e-3), 1.0))
                g = (pic @ GREY)[..., None]
                pic = g + (pic - g) * k[..., None]
    if part < 1:
        return pic, facts
    # the grain
    y = pic @ GREY
    light = cv2.GaussianBlur(y, (0, 0), 4 * dot)
    zones = _zone(light)
    tables = [_filled(grain_of(y, m, dot)) if ok else None for m, ok in zip(room, enough)]
    curve = np.array([0.45, 0.75, 1.0, 1.0], np.float32)[:, None]
    want = np.minimum(np.maximum(tables[main] if tables[main] is not None else 0, THIN * (grain / 0.012) * curve), MOST)
    noise, answers = _noise(y.shape, dot, seed)
    add = np.zeros(y.shape, np.float32)
    for n, s in enumerate(seen):
        have = tables[n] if tables[n] is not None else np.zeros((4, 3), np.float32)
        for z in range(4):
            a = _needs(want[z] ** 2 - have[z] ** 2, answers)
            for k in range(3):
                if a[k] > 1e-4:
                    add += noise[k] * (zones[z] * s) * float(a[k])
    pic = np.clip(pic + add[..., None], 0, 1)
    after = [_filled(grain_of(pic @ GREY, m, dot)) if ok else None for m, ok in zip(room, enough)]
    for n, L in enumerate(layers):
        if tables[n] is not None:
            facts.append({'who': L['who'], 'main': n == main, 'black_lifted': round(L.get('lift', 0.0), 3),
                          'grain_before': round(float(tables[n][1:].mean() * 255), 2), 'grain': round(float(after[n][1:].mean() * 255), 2)})
    return pic, facts
