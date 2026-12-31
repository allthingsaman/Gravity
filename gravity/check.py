"""The checks a thumbnail must pass before the owner sees it. A sheet to LOOK at (big, phone size among thumbnails of
channels he admires, the small size beside a playing video, and in grey) and facts that code can measure.

A thumbnail is judged where it is seen: about 320 px wide on a phone, between other thumbnails, in under two
seconds. Never at full size alone."""
import json
import random
import re
from pathlib import Path

import cv2
import numpy as np

from . import alike, config, guards
from .pictures import faces, read, write


def _neighbours(n, seed, like=None):
    """Thumbnails of other channels to stand between. `like`: only those whose folder's name has this word
    ("movies", "gaming"), so a film review stands between film thumbnails."""
    ref = config.settings().get('references') or ''
    files = sorted(p for p in Path(ref).rglob('*.jpg') if p.parent.name == 'thumbs') if ref and Path(ref).exists() else []
    if like:
        files = [p for p in files if like.lower() in p.parent.parent.name.lower()] or files
    random.Random(seed).shuffle(files)
    out = []
    for p in files[:n]:
        try:
            out.append(cv2.resize(read(p), (320, 180), interpolation=cv2.INTER_AREA))
        except SystemExit:
            pass
    while len(out) < n:
        out.append(np.full((180, 320, 3), 40, np.uint8))
    return out, bool(files)


def facts_of(img, made=None, title=None):
    """What code can measure. Each line: (ok or not, what, the number). The eye decides the rest."""
    H, W = img.shape[:2]
    out = []
    found = faces(img, least=0.5)
    big = max((f['box'][3] / H for f in found), default=0)
    out.append((len(found) <= 2, 'faces a viewer can read', f'{len(found)} found' + (f', the biggest is {big:.0%} of the height' if found else '')))
    if found:
        out.append((big >= 0.30, 'the main face is big enough (30 % of the height or more)', f'{big:.0%}'))
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    out.append((0.16 <= g.mean() <= 0.62, 'overall brightness (0.16 to 0.62; darker is lost on a phone in daylight)', f'{g.mean():.2f}'))
    out.append((g.std() >= 0.17, 'light against dark (0.17 or more: it must read in grey)', f'{g.std():.2f}'))
    words = (made or {}).get('words') or []
    cw, ch = W * 215 / 1280, H * 100 / 720                     # YouTube puts the video's length bottom right
    hit = [w['text'] for w in words if w['box'][0] + w['box'][2] > W - cw and w['box'][1] + w['box'][3] > H - ch]
    hit += ['a face'] if any(f['box'][0] + f['box'][2] > W - cw * 0.6 and f['box'][1] + f['box'][3] > H - ch * 0.6 for f in found) else []
    out.append((not hit, 'the bottom right corner is free (the video\'s length sits there)', 'free' if not hit else 'covered by: ' + ', '.join(hit)))
    if words:
        n = sum(len(w['text'].split()) for w in words)
        out.append((n <= 4, 'few words (4 or fewer)', f'{n} words'))
        small = min(w['letters'] for w in words) * 320 / W
        out.append((small >= 12, 'the smallest letters on a phone (12 px or more at 320 px wide)', f'{small:.0f} px'))
        if title:
            a = set(re.findall(r'\w+', ' '.join(w['text'] for w in words).lower()))
            b = set(re.findall(r'\w+', title.lower()))
            same = len(a & b) / max(1, len(a))
            out.append((same < 0.6, 'the words say something the title does not', f'{same:.0%} of the words are in the title'))
    return out


def guarded(img, made=None):
    """What the guards said when it was built; a picture without a recipe is looked at now, and only at its faces."""
    return made['guards'] if made and 'guards' in made else guards.of_picture(img)


def close_ups(paths, imgs, out):
    """Every face and every hand of every thumbnail, large: a line at the jaw, a cut head or a blurred hand is not seen on the sheet."""
    tiles = []
    for p, img in zip(paths, imgs):
        for f in sorted(faces(img, least=0.5), key=lambda f: -f['box'][3])[:3]:
            if f['box'][3] < img.shape[0] * 0.08:
                continue
            t = np.full((634, 600, 3), 28, np.uint8)
            q = alike.around(img, f['box'], 1.1)
            t[34:] = cv2.resize(q, (600, 600), interpolation=cv2.INTER_AREA if q.shape[0] > 600 else cv2.INTER_CUBIC)
            cv2.putText(t, p.name[:52], (8, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
            tiles.append(t)
        k = guards.LOOK_W / img.shape[1]
        small = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if guards.on() else None
        for box in guards.palms(small)[:3] if guards.on() else []:
            t = np.full((634, 600, 3), 28, np.uint8)
            t[34:] = cv2.resize(alike.around(img, [v / k for v in box], 1.3), (600, 600), interpolation=cv2.INTER_CUBIC)
            cv2.putText(t, 'a hand in ' + p.name[:42], (8, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
            tiles.append(t)
    if not tiles:
        return None
    while len(tiles) % 3:
        tiles.append(np.full_like(tiles[0], 28))
    return write(out, np.vstack([np.hstack(tiles[i:i + 3]) for i in range(0, len(tiles), 3)]), 91)


def check(paths, title=None, out=None, like=None, about=None):
    paths = [Path(p) for p in paths]
    imgs = [read(p) for p in paths]
    out = Path(out) if out else paths[0].with_name('check.jpg')
    rows, report = [], []
    for n, (p, img) in enumerate(zip(paths, imgs)):
        made = None
        fj = p.with_suffix('.facts.json')
        if fj.exists():
            made = json.loads(fj.read_text(encoding='utf-8'))
        big = cv2.resize(img, (960, 540), interpolation=cv2.INTER_AREA)
        nb, real = _neighbours(9, seed=11 + n, like=like)
        nb[4] = cv2.resize(img, (320, 180), interpolation=cv2.INTER_AREA)       # in the middle of the others
        grid = np.vstack([np.hstack(nb[i:i + 3]) for i in (0, 3, 6)])
        grey = cv2.cvtColor(cv2.cvtColor(cv2.resize(img, (480, 270), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        tiny = np.full((270, 480, 3), 24, np.uint8)
        tiny[88:182, 156:324] = cv2.resize(img, (168, 94), interpolation=cv2.INTER_AREA)   # beside a playing video
        rows.append(np.hstack([big, grid]))
        rows.append(np.hstack([grey, tiny, np.full((270, 960, 3), 24, np.uint8)]))
        lines, broken = facts_of(img, made, title), guarded(img, made)
        report.append({'file': p.name, 'facts': [{'ok': bool(ok), 'what': what, 'value': val} for ok, what, val in lines], 'guards': broken})
        print(f'\n{p.name}')
        for ok, what, val in lines:
            print(f'  {"ok  " if ok else "LOOK"} {what}: {val}')
        guards.tell(broken)
        if not real:
            print('  (no thumbnails of other channels to stand between: set "references" in settings.local.json)')
    write(out, np.vstack(rows), 90)
    out.with_suffix('.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
    if about:
        from . import verdict
        large = close_ups(paths, imgs, out.with_name(out.stem + '-faces.jpg'))
        text = verdict.job(out, paths, title or '', about, [f'{large}: every face and hand large'] if large else [],
                           [f'{r["file"]}: {q}' for r in report for q in guards.questions(r['guards'])] if guards.on() else [])
        print(f'\nThe critic: a fresh gravity-critic helper gets {text} and not one word more. Then: python run.py verdict "{out.parent}"')
    print(f'\nLook at {out}: big, at phone size among others (the middle one), in grey, and tiny. '
          'Does the eye land on one thing in two seconds? Is there a reason to click? Does it look like ONE picture?')
    return report
