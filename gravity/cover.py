"""A cover for a vertical video (a Short, a Reel): what the clip is about, and its best frames.

The input is a finished clip from ClipKaro's output folder (settings "clips"; only read), an edit of EditKaro, or any video file. ClipKaro keeps
the same clip without its captions beside the finished one ("clips" next to "edited"): the frames come from there, so no half sentence stands on
them. The best frame = the sharpest one with the strongest feeling and open eyes that look at the viewer, no screen in the glasses, no half word
(moment.py says that beside each frame); code sorts, a look at the sheet decides. That is an honest
cover of its own (half of the big channels use nothing else), and the start of a designed one: recipes/cover-*.json, knowledge/vertical.md."""
import json
import re
from pathlib import Path

import cv2
import numpy as np

from . import config, feeling, guards, moment, origin
from .faces import frame
from .pictures import faces, sheet, write

FILE = 'cover.json'


def _load(p, other=None):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return other


def finished(most=12):
    """The newest finished clips in ClipKaro's output folder: [{'video', 'title', 'length'}], the newest first."""
    base = config.settings().get('clips') or ''
    if not base or not Path(base).is_dir():
        return []
    files = sorted(Path(base).glob('*/edited/*.mp4'), key=lambda p: -p.stat().st_mtime)[:most]
    return [{'video': str(p), 'title': clip(p).get('title', '')} for p in files]


def clip(source, number=None):
    """What is known about the video: {'video', 'clean' (without captions), 'title', 'about', 'where'}. Nothing is written in its folder."""
    source = Path(source)
    if source.is_file():
        project = source.parent.parent
        listed = _load(project / 'clips.json') if source.parent.name in ('edited', 'clips') else None
        n = re.match(r'(\d+)', source.stem)
        return _from_clipkaro(project, listed, int(n.group(1)) if n else None, source) if listed else {'video': str(source), 'clean': str(source), 'title': '', 'about': ''}
    if not source.is_dir():
        raise SystemExit(f'{source} is not there. Give a finished clip (an mp4), a folder of ClipKaro, or an edit of EditKaro.')
    listed = _load(source / 'clips.json')
    if listed:
        done = sorted((source / 'edited').glob('*.mp4'))
        if number is None and len(done) != 1:
            raise SystemExit('Which clip? Add --clip and its number:\n' + '\n'.join(f'  {p.stem}' for p in done) if done else f'No finished clip in {source}.')
        hit = done[0] if number is None else next((p for p in done if re.match(rf'0*{number}\b', p.stem)), None)
        if hit is None:
            raise SystemExit(f'There is no finished clip {number} in {source}.')
        return clip(hit)
    if (source / 'project.json').exists():
        made = sorted((source / 'final').glob('*.mp4'), key=lambda p: -p.stat().st_mtime)
        if not made:
            raise SystemExit(f'No finished video in {source / "final"} yet.')
        from . import video
        post = _load(source / 'final' / 'post-texts.json') or {}
        return {'video': str(made[0]), 'clean': str(made[0]), 'title': ((post.get('youtube') or {}).get('title')) or '', 'about': video.text_of(source),
                'out': str(source / 'final' / 'cover')}
    raise SystemExit(f'{source} is neither a folder of ClipKaro (clips.json) nor an edit of EditKaro (project.json).')


def _from_clipkaro(project, listed, number, source):
    c = next((c for c in listed.get('clips') or [] if c.get('id') == number), {})
    post = _load(project / 'post.json') or {}
    texts = c.get('post') or {}
    title = (texts.get('youtube') or {}).get('title') or c.get('title') or ''
    L = [f'# About the clip: {c.get("title") or source.stem}', '', f'- **The title it is posted with:** {title or "not written yet"}']
    for key, label in (('why', 'What it is and why it was chosen'), ('hook', 'Its first words'), ('caption', 'Its caption')):
        if c.get(key):
            L.append(f'- **{label}:** {c[key]}')
    if c.get('emphasis'):
        L.append(f'- **The words that matter:** {", ".join(c["emphasis"])}')
    said = _load(project / 'clips' / f'{source.stem}.json') or {}
    if said.get('words'):
        L += ['', '## Everything he says', ' '.join(str(w.get('w', '')) for w in said['words'])]
    clean = project / 'clips' / source.name
    return {'video': str(source), 'clean': str(clean if clean.exists() else source), 'title': title, 'about': '\n'.join(L) + '\n',
            'source': (_load(project / 'project.json') or {}).get('video') or '', 'parts': said.get('parts') or [],
            'name': f'{project.name}-{number:02d}' if number else project.name, **({'posted': post.get('youtube')} if post.get('youtube') else {})}


def _look(img):
    """What code sees on one frame: how sharp the biggest face is, its feeling, its place; without a face the picture itself."""
    h, w = img.shape[:2]
    k = 720 / min(h, w)
    small = cv2.resize(img, (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
    grey = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    f = [f for f in faces(small, least=0.7) if f['box'][3] >= 720 * 0.12]
    if not f:
        lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB).astype(np.float32)
        colour = float(np.hypot(lab[..., 1].std(), lab[..., 2].std()))
        return {'face': False, 'sharp': guards.crisp(grey, np.ones(grey.shape, bool)), 'light': float(grey.std() / 255), 'colour': colour}
    x, y, bw, bh = f[0]['box']
    m = np.zeros(grey.shape, bool)
    m[max(0, int(y)):int(y + bh), max(0, int(x)):int(x + bw)] = True
    g = feeling.guess(img, [v / k for v in f[0]['box']])
    return {'face': True, **moment.look(small, f[0]['points']), 'sharp': guards.crisp(grey, m), 'feeling': g.get('feeling', ''), 'strong': round(1 - g['all'].get('calm', 0), 2) if g else 0.5,
            'height': bh / small.shape[0], 'at': [(x + bw / 2) / small.shape[1], (y + bh / 2) / small.shape[0]], 'points': (f[0]['points'] / k).tolist()}


def mark(s):
    """How good a frame is as a cover, 0 to 1: a blurred one is worth nothing, then the feeling, then how large the face is."""
    if not s['face']:
        return float(np.clip((s['sharp'] - 1.7) / 0.9, 0, 1)) * (0.4 + min(s['light'] / 0.25, 1) * 0.3 + min(s['colour'] / 25, 1) * 0.3)
    return float(np.clip((s['sharp'] - guards.FACE_SOFT + 0.2) / 0.6, 0, 1)) * (0.35 + 0.65 * s['strong']) * (0.6 + 0.4 * min(s['height'] / 0.22, 1)) * s.get('awake', 1) * moment.worth(s)


def _samples(video, most=240):
    """(seconds, frame) all over the video, at most `most` of them."""
    cap = cv2.VideoCapture(str(video))
    fps, n = cap.get(cv2.CAP_PROP_FPS) or 30, int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if n < 1:
        raise SystemExit(f'This is not a video I can open: {video}')
    step = max(1, round(fps / 5), n // most)
    for i in range(n):
        if i % step:
            if step <= 24:
                cap.grab()
            continue
        if step > 24 and i:
            cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, img = cap.read()
        if not ok:
            break
        yield i / fps, img
    cap.release()


def best(video, out, most=12, apart=0.8):
    """The best frames of a video as pictures, a numbered sheet (frames.jpg) and what was measured (frames.json)."""
    out, seen = Path(out), []
    for t, img in _samples(video):
        s = _look(img)
        seen.append({'time': t, **s})
    for s in moment.mid_word(seen):
        s['mark'] = mark(s)
    with_face = [s for s in seen if s['face']]
    if len(with_face) >= max(3, len(seen) * 0.05):
        seen = with_face                                 # there is a face in it: that is what a cover shows
    picked = []
    for s in sorted(seen, key=lambda s: -s['mark']):
        if len(picked) == most:
            break
        if any(abs(s['time'] - p['time']) < apart for p in picked) or s['mark'] <= 0:
            continue
        near = []
        for d in (-0.1, -0.067, -0.033, 0, 0.033, 0.067, 0.1):       # the sharpest of the few frames around it
            try:
                img = frame(video, max(0, s['time'] + d))
            except SystemExit:
                continue
            q = {**_look(img), **({'word': s['word']} if 'word' in s else {})}
            if q['face'] == s['face']:
                near.append((mark(q), max(0, s['time'] + d), img, q))
        if not near:
            continue
        _, t, img, q = max(near, key=lambda r: r[0])
        q['awake'] = _awake(img, q) if q['face'] else 1
        q['hand'] = guards.soft_hand(img, q['points']) if q['face'] else ''
        picked.append({**q, 'time': round(t, 2), 'mark': mark(q), 'img': img})
    if not picked:
        raise SystemExit('No sharp frame found in this video.')
    picked.sort(key=lambda s: -s['mark'])
    tiles, labels, rows = [], [], []
    for n, s in enumerate(picked, 1):
        img = s.pop('img')
        p = out / f'frame-{n:02d}-{s["time"]:.1f}s.png'
        write(p, img)
        origin.mark(p, **{'from': 'owner'})
        tiles.append(img)
        says = moment.words(s)
        labels.append('\n'.join([f'{n} {s.get("feeling", "")} {s["time"]:.1f}s', *(says.split(', ') if says else [])]))
        for k in ('points', 'wide', 'open', 'mouth') + (() if s['hand'] else ('hand',)):
            s.pop(k, None)
        if says:
            s['says'] = says
        rows.append({'n': n, 'file': p.name, **{k: round(v, 2) if isinstance(v, float) else v for k, v in s.items()}})
    h, w = tiles[0].shape[:2]
    write(out / 'frames.jpg', sheet(tiles, 6 if h > w else 3, (216, round(216 * h / w)) if h > w else (640, round(640 * h / w)), labels), 90)
    (out / 'frames.json').write_text(json.dumps(rows, indent=1), encoding='utf-8')
    return rows


def _tell(rows):
    """One line about the eyes, the glasses and the mouth on the sheet."""
    moved = [str(r['n']) for r in rows if r.get('hand') == 'blurred']
    if moved:
        print(f'A hand is blurred by moving in {", ".join(moved)}: end the picture above it, or take another one.')
    seen = [r for r in rows if r.get('eyes') is not None]
    if not seen:
        if rows[0]['face']:
            print('The sheet does not say where his eyes look: the points model of the face mover is not here (docs/installation.md).')
        return
    good = [r['n'] for r in seen if r['eyes'] == 'camera' and round(r['mirror'], 2) < moment.MIRROR and not r.get('word')]
    print(('Eyes to the viewer, clean glasses and no half word: ' + ', '.join(str(n) for n in good) + '.') if good else
          'No frame has all three: eyes to the viewer, clean glasses, no half word. Each one says what it lacks; another stretch of the recording may be better.')


def _awake(img, s):
    """1 with open eyes, 0.3 for a blink (needs the points model that comes with the face mover; without it nobody blinks)."""
    p = feeling.points(img, np.array(s['points'], np.float32))
    return 1 if p is None or feeling.shape_of(p)['eyes_open'] >= 0.16 else 0.3


def _at_source(parts, t):
    """A clip's second as a second of the recording it was cut from."""
    for a, b in parts:
        if t <= b - a:
            return a + t
        t -= b - a
    return None


def wide(folder, number):
    """The moment of a frame in the recording the clip was cut from: the whole picture, not the narrow piece. For a cut-out: in the clip his shoulders end
    at the picture's edge. Returns its path."""
    folder = Path(folder)
    info, row = _load(folder / FILE) or {}, next((r for r in _load(folder / 'frames.json') or [] if r['n'] == number), None)
    if row is None:
        raise SystemExit(f'There is no frame {number} in {folder} (frames.jpg shows the numbers).')
    t = _at_source(info.get('parts') or [], row['time'])
    if t is None or not Path(info.get('source') or '-').is_file():
        raise SystemExit('The recording this clip was cut from is not known, or not there any more: use the frame itself.')
    img, p = frame(info['source'], t), folder / f'frame-{number:02d}-wide.png'
    write(p, img)
    origin.mark(p, **{'from': 'owner'})
    print(f'{p} ({img.shape[1]} x {img.shape[0]}). Now: python run.py guard "{p}", then python run.py cut "{p}"')
    return p


def recipe_of(folder, number):
    """The recipe "best frame": the frame as it is, only a little clearer. Returns its path."""
    folder = Path(folder)
    row = next((r for r in _load(folder / 'frames.json') or [] if r['n'] == number), None)
    if row is None:
        raise SystemExit(f'There is no frame {number} in {folder} (frames.jpg shows the numbers).')
    r = {'shape': 'vertical',
         'layers': [{'kind': 'backdrop', 'picture': row['file'], 'shapes': False, 'spot': None, 'anchor': row.get('at') or [0.5, 0.5]}],
         'finish': {'clarity': 0.10, 'sharpness': 0.10, 'contrast': 1.02, 'shadow_colour': 0, 'dark_corners': 0, 'grain': 0}}
    p = folder / 'best-frame.json'
    p.write_text(json.dumps(r, indent=1), encoding='utf-8')
    return p


def where(info, out=None):
    """The cover's own folder: never the clip's."""
    if out:
        return Path(out)
    if info.get('out'):
        return Path(info['out'])
    return Path(config.settings().get('covers') or config.CACHE / 'covers') / (info.get('name') or Path(info['video']).stem)


def start(source, out=None, number=None, most=12):
    """Step one of a cover: what the clip says, and its best frames."""
    info = clip(source, number)
    folder = where(info, out)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / FILE).write_text(json.dumps({k: v for k, v in info.items() if k not in ('about', 'out')}, indent=1, ensure_ascii=False), encoding='utf-8')
    if info['about']:
        (folder / 'about-the-clip.md').write_text(info['about'], encoding='utf-8')
        print(info['about'])
    if info['clean'] != info['video']:
        print(f'The frames come from the same clip without its captions: {info["clean"]}')
    rows = best(info['clean'], folder, most)
    print(f'{len(rows)} frames in {folder}. LOOK at frames.jpg and choose by number ('
          + ('the strongest first' if rows[0]['face'] else 'no face in this clip: the sharpest and most colourful ones') + ').')
    _tell(rows)
    print(f'The frame itself as the cover: python run.py cover "{folder}" --take <number>. A designed one: recipes/cover-thing-words-face.json (gaming) or '
          'recipes/cover-still-and-face.json (film).')
    return folder
