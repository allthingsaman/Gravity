"""Real pictures of a film or a show: its official posters and stills, from the film database (TMDB, a free key).
`find` makes two numbered sheets to look at and a list; `get` downloads the chosen ones in full size.
A real character or actor in a thumbnail is always a real picture, never drawn by a model."""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

import cv2
import numpy as np

from . import config, origin
from .pictures import sheet, write

API = 'https://api.themoviedb.org/3'
IMG = 'https://image.tmdb.org/t/p/'


def _get(url, tries=6, raw=False):
    for i in range(tries):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'thumbnail-maker'}), timeout=40).read()
            return data if raw else json.loads(data)
        except Exception:
            time.sleep(2 + i)
    return None


def _api(path, **q):
    k = config.key('tmdb')
    if not k:
        raise SystemExit('No film database key. Get a free one at themoviedb.org (Settings -> API) and put it in '
                         'keys.json as {"tmdb": "..."} (docs/installation.md).')
    j = _get(f'{API}{path}?' + urllib.parse.urlencode(dict(q, api_key=k)))
    if j is None:
        raise SystemExit('The film database did not answer. Try again in a minute.')
    return j


def find(name, out, show=False, year=None, most=24):
    out = Path(out)
    kind = 'tv' if show else 'movie'
    q = {'query': name}
    if year:
        q['first_air_date_year' if show else 'year'] = year
    hits = _api(f'/search/{kind}', **q).get('results') or []
    if not hits:
        raise SystemExit(f'The film database knows nothing called "{name}". Try the exact title, or --show for a series.')
    top = hits[0]
    title = top.get('title') or top.get('name')
    print(f'Found: {title} ({(top.get("release_date") or top.get("first_air_date") or "")[:4]})' +
          (f'; also: {", ".join((h.get("title") or h.get("name")) + " " + (h.get("release_date") or h.get("first_air_date") or "")[:4] for h in hits[1:4])}' if hits[1:] else ''))
    images = _api(f'/{kind}/{top["id"]}/images')
    listed = {'title': title, 'id': top['id'], 'kind': kind, 'posters': [], 'stills': []}
    for key, mine, size, cols in (('posters', 'posters', (300, 450), 6), ('backdrops', 'stills', (480, 270), 4)):
        items = sorted(images.get(key) or [], key=lambda x: (-(x.get('vote_average') or 0), -x['width']))[:most]
        tiles, labels = [], []
        for it in items:
            raw = _get(IMG + 'w780' + it['file_path'], tries=4, raw=True)
            im = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR) if raw else None
            if im is None:
                continue
            n = len(listed[mine]) + 1
            listed[mine].append({'n': n, 'path': it['file_path'], 'width': it['width'], 'height': it['height'],
                                 'words': it.get('iso_639_1') or 'none'})
            tiles.append(im)
            labels.append(f'{mine[0].upper()}{n} {it["width"]}x{it["height"]}' + ('' if not it.get('iso_639_1') else ' words'))
        if tiles:
            write(out / f'{mine}.jpg', sheet(tiles, cols, size=size, labels=labels), 86)
    (out / 'stills.json').write_text(json.dumps(listed, indent=1), encoding='utf-8')
    print(f'{len(listed["posters"])} posters and {len(listed["stills"])} stills. Look at posters.jpg and stills.jpg in {out}; '
          f'then: python run.py stills --get P7 S12 "{out}"')
    return listed


def get(codes, out):
    """Downloads the chosen pictures in full size: P7 = poster 7, S12 = still 12 (the numbers on the sheets)."""
    out = Path(out)
    listed = json.loads((out / 'stills.json').read_text(encoding='utf-8'))
    saved = []
    for code in codes:
        group = listed['posters' if code[0].upper() == 'P' else 'stills']
        it = next((x for x in group if x['n'] == int(code[1:])), None)
        if not it:
            print(f'{code}: no such number on the sheet')
            continue
        raw = _get(IMG + 'original' + it['path'], raw=True)
        if not raw:
            print(f'{code}: the download failed; try again')
            continue
        p = out / f'{"poster" if code[0].upper() == "P" else "still"}-{it["n"]}.jpg'
        p.write_bytes(raw)
        origin.mark(p, **{'from': 'film', 'who': listed.get('title', '')})        # real actors: their faces are never changed
        saved.append(p)
        print(f'{code} -> {p} ({it["width"]}x{it["height"]})')
    return saved
