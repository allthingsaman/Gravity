"""The gate: a number and a blind look, both. Faces drawn by code (Ram and Raavan of a made-up Ramayan game)."""
import json
import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np

from gravity import alike, cli, gate
from gravity.pictures import read, write
from tests.test_alike import RAAVAN, RAM, _model_is_here, drawn_face


class Deciding(unittest.TestCase):
    """The rule itself, on numbers made by hand."""

    def m(self, to_source, others, mark=0.77):
        return {'to_source': to_source, 'others': others, 'mark': mark}

    def test_a_moved_face_is_judged_by_the_picture_it_was_made_from(self):
        ok, n, note = gate.by_number(self.m(0.89, 0.72))
        self.assertTrue(ok)
        self.assertEqual(n, 0.89)
        self.assertIn('look at both', note)
        self.assertFalse(gate.by_number(self.m(0.70, 0.80))[0])
        self.assertEqual(gate.by_number(self.m(0.95, 0.85))[2], '')

    def test_a_drawn_face_is_judged_by_the_harder_number_and_never_by_it_alone(self):
        self.assertFalse(gate.by_number(self.m(0.89, 0.72), drawn=True)[0])
        ok, n, note = gate.by_number(self.m(0.89, 0.80), drawn=True)
        self.assertTrue(ok)
        self.assertEqual(n, 0.80)
        self.assertIn('the look decides', note)

    def test_with_one_real_picture_that_one_decides(self):
        self.assertTrue(gate.by_number(self.m(0.9, None))[0])
        self.assertTrue(gate.by_number(self.m(None, 0.9))[0])
        self.assertFalse(gate.by_number(self.m(None, 0.6), drawn=True)[0])

    def test_the_command_says_what_it_wants(self):
        for args in (['gate'], ['gate', 'Ram'], ['gate', 'Ram', 'a.jpg']):
            with self.assertRaises(SystemExit) as e:
                cli.main(args)
            self.assertIn('--real', str(e.exception))


@unittest.skipUnless(_model_is_here(), 'the small face models are not on this computer')
class Gate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.said = []
        self.ram = write(self.dir / 'ram.png', drawn_face(**RAM))
        self.ram2 = write(self.dir / 'ram2.png', drawn_face(mouth=0.8))
        self.raavan = write(self.dir / 'raavan.png', drawn_face(**RAAVAN))
        self.out = self.dir / 'thumbs'

    def tearDown(self):
        self.tmp.cleanup()

    def run_gate(self, who, img, real, **more):
        p = write(self.out / 'a.png', img)
        return gate.gate(who, p, real, say=self.said.append, **more)

    def test_the_real_face_passes_only_after_the_blind_look(self):
        r = self.run_gate('Ram', drawn_face(mouth=0.9), [self.ram, self.ram2], source=self.ram)
        self.assertTrue(r['by_number'])
        self.assertIsNone(r['passes'])                                     # the look is still open
        self.assertTrue((self.out / 'likeness-a-ram.jpg').exists())
        question = (self.out / (r['look_file'] + '.txt')).read_text(encoding='utf-8')
        for secret in ('Ram', 'ram.png', f'{r["number"]:.2f}', 'gate'):     # the helper is told no name and no number
            self.assertNotIn(secret, question.replace(str(self.out), ''))
        (self.out / f'{r["look_file"]}.json').write_text('{"same": 97, "why": "the same jaw"}', encoding='utf-8')
        self.assertTrue(gate.looks(self.out, self.said.append)[0]['passes'])
        self.assertIn('passes', self.said[-1])

    def test_a_moved_face_is_never_its_own_witness(self):
        from gravity import origin
        moved, bigger = write(self.dir / 'moved.png', drawn_face(mouth=0.9)), write(self.dir / 'bigger.png', drawn_face(mouth=0.9))
        origin.made(moved, self.ram, 'moved: shock')
        origin.made(bigger, moved, 'lift')
        r = self.run_gate('Ram', drawn_face(mouth=0.9), [self.ram2], source=bigger)
        self.assertEqual(Path(r['made_from']).name, Path(self.ram).name)                   # measured to the real picture ...
        self.assertNotIn('moved.png', ' '.join(r['real']))
        self.assertNotIn('bigger.png', ' '.join(r['real']))                                 # ... and never shown to the critic as one

    def test_a_piece_turned_upright_is_the_real_picture_itself(self):
        from gravity import origin
        both = np.full((480, 800, 3), 120, np.uint8)          # Ram lies on his side, and Raavan is the clearest face in the picture
        both[:, :400] = drawn_face(**RAAVAN)
        both[120:320, 480:720] = np.rot90(cv2.resize(drawn_face(**RAM), (200, 240), interpolation=cv2.INTER_AREA))
        first = write(self.dir / 'both.png', both)
        origin.mark(first, **{'from': 'game', 'kind': 'playing', 'who': 'Ram'})
        up = write(self.dir / 'up.png', np.rot90(both[120:320, 480:720], -1).copy())
        big = write(self.dir / 'up-big.png', cv2.resize(read(up), None, fx=2, fy=2))
        origin.made(up, first, 'turned upright')
        origin.made(big, up, 'lift')
        r = self.run_gate('Ram', drawn_face(mouth=0.9), [self.ram2], source=big)
        self.assertEqual(Path(r['made_from']).name, 'up.png')                               # not the whole picture, not the enlarged one
        self.assertTrue(r['by_number'])

    def test_under_95_it_is_dropped_whatever_the_number_says(self):
        r = self.run_gate('Ram', drawn_face(mouth=0.9), [self.ram], source=self.ram)
        (self.out / f'{r["look_file"]}.json').write_text('{"same": 94, "why": "the nose is wider"}', encoding='utf-8')
        r = gate.looks(self.out, self.said.append)[0]
        self.assertIs(r['passes'], False)
        self.assertIn('the nose is wider', self.said[-1])

    def test_somebody_else_is_dropped_by_the_number_and_nobody_has_to_look(self):
        r = self.run_gate('Ram', drawn_face(**RAAVAN), [self.ram, self.ram2])
        self.assertFalse(r['by_number'])
        self.assertIs(r['passes'], False)
        self.assertEqual(list(self.out.glob('look-*')), [])
        self.assertIs(gate.looks(self.out, self.said.append)[0]['passes'], False)

    def test_every_character_in_the_picture_is_found_not_only_the_biggest_face(self):
        both = np.full((480, 800, 3), 120, np.uint8)
        both[:, :400] = drawn_face(**RAAVAN)
        both[120:360, 500:700] = cv2.resize(drawn_face(**RAM), (200, 240), interpolation=cv2.INTER_AREA)
        r = self.run_gate('Ram', both, [self.ram, self.ram2])
        self.assertTrue(r['by_number'])
        self.assertGreater(r['box'][0], 450)
        r2 = self.run_gate('Raavan', both, [self.raavan])
        self.assertTrue(r2['by_number'])
        self.assertEqual({x['who'] for x in gate.of_picture(self.out / 'a.png')}, {'Ram', 'Raavan'})
        self.assertEqual(gate.of_picture(self.out / 'b.png'), [])

    def test_a_picture_without_a_face_is_dropped(self):
        r = self.run_gate('Ram', np.full((300, 300, 3), 90, np.uint8), [self.ram])
        self.assertIs(r['passes'], False)
        self.assertIn('no face', self.said[-1])

    def test_six_looks_move_less_than_one(self):
        img = drawn_face(**RAM)
        ref, steady = alike.print_of(img)[0], alike.steady_print(img)
        self.assertAlmostEqual(float(np.linalg.norm(steady)), 1, places=6)
        self.assertGreater(alike.number(ref, steady), 0.8)
        self.assertIsNone(alike.steady_print(np.full((200, 200, 3), 90, np.uint8)))


if __name__ == '__main__':
    unittest.main()
