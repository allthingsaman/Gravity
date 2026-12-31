"""Where a picture comes from. It decides what may be done with the face in it:

  film    a real actor (a still or poster from `stills`): stays the real still. Never moved, never drawn, never "improved"
  owner   the owner's own photo: his real face as it is (cut out, light and colour matched), never moved, never drawn
  game    a game's character, from the maker's pictures (`faces --game`): may be moved and sharpened, behind the gate.
          kind "playing" = how the game looks while it is played; kind "art" = drawn key art, never a guide for a face

Kept in `sources.json` beside the pictures. A picture made from another one names it ("of"), so a cut-out or a sharpened copy
of an actor is still that actor."""
import json
from pathlib import Path

from . import config

FILE = 'sources.json'


def _list(folder):
    try:
        return json.loads((Path(folder) / FILE).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def mark(path, **what):
    """Writes down where `path` comes from (from=..., kind=..., who=...) or which picture it was made from (of=...)."""
    path = Path(path)
    all_ = _list(path.parent)
    all_[path.name] = {k: str(v) if isinstance(v, Path) else v for k, v in what.items()}
    path.parent.mkdir(parents=True, exist_ok=True)
    (path.parent / FILE).write_text(json.dumps(all_, indent=1, ensure_ascii=False), encoding='utf-8')


def made(path, of, how):
    """`path` was made from `of` (a cut-out, a sharper copy, a moved face)."""
    path, of = Path(path).resolve(), Path(of).resolve()
    if path != of:
        mark(path, of=of, how=how)


BIGGER = ('sharpen', 'lift', 'blend')


def how(path):
    """(how, the picture before) when this picture, or one on the way to it, was enlarged or drawn over; None when it was not."""
    path = Path(path).resolve()
    for _ in range(12):
        e = _list(path.parent).get(path.name) or {}
        if not e.get('of'):
            return None
        if e.get('how') in BIGGER and Path(e['of']).exists():
            return e['how'], Path(e['of'])
        path = Path(e['of'])
    return None


def _inside(path, folder):
    return bool(folder) and Path(folder).resolve() in path.parents


def of(path):
    """{'from': 'film' | 'owner' | 'game' | '', 'kind': ..., 'who': ..., 'first': the picture everything was made from}."""
    path = Path(path).resolve()
    for _ in range(12):
        e = _list(path.parent).get(path.name) or {}
        if e.get('from'):
            return {'kind': '', 'who': '', **e, 'first': str(path)}
        if not e.get('of'):
            break
        path = Path(e['of'])
    if _inside(path, config.settings().get('face_bank')):
        return {'from': 'owner', 'kind': '', 'who': '', 'first': str(path)}
    if (path.parent / 'stills.json').exists() and path.stem.split('-')[0] in ('poster', 'still'):       # fetched before 0.4.0
        return {'from': 'film', 'kind': '', 'who': '', 'first': str(path)}
    try:                                                                                                # `faces <edit folder>`
        rows = json.loads((path.parent / 'faces.json').read_text(encoding='utf-8'))
        if any(r.get('file') == path.name and r.get('video') for r in rows):
            return {'from': 'owner', 'kind': '', 'who': '', 'first': str(path)}
    except (OSError, ValueError, AttributeError):
        pass
    return {'from': '', 'kind': '', 'who': '', 'first': str(path)}


UNTOUCHED = ('crop', 'cropped', 'turned upright')          # a piece of the picture, or turned: every dot of the face is still the first picture's


def real_piece(path):
    """The real picture behind `path`: the first one, or the piece that was only cut out of it or turned upright. That piece is the better
    witness: in the whole picture somebody else may be the clearest face, and a head on its side is not found at all."""
    way = [Path(path).resolve()]
    hows = []
    for _ in range(12):
        e = _list(way[-1].parent).get(way[-1].name) or {}
        if e.get('from') or not e.get('of'):
            break
        way.append(Path(e['of']))
        hows.append(e.get('how', ''))
    at = len(way) - 1
    while at > 0 and hows[at - 1] in UNTOUCHED and way[at - 1].exists():
        at -= 1
    return way[at]


def head_may_be_set(path):
    """A film's actor is never put on a drawn body (`headset` asks this): the owner's head and a game character's may."""
    if of(path)['from'] == 'film':
        raise SystemExit(f'{Path(path).name} shows a real actor: a film\'s real people stay real stills. Lay the still in as it is '
                         '(a "picture" layer of the recipe, or its cut-out), never on a drawn body.')


def face_may_change(path, game_character=False):
    """Stops with a plain sentence when the face in this picture must stay as it is (`feel` and `lift` ask this)."""
    o, name = of(path), Path(path).name
    if o['from'] == 'film':
        raise SystemExit(f'{name} shows a real actor: a film\'s real people stay real stills, never moved and never drawn over. '
                         'Choose another still with the feeling you need (python run.py stills), or enlarge it with: sharpen')
    if o['from'] == 'owner':
        raise SystemExit(f'{name} is the owner\'s own photo: his real face is used as it is. Choose another photo with the '
                         'feeling you need (python run.py faces).')
    if o['from'] == 'game' and o['kind'] == 'art':
        raise SystemExit(f'{name} is drawn key art, not how the game looks while it is played: never a guide for a face. '
                         'Take one of the pictures marked "playing" (python run.py faces --game).')
    if o['from'] != 'game' and not game_character:
        raise SystemExit(f'I don\'t know where {name} comes from. Only the face of a game\'s character may be changed, never a '
                         'real person\'s. Is it one? Then say so with --game-character (or fetch it with faces --game).')
    return o
