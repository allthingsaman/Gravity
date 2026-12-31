"""The measure "is it still the same person?": first the counting by itself, then the two small models on faces drawn by
code (Ram and Raavan of a made-up Ramayan game). No real pictures, no internet."""
import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np

from gravity import alike, cli, config
from gravity.pictures import write


def drawn_face(w=400, h=480, skin=(120, 160, 205), eye=0.0, jaw=1.0, nose=1.0, mouth=1.0, hair=(30, 35, 45), brow=1.0):
    """A face made of soft ovals, good enough for the face finder. The numbers change who it is."""
    s = 2
    W, H = w * s, h * s
    img = np.full((H, W, 3), (150, 130, 110), np.uint8)

    def oval(x, y, a, b, colour, turn=0, start=0, end=360):
        cv2.ellipse(img, (int(W / 2 + x * W), int(H / 2 + y * H)), (int(a * W), int(b * H)), turn, start, end, colour, -1, cv2.LINE_AA)

    def tone(k):
        return tuple(int(v * k) for v in skin)

    oval(0, .45, .18, .25, tone(.85)); oval(0, -.06, .31, .38, hair)
    oval(0, .02, .27 * jaw, .34, skin); oval(0, -.2, .24, .12, tone(1.06))
    for side in (-1, 1):
        x = side * (.115 + eye)
        oval(x, -.05, .062, .03, tone(.8)); oval(x, -.045, .05, .02, (235, 240, 245))
        oval(x, -.045, .021, .02, (40, 60, 80)); oval(x, -.045, .01, .009, (10, 10, 10))
        oval(x, -.105, .065 * brow, .014 * brow, hair, side * 6); oval(side * .15, .1, .06, .05, tone(.96))
    oval(0, .05, .03 * nose, .09, tone(1.08))
    oval(-.03 * nose, .11, .014, .01, tone(.55)); oval(.03 * nose, .11, .014, .01, tone(.55))
    oval(0, .2, .09 * mouth, .022, (90, 90, 170)); oval(0, .2, .085 * mouth, .004, (50, 40, 90))
    img = cv2.GaussianBlur(img, (0, 0), s * 2.2)
    light = np.linspace(1.1, .85, W)[None, :, None]
    return cv2.resize(np.clip(img * light, 0, 255).astype(np.uint8), (w, h), interpolation=cv2.INTER_AREA)


RAM = {}
RAAVAN = {'skin': (70, 95, 140), 'eye': .03, 'jaw': 1.12, 'nose': 1.7, 'mouth': 1.35, 'hair': (120, 130, 140), 'brow': 1.6}


def _print(*v):
    v = np.array(v, np.float64)
    return v / np.linalg.norm(v)


class Counting(unittest.TestCase):
    """Prints made by hand, so the numbers are known."""

    def test_the_pass_mark_is_the_lowest_number_among_the_persons_own_pictures(self):
        a, b, c = _print(1, 0), _print(1, 0.3), _print(1, 0.6)
        self.assertAlmostEqual(alike.pass_mark([a, b, c]), alike.number(a, c))

    def test_the_pass_mark_never_falls_under_the_floor(self):
        self.assertEqual(alike.pass_mark([_print(1, 0), _print(0, 1)]), alike.FLOOR)
        self.assertEqual(alike.pass_mark([_print(1, 0)]), alike.FLOOR)

    def test_the_picture_it_was_made_from_is_shown_but_the_others_decide(self):
        real = [_print(1, 0), _print(1, 0.55), _print(1, 0.6)]
        made = _print(1, -0.35)                                       # still close to the first one, far from the others
        r = alike.judge(real, made, 0.86, source=0)
        self.assertGreater(r['to_source'], 0.9)
        self.assertFalse(r['same'])
        self.assertTrue(alike.judge(real, made, 0.86)['same'])        # not told where it came from: the closest one counts

    def test_a_source_the_others_do_not_know_decides_by_itself(self):
        real = [_print(1, 0), _print(1, 2)]                           # the second one wears dark glasses, say
        self.assertTrue(alike.judge(real, _print(1, 0.1), 0.75, source=0)['same'])
        self.assertFalse(alike.judge(real, _print(1, 1.5), 0.75, source=0)['same'])

    def test_a_number_that_should_not_decide_alone_says_so_and_changes_no_verdict(self):
        def r(best, to_source=None):
            return {'best': best, 'to_source': to_source, 'same': best >= 0.77}
        self.assertEqual(alike.note(r(0.90), 0.77), '')
        self.assertEqual(alike.note(r(0.40), 0.77), '')
        self.assertEqual(alike.note(r(0.40, 0.45), 0.77), '')
        self.assertIn('near the mark', alike.note(r(0.78), 0.77))
        self.assertIn('near the mark', alike.note(r(0.75), 0.77))
        self.assertIn('strong feeling', alike.note(r(0.70, 0.89), 0.77))

    def test_the_command_wants_both_sides(self):
        for args in (['alike', 'a.jpg', 'b.jpg'], ['alike', '--', 'b.jpg'], ['alike', 'a.jpg', '--']):
            with self.assertRaises(SystemExit) as e:
                cli.main(args)
            self.assertIn('--', str(e.exception))


def _model_is_here():
    try:
        return bool(config.match_model() and config.face_model())
    except SystemExit:
        return False


@unittest.skipUnless(_model_is_here(), 'the small face models are not on this computer')
class DrawnFaces(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.said = []

    def tearDown(self):
        self.tmp.cleanup()

    def save(self, name, img):
        return write(self.dir / name, img)

    def test_the_same_face_passes_smaller_darker_and_with_a_smaller_mouth(self):
        ram = drawn_face(**RAM)
        real = [self.save('ram.png', ram)]
        small = self.save('small.png', cv2.resize(ram, None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA))
        dark = self.save('dark.png', (ram * 0.7).astype(np.uint8))
        mouth = self.save('mouth.png', drawn_face(mouth=0.8))
        r = alike.alike(real, [small, dark, mouth], say=self.said.append)
        self.assertTrue(all(p['same'] and p['best'] > 0.9 for p in r['pictures']), r)

    def test_another_face_and_a_repainted_one_do_not_pass(self):
        ram, raavan = drawn_face(**RAM), drawn_face(**RAAVAN)
        real = [self.save('ram.png', ram)]
        repainted = cv2.addWeighted(ram, 0.2, raavan, 0.8, 0)
        r = alike.alike(real, [self.save('raavan.png', raavan), self.save('repainted.png', repainted)], say=self.said.append)
        self.assertFalse(any(p['same'] for p in r['pictures']), r)
        self.assertTrue(any('UNDER the mark' in s for s in self.said))

    def test_the_biggest_face_counts_and_a_picture_without_a_face_is_said(self):
        ram, raavan = drawn_face(**RAM), drawn_face(**RAAVAN)
        both = np.full((480, 800, 3), 120, np.uint8)
        both[:, :400] = ram
        both[120:360, 500:700] = cv2.resize(raavan, (200, 240), interpolation=cv2.INTER_AREA)
        empty = self.save('empty.png', np.full((300, 300, 3), 90, np.uint8))
        sheet_file = self.dir / 'faces.jpg'
        r = alike.alike([self.save('ram.png', ram)], [self.save('both.png', both), empty], sheet_to=sheet_file, say=self.said.append)
        self.assertTrue(r['pictures'][0]['same'])
        self.assertFalse(r['pictures'][1]['same'])
        self.assertTrue(any('no face found' in s for s in self.said))
        self.assertTrue(sheet_file.exists())

    def test_no_face_in_any_real_picture_is_said_in_plain_words(self):
        empty = self.save('empty.png', np.full((300, 300, 3), 90, np.uint8))
        with self.assertRaises(SystemExit) as e:
            alike.alike([empty], [empty], say=self.said.append)
        self.assertIn('face is clear', str(e.exception))


if __name__ == '__main__':
    unittest.main()
