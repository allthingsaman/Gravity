"""The words on a thumbnail or a cover: put on last, few and big. Styles: a coloured bar with letters on it (yellow-bar,
black-bar, white-bar, red-bar) or big letters with a dark edge (outline). Places are parts of the frame, sizes parts of its shorter side
(a thumbnail's height, a cover's width). On a cover a line that would run out of the frame gets smaller."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from . import config, shape as shape_mod

ROOM = 0.045                   # a cover's words keep this part of the width free on both sides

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


def _fits(rr, x, W, middle):
    """How much of a line's width there is room for (1 or more: it fits)."""
    room = 2 * min(x, W - x) - 2 * W * ROOM if middle else W * (1 - ROOM) - x
    return max(room, W * 0.1) / rr.size[0]


def put_all(img, words, tilt=3, font=None, wide_shadow=False, masks=None):
    """Draws the words on the picture (in place). Returns where each landed: text, box (x, y, w, h), letter height; "wanted": the height
    the recipe asked for, when the line had to get smaller. A word's own keys: "align": "middle" ("at" is then the middle of its top edge),
    "fit": true or false (does it get smaller when it would run out of the frame; the usual: on a cover yes, on a thumbnail no).
    `wide_shadow`: the shadow's layer is large enough for it to fade to nothing (without it, as before 0.7.0, a straight line is left where the layer
    ends). `masks`: a list that gets every line's shape, for the air around it (air.py)."""
    W, H = img.size
    short, dot = min(W, H), shape_mod.dots(W, H)
    font_path = font or config.settings().get('font')
    placed = []
    for w in words:
        style = w.get('style', 'yellow-bar')
        if style not in STYLES:
            raise SystemExit(f'The word style "{style}" does not exist. The styles are: {", ".join(STYLES)}.')
        size = asked = int(short * w.get('size', 0.12))
        x, y, middle = int(W * w['at'][0]), int(H * w['at'][1]), w.get('align') == 'middle'
        while True:
            box = _box(w['text'], size, style, w.get('font') or font_path, short)
            rr = box.rotate(w.get('tilt', tilt), expand=True, resample=Image.BICUBIC)
            room = _fits(rr, x, W, middle)
            if room >= 1 or size <= 12 or not w.get('fit', shape_mod.tall(W, H)):
                break
            size = max(12, min(size - 1, int(size * room)))
        if middle:
            x -= rr.size[0] // 2
        more = int(round(4 * 12 * dot)) if wide_shadow else 0
        sh = Image.new('RGBA', (rr.size[0] + 2 * more, rr.size[1] + 2 * more), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 170), (more, more), rr.split()[3])
        sh = sh.filter(ImageFilter.GaussianBlur(12 * dot))
        img.paste(sh, (x + int(10 * dot) - more, y + int(16 * dot) - more), sh)
        img.paste(rr, (x, y), rr)
        if masks is not None:
            masks.append((w['text'], x, y, rr.split()[3]))
        placed.append({'text': w['text'], 'box': [x, y, rr.size[0], rr.size[1]], 'letters': size, **({'wanted': asked} if size < asked else {})})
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
