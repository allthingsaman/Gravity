"""The gate: a known character in a thumbnail is that character, or the try is dropped and never shown.

Two answers, and both must be yes:
1. the number from code (`alike`, the mean of six looks). A face that was MOVED, sharpened or set in is judged by its number
   to the real picture it was made from: a strong feeling pulls real people away from their own calm pictures too. A DRAWN
   face is judged by the harder number, against the person's real pictures (two drawn lookalikes reached 0.79 and 0.80: that
   is why the number is never enough);
2. a blind look: a fresh helper gets two faces side by side, no name and no reason, and says how sure he is that they are the
   same person, 0 to 100. Under 95 the try is dropped.

Files beside the picture, for the thumbnail `a.jpg` and the character "Ram":
  likeness-a-ram.jpg    the real pictures over the one in the thumbnail, for the critic (no numbers on it)
  likeness-a-ram.json   what was measured, and the verdict
  look-5f3a9c.jpg/.txt  the two faces and the question for the helper; he writes look-5f3a9c.json (no name in the file's
                        name either: he must not know who it should be)
"""
import json
import re
import zlib
from pathlib import Path

import cv2
import numpy as np

from . import alike, config, origin
from .pictures import read, write

SURE = 95           # his rule (31 Dec 2026): "95% sure that they are the same person, then only you can go ahead"
TILE = 420


def short(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-') or 'face'


def _tile(img, box=None, size=TILE, r=1.05):
    if box is None:
        found = alike.all_prints(img, 1)
        box = found[0][2] if found else (0, 0, img.shape[1], img.shape[0])
    q = alike.around(img, box, r)
    return cv2.resize(q, (size, size), interpolation=cv2.INTER_AREA if q.shape[0] > size else cv2.INTER_CUBIC)


def _row(tiles, cols, size=TILE):
    tiles = tiles + [np.full((size, size, 3), 28, np.uint8)] * (cols - len(tiles))
    return np.hstack(tiles)


def _named(row, words):
    bar = np.full((34, row.shape[1], 3), 28, np.uint8)
    cv2.putText(bar, words, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 1, cv2.LINE_AA)
    return np.vstack([bar, row])


def measure(img, real, source=None):
    """The numbers for the face in `img` that is closest to the person. `real`: {path: picture}; `source`: one of the paths.
    None without a face."""
    prints = {p: alike.steady_print(i) for p, i in real.items()}
    prints = {p: v for p, v in prints.items() if v is not None}
    if not prints:
        raise SystemExit('None of the real pictures has a face I can find. Use ones where the face is clear.')
    if source is not None and source not in prints:
        raise SystemExit(f'I can find no face in {Path(source).name}, the picture it was made from.')
    found = []
    for quick, _, box in alike.all_prints(img):
        v = alike.steady_print(img, box)
        v = quick if v is None else v
        found.append((max(alike.number(v, q) for q in prints.values()), v, box))
    if not found:
        return None
    _, v, box = max(found, key=lambda f: f[0])
    others = [p for p in prints if p != source]
    best = max(others or list(prints), key=lambda p: alike.number(v, prints[p]))
    return {'mark': alike.pass_mark(list(prints.values())), 'box': [round(b) for b in box],
            'to_source': alike.number(v, prints[source]) if source is not None else None,
            'others': alike.number(v, prints[best]) if others else None, 'closest': best}


def by_number(m, drawn=False):
    """(passes, the number that decides, a few words when both pictures should be looked at twice)."""
    if m['to_source'] is not None and not drawn:
        ok = m['to_source'] >= m['mark']
        twice = ok and m['others'] is not None and m['others'] < m['mark']
        return ok, m['to_source'], ('under the mark against the other real pictures: a strong feeling does that to real '
                                    'people too, so look at both') if twice else ''
    n = m['others'] if m['others'] is not None else m['to_source']
    ok = n >= m['mark']
    return ok, n, 'a drawn face can reach the mark and still be a lookalike: the look decides' if drawn and ok else ''


QUESTION = """You get one picture with two faces, A and B: {picture}
Look at it (nothing else: do not search for other files).

Are A and B the same person? The feeling on the face, the light, the sharpness, the angle and the hair's styling may differ.
Look at what does not change: the shape of the skull and the jaw, the eyes and how far apart they are, the nose, the lips, the
ears, the hairline, marks on the skin.

Write {answer}:
{{"same": 0 to 100 (how sure you are that it is the same person), "why": "one sentence: what speaks for it, what against it"}}
"""


def _genuine(path):
    """The real picture behind this one: a moved or sharpened face is never its own witness (sources.json knows the way back)."""
    first = Path(origin.of(path)['first'])
    return first if first.exists() else Path(path)


def gate(who, picture, real, source=None, drawn=False, out=None, say=print):
    """Measures one known character in one picture and prepares the blind look. Returns what is written to the .json."""
    picture = Path(picture)
    out = Path(out) if out else picture.parent
    real = list(dict.fromkeys(_genuine(p) for p in real))
    if source is not None:
        source = _genuine(source)
    if source is not None and Path(source).resolve() not in [p.resolve() for p in real]:
        real.insert(0, Path(source))
    if source is not None:
        source = str(next(p for p in real if p.resolve() == Path(source).resolve()))
    pics = {str(p): read(p) for p in real}
    img = read(picture)
    name = f'{picture.stem}-{short(who)}'
    m = measure(img, pics, source)
    r = {'who': who, 'picture': str(picture), 'crc': zlib.crc32(picture.read_bytes()), 'real': [str(p) for p in real], 'made_from': source, 'drawn': bool(drawn),
         'look_file': None, 'number': None, 'mark': None, 'by_number': False, 'look': None, 'passes': False, 'note': ''}
    if m is None:
        r['note'] = 'no face found'
        say(f'{who} in {picture.name}: no face found. Dropped.')
    else:
        ok, n, note = by_number(m, drawn)
        r.update(number=round(n, 3), mark=round(m['mark'], 3), others=None if m['others'] is None else round(m['others'], 3),
                 by_number=bool(ok), passes=None if ok else False, note=note, box=m['box'])
        say(f'{who} in {picture.name}: {n:.2f} against a mark of {m["mark"]:.2f}: ' + ('the number passes' if ok else 'UNDER the mark. Dropped')
            + (f'. {note[0].upper()}{note[1:]}' if note else ''))
        first = ([source] if source else []) + [str(p) for p in real if str(p) != source]
        top = [_tile(pics[p]) for p in first[:4]]
        cols = max(2, len(top))
        write(out / f'likeness-{name}.jpg', np.vstack([_named(_row(top, cols), 'real pictures'),
                                                       _named(_row([_tile(img, m['box'])], cols), 'in the thumbnail')]), 92)
        if ok:
            pair = [_tile(pics[source if source and not drawn else m['closest']]), _tile(img, m['box'])]
            if zlib.crc32(name.encode()) % 2:               # which one is the real one is not to be guessed
                pair.reverse()
            sheet = np.hstack([_named(pair[0], 'A'), np.full((TILE + 34, 12, 3), 28, np.uint8), _named(pair[1], 'B')])
            blind = f'look-{zlib.crc32((name + str(img.sum())).encode()):08x}'
            look, answer = write(out / f'{blind}.jpg', sheet, 93), out / f'{blind}.json'
            answer.unlink(missing_ok=True)
            r['look_file'] = blind
            (out / f'{blind}.txt').write_text(QUESTION.format(picture=look, answer=answer), encoding='utf-8')
            say(f'  Now the blind look: a fresh gravity-face-look helper with {out / f"{blind}.txt"}, and not one word more. '
                f'Then: python run.py gate --look "{out}"')
    (out / f'likeness-{name}.json').write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding='utf-8')
    return r


def looks(folder, say=print):
    """Takes the helpers' answers in, and says for each character: passes, dropped, or still waiting."""
    folder, out = Path(folder), []
    for f in sorted(folder.glob('likeness-*.json')):
        r = json.loads(f.read_text(encoding='utf-8'))
        a = f.with_name(f'{r.get("look_file") or "none"}.json')
        if r['by_number'] and a.exists():
            try:
                answer = json.loads(a.read_text(encoding='utf-8'))
                sure = float(answer['same'])
            except (ValueError, KeyError, TypeError):
                say(f'{a.name} cannot be read: {{"same": 0 to 100, "why": "..."}} is wanted.')
            else:
                r['look'] = {'same': sure, 'why': str(answer.get('why', ''))}
                r['passes'] = sure >= SURE
                f.write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding='utf-8')
        out.append(r)
        say(f'{r["who"]} in {Path(r["picture"]).name}: {verdict(r)}')
    if not out:
        say(f'Nothing has gone through the gate in {folder} yet (python run.py gate ...).')
    return out


def verdict(r):
    if r['number'] is None:
        return 'dropped: no face found'
    if not r['by_number']:
        return f'dropped: the number {r["number"]:.2f} is under {r["mark"]:.2f}'
    if r['look'] is None:
        return f'the number passes ({r["number"]:.2f}); the blind look is still open'
    how = f'number {r["number"]:.2f}, look {r["look"]["same"]:.0f} of 100'
    return f'passes ({how})' if r['passes'] else f'dropped ({how}, {SURE} is wanted): {r["look"]["why"]}'


def of_picture(picture):
    """Every character of this thumbnail that went through the gate (for the check and the verdict)."""
    p = Path(picture)
    out = []
    for f in sorted(p.parent.glob('likeness-*.json')):
        r = json.loads(f.read_text(encoding='utf-8'))
        if Path(r['picture']).name == p.name:
            out.append(dict(r, sheet=str(f.with_suffix('.jpg'))))
    return out


def on():
    return config.settings().get('gate', True)
