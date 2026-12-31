"""Is it still the same person? A number from code, not an opinion: the biggest face of each picture is compared with
real pictures of that person by a small face-match model (cosine: 1 = the same picture, about 0.8 = another real picture
of the same person, under 0.45 = somebody else).
What it cannot do: a strongly tilted head, dark glasses or a tiny face pull even a real picture under the mark (0.6 to
0.7). "Under the mark" therefore means "not proven", and a pass says "the same person", never "a good picture".

The pass mark is not a taste: it is the lowest number the person's own pictures give among each other, and never under
0.75. A picture that was MADE from one of them (a head set in, a face moved, a face sharpened) is always close to that one,
so name it with `source`: it is shown, and the others decide."""
import os
from pathlib import Path

import cv2
import numpy as np

from . import config
from .pictures import faces, read, sheet, write

FLOOR = 0.75        # never a pass under this, however far apart the person's own pictures are
LOOK = 1280         # the longest side the face is searched at
WOBBLE = 0.03       # the same picture cut or sized a little differently gives numbers this far apart: so near the mark, look
FACE = 224          # a bigger face is made this wide first: the model looks at 112 px, and big steps would flicker

_rec = None


def _model():
    global _rec
    if _rec is None:
        _rec = cv2.FaceRecognizerSF.create(config.match_model(), '')
    return _rec


def _face_print(img, f, s):
    """The print and the straightened face of one found face `f` (found in a copy `s` times the size)."""
    box, pts = [np.array(f[k], np.float32) / s for k in ('box', 'points')]
    k = min(1.0, FACE / max(1.0, float(box[2])))
    img = cv2.resize(img[..., :3], None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else img[..., :3]
    row = np.concatenate([box * k, (pts * k).reshape(-1), [f['sure']]]).astype(np.float32)[None]
    rec = _model()
    crop = rec.alignCrop(np.ascontiguousarray(img), row)
    v = rec.feature(crop).reshape(-1).astype(np.float64)
    return v / (np.linalg.norm(v) + 1e-9), crop


def _found(img):
    h, w = img.shape[:2]
    s = min(1.0, LOOK / max(h, w))
    small = cv2.resize(img[..., :3], (max(1, round(w * s)), max(1, round(h * s))), interpolation=cv2.INTER_AREA) if s < 1 else img[..., :3]
    return faces(small, side=max(small.shape[:2])), s


def print_of(img):
    """The face's print (a row of numbers that belongs to the person) and the face itself; (None, None) without a face."""
    found, s = _found(img)
    return _face_print(img, found[0], s) if found else (None, None)


def all_prints(img, most=8):
    """Every face in the picture, the biggest first: (print, the straightened face, its box in the picture)."""
    found, s = _found(img)
    return [_face_print(img, f, s) + (tuple(float(v) / s for v in f['box']),) for f in found[:most]]


def around(img, box, r):
    """A square around a face, `r` times its longer side to each side; the picture's edge goes on where it ends."""
    x, y, w, h = box
    c, s = (x + w / 2, y + h / 2), max(w, h) * r
    x0, y0, x1, y1 = [int(v) for v in (c[0] - s, c[1] - s, c[0] + s, c[1] + s)]
    H, W = img.shape[:2]
    left, top = max(0, -x0), max(0, -y0)
    img = cv2.copyMakeBorder(img[..., :3], top, max(0, y1 - H), left, max(0, x1 - W), cv2.BORDER_REPLICATE)
    return img[y0 + top:y1 + top, x0 + left:x1 + left]


def steady_print(img, box=None):
    """The mean of six looks at one face (three sizes, each also mirrored): it moves half as much as a single look. The gate
    uses it. `box`: which face (else the biggest)."""
    if box is None:
        found, s = _found(img)
        if not found:
            return None
        box = tuple(float(v) / s for v in found[0]['box'])
    prints = []
    for r in (0.95, 1.15, 1.4):
        q = around(img, box, r)
        for look in (q, q[:, ::-1]):
            v, _ = print_of(np.ascontiguousarray(look))
            if v is not None:
                prints.append(v)
    if not prints:
        return None
    v = np.mean(prints, 0)
    return v / (np.linalg.norm(v) + 1e-9)


def number(a, b):
    return float(np.dot(a, b))


def pass_mark(prints):
    """The lowest number the person's own pictures give among each other, never under the floor. One picture: the floor."""
    pairs = [number(a, b) for i, a in enumerate(prints) for b in prints[i + 1:]]
    return max(FLOOR, min(pairs)) if pairs else FLOOR


def judge(prints, one, mark, source=None):
    """One face against the person's pictures: every number, the best one that counts, and whether it passes.
    `source` is the place (0, 1, ...) of the picture it was made from. It counts only when the others cannot decide: there
    is none, or the source itself is no closer to them than the mark (sunglasses, a tilted head)."""
    numbers = [number(p, one) for p in prints]
    others = [i for i in range(len(prints)) if i != source]
    if source is not None and not any(number(prints[source], prints[i]) >= mark for i in others):
        others = [source]
    best = max(numbers[i] for i in others)
    return {'numbers': numbers, 'best': best, 'to_source': numbers[source] if source is not None else None,
            'same': best >= mark}


def note(r, mark):
    """When the number alone should not decide: a few plain words, else nothing. It never changes the verdict."""
    if not r['same'] and r['to_source'] is not None and r['to_source'] >= mark and r['best'] < r['to_source']:
        return 'close to the one it was made from: a strong feeling does this to real people too. Look at both'
    if abs(r['best'] - mark) < WOBBLE:
        return 'so near the mark that the next measure may say the other thing. Look at both'
    return ''


def alike(real, pictures, source=None, sheet_to=None, say=print):
    """`real`: pictures of the person. `pictures`: the ones to judge. `source`: the one of `real` they were made from."""
    real, pictures = [Path(p) for p in real], [Path(p) for p in pictures]
    if source is not None and Path(source).resolve() not in [p.resolve() for p in real]:
        real.append(Path(source))
    kept, prints, crops = [], [], []
    for p in real:
        v, crop = print_of(read(p))
        if v is None:
            say(f'{p.name}: no face found, left out')
            continue
        kept.append(p); prints.append(v); crops.append(crop)
    if not prints:
        raise SystemExit('None of the pictures of the person has a face I can find. Use ones where the face is clear.')
    at = None
    if source is not None:
        at = next((i for i, p in enumerate(kept) if p.resolve() == Path(source).resolve()), None)
    mark = pass_mark(prints)
    say(f'The person\'s own {len(prints)} pictures among each other:')
    for i, p in enumerate(kept):
        rest = [number(prints[i], q) for j, q in enumerate(prints) if j != i]
        say(f'  {p.name}: ' + (f'{min(rest):.2f} to {max(rest):.2f}' if rest else 'only one picture')
            + ('   (the others are made from this one: shown, not counted)' if i == at and len(prints) > 1 else ''))
    say(f'The pass mark: {mark:.2f}' + (' (the floor)' if mark == FLOOR else ' (their lowest)'))
    if at is not None and len(prints) > 1:
        own = max(number(prints[at], q) for j, q in enumerate(prints) if j != at)
        say(f'  {kept[at].name} itself has {own:.2f} with the others' + ('' if own >= mark else ': under the mark already, so here the number to it decides'))
    out, tiles, labels = [], list(crops), ['real'] * len(crops)
    for p in pictures:
        v, crop = print_of(read(p))
        if v is None:
            say(f'{p.name}: no face found')
            out.append({'picture': str(p), 'best': None, 'to_source': None, 'same': False, 'numbers': [], 'note': ''})
            continue
        r = judge(prints, v, mark, at)
        r['picture'], r['note'] = str(p), note(r, mark)
        out.append(r)
        say(f'{p.name}: {r["best"]:.2f}  {"the same person" if r["same"] else "UNDER the mark: not proven the same person"}'
            + (f'  (to the picture it was made from: {r["to_source"]:.2f})' if r['to_source'] is not None else ''))
        if r['note']:
            say(f'  {r["note"]}')
        tiles.append(crop); labels.append(f'{r["best"]:.2f}' + ('' if r['same'] else ' under'))
    if sheet_to:
        write(sheet_to, sheet(tiles, 6, (224, 224), labels))
        say(f'The faces side by side: {sheet_to}')
    return {'mark': mark, 'pictures': out}
