"""The four layouts of phase 5 with their two new layers (grey, strips), a *word* in the second colour, a line that fits its box, a person mirrored, a
layer hidden, and the small quick build of the page: the same steps, so the same picture. Made-up pictures (Ram, Raavan's brothers), nothing real."""
import copy
import json
import unittest
import unittest.mock

import cv2
import numpy as np
from PIL import Image

from gravity import compose, config, shape, shelf, words
from gravity.pictures import write
from tests.test_guards import Guarded, photo


def brother(colour, w=640, h=360):
    """One of Raavan's brothers: a plain wall in his colour with a light disc for a head a third from the left."""
    img = np.full((h, w, 3), colour, np.uint8)
    cv2.circle(img, (w // 3, h // 3), 50, (230, 230, 230), -1, cv2.LINE_AA)
    return img


class Layers(Guarded):
    def built(self, recipe, **more):
        return np.asarray(compose.build(recipe, self.dir, **more)[0]).astype(int)

    def test_everything_is_grey_except_what_comes_after(self):
        r = self.recipe(sky=(200, 90, 40))
        r['finish'].update(shadow_colour=0)
        r['layers'][1:1] = [{'kind': 'grey'}]
        img = self.built(r)
        self.assertLess(np.ptp(img[60, 1200]), 4)                                                        # the blue sky has no colour any more
        self.assertGreater(np.ptp(img[700, 512]), 60)                                                    # Ram's red shirt has
        r['layers'][1]['strength'] = 0
        self.assertGreater(np.ptp(self.built(r)[60, 1200]), 100)

    def strips(self, **more):
        colours = ((200, 60, 60), (60, 200, 60), (60, 60, 200))
        for n, c in enumerate(colours):
            write(self.dir / f'brother-{n}.png', brother(c))
        return {'size': [960, 540], 'light': [255, 255, 255], 'finish': {'grain': 0, 'dark_corners': 0, 'shadow_colour': 0, 'clarity': 0, 'sharpness': 0, 'contrast': 1},
                'layers': [{'kind': 'strips', 'gap': 0.01, 'strips': [{'picture': f'brother-{n}.png', 'who': f'brother {n}'} for n in range(3)], **more}]}

    def test_a_band_between_two_pictures_says_how_much_room_it_leaves_the_heads(self):
        from gravity import air
        r = {**self.strips(rows=True, gap=0.15), 'size': [540, 960]}
        r['layers'][0]['strips'] = r['layers'][0]['strips'][:2]
        face = lambda f, y: {'box': (270, y, 110, 130), 'at': (325, y + 60)}                         # in the small frame: 640 wide, 1138 high
        for top, low, want in ((330, 720, True), (348, 720, False), (330, 680, False), (380, 720, False)):   # the band: 484 to 654
            with self.subTest(top=top, low=low), unittest.mock.patch.object(air, 'inside', side_effect=[[face(0, top)], [face(1, low)]]):
                facts = compose.build(r, self.dir, guard='air')[1]
                line = next(f for f in air.lines(facts['air']) if 'the band' in f[1])
                self.assertEqual(line[0], want, line)
                self.assertEqual('cuts into the head' in line[2], top == 380 or low == 680, line)
        r['layers'][0]['gap'] = 0.01                                                                  # a thin line is no band: there a face may be cut
        with unittest.mock.patch.object(air, 'inside', side_effect=[[face(0, 420)], [face(1, 700)]]):
            self.assertNotIn('bands', compose.build(r, self.dir, guard='air')[1]['air'])

    def test_strips_stand_side_by_side_with_a_dark_line_between(self):
        img = self.built(self.strips())
        for x, top in ((60, 2), (480, 1), (900, 0)):                                                     # (red, green, blue): the first wall is blue
            self.assertEqual(int(img[500, x].argmax()), top)
        self.assertLess(img[500, 320].max(), 30)
        self.assertLess(img[500, 640].max(), 30)
        self.assertGreater(img[500, 2].max(), 150)                                                       # no line at the frame's own edge

    def test_a_strip_shows_the_point_it_is_asked_for_and_never_an_empty_corner(self):
        r = self.strips()
        r['layers'][0]['strips'][1].update(anchor=[1 / 3, 1 / 3], at=[0.5, 0.5], size=1.6)
        self.assertGreater(self.built(r)[270, 480].min(), 200)                                           # his head in the middle of the strip
        r['layers'][0]['strips'][1].update(anchor=[0, 0], at=[1, 1])                                     # further than the photo reaches
        img = self.built(r)
        self.assertTrue((img[20:520:20, 340:620:20].max(-1) > 100).all())

    def test_leaning_strips_rows_and_a_part_of_the_frame(self):
        r = self.strips(lean=0.1, box=[0.5, 0, 1, 1])
        img = self.built(r)
        self.assertLess(img[270, 100].max(), 5)                                                          # beside them nothing is laid
        self.assertGreater(img[530, 455].max(), 100)                                                     # the first line leans: its foot stands further left
        self.assertLess(img[10, 455].max(), 60)
        img = self.built(self.strips(rows=True))
        self.assertEqual([int(img[y, 900].argmax()) for y in (60, 270, 480)], [2, 1, 0])

    def test_one_strip_alone_is_told_and_the_guards_see_no_edge_in_it(self):
        with self.assertRaises(SystemExit):
            self.built({**self.strips(), 'layers': [{'kind': 'strips', 'strips': [{'picture': 'ram.png'}]}]})
        r = self.strips()
        r['one_picture'] = True
        _, facts = compose.build(r, self.dir, guard=True)
        self.assertFalse([f for f in facts['guards'] if f['guard'] == 'end' and f['how'] != 'ok'])
        self.assertEqual(len(facts['finish']), 3)

    def test_a_person_mirrored_and_a_hidden_layer(self):
        r = self.recipe()
        one = self.built(r)
        r['layers'][1].update(mirror=True, at=[0.6, 0.60], light_from='left')              # (the light of the scene stays where it is)
        two = self.built(r)
        self.assertLess(np.abs(one[:, ::-1] - two)[100:600, 200:1100].mean(), 6)
        r['layers'][1]['hide'] = True
        self.assertLess(np.ptp(self.built(r)[..., 0]), 3)

    def test_the_four_starting_points(self):
        for name in ('giant-and-tiny', 'half-head', 'grey-but-one', 'strips-one-against-many'):
            r = json.loads((config.ROOT / 'recipes' / f'{name}.json').read_text(encoding='utf-8'))
            self.assertTrue(r['one_picture'])
            for L in r['layers']:
                self.assertIn(L['kind'], compose.KINDS)
                for q in (L, *(L.get('strips') or [])):
                    for k in ('picture', 'cutout'):
                        if q.get(k):
                            img, cut = photo()
                            write(self.dir / q[k], np.dstack([img, cut]) if k == 'cutout' else img)
            img, facts = compose.build(r, self.dir, wide=640, guard='air')
            self.assertEqual(img.size, (640, 360))
            self.assertNotIn('guards', facts)


class Small(Guarded):
    """The page builds small and keeps what stays the same: never another picture."""
    def one(self):
        r = self.recipe()
        r.update(one_picture=True, words=[{'text': 'LANKA *CHALO*', 'style': 'outline', 'size': 0.16, 'at': [0.05, 0.70]}, {'text': 'KAL', 'size': 0.1, 'at': [0.7, 0.1]}])
        r['layers'].append({'kind': 'light', 'mode': 'shade', 'at': [0.9, 0.5], 'size': [0.2, 0.5], 'strength': 0.5})
        r['finish'] = {'grain': 0}
        return r

    def test_the_small_build_is_the_real_one_made_smaller(self):
        r = {**self.one(), 'size': [2560, 1440]}
        big = np.asarray(compose.build(r, self.dir)[0])
        low = np.asarray(compose.build(r, self.dir, wide=640)[0]).astype(np.float32)
        d = cv2.GaussianBlur(low, (0, 0), 2) - cv2.GaussianBlur(cv2.resize(big, (640, 360), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 2)
        self.assertLess(np.abs(d).mean(), 2.5)

    def test_a_shelf_changes_nothing_and_saves_the_layers_under_a_change(self):
        s, r = shelf.Shelf(), self.one()
        def both(r, **more):
            a, fa = compose.build(r, self.dir, wide=640, shelf=s, **more)
            b, fb = compose.build(r, self.dir, wide=640, **more)
            self.assertTrue((np.asarray(a) == np.asarray(b)).all())
            self.assertEqual(json.dumps(fa, sort_keys=True), json.dumps(fb, sort_keys=True))
        both(r), both(r, guard='air')
        r = copy.deepcopy(r)
        r['words'][0]['text'] = 'LANKA'
        both(r)
        r['layers'][1]['at'] = [0.5, 0.62]
        both(r), both(r)
        ran = []
        with unittest.mock.patch.dict(compose.KINDS, {k: (lambda F, L, f=f: (ran.append(L['kind']), f(F, L))) for k, f in compose.KINDS.items()}):
            r['layers'][2]['strength'] = 0.2
            compose.build(r, self.dir, wide=640, shelf=s)
            r['words'][1]['at'] = [0.6, 0.1]
            compose.build(r, self.dir, wide=640, shelf=s)
        self.assertEqual(ran, ['light'])

    def test_another_file_under_the_same_name_is_seen(self):
        s, r = shelf.Shelf(), self.one()
        a = compose.build(r, self.dir, wide=640, shelf=s)[0]
        write(self.dir / 'sky.png', np.full((360, 700, 3), (40, 40, 200), np.uint8))
        self.assertGreater(np.abs(np.asarray(compose.build(r, self.dir, wide=640, shelf=s)[0]).astype(int) - np.asarray(a)).mean(), 20)

    def test_the_shelf_never_grows_over_its_room(self):
        s = shelf.Shelf(room=1000)
        for n in range(9):
            s.put(n, np.zeros(300, np.uint8))
        self.assertLessEqual(s.held, 1000)
        self.assertIsNone(s.get(0))
        self.assertIsNotNone(s.get(8))

    def test_a_build_nobody_waits_for_stops(self):
        with self.assertRaises(compose.Stopped):
            compose.build(self.one(), self.dir, wide=640, still=lambda: False)


class Words(unittest.TestCase):
    def put(self, word, size=(1280, 720)):
        img = Image.new('RGB', size, (90, 90, 90))
        return np.asarray(img), words.put_all(img, [word], 0)[0], np.asarray(img).astype(int)

    def test_a_word_between_stars_takes_the_second_colour(self):
        self.assertEqual(words.pieces('10 *BAAN* EK'), [('10 ', False), ('BAAN', True), (' EK', False)])
        self.assertEqual(words.pieces('5* HOTEL'), [('5* HOTEL', False)])                                # one star is a star
        self.assertEqual(words.plain('10 *BAAN* EK'), '10 BAAN EK')
        for style in words.STYLES:
            a, b = (self.put({'text': t, 'style': style, 'size': 0.2, 'at': [0.05, 0.3]}) for t in ('RAM AUR LANKA', 'RAM AUR *LANKA*'))
            self.assertEqual(a[1], b[1])                                                                 # the same place, the same words to read
            two = np.array(words.SECOND[style])
            near = lambda img: (np.abs(img - two).max(-1) < 12).sum(0)
            half = b[1]['box'][0] + b[1]['box'][2] // 2
            self.assertGreater(near(b[2])[half:].sum(), near(a[2])[half:].sum() + 1500)
            self.assertLess(abs(int(near(b[2])[:half].sum()) - int(near(a[2])[:half].sum())), 400)
        own = self.put({'text': '*RAM*', 'second': [0, 200, 0], 'size': 0.2, 'at': [0.05, 0.3]})[2]
        self.assertGreater((np.abs(own - [0, 200, 0]).max(-1) < 12).sum(), 2000)

    def test_a_line_shrinks_until_it_fits_its_box_with_its_edge(self):
        for fit, wide, high in ((0.4, 512, 999), ([0.9, 0.08], 1152, 58)):
            img, w, now = self.put({'text': 'SETU BANDHAN', 'style': 'outline', 'size': 0.3, 'at': [0.05, 0.3], 'fit': fit})
            ys, xs = np.nonzero(np.abs(now - 90).max(-1) > 60)                                           # letters and their dark edge
            self.assertLessEqual(np.ptp(xs) + 1, wide + 2)
            if high < 999:
                self.assertLessEqual(np.ptp(ys) + 1, high + 26)                                          # (its shadow lies a little lower)
            self.assertGreater(w['wanted'], w['letters'])
        self.assertNotIn('wanted', self.put({'text': 'SETU', 'size': 0.1, 'at': [0.05, 0.3], 'fit': 0.9})[1])

    def test_words_drawn_small_lie_where_the_real_ones_do(self):
        for style in ('yellow-bar', 'outline'):
            w = [{'text': 'SETU *BANDHAN*', 'style': style, 'size': 0.15, 'at': [0.05, 0.6]}]
            big, low = Image.new('RGB', (2560, 1440), (90, 90, 90)), Image.new('RGB', (640, 360), (90, 90, 90))
            a, b = words.put_all(big, w)[0], words.put_all(low, w, part=0.25)[0]
            for p, q in zip(a['box'], b['box']):
                self.assertLessEqual(abs(p / 4 - q), 2)
            self.assertAlmostEqual(a['letters'] / 4, b['letters'], delta=0.3)


if __name__ == '__main__':
    unittest.main()
