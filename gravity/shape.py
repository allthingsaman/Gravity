"""The shape of a picture: a thumbnail (16:9, lying) or a cover for a vertical video (9:16, standing). Every place that has to know which one
it has asks here, so that nothing else thinks "1280 wide" by itself. For a lying picture every answer is the number it always was.

Where a cover is cut (centred cuts of 1080 x 1920): a profile page shows 3:4 (y 240 to 1680), some feeds 4:5 (285 to 1635) or a square
(420 to 1500). What must be seen sits in the part no cut takes away: y 420 to 1500. No platform has published such numbers for covers:
knowledge/vertical.md."""
COVER = (2160, 3840)                 # what YouTube asks for; laid out as 1080 x 1920
CUTS = {'3:4': 4 / 3, '4:5': 5 / 4, '1:1': 1.0}        # the height a cut keeps, in widths


def tall(w, h):
    return h > w


def size(recipe, usual):
    """A recipe's size: its own "size", else a cover's for `"shape": "vertical"`, else the usual one."""
    s = recipe.get('shape') or 'thumbnail'
    if s not in ('thumbnail', 'vertical'):
        raise SystemExit(f'The shape "{s}" does not exist. The shapes are: thumbnail (16:9) and vertical (9:16).')
    w, h = recipe.get('size') or (COVER if s == 'vertical' else usual)
    if (s == 'vertical') != tall(w, h) and recipe.get('shape'):
        raise SystemExit(f'"shape": "{s}" and "size": [{w}, {h}] do not fit together. Leave "size" out.')
    return w, h


def unit(w, h):
    """The width a lying picture with the same shorter side has: things that are as large as a face or a letter are measured in it."""
    return h if tall(w, h) else w


def dots(w, h):
    """How much larger than on a 2560 x 1440 thumbnail a soft edge or a shadow has to be, in dots, to look the same. Only covers grow:
    a thumbnail stays dot for dot as it was."""
    return min(w, h) / 1440 if tall(w, h) else 1.0


def look(w, h, wide=1280):
    """The size a picture is measured at (the guards): 1280 wide, and a cover with the same shorter side, 720."""
    if tall(w, h):
        k = wide * 9 / 16
        return round(k), max(1, round(h * k / w))
    return wide, max(1, round(h * wide / w))


def kept(w, h, cut):
    """The part of a cover's height a cut keeps: (top, bottom) in dots."""
    high = min(h, w * CUTS[cut])
    return (h - high) / 2, (h + high) / 2


def cut_by(box, w, h, spare=0.004):
    """The cuts that take something of this box (x, y, width, height) away, the mildest first; [] = it is seen everywhere."""
    out = []
    for name in CUTS:
        top, bottom = kept(w, h, name)
        if box[1] < top - h * spare or box[1] + box[3] > bottom + h * spare:
            out.append(name)
    return out
