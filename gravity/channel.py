"""What works on YouTube for this kind of video: the thumbnails of a channel's videos as sheets to look at, with the
views of each, so the ones that did far better than the channel's usual can be studied. Needs yt-dlp (an optional
install: pip install yt-dlp into .venv). The sheets land in the references folder and are the neighbours in `check`.
A channel's "shorts" page gives the covers of its vertical videos (folder "covers"), the neighbours of a cover. Most of those are no covers at all but
frames the platform took by itself: whoever looks at the sheet says which ones somebody made (`mark`, designed.json beside them), and only those count."""
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np

from .pictures import read, sheet, write


MARKS = 'designed.json'
LYING, TALL = ('maxresdefault', 'sddefault', 'hqdefault'), ('oardefault', 'oar2')        # a vertical video's cover has names of its own


def marks(kept):
    """What somebody said about the pictures of a folder: {"designed": [names], "looked_at": [names]}, or None when nobody looked yet."""
    try:
        d = json.loads((Path(kept) / MARKS).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and isinstance(d.get('designed'), list) else None


def mark(out, designed, say=print):
    """Says which covers of a channel's folder somebody made: words that are no captions, a figure cut out, a built ground. `designed`: their numbers on the
    sheets (or file names); [] = looked at, none of them is. All the others are snapshots from now on."""
    out = Path(out)
    kept = out if out.name == 'covers' else out / 'covers'
    files = sorted(p.name for p in kept.glob('*.jpg'))
    if not files:
        raise SystemExit(f'There are no covers in {kept}. First: python run.py channel <a channel\'s Shorts page> "{out}"')
    try:
        row = {str(r['n']): f'{r["id"]}.jpg' for r in json.loads((kept.parent / 'videos.json').read_text(encoding='utf-8'))}
    except (OSError, ValueError, KeyError, TypeError):
        row = {}
    if not set(row.values()) & set(files):                   # no sheet of these covers: they are counted in the order of their names
        row = {str(n): f for n, f in enumerate(files, 1)}
    names = [str(d) if str(d) in files else row.get(str(d)) for d in designed]
    if wrong := [str(d) for d, n in zip(designed, names) if n not in files]:
        raise SystemExit(f'There is no cover with the number {", ".join(wrong)} in {kept}.')
    (kept / MARKS).write_text(json.dumps({'designed': sorted(set(names)), 'looked_at': files}, indent=1), encoding='utf-8')
    say(f'{len(set(names))} of {len(files)} covers are designed: only those stand beside yours from now on. The others are frames of a clip.')
    return names


def real_covers(files):
    """(the ones somebody made, how many are left out): a cover counts when its folder's designed.json names it. Nobody looked = it does not count."""
    known, good = {}, []
    for p in files:
        if p.parent not in known:
            known[p.parent] = set((marks(p.parent) or {}).get('designed') or [])
        if p.name in known[p.parent]:
            good.append(p)
    return good, len(files) - len(good)


def fetch(url, out, most=36):
    out, tall = Path(out), url.split('?')[0].rstrip('/').endswith('/shorts')
    kept = out / ('covers' if tall else 'thumbs')
    kept.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, '-m', 'yt_dlp', '--flat-playlist', '--playlist-end', str(most * 2), '-J', url],
                       capture_output=True, text=True, encoding='utf-8', errors='ignore')
    if r.returncode != 0:
        raise SystemExit('Could not read that channel. Is yt-dlp installed (.venv: pip install yt-dlp) and the link a '
                         'channel\'s "videos" page? ' + (r.stderr or '').strip()[-200:])
    entries = [e for e in (json.loads(r.stdout).get('entries') or []) if e and e.get('id')]
    views = sorted((e.get('view_count') or 0) for e in entries)
    usual = views[len(views) // 2] if views else 0
    entries = sorted(entries, key=lambda e: -(e.get('view_count') or 0))[:most]
    tiles, labels, rows = [], [], []
    for e in entries:
        f = kept / f'{e["id"]}.jpg'
        if not f.exists():
            for q in TALL if tall else LYING:
                try:
                    f.write_bytes(urllib.request.urlopen(f'https://i.ytimg.com/vi/{e["id"]}/{q}.jpg', timeout=30).read())
                    break
                except Exception:
                    continue
        if not f.exists():
            continue
        times = (e.get('view_count') or 0) / usual if usual else 0
        tiles.append(read(f))
        labels.append(f'{len(tiles)} {times:.1f}x')
        rows.append({'n': len(tiles), 'id': e['id'], 'title': e.get('title'), 'views': e.get('view_count'),
                     'times_the_usual': round(times, 1)})
    for s in range(0, len(tiles), 12):
        write(out / f'sheet-{s // 12 + 1}.jpg', sheet(tiles[s:s + 12], 6 if tall else 3, *([(216, 384)] if tall else []), labels=labels[s:s + 12]), 88)
    (out / 'videos.json').write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding='utf-8')
    print(f'{len(tiles)} {"covers" if tall else "thumbnails"}, the most watched first ("3.0x" = three times the channel\'s usual views). '
          f'Look at the sheets in {out}; videos.json has the titles.')
    if tall:
        print('Most of them are frames the platform took by itself. Say which ones somebody made (big words that are no captions, a figure cut out, a built ground), '
              f'by their numbers on the sheets: python run.py channel "{out}" --designed 2 5 6 (none: --designed alone). Only those stand beside your cover.')
    return rows
