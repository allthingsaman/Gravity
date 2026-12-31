"""Cut a subject out of a picture (sharp edges, any subject: a person, a prop, a character) with the cut-out model
named in settings "tools" -> "cutout_model". It runs on the processor (the model is too big for a 4 GB graphics
card): about half a minute a picture and 7 GB of memory, so one at a time on the whole computer (memory.py).

Cut FIRST, enlarge AFTER: on 28 Dec 2026 a character was enlarged and then cut, and her dark hair was gone. `cut` says so when a picture
looks enlarged, and `sharpen` and `lift` take a cut-out and enlarge the picture and its shape together.

Two more ways to cut can be compared (`cut <picture> --ways`): a closer look at the head alone with the same weights, and a second set of
weights (settings "tools" -> "cutout_model_2"). None of them wins every time: the closer look lost a dark head in front of a dark wall, and
took away a piece of the shelf that hung on his hair. The usual way (settings "cut_way": "auto") is one look, and the others only when the
head guard finds a dent; the one with the smallest dent stays."""
import time
from pathlib import Path

import cv2
import numpy as np

from . import config, memory, origin
from .pictures import faces, read, sheet, write

WAYS = {'once': 'the whole picture, one look', 'closer': 'and the head once more by itself', 'second': 'the second weights'}
AUTO = 'auto'                                            # one look, and the others when the head looks bitten
NEEDS = 7                                                # GB, measured 31 Dec 2026
_sess = {}


def _session(tool='cutout_model'):
    path = str(config.tool(tool))
    if path not in _sess:
        import onnxruntime as ort
        _sess.clear()                                    # one of these models at a time: each needs several GB
        memory.alone(NEEDS, 'the cut-out')
        o = ort.SessionOptions()
        o.enable_cpu_mem_arena = False                   # give back what a step no longer needs: 7 GB instead of 18, the same picture
        _sess[path] = ort.InferenceSession(path, o, providers=['CPUExecutionProvider'])
    return _sess[path]


def matte(img, tool='cutout_model'):
    """The subject's shape, 0 to 1, as large as the picture."""
    x = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (1024, 1024), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255
    x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    s = _session(tool)
    out = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[-1]
    m = 1.0 / (1.0 + np.exp(-out[0, 0].astype(np.float32)))
    m = (m - m.min()) / max(1e-6, float(m.max() - m.min()))
    return cv2.resize(m, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LANCZOS4).clip(0, 1)


def closer(img, m, look=None):
    """The head once more, by itself: the model sees it several times larger than in the whole picture. Its answer counts from the chin
    up; below that the whole picture knows better what belongs to the body."""
    f = faces(img)
    if not f:
        return m
    from .guards import lengths
    eyes, down, u = lengths(f[0]['points'])
    c = eyes - down * 0.3 * u
    x0, y0, x1, y1 = [int(v) for v in (c[0] - 3.2 * u, c[1] - 3.2 * u, c[0] + 3.2 * u, c[1] + 3.2 * u)]
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(img.shape[1], x1), min(img.shape[0], y1)
    if (x1 - x0) > img.shape[1] * 0.8 and (y1 - y0) > img.shape[0] * 0.8:
        return m                                         # the head fills the picture already
    near = (look or matte)(img[y0:y1, x0:x1])
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    low = ((xx - eyes[0]) * down[0] + (yy - eyes[1]) * down[1]) / u          # 0 at the eyes, about 1.6 at the chin
    side = np.minimum.reduce([xx - x0 if x0 else xx * 0 + 1e6, x1 - xx if x1 < img.shape[1] else xx * 0 + 1e6, yy - y0 if y0 else yy * 0 + 1e6]) / u
    w = np.clip((1.1 - low) / 0.5, 0, 1) * np.clip(side / 0.3, 0, 1)
    out = m.copy()
    out[y0:y1, x0:x1] = m[y0:y1, x0:x1] * (1 - w) + near * w
    return out


def enlarged(src, img):
    """Why this picture should not be the one that is cut: it was enlarged already. '' when nothing speaks against it."""
    src = Path(src)
    o = origin.how(src)
    if o:
        return f'it was made from {o[1].name} ({o[0]}): cut that one'
    h, w = img.shape[:2]
    for p in sorted(src.parent.glob('*')) if src.parent.exists() else []:        # the small one beside it, exactly 2, 3 or 4 times smaller
        if p == src or p.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp') or p.stat().st_size >= src.stat().st_size:
            continue
        if p.stem not in src.stem:
            continue
        small = read(p)
        n = h / small.shape[0]
        if n in (2, 3, 4) and small.shape[1] * n == w:
            a, b = [cv2.resize(i[..., :3], (32, 32), interpolation=cv2.INTER_AREA).astype(np.float32) for i in (img, small)]
            if np.abs(a - b).mean() < 6:
                return f'it looks like {p.name}, made {int(n)} times bigger: cut that one'
    g = cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32)

    def lost(s):
        return float(np.sqrt(((cv2.resize(cv2.resize(g, None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_CUBIC) - g) ** 2).mean()))
    if min(h, w) >= 700 and lost(2) < 0.19 * lost(8):
        return 'it has no fine detail at this size (enlarged, or soft): is there a smaller first picture of it? Cut that one'
    return ''


def _see(img, m):
    pink = np.zeros_like(img) + np.array([200, 0, 255], np.uint8)
    see = (img * m[..., None] + pink * (1 - m[..., None])).astype(np.uint8)
    k = 1000 / max(see.shape[:2])
    return cv2.resize(see, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)


def _by(way, img, whole=None):
    if way == 'second':
        return matte(img, 'cutout_model_2')
    m = matte(img) if whole is None else whole
    return closer(img, m) if way == 'closer' else m


def _best(img, f, say=print):
    """One look; when the head guard finds a dent, the other ways too, and the one with the smallest dent. -> (the shape, which way)."""
    from . import guards
    whole = matte(img)
    if not f:
        return whole, 'once'

    def dent(m):
        h = guards.head(img, (m * 255).astype(np.uint8), f[0]['points'])
        return 9.0 if h is None else h['bite']
    best, least, way = whole, dent(whole), 'once'
    if least < guards.BITE_ASK:
        return best, way
    say(f'A dent of {least:.2f} in the head\'s outline: looking closer ...')
    for other in ['closer'] + (['second'] if (config.settings().get('tools') or {}).get('cutout_model_2') else []):
        m = _by(other, img, whole)
        d = dent(m)
        if d < least - 0.03:
            best, least, way = m, d, other
    return best, way


def cut(src, dst=None, way=None):
    """Saves <name>-cut.png (the subject, the rest see-through) and <name>-cut-see.jpg (on pink, to check the edges)."""
    src = Path(src)
    dst = Path(dst) if dst else src.with_name(src.stem + '-cut.png')
    way = way or config.settings().get('cut_way') or 'once'
    if way not in WAYS and way != AUTO:
        raise SystemExit(f'There is no way to cut called "{way}". They are: {AUTO}, {", ".join(WAYS)}.')
    img = read(src)
    why = enlarged(src, img)
    if why:
        print(f'LOOK: cut first, enlarge after. {src.name}: {why}, then sharpen (or lift) the cut-out.')
    t, f = time.time(), faces(img)
    m, way = _best(img, f) if way == AUTO else (_by(way, img), way)
    write(dst, np.dstack([img, (m * 255).astype(np.uint8)]))
    origin.made(dst, src, 'cut')
    write(dst.with_name(dst.stem + '-see.jpg'), _see(img, m), 88)
    print(f'{dst}: cut out in {time.time() - t:.0f} s' + ('' if way == 'once' else f' ({way}: {WAYS[way]})') + f'. Look at {dst.stem}-see.jpg: are the hair and the edges right?')
    if config.settings().get('guards', True):
        from . import guards
        for q in guards.of_head(img, (m * 255).astype(np.uint8), f[0]['points'], src.name) if f else []:
            if q['how'] != 'ok':
                print(f'LOOK: {q["what"]}\n      -> {q["fix"]}')
    return dst


def ways(src, out=None, say=print):
    """The same picture cut in every way there is, side by side on pink, with what the head guard says about each."""
    src, img = Path(src), read(src)
    from . import guards
    f, whole, rows, tiles = faces(img), None, [], []
    has_second = bool((config.settings().get('tools') or {}).get('cutout_model_2'))
    for way in WAYS:
        if way == 'second' and not has_second:
            continue
        t = time.time()
        m = _by(way, img, whole)
        whole = m if way == 'once' else whole
        h = guards.head(img, (m * 255).astype(np.uint8), f[0]['points']) if f else None
        rows.append({'way': way, 'seconds': round(time.time() - t, 1), **({k: round(v, 3) for k, v in h.items()} if h else {})})
        see = _see(img, m)
        if f:                                            # the head large: that is where the ways differ
            k = see.shape[0] / img.shape[0]
            eyes, _, u = guards.lengths(f[0]['points'])
            r, c = int(3 * u * k), (eyes * k).astype(int)
            see = see[max(0, c[1] - r):c[1] + r, max(0, c[0] - r):c[0] + r]
        tiles.append(cv2.resize(see, (600, 600 * see.shape[0] // max(1, see.shape[1]))))
        say(f'  {way}: {WAYS[way]}' + (f', a dent of {h["bite"]:.2f}, {h["ground"]:.0%} of the outline like the ground' if h else ''))
    high = max(t.shape[0] for t in tiles)
    out = Path(out) if out else src.with_name(src.stem + '-ways.jpg')
    write(out, sheet(tiles, len(tiles), (600, high), [r['way'] for r in rows]), 90)
    say(f'{out}: which one has all the hair and nothing of the room? The usual one: settings "cut_way".' +
        ('' if has_second else ' (No second weights are set: settings "tools" -> "cutout_model_2", docs/installation.md.)'))
    return rows
