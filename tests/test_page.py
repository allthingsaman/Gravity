"""The page to finish a thumbnail by hand (GR-002, phase 5), without a browser: every step on a made-up recipe (Ram in front of a sky, two of Raavan's
brothers in strips), undo, what goes along with a piece, what is said, how his version is saved beside the first one, and the lock on the door: the key, the
host, the place a request comes from, and no way to any file. No fixed port, no window, nothing from the internet."""
import contextlib
import copy
import http.client
import io
import json
import threading
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from gravity import check, cli, compose, config, guards, hand, page
from gravity.pictures import read, write
from tests.test_guards import Guarded
from tests.test_layouts import brother


class ByHand(Guarded):
    def setUp(self):
        super().setUp()
        self.first = self.lanka()
        self.file = self.dir / 'lanka.json'
        self.file.write_text(json.dumps(self.first), encoding='utf-8')

    def lanka(self):
        r = self.recipe(at=[0.40, 0.62], eye_distance=0.085)
        r['layers'][1:1] = [{'kind': 'picture', 'picture': 'brother.png', 'who': 'the brother', 'width': 0.5, 'anchor': [0.3, 0.3], 'at': [0.75, 0.3], 'align': 'right', 'fade_left': 0.05}]
        r['layers'] += [{'kind': 'light', 'mode': 'lift', 'at': [0.41, 0.60], 'size': [0.05, 0.1], 'strength': 0.2},
                        {'kind': 'light', 'mode': 'shade', 'at': [0.95, 0.5], 'size': [0.3, 0.8], 'strength': 0.2}]
        r['words'] = [{'text': 'LANKA CHALO', 'size': 0.12, 'at': [0.03, 0.05]}]
        write(self.dir / 'brother.png', brother((60, 60, 200)))
        return r

    def desk(self):
        d = hand.Desk(self.file)
        self.ids = {L.get('who') or L['kind']: L['_id'] for L in d.recipe['layers'] if L['kind'] != 'light'}
        return d

    def step(self, d, what, who=None, **more):
        r = d.do({'do': what, **({'piece': self.ids.get(who, who)} if who else {}), **more})
        self.assertNotIn('cannot', r, r.get('cannot'))
        return r

    def layer(self, d, who):
        return next(L for L in d.recipe['layers'] if L['_id'] == self.ids[who])


class Steps(ByHand):
    def test_a_piece_moves_with_the_light_that_lies_on_it_and_nothing_else(self):
        d = self.desk()
        self.step(d, 'move', 'Ram', dx=0.1, dy=-0.02)
        self.assertEqual(self.layer(d, 'Ram')['at'], [0.5, 0.6])
        self.assertEqual([L['at'] for L in d.recipe['layers'] if L['kind'] == 'light'], [[0.51, 0.58], [0.95, 0.5]])
        self.assertEqual(self.layer(d, 'the brother')['align'], 'right')
        self.assertEqual(hand.clean(d.recipe)['words'], self.first['words'])

    def test_a_picture_that_sticks_to_the_edge_starts_from_where_it_is_seen(self):
        d = self.desk()
        self.step(d, 'move', 'the brother', dx=-0.1, dy=0)
        L = self.layer(d, 'the brother')
        self.assertNotIn('align', L)
        self.assertAlmostEqual(L['at'][0], 0.5 + 0.3 * 0.5 - 0.1, delta=0.01)                            # its anchor: 30 % into a picture of half the width at the right edge

    def test_a_drag_is_one_step_back_however_many_moves_it_had(self):
        d = self.desk()
        for dx in (0.02, 0.05, 0.08):
            self.step(d, 'move', 'Ram', dx=dx, dy=0, hold='h1')
        self.assertEqual(self.layer(d, 'Ram')['at'][0], 0.48)
        self.step(d, 'size', 'Ram', times=1.1, hold='h2')
        self.assertEqual(self.step(d, 'undo')['undo'], 1)
        r = self.step(d, 'undo')
        self.assertEqual(hand.clean(d.recipe), self.first)
        self.assertEqual((r['undo'], r['redo'], r['changed']), (0, 2, False))
        self.step(d, 'redo')
        self.assertEqual(self.layer(d, 'Ram')['at'][0], 0.48)
        self.assertEqual(d.do({'do': 'redo'}).get('cannot'), None)
        self.assertIn('Nothing', d.do({'do': 'redo'})['cannot'])

    def test_a_piece_grows_round_its_own_point_and_its_light_with_it(self):
        d = self.desk()
        self.step(d, 'size', 'Ram', times=1.2)
        self.assertAlmostEqual(self.layer(d, 'Ram')['eye_distance'], 0.102)
        light = next(L for L in d.recipe['layers'] if L.get('mode') == 'lift')
        self.assertAlmostEqual(light['at'][0], 0.40 + 0.01 * 1.2, delta=1e-3)
        self.assertAlmostEqual(light['size'][0], 0.06)
        self.assertEqual(self.layer(d, 'Ram')['at'], [0.40, 0.62])

    def test_mirrored_twice_is_as_before_and_the_face_stays_where_it_is(self):
        d = self.desk()
        self.step(d, 'mirror', 'the brother')
        L = self.layer(d, 'the brother')
        self.assertTrue(L['mirror'])
        self.assertEqual((L['anchor'], L.get('fade_left'), L['fade_right']), ([0.7, 0.3], None, 0.05))
        self.step(d, 'mirror', 'the brother')
        self.assertEqual(hand.clean(d.recipe), self.first)
        self.assertIn('read', d.do({'do': 'mirror', 'piece': 'w0'})['cannot'])

    def test_forward_and_back_with_its_lights_never_under_the_background(self):
        d = self.desk()
        self.step(d, 'order', 'the brother', way=1)
        self.assertEqual([L.get('who') or L.get('mode') or L['kind'] for L in d.recipe['layers']], ['backdrop', 'Ram', 'lift', 'the brother', 'shade'])
        self.assertIn('front', d.do({'do': 'order', 'piece': self.ids['the brother'], 'way': 1})['cannot'])
        self.step(d, 'order', 'Ram', way=1)
        self.assertEqual([L.get('who') or L.get('mode') or L['kind'] for L in d.recipe['layers']], ['backdrop', 'the brother', 'Ram', 'lift', 'shade'])
        self.assertIn('back', d.do({'do': 'order', 'piece': self.ids['the brother'], 'way': -1})['cannot'])

    def test_hidden_with_its_light_and_shown_again(self):
        d = self.desk()
        r = self.step(d, 'hide', 'Ram')
        self.assertEqual([L.get('hide') for L in d.recipe['layers']], [None, None, True, True, None])
        self.assertTrue(next(p for p in r['pieces'] if p['name'] == 'Ram')['hidden'])
        self.step(d, 'hide', 'Ram')
        self.assertEqual(hand.clean(d.recipe), self.first)

    def test_lighter_is_measured_from_how_it_was(self):
        d = self.desk()
        self.step(d, 'light', 'Ram', times=1.25)
        self.assertAlmostEqual(self.layer(d, 'Ram')['brightness'], 1.3)
        r = self.step(d, 'light', 'Ram', times=0.8)
        self.assertAlmostEqual(self.layer(d, 'Ram')['brightness'], 0.832)
        self.assertAlmostEqual(next(p for p in r['pieces'] if p['name'] == 'Ram')['light'], 0.8)

    def test_words_typed_coloured_added_and_too_long(self):
        d = self.desk()
        self.step(d, 'colour', 'w0', word=1)
        self.assertEqual(d.recipe['words'][0]['text'], 'LANKA *CHALO*')
        self.step(d, 'text', 'w0', text=' AAJ   *LANKA* ')
        self.assertEqual(d.recipe['words'][0]['text'], 'AAJ *LANKA*')                                   # the second word keeps the colour
        self.step(d, 'colour', 'w0', colour=[255, 255, 255])
        self.assertEqual(d.recipe['words'][0]['second'], [255, 255, 255])
        self.assertIn('colour', d.do({'do': 'colour', 'piece': 'w0', 'colour': [1, 2, 3]})['cannot'])
        r = self.step(d, 'text', 'w0', text='AAJ LANKA MEIN BAHUT BADI AAG LAGI HAI')
        self.assertTrue(d.recipe['words'][0]['fit'])
        self.assertLessEqual(next(p for p in r['pieces'] if p['id'] == 'w0')['box'][2], 1)
        self.step(d, 'text', 'w0', text='')
        self.assertTrue(d.recipe['words'][0]['hide'])
        r = self.step(d, 'add')
        self.assertEqual([p['text'] for p in r['pieces'] if p['kind'] == 'words'][-1], 'NEW WORDS')

    def test_a_line_grows_round_its_middle(self):
        d = self.desk()
        box = next(p for p in d.pieces() if p['id'] == 'w0')['box']
        now = next(p for p in self.step(d, 'size', 'w0', times=1.4)['pieces'] if p['id'] == 'w0')['box']
        self.assertAlmostEqual((box[2] - box[0]) * 1.4, now[2] - now[0], delta=0.03)
        self.assertAlmostEqual(box[0] + box[2], now[0] + now[2], delta=0.03)

    def test_what_does_not_go_is_said_and_nothing_changes(self):
        d = self.desk()
        for m in ({'do': 'move', 'piece': self.ids['the brother'], 'dx': 2, 'dy': 0}, {'do': 'size', 'piece': self.ids['Ram'], 'times': 'big'}, {'do': 'move', 'piece': 'p99', 'dx': 0, 'dy': 0},
                  {'do': 'move', 'piece': self.ids['backdrop'], 'dx': 0.1, 'dy': 0}, {'do': 'open', 'path': 'C:/'}, {'do': 'undo'}, {'do': 'move', 'piece': self.ids['Ram'], 'dx': float('nan'), 'dy': 0}):
            r = d.do(m)
            self.assertIn('cannot', r)
            self.assertNotIn('Traceback', r['cannot'])
            self.assertEqual((hand.clean(d.recipe), r['undo']), (self.first, 0))

    def test_a_photo_in_a_strip_moves_inside_it_and_always_fills_it(self):
        self.first['layers'][1] = {'kind': 'strips', 'box': [0.5, 0, 1, 1], 'strips': [{'picture': 'brother.png', 'who': 'one'}, {'picture': 'brother.png', 'who': 'two'}]}
        self.file.write_text(json.dumps(self.first), encoding='utf-8')
        d = self.desk()
        self.step(d, 'move', 'p1.0', dx=0.05, dy=0)
        a = d.recipe['layers'][1]['strips'][0]['anchor'][0]
        self.step(d, 'move', 'p1.0', dx=3, dy=0)                                                         # as far as the photo reaches
        self.step(d, 'move', 'p1.0', dx=-0.05, dy=0)                                                     # and back at once, no way for nothing
        b = d.recipe['layers'][1]['strips'][0]['anchor'][0]
        self.assertLess(b, a)
        self.assertGreater(b, 0)
        self.step(d, 'size', 'p1.1', times=1.5)
        self.assertEqual(d.recipe['layers'][1]['strips'][1]['size'], 1.5)
        self.step(d, 'order', 'p1.0', way=1)
        self.assertEqual([s['who'] for s in d.recipe['layers'][1]['strips']], ['two', 'one'])
        self.assertIn('two', d.do({'do': 'hide', 'piece': 'p1.0'})['cannot'])                           # a row needs two


class Look(ByHand):
    def test_the_page_shows_the_builders_own_picture(self):
        d = self.desk()
        self.step(d, 'move', 'Ram', dx=0.05, dy=0)
        with mock.patch.object(hand, 'as_link', side_effect=lambda img, q=0: img):
            quick, fine = d.show()['picture'], d.look()['picture']
        want = np.asarray(compose.build(hand.clean(d.recipe), self.dir)[0])[..., ::-1]
        self.assertEqual((quick.shape, fine.shape), ((360, 640, 3), (720, 1280, 3)))
        self.assertLess(np.abs(fine.astype(int) - want).max(), 3)                                        # this recipe is 1280 wide: the very same picture

    def test_the_small_notes(self):
        d = self.desk()
        self.assertEqual(d.look()['notes'], [])
        self.step(d, 'move', 'w0', dx=0.3, dy=0.35)
        notes = ' '.join(d.look()['notes'])
        self.assertIn('touch the head (Ram)', notes)
        self.step(d, 'move', 'w0', dx=0.6, dy=0.4)
        notes = ' '.join(d.look()['notes'])
        self.assertIn('run out of the picture', notes)
        self.assertIn('length', notes)
        self.set(shirt='stripes')                                                                        # (its last row makes streaks; plain cloth does not)
        self.step(d, 'size', 'Ram', times=0.5)
        self.step(d, 'move', 'Ram', dx=0, dy=-0.3)
        self.assertIn('Ram: the photo ends inside the picture (bottom). Move it down', ' '.join(d.look()['notes']))

    def test_letters_the_font_does_not_have(self):
        with mock.patch.object(hand.words, 'unknown', return_value='क'):
            self.assertIn('does not have: क', ' '.join(self.desk().look()['notes']))

    def test_a_look_nobody_waits_for_gives_way(self):
        d = self.desk()
        real = compose.build

        def slow(*a, **k):
            if not k.get('quick'):
                d.turn += 1                          # he moves something meanwhile
            return real(*a, **k)
        self.step(d, 'move', 'Ram', dx=0.01, dy=0)
        with mock.patch.object(compose, 'build', side_effect=slow):
            self.assertIsNone(d.look())

    def test_a_cover_shows_its_cuts(self):
        self.first.update(shape='vertical')
        del self.first['size']
        self.first['layers'][2].update(eye_distance=0.17, at=[0.5, 0.6])
        self.file.write_text(json.dumps(self.first), encoding='utf-8')
        with mock.patch.object(hand.shape, 'COVER', (540, 960)):
            d = self.desk()
            self.assertEqual([c[0] for c in d.look()['cuts']], ['3:4', '4:5', '1:1'])
            self.step(d, 'text', 'w0', text='LANKA')
            self.assertIn('cut at', ' '.join(d.look()['notes']))                                         # its words stand near the top


class Saved(ByHand):
    def test_his_version_lies_beside_the_first_one(self):
        before = self.file.read_bytes()
        self.set(shirt='stripes')
        d = self.desk()
        self.step(d, 'size', 'Ram', times=0.5)
        self.step(d, 'move', 'Ram', dx=0.05, dy=-0.25)
        r = d.save()
        self.assertEqual(self.file.read_bytes(), before)
        mine = json.loads((self.dir / 'lanka-by-hand.json').read_text(encoding='utf-8'))
        self.assertFalse([k for L in mine['layers'] for k in L if k.startswith('_')])
        self.assertEqual(mine['layers'][2]['at'], [0.45, 0.37])
        self.assertEqual(Path(r['file']).name, 'thumbnail-lanka-by-hand.jpg')
        self.assertEqual(read(r['file']).shape, (720, 1280, 3))
        self.assertIn('Ram: the photo ends inside the picture (bottom). Move it down or make it larger.', [f[1] for f in r['found']])    # told, and saved all the same
        self.assertFalse(r['changed'])

    def test_it_opens_again_with_his_version_and_the_one_of_another_day_stays(self):
        d = self.desk()
        self.step(d, 'move', 'Ram', dx=0.05, dy=0)
        d.save()
        self.step(d, 'move', 'Ram', dx=0.05, dy=0)
        d.save()                                                                                         # the same sitting: the same file
        self.assertEqual(sorted(p.name for p in self.dir.glob('*by-hand*.json')), ['lanka-by-hand.json', 'thumbnail-lanka-by-hand.facts.json'])
        d = self.desk()
        self.assertEqual(self.layer(d, 'Ram')['at'][0], 0.5)
        self.step(d, 'first')
        self.assertEqual(hand.clean(d.recipe), self.first)
        self.step(d, 'undo')
        self.step(d, 'move', 'Ram', dx=0.01, dy=0)
        d.save()
        self.assertEqual(json.loads((self.dir / 'lanka-by-hand-1.json').read_text(encoding='utf-8'))['layers'][2]['at'][0], 0.5)
        self.assertEqual(hand.recipes(self.dir), [self.file])

    def test_what_he_names(self):
        for where in (self.file, self.dir):
            self.assertEqual(hand.find(where), self.file.resolve())
        (self.dir / 'lanka-by-hand.json').write_text(json.dumps(self.first), encoding='utf-8')
        self.assertEqual(hand.find(self.dir / 'lanka-by-hand.json'), self.file.resolve())
        (self.dir / 'facts.json').write_text('{"a": 1}', encoding='utf-8')
        empty = self.dir / 'empty'
        empty.mkdir()
        for bad in (self.dir / 'facts.json', self.dir / 'none.json', empty):
            with self.assertRaises(SystemExit):
                hand.find(bad)

    def test_a_file_somebody_else_changed_is_read_again_unless_his_work_waits(self):
        d = self.desk()
        other = copy.deepcopy(self.first)
        other['words'][0]['text'] = 'SETU'
        d.read_at = [0, 0]
        self.file.write_text(json.dumps(other), encoding='utf-8')
        self.step(d, 'move', 'Ram', dx=0.05, dy=0)
        d.again()
        self.assertEqual(d.recipe['words'][0]['text'], 'LANKA CHALO')
        self.step(d, 'undo')
        d.again()
        self.assertEqual(d.recipe['words'][0]['text'], 'SETU')


class Door(ByHand):
    def setUp(self):
        super().setUp()
        self.table = page.Table('the-key')
        with mock.patch.object(check, '_neighbours', return_value=([np.zeros((180, 320, 3), np.uint8)] * 8, True)):
            self.table.neighbours(False)
        self.httpd = page.start(self.table, [0])
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.addCleanup(self.httpd.server_close)
        self.addCleanup(self.httpd.shutdown)
        self.r = self.table.open(self.file)
        self.home = f'http://127.0.0.1:{self.table.port}'

    def ask(self, path, body=None, **head):
        c = http.client.HTTPConnection('127.0.0.1', self.table.port, timeout=60)
        head = {k.replace('_', '-'): v for k, v in head.items()}
        c.request('GET' if body is None else 'POST', path, None if body is None else json.dumps(body), head)
        r = c.getresponse()
        text = r.read()
        c.close()
        return r.status, text, r

    def page_asks(self, path, body, **more):
        return self.ask(path, {'r': self.r, **body}, **{'Cookie': f'{page.COOKIE}=the-key', 'x_gravity': 'the-key', 'Origin': self.home, **more})

    def test_only_with_the_key(self):
        self.assertEqual(self.ask(f'/?r={self.r}')[0], 403)
        self.assertEqual(self.ask(f'/?k=wrong&r={self.r}')[0], 403)
        self.assertEqual(self.ask(f'/?k=the-key&r={self.r}', Host='evil.example')[0], 403)
        code, text, r = self.ask(f'/?k=the-key&r={self.r}')
        self.assertEqual(code, 200)
        self.assertIn('HttpOnly; SameSite=Strict', r.getheader('Set-Cookie'))
        self.assertIn("default-src 'none'", r.getheader('Content-Security-Policy'))
        self.assertIn(b'lanka', text)
        self.assertNotRegex(text.decode('utf-8'), r'(src|href)="?https?:')                               # nothing from the internet
        self.assertEqual(self.ask(f'/?r={self.r}', Cookie=f'{page.COOKIE}=the-key')[0], 200)

    def test_a_step_and_its_picture(self):
        code, text, _ = self.page_asks('/do', {'do': 'hide', 'piece': 'p2'})
        d = json.loads(text)
        self.assertEqual(code, 200)
        self.assertTrue(d['picture'].startswith('data:image/jpeg;base64,'))
        self.assertTrue(d['changed'])
        self.assertIn('notes', json.loads(self.page_asks('/look', {})[1]))
        self.assertEqual(self.ask(f'/saved.jpg?r={self.r}&k=the-key')[0], 404)
        self.assertIn('lanka-by-hand', json.loads(self.page_asks('/save', {})[1])['recipe'])
        self.assertEqual(self.ask(f'/saved.jpg?r={self.r}&k=the-key')[0], 200)

    def test_no_other_page_and_no_other_place(self):
        m = {'do': 'hide', 'piece': 'p2'}
        self.assertEqual(self.page_asks('/do', m, Origin='http://evil.example')[0], 403)
        self.assertEqual(self.page_asks('/do', m, x_gravity='wrong')[0], 403)
        self.assertEqual(self.page_asks('/do', m, Cookie='')[0], 403)
        self.assertEqual(self.page_asks('/open', {'path': str(self.file)})[0], 403)                      # a page never opens a file
        self.assertEqual(self.page_asks('/stop', {})[0], 403)
        self.assertEqual(self.page_asks('/do', {**m, 'r': '../lanka'})[0], 404)
        for path in ('/lanka.json', '/ram.png', '/../lanka.json', '/%2e%2e/lanka.json', f'/{self.file}', '/beside/wide/9.jpg', '/beside/wide/../../ram.png', '/saved.jpg?r=../x'):
            self.assertEqual(self.ask(path.replace(' ', '%20'), Cookie=f'{page.COOKIE}=the-key')[0], 404, path)
        self.assertEqual(self.ask('/beside/wide/3.jpg', Cookie=f'{page.COOKIE}=the-key')[0], 200)
        self.assertEqual(self.page_asks('/do', {'x': 'y' * page.MAX_BODY})[0], 413)
        self.assertEqual(hand.clean(self.table.desk(self.r).recipe), self.first)

    def test_it_listens_on_this_computer_only(self):
        self.assertEqual(self.httpd.server_address[0], '127.0.0.1')
        self.assertFalse(set(page.PORTS) & set(range(8700, 8791)))                                       # EditKaro's

    def test_gravity_opens_a_recipe_and_an_address_lives_on(self):
        self.assertEqual(json.loads(self.ask('/open', {'path': str(self.file)}, x_gravity='the-key')[1])['r'], self.r)
        self.assertEqual(self.ask('/open', {'path': str(self.dir / 'none.json')}, x_gravity='the-key')[0], 400)
        kept = self.dir / 'recipes-on-the-page.txt'
        self.table.known = kept
        self.table.open(self.file)
        later = page.Table('the-key')
        later.remember(kept)
        self.assertEqual(later.paths, {self.r: self.file.resolve()})

    def test_only_the_last_two_recipes_keep_their_layers_in_memory(self):
        table = page.Table('k')
        for n in range(3):
            (self.dir / f'try-{n}.json').write_text(json.dumps(self.first), encoding='utf-8')
        names = [table.open(self.dir / f'try-{n}.json') for n in range(3)]
        for n in names:
            table.desk(n).shelf.put('a', np.zeros(4))
        kept = lambda: [table.desks[n].shelf.get('a') is not None for n in names]
        self.assertEqual(kept(), [False, True, True])
        table.desk(names[1])                                 # going back and forth between two loses nothing
        table.desk(names[2])
        self.assertEqual(kept(), [False, True, True])

    def test_the_command_prints_one_address_and_opens_nothing(self):
        said = io.StringIO()
        doc = {'port': self.table.port, 'key': 'the-key'}
        with mock.patch.object(page, 'ensure', return_value=doc), mock.patch('webbrowser.open') as opened, contextlib.redirect_stdout(said):
            self.assertEqual(cli.main(['page', str(self.dir)]), 0)
        opened.assert_not_called()
        self.assertEqual(said.getvalue().count('http://'), 1)
        self.assertIn(f'{self.home}/?k=the-key&r={self.r}', said.getvalue())


class Findings(unittest.TestCase):
    def test_in_simple_words_and_only_what_matters(self):
        say = lambda guard, how, who, what='': {'guard': guard, 'how': how, 'who': who, 'what': what, 'fix': 'technical'}
        got = hand.plain_findings([say('face', 'stop', 'the owner'), say('hand', 'ask', 'Ram'), say('end', 'stop', 'Ram', 'the photo ends at 90 % of the height (bottom)'), say('light', 'ok', 'Ram')])
        self.assertEqual(got, [['stop', 'You: the face is blurred.'], ['ask', 'Ram: is that a blurred hand? Look at it at full size.'],
                               ['stop', 'Ram: the photo ends inside the picture (bottom). Move it down or make it larger.']])


if __name__ == '__main__':
    unittest.main()
