"""The look of a graphic cover (GR-002, phase 6): a light around ONE figure on a ground of one colour. Made-up pictures (Ram of a made-up Ramayan game, drawn by
code). Without the two words "glow" and "colour" a recipe builds as before; in a picture that should look like one photo a glow is refused; it is never white."""
import json
import unittest
from unittest import mock

import cv2
import numpy as np

from gravity import check, compose, config, glow, hand, shape
from gravity.pictures import write
from tests.test_guards import Guarded

PLAIN = {'grain': 0, 'dark_corners': 0, 'shadow_colour': 0, 'clarity': 0, 'sharpness': 0, 'contrast': 1}


class Graphic(Guarded):
    def cover(self, glow=None, kind='picture', ground=(150, 20, 16), **more):
        """Ram in the middle of a red ground. `glow`: his light."""
        who = {'kind': kind, 'who': 'Ram', 'picture': 'ram.png', 'cutout': 'ram-cut.png', **({'glow': glow} if glow is not None else {}),
               **({'width': 0.9, 'anchor': [0.5, 0.4], 'at': [0.5, 0.55]} if kind == 'picture' else {'eye_distance': 0.14, 'at': [0.5, 0.5], 'shadow': 0})}
        return {'size': [360, 640], 'light': [255, 60, 40], 'finish': PLAIN,
                'layers': [{'kind': 'backdrop', 'colour': list(ground), 'rays': 0, 'haze': 0, 'dark': 0.5}, {**who, **more}]}

    def built(self, recipe, **more):
        img, facts = compose.build(recipe, self.dir, **more)
        return np.asarray(img).astype(int), facts


class Around(Graphic):
    def test_the_light_lies_around_him_strongest_at_his_edge_and_he_stays_as_he_is(self):
        for kind in ('picture', 'person'):
            dark, _ = self.built(self.cover(kind=kind))
            lit, facts = self.built(self.cover({'colour': 'ground'}, kind=kind))
            more = (lit - dark).sum(-1)
            row = more[350]                                                                          # his head's height: wall, edge, face
            edge = int(np.argmax(row[:180]))
            self.assertGreater(row[edge], 90, kind)
            self.assertGreater(row[edge], row[max(0, edge - 40)] + 60)                               # weaker further out
            self.assertLess(np.abs(lit - dark)[340:370, 165:195].max(), 3)                           # nothing on his face
            self.assertEqual([(g['who'], g['strength']) for g in facts['glow']], [('Ram', 1.0)])

    def test_its_colour_is_the_grounds_or_the_one_that_is_named_and_never_white(self):
        for ground, top in (((150, 20, 16), 0), ((20, 40, 150), 2), ((20, 120, 40), 1)):
            _, facts = self.built(self.cover(True, ground=ground))
            colour = facts['glow'][0]['colour']
            self.assertEqual(int(np.argmax(colour)), top)
            self.assertGreater(max(colour) - min(colour), 120)
        img, facts = self.built(self.cover({'colour': [255, 205, 0]}))
        self.assertEqual(facts['glow'][0]['colour'], [255, 205, 0])
        _, facts = self.built(self.cover(True, ground=(60, 60, 60)))                                  # a grey ground has none: the scene's own light
        self.assertEqual(facts['glow'][0]['colour'], [255, 60, 40])
        with self.assertRaises(SystemExit):
            self.built(self.cover({'colour': [250, 250, 250]}))
        _, pale = self.built(self.cover({'colour': [255, 235, 230]}))
        self.assertGreater(max(pale['glow'][0]['colour']) - min(pale['glow'][0]['colour']), 100)

    def test_strength_and_width(self):
        def much(**g):
            return int((self.built(self.cover(g))[0] - dark).clip(0).sum())
        dark, _ = self.built(self.cover())
        self.assertGreater(much(strength=1.5), much(strength=1) * 1.1)
        self.assertGreater(much(strength=1), much(strength=0.4) * 1.3)
        self.assertGreater(much(width=1.8), much(width=0.6) * 1.3)
        for none in ({'strength': 0}, {'width': 0}):
            self.assertEqual(much(**none), 0)

    def test_no_bright_line_runs_along_his_edge(self):
        r = {**self.cover(True), 'size': [1080, 1920]}
        lit, dark = self.built(r)[0].sum(-1), self.built({**self.cover(), 'size': [1080, 1920]})[0].sum(-1)
        more = (lit - dark)[1050].astype(float)                                                      # the height of his head
        edge = int(np.argmax(more[:540]))
        self.assertGreater(more[edge - 16], more[edge] * 0.60)                                       # 1.5 % of the width further out most of it is still there
        self.assertGreater(more[edge - 50], more[edge] * 0.25)
        self.assertLess(np.diff(more[:edge]).max(), more[edge] * 0.06)                               # and it never jumps

    def test_where_he_sinks_into_the_ground_his_light_goes_too(self):
        low = {'width': 0.9, 'at': [0.5, 0.30]}                                                      # the photo ends at 0.64 of the height
        whole, sunk = (self.built(self.cover(g, fade_bottom=0.25, **low))[0].sum(-1) for g in (None, True))
        more = (sunk - whole).clip(0)
        end = int(np.flatnonzero(whole[:, 180] > whole[639, 180] + 40).max())                        # the last row where something of him is seen
        self.assertLess(more[end - 6:end + 30].max(), 0.35 * more.max())
        self.assertGreater(more[:end - 90].max(), 0.9 * more.max())

    def test_it_looks_the_same_small_and_large(self):
        big = self.built({**self.cover(True), 'size': [1080, 1920]})[0]
        small = self.built({**self.cover(True), 'size': [1080, 1920]}, wide=360)[0]
        big = cv2.resize(big.astype(np.uint8), (360, 640), interpolation=cv2.INTER_AREA).astype(int)
        self.assertLess(np.abs(big - small).mean(), 3.5)


class Refused(Graphic):
    def test_not_in_a_picture_that_should_look_like_one_photo(self):
        with self.assertRaises(SystemExit) as said:
            self.built({**self.cover(True), 'one_picture': True})
        self.assertIn('looks like a sticker', str(said.exception))
        self.built({**self.cover(True, hide=True), 'one_picture': True})                              # a hidden layer has no light
        self.built({**self.cover({'strength': 0}), 'one_picture': True})
        self.built({**self.cover(True), 'one_picture': {'light': False, 'finish': False}})            # only its clean edges and speckles: fine
        with mock.patch.object(config, 'settings', return_value=dict(config.settings(), one_picture=False)):
            self.built({**self.cover(True), 'one_picture': True})

    def test_not_without_a_cut_out(self):
        r = self.cover(True)
        del r['layers'][1]['cutout']
        with self.assertRaises(SystemExit) as said:
            self.built(r)
        self.assertIn('Ram', str(said.exception))

    def test_the_older_word_for_a_glowing_eye_stays_what_it_was(self):
        eye = [{'size': 0.05, 'strength': 0.9}]
        self.assertIsNone(glow.wanted({'glow': eye}))
        r = {**self.cover(eye), 'one_picture': True}
        a, facts = self.built(r)
        self.assertNotIn('glow', facts)
        r['layers'][1]['glow'] = []
        self.assertGreater((a - self.built(r)[0]).sum(-1).max(), 60)


class Ground(Graphic):
    def test_one_colour_with_depth(self):
        r = self.cover()
        r['layers'] = [{'kind': 'backdrop', 'colour': [20, 40, 170], 'at': [0.5, 0.4]}]
        img, _ = self.built(r)
        self.assertTrue((img[..., 2] > img[..., 0]).all())                                           # blue everywhere
        light = img.sum(-1)
        self.assertGreater(light[256, 180], light[[5, 5, 630, 630], [5, 350, 5, 350]].max() * 1.6)    # brightest where the head goes, dark at the corners
        ring = [light[int(256 + 130 * np.sin(t)), int(180 + 130 * np.cos(t))] for t in np.linspace(0, 6.28, 90)]
        self.assertGreater(np.std(ring) / np.mean(ring), 0.04)                                       # rays: it is never flat
        r['layers'][0].update(rays=0, haze=0)
        light = self.built(r)[0].sum(-1)
        ring = [light[int(256 + 130 * np.sin(t)), int(180 + 130 * np.cos(t))] for t in np.linspace(0, 6.28, 90)]
        self.assertLess(np.std(ring) / np.mean(ring), 0.02)

    def test_the_same_every_time_and_another_one_when_asked(self):
        r = self.cover()
        a, b = self.built(r)[0], self.built(r)[0]
        self.assertTrue(np.array_equal(a, b))
        r['layers'][0].update(rays=0.4)
        c = self.built(r)[0]
        r['layers'][0].update(seed=9)
        self.assertFalse(np.array_equal(c, self.built(r)[0]))


class Darkened(Graphic):
    SHADE = {'kind': 'light', 'mode': 'shade', 'at': [0.5, 0.5], 'size': [5, 5], 'strength': 0.7}

    def test_what_gets_dark_on_a_coloured_ground_goes_into_the_ground_and_not_to_grey(self):
        write(self.dir / 'ram.png', np.full((600, 400, 3), 235, np.uint8))                           # a white coat
        write(self.dir / 'ram-cut.png', np.full((600, 400, 4), 255, np.uint8))
        for ground, top in (((170, 14, 12), 0), ((16, 30, 170), 2)):
            r = self.cover(ground=ground)
            r['layers'].append(self.SHADE)
            img = self.built(r)[0][320, 180]
            self.assertEqual(int(img.argmax()), top)
            self.assertGreater(np.ptp(img), 14)
            self.assertLess(img.max(), 120)

    def test_without_a_coloured_ground_a_shade_is_what_it_was(self):
        r = self.recipe()
        before = self.built(r)[0]
        r['layers'].append(self.SHADE)
        self.assertLess(np.abs(self.built(r)[0][20, 20] - before[20, 20] * 0.3).max(), 14)

    def test_the_page_remembers_the_ground_between_two_steps(self):
        from gravity import shelf
        r, kept = self.cover(), shelf.Shelf(50_000_000)
        r['layers'].append(dict(self.SHADE, strength=0.3))
        self.built(r, wide=180, shelf=kept)
        r['layers'][-1]['strength'] = 0.7                                                            # only the shade is built again
        self.assertTrue(np.array_equal(self.built(r, wide=180, shelf=kept)[0], self.built(r, wide=180)[0]))


class Checked(Graphic):
    def test_the_check_says_when_it_stands_where_it_should_not(self):
        img = np.zeros((1920, 1080, 3), np.uint8)
        line = lambda i, n: next(f for f in check.facts_of(i, {'glow': [{'who': w} for w in ('Ram', 'Raavan')[:n]]}) if 'glow' in f[1])
        self.assertTrue(line(img, 1)[0])
        self.assertEqual(line(img, 2)[::2], (False, 'Ram, Raavan'))
        self.assertEqual(line(img.transpose(1, 0, 2), 1)[::2], (False, 'Ram, on a thumbnail'))
        self.assertFalse([f for f in check.facts_of(img, {}) if 'glow' in f[1]])

    def test_the_critic_and_the_rules_know_the_exception(self):
        text = (config.ROOT / '.claude' / 'agents' / 'gravity-critic.md').read_text(encoding='utf-8')
        self.assertIn('graphic cover', text)
        rules = (config.ROOT / 'knowledge' / 'designer-rules.md').read_text(encoding='utf-8')
        self.assertIn('graphic cover', rules)

    def test_the_two_starting_points(self):
        found = sorted((config.ROOT / 'recipes').glob('cover-glow-*.json'))
        self.assertEqual(len(found), 2)
        for p in found:
            r = json.loads(p.read_text(encoding='utf-8'))
            self.assertEqual(shape.size(r, [2560, 1440]), (2160, 3840))
            self.assertEqual(len(glow.glowing(r)), 1)
            self.assertNotEqual(glow.glowing(r)[0]['kind'], 'person')                                # never by itself on the owner's own face
            glow.refuse(r, compose.one.parts(r))
            self.assertTrue(2 <= sum(len(w['text'].split()) for w in r['words']) <= 4)


class ByHand(Graphic):
    def desk(self, **recipe):
        f = self.dir / 'lanka.json'
        f.write_text(json.dumps({**self.cover(**recipe.pop('cover', {})), **recipe}), encoding='utf-8')
        return hand.Desk(f)

    def test_the_slider_gives_and_takes_it(self):
        d = self.desk()
        p = {q['name']: q for q in d.pieces()}
        self.assertEqual(p['Ram']['glow'], 0)
        self.assertNotIn('glow', p['the background'])
        first = hand.clean(d.recipe)
        r = d.do({'do': 'glow', 'piece': 'p1', 'much': 0.8, 'hold': 'h1'})
        self.assertNotIn('cannot', r)
        self.assertEqual(hand.clean(d.recipe)['layers'][1]['glow'], {'colour': 'ground', 'strength': 0.8})
        self.assertEqual(next(q for q in r['pieces'] if q['id'] == 'p1')['glow'], 0.8)
        d.do({'do': 'glow', 'piece': 'p1', 'much': 0, 'hold': 'h1'})
        self.assertEqual(hand.clean(d.recipe), first)
        self.assertIn('cannot', d.do({'do': 'glow', 'piece': 'p0', 'much': 1}))

    def test_a_glow_of_the_recipe_keeps_its_colour(self):
        d = self.desk(cover={'glow': {'colour': [255, 205, 0], 'width': 1.2}})
        d.do({'do': 'glow', 'piece': 'p1', 'much': 0.5})
        self.assertEqual(hand.clean(d.recipe)['layers'][1]['glow'], {'colour': [255, 205, 0], 'width': 1.2, 'strength': 0.5})
        d.do({'do': 'glow', 'piece': 'p1', 'much': 0})
        self.assertEqual({q['id']: q for q in d.pieces()}['p1']['glow'], 0)
        d.do({'do': 'glow', 'piece': 'p1', 'much': 1})
        self.assertEqual(hand.clean(d.recipe), d.first)

    def test_in_one_photo_the_page_says_why_not(self):
        d = self.desk(one_picture=True)
        was = hand.clean(d.recipe)
        self.assertIn('would look like a sticker', d.do({'do': 'glow', 'piece': 'p1', 'much': 0.7})['cannot'])
        self.assertEqual(hand.clean(d.recipe), was)

    def test_the_ground_gets_lighter_and_darker(self):
        d = self.desk()
        d.do({'do': 'light', 'piece': 'p0', 'times': 1.5})
        self.assertEqual(hand.clean(d.recipe)['layers'][0]['brightness'], 1.5)


if __name__ == '__main__':
    unittest.main()
