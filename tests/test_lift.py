"""The quality lift: only the fine detail is new, a face that becomes another one is dropped, real people are left alone. The model
is played by the test: no card, no tool."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import cv2
import numpy as np

from gravity import cli, config, lift, origin
from gravity.pictures import read, write
from tests.test_alike import RAAVAN, RAM, _model_is_here, drawn_face
from tests.test_gravity import clouds


class FineOnly(unittest.TestCase):
    def test_the_shapes_and_colours_stay_the_originals_and_the_detail_is_new(self):
        small = clouds(160, 90)
        big = cv2.resize(small, (640, 360), interpolation=cv2.INTER_CUBIC).astype(np.float32)
        detail = np.random.default_rng(1).normal(0, 14, big.shape)
        better = np.clip(big * 0.7 + 60 + detail, 0, 255).astype(np.uint8)              # sharper, and another colour and light
        done = lift.fine_only(small, better, 4)
        soft = lambda i: cv2.GaussianBlur(i.astype(np.float32), (0, 0), 12)
        self.assertLess(np.abs(soft(done) - soft(big)).mean(), 1.5)
        self.assertGreater(np.abs(soft(better) - soft(big)).mean(), 5)
        fine = lambda i: np.abs(i.astype(np.float32) - cv2.GaussianBlur(i.astype(np.float32), (0, 0), 1)).mean()
        self.assertGreater(fine(done), fine(big) * 3)


@unittest.skipUnless(_model_is_here(), 'the small face models are not on this computer')
class Lift(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.said = []
        self.ram = write(self.dir / 'ram.png', drawn_face(**RAM))
        origin.mark(self.ram, **{'from': 'game', 'kind': 'playing'})

    def tearDown(self):
        self.tmp.cleanup()

    def model(self, face=RAM):
        def run(src, times, log):
            h, w = read(src).shape[:2]
            return cv2.resize(drawn_face(**face), (w * times, h * times), interpolation=cv2.INTER_CUBIC)
        return mock.patch.object(lift, 'run', side_effect=run)

    def test_a_game_character_gets_better_and_stays_the_same(self):
        with self.model():
            out = lift.lift(self.ram, self.dir / 'big.png', times=2, real=[self.ram], say=self.said.append)
        self.assertEqual(read(out).shape[:2], (480 * 2, 400 * 2))
        self.assertIn('same person', self.said[-1])
        self.assertEqual(origin.of(out)['from'], 'game')

    def test_another_face_is_dropped(self):
        with self.model(), mock.patch.object(lift, 'fine_only', return_value=drawn_face(**RAAVAN)):
            self.assertIsNone(lift.lift(self.ram, self.dir / 'big.png', say=self.said.append))
        self.assertFalse((self.dir / 'big.png').exists())
        self.assertIn('Dropped', self.said[-1])

    def test_real_people_are_left_alone_a_drawn_scene_is_not(self):
        origin.mark(self.ram, **{'from': 'film'})
        with self.model() as run:
            with self.assertRaises(SystemExit):
                lift.lift(self.ram, self.dir / 'big.png', game_character=True)
            run.assert_not_called()
            origin.mark(self.ram, **{'from': 'scene'})
            self.assertTrue(lift.lift(self.ram, self.dir / 'big.png', times=2, say=self.said.append))

    def test_too_big_and_switched_off_are_said_in_plain_words(self):
        big = write(self.dir / 'sky.png', clouds(1600, 900))
        with self.model(), self.assertRaises(SystemExit) as e:
            lift.lift(big, self.dir / 'x.png')
        self.assertIn('big enough', str(e.exception))
        with self.model(), mock.patch.object(config, 'settings', return_value={'lift': False}), self.assertRaises(SystemExit) as e:
            lift.lift(self.ram, self.dir / 'x.png')
        self.assertIn('sharpen', str(e.exception))

    def test_the_command(self):
        with mock.patch.object(lift, 'lift', return_value=None) as f:
            self.assertEqual(cli.main(['lift', 'a.png', 'b.png', '--times', '2', '--scene']), 1)
        self.assertEqual(f.call_args.args[:4], ('a.png', 'b.png', 2, True))


if __name__ == '__main__':
    unittest.main()
