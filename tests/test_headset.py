"""His real head into a drawn scene: with every new switch off the picture is the same as in 0.3.0, dot for dot; and each
switch does its one thing. Faces drawn by code (tests/test_alike.py), no real pictures."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import cv2
import numpy as np

from gravity import cli, config, headset
from gravity.pictures import face_points, read, write
from tests import headset_0_3_0
from tests.test_alike import RAAVAN, RAM, drawn_face

BLUE = (190, 90, 40)


def _finder_is_here():
    try:
        return bool(config.face_model())
    except SystemExit:
        return False


@unittest.skipUnless(_finder_is_here(), 'the small face finder is not on this computer')
class HeadSet(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = self.dir = Path(self.tmp.name)
        ram = drawn_face(**RAM)                                         # the photo: Ram in a blue shirt up to the jaw
        ram[395:] = BLUE
        cv2.rectangle(ram, (0, 330), (125, 480), BLUE, -1)
        cv2.rectangle(ram, (275, 330), (400, 480), BLUE, -1)
        shape = np.zeros(ram.shape[:2], np.uint8)
        cv2.ellipse(shape, (200, 215), (130, 190), 0, 0, 360, 255, -1)
        shape[330:] = 255
        self.photo = write(d / 'ram.png', ram)
        self.cut = write(d / 'ram-cut.png', np.dstack([ram, shape]))
        scene = np.full((720, 1280, 3), (60, 120, 200), np.uint8)        # the scene: a stand-in under an orange sky
        stand = drawn_face(**RAAVAN)
        scene[150:630, 440:840] = stand
        self.scene_img = scene
        self.scene = write(d / 'scene.png', scene)

    def tearDown(self):
        self.tmp.cleanup()

    def set(self, how=headset.set_head, scene=None, core=None, **more):
        out = self.dir / 'out.png'
        final = self.dir / 'final.png'
        with contextlib.redirect_stdout(io.StringIO()):
            how(scene or self.scene, self.photo, self.cut, out, 1.05, core, final if core else None, **more)
        return read(final if core else out).astype(int)

    def test_every_switch_off_is_the_same_as_before_dot_for_dot(self):
        for core in (None, self.scene):
            self.assertTrue(np.array_equal(self.set(headset_0_3_0.set_head, core=core), self.set(core=core)))
        self.assertTrue(np.array_equal(self.set(), self.set(shirt=False, soft=False, fingers=False, colour=0.75)))

    def test_the_settings_that_come_with_gravity_are_all_off(self):
        import json
        s = json.loads((config.ROOT / 'settings.json').read_text(encoding='utf-8'))['headset']
        self.assertEqual(s, {'shirt': False, 'soft': False, 'fingers': False, 'colour': 0.75})

    def test_the_command_passes_the_switches_and_the_settings_on(self):
        with mock.patch.object(config, 'settings', return_value={'headset': {'soft': True, 'colour': 0.5}}), \
                mock.patch.object(headset, 'set_head') as f:
            cli.main(['headset', 's', 'p', 'c', 'o', '--shirt'])
            self.assertEqual(f.call_args.kwargs, {'shirt': True, 'soft': True, 'fingers': False, 'colour': 0.5})
            cli.main(['headset', 's', 'p', 'c', 'o', '--no-soft', '--colour', '0.4', '--fingers'])
            self.assertEqual(f.call_args.kwargs, {'shirt': False, 'soft': False, 'fingers': True, 'colour': 0.4})

    def test_shirt_takes_the_photos_own_shirt_out_and_leaves_the_face(self):
        him = read(self.photo)
        pts = face_points(him)
        cloth = headset.shirt_of(him, pts)
        self.assertGreater(cloth[430:, 20:380].mean(), 0.95)               # the shirt
        self.assertEqual(cloth[100:290, 130:270].sum(), 0)                 # eyes, nose, mouth
        with_it, without = self.set(soft=True), self.set(soft=True, shirt=True)
        beside = lambda i: np.abs(i - self.scene_img.astype(int))[500:535, 440:530].mean()       # left of the jaw
        self.assertGreater(beside(with_it), 20)
        self.assertLess(beside(without), 1)

    def test_soft_lets_the_drawn_neck_in_earlier_and_keeps_the_face(self):
        points = face_points(self.scene_img)
        eyes, mouth = points[:2].mean(0), points[3:].mean(0)
        em = np.linalg.norm(mouth - eyes)
        x, chin, nose = int(mouth[0]), int(mouth[1] + em * 0.95), int(points[2][1])
        far = lambda i, y: np.abs(i - self.scene_img.astype(int))[y - 4:y + 4, x - 30:x + 30].mean()
        before, soft = self.set(), self.set(soft=True)
        self.assertLess(far(soft, chin), far(before, chin) * 0.6)             # under the lip: already half the drawn neck
        self.assertTrue(np.array_equal(before[nose - 5:nose + 5, x - 30:x + 30], soft[nose - 5:nose + 5, x - 30:x + 30]))

    def test_drawn_fingers_stay_in_front_of_the_hair_only_when_asked(self):
        scene = self.scene_img.copy()
        skin = (100, 150, 215)
        cv2.rectangle(scene, (600, 190), (640, 255), skin, -1)              # a finger over the forehead's hair line
        p = write(self.dir / 'hand.png', scene)
        hand = (slice(200, 235), slice(610, 630))
        off, on = self.set(scene=p), self.set(scene=p, fingers=True)
        far = lambda i: np.abs(i[hand] - np.array(skin)).mean()
        self.assertGreater(far(off), 40)
        self.assertLess(far(on), 8)

    def test_a_smaller_colour_number_keeps_more_of_the_photos_colour(self):
        blue_light = self.scene_img.copy()
        blue_light[150:630, 440:840] = (blue_light[150:630, 440:840] * np.array([1.6, 0.8, 0.5])).clip(0, 255).astype(np.uint8)
        p = write(self.dir / 'blue.png', blue_light)
        cheek = (slice(400, 440), slice(620, 660))
        warm = lambda i: (i[cheek][..., 2] - i[cheek][..., 0]).mean()        # red over blue, as skin is
        self.assertGreater(warm(self.set(scene=p, colour=0.4)), warm(self.set(scene=p)) + 10)


if __name__ == '__main__':
    unittest.main()
