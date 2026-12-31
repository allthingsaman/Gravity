"""The feeling a thumbnail needs, on a game character's real face. In this order:

1. a real picture that already has it (`faces --game` sorted them by feeling): always better than anything made;
2. else the nearest real picture is MOVED: the same picture bent (brows, eyes, mouth, a small turn of the head), never drawn
   anew. A few strengths are tried; what stays is the strongest one that is still the same person by the number AND does not
   stretch like rubber.
Then the gate (a blind look), then `lift` (it comes out as a head of 512 px), and the join last (`headset`).

Never for a real person: an actor stays a real still, the owner's face stays as he photographed it (`origin.py`).

Rubber (a fresh look at the first trial, 31 Dec 2026: "three of the four shocks look pulled: a dark mouth without teeth, the
chin too long"): so the shocked mouth is the shouting one, with teeth, and a face may only get so much longer than it was."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np

from . import alike, config, feeling, gamefaces, origin
from .pictures import read, write

EYES, MOUTH = [1, 2, 11, 13, 15, 16, 18], [3, 6, 7, 12, 14, 17, 19, 20]       # which of the 21 points move what
STEPS = {'eyes': (1.0, 0.75), 'mouth': (1.2, 1.0, 0.85, 0.7, 0.55)}           # tried parts of the usual strength
WIDE = 0.63             # eyes opened further than this are a doll's
TURN, NOD = 20, 10      # how far a head may be turned (tested: 16 of 18 stayed the same person by both numbers)
HEAD = 1.25             # how much around the face the head's own picture shows (hair, neck, shoulders)


def moves():
    return json.loads((Path(__file__).with_name('feelings.json')).read_text(encoding='utf-8'))


def mix(spec, table, eyes=1.0, mouth=1.0):
    """One movement out of two: eyes and brows from one, mouth and cheeks from the other, each with its own strength."""
    e, m = [np.array(table[spec[k][0]], np.float32).reshape(21, 3) for k in ('eyes', 'mouth')]
    a, b = spec['eyes'][1] * eyes, spec['mouth'][1] * mouth
    v = (e + m) / 2 * min(a, b) * 0.9
    v[EYES], v[MOUTH] = e[EYES] * a, m[MOUTH] * b
    return v


def _python(tool):
    for p in ('venv/Scripts/python.exe', 'venv/bin/python', '.venv/Scripts/python.exe', '.venv/bin/python'):
        if (tool / p).exists():
            return tool / p
    raise SystemExit(f'The face mover in {tool} has no Python of its own (a folder "venv"): docs/installation.md says how it is made.')


def run(picture, wanted, cpu=False):
    """Moves the face as `wanted` says (a list of {'move', 'turn', 'nod'}). Returns the head before, the heads after (512 px)
    and the whole pictures."""
    tool = config.tool('face_mover')
    with tempfile.TemporaryDirectory(prefix='gravity-') as d:
        d = Path(d)
        job = {'tool': str(tool), 'finder': config.face_model(), 'picture': str(Path(picture).resolve()), 'out': str(d), 'cpu': cpu,
               'moves': [dict(m, move=np.asarray(m['move']).reshape(-1).round(5).tolist()) for m in wanted]}
        (d / 'job.json').write_text(json.dumps(job), encoding='utf-8')
        r = subprocess.run([str(_python(tool)), str(Path(__file__).with_name('mover_job.py')), str(d / 'job.json')],
                           capture_output=True, text=True, encoding='utf-8', errors='ignore')
        if not (d / 'done.json').exists():
            said = (r.stderr or r.stdout or '').strip()
            if 'NO FACE' in said:
                raise SystemExit(f'I can find no face in {Path(picture).name}.')
            if 'out of memory' in said.lower():
                raise SystemExit('The graphics card is full. Close what uses it and try again, or add --cpu (about 9 s for each try).')
            raise SystemExit('The face mover stopped: ' + said[-400:])
        n = range(len(wanted))
        return read(d / 'head-before.png'), [read(d / f'head-{i}.png') for i in n], [read(d / f'whole-{i}.png') for i in n]


def measure(before, heads, spec, calm=None):
    """For every try: is it still them, how much longer the face got, how far mouth and eyes are open, what it reads as. `calm`: the
    head to measure the shape against when it was turned too (a turned face is narrower, which is no rubber)."""
    first = alike.steady_print(before)
    p = feeling.points(before if calm is None else calm)
    base = feeling.shape_of(p) if p is not None else None
    out = []
    for h in heads:
        v = alike.steady_print(h)
        r = {'number': alike.number(first, v) if v is not None and first is not None else 0.0}
        g = feeling.guess(h)
        r['reads'] = g.get('feeling')
        r['read'] = sum(g.get('all', {}).get(k, 0) for k in spec.get('reads', [])) if g else None
        p = feeling.points(h) if base else None
        if p is not None:
            s = feeling.shape_of(p)
            r.update(longer=round(s['jaw'] / max(base['jaw'], 1e-6), 2), mouth_open=s['mouth_open'], eyes_open=s['eyes_open'])
        out.append(r)
    return out


def rubber(r, spec):
    """Why this try looks pulled, or ''. Without the points model nothing can be said."""
    if r.get('longer') is None:
        return ''
    if r['longer'] > spec.get('jaw', 1.15):
        return f'the face gets {r["longer"]:.2f} times as long'
    if r['mouth_open'] > spec.get('open', 0.9):
        return 'the mouth is a hole'
    if r['eyes_open'] > WIDE:
        return 'the eyes are a doll\'s'
    return ''


def choose(tries, spec, mark):
    """The strongest try that is still them and does not look like rubber; else None. `tries`: each with 'eyes', 'mouth' (parts of the
    usual strength) and what `measure` said."""
    good = [r for r in tries if r['number'] >= mark and not rubber(r, spec)]
    return max(good, key=lambda r: (r['mouth'] * 2 + r['eyes'], r['number']), default=None)


def _sheet(path, before, tries, heads, chosen):
    tiles = []
    for img, words, colour in [(before, 'as it was', (255, 255, 255))] + [
            (h, f'{i + 1}: {t["number"]:.2f} ' + ('TAKEN' if t is chosen else t['why'] or 'weaker'),
             (120, 230, 120) if t is chosen else (0, 215, 255) if t['why'] else (200, 200, 200)) for i, (h, t) in enumerate(zip(heads, tries))]:
        t = np.full((330, 300, 3), 24, np.uint8)
        t[:300] = cv2.resize(img, (300, 300), interpolation=cv2.INTER_AREA)
        cv2.putText(t, words[:40], (5, 320), cv2.FONT_HERSHEY_SIMPLEX, 0.42, colour, 1, cv2.LINE_AA)
        tiles.append(t)
    while len(tiles) % 6:
        tiles.append(np.full_like(tiles[0], 24))
    write(path, np.vstack([np.hstack(tiles[i:i + 6]) for i in range(0, len(tiles), 6)]), 88)


def move(picture, wanted, out, turn=0, nod=0, strength=None, real=(), game_character=False, cpu=False, say=print):
    """Gives the face in `picture` a feeling ('shock', 'anger', 'grin', 'laugh', 'fear', or 'calm' = only turned). `strength`: one
    strength of the mouth and eyes instead of the ladder. Saves `out` (the whole picture) and `<out>-head.png` (512 px, for `lift`)."""
    d = moves()
    if wanted != 'calm' and wanted not in d['feelings']:
        raise SystemExit(f'I can move a face to: {", ".join(d["feelings"])}; or "calm" with --turn and --nod to only turn the head.')
    if abs(turn) > TURN or abs(nod) > NOD:
        raise SystemExit(f'A head can be turned by {TURN} degrees and nodded by {NOD}, not more: beyond that the face is guessed.')
    origin.face_may_change(picture, game_character)
    spec = d['feelings'].get(wanted) or {'reads': [], 'jaw': 9, 'open': 9}           # only turned: nothing can stretch
    steps = [(0, 0)] if wanted == 'calm' else [(strength, strength)] if strength else [(e, m) for m in STEPS['mouth'] for e in STEPS['eyes']]
    zero = np.zeros((21, 3), np.float32)
    jobs = [{'move': zero if wanted == 'calm' else mix(spec, d['movements'], e, m), 'turn': turn, 'nod': nod} for e, m in steps]
    turned = bool(turn or nod) and wanted != 'calm'
    before, heads, wholes = run(picture, ([{'move': zero, 'turn': turn, 'nod': nod}] if turned else []) + jobs, cpu)
    calm = heads.pop(0) if turned else None
    if turned:
        wholes.pop(0)
    tries = measure(before, heads, spec, calm)
    prints = [v for v in (alike.steady_print(read(p)) for p in list(real) + [picture]) if v is not None]
    mark = alike.pass_mark(prints)
    for t, (e, m) in zip(tries, steps):
        t.update(eyes=e, mouth=m, why='another person' if t['number'] < mark else rubber(t, spec))
    best = choose(tries, spec, mark)
    out = Path(out)
    _sheet(out.with_name(out.stem + '-tries.jpg'), before, tries, heads, best)
    if best is None:
        say(f'No strength passed (the mark is {mark:.2f}): look at {out.stem}-tries.jpg. Take a real picture with the feeling '
            '(faces --game), or a clearer one to start from.')
        return None
    i = tries.index(best)
    write(out, wholes[i])
    head = write(out.with_name(out.stem + '-head.png'), heads[i])
    for p in (out, head):
        origin.made(p, picture, f'moved: {wanted}')
    read_as = f', reads as {best["reads"]}' if best['reads'] else ''
    say(f'{out}: moved to {wanted}, {best["number"]:.2f} to the picture it was made from (the mark: {mark:.2f}){read_as}. '
        f'All tries: {out.stem}-tries.jpg. The head for `lift` and `headset`: {head.name}')
    if best['read'] is not None and best['read'] < 0.4 and wanted != 'calm':
        say(f'  LOOK: code does not see {wanted} in it. Is it clear at phone size?')
    if wanted == 'fear':
        say('  Fear alone reads as shock (a fresh look, 31 Dec 2026): it needs a hand, the light or the scene to say it.')
    return {'out': str(out), 'head': str(head), 'try': best, 'mark': mark}


def feel(wanted, out, picture=None, game=None, who=None, force=False, say=print, **more):
    """A real picture with the feeling when the character has one; else the nearest one is moved."""
    if picture is None:
        if not (game and who):
            raise SystemExit('Name a picture, or the character: --game "<game>" --who "<character>"')
        only_turn = wanted == 'calm' and bool(more.get('turn') or more.get('nod'))
        folder, hits, rows = gamefaces.with_feeling(game, who, 'grin' if wanted == 'laugh' else wanted)
        if wanted == 'shock':
            hits = [r for r in hits if r.get('mouth_open', 1) >= 0.2]          # a shut mouth is no shock
        if hits and not force and not only_turn:
            r = hits[0]
            out = Path(out).with_suffix(Path(r['file']).suffix)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(folder / r['file'], out)
            head = write(out.with_name(out.stem + '-head.png'), alike.around(read(out), r['face'], HEAD))
            for p in (out, head):
                origin.made(p, folder / r['file'], 'copied')
            say(f'{out}: a real picture of {who} that has {wanted} already (number {r["n"]}, code is {r["sure"]:.0%} sure, the face is '
                f'{r["face"][2]} px wide). LOOK at it: does it fit the idea? If not, --move makes the feeling on the nearest calm one.')
            return {'out': str(out), 'head': str(head), 'real': r['n']}
        if not rows:
            raise SystemExit(f'No official pictures of {who} yet, or none marked "playing": python run.py faces --game "{game}" "{who}"')
        r = nearest(rows)
        picture = folder / r['file']
        more['real'] = more.get('real') or gamefaces.guides(game, who)
        say(('Turning the head' if only_turn else 'Moving, as asked' if hits else f'No real picture of {who} has {wanted} clearly')
            + f': the one to start from is number {r["n"]} ({r["face"][2]} px).')
    elif game and who:
        more['real'] = more.get('real') or gamefaces.guides(game, who)
    if not config.settings().get('move_faces', True):
        raise SystemExit('Moving faces is switched off (settings "move_faces"): take a real picture, or turn it on.')
    return move(picture, wanted, out, say=say, **more)


def nearest(rows):
    """The best picture to start from: a big, sharp, clear face that looks at the camera, with a shut mouth."""
    def worth(r):
        straight = {'straight': 1.0}.get(r.get('looks'), 0.8)
        return min(r['face'][2], 300) / 300 * (r.get('close') or 0.5) * straight * (0.7 if (r.get('mouth_open') or 0) > 0.2 else 1)
    return max(rows, key=worth)
