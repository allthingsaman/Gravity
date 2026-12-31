"""The page to finish a thumbnail by hand (GR-002, phase 5): `python run.py page <recipe or the folder of a thumbnail>`.

It prints one address to click. Behind it runs a small program of its own (`--serve`), so the page stays when the window that started it closes; the same
recipe always has the same address. It ends by itself twelve hours after the last look, or with `python run.py page --stop`.
What he can do there is in hand.py; how the page looks and moves is in web/page/.

The way the program lives and how it is locked (127.0.0.1 only, the Host is checked, a fixed key in the address and then a cookie other websites cannot
send, a step needs the key in a header and this page's own Origin) is taken over from EditKaro's watch page (editkaro/watchpage.py, the same owner).
It hands out the page, the built pictures, his saved picture and the other channels' thumbnails to compare with: nothing else, and never a file by its path.
Nothing is loaded from the internet, and nothing leaves the computer."""
import hashlib
import html
import json
import os
import re
import secrets
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import cv2

from . import check, config, hand

PORTS = range(8900, 8910)            # EditKaro's pages have 8700 to 8790
COOKIE = 'gravitypage'
MAX_BODY = 20_000                    # bytes a step may have
IDLE_S = 12 * 3600                   # the program ends this long after the last look
REST_S = 600                         # what it keeps in memory goes this long after the last step


def home():
    p = config.CACHE / 'page'
    p.mkdir(parents=True, exist_ok=True)
    return p


def _known():
    try:
        return json.loads((home() / 'server.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def _keep(doc):
    (home() / 'server.json').write_text(json.dumps(doc, indent=1), encoding='utf-8')


def asset(name):
    return (config.ROOT / 'web' / 'page' / name).read_text(encoding='utf-8')


def code_mark():
    """Which version of Gravity the program runs: after an update it is started again."""
    files = sorted(config.ROOT.glob('gravity/*.py')) + sorted((config.ROOT / 'web' / 'page').glob('page.*'))
    return hashlib.sha1(b''.join(f.read_bytes() for f in files)).hexdigest()[:12]


CODE = code_mark()


def name_of(path):
    """The short name a recipe has in the address."""
    return hashlib.sha1(str(Path(path).resolve()).lower().encode('utf-8')).hexdigest()[:10]


class Table:
    """The recipes that are open, and what the page shows beside them."""
    def __init__(self, key, like=None):
        self.key, self.port, self.like = key, 0, like
        self.paths, self.desks, self.beside, self.lock, self.last = {}, {}, {}, threading.RLock(), []
        self.seen = self.worked = time.time()
        self.known = None                    # a file that remembers the recipes, so an address works again after a restart

    def open(self, path):
        """Puts a recipe and the others of its folder on the table. Returns its name."""
        path = hand.first_of(Path(path)).resolve()
        if hand.load(path) is None:
            raise SystemExit(f'{path.name} is not a recipe.')
        for p in {path, *(q.resolve() for q in hand.recipes(path.parent))}:
            self.paths[name_of(p)] = p
        if self.known:
            self.known.write_text(json.dumps({n: str(p) for n, p in list(self.paths.items())[-60:]}, indent=1), encoding='utf-8')
        n = name_of(path)
        if n in self.desks:
            self.desks[n].again()
        return n

    def remember(self, file):
        self.known = file
        try:
            self.paths = {n: Path(p) for n, p in json.loads(file.read_text(encoding='utf-8')).items() if hand.load(p) is not None}
        except (OSError, ValueError):
            pass

    def desk(self, name):
        path = self.paths.get(name)
        if not path:
            return None
        with self.lock:
            if name not in self.desks:
                self.desks[name] = hand.Desk(path)
            if name not in self.last[-1:]:
                self.last = [n for n in self.last if n != name][-1:] + [name]
                for n, d in self.desks.items():              # only the last two keep their prepared layers: 500 MB each
                    if n not in self.last:
                        d.shelf.clear()
            self.worked = time.time()
            return self.desks[name]

    def others(self, name):
        """The other recipes of the same folder: [(name, what it is called)]."""
        path = self.paths[name]
        return sorted(((n, p.stem) for n, p in self.paths.items() if p.parent == path.parent and p.exists()), key=lambda t: t[1])

    def neighbours(self, tall):
        """Other channels' pictures as the check takes them, as small JPEGs."""
        if tall not in self.beside:
            pics, real = check._neighbours(8, 11, self.like, tall)
            if tall:
                pics = [p[round((p.shape[0] - p.shape[1] * 4 / 3) / 2):][:round(p.shape[1] * 4 / 3)] for p in pics]
                pics = [cv2.resize(p, (check.GRID, round(check.GRID * 4 / 3)), interpolation=cv2.INTER_AREA) for p in pics]
            self.beside[tall] = [hand.jpg(p, 92) for p in pics], real
        return self.beside[tall]

    def rest(self):
        """Nobody works on it: the prepared layers go, the recipes stay."""
        for d in self.desks.values():
            d.shelf.clear()


def page(table, name):
    desk = table.desk(name)
    tabs = table.others(name)
    data = {'r': name, 'tall': desk.tall, 'size': [desk.W, desk.H], 'name': desk.file.stem, 'tabs': tabs, 'beside': len(table.neighbours(desk.tall)[0]), 'real': table.neighbours(desk.tall)[1],
            'k': table.key, 'seconds': hand.SECONDS, 'folder': str(desk.folder)}
    data = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    return (asset('page.html').replace('/*CSS*/', asset('page.css')).replace('/*DATA*/', data).replace('/*JS*/', asset('page.js'))
            .replace('<!--TITLE-->', html.escape(desk.file.stem)))


def handler(table):
    class H(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'
        server_version = 'Gravity'
        sys_version = ''

        def log_message(self, *args):
            pass

        def _send(self, code, body=b'', kind='text/plain; charset=utf-8', extra=None):
            body = body.encode('utf-8') if isinstance(body, str) else body
            self.send_response(code)
            for k, v in {'Content-Type': kind, 'Content-Length': str(len(body)), 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff',
                         'Referrer-Policy': 'no-referrer', **(extra or {})}.items():
                self.send_header(k, v)
            self.end_headers()
            if self.command != 'HEAD':
                try:
                    self.wfile.write(body)
                except OSError:                              # he closed the page meanwhile
                    self.close_connection = True

        def _json(self, data, code=200):
            self._send(code, json.dumps(data, ensure_ascii=False), 'application/json; charset=utf-8')

        def _ours(self):
            return self.headers.get('Host', '') in (f'127.0.0.1:{table.port}', f'localhost:{table.port}')

        def _is(self, given):
            return secrets.compare_digest((given or '').encode(), table.key.encode())

        def _cookie(self):
            return any(k == COOKIE and self._is(v) for k, _, v in (part.strip().partition('=') for part in (self.headers.get('Cookie') or '').split(';')))

        def do_GET(self):
            if not self._ours():
                return self._send(403, 'wrong host')
            u = urlsplit(self.path)
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            if 'k' in q and not self._is(q['k']):
                return self._send(403, 'wrong key: open the address Gravity printed')
            if 'k' not in q and not self._cookie():
                return self._send(403, '<!doctype html><meta charset="utf-8"><title>Gravity</title><p style="font:18px system-ui;margin:15vh auto;max-width:520px">This address is '
                                       'missing its key, so the page stays closed. Click the whole address Gravity printed (it has <b>?k=</b> in it).</p>', 'text/html; charset=utf-8')
            if u.path == '/alive':
                return self._json({'code': CODE, 'port': table.port})
            table.seen = time.time()
            if u.path == '/' and q.get('r') in table.paths:
                try:
                    text = page(table, q['r'])
                except (SystemExit, Exception) as x:
                    return self._send(500, f'<!doctype html><meta charset="utf-8"><title>Gravity</title><p style="font:18px system-ui;margin:15vh auto;max-width:640px">'
                                           f'This recipe cannot be built: {html.escape(str(x))}</p>', 'text/html; charset=utf-8')
                cookie = {'Set-Cookie': f'{COOKIE}={table.key}; HttpOnly; SameSite=Strict; Path=/; Max-Age=2592000'} if 'k' in q else {}
                return self._send(200, text, 'text/html; charset=utf-8', {
                    'Content-Security-Policy': "default-src 'none'; img-src 'self' data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; "
                                               "base-uri 'none'; form-action 'none'; frame-ancestors 'none'", 'X-Frame-Options': 'DENY', **cookie})
            m = re.fullmatch(r'/beside/(tall|wide)/(\d)\.jpg', u.path)
            if m and int(m[2]) < len(table.neighbours(m[1] == 'tall')[0]):
                return self._send(200, table.neighbours(m[1] == 'tall')[0][int(m[2])], 'image/jpeg')
            if u.path == '/saved.jpg' and q.get('r') in table.desks and table.desks[q['r']].saved:
                return self._send(200, table.desks[q['r']].saved.read_bytes(), 'image/jpeg')
            return self._send(404, 'not here')

        do_HEAD = do_GET

        def do_POST(self):
            path = urlsplit(self.path).path
            try:
                n = int(self.headers.get('Content-Length') or 0)
            except ValueError:
                n = -1
            if not 0 < n <= MAX_BODY:
                self.close_connection = True
                return self._send(413, 'too big')
            raw = self.rfile.read(n)
            if not self._ours() or path not in ('/do', '/show', '/look', '/save', '/open', '/stop') or not self._is(self.headers.get('x-gravity')):
                return self._send(403, 'not here')
            origin = self.headers.get('Origin')
            if path in ('/open', '/stop'):                   # only Gravity itself: every browser says where it comes from
                if origin or self.headers.get('Sec-Fetch-Site'):
                    return self._send(403, 'not allowed')
            elif not (self._cookie() and origin in (f'http://127.0.0.1:{table.port}', f'http://localhost:{table.port}')
                      and self.headers.get('Sec-Fetch-Site', 'same-origin') == 'same-origin'):
                return self._send(403, 'not allowed')
            table.seen = time.time()
            if path == '/stop':
                self._send(200, 'bye')
                threading.Thread(target=self.server.shutdown, daemon=True).start()
                return None
            try:
                m = json.loads(raw.decode('utf-8'))
                if not isinstance(m, dict):
                    raise ValueError
            except ValueError:
                return self._send(400, 'not readable')
            try:
                if path == '/open':
                    return self._json({'r': table.open(str(m.get('path') or ''))})
                desk = table.desk(m.get('r')) if isinstance(m.get('r'), str) else None
                if not desk:
                    return self._send(404, 'this recipe is not open')
                return self._json({'/do': lambda: desk.do(m), '/show': desk.show, '/look': lambda: desk.look() or {'late': True}, '/save': desk.save}[path]())
            except SystemExit as x:
                return self._json({'cannot': str(x)}, 200 if path != '/open' else 400)
            except Exception as x:                           # the page says it, the program goes on
                return self._json({'cannot': f'That did not work ({type(x).__name__}).'})
    return H


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != 'nt'                    # on Windows "reuse" lets two programs share one address


def start(table, ports):
    """The server on the first free port. `ports`: [0] = any free one (the tests)."""
    for port in ports:
        try:
            httpd = Server(('127.0.0.1', port), handler(table))
            table.port = httpd.server_address[1]
            return httpd
        except OSError:
            continue
    raise SystemExit(f'No free place for the page ({ports[0]} to {ports[-1]}).')


def run_server():
    """`--serve`: the program behind the address."""
    doc = _known()
    table = Table(doc['key'], doc.get('like'))
    table.remember(home() / 'recipes.json')
    httpd = start(table, list(dict.fromkeys([doc.get('port') if doc.get('port') in PORTS else PORTS[0], *PORTS])))
    _keep({**doc, 'port': table.port, 'pid': os.getpid()})

    def watch():
        while time.time() - table.seen < IDLE_S:
            time.sleep(30)
            if time.time() - table.worked > REST_S:
                table.rest()
        httpd.shutdown()
    threading.Thread(target=watch, daemon=True).start()
    httpd.serve_forever()
    httpd.server_close()


def ask(doc, path, body=None, wait=5):
    """A question to the running program; None = nobody there."""
    if not doc.get('port') or not doc.get('key'):
        return None
    url = f'http://127.0.0.1:{doc["port"]}{path}' + (f'?k={doc["key"]}' if body is None else '')
    req = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(), headers={'x-gravity': doc['key']})
    try:
        with urllib.request.urlopen(req, timeout=wait) as r:
            return r.read().decode('utf-8')
    except (OSError, urllib.error.URLError, ValueError):
        return None


def stop():
    """Ends the program. True when there was one."""
    return ask(_known(), '/stop', {}) is not None


def ensure(like=None):
    """The program runs, with today's code. Returns what is known about it."""
    doc = _known()
    if not doc.get('key'):
        doc['key'] = secrets.token_urlsafe(24)
    alive = ask(doc, '/alive')
    if alive and (json.loads(alive).get('code') != CODE or like != doc.get('like')):
        stop()
        time.sleep(0.6)
        alive = None
    if alive:
        return doc
    _keep({**doc, 'like': like})
    cmd = [sys.executable, '-X', 'utf8', '-m', 'gravity.page', '--serve']
    kw = {'cwd': str(config.ROOT), 'stdin': subprocess.DEVNULL, 'stdout': subprocess.DEVNULL, 'stderr': subprocess.DEVNULL, 'close_fds': True}
    if os.name == 'nt':                                      # no window of its own, and it stays when the window that started it closes
        quiet = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
        try:
            subprocess.Popen(cmd, creationflags=quiet | subprocess.CREATE_BREAKAWAY_FROM_JOB, **kw)
        except OSError:
            subprocess.Popen(cmd, creationflags=quiet, **kw)
    else:
        subprocess.Popen(cmd, start_new_session=True, **kw)
    for _ in range(80):
        time.sleep(0.25)
        doc = _known()
        if ask(doc, '/alive'):
            return doc
    raise SystemExit('The page did not start. Try again; if it stays like this, tell Claude.')


def show(where, like=None, browser=False):
    """The address of the page for a recipe or a thumbnail's folder."""
    path = hand.find(where)
    doc = ensure(like)
    said = ask(doc, '/open', {'path': str(path)}, 60)
    if not said:
        raise SystemExit(f'The page could not open {path.name}.')
    link = f'http://127.0.0.1:{doc["port"]}/?k={doc["key"]}&r={json.loads(said)["r"]}'
    print(f'Finish {path.stem} by hand (click the address, or copy it into your browser):\n\n  {link}\n\n'
          'Click a piece, drag it, turn the mouse wheel for its size. The ? on the page lists the keys. Ctrl+S saves your version beside the first one.')
    if hand.hand_of(path).exists():
        print(f'It opens with your own version ({hand.hand_of(path).name}); the first one is still there.')
    if browser:
        import webbrowser
        webbrowser.open(link)
    return link


if __name__ == '__main__':
    if '--serve' in sys.argv:
        run_server()
