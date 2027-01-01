"""The look of a graphic cover (GR-002, phase 6): ONE figure on a ground of one colour, with a soft light all around it. It is an honest drawing trick, as on a poster,
and not a photo: so it is only there when a recipe asks for it, never together with "one_picture" (there a light all around a person looks like a sticker), and
never white.

  around   a layer's "glow": drawn from the cut-out's own shape, under the figure: a near light and a wide weak one behind it, both so soft that no line is seen
  ground   a backdrop's "colour": one colour with depth: brightest behind the figure, dark at the edges, soft rays and haze in it

Without those two words nothing here runs, and a recipe builds as before, dot for dot."""
import cv2
import numpy as np

from .pictures import screen

NARROW, WIDE = 0.020, 0.080           # how far the two lights reach, in the shorter side of the frame (at 0.0075 the near one was a bright line along the hair)
STRONG, WEAK = 0.62, 0.62             # how strong they are at the edge
DEEP = 0.16                           # what is darkened on a coloured ground goes toward this much of its colour, never to grey
PALE, GREY = 0.55, 0.06               # a light paler than the first is made clearer; under the second a colour is none
MOST = 2.0                            # never stronger or wider than this many times the usual
TOGETHER = ('A glow around somebody and "one_picture" do not go together: in a picture that should look like one photo, a light all around a person looks like a sticker. '
            'Take "glow" out, or build a graphic cover (recipes/cover-glow-figure.json).')


def wanted(L):
    """A layer's glow as numbers, or None. "glow": true, or {"colour": [r, g, b] or "ground", "width": 1, "strength": 1}. A list is the older word for a light that
    comes out of the anchor point (compose.picture), and stays that."""
    g = L.get('glow')
    if not g or isinstance(g, list):
        return None
    g = g if isinstance(g, dict) else {}
    much, wide = (float(np.clip(g.get(k, 1.0), 0, MOST)) for k in ('strength', 'width'))
    return {'colour': g.get('colour') or 'ground', 'strength': much, 'width': wide} if much > 0 and wide > 0 else None


def glowing(recipe):
    """The layers of a recipe that have a glow around them and are seen."""
    return [L for L in recipe.get('layers') or [] if not L.get('hide') and wanted(L)]


def refuse(recipe, one):
    """One plain sentence when a glow stands in a scene built as one photo, or on something that has no shape of its own."""
    for L in glowing(recipe):
        if one.get('light') or one.get('finish'):            # only the clean edges and the speckles of "one_picture" may stay
            raise SystemExit(TOGETHER)
        if L.get('kind') not in ('picture', 'person') or not L.get('cutout'):
            raise SystemExit(f'A glow follows the edge of a cut-out, and {L.get("who") or L.get("picture") or "this layer"} has none ("cutout"). Make it with: python run.py cut')


def _clear(colour):
    """The same colour as a light: as bright as it gets, and never so pale that it would look like a white edge."""
    c = np.array(colour, np.float32)
    c = c / max(float(c.max()), 1e-3)
    full = float(c.max() - c.min())
    return 1 - (1 - c) * (PALE / full) if GREY < full < PALE else c


def _grey(c):
    return float(c.max() - c.min()) <= GREY * max(float(c.max()), 1e-3)


def of_ground(pic, al):
    """The ground's own colour right around a figure (blue, green, red, 0 to 1), as a light."""
    k = 240 / max(pic.shape[:2])
    a = cv2.resize(al, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    p = cv2.resize(np.clip(pic, 0, 1).astype(np.float32), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
    near = (cv2.dilate(a, np.ones((31, 31), np.uint8)) > 0.3) & (a < 0.1)
    px = p[near] if near.sum() > 40 else p.reshape(-1, 3)
    weight = (px.max(1) - px.min(1)) * px.max(1) + 1e-4              # the strongest colour there, not the greys between
    return _clear((px * weight[:, None]).sum(0) / weight.sum())


def around(pic, al, g, short, light, hold=None):
    """The picture with the light around a figure that is laid over it afterwards. `al`: the figure's shape in the frame, `short`: the frame's shorter side in dots,
    `light`: the scene's light, for a ground that has no colour of its own; `hold`: row by row how much of the figure is there (where it sinks into the ground its
    light goes too). Returns (picture, the light's colour as red, green, blue 0 to 255)."""
    c = of_ground(pic, al) if g['colour'] == 'ground' else _clear(np.array(g['colour'][::-1], np.float32) / 255)
    if _grey(c) and g['colour'] == 'ground':
        c = _clear(light)
    elif _grey(c):
        raise SystemExit('A white or grey edge around somebody looks like a sticker. Give the glow a colour, or "ground".')
    near, far = (cv2.GaussianBlur(al, (0, 0), max(0.3, short * s * g['width'])) for s in (NARROW, WIDE))
    far = np.clip(far * 1.55, 0, 1) ** 1.15 * WEAK * min(g['strength'], 1.6)
    near = np.clip(np.clip(near * 1.5, 0, 1) ** 1.3 * STRONG * g['strength'], 0, 1)
    if hold is not None:
        near, far = near * hold, far * hold
    pic = screen(np.clip(pic, 0, 1), far[..., None] * c.astype(np.float32))
    pic = pic * (1 - near[..., None]) + c.astype(np.float32) * near[..., None]
    return pic.astype(np.float32), [int(round(float(v) * 255)) for v in c[::-1]]


def _waves(n, seed, least, most):
    """Soft light and dark around a circle: n values, 0 to 1, without a join."""
    r, a = np.random.default_rng(seed), np.linspace(0, 2 * np.pi, n, endpoint=False)
    w = sum(r.uniform(0.5, 1) * np.sin(a * int(k) + r.uniform(0, 6.28)) for k in r.integers(least, most, 7))
    w = (w - w.min()) / (w.max() - w.min())
    return (w * w * (3 - 2 * w)).astype(np.float32)


def ground(W, H, xx, yy, L):
    """One colour with depth, as a picture (blue, green, red, 0 to 1). The same at every size. "colour" (red, green, blue, 0 to 255); "at": where it is brightest, behind
    the head; "rays" and "haze": how much of them (0 = none); "dark": how dark the frame's edges are."""
    col = np.array(L['colour'][::-1], np.float32) / 255
    at, seed, short = L.get('at') or [0.5, 0.36], int(L.get('seed', 5)), min(W, H)
    dx, dy = xx - W * at[0], yy - H * at[1]
    r = np.sqrt(dx * dx + dy * dy) / short
    far = np.clip(r / 1.25, 0, 1)
    light = 1 - float(L.get('dark', 0.78)) * far ** 0.85
    rays = float(L.get('rays', 0.35))
    if rays > 0:
        table = _waves(1440, seed, 9, 34)
        turn = (np.arctan2(dy, dx) / (2 * np.pi) % 1.0 * 1440).astype(np.float32)
        beam = cv2.remap(np.concatenate([table, table[:2]])[None, :], turn, np.zeros_like(turn), cv2.INTER_LINEAR)
        light = light * (1 + rays * (beam - 0.5) * 1.5 * np.clip(r / 0.30, 0, 1))
    haze = float(L.get('haze', 0.35))
    if haze > 0:
        n, fog = np.random.default_rng(seed + 1), np.zeros((H, W), np.float32)
        for cells, much in ((4, 0.6), (9, 0.4)):
            fog += much * cv2.resize(n.random((round(cells * H / short) + 1, round(cells * W / short) + 1)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        light = light * (1 + haze * (fog - 0.5) * 1.3)
    light = np.clip(light, 0.02, 1.35)[..., None]
    middle = np.clip(1 - r / 0.62, 0, 1)[..., None] ** 1.6 * 0.30            # behind the head the colour is not only brighter but a little lighter too
    warm = col + (np.clip(col * 1.35 + 0.10, 0, 1) - col) * middle
    return (warm * light * L.get('brightness', 1.0)).astype(np.float32)
