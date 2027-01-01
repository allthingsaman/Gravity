"""Air, measured (GR-002, phase 5a): how far the words stand from a head, and whether one head touches or covers another face. A viewer cannot say why words that
sit on the hair look wrong; he only sees one black lump. The numbers are in dots of a picture whose shorter side is 1080, so a cover and a thumbnail compare.
It only measures: the picture is the same with or without it."""
import cv2
import numpy as np

from .pictures import faces

LOOK = 640                   # the width the guards keep what a layer covers in
WORDS = 40                   # from the words, with their dark edge, to a head
HEADS = 30                   # from one head to another face
ROOM = 30                    # from a head to a band that stands between two pictures
BAND = 0.05                  # a gap this wide (in the frame's width) is a band and no line
COVERED = 0.02               # this share of a face under another head is covered


def small(img, W, H):
    return cv2.resize(img, (LOOK, max(1, round(LOOK * H / W))), interpolation=cv2.INTER_AREA)


def _oval(shape, face, up=0.0, side=0.0):
    """The face the finder found, as a filled oval; `up` and `side`: so much larger for the hair."""
    x, y, w, h = face['box']
    m = np.zeros(shape, np.uint8)
    top = y - h * up
    cv2.ellipse(m, (int(x + w / 2), int((top + y + h) / 2)), (max(1, int(w * (0.5 + side))), max(1, int((y + h - top) / 2))), 0, 0, 360, 1, -1)
    return m


def inside(img, to, W, H, found=None):
    """The faces in a real picture, found in the picture itself (in the finished one a cloud can look like a face), as boxes in the small frame.
    `to`: (x0, y0, x1, y1) where the picture lies in the frame, in dots. `found`: the faces in it, when somebody looked already."""
    h, w = img.shape[:2]
    k, out = LOOK / W, []
    sx, sy = (to[2] - to[0]) / w * k, (to[3] - to[1]) / h * k
    for f in faces(img, least=0.6) if found is None else found:
        x, y, bw, bh = f['box']
        box = (to[0] * k + x * sx, to[1] * k + y * sy, bw * sx, bh * sy)
        c = f['points'].mean(0)
        at = (to[0] * k + c[0] * sx, to[1] * k + c[1] * sy)
        if 0 <= at[0] < LOOK and 0 <= at[1] < LOOK * H / W and box[3] > min(LOOK, LOOK * H / W) * 0.10:
            out.append({'box': box, 'at': at})
    return out


def _far(a, b, short):
    """The gap between two shapes in dots of a 1080 picture (0 = they touch); None when one of them is empty."""
    if not a.any() or not b.any():
        return None
    d = cv2.distanceTransform(1 - a.astype(np.uint8), cv2.DIST_L2, 5)
    return max(0.0, float(d[b > 0].min()) - 1) * 1080 / short


def _head(shape, face, cut):
    """The head of one face: a cut-out's own outline down to the chin, else an oval around the face with room for the hair."""
    if not cut:
        return _oval(shape.shape, face, 0.30, 0.10)
    m = (shape > 0.5).astype(np.uint8)
    x, y, w, h = face['box']
    m[max(0, int(y + h)):] = 0
    m[:, :max(0, int(face['at'][0] - w * 1.1))] = 0
    m[:, max(0, int(face['at'][0] + w * 1.1)):] = 0
    return m


def _bands(s, named, W, short):
    """How much room a band between two pictures leaves the heads in them: [{'who', 'dots'}]. Under 0 = the band cuts into the head."""
    if not s.get('bands'):
        return []
    rows, before, after = s['bands']
    lo, hi = (v * LOOK / W for v in ((s['cell'][1], s['cell'][3]) if rows else (s['cell'][0], s['cell'][2])))
    out = []
    for who, f, _, owner in named:
        if owner is s:
            x, y, w, h = f['box']
            a, b = (y - h * 0.30, y + h) if rows else (x - w * 0.10, x + w * 1.10)
            out.append({'who': who, 'dots': round(min([a - lo] * before + [hi - b] * after) * 1080 / short)})
    return out


def measure(shapes, seen, masks, W, H):
    """{'words': [{'text', 'who', 'dots'}], 'heads': [{'over', 'face', 'covered', 'dots'}]}. `shapes`: what each layer covers and the faces in it
    ("faces"), `seen`: how much of it is still seen, `masks`: (text, x, y, the shape of the words with their edge) as they were drawn."""
    short, k = min(LOOK, round(LOOK * H / W)), LOOK / W
    out, named = {'words': [], 'heads': []}, []
    for s, v in zip(shapes, seen):
        L = s['layer']
        who = L.get('who') or ('the owner' if L.get('kind') == 'person' else 'the face in ' + str(L.get('picture', 'the picture')))
        for f in s.get('faces') or []:
            shown = v[min(v.shape[0] - 1, int(f['at'][1])), min(v.shape[1] - 1, int(f['at'][0]))] > 0.5
            named.append((who, f, _head(s['shape'], f, bool(L.get('cutout'))) if shown else None, s))
    for text, x, y, shape in masks:
        full = np.zeros((H, W), np.uint8)
        a, x0, y0 = np.asarray(shape), max(0, x), max(0, y)
        piece = a[y0 - y:H - y, x0 - x:W - x]
        if not piece.size:
            continue
        full[y0:y0 + piece.shape[0], x0:x0 + piece.shape[1]] = piece
        ink = (small(full, W, H) > 100).astype(np.uint8)
        for who, _, m, _ in named:
            d = None if m is None else _far(ink, m, short)
            if d is not None:
                out['words'].append({'text': text, 'who': who, 'dots': round(d)})
    for n, s in enumerate(shapes):
        if not s['layer'].get('cutout'):
            continue
        over = (s['shape'] > 0.5).astype(np.uint8)
        mine = next((who for who, _, _, owner in named if owner is s), s['layer'].get('who') or 'a cut-out')
        for who, f, _, owner in named:
            if not any(owner is q for q in shapes[:n]):
                continue
            face = _oval(over.shape, f)
            covered = float((face & over).sum() / max(1, face.sum()))
            if covered > 0.85:                            # quite gone: nobody sees that there was one
                continue
            out['heads'].append({'over': mine, 'face': who, 'covered': round(covered, 3), 'dots': round(_far(over, face, short) or 0)})
    if bands := [b for s in shapes for b in _bands(s, named, W, short)]:
        out['bands'] = bands
    return out


def lines(air):
    """The lines for the check: (ok or not, what, the number)."""
    out = []
    if air.get('words'):
        near = min(air['words'], key=lambda a: a['dots'])
        out.append((near['dots'] >= WORDS, f'air between the words and a head ({WORDS} dots or more, of 1080)', f'{near["dots"]}: "{near["text"]}" and {near["who"]}'))
    if air.get('bands'):
        near = min(air['bands'], key=lambda a: a['dots'])
        out.append((near['dots'] >= ROOM, f'the band between two pictures leaves the heads room ({ROOM} dots or more, of 1080)',
                    f'{near["who"]}: {near["dots"]}' + (', the band cuts into the head' if near['dots'] < 0 else '')))
    if air.get('heads'):
        bad = [a for a in air['heads'] if a['covered'] > COVERED or a['dots'] < HEADS]
        say = [f'{a["over"]} covers {a["covered"]:.0%} of {a["face"]}' if a['covered'] > COVERED else f'{a["over"]} is {a["dots"]} dots from {a["face"]}'
               for a in bad or air['heads']]
        out.append((not bad, f'no head touches or covers another face ({HEADS} dots or more, of 1080)', '; '.join(say)))
    return out
