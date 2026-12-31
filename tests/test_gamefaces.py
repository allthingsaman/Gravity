"""Official pictures of a game's character: found, sorted by feeling and size, drawn art never a guide. A made-up game about the
Ramayan, faces drawn by code; the pages are answered by the test, never by the internet."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import cv2
import numpy as np

from gravity import alike, cli, config, feeling, gamefaces, origin
from gravity.pictures import write
from tests.test_alike import RAAVAN, RAM, _model_is_here, drawn_face

WIKI = 'https://pages.example/w/Ram'
GAME, WHO = 'Lanka Ka Yudh', 'Ram Of Ayodhya'


def _scene(*faces):
    img = np.full((600, 1000, 3), (120, 110, 90), np.uint8)
    for x, y, h, f in faces:
        w = int(h * 400 / 480)
        img[y:y + h, x:x + w] = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA)
    return img


def _png(img):
    return cv2.imencode('.png', img)[1].tobytes()


PICS = {'RamPortrait.png': _scene((300, 60, 480, drawn_face(**RAM))),
        'Ram-Screenshot-Bridge.png': _scene((100, 200, 260, drawn_face(mouth=0.8)), (600, 40, 480, drawn_face(**RAAVAN))),
        'Artwork-Ram.png': _scene((300, 60, 460, drawn_face(mouth=0.9))),
        'Raavan-Screenshot.png': _scene((300, 60, 480, drawn_face(**RAAVAN))),
        'Bridge.png': _scene()}


class Reading(unittest.TestCase):
    def test_the_name_and_the_page_say_drawn_or_playing(self):
        self.assertEqual(gamefaces.kind_of('Artwork-Ram-LKY'), 'art')
        self.assertEqual(gamefaces.kind_of('RamBridge', 'Loading Screens'), 'art')
        self.assertEqual(gamefaces.kind_of('Official Screenshot Ram'), 'playing')
        self.assertEqual(gamefaces.kind_of('Ram-InGame'), 'playing')
        self.assertEqual(gamefaces.kind_of('Ram-at-the-party'), '?')

    def test_the_character_is_the_face_that_comes_back(self):
        def v(*a):
            a = np.array(a, float)
            return a / np.linalg.norm(a)
        ram, ram2, raavan, guard = v(1, 0, 0), v(1, .3, 0), v(0, 1, 0), v(0, 0, 1)
        his = gamefaces.the_same_one([[raavan, ram], [ram2], [guard, ram], [guard]], {0, 1})
        self.assertEqual({i: k for i, (k, _) in his.items()}, {0: 1, 1: 0, 2: 1})
        self.assertEqual(gamefaces.the_same_one([[], []], set()), {})

    def test_the_owners_own_files_are_not_taken(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(config, 'games', return_value=Path(d)):
            with self.assertRaises(SystemExit) as e:
                gamefaces._pages(GAME, WHO, ['D:/streams/last-night.mp4'])
            self.assertIn('never from a recording', str(e.exception))

    def test_pictures_named_after_them_and_played_come_first(self):
        pics = [{'name': 'Bridge.png', 'kind': 'playing'}, {'name': 'Artwork-Ram.png', 'kind': 'art'},
                {'name': 'Ram-Screenshot.png', 'kind': 'playing'}, {'name': 'RamOfAyodhya.png', 'kind': '?'}]
        self.assertEqual([p['name'] for p in gamefaces._order(pics, WHO)],
                         ['RamOfAyodhya.png', 'Ram-Screenshot.png', 'Artwork-Ram.png', 'Bridge.png'])
        pics[0]['asked'] = True                                             # from the page named just now: the scene he plays in this video
        self.assertEqual(gamefaces._order(pics, WHO)[0]['name'], 'Bridge.png')


class Origin(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_copy_of_an_actor_is_still_the_actor(self):
        origin.mark(self.dir / 'still-12.jpg', **{'from': 'film', 'who': 'Lanka Dahan'})
        origin.made(self.dir / 'big.png', self.dir / 'still-12.jpg', 'sharpen')
        origin.made(self.dir / 'big-cut.png', self.dir / 'big.png', 'cut')
        self.assertEqual(origin.of(self.dir / 'big-cut.png')['from'], 'film')
        with self.assertRaises(SystemExit) as e:
            origin.face_may_change(self.dir / 'big-cut.png', game_character=True)        # saying "a game" does not help
        self.assertIn('real actor', str(e.exception))

    def test_the_owners_face_and_drawn_art_and_a_stranger_are_refused(self):
        origin.mark(self.dir / 'me.jpg', **{'from': 'owner'})
        origin.mark(self.dir / 'art.jpg', **{'from': 'game', 'kind': 'art'})
        origin.mark(self.dir / 'play.jpg', **{'from': 'game', 'kind': 'playing'})
        for name, word in (('me.jpg', 'his real face'), ('art.jpg', 'key art'), ('found.jpg', 'where found.jpg comes from')):
            with self.assertRaises(SystemExit) as e:
                origin.face_may_change(self.dir / name)
            self.assertIn(word, str(e.exception))
        origin.face_may_change(self.dir / 'play.jpg')
        origin.face_may_change(self.dir / 'found.jpg', game_character=True)

    def test_old_folders_are_understood(self):
        (self.dir / 'stills.json').write_text('{}')
        self.assertEqual(origin.of(self.dir / 'still-3.jpg')['from'], 'film')
        self.assertEqual(origin.of(self.dir / 'smoke.jpg')['from'], '')
        with mock.patch.object(config, 'settings', return_value={'face_bank': str(self.dir)}):
            self.assertEqual(origin.of(self.dir / 'smoke.jpg')['from'], 'owner')


@unittest.skipUnless(_model_is_here(), 'the small face models are not on this computer')
class Fetching(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.said = []
        pages = {str(100 + i): {'title': 'File:' + n, 'imageinfo': [{'url': f'https://pages.example/{n}', 'width': 1000, 'height': 600,
                                                                    'mime': 'image/png'}],
                                'categories': [{'title': 'Category:Screenshots'}] if n == 'RamPortrait.png' else []} for i, n in enumerate(PICS)}

        def get(url, *a, **k):
            if url == WIKI:
                return (b'<link rel="EditURI" type="application/rsd+xml" href="https://pages.example/api.php?action=rsd">'
                        b'"wgPageName":"Ram"')
            if 'api.php' in url:
                return json.dumps({'query': {'pages': pages}}).encode()
            if 'storesearch' in url:
                return b'{"items": []}'
            return _png(PICS[url.split('/')[-1]])
        self.on = [mock.patch.object(gamefaces, '_get', side_effect=get), mock.patch.object(gamefaces, 'WAIT', 0),
                   mock.patch.object(gamefaces, 'SAME', 0.85),        # faces drawn by code are closer to each other than a game's
                   mock.patch.object(config, 'games', return_value=Path(self.tmp.name)),
                   mock.patch.object(feeling, 'look', return_value={'feeling': 'anger', 'sure': 0.9})]
        for o in self.on:
            o.start()

    def tearDown(self):
        for o in self.on:
            o.stop()
        self.tmp.cleanup()

    def test_fetched_sorted_corrected_and_remembered(self):
        d = gamefaces.fetch(GAME, WHO, [WIKI], say=self.said.append)
        by = {r['name']: r for r in d['pictures']}
        self.assertEqual(len(by), 5)
        self.assertGreater(by['Ram-Screenshot-Bridge.png']['face'][0], 80)
        self.assertLess(by['Ram-Screenshot-Bridge.png']['face'][0], 400)            # Ram, not the bigger Raavan beside him
        self.assertNotIn('face', by['Raavan-Screenshot.png'])
        self.assertNotIn('face', by['Bridge.png'])
        self.assertEqual(by['Artwork-Ram.png']['kind'], 'art')
        folder, hits, rows = gamefaces.with_feeling(GAME, WHO, 'anger')
        self.assertTrue((folder / 'faces.jpg').exists())
        self.assertEqual({r['name'] for r in hits}, {'RamPortrait.png', 'Ram-Screenshot-Bridge.png'})        # never the art
        self.assertEqual(origin.of(folder / by['Artwork-Ram.png']['file'])['kind'], 'art')
        n = by['RamPortrait.png']['n']
        gamefaces.correct(GAME, WHO, not_them=[n], say=self.said.append)
        self.assertEqual({r['name'] for r in gamefaces.with_feeling(GAME, WHO, 'anger')[1]}, {'Ram-Screenshot-Bridge.png'})
        again = gamefaces.fetch(GAME, WHO, say=self.said.append)                    # the page is known, nothing twice
        self.assertEqual(len(again['pictures']), 5)
        self.assertNotIn(n, [r['n'] for r in gamefaces.with_feeling(GAME, WHO, 'anger')[2]])

    def test_a_place_is_kept_without_looking_for_faces(self):
        d = gamefaces.fetch(GAME, 'The Bridge', [WIKI], place=True, say=self.said.append)
        self.assertEqual(len(d['pictures']), 5)
        self.assertFalse(any(r.get('face') for r in d['pictures']))
        self.assertTrue((gamefaces.folder_of(GAME, 'The Bridge') / 'faces.jpg').exists())

    def test_the_command(self):
        with self.assertRaises(SystemExit) as e:
            cli.main(['faces', '--game', GAME])
        self.assertIn('--from', str(e.exception))
        with self.assertRaises(SystemExit) as e:
            cli.main(['faces'])
        with mock.patch.object(gamefaces, 'correct') as c:
            cli.main(['faces', '--game', GAME, WHO, '--playing', '2', '5', '--not-them', '7'])
            self.assertEqual(c.call_args.args, (GAME, WHO, [2, 5], [], [7]))


if __name__ == '__main__':
    unittest.main()
