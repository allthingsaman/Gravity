"""The checks a thumbnail must pass before the owner sees it. A sheet to LOOK at (big, phone size among thumbnails of
channels he admires, the small size beside a playing video, and in grey) and facts that code can measure.

A thumbnail is judged where it is seen: about 320 px wide on a phone, between other thumbnails, in under two
seconds. Never at full size alone. A cover for a vertical video is seen smaller still, and cut: on a channel's page (3:4), in a search (9:16) and
as a square; its sheet shows those (shape.py)."""
import json
import random
import re
from pathlib import Path

import cv2
import numpy as np

from . import air, alike, channel, config, guards, shape
from .pictures import faces, read, write


GRID = 160                   # a cover on a phone: three beside each other on a channel's page, two in a search
SAME = 6                     # steps of 255 between two small grey copies: under it they are one picture (360 thumbnails, 70 covers: another picture 14 or more, two covers of one pose 4.7; saved again small and poor 5 or less)


def _same(a, b):
    """Is `a` the picture `b` itself, saved again or at another size? Their small grey copies differ by a few steps then, not by dozens."""
    if abs(a.shape[1] / a.shape[0] - b.shape[1] / b.shape[0]) > 0.03:
        return False
    a, b = [cv2.resize(cv2.cvtColor(p, cv2.COLOR_BGR2GRAY), (32, 32), interpolation=cv2.INTER_AREA).astype(np.float32) for p in (a, b)]
    return float(np.abs(a - b).mean()) < SAME


def beside(tall=False):
    """The pictures of other channels that may stand beside ours, and how many covers stay out because nobody has said that somebody made them (a frame the
    platform took from a clip says nothing about covers). Settings "designed_only": false = every collected one, as before 0.9.0."""
    ref = config.settings().get('references') or ''
    files = sorted(p for p in Path(ref).rglob('*.jpg') if p.parent.name == ('covers' if tall else 'thumbs')) if ref and Path(ref).exists() else []
    return channel.real_covers(files) if tall and config.settings().get('designed_only', True) else (files, 0)


def _neighbours(n, seed, like=None, tall=False, never=()):
    """Thumbnails of other channels to stand between. `like`: only those whose folder's name has this word
    ("movies", "gaming"), so a film review stands between film thumbnails. `tall`: covers (the folders "covers"), the designed ones.
    `never`: the pictures being judged; the same picture beside itself would say nothing."""
    files, _ = beside(tall)
    if like:
        files = [p for p in files if like.lower() in p.parent.parent.name.lower()] or files
    random.Random(seed).shuffle(files)
    out = []
    for p in files:
        if len(out) == n:
            break
        try:
            img = read(p)
            if any(_same(img, one) for one in never):
                continue
            out.append(cv2.resize(img, (GRID * 2, GRID * 32 // 9) if tall else (320, 180), interpolation=cv2.INTER_AREA))
        except SystemExit:
            pass
    while len(out) < n:
        out.append(np.full((GRID * 32 // 9, GRID * 2, 3) if tall else (180, 320, 3), 40, np.uint8))
    return out, bool(files)


def facts_of(img, made=None, title=None):
    """What code can measure. Each line: (ok or not, what, the number). The eye decides the rest."""
    H, W = img.shape[:2]
    out = []
    found = faces(img, least=0.5)
    big = max((f['box'][3] / H for f in found), default=0)
    out.append((len(found) <= 2, 'faces a viewer can read', f'{len(found)} found' + (f', the biggest is {big:.0%} of the height' if found else '')))
    tall = shape.tall(W, H)
    if found:
        out.append((big >= 0.30, 'the main face is big enough (30 % of the height or more)', f'{big:.0%}') if not tall else
                   (big * H / W >= 0.30, 'the main face is big enough (30 % of the width or more)', f'{big * H / W:.0%}'))
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    out.append((0.16 <= g.mean() <= 0.62, 'overall brightness (0.16 to 0.62; darker is lost on a phone in daylight)', f'{g.mean():.2f}'))
    out.append((g.std() >= 0.17, 'light against dark (0.17 or more: it must read in grey)', f'{g.std():.2f}'))
    words = (made or {}).get('words') or []
    if tall:
        out += _seen(found, words, W, H)
    cw, ch = W * 215 / 1280, H * 100 / 720                     # YouTube puts the video's length bottom right
    hit = [w['text'] for w in words if w['box'][0] + w['box'][2] > W - cw and w['box'][1] + w['box'][3] > H - ch]
    hit += ['a face'] if any(f['box'][0] + f['box'][2] > W - cw * 0.6 and f['box'][1] + f['box'][3] > H - ch * 0.6 for f in found) else []
    if not tall:                                               # a cover has no length on it
        out.append((not hit, 'the bottom right corner is free (the video\'s length sits there)', 'free' if not hit else 'covered by: ' + ', '.join(hit)))
    if words:
        n = sum(len(w['text'].split()) for w in words)
        out.append((n <= 4, 'few words (4 or fewer)', f'{n} words'))
        phone = GRID if tall else 320
        small = min(w['letters'] for w in words) * phone / W
        out.append((small >= 12, f'the smallest letters on a phone (12 px or more at {phone} px wide)', f'{small:.0f} px'))
    out += air.lines((made or {}).get('air') or {})
    if g := (made or {}).get('glow'):
        who = ', '.join(q['who'] for q in g)
        out.append((tall and len(g) == 1, 'the glow stands around one figure, on a cover (more than one, or on a thumbnail: it looks cheap)', who if tall else f'{who}, on a thumbnail'))
    if words:
        if title:
            a = set(re.findall(r'\w+', ' '.join(w['text'] for w in words).lower()))
            b = set(re.findall(r'\w+', title.lower()))
            same = len(a & b) / max(1, len(a))
            out.append((same < 0.6, 'the words say something the title does not', f'{same:.0%} of the words are in the title'))
    return out


def _seen(found, words, W, H):
    """What the cuts of a cover take away: the words and the biggest face have to be whole everywhere, a second face on the channel's page."""
    top, bottom = (round(v * 1920 / H) for v in shape.kept(W, H, '1:1'))
    out = [(abs(H / W - 16 / 9) < 0.01, 'it is 9:16', f'{W} x {H}')]
    lost = {f'"{w["text"]}"': shape.cut_by(w['box'], W, H) for w in words}
    lost.update({'the main face' if n == 0 else 'the second face': [c for c in shape.cut_by(f['box'], W, H) if n == 0 or c == '3:4']
                 for n, f in enumerate(found[:2])})
    said = '; '.join(f'{what} is cut at {" and ".join(cuts)}' for what, cuts in lost.items() if cuts)
    out.append((not said, f'no app cuts the words or the face (the part that is always seen: {top} to {bottom} of 1920)', said or 'all of it is seen'))
    wide = [w['text'] for w in words if w['box'][0] < 0 or w['box'][0] + w['box'][2] > W]
    if words:
        out.append((not wide, 'the words are inside the frame', 'yes' if not wide else 'they run out: ' + ', '.join(wide)))
    return out


def guarded(img, made=None):
    """What the guards said when it was built; a picture without a recipe is looked at now, and only at its faces."""
    return made['guards'] if made and 'guards' in made else guards.of_picture(img)


def close_ups(paths, imgs, out):
    """Every face and every hand of every thumbnail, large: a line at the jaw, a cut head or a blurred hand is not seen on the sheet."""
    tiles = []
    for p, img in zip(paths, imgs):
        for f in sorted(faces(img, least=0.5), key=lambda f: -f['box'][3])[:3]:
            if f['box'][3] < min(img.shape[:2]) * 0.08:
                continue
            t = np.full((634, 600, 3), 28, np.uint8)
            q = alike.around(img, f['box'], 1.1)
            t[34:] = cv2.resize(q, (600, 600), interpolation=cv2.INTER_AREA if q.shape[0] > 600 else cv2.INTER_CUBIC)
            cv2.putText(t, p.name[:52], (8, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
            tiles.append(t)
        k = shape.look(img.shape[1], img.shape[0], guards.LOOK_W)[0] / img.shape[1]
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


def _line(text, width):
    t = np.full((26, width, 3), 24, np.uint8)
    cv2.putText(t, text, (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (210, 210, 210), 1, cv2.LINE_AA)
    return t


def cover_row(img, others):
    """One cover as it is seen: big, with the cuts marked beside it (never on it); on a channel's page among eight others (3:4); in a search (9:16);
    cut to 4:5 and to a square; in grey; tiny. 984 dots high."""
    h, w = img.shape[:2]
    big, side = cv2.resize(img, (540, 958), interpolation=cv2.INTER_AREA), np.full((958, 70, 3), 24, np.uint8)
    for k, (name, colour) in enumerate((('3:4', (150, 150, 150)), ('4:5', (170, 170, 90)), ('1:1', (90, 200, 250)))):
        for n, y in enumerate(shape.kept(w, h, name)):
            y = int(y * 958 / h)
            cv2.line(side, (44 - k * 16, y), (69, y), colour, 2)
            cv2.putText(side, name, (2, y + (14 if n else -5)), cv2.FONT_HERSHEY_SIMPLEX, 0.42, colour, 1, cv2.LINE_AA)

    def cut(p, name, wide=GRID):
        top, bottom = shape.kept(p.shape[1], p.shape[0], name)
        return cv2.resize(p[int(round(top)):int(round(bottom))], (wide, int(round(wide * shape.CUTS[name]))), interpolation=cv2.INTER_AREA)
    page = [cut(p, '3:4') for p in others[:8]]
    page.insert(4, cut(img, '3:4'))
    grid = np.vstack([np.hstack(page[i:i + 3]) for i in (0, 3, 6)])
    whole = [cv2.resize(p, (GRID, 266), interpolation=cv2.INTER_AREA) for p in (others[8], img, others[9])]
    middle = np.vstack([_line('on a channel\'s page (3:4)', 480), grid, _line('in a search (9:16)', 480), np.hstack(whole)])
    middle = np.vstack([middle, np.full((max(0, 984 - middle.shape[0]), 480, 3), 24, np.uint8)])[:984]
    grey = cv2.cvtColor(cv2.cvtColor(cv2.resize(img, (306, 544), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    last = np.full((984, 420, 3), 24, np.uint8)
    last[26:570, 8:314] = grey
    last[26:26 + 160, 322:412] = cv2.resize(img, (90, 160), interpolation=cv2.INTER_AREA)
    last[570:596, :] = _line('cut to 4:5 and to a square', 420)
    a, b = cut(img, '4:5', 200), cut(img, '1:1', 200)
    last[600:600 + a.shape[0], 8:208], last[600:600 + b.shape[0], 212:412] = a, b
    gap = np.full((984, 14, 3), 24, np.uint8)
    return np.hstack([np.vstack([_line('', 610), np.hstack([side, big])]), gap, middle, gap, last])


def _one(p, img, made, title, report, real, tall=False):
    """Measures one picture, prints it, and adds it to the report."""
    lines, broken = facts_of(img, made, title), guarded(img, made)
    report.append({'file': p.name, 'facts': [{'ok': bool(ok), 'what': what, 'value': val} for ok, what, val in lines], 'guards': broken})
    print(f'\n{p.name}')
    for ok, what, val in lines:
        print(f'  {"ok  " if ok else "LOOK"} {what}: {val}')
    guards.tell(broken)
    if not real:
        out = beside(tall)[1]
        print(f'  (no designed covers of other channels to stand between: {out} are collected, and nobody has said which ones somebody made. Look at their sheets, then: '
              'python run.py channel "<their folder>" --designed 2 5 6)' if out else
              '  (no ' + ('covers' if tall else 'thumbnails') + ' of other channels to stand between: set "references" in settings.local.json'
              + (', then: python run.py channel <a channel\'s Shorts page> <folder>)' if tall else ')'))


def _stacked(rows):
    """Rows of the sheet under each other; covers and thumbnails have different widths."""
    wide = max(r.shape[1] for r in rows)
    return np.vstack([r if r.shape[1] == wide else np.hstack([r, np.full((r.shape[0], wide - r.shape[1], 3), 24, np.uint8)]) for r in rows])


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
        tall = shape.tall(img.shape[1], img.shape[0])
        if tall:
            nb, real = _neighbours(10, seed=11 + n, like=like, tall=True, never=imgs)
            rows.append(cover_row(img, nb))
            _one(p, img, made, title, report, real, True)
            continue
        big = cv2.resize(img, (960, 540), interpolation=cv2.INTER_AREA)
        nb, real = _neighbours(9, seed=11 + n, like=like, never=imgs)
        nb[4] = cv2.resize(img, (320, 180), interpolation=cv2.INTER_AREA)       # in the middle of the others
        grid = np.vstack([np.hstack(nb[i:i + 3]) for i in (0, 3, 6)])
        grey = cv2.cvtColor(cv2.cvtColor(cv2.resize(img, (480, 270), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        tiny = np.full((270, 480, 3), 24, np.uint8)
        tiny[88:182, 156:324] = cv2.resize(img, (168, 94), interpolation=cv2.INTER_AREA)   # beside a playing video
        rows.append(np.hstack([big, grid]))
        rows.append(np.hstack([grey, tiny, np.full((270, 960, 3), 24, np.uint8)]))
        _one(p, img, made, title, report, real)
    write(out, _stacked(rows), 90)
    out.with_suffix('.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
    if about:
        from . import verdict
        large = close_ups(paths, imgs, out.with_name(out.stem + '-faces.jpg'))
        covers = [p.name for p, img in zip(paths, imgs) if shape.tall(img.shape[1], img.shape[0])]
        text = verdict.job(out, paths, title or '', about, [f'{large}: every face and hand large'] if large else [],
                           [f'{r["file"]}: {q}' for r in report for q in guards.questions(r['guards'])] if guards.on() else [], covers)
        print(f'\nThe critic: a fresh gravity-critic helper gets {text} and not one word more. Then: python run.py verdict "{out.parent}"')
    if any(shape.tall(i.shape[1], i.shape[0]) for i in imgs):
        print(f'\nLook at {out}: on the channel\'s page first (the middle one), then in the search, then as a square. '
              'Does the eye land on one thing in two seconds? Is anything cut? Does it look like ONE picture?')
        return report
    print(f'\nLook at {out}: big, at phone size among others (the middle one), in grey, and tiny. '
          'Does the eye land on one thing in two seconds? Is there a reason to click? Does it look like ONE picture?')
    return report
