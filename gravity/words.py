"""The words on a thumbnail: put on last, few and big. Styles: a coloured bar with letters on it (yellow-bar,
black-bar, white-bar, red-bar) or big letters with a dark edge (outline). Sizes and places are parts of the frame."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import config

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
    return box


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
