"""Settings and where things are. Defaults: settings.json (in the repo). Yours: settings.local.json (private, never on
GitHub). Keys are read at the moment they are needed and never printed."""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get('GRAVITY_CACHE') or Path.home() / '.cache' / 'gravity')
FACE_MODEL = 'face_detection_yunet_2023mar.onnx'
MATCH_MODEL = 'face_recognition_sface_2021dec.onnx'
FEELING_MODEL = 'enet_b0_8_best_vgaf.onnx'
HAND_MODEL = 'palm_detection_mediapipe_2023feb.onnx'


def _merge(a, b):
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict):
            _merge(a[k], v)
        else:
            a[k] = v
    return a


def settings():
    s = json.loads((ROOT / 'settings.json').read_text(encoding='utf-8'))
    local = ROOT / 'settings.local.json'
    if local.exists():
        _merge(s, json.loads(local.read_text(encoding='utf-8')))
    return s


def tool(name):
    """The path of a tool from settings "tools", or a plain-words error that says how to set it."""
    p = (settings().get('tools') or {}).get(name) or ''
    if not p or not Path(p).exists():
        raise SystemExit(f'The tool "{name}" is not set up: put its path in settings.local.json under "tools" '
                         f'(docs/installation.md says where each tool comes from).' + (f' Not found: {p}' if p else ''))
    return Path(p)


def face_model():
    p = CACHE / 'models' / FACE_MODEL
    if not p.exists():
        raise SystemExit('The small face finder is missing. Run: python install.py')
    return str(p)


def match_model():
    """The small face-match model (39 MB, "is it the same person?"): settings "tools" -> "face_match", else Gravity's own copy."""
    p = Path((settings().get('tools') or {}).get('face_match') or CACHE / 'models' / MATCH_MODEL)
    if not p.exists():
        raise SystemExit('The small face-match model is missing. Run: python install.py')
    return str(p)


def expression_model():
    """The small expression model (16 MB, which feeling is on a face): settings "tools" -> "expression", else Gravity's own copy.
    '' when it is not there: then no feeling is named, and everything else works."""
    p = Path((settings().get('tools') or {}).get('expression') or CACHE / 'models' / FEELING_MODEL)
    return str(p) if p.exists() else ''


def hand_model():
    """The small hand finder (4 MB): settings "tools" -> "hand_finder", else Gravity's own copy. '' when it is not there: then the guards
    ask about bare skin instead of naming a hand."""
    p = Path((settings().get('tools') or {}).get('hand_finder') or CACHE / 'models' / HAND_MODEL)
    return str(p) if p.exists() else ''


def points_model():
    """The points model that comes with the face mover (203 points of a face); '' without the face mover."""
    base = (settings().get('tools') or {}).get('face_mover') or ''
    p = Path(base) / 'weights' / 'liveportrait' / 'landmark.onnx' if base else None
    return str(p) if p and p.exists() else ''


def games():
    """The folder of the games' official pictures: settings "games", else Gravity's cache."""
    return Path(settings().get('games') or CACHE / 'games')


def key(name):
    """A key by its short name ("tmdb"): keys.json in the repo, then the environment, then the keys file named in
    settings ("keys_file", for example a pen drive). Returns '' when there is none. Never prints it."""
    f = ROOT / 'keys.json'
    if f.exists():
        v = json.loads(f.read_text(encoding='utf-8')).get(name)
        if v:
            return v
    s = settings()
    names = (s.get('key_names') or {}).get(name) or [name.upper() + '_API_KEY']
    for n in names:
        if os.environ.get(n):
            return os.environ[n]
    kf = s.get('keys_file') or ''
    if kf and Path(kf).exists():
        for line in Path(kf).read_text(encoding='utf-8', errors='ignore').splitlines():
            m = re.match(r'\s*(?:export\s+)?([A-Za-z0-9_]+)\s*=\s*["\']?([^"\'\s#]+)', line)
            if m and m.group(1) in names:
                return m.group(2)
    return ''
