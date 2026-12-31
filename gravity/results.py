"""What YouTube's own test said (three thumbnails, up to two weeks, the winner by watch time). It outweighs every opinion here
(rule 28), so nobody may forget it: every video whose thumbnails were shown to the owner waits here until its result is known. He is
asked ONCE, when the test can be over; what he says goes into knowledge/lessons.md.

`knowledge/lessons.md` is public: the row says what kind of video and picture it was, never a name, a link or a scene of his."""
import datetime
import json
import re
from pathlib import Path

from . import config

DAYS = 14           # YouTube's test may run two weeks; an earlier result is told by himself
LESSONS = config.ROOT / 'knowledge' / 'lessons.md'
HEAD = '# What the tests said'


def _file():
    return config.CACHE / 'tests-of-youtube.json'


def _load():
    try:
        return json.loads(_file().read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []


def _save(rows):
    _file().parent.mkdir(parents=True, exist_ok=True)
    _file().write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding='utf-8')


def remember(folder, title, shown, today=None):
    """A video's thumbnails passed and were shown: its test's result is wanted later."""
    rows, folder = _load(), str(Path(folder).resolve())
    r = next((r for r in rows if r['folder'] == folder), None)
    if r is None:
        rows.append({'folder': folder, 'title': title, 'shown': sorted(shown), 'day': str(today or datetime.date.today()), 'asked': None, 'result': None})
    elif r['result'] is None:
        r['shown'] = sorted(set(r['shown']) | set(shown))
    _save(rows)


def waiting(today=None, say=print):
    """The videos to ask about now, each only this one time."""
    today = today or datetime.date.today()
    rows, now = _load(), []
    for r in rows:
        if r['result'] is None and r['asked'] is None and (today - datetime.date.fromisoformat(r['day'])).days >= DAYS:
            r['asked'] = str(today)
            now.append(r)
            say(f'Ask him once: "Has YouTube\'s test of the thumbnails for {r["title"] or Path(r["folder"]).parent.name} ended? Which one won, with how many percent?" '
                f'Then: python run.py result "{r["folder"]}" --what "<kind of video, no names>" --won <version> [--share 41 33 26] [--says "<his words>"]')
    if now:
        _save(rows)
    else:
        open_ = sum(r['result'] is None for r in rows)
        say('Nothing to ask today' + (f' ({open_} waiting).' if open_ else '.'))
    return now


def result(folder, what, won, share=(), says='', learned='', today=None, lessons=None, say=print):
    """Writes the test's result as a row into the lessons (public words only) and stops waiting for it."""
    rows, key = _load(), str(Path(folder).resolve())
    r = next((r for r in rows if r['folder'] == key), None)
    title = (r or {}).get('title') or ''
    line = ' '.join([what, says, learned, won])
    if re.search(r'https?://|www\.|@\w', line) or (title and title.lower() in line.lower()):
        raise SystemExit('lessons.md is public: no link, no name, not the video\'s title. Say what kind of video and which picture it was.')
    path = Path(lessons or LESSONS)
    text = path.read_text(encoding='utf-8')
    if HEAD not in text:
        text = text.rstrip('\n') + (f'\n\n{HEAD}\n\nOne row per video whose test ended (`python run.py result`). The winner has the largest share of watch time.\n\n'
                                    '| Day | Video | Won | Shares | His words | What it teaches |\n|---|---|---|---|---|---|\n')
    clean = lambda t: str(t).replace('|', '/').replace('\n', ' ').strip() or '-'
    row = [str(today or datetime.date.today()), what, won, ' / '.join(f'{s:g} %' for s in share), f'"{says}"' if says else '', learned]
    before, after = text.split(HEAD, 1)
    lines = after.split('\n')
    last = max(n for n, l in enumerate(lines) if l.startswith('|'))
    lines.insert(last + 1, '| ' + ' | '.join(clean(c) for c in row) + ' |')
    path.write_text(before + HEAD + '\n'.join(lines), encoding='utf-8')
    if r is not None:
        r['result'] = {'won': won, 'share': list(share)}
        _save(rows)
    say(f'Written into {path.name}. Three rows that say the same = offer him a rule for designer-rules.md.')
