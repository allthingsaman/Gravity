"""The lines of the finished video: a line of the recording ("L170") -> its second in the video as people see it, or
nothing when the edit cut it. Read from the folder EditKaro left (timeline.json and transcript/); nothing there is changed.

The arithmetic is copied from EditKaro (the same owner, MIT licence): clean_at, word_kept and word_span from its broll.py,
later, front_frames and stop_frames from its timeline.py, the lines from its polish.py, the chapters from its post.py. No
code is imported from there: when EditKaro changes how it counts, this file has to follow."""
import json
import re
from fractions import Fraction
from pathlib import Path

CHAPTER_MIN_S = 10.0                                       # YouTube: every chapter 10 s or longer, the last one too
CHAPTERS_MIN = 3                                           # YouTube: at least 3, the first at 0:00
NO_TIMES = 'There is no edit in this folder (timeline.json and transcript), so there are no line numbers and no chapter times.'


def load(p):
    """A JSON file, or None when it is missing or broken."""
    try:
        return json.loads(Path(p).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        return None


def timeline_of(project):
    """The edit's timeline, or None when this folder has none (or no words to go with it)."""
    project = Path(project)
    t = load(project / 'timeline.json')
    if not isinstance(t, dict) or not ((t.get('tracks') or {}).get('V1')) or not (project / 'transcript' / 'sentences.json').exists():
        return None
    return t


def _fps(timeline):
    try:
        f = Fraction(str(timeline.get('fps') or '25/1'))
        return f if f > 0 else Fraction(25)
    except (ValueError, ZeroDivisionError):
        return Fraction(25)


def clean_at(timeline, t_rec):
    """A second of the recording -> its second in the clean cut, or None when that moment was cut out."""
    for it in timeline['tracks']['V1']:
        a, b = it['rec_range']
        if a - 1e-3 <= t_rec <= b + 1e-3:
            return it['rec_in'] + (t_rec - a)
    return None


def word_kept(timeline, w):
    return clean_at(timeline, w['s'] + 0.01) is not None and clean_at(timeline, w['e'] - 0.01) is not None


def word_start(timeline, w):
    """A kept word's start in the clean cut. Measured 10 ms inside the word: a cut on the frame grid can land just inside its edge."""
    d = min(0.01, max(0.0, (w['e'] - w['s']) / 2))
    a = clean_at(timeline, w['s'] + d)
    return None if a is None else max(0.0, a - d)


def front_frames(timeline):
    """Frames before the clean cut starts: the cold open, the bits heard only in it, and its TV break."""
    co = timeline.get('cold_open') or {}
    tails = [p for part in co.get('parts') or [] for p in part.get('tail') or []] + list(co.get('tail') or [])
    return int(co.get('len_f') or 0) + sum(int(p['len_f']) for p in tails) + int((co.get('break') or {}).get('len_f') or 0)


def stop_frames(timeline, f=None):
    """Frames added by the places where the video stops and a short clip plays, before the clean frame f (all without f)."""
    return sum(int(s['len_f']) for s in timeline.get('stops') or [] if int(s.get('len_f') or 0) > 0 and (f is None or s['f'] <= f))


def later(timeline, t):
    """A second of the clean cut -> the second in the finished video."""
    fps = _fps(timeline)
    f = int(round(Fraction(t).limit_denominator(100000) * fps))
    return round(t + float(Fraction(front_frames(timeline) + stop_frames(timeline, f)) / fps), 6)


def lines(project):
    """[{'n': 170, 'at': 512.3, 'text': '...'}]: the lines the edit kept, in the order of the finished video, each with only
    the words that were kept. Empty when the folder has no edit."""
    project, t = Path(project), timeline_of(project)
    if not t:
        return []
    words = load(project / 'transcript' / 'words.json') or []
    out = []
    for ln in load(project / 'transcript' / 'sentences.json') or []:
        kept = [w for w in words[ln['i0']:ln['i1'] + 1] if word_kept(t, w)]
        if kept:
            out.append({'n': ln['n'], 'at': later(t, word_start(t, kept[0])), 'text': ' '.join(str(w['w']).strip() for w in kept)})
    return sorted(out, key=lambda x: x['at'])


def seconds(project):
    """How long the finished video is: the file that was exported, else the edit. 0 when nobody knows."""
    project = Path(project)
    made = (load(project / 'project.json') or {}).get('resolve') or {}
    known = (made.get('finished') or {}).get('seconds') or made.get('seconds')
    if known:
        return float(known)
    t = timeline_of(project)
    if not t:
        return 0.0
    fps = _fps(t)
    return float(Fraction(max(it['rec_f'] + it['len_f'] for it in t['tracks']['V1']) + front_frames(t) + stop_frames(t)) / fps)


def stamp(t, total=0):
    """YouTube's way to write a time: 0:00, 12:34, or 1:02:03 in a video over an hour."""
    h, rest = divmod(int(t), 3600)
    m, s = divmod(rest, 60)
    return f'{h}:{m:02d}:{s:02d}' if max(t, total) >= 3600 else f'{m}:{s:02d}'


def numbers(at):
    """"L170", 170, ["L170", "L172"] -> [170, 172]."""
    return [int(n) for x in (at if isinstance(at, list) else [at]) for n in re.findall(r'\d+', str(x if x is not None else ''))]


def chapters(project, wanted, kept=None):
    """-> ([{'at': 245.1, 'time': '4:05', 'title': '...'}], what breaks YouTube's rules). The first one starts the video."""
    at = {x['n']: x['at'] for x in (lines(project) if kept is None else kept)}
    total = seconds(project)
    out, wrong = [], []
    for k, c in enumerate(wanted or []):
        title, n = str(c.get('title') or '').strip(), numbers(c.get('at'))
        if not title:
            wrong.append(f'chapter {k + 1} has no title')
        elif k == 0:
            out.append({'at': 0.0, 'title': title})
        elif not n or n[0] not in at:
            wrong.append(f'"{title}": {c.get("at") or "no line"} is not a line of the finished video')
        else:
            out.append({'at': at[n[0]], 'title': title})
    if wanted and len(out) < CHAPTERS_MIN:
        wrong.append(f'{len(out)} of the {CHAPTERS_MIN} chapters YouTube needs at least')
    for a, b in zip(out, [x['at'] for x in out[1:]] + [total or None]):
        if b is not None and b <= a['at']:
            wrong.append(f'"{a["title"]}" is not in the order of the video')
        elif b is not None and b - a['at'] < CHAPTER_MIN_S:
            wrong.append(f'"{a["title"]}" is {b - a["at"]:.0f} s long, YouTube needs {CHAPTER_MIN_S:.0f} s')
    return [{**c, 'time': stamp(c['at'], total)} for c in out], wrong


def credits(project):
    """The music and clip credits EditKaro wrote for this video: what stands after the last chapter in the description it
    handed over (final/post.json). '' when it did not hand the video over yet."""
    for clip in (load(Path(project) / 'final' / 'post.json') or {}).get('clips') or []:
        rows = (((clip.get('text') or {}).get('youtube') or {}).get('description') or '').splitlines()
        last = max((i for i, r in enumerate(rows) if re.match(r'(\d+:)?\d{1,2}:\d\d \S', r)), default=None)
        if last is not None:
            return '\n'.join(rows[last + 1:]).strip()
    return ''
