"""Official pictures of a game: a character's faces by feeling and size, or a real place of the game.

Where from: the game's own store page (the maker's screenshots), and the picture pages Claude finds for the character (the
maker's site, the game's encyclopedia) and names with --from. Never the owner's own stream: too poor, and never needed.
Each game keeps its pictures and its pages in one folder (settings "games"), so the next thumbnail finds them at once.

The look while PLAYING decides (his rule, 31 Dec 2026: "thumbnail should express the game itself"): drawn key art is marked
"art" and never guides a face. Code reads that from the picture's name and its page; what it cannot tell stays "?" until
somebody has looked at the sheet (--playing 2 5, --art 3, --not-them 7)."""
import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

import cv2
import numpy as np

from . import alike, config, feeling, origin
from .pictures import read, write

STORE = 'https://store.steampowered.com/api/'
WAIT = 1.0                  # between two downloads: these pages belong to others
BIG = 6_000_000             # no picture over 6 MB
SAME = 0.50                 # so close = the same character (another one of the same game: 0.34 to 0.43)
ART = re.compile(r'art\b|artwork|key.?art|concept|wallpaper|poster|cover|loading|render|logo|icon|sketch|promo|magazine|box', re.I)
PLAYING = re.compile(r'screenshot|in.?game|\bss\d|gameplay|cutscene|cut.?scene|portrait|mission|snapmatic|photo.?mode', re.I)


def short(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


def _get(url, tries=3, most=BIG):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'thumbnail-maker'})
            with urllib.request.urlopen(req, timeout=40) as r:
                data = r.read(most + 1)
            return data if len(data) <= most else None
        except Exception:
            time.sleep(1.5 + i)
    return None


def _json(url):
    data = _get(url)
    try:
        return json.loads(data) if data else {}
    except ValueError:
        return {}


# ---- the pages -------------------------------------------------------------------------------------------------------

def from_store(game):
    """The maker's own screenshots on the game's store page: pictures of the game while it is played."""
    hits = _json(STORE + 'storesearch/?' + urllib.parse.urlencode({'term': game, 'cc': 'us', 'l': 'en'})).get('items') or []
    words = set(short(game).split('-'))
    hit = next((h for h in hits if words <= set(short(h.get('name', '')).split('-'))), hits[0] if len(hits) == 1 else None)
    if not hit:
        return '', []
    data = (_json(STORE + f'appdetails?appids={hit["id"]}&l=en').get(str(hit['id'])) or {}).get('data') or {}
    page = f'https://store.steampowered.com/app/{hit["id"]}'
    return data.get('name') or hit['name'], [
        {'link': s['path_full'], 'name': f'store-screenshot-{n}', 'page': page, 'kind': 'playing'}
        for n, s in enumerate(data.get('screenshots') or [], 1) if s.get('path_full')]


def kind_of(name, about=''):
    """"playing", "art" or "?", from the picture's name and what its page says about it."""
    text = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', name) + ' ' + about
    text = re.sub(r'[-_./]+', ' ', text)
    return 'art' if ART.search(text) else 'playing' if PLAYING.search(text) else '?'


def from_page(link):
    """Every picture on a page. An encyclopedia made with MediaWiki is asked through its own door (names, sizes, categories);
    any other page is read for its pictures."""
    page = (_get(link) or b'').decode('utf-8', 'ignore')
    if not page:
        return []
    door = re.search(r'<link[^>]+rel="EditURI"[^>]+href="([^"?]+api\.php)', page) or re.search(r'href="([^"?]+api\.php)\?action=rsd', page)
    title = re.search(r'"wgPageName":"((?:[^"\\]|\\.)*)"', page)
    if door:
        name = json.loads(f'"{title.group(1)}"') if title else urllib.parse.unquote(link.split('/')[-1].split('?')[0])
        return _from_wiki(urllib.parse.urljoin(link, html.unescape(door.group(1))), name, link)
    out, seen = [], set()
    for m in re.finditer(r'(?:src|href|content|data-src)="([^"]+?\.(?:jpe?g|png|webp)(?:\?[^"]*)?)"', page, re.I):
        url = urllib.parse.urljoin(link, html.unescape(m.group(1)))
        if url not in seen:
            seen.add(url)
            name = urllib.parse.unquote(url.split('/')[-1].split('?')[0])
            out.append({'link': url, 'name': name, 'page': link, 'kind': kind_of(name)})
    return out


def _from_wiki(api, title, link):
    out, more = {}, {}
    for _ in range(6):
        q = {'action': 'query', 'titles': title, 'generator': 'images', 'gimlimit': 50, 'prop': 'imageinfo|categories', 'cllimit': 500,
             'iiprop': 'url|size|mime', 'iiurlwidth': 1600, 'format': 'json', 'redirects': 1, **more}
        j = _json(api + '?' + urllib.parse.urlencode(q))
        for p in ((j.get('query') or {}).get('pages') or {}).values():
            e = out.setdefault(p['title'], {'cats': ''})
            e['cats'] += ' '.join(c['title'].split(':', 1)[-1] for c in p.get('categories') or []) + ' '
            if p.get('imageinfo'):
                e['info'] = p['imageinfo'][0]
        more = j.get('continue')
        if not more:
            break
        time.sleep(WAIT)
    pics = []
    for t, e in out.items():
        i = e.get('info') or {}
        if i.get('mime') not in ('image/jpeg', 'image/png', 'image/webp') or min(i.get('width', 0), i.get('height', 0)) < 240:
            continue
        name = t.split(':', 1)[-1]
        pics.append({'link': i.get('thumburl') or i['url'], 'name': name, 'page': link, 'width': i['width'], 'height': i['height'],
                     'kind': kind_of(name.rsplit('.', 1)[0], e['cats'])})
    return pics


# ---- the character ---------------------------------------------------------------------------------------------------

def the_same_one(faces_of, named):
    """Which face in each picture is the character. `faces_of`: for each picture a list of face prints; `named`: the pictures
    whose name says so. The character is the face that comes back in the most pictures. Returns {picture: (face, how close)}."""
    every = [(i, k, v) for i, fs in enumerate(faces_of) for k, v in enumerate(fs)]
    if not every:
        return {}

    def met(v, i):
        return [max((alike.number(v, q) for q in fs), default=0) for j, fs in enumerate(faces_of) if j != i]

    def worth(e):
        near = met(e[2], e[0])
        return (sum(n >= SAME for n in near) + (0.5 if e[0] in named else 0), sum(near))
    anchor = max(every, key=worth)
    centre = anchor[2]
    for _ in range(3):
        his = {}
        for i, k, v in every:
            n = alike.number(centre, v)
            if n >= SAME and n > his.get(i, (0, -1))[1]:
                his[i] = (k, n)
        if not his:
            break
        centre = np.mean([faces_of[i][k] for i, (k, _) in his.items()], 0)
        centre = centre / (np.linalg.norm(centre) + 1e-9)
    return his


def folder_of(game, who):
    return config.games() / short(game) / short(who)


def _load(folder):
    try:
        return json.loads((folder / 'faces.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {'pictures': []}


def _save(folder, d):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'faces.json').write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding='utf-8')
    for r in d['pictures']:
        if r.get('file'):
            origin.mark(folder / r['file'], **{'from': 'game', 'kind': r['kind'], 'who': d.get('who', ''), 'page': r.get('page', '')})


def _pages(game, who, new):
    """The pages known for this character or place, the new ones added."""
    f = config.games() / short(game) / 'pages.json'
    try:
        known = json.loads(f.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        known = {}
    mine = known.setdefault(short(who), [])
    for link in new:
        if not re.match(r'https?://', link):
            raise SystemExit(f'{link} is not a web page. The pictures come from the game\'s maker and the game\'s own picture pages, '
                             'never from a recording or a stream of yours.')
        if link not in mine:
            mine.append(link)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(known, indent=1, ensure_ascii=False), encoding='utf-8')
    return mine


def _order(pics, who):
    """The pictures of a page named just now first, then those whose name says it is them, played before drawn, big before small."""
    words = [w for w in short(who).split('-') if len(w) > 2]
    joined = short(who).replace('-', '')

    def score(p):
        n = re.sub(r'[^a-z0-9]', '', p['name'].lower())
        return p.get('asked', False) * 9 + (joined in n) * 4 + any(w in n for w in words) * 3 + (p['kind'] == 'playing') - (p['kind'] == 'art')
    for p in pics:
        n = re.sub(r'[^a-z0-9]', '', p['name'].lower())
        p['named'] = any(w in n for w in words)
    return sorted(pics, key=lambda p: (-score(p), -p.get('width', 0)))


def fetch(game, who, pages=(), most=30, place=False, say=print):
    """Finds, downloads (slowly) and sorts. Returns the list as saved in faces.json."""
    folder = folder_of(game, who)
    d = _load(folder)
    d.update(game=game, who=who, place=place)
    links = _pages(game, who, pages)
    name, pics = from_store(game)
    say(f'The store page of {name}: {len(pics)} screenshots by the maker' if pics else 'No store page found for this game')
    for link in links:
        got = [dict(p, asked=link in pages) for p in from_page(link)]          # a page named now is what is wanted now
        say(f'{link}: {len(got)} pictures')
        pics = got + pics
        time.sleep(WAIT)
    if not links:
        say(f'Only the store so far. Find the picture page of {who} (the maker\'s site, the game\'s encyclopedia) with a web search and '
            f'add it: --from <link>')
    have = {r['link'] for r in d['pictures']}
    gone = {r['link'] for r in d['pictures'] if r.get('not_them')}
    todo, seen = [], set()
    for p in _order(pics, who):
        if p['link'] not in have and p['link'] not in seen:
            seen.add(p['link'])
            todo.append(p)
    n = max((r['n'] for r in d['pictures']), default=0)
    for p in todo[:most]:
        data = _get(p['link'])
        img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR) if data else None
        time.sleep(WAIT)
        if img is None or min(img.shape[:2]) < 240:
            continue
        n += 1
        ext = '.png' if data[:4] == b'\x89PNG' else '.jpg' if data[:2] == b'\xff\xd8' else '.webp'
        p['file'] = f'{n:02d}-{short(Path(p["name"]).stem)[:50]}{ext}'
        folder.mkdir(parents=True, exist_ok=True)
        (folder / p['file']).write_bytes(data)
        d['pictures'].append({'n': n, **p, 'size': [img.shape[1], img.shape[0]]})
    if len(todo) > most:
        say(f'{len(todo) - most} more pictures were left out (--most {most}).')
    if place:
        sort_place(folder, d, say)
    else:
        sort_faces(folder, d, say)
    if gone:
        say(f'({len(gone)} marked as somebody else stay out)')
    return d


def sort_faces(folder, d, say=print):
    """Finds the character in every picture, measures the face, and makes the sheet: by feeling, the biggest first."""
    rows = [r for r in d['pictures'] if not r.get('not_them') and (folder / r['file']).exists()]
    imgs = [read(folder / r['file']) for r in rows]
    found = [alike.all_prints(i) for i in imgs]
    found = [[f for f in fs if f[2][2] >= 40] for fs in found]                    # a face under 40 px says nothing
    his = the_same_one([[f[0] for f in fs] for fs in found], {i for i, r in enumerate(rows) if r.get('named')})
    for i, (r, img) in enumerate(zip(rows, imgs)):
        for k in ('face', 'feeling', 'sure', 'mouth_open', 'eyes_open', 'mouth_wide', 'jaw', 'sharp', 'close', 'looks'):
            r.pop(k, None)
        if i not in his:
            continue
        k, close = his[i]
        box = found[i][k][2]
        q = alike.around(img, box, 1.15)
        from .faces import measure
        m = measure(q) or {}
        r.update(face=[round(v) for v in box], close=round(close, 2), sharp=m.get('sharp'), looks=m.get('looks'), **feeling.look(q))
    _save(folder, d)
    _sheet(folder, d)
    good = [r for r in rows if r.get('face')]
    say(f'{len(good)} pictures of {d["who"]} in {folder}: ' +
        (', '.join(f'{sum(r["kind"] == k for r in good)} {w}' for k, w in (('playing', 'while playing'), ('art', 'drawn'), ('?', 'not sure'))) or ''))
    say(f'Look at {folder / "faces.jpg"}: each number is a picture. Correct what code got wrong: '
        f'python run.py faces --game "{d["game"]}" "{d["who"]}" --playing 2 5 --art 3 --not-them 7')
    return d


def sort_place(folder, d, say=print):
    rows = [r for r in d['pictures'] if not r.get('not_them') and (folder / r['file']).exists()]
    _save(folder, d)
    _tiles(folder / 'faces.jpg', [(r, read(folder / r['file'])) for r in rows], (480, 270), 4, lambda r: f'{r["n"]} {r["size"][0]}px {r["kind"]}')
    say(f'{len(rows)} pictures in {folder}. Look at faces.jpg and keep the ones that show {d["who"]}: '
        f'python run.py faces --game "{d["game"]}" --place "{d["who"]}" --playing 2 5 --not-them 7')
    return d


def _tiles(path, pairs, size, cols, label):
    if not pairs:
        return
    tiles = []
    for r, img in pairs:
        h, w = img.shape[:2]
        k = min(size[0] / w, size[1] / h)
        small = cv2.resize(img, (max(1, int(w * k)), max(1, int(h * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        t = np.full((size[1] + 26, size[0], 3), 24, np.uint8)
        y, x = (size[1] - small.shape[0]) // 2, (size[0] - small.shape[1]) // 2
        t[y:y + small.shape[0], x:x + small.shape[1]] = small
        colour = {'playing': (120, 230, 120), 'art': (90, 90, 255)}.get(r['kind'], (0, 215, 255))
        cv2.putText(t, label(r), (6, size[1] + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.46, colour, 1, cv2.LINE_AA)
        tiles.append(t)
    while len(tiles) % cols:
        tiles.append(np.full_like(tiles[0], 24))
    write(path, np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]), 88)


def _sheet(folder, d):
    rows = [r for r in d['pictures'] if r.get('face') and not r.get('not_them')]
    order = {f: i for i, f in enumerate(feeling.WANTED)}
    rows.sort(key=lambda r: (order.get(r.get('feeling'), 9), -r['face'][2]))
    _tiles(folder / 'faces.jpg', [(r, alike.around(read(folder / r['file']), r['face'], 1.0)) for r in rows], (300, 300), 6,
           lambda r: f'{r["n"]} {r.get("feeling", "?")} {r.get("sure", "")} {r["face"][2]}px {r["kind"]}')


def correct(game, who, playing=(), art=(), not_them=(), say=print):
    """What somebody saw on the sheet: it wins over what code read from a name."""
    folder = folder_of(game, who)
    d = _load(folder)
    if not d['pictures']:
        raise SystemExit(f'No pictures of {who} yet: python run.py faces --game "{game}" "{who}" --from <page>')
    for r in d['pictures']:
        if r['n'] in playing:
            r['kind'], r['seen'] = 'playing', True
            r.pop('not_them', None)
        if r['n'] in art:
            r['kind'], r['seen'] = 'art', True
        if r['n'] in not_them:
            r['not_them'] = True
    return (sort_place if d.get('place') else sort_faces)(folder, d, say)


def with_feeling(game, who, wanted, least=0.45):
    """The pictures of this character that already have the feeling, the best first (while playing only). Never a guess as a
    promise: whoever chooses looks at them."""
    folder = folder_of(game, who)
    rows = [r for r in _load(folder)['pictures'] if r.get('face') and r['kind'] == 'playing' and not r.get('not_them')]
    hit = [r for r in rows if r.get('feeling') == wanted and (r.get('sure') or 0) >= least and r['face'][2] >= 90]
    return folder, sorted(hit, key=lambda r: -r['sure'] * min(1, r['face'][2] / 220)), rows


def guides(game, who):
    """The pictures the gate measures against: clear faces, while playing, looking more or less at the camera; the best 5."""
    folder, _, rows = with_feeling(game, who, '')
    good = sorted((r for r in rows if r['face'][2] >= 90 and (r.get('close') or 0) >= 0.7), key=lambda r: -min(r['face'][2], 400) * r['close'])
    return [folder / r['file'] for r in good[:5]]
