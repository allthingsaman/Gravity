"""Finishing a thumbnail by hand: what the page (page.py) can do to a recipe, step by step, with undo. The recipe stays what it always was, a small text; every
step changes a place, a size, a word or an order in it, and the real builder (compose.py) makes the picture again, small. So what he sees is what he gets.

  - A light that lies on a piece (its face made clearer, a lamp taken out) goes with it when the piece moves, grows, turns round or is hidden.
  - What he does is never put right by a rule. The page only says it: "the words touch the hair".
  - A real face is moved, sized, mirrored, made lighter or darker, and nothing else.
  - His version is saved beside the first one: <name>-by-hand.json, and its picture. The first one is never written."""
import base64
import copy
import json
import re
import threading
from pathlib import Path
from types import SimpleNamespace

import cv2
import numpy as np
from PIL import Image

from . import air, check, compose, config, glow, guards, one, shape, shelf, words
from .pictures import faces

HAND = '-by-hand'
KEPT = 200                                          # steps back
PIECES = ('picture', 'person', 'strip')
SMALL_LIGHT = 0.03                                  # a shade or a coloured light smaller than this part of the picture belongs to the piece under it
SECONDS = ([255, 214, 0], [226, 32, 32], [255, 255, 255], [70, 205, 95], [16, 16, 16])


class Cannot(Exception):
    """Something that does not go, said in plain words."""


# ---- the files

def first_of(path):
    """The recipe as it was first: his own version belongs to it."""
    p = Path(path)
    m = re.fullmatch(rf'(.+){HAND}(-\d+)?', p.stem)
    return p.with_name(m.group(1) + p.suffix) if m and p.with_name(m.group(1) + p.suffix).exists() else p


def hand_of(path):
    return path.with_name(path.stem + HAND + path.suffix)


def load(path):
    """A recipe, or None when the file is something else."""
    try:
        r = json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    return r if isinstance(r, dict) and isinstance(r.get('layers'), list) else None


def recipes(folder):
    """The recipes of a folder, the one touched last first; his own versions count for the one they come from."""
    found = {}
    for p in Path(folder).glob('*.json'):
        if load(p) is not None:
            f = first_of(p)
            found[f] = max(found.get(f, 0), p.stat().st_mtime)
    return sorted(found, key=lambda p: -found[p])


def find(where):
    """What he named, as a recipe: the recipe itself, the folder of a thumbnail, or a project of EditKaro."""
    p = Path(where)
    if p.is_dir():
        for folder in (p, p / 'final' / 'thumbnail'):
            if folder.is_dir() and recipes(folder):
                return recipes(folder)[0].resolve()
        raise SystemExit(f'There is no recipe in {p}. A recipe is the small text file a thumbnail was built from (docs/recipes.md).')
    if not p.exists():
        raise SystemExit(f'{p} is not there.')
    if load(p) is None:
        raise SystemExit(f'{p.name} is not a recipe. Give the recipe (a .json with "layers") or its folder.')
    return first_of(p).resolve()


def clean(recipe):
    """The recipe without the page's own notes (keys with _)."""
    if isinstance(recipe, dict):
        return {k: clean(v) for k, v in recipe.items() if not k.startswith('_')}
    return [clean(v) for v in recipe] if isinstance(recipe, list) else recipe


def named(recipe):
    """A copy in which every piece has a name of its own, which stays when the order changes."""
    r = copy.deepcopy(recipe)
    for n, L in enumerate(r.get('layers') or []):
        L['_id'] = f'p{n}'
        for k, s in enumerate(L.get('strips') or []):
            s.update(_id=f'p{n}.{k}', _light=s.get('brightness', L.get('brightness', 1.0)))
        if L.get('kind') in ('picture', 'person') and L.get('cutout'):
            L['_glow'] = L.get('glow')
        L['_light'] = L.get(_bright(L), {'person': 1.04}.get(L.get('kind'), 0.20 if _bright(L) == 'level' else 1.0))
    for n, w in enumerate(r.get('words') or []):
        w['_id'] = f'w{n}'
    return r


def _bright(L):
    """The key that says how bright a layer is."""
    return 'level' if L.get('kind') == 'backdrop' and not L.get('colour') and (L.get('shapes', True) or not L.get('picture')) else 'brightness'


def _r(v):
    return round(float(v), 4)


def _number(m, key, low, high):
    v = m.get(key)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not np.isfinite(v):
        raise Cannot('That was not a number.')
    return float(np.clip(v, low, high))


def jpg(img, quality=90):
    return cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, quality, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])[1].tobytes()


def as_link(img, quality=90):
    return 'data:image/jpeg;base64,' + base64.b64encode(jpg(img, quality)).decode()


# ---- one recipe on the table

class Desk:
    def __init__(self, path):
        self.file, self.lock, self.saving = first_of(path), threading.RLock(), threading.Lock()
        self.folder, self.hand, self.shelf = self.file.parent, hand_of(self.file), shelf.Shelf()
        self.turn, self.before_hand, self.saved = 0, self.hand.exists(), None
        self.open()

    def open(self):
        self.first = load(self.file)
        self.read_at = self._stamps()
        self.recipe = named((load(self.hand) if self.hand.exists() else None) or self.first)
        self.past, self.future, self.hold, self.geo = [], [], None, {}
        self.kept = clean(self.recipe)
        self.W, self.H = shape.size(self.recipe, config.settings()['size'])
        self.tall = shape.tall(self.W, self.H)
        self.quick, self.fine = (360, 720) if self.tall else (640, 1280)
        self._build(self.recipe, True)
        self._tie()

    def _stamps(self):
        return [p.stat().st_mtime_ns if p.exists() else 0 for p in (self.file, self.hand)]

    def again(self):
        """Opened once more: when somebody changed the files meanwhile and nothing here waits to be saved, they are read anew."""
        with self.lock:
            if self._stamps() != self.read_at and not self.changed():
                self.open()

    def changed(self):
        return clean(self.recipe) != self.kept

    # ---- pieces

    def every(self, recipe=None):
        """All pieces from the back to the front: (its dict, what it is, the layer it is in)."""
        r = recipe or self.recipe
        for L in r.get('layers') or []:
            if L.get('kind') == 'strips':
                for s in L.get('strips') or []:
                    yield s, 'strip', L
            elif L.get('kind') in ('backdrop', 'picture', 'person'):
                yield L, L['kind'], L
        for w in r.get('words') or []:
            yield w, 'words', None

    def piece(self, m):
        for p in self.every():
            if p[0]['_id'] == m.get('piece'):
                return p
        raise Cannot('Choose a piece first.')

    def _tied(self, L):
        return [q for q in self.recipe['layers'] if q.get('_with') == L['_id']]

    def _tie(self):
        """Which light (or print) lies on which piece."""
        under = []
        for L in self.recipe.get('layers') or []:
            if L['kind'] in ('light', 'print'):
                spots = L.get('corners') or [L.get('at')]
                if not spots or spots[0] is None:
                    continue
                x, y = np.mean(spots, 0)
                size = L.get('size') or [0, 0]
                own = L['kind'] == 'print' or L.get('mode', 'dodge') in ('away', 'lift', 'dodge') or size[0] * size[1] < SMALL_LIGHT
                if own and 0 <= x <= 1 and 0 <= y <= 1:
                    for q in reversed(under):
                        a = self.geo.get(q['_id'], {}).get('mask')
                        if a is not None and a[min(a.shape[0] - 1, int(y * a.shape[0])), min(a.shape[1] - 1, int(x * a.shape[1]))] > 0.5:
                            L['_with'] = q['_id']
                            break
            under += (L.get('strips') or []) if L['kind'] == 'strips' else [L] if L['kind'] in PIECES else []

    # ---- building

    def _build(self, recipe, quick, guard=False, still=None):
        """The picture (blue, green, red), what was measured, and where every piece lies (kept in self.geo)."""
        shapes = []
        img, facts = compose.build(recipe, self.folder, guard=guard, wide=self.quick if quick else self.fine, shelf=self.shelf, quick=quick, still=still, shapes=shapes)
        img = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)
        H, W = img.shape[:2]
        if quick:
            self.geo = self._places(recipe, shapes, facts, W, H)
        else:
            bare = compose.build(recipe, self.folder, with_words=False, guard=guard, wide=self.fine, shelf=self.shelf, still=still)[0]
            facts['ends'] = self._ends(shapes, cv2.cvtColor(np.asarray(bare), cv2.COLOR_RGB2BGR))
        return img, facts

    def _places(self, recipe, shapes, facts, W, H):
        geo = {s['layer']['_id']: {'mask': s['shape'], 'edges': [s['edges'][0] / W, s['edges'][1] / H, s['edges'][2] / W, s['edges'][3] / H],
                                   **({'cell': [s['cell'][0] / W, s['cell'][1] / H, s['cell'][2] / W, s['cell'][3] / H]} if s.get('cell') else {})} for s in shapes}
        for s, seen in zip(shapes, guards._seen(shapes)):
            geo[s['layer']['_id']]['covered'] = float(seen.sum()) < 0.04 * float(s['shape'].sum()) if s['shape'].any() else True
        for w, p in zip([w for w in recipe.get('words') or [] if not w.get('hide')], facts.get('words') or []):
            x, y, bw, bh = p['box']
            geo[w['_id']] = {'box': [x / W, y / H, (x + bw) / W, (y + bh) / H], 'letters': p['letters'] / min(W, H), 'smaller': 'wanted' in p}
        return geo

    @staticmethod
    def _ends(shapes, bare):
        """Bodies that end in a straight line, or in streaks, inside the frame, as the guards see them."""
        F, out = SimpleNamespace(H=bare.shape[0], W=bare.shape[1]), []
        for s, seen in zip(shapes, guards._seen(shapes)):
            if not s.get('held'):
                L = s['layer']
                out += [f for f in guards._ends(F, s, seen, bare, Desk.name(L, L['kind'])) if f['how'] == 'stop']
        return [line for _, line in plain_findings(out)]

    def _pivot(self, L, kind):
        """The point that stays where it is when a piece grows or turns round."""
        g = self.geo.get(L['_id'], {})
        if kind == 'words':
            b = g.get('box') or [*L['at'], *L['at']]
            return [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2]
        if kind == 'strip':
            c, at = g.get('cell') or [0, 0, 1, 1], L.get('at') or (0.5, 0.45)
            return [c[0] + (c[2] - c[0]) * at[0], c[1] + (c[3] - c[1]) * at[1]]
        at = list(L.get('at') or [0.5, 0.5])
        if L.get('align') in ('left', 'right') and g:
            at[0] = g['edges'][0] + (L.get('anchor') or [0.5, 0.5])[0] * (g['edges'][2] - g['edges'][0])
        return at

    def _outline(self, g):
        """The edge of a piece as corners (parts of the frame), and the box around what is there."""
        m = (g['mask'] > 0.35).astype(np.uint8)
        h, w = m.shape
        if not m.any():
            return [], None
        ys, xs = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0))
        found = cv2.findContours(cv2.copyMakeBorder(m, 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
        found = sorted((c for c in found if cv2.contourArea(c) > 30), key=lambda c: -cv2.contourArea(c))[:4]
        lines = [[[_r((x - 1) / (w - 1)), _r((y - 1) / (h - 1))] for x, y in cv2.approxPolyDP(c, 1.0, True)[:, 0]] for c in found]
        return lines, [_r(xs[0] / w), _r(ys[0] / h), _r((xs[-1] + 1) / w), _r((ys[-1] + 1) / h)]

    def pieces(self):
        """What the page has to know about every piece."""
        out = []
        for L, kind, _ in self.every():
            g = self.geo.get(L['_id'])
            p = {'id': L['_id'], 'kind': kind, 'name': self.name(L, kind), 'hidden': bool(L.get('hide')), 'pivot': [_r(v) for v in self._pivot(L, kind)]}
            if kind == 'words':
                p.update(text=words.plain(L['text']), words=[[w, two] for w, two in _flags(L['text'])], colour=list(L.get('second') or words.SECOND[L.get('style', 'yellow-bar')]))
                if g and not L.get('hide'):
                    b = [_r(v) for v in g['box']]
                    p.update(box=b, lines=[[[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]]])
            else:
                p['light'] = _r(L.get(_bright(L), L['_light']) / (L['_light'] or 1))
                if '_glow' in L:
                    p['glow'] = _r((glow.wanted(L) or {}).get('strength', 0))
                if kind != 'backdrop' and g and not L.get('hide'):
                    p['lines'], p['box'] = self._outline(g)
                    p['covered'] = g['covered']
            out.append(p)
        return out

    @staticmethod
    def name(L, kind):
        if kind == 'words':
            return words.plain(L['text'])
        if kind == 'backdrop':
            return 'the background'
        who = L.get('who') or ('you' if kind == 'person' else re.sub(r'[-_]+', ' ', re.sub(r'(-cut|-big)+$', '', Path(L['picture']).stem)))
        return 'you' if who == 'the owner' else who

    def state(self, img=None, **more):
        out = {'pieces': self.pieces(), 'undo': len(self.past), 'redo': len(self.future), 'changed': self.changed(), 'hand': self.hand.exists(),
               'first': clean(self.recipe) != self.first, 'turn': self.turn, **more}
        if img is not None:
            out.update(picture=as_link(img, 88), phone=as_link(self._phone(img), 92))
        return out

    def _phone(self, img):
        """As large as the check shows it among other channels' pictures."""
        if self.tall:
            top, bottom = shape.kept(img.shape[1], img.shape[0], '3:4')
            return cv2.resize(img[round(top):round(bottom)], (check.GRID, round(check.GRID * shape.CUTS['3:4'])), interpolation=cv2.INTER_AREA)
        return cv2.resize(img, (320, 180), interpolation=cv2.INTER_AREA)

    def show(self):
        """The picture as it is now, small and at once."""
        with self.lock:
            return self.state(self._build(self.recipe, True)[0])

    def look(self):
        """The same picture larger, with the small notes; None when he changed something meanwhile."""
        with self.lock:
            turn, recipe = self.turn, copy.deepcopy(self.recipe)
        try:
            img, facts = self._build(recipe, False, 'air', lambda: self.turn == turn)
        except compose.Stopped:
            return None
        out = {'turn': turn, 'picture': as_link(img, 92), 'phone': as_link(self._phone(img), 94), 'notes': self.notes(recipe, img, facts)}
        if self.tall:
            for name, wide in (('3:4', 150), ('4:5', 150), ('1:1', 150)):
                top, bottom = shape.kept(img.shape[1], img.shape[0], name)
                cut = img[round(top):round(bottom)]
                out.setdefault('cuts', []).append([name, as_link(cv2.resize(cut, (wide, round(wide * shape.CUTS[name])), interpolation=cv2.INTER_AREA), 94)])
        return out

    # ---- what the page says, small

    def notes(self, recipe, img, facts):
        """What a designer would mention, in a few words. Never an order: it is his picture."""
        H, W = img.shape[:2]
        out, placed, a = [], facts.get('words') or [], facts.get('air') or {}
        you = lambda who: 'you' if who == 'the owner' else who
        near = min(a.get('words') or [], key=lambda q: q['dots'], default=None)
        if near and near['dots'] < air.WORDS:
            touch = near['dots'] < 4
            who = dict.fromkeys(you(q['who']) for q in a['words'] if q['text'] == near['text'] and q['dots'] < (4 if touch else air.WORDS))
            out.append(f'The words "{near["text"]}" {"touch" if touch else "stand very close to"} the head ({" and ".join(who)}).')
        for q in a.get('heads') or []:
            if q['covered'] > air.COVERED:
                out.append(f'{you(q["over"]).capitalize()}: covers a part of the face behind ({you(q["face"])}).')
        out += facts.get('ends') or []
        for w in placed:
            x, y, bw, bh = w['box']
            if x < -W * 0.005 or y < -H * 0.005 or x + bw > W * 1.005 or y + bh > H * 1.005:
                out.append(f'The words "{w["text"]}" run out of the picture.')
            elif self.tall and shape.cut_by(w['box'], W, H):
                out.append(f'The words "{w["text"]}" are cut at {" and ".join(shape.cut_by(w["box"], W, H))}.')
            if w['letters'] * (check.GRID if self.tall else 320) / W < 12:
                out.append(f'The words "{w["text"]}" are too small to read on a phone.')
        found = faces(img, least=0.6)
        if not self.tall:                                       # YouTube puts the video's length there
            cw, ch = W * 215 / 1280, H * 100 / 720
            hit = any(w['box'][0] + w['box'][2] > W - cw and w['box'][1] + w['box'][3] > H - ch for w in placed)
            hit = 'The words' if hit else 'A face' if any(f['box'][0] + f['box'][2] > W - cw * 0.6 and f['box'][1] + f['box'][3] > H - ch * 0.6 for f in found) else ''
            if hit:
                out.append(f'{hit} will lie under the video\'s length (bottom right corner).')
        elif found and shape.cut_by(found[0]['box'], W, H):
            out.append(f'The main face is cut at {" and ".join(shape.cut_by(found[0]["box"], W, H))}.')
        for w in recipe.get('words') or []:
            lost = '' if w.get('hide') else words.unknown(words.plain(w['text']), w.get('font') or recipe.get('font'))
            if lost:
                out.append(f'This letter style does not have: {lost}')
        return list(dict.fromkeys(out))

    # ---- the steps

    def do(self, m):
        """One step from the page. Steps with the same "hold" (one drag, one burst of keys) are one step for undo; each says the whole way since its start."""
        with self.lock:
            self.turn += 1
            what, now, places, added = m.get('do'), self.recipe, self.geo, False
            try:
                if what in ('undo', 'redo'):
                    from_, to = (self.past, self.future) if what == 'undo' else (self.future, self.past)
                    if not from_:
                        raise Cannot('Nothing to undo.' if what == 'undo' else 'Nothing to do again.')
                    to.append((self.recipe, self.geo))
                    self.recipe, self.geo = from_.pop()
                    self.hold = None
                elif what in STEPS:
                    hold = m.get('hold') if isinstance(m.get('hold'), str) else None
                    if not (hold and hold == self.hold and self.past):
                        self.past = (self.past + [(self.recipe, self.geo)])[-KEPT:]
                        added = True
                    self.recipe, self.geo = copy.deepcopy(self.past[-1][0]), self.past[-1][1]
                    STEPS[what](self, m)
                    self.hold = hold
                    if added and self.recipe == now:
                        self.past.pop()
                        added = False
                        self.hold = None
                    elif added:
                        self.future = []
                else:
                    raise Cannot('I do not know that step.')
                img = self._build(self.recipe, True)[0]
            except (Cannot, SystemExit, ArithmeticError, ValueError, KeyError, IndexError, TypeError, cv2.error) as x:
                self.recipe, self.geo = now, places
                if added:
                    self.past.pop()
                    self.hold = None
                return self.state(cannot=self._plain(x))
            return self.state(img)

    @staticmethod
    def _plain(x):
        if 'outside the frame' in str(x):
            return 'Further out it would be gone. The key H hides it.'
        if 'needs two or more' in str(x):
            return 'A row of strips needs at least two pictures.'
        return str(x) if isinstance(x, (Cannot, SystemExit)) else 'That did not work, so I left it as it was.'

    def _move(self, m):
        L, kind, _ = self.piece(m)
        dx, dy = _number(m, 'dx', -3, 3), _number(m, 'dy', -3, 3)
        if kind == 'backdrop':
            raise Cannot('The background stays where it is.')
        if kind == 'strip':
            dx, dy = self._slide(L, dx, dy)
        else:
            x, y = self._pivot(L, kind) if kind != 'words' else L['at']
            L.pop('align', None) if kind == 'picture' else None
            L['at'] = [_r(np.clip(x + dx, -0.6, 1.6)), _r(np.clip(y + dy, -0.9, 1.9))]
            dx, dy = L['at'][0] - x, L['at'][1] - y
        self._along(L, lambda x, y: (x + dx, y + dy), 1)

    def _slide(self, s, dx, dy, times=1.0):
        """A strip's photo inside its strip: it always fills it. Returns how far it really went."""
        g = self.geo[s['_id']]
        c, e, at = g['cell'], g['edges'], s.get('at') or (0.5, 0.45)
        anchor, went = [], []
        for k, d in ((0, dx), (1, dy)):
            long = e[k + 2] - e[k]
            start = float(np.clip(e[k] + d, c[k + 2] - long, c[k]))
            anchor.append(_r((c[k] + (c[k + 2] - c[k]) * at[k] - start) / long))
            went.append(start - e[k])
        s['anchor'] = anchor
        return went

    def _along(self, L, where, times, turned=False):
        """The lights and prints on a piece go with it."""
        for q in self._tied(L):
            if q.get('corners'):
                q['corners'] = [[_r(v) for v in where(*c)] for c in q['corners']]
                if turned:                               # the letters still have to be read
                    a, b, c, d = q['corners']
                    q['corners'] = [b, a, d, c]
            elif q.get('at'):
                q['at'] = [_r(v) for v in where(*q['at'])]
                q['size'] = [_r(v * times) for v in q['size']]

    def _size(self, m):
        L, kind, _ = self.piece(m)
        t = _number(m, 'times', 0.02, 50)
        px, py = self._pivot(L, kind)
        if kind == 'backdrop':
            raise Cannot('The background fills the picture already.')
        if kind == 'strip':
            self._slide(L, 0, 0)
            old = max(1.0, float(L.get('size', 1)))
            L['size'] = _r(np.clip(old * t, 1, 8))
            t = L['size'] / old
        elif kind == 'person':
            old = L.get('eye_distance', 0.100)
            L['eye_distance'] = _r(np.clip(old * t, 0.01, 0.6))
            t = L['eye_distance'] / old
        elif kind == 'picture':
            key = 'width' if L.get('width') else 'height'
            old = L.get(key, 1.0)
            L[key] = _r(np.clip(old * t, 0.03, 9))
            t = L[key] / old
            L['at'] = [_r(px), _r(py)]
            L.pop('align', None)
        else:
            g = self.geo.get(L['_id']) or {}
            old = g['letters'] if g.get('smaller') else L.get('size', 0.12)          # a line that was made to fit grows from what is seen
            L['size'] = _r(np.clip(old * t, 0.02, 0.9))
            t = L['size'] / old
            if isinstance(L.get('fit'), (int, float)) and not isinstance(L['fit'], bool):
                L['fit'] = _r(L['fit'] * t)
            elif isinstance(L.get('fit'), list):
                L['fit'] = [_r(v * t) for v in L['fit']]
            L['at'] = [_r(px + (L['at'][0] - px) * t), _r(py + (L['at'][1] - py) * t)]
            return
        self._along(L, lambda x, y: (px + (x - px) * t, py + (y - py) * t), t)

    def _mirror(self, m):
        L, kind, _ = self.piece(m)
        if kind == 'words':
            raise Cannot('Words are not mirrored: nobody could read them.')
        px, _ = self._pivot(L, kind)
        if kind == 'strip':
            self._slide(L, 0, 0)
        L['mirror'] = not L.get('mirror')
        if not L['mirror']:
            del L['mirror']
        if L.get('anchor'):
            L['anchor'] = [_r(1 - L['anchor'][0]), L['anchor'][1]]
        a, b = L.pop('fade_left', None), L.pop('fade_right', None)
        L.update({k: v for k, v in (('fade_left', b), ('fade_right', a)) if v is not None})
        self._along(L, lambda x, y: (2 * px - x, y), 1, True)

    def _light(self, m):
        L, kind, _ = self.piece(m)
        if kind == 'words':
            raise Cannot('Words have no light.')
        L[_bright(L)] = _r(L['_light'] * _number(m, 'times', 0.3, 3))

    def _glow(self, m):
        """The light around a figure of a graphic cover: 0 = none. Its colour is the ground's, or the one the recipe names."""
        L, _, _ = self.piece(m)
        much, was = _number(m, 'much', 0, glow.MOST), L.get('_glow')
        if '_glow' not in L:
            raise Cannot('Only somebody who is cut out can have a glow.')
        if isinstance(L.get('glow'), list):
            raise Cannot('This piece has a light of its own already (a glowing eye or a lamp).')
        on = one.parts(self.recipe)
        if much and (on.get('light') or on.get('finish')):
            raise Cannot('This picture is made to look like one photo. A light all around somebody would look like a sticker in it, so there is no glow here.')
        if was is None and much < 0.02:
            L.pop('glow', None)
        elif was is not None and abs(much - (glow.wanted({'glow': was}) or {}).get('strength', 0)) < 0.005:
            L['glow'] = copy.deepcopy(was)
        else:
            L['glow'] = {'colour': 'ground', **(was if isinstance(was, dict) else {}), 'strength': round(much, 2)}

    def _order(self, m):
        L, kind, parent = self.piece(m)
        up = _number(m, 'way', -1, 1) > 0
        ends = Cannot('It is in front already.' if up else 'It is at the back already.')
        if kind == 'backdrop':
            raise Cannot('The background stays at the back.')
        if kind in ('words', 'strip'):
            row = self.recipe['words'] if kind == 'words' else parent['strips']
            n = next(i for i, q in enumerate(row) if q is L)
            k = n + (1 if up else -1)
            if not 0 <= k < len(row):
                raise ends if kind == 'words' else Cannot('It is at the end of the row already.')
            row[n], row[k] = row[k], row[n]
            return
        layers = self.recipe['layers']
        at = next(i for i, q in enumerate(layers) if q is L)
        block = [q for q in layers if q is L or q.get('_with') == L['_id']]
        rest = [q for q in layers if not any(q is b for b in block)]
        solid = lambda q: q['kind'] in ('picture', 'person', 'strips')
        near = [q for q in (layers[at + 1:] if up else layers[:at][::-1]) if solid(q)]
        if not near:
            raise ends
        ids = {near[0]['_id'], *(s['_id'] for s in near[0].get('strips') or [])}
        spots = [i for i, q in enumerate(rest) if q is near[0] or q.get('_with') in ids]
        i = max(spots) + 1 if up else min(spots)
        self.recipe['layers'] = rest[:i] + block + rest[i:]

    def _hide(self, m):
        L, _, _ = self.piece(m)
        if L.pop('hide', None):
            for q in self._tied(L):
                if q.pop('_hid', None):
                    q.pop('hide', None)
            return
        L['hide'] = True
        for q in self._tied(L):
            if not q.get('hide'):
                q.update(hide=True, _hid=True)

    def _words(self, m, need=True):
        L, kind, _ = self.piece(m)
        if kind != 'words':
            raise Cannot('Choose a line of words first.')
        return L

    def _text(self, m):
        w, text = self._words(m), re.sub(r'\s+', ' ', str(m.get('text') or '').replace('*', '')).strip()[:80]
        if not text:                                     # an empty line is a hidden one
            w['hide'] = True
            return
        w.pop('hide', None)
        old = _flags(w['text'])
        w['text'] = _starred([(t, n < len(old) and old[n][1]) for n, t in enumerate(text.split(' '))])
        if not w.get('fit') and not self.tall:           # longer than the picture is wide: smaller, so nothing is lost
            size = int(min(self.W, self.H) * w.get('size', 0.12))
            box = words._box(w['text'], size, w.get('style', 'yellow-bar'), w.get('font') or self.recipe.get('font') or config.settings().get('font'), min(self.W, self.H), None, 0.25)
            if box.size[0] * 4 > self.W * (1 - words.ROOM) - w['at'][0] * self.W and w.get('align') != 'middle':
                w['fit'] = True

    def _colour(self, m):
        w = self._words(m)
        line = _flags(w['text'])
        if 'word' in m:
            n = int(_number(m, 'word', 0, 99))
            if n >= len(line):
                raise Cannot('That word is not there any more.')
            line[n] = (line[n][0], not line[n][1])
            w['text'] = _starred(line)
        if m.get('colour') is not None:
            if m['colour'] not in SECONDS:
                raise Cannot('That colour is not on the page.')
            w['second'] = list(m['colour'])

    def _add(self, m):
        old = self.recipe.setdefault('words', [])
        n = 1 + max([int(w['_id'][1:]) for w in old] or [-1])
        like = {k: copy.deepcopy(old[0][k]) for k in ('style', 'font', 'tilt', 'second') if k in old[0]} if old else {'style': 'outline' if self.tall else 'yellow-bar'}
        old.append({'text': 'NEW WORDS', **like, 'size': 0.13, '_id': f'w{n}', **({'align': 'middle', 'at': [0.5, 0.30]} if self.tall else {'at': [0.04, 0.07]})})

    def _first(self, m):
        self.recipe = named(self.first)
        self.geo = {}
        self._build(self.recipe, True)
        self._tie()

    # ---- saving

    def save(self):
        """His version beside the first one, built at its full size and looked at by the guards. They only tell."""
        with self.saving:
            with self.lock:
                recipe = clean(self.recipe)
            if self.before_hand and self.hand.exists() and load(self.hand) != recipe:         # his version of another day stays too
                n = 1
                while (old := self.hand.with_name(f'{self.hand.stem}-{n}{self.hand.suffix}')).exists():
                    n += 1
                self.hand.replace(old)
            self.before_hand = False
            self.hand.write_text(json.dumps(recipe, indent=1, ensure_ascii=False), encoding='utf-8')
            img, facts = compose.build(recipe, self.folder, guard=True)
            out = self.folder / f'{"cover" if recipe.get("shape") == "vertical" else "thumbnail"}-{self.hand.stem}.jpg'
            img.save(out, quality=93, subsampling=0)
            out.with_suffix('.facts.json').write_text(json.dumps(facts, indent=1), encoding='utf-8')
            with self.lock:
                self.kept, self.saved, self.read_at = recipe, out, self._stamps()
            return {'file': str(out), 'recipe': self.hand.name, 'size': list(img.size), 'first': self.file.name, 'found': plain_findings(facts['guards']), 'changed': self.changed()}


TOWARDS = {'bottom': 'down', 'left': 'to the left', 'right': 'to the right'}
STEPS = {'move': Desk._move, 'size': Desk._size, 'mirror': Desk._mirror, 'light': Desk._light, 'glow': Desk._glow, 'order': Desk._order, 'hide': Desk._hide, 'text': Desk._text,
         'colour': Desk._colour, 'add': Desk._add, 'first': Desk._first}


def _flags(text):
    """[(word, in the second colour)] of a line."""
    out = []
    for piece, two in words.pieces(text):
        glued = bool(out) and not piece.startswith(' ') and not out[-1][2]
        parts = piece.split(' ')
        for n, w in enumerate(parts):
            if w:
                if glued and n == 0:
                    out[-1] = (out[-1][0] + w, out[-1][1] or two, False)
                else:
                    out.append((w, two, False))
        if out:
            out[-1] = (*out[-1][:2], piece.endswith(' '))
    return [(w, two) for w, two, _ in out]


def _starred(line):
    """A line from its words: neighbours in the second colour share one pair of stars."""
    text = ' '.join(f'*{w}*' if two else w for w, two in line)
    return text.replace('* *', ' ')


SAYS = {('head', 'stop'): 'a piece of the head is missing, or its top is cut off.', ('head', 'ask'): 'look at the edge of the head at full size: is it whole?',
        ('face', 'stop'): 'the face is blurred.', ('face', 'ask'): 'the face is a little soft. Look at it at full size.',
        ('hand', 'stop'): 'a hand is blurred.', ('hand', 'ask'): 'is that a blurred hand? Look at it at full size.',
        ('light', 'stop'): 'the face is dark in front of something brighter. Make it lighter, or what is behind it darker.',
        ('light', 'ask'): 'the face is rather dark in front of something brighter.',
        ('ground', 'ask'): 'the picture fades out over another photo. Does it look like two places melting into each other?'}


def plain_findings(found):
    """What the guards said about the saved picture, in simple words: [[how, line]], the worst first."""
    out = []
    for f in found:
        if f['how'] == 'ok':
            continue
        say = SAYS.get((f['guard'], f['how']))
        if f['guard'] == 'end':
            side = next((s for s in ('bottom', 'top', 'left', 'right') if f'({s})' in f['what']), 'bottom')
            say = f'the photo ends inside the picture ({side}). Move it {TOWARDS.get(side, "up")} or make it larger.'
        who = 'You' if f['who'] == 'the owner' else f['who'][:1].upper() + f['who'][1:]
        line = [f['how'], f'{who}: {say or f["what"]}']
        if line not in out:
            out.append(line)
    return out
