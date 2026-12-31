"""The feeling on a face: a real picture first, else the nearest one moved, the strongest that is still them and no rubber.
The mover itself is played by the test (faces of the made-up Ram, drawn by code): no card, no tool, no internet."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import cv2
import numpy as np

from gravity import cli, config, gamefaces, mover, origin
from gravity.pictures import read, write
from tests.test_alike import RAAVAN, RAM, _model_is_here, drawn_face

SPEC = {'jaw': 1.15, 'open': 0.8, 'eyes': ['a', 1.0], 'mouth': ['b', 0.5]}


def t(eyes, mouth, number=0.9, longer=1.05, mouth_open=0.5, eyes_open=0.5):
    return {'eyes': eyes, 'mouth': mouth, 'number': number, 'longer': longer, 'mouth_open': mouth_open, 'eyes_open': eyes_open}


class Choosing(unittest.TestCase):
    def test_the_strongest_that_is_still_them_and_no_rubber(self):
        tries = [t(1, 1.2, longer=1.3), t(1, 1.0, number=0.6), t(1, 0.85), t(0.75, 0.85), t(1, 0.55)]
        self.assertIs(mover.choose(tries, SPEC, 0.77), tries[2])

    def test_nothing_passes_means_nothing_is_taken(self):
        self.assertIsNone(mover.choose([t(1, 1, number=0.7), t(1, 0.5, eyes_open=0.8)], SPEC, 0.77))

    def test_rubber_is_named(self):
        self.assertIn('as long', mover.rubber(t(1, 1, longer=1.25), SPEC))
        self.assertIn('hole', mover.rubber(t(1, 1, mouth_open=1.2), SPEC))
        self.assertIn('doll', mover.rubber(t(1, 1, eyes_open=0.7), SPEC))
        self.assertEqual(mover.rubber(t(1, 1), SPEC), '')
        self.assertEqual(mover.rubber({'number': 0.9}, SPEC), '')              # no points model: nothing is claimed

    def test_eyes_and_mouth_come_from_two_movements_with_their_own_strength(self):
        table = {'a': [1.0] * 63, 'b': [2.0] * 63}
        v = mover.mix(SPEC, table, eyes=1.0, mouth=1.0)
        self.assertTrue((v[mover.EYES] == 1.0).all())
        self.assertTrue((v[mover.MOUTH] == 1.0).all())
        self.assertTrue((mover.mix(SPEC, table, mouth=2.0)[mover.MOUTH] == 2.0).all())

    def test_the_feelings_that_come_with_gravity(self):
        d = mover.moves()
        self.assertEqual(set(d['feelings']), {'shock', 'anger', 'grin', 'laugh', 'fear'})
        for f in d['feelings'].values():
            for part in ('eyes', 'mouth'):
                self.assertEqual(len(d['movements'][f[part][0]]), 63)

    def test_the_face_to_start_from_is_big_and_looks_at_us(self):
        rows = [{'n': 1, 'face': [0, 0, 400, 500], 'close': 0.8, 'looks': 'to his left (our right)'},
                {'n': 2, 'face': [0, 0, 380, 500], 'close': 0.85, 'looks': 'straight'},
                {'n': 3, 'face': [0, 0, 90, 120], 'close': 0.9, 'looks': 'straight'}]
        self.assertEqual(mover.nearest(rows)['n'], 2)


@unittest.skipUnless(_model_is_here(), 'the small face models are not on this computer')
class Moving(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.said = []
        self.ram = write(self.dir / 'ram.png', drawn_face(**RAM))
        origin.mark(self.ram, **{'from': 'game', 'kind': 'playing'})
        self.jobs = None
        few = mock.patch.object(mover, 'STEPS', {'eyes': (1.0,), 'mouth': (1.2, 1.0, 0.7)})
        few.start()
        self.addCleanup(few.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def play(self, somebody_else=()):
        """A pretended mover: the mouth gets wider with the strength; some tries come out as another person."""
        def run(picture, wanted, cpu=False):
            self.jobs = wanted
            img = read(picture)
            heads = [drawn_face(**RAAVAN) if i in somebody_else else drawn_face(mouth=1 + 0.02 * i) for i in range(len(wanted))]
            return img, heads, list(heads)
        return mock.patch.object(mover, 'run', side_effect=run)

    def test_the_moved_face_is_saved_with_its_head_and_its_origin(self):
        with self.play(somebody_else=(0,)):
            r = mover.feel('shock', self.dir / 'ram-shock.png', self.ram, say=self.said.append)
        self.assertGreaterEqual(r['try']['number'], r['mark'])
        self.assertEqual((r['try']['eyes'], r['try']['mouth']), (1.0, 1.0))           # the strongest was somebody else
        for name in ('ram-shock.png', 'ram-shock-head.png', 'ram-shock-tries.jpg'):
            self.assertTrue((self.dir / name).exists(), name)
        self.assertEqual(origin.of(self.dir / 'ram-shock-head.png')['first'], str(self.ram.resolve()))

    def test_when_every_try_is_somebody_else_nothing_is_saved(self):
        with self.play(somebody_else=range(20)):
            self.assertIsNone(mover.feel('anger', self.dir / 'x.png', self.ram, say=self.said.append))
        self.assertFalse((self.dir / 'x.png').exists())
        self.assertIn('No strength passed', self.said[-1])

    def test_only_turned(self):
        with self.play():
            mover.feel('calm', self.dir / 'x.png', self.ram, turn=15, nod=-5, say=self.said.append)
        self.assertEqual(len(self.jobs), 1)
        self.assertEqual((self.jobs[0]['turn'], self.jobs[0]['nod']), (15, -5))
        self.assertEqual(float(np.abs(self.jobs[0]['move']).sum()), 0)
        with self.assertRaises(SystemExit):
            mover.feel('calm', self.dir / 'x.png', self.ram, turn=35)
        with self.assertRaises(SystemExit) as e:
            mover.feel('love', self.dir / 'x.png', self.ram)
        self.assertIn('shock', str(e.exception))

    def test_turned_with_a_feeling_the_shape_is_measured_against_the_same_head_turned(self):
        with self.play(), mock.patch.object(mover, 'measure', wraps=mover.measure) as measured:
            mover.feel('grin', self.dir / 'x.png', self.ram, turn=15, say=self.said.append)
        self.assertEqual(len(self.jobs), 4)                                           # the calm turned one, and three strengths
        self.assertEqual(float(np.abs(self.jobs[0]['move']).sum()), 0)
        self.assertEqual(len(measured.call_args.args[1]), 3)
        self.assertIsNotNone(measured.call_args.args[3])

    def test_to_only_turn_a_head_no_calm_picture_is_copied(self):
        rows = [{'n': 1, 'file': 'ram.png', 'kind': 'playing', 'face': [100, 60, 200, 260], 'feeling': 'calm', 'sure': 0.9, 'close': 0.9}]
        with mock.patch.object(gamefaces, 'folder_of', return_value=self.dir), self.play():
            gamefaces._save(self.dir, {'who': 'Ram', 'pictures': rows})
            r = mover.feel('calm', self.dir / 'out' / 'a.png', game='Lanka Ka Yudh', who='Ram', turn=10, say=self.said.append)
        self.assertIn('try', r)
        self.assertIn('Turning', self.said[0])

    def test_a_real_actor_and_the_owner_are_never_moved(self):
        origin.mark(self.ram, **{'from': 'film'})
        with self.play() as run, self.assertRaises(SystemExit):
            mover.feel('shock', self.dir / 'x.png', self.ram, game_character=True)
        run.assert_not_called()

    def test_switched_off_only_real_pictures_are_taken(self):
        with self.play() as run, mock.patch.object(config, 'settings', return_value={'move_faces': False}), \
                self.assertRaises(SystemExit) as e:
            mover.feel('shock', self.dir / 'x.png', self.ram)
        self.assertIn('move_faces', str(e.exception))
        run.assert_not_called()

    def test_a_real_picture_with_the_feeling_comes_first(self):
        rows = [{'n': 1, 'file': 'ram.png', 'kind': 'playing', 'face': [100, 60, 200, 260], 'feeling': 'anger', 'sure': 0.4, 'close': 0.9},
                {'n': 2, 'file': 'ram2.png', 'kind': 'playing', 'face': [100, 60, 200, 260], 'feeling': 'shock', 'sure': 0.8, 'close': 0.9,
                 'mouth_open': 0.4}]
        write(self.dir / 'ram2.png', drawn_face(mouth=0.8))
        with mock.patch.object(gamefaces, 'folder_of', return_value=self.dir), self.play() as run:
            gamefaces._save(self.dir, {'who': 'Ram', 'pictures': rows})
            r = mover.feel('shock', self.dir / 'out' / 'a.png', game='Lanka Ka Yudh', who='Ram', say=self.said.append)
            self.assertEqual(r['real'], 2)
            run.assert_not_called()
            rows[1]['mouth_open'] = 0.0                                             # shocked with a shut mouth: no
            gamefaces._save(self.dir, {'who': 'Ram', 'pictures': rows})
            r = mover.feel('shock', self.dir / 'out' / 'a.png', game='Lanka Ka Yudh', who='Ram', say=self.said.append)
            self.assertIn('try', r)

    def test_the_command(self):
        with mock.patch.object(mover, 'feel', return_value={}) as f:
            cli.main(['feel', 'grin', 'o.png', '--game', 'G', '--who', 'Ram', '--turn', '-10', '--move'])
        self.assertEqual(f.call_args.args, ('grin', 'o.png', None, 'G', 'Ram', True))
        self.assertEqual(f.call_args.kwargs['turn'], -10)


if __name__ == '__main__':
    unittest.main()
