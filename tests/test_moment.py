"""Which frame of him (GR-002, phase 5a), on a drawn face (Ram, made up): where his eyes look, a screen in his glasses, a half word, and what that is worth
on the sheet of best frames. No real pictures, no models: the points are the drawn ones."""
import contextlib
import io
import unittest
from unittest import mock

import cv2
import numpy as np

from gravity import cover, feeling, guards, moment
from gravity.pictures import sheet


def face(dark=0.0, turn=0, screen=0.0, mouth=0.05, lid=0.42):
    """A drawn face (600 x 600) and its 203 points: dark = where the dark of the eyes lies, turn = the head, screen = a bright pane in the glasses, lid = how
    far the eyes are open, a part of their width."""
    img = np.full((600, 600, 3), (60, 55, 50), np.uint8)
    cv2.ellipse(img, (300, 310), (170, 230), 0, 0, 360, (120, 155, 200), -1)
    p = np.zeros((203, 2), np.float32)
    a = np.linspace(np.pi, 3 * np.pi, 25)[:24]
    for n, x in ((0, 225), (24, 375)):
        p[n:n + 24] = np.c_[x + 40 * np.cos(a), 250 + 40 * lid * np.sin(a)]
        ring = np.zeros((600, 600), np.uint8)
        cv2.fillPoly(ring, [p[n:n + 24].round().astype(np.int32)], 1)
        img[ring > 0] = (225, 228, 230)
        ball = np.zeros_like(ring)
        cv2.circle(ball, (int(x + (dark - 0.03) * 80), 250), 15, 1, -1)
        img[(ball & ring) > 0] = (25, 30, 40)
        if screen:
            cv2.rectangle(img, (x - 45, 268), (int(x - 45 + 90 * screen), 300), (250, 235, 225), -1)
    m = np.linspace(np.pi, 3 * np.pi, 61)[:60]
    p[48:108] = np.c_[300 + 55 * np.cos(m), 430 + 6 * np.sin(m)]
    p[90], p[102] = (300, 430 - 55 * mouth), (300, 430 + 55 * mouth)
    p[48], p[66] = (245, 430), (355, 430)
    j = np.linspace(0, np.pi, 37)
    p[108:145] = np.c_[300 + 170 * np.cos(j), 310 + 230 * np.sin(j)]
    p[145:197] = np.c_[np.linspace(180, 420, 52), np.full(52, 205)]
    p[197:203] = (300, 340)
    nose = 300 + turn / 100 * 180
    five = np.float32([[225, 250], [375, 250], [nose, 340], [260, 430], [340, 430]])
    return cv2.GaussianBlur(img, (0, 0), 1), five, p


def look(**k):
    img, five, p = face(**k)
    with mock.patch.object(feeling, 'points', return_value=p):
        return moment.look(img, five)


class Eyes(unittest.TestCase):
    def test_eyes_to_the_viewer_and_to_both_sides(self):
        self.assertEqual(look()['eyes'], 'camera')
        for way in (1, -1):
            r = look(dark=0.16 * way, turn=14 * way)
            self.assertEqual((r['eyes'], np.sign(r['gaze'])), ('side', way))

    def test_a_turned_head_that_still_looks_at_us_is_not_aside(self):
        self.assertNotEqual(look(dark=-0.14, turn=18)['eyes'], 'side')

    def test_a_look_that_is_only_nearly_at_us_says_nothing(self):
        self.assertEqual(look(dark=0.06, turn=8)['eyes'], '')

    def test_nearly_closed_eyes_look_down_and_a_missing_model_says_nothing(self):
        self.assertEqual(look(lid=0.2)['eyes'], 'down')
        img, five, _ = face()
        with mock.patch.object(feeling, 'points', return_value=None):
            self.assertEqual(moment.look(img, five), {})
        self.assertEqual(moment.words({}), '')
        self.assertEqual(moment.worth({}), 1)


class Glasses(unittest.TestCase):
    def test_a_screen_in_the_glasses_counts_and_the_white_of_the_eye_does_not(self):
        self.assertLess(look()['mirror'], moment.MIRROR - 0.004)
        a, b = look(screen=0.5)['mirror'], look(screen=1.0)['mirror']
        self.assertGreater(a, moment.MIRROR)
        self.assertGreater(b, a)


class Words(unittest.TestCase):
    ROWS = [{'eyes': 'camera', 'mouth': m, 'wide': w, 'open': o, 'feeling': f} for m, w, o, f in
            ((0.02, 0.80, 0.40, 'calm'), (0.03, 0.80, 0.41, 'calm'), (0.30, 0.78, 0.40, 'calm'), (0.35, 0.82, 0.55, 'shock'), (0.30, 1.00, 0.40, 'grin'), (0.0, 0.8, 0.4, 'calm'))]

    def test_an_open_mouth_under_calm_eyes_is_a_half_word_but_not_a_shock_or_a_laugh(self):
        rows = moment.mid_word([dict(r) for r in self.ROWS])
        self.assertEqual([r['word'] for r in rows], [False, False, True, False, False, False])

    def test_too_few_frames_to_know_him_say_nothing(self):
        self.assertNotIn('word', moment.mid_word([dict(self.ROWS[2])])[0])


class Sheet(unittest.TestCase):
    def test_each_fault_makes_a_frame_weaker_and_is_named(self):
        good = {'face': True, 'sharp': 2.6, 'strong': 0.9, 'height': 0.25, 'awake': 1, 'eyes': 'camera', 'mirror': 0.005}
        for worse, said in (({'eyes': 'side'}, 'eyes aside'), ({'eyes': 'down'}, 'eyes down'), ({'mirror': 0.08}, 'glasses mirror'), ({'word': True}, 'mid-word')):
            self.assertLess(cover.mark({**good, **worse}), cover.mark(good) * 0.9)
            self.assertIn(said, moment.words({**good, **worse}))
        self.assertEqual(moment.words(good), 'eyes to us')
        self.assertEqual(moment.words({**good, 'hand': 'blurred'}), 'eyes to us, hand blurred')      # named, but the frame keeps its worth: the hand may be cut off
        self.assertEqual(moment.words({**good, 'hand': ''}), 'eyes to us')
        self.assertEqual(cover.mark({**good, 'hand': 'blurred'}), cover.mark(good))

    def test_the_line_under_the_sheet(self):
        def told(rows):
            with contextlib.redirect_stdout(io.StringIO()) as s:
                cover._tell(rows)
            return s.getvalue()
        self.assertIn('no half word: 2.', told([{'n': 1, 'face': True, 'eyes': 'side', 'mirror': 0}, {'n': 2, 'face': True, 'eyes': 'camera', 'mirror': 0.01}]))
        self.assertIn('No frame has all three', told([{'n': 1, 'face': True, 'eyes': 'camera', 'mirror': 0.09}]))
        self.assertIn('does not say', told([{'n': 1, 'face': True}]))
        self.assertEqual(told([{'n': 1, 'face': False}]), '')
        moved = told([{'n': 1, 'face': True, 'eyes': 'camera', 'mirror': 0, 'hand': 'blurred'}, {'n': 2, 'face': True, 'eyes': 'camera', 'mirror': 0, 'hand': 'soft'}])
        self.assertIn('blurred by moving in 1:', moved)

    def test_a_blurred_hand_is_found_on_a_whole_frame(self):
        def said(blur, box, finder='hand.onnx'):
            img = np.full((720, 1280, 3), (90, 60, 40), np.uint8)
            cv2.ellipse(img, (640, 250), (110, 150), 0, 0, 360, (120, 150, 205), -1)                 # a face, and a fist beside the chest
            fist = np.zeros((720, 1280), np.float32)
            cv2.circle(fist, (300, 560), 90, 1, -1)
            fist = cv2.blur(fist, (blur, 1)) if blur else fist
            img = (img * (1 - fist[..., None]) + np.array((120, 150, 205)) * fist[..., None]).astype(np.uint8)
            five = np.array([(595, 215), (685, 215), (640, 255), (605, 305), (675, 305)], np.float32)
            with mock.patch.object(guards.config, 'hand_model', return_value=finder), mock.patch.object(guards, 'palms', return_value=list(box)):
                return guards.soft_hand(img, five)
        there = ((230, 490, 140, 140),)
        self.assertEqual(said(0, there), '')
        self.assertEqual(said(41, there), 'blurred')
        self.assertEqual(said(41, ()), '')                                                           # skin colour alone may be the wall
        self.assertEqual(said(41, there, None), '')                                                  # without the finder nothing is claimed

    def test_a_label_of_two_lines(self):
        a, b = [sheet([np.zeros((90, 160, 3), np.uint8)], 1, (160, 90), [s]) for s in ('1', '1\neyes to us')]
        self.assertEqual(a[40:].max(), 0)
        self.assertGreater(b[30:].max(), 0)


if __name__ == '__main__':
    unittest.main()
