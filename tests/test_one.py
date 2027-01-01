"""It looks like ONE picture (GR-002, phase 5a), on made-up pictures (Ram in front of a drawn sky): the colour speckles of a dark still, the soft edge
of a cut-out, the light of the place, one grain and one black, a photo that keeps its own ground, the air around the words. Without the word
"one_picture" in a recipe everything is as before. No real pictures, no internet, no big models."""
import json
import unittest
from unittest import mock

import cv2
import numpy as np
from PIL import Image

from gravity import air, check, compose, config, glow, guards, one, origin, words
from gravity.pictures import write
from tests.test_guards import Guarded, photo


def sky(side='right', w=1280, h=720, noise=0.0):
    """A dark evening sky with a low warm sun on one side."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    img = np.ones((h, w, 3), np.float32) * np.float32([0.20, 0.15, 0.12])
    if side:
        x = {'right': 0.95, 'left': 0.05, 'above': 0.5}[side] * w
        y = (0.35 if side != 'above' else 0.0) * h
        img += np.exp(-(((xx - x) / (w * 0.22)) ** 2 + ((yy - y) / (h * 0.45)) ** 2))[..., None] * np.float32([0.35, 0.65, 0.88])
    if noise:
        n = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.0)
        img += (n / n.std() * noise)[..., None]
    return np.clip(img, 0, 1)


class Speckles(unittest.TestCase):
    def dark(self, colour_noise):
        rng = np.random.default_rng(1)
        y = np.full((400, 600), 0.10, np.float32)
        y += cv2.GaussianBlur(rng.normal(0, 0.05, y.shape).astype(np.float32), (0, 0), 0.8)                # its own grain and detail
        img = np.repeat(y[..., None], 3, 2)
        img[:, 400:] = y[:, 400:, None] * np.float32([0.45, 0.6, 2.2])                                    # a dark red cape
        img[:60] = 0.8
        for ch in (0, 2):
            n = cv2.GaussianBlur(rng.normal(0, 1, y.shape).astype(np.float32), (0, 0), 1.2)
            img[60:, :, ch] += (n / n.std() * colour_noise)[60:]
        return np.clip(img * 255, 0, 255).round().astype(np.uint8)

    def test_the_colour_goes_and_the_brightness_of_every_dot_stays(self):
        img = self.dark(0.03)
        out, much = one.calm_colour(img)
        self.assertGreater(much, one.SPECKLED)
        grey = lambda i: i.astype(np.float32) @ one.GREY
        self.assertLess(np.abs(grey(out) - grey(img))[60:].mean(), 0.6)                                   # only what 8 bits cannot say
        off = lambda i: (i[100:, 40:360, 2].astype(np.float32) - grey(i)[100:, 40:360]).std()
        self.assertLess(off(out), off(img) * 0.4)
        self.assertLess(np.abs(out[:50].astype(int) - img[:50]).max(), 2)                                 # a bright part is left alone

    def test_a_real_colour_beside_black_stays(self):
        img = self.dark(0.03)
        out = one.calm_colour(img)[0].astype(np.float32)
        red = out[100:, 440:560].reshape(-1, 3).mean(0)
        self.assertGreater(red[2], red[0] * 2.5)
        self.assertLess(abs(out[100:, 340:380, 2].mean() - out[100:, 340:380, 1].mean()), 3)               # it does not run over

    def test_a_clean_picture_and_a_see_through_part_are_untouched(self):
        img = self.dark(0)
        self.assertIs(one.calm_colour(img)[0], img)
        cut = np.dstack([self.dark(0.03), np.full((400, 600), 77, np.uint8)])
        self.assertTrue((one.calm_colour(cut)[0][..., 3] == 77).all())


class Edge(unittest.TestCase):
    def test_the_old_wall_no_longer_shines_through_the_hair(self):
        al = np.zeros((200, 200), np.float32)
        al[:, :100] = 1
        al = cv2.GaussianBlur(al, (0, 0), 4)
        hair, wall = np.float32([0.05, 0.05, 0.06]), np.float32([0.75, 0.80, 0.82])
        rgb = al[..., None] * hair + (1 - al[..., None]) * wall
        out = one.own_edge(rgb.astype(np.float32), al, 10)
        seen = (al > 0.2) & (al < 0.9)
        self.assertGreater(rgb[seen].mean(), 0.25)
        self.assertLess(out[seen].mean(), 0.12)
        self.assertTrue(np.allclose(out[:, :80], rgb[:, :80], atol=0.01))


class Light(Guarded):
    def lit(self, side='right', much=1.0, gentle=False, face_light=1.0):
        img, shape = photo()
        rgb, al = (img / 255.0).astype(np.float32), (cv2.GaussianBlur(shape, (0, 0), 2) / 255.0).astype(np.float32)
        pts = compose.faces(img)[0]['points']
        place = one.place_light(sky(side, 1200, 1500), pts.mean(0), 750)
        return rgb, al, pts, place, one.light_person(rgb, al, pts, place, 1.0, much, gentle)

    def test_the_place_says_from_where_how_strong_and_which_colour(self):
        for side, sign in (('right', 1), ('left', -1)):
            p = one.place_light(sky(side), (640, 400), 640)
            self.assertGreater(p['strength'], 0.3)
            self.assertGreater(p['way'][0] * sign, 0.6)
            self.assertGreater(p['colour'][2], p['colour'][0] * 1.2)                                       # a warm sun

    def test_without_a_clear_side_nothing_is_done(self):
        for side in (None, 'above'):
            p = one.place_light(sky(side), (640, 400), 640)
            self.assertEqual(p['strength'], 0)
            rgb = np.random.default_rng(0).random((60, 60, 3)).astype(np.float32)
            self.assertIs(one.light_person(rgb, np.ones((60, 60), np.float32), np.float32([[20, 20], [40, 20], [30, 30], [22, 40], [38, 40]]), p)[0], rgb)
        lamp = sky(None)
        cv2.circle(lamp, (1100, 300), 14, (1, 1, 1), -1)                                                   # one small lamp is no sun
        self.assertEqual(one.place_light(lamp, (640, 400), 640)['strength'], 0)

    def test_the_far_side_is_darker_the_near_edge_warmer_and_never_all_around(self):
        rgb, al, pts, place, (out, done) = self.lit('right')
        self.assertEqual(done['from'], 'right')
        self.assertTrue(0.08 < done['shade'] < 0.25)
        gain = ((out @ one.GREY) + 0.01) / ((rgb @ one.GREY) + 0.01)
        c, wide = pts.mean(0), np.linalg.norm(pts[1] - pts[0])
        rows = slice(int(c[1] - wide), int(c[1] + wide * 0.5))
        inside = al > 0.95
        x = np.arange(al.shape[1])[None, :].repeat(al.shape[0], 0)
        left, right = [inside & (np.abs(x - (c[0] + s * wide * 1.2)) < wide * 0.15) for s in (-1, 1)]
        left[:rows.start], left[rows.stop:], right[:rows.start], right[rows.stop:] = False, False, False, False
        self.assertLess(np.median(gain[left]), 0.92)
        self.assertLessEqual(gain[inside & (x < c[0] - wide * 0.4)].max(), 1.06)                           # no light at all on the far half's edge
        rim = inside & (cv2.distanceTransform((al > 0.5).astype(np.uint8), cv2.DIST_L2, 5) < 10) & (x > c[0] + wide * 0.8)
        self.assertGreater(np.median(gain[rim]), 1.08)
        middle = inside & (np.abs(x - c[0]) < wide * 0.2)
        middle[:rows.start], middle[rows.stop:] = False, False
        self.assertLess(abs(np.median(gain[middle]) - 1), 0.08)
        self.assertEqual(out.shape, rgb.shape)

    def test_the_other_way_round_it_is_the_mirror(self):
        rgb, al, pts, _, (out, done) = self.lit('left')
        self.assertEqual(done['from'], 'left')
        x = np.arange(al.shape[1])[None, :].repeat(al.shape[0], 0)
        far = (al > 0.95) & (x > pts.mean(0)[0] + np.linalg.norm(pts[1] - pts[0]))
        self.assertLess(np.median((out[far] @ one.GREY + 0.01) / (rgb[far] @ one.GREY + 0.01)), 0.95)

    def test_an_actor_gets_a_gentle_shade_and_no_edge(self):
        rgb, al, pts, place, (out, done) = self.lit('right', gentle=True)
        self.assertEqual(done['edge'], 0)
        self.assertLess(done['shade'], 0.12)
        self.assertLess(((out @ one.GREY + 0.01) / (rgb @ one.GREY + 0.01))[al > 0.95].max(), 1.06)

    def test_who_is_an_actor(self):
        for name, kind in (('hero.png', 'film'), ('ram.png', 'owner'), ('raavan.png', 'game')):
            write(self.dir / name, np.zeros((4, 4, 3), np.uint8))
            origin.mark(self.dir / name, **{'from': kind})
        self.assertTrue(one.gentle(self.dir / 'hero.png', True))
        self.assertFalse(one.gentle(self.dir / 'ram.png', False))
        self.assertFalse(one.gentle(self.dir / 'raavan.png', False))
        write(self.dir / 'who.png', np.zeros((4, 4, 3), np.uint8))
        self.assertTrue(one.gentle(self.dir / 'who.png', False))                                          # nobody knows: the careful way
        self.assertFalse(one.gentle(self.dir / 'who.png', True))                                          # a "person" layer is the owner

    def test_a_face_lit_from_that_side_already_gets_less_shade(self):
        img, shape = photo()
        rgb, al, pts = (img / 255.0).astype(np.float32), (shape / 255.0).astype(np.float32), compose.faces(img)[0]['points']
        place = one.place_light(sky('right', 1200, 1500), pts.mean(0), 750)
        ramp = np.clip((np.arange(1200) - pts.mean(0)[0]) / 120, -1, 1)[None, :, None].astype(np.float32)
        plain, already = [one.light_person(i, al, pts, place)[1] for i in (rgb, np.clip(rgb * (0.75 + 0.35 * ramp), 0, 1))]
        self.assertLess(already['shade'], plain['shade'] * 0.6)


class Finish(unittest.TestCase):
    def layers(self):
        """A grainy sky, a smooth person in front of it with deeper blacks."""
        h, w = 700, 1000
        pic = sky('right', w, h, noise=0.012) + 0.04
        al = np.zeros((h, w), np.float32)
        al[150:, 250:650] = 1
        him = np.clip(np.linspace(0.0, 0.6, 400), 0, 1)[None, :, None].repeat(550, 0).repeat(3, 2).astype(np.float32)
        pic[150:, 250:650] = him
        return pic, [{'kind': 'backdrop', 'who': 'the sky', 'al': np.ones((h, w), np.float32), 'photo': True}, {'kind': 'person', 'who': 'Ram', 'al': al, 'photo': True}]

    def test_the_smooth_layer_gets_the_grain_of_the_main_one_and_nothing_is_smoothed(self):
        pic, layers = self.layers()
        out, facts = one.same_finish(pic, layers, 1.0)
        sky_, ram = facts
        self.assertTrue(sky_['main'] and not ram['main'])
        self.assertLess(ram['grain_before'], sky_['grain_before'] * 0.2)
        self.assertGreater(ram['grain'], sky_['grain'] * 0.7)
        self.assertLess(ram['grain'], sky_['grain'] * 1.4)
        self.assertGreaterEqual(sky_['grain'], sky_['grain_before'] * 0.98)

    def test_the_grain_has_the_same_size_too(self):
        pic, layers = self.layers()
        out, _ = one.same_finish(pic, layers, 1.0)
        y = out @ one.GREY
        there = np.zeros(y.shape, bool)
        there[200:650, 450:600] = True
        ram, sky_ = [np.array(one._filled(one.grain_of(y, m)))[2] for m in (there, np.roll(there, 330, 1))]
        for a, b in zip(ram, sky_):
            self.assertLess(abs(np.log2(a / b)), 0.6)

    def test_the_deeper_black_comes_up_a_little(self):
        pic, layers = self.layers()
        out, facts = one.same_finish(pic, layers, 1.0)
        self.assertGreater(facts[1]['black_lifted'], 0.01)
        self.assertGreater(out[300:500, 252:262].mean(), pic[300:500, 252:262].mean() + 0.01)
        self.assertLess(np.abs(out[200:600, 600:640].mean() - pic[200:600, 600:640].mean()), 0.03)          # the bright part stays


class Away(unittest.TestCase):
    def test_a_spot_of_light_goes_and_the_rest_stays(self):
        F = compose.Frame({'size': [640, 360], 'layers': []}, '.')
        rng = np.random.default_rng(2)
        clean = np.clip(np.linspace(0.15, 0.30, 640, dtype=np.float32)[None, :, None] + rng.normal(0, 0.012, (360, 640, 1)).astype(np.float32), 0, 1) * np.float32([1, 1, 1])
        spot = np.exp(-(((F.xx - 320) / 12) ** 2 + ((F.yy - 180) / 12) ** 2))[..., None] * np.float32([0.7, 0.45, 0.1])
        F.pic = np.clip(clean + spot, 0, 1)
        was = F.pic.copy()
        compose.light(F, {'mode': 'away', 'at': [0.5, 0.5], 'size': [0.035, 0.06]})
        self.assertLess(np.abs(cv2.GaussianBlur(F.pic - clean, (0, 0), 3)).max(), 0.05)                    # as if the lamp had never been there
        self.assertLess(np.abs(F.pic - was)[:, :220].max(), 1e-4)                                          # nothing changed further away
        self.assertGreater((F.pic - cv2.GaussianBlur(F.pic, (0, 0), 1.5))[170:190, 310:330].std(), 0.004)  # and the grain is still there


class Built(Guarded):
    def place(self, **recipe):
        r = self.recipe(eye_distance=0.10, at=[0.45, 0.45])
        write(self.dir / 'sky.png', (sky('right', noise=0.012) * 255).astype(np.uint8))
        return {**r, 'finish': {'dark_corners': 0}, **recipe}

    def test_the_word_in_the_recipe_and_the_switch_decide(self):
        plain = np.asarray(compose.build(self.place(), self.dir)[0]).astype(int)
        new, facts = compose.build(self.place(one_picture=True), self.dir)
        self.assertGreater(np.abs(np.asarray(new).astype(int) - plain).max(), 8)
        self.assertEqual(facts['light'][0]['from'], 'right')
        self.assertEqual({f['who'] for f in facts['finish']}, {'sky.png', 'Ram'})
        s = dict(config.settings(), one_picture=False)
        with mock.patch.object(config, 'settings', return_value=s):
            self.assertTrue(np.array_equal(np.asarray(compose.build(self.place(one_picture=True), self.dir)[0]).astype(int), plain))
        for r in (False, {k: False for k in one.PARTS}):
            self.assertTrue(np.array_equal(np.asarray(compose.build(self.place(one_picture=r), self.dir)[0]).astype(int), plain))

    def test_a_face_is_never_moved(self):
        a, b = [np.asarray(compose.build(self.place(one_picture=v), self.dir)[0])[..., ::-1] for v in (False, True)]
        lines = [cv2.Laplacian(cv2.GaussianBlur(cv2.cvtColor(i.copy(), cv2.COLOR_BGR2GRAY), (0, 0), 2)[180:480, 440:720].astype(np.float32), cv2.CV_32F) for i in (a, b)]
        (dx, dy), _ = cv2.phaseCorrelate(*lines)                                                          # his lines (glasses, mouth, jaw) lie where they lay
        self.assertLess(max(abs(dx), abs(dy)), 0.3)

    def test_an_even_place_gives_no_light_and_the_designers_own_numbers_count(self):
        r = self.place(one_picture={'finish': False, 'edge': False})
        write(self.dir / 'sky.png', (sky(None) * 255).astype(np.uint8))
        img, facts = compose.build(r, self.dir)
        self.assertEqual((facts['light'][0]['strength'], facts['light'][0]['shade']), (0, 0))
        r['layers'][1]['side_shade'] = 0.3
        self.assertGreater(np.abs(np.asarray(compose.build(r, self.dir)[0]).astype(int) - np.asarray(img).astype(int)).max(), 10)


class Ground(Guarded):
    def sign(self):
        """A sign on its own dark ground, in front of an evening sky."""
        img = (sky('right', 800, 450) * 255).astype(np.uint8)
        for k in range(6):
            cv2.rectangle(img, (60 + k * 115, 150), (140 + k * 115, 360), (180, 150, 250), -1)
        img[400:] = (22, 18, 20)
        write(self.dir / 'sign.png', img)
        city = np.full((900, 506, 3), 60, np.uint8)
        for k in range(40):
            cv2.rectangle(city, (k * 37 % 480, k * 61 % 860), (k * 37 % 480 + 24, k * 61 % 860 + 40), (90, 180, 220), -1)
        write(self.dir / 'city.png', city)

    def cover(self, **sign):
        self.sign()
        return {'size': [540, 960], 'finish': {'grain': 0, 'dark_corners': 0},
                'layers': [{'kind': 'backdrop', 'picture': 'city.png', 'shapes': False, 'spot': None},
                           {'kind': 'picture', 'picture': 'sign.png', 'width': 1.0, 'anchor': [0.5, 0], 'at': [0.5, 0.05], **sign}]}

    def test_a_picture_goes_on_downwards_by_itself(self):
        img, facts = compose.build(self.cover(ground=True), self.dir, guard=True)
        out = np.asarray(img).astype(np.float32)
        without = self.cover(ground=True)
        without['layers'] = without['layers'][1:]
        self.assertLess(np.abs(np.asarray(compose.build(without, self.dir)[0]).astype(int) - np.asarray(img)).max(), 2)        # nothing of the city is left
        end = int(960 * 0.05 + 540 * 450 / 800)
        self.assertLess(np.abs(out[end + 1] - out[end - 1]).mean(), 6)                                    # no line where the picture ends
        self.assertGreater(out[:10].mean(), 20)                                                           # and its sky goes on upwards
        self.assertGreater(out[end + 40:].max(), 40)                                                      # its own colours, not a black hole
        self.assertFalse([f for f in facts['guards'] if f['guard'] == 'ground'])

    def test_it_gets_softer_and_darker(self):
        out = np.asarray(compose.build(self.cover(ground=True), self.dir)[0].convert('L')).astype(np.float32)
        fine = lambda a: np.abs(a - cv2.GaussianBlur(a, (0, 0), 3)).mean()
        self.assertGreater(fine(out[100:330]), fine(out[600:]) * 4)
        darker = np.asarray(compose.build(self.cover(ground={'dark': 0.2}), self.dir)[0].convert('L')).astype(np.float32)
        self.assertLess(darker[700:].mean(), out[700:].mean() * 0.8)

    def test_what_a_crop_left_away_is_the_first_ground(self):
        a, b = [np.asarray(compose.build(self.cover(ground=True, crop=c, anchor=[0.5, 0]), self.dir)[0]).astype(int) for c in ([0, 0, 1, 1], [0, 0, 1, 0.75])]
        rows = slice(60, 48 + int(540 * 450 / 800 * 0.7))
        self.assertLess(np.abs(a[rows] - b[rows]).mean(), 2)
        self.assertLess(np.abs(a[330:345] - b[330:345]).mean(), 12)

    def test_two_photos_that_melt_into_each_other_are_a_question(self):
        _, facts = compose.build(self.cover(fade_bottom=0.15), self.dir, guard=True)
        asked = [f for f in facts['guards'] if f['guard'] == 'ground']
        self.assertEqual([f['how'] for f in asked], ['ask'])
        self.assertIn('"ground": true', asked[0]['fix'])
        self.assertTrue(guards.questions(facts['guards']))
        r = self.cover(fade_bottom=0.15)                                                                  # over smoke or one colour nobody asks about a calm end
        r['layers'][0] = {'kind': 'backdrop'}
        r['layers'][1]['picture'] = 'calm.png'
        write(self.dir / 'calm.png', (sky('right', 800, 450) * 255).astype(np.uint8))
        self.assertFalse([f for f in compose.build(r, self.dir, guard=True)[1]['guards'] if f['guard'] == 'ground'])


class Shadow(unittest.TestCase):
    def test_the_words_shadow_fades_out_before_its_layer_ends(self):
        def put(wide):
            img = Image.new('RGB', (1280, 720), (200, 200, 200))
            box = words.put_all(img, [{'text': 'LANKA', 'style': 'outline', 'size': 0.2, 'at': [0.3, 0.3], 'tilt': 0}], 0, wide_shadow=wide)[0]['box']
            return np.asarray(img.convert('L')).astype(int), box
        old, box = put(False)
        new, _ = put(True)
        below = box[1] + box[3] + 16
        step = lambda a: np.abs(a[below, box[0] + 60:box[0] + box[2] - 60] - a[below - 1, box[0] + 60:box[0] + box[2] - 60]).max()
        self.assertGreater(step(old), 12)                                                                 # the straight line the critic saw
        self.assertLess(step(new), 8)
        inside = (slice(box[1], box[1] + box[3] - 40), slice(box[0] + 40, box[0] + box[2] - 40))
        self.assertLess(np.abs(old[inside] - new[inside]).max(), 20)                                      # the same shadow, only whole


class Air(Guarded):
    def built(self, **word):
        r = self.recipe(eye_distance=0.09, at=[0.5, 0.60])
        r['words'] = [{'text': 'LANKA', 'style': 'outline', 'size': 0.12, 'at': [0.36, 0.02], 'tilt': 0, **word}]
        return compose.build(r, self.dir, guard=True)

    def test_words_on_the_hair_and_words_with_air(self):
        near = self.built(at=[0.36, 0.13])[1]['air']['words'][0]
        far = self.built(at=[0.02, 0.02])[1]['air']['words'][0]
        self.assertEqual((near['who'], near['text']), ('Ram', 'LANKA'))
        self.assertLess(near['dots'], air.WORDS)
        self.assertGreater(far['dots'], 100)
        self.assertEqual([l[0] for l in air.lines({'words': [near]})], [False])
        self.assertEqual([l[0] for l in air.lines({'words': [far]})], [True])

    def test_the_check_says_it(self):
        img, facts = self.built(at=[0.36, 0.13])
        said = [l for l in check.facts_of(np.asarray(img)[..., ::-1].copy(), facts) if 'air' in l[1]]
        self.assertFalse(said[0][0])
        self.assertIn('LANKA', said[0][2])
        self.assertFalse([l for l in check.facts_of(np.asarray(img)[..., ::-1].copy(), {}) if 'air' in l[1]])    # a picture without a recipe

    def two(self, at):
        other, _ = photo(ground=(60, 60, 60))
        write(self.dir / 'raavan.png', other)
        r = self.recipe(eye_distance=0.06, at=at)
        r['layers'].insert(1, {'kind': 'picture', 'picture': 'raavan.png', 'who': 'Raavan', 'height': 1.0, 'at': [0.5, 0.5]})
        return compose.build(r, self.dir, guard=True)[1]['air']['heads'][0]

    def test_one_head_before_another_face(self):
        apart, over = self.two([0.12, 0.6]), self.two([0.47, 0.75])
        self.assertEqual((over['over'], over['face']), ('Ram', 'Raavan'))
        self.assertGreater(over['covered'], air.COVERED)
        self.assertGreater(apart['dots'], air.HEADS)
        self.assertEqual([l[0] for l in air.lines({'heads': [over]})], [False])
        self.assertIn('covers', air.lines({'heads': [over]})[0][2])
        self.assertEqual([l[0] for l in air.lines({'heads': [apart]})], [True])

    def test_it_only_measures(self):
        r = self.recipe()
        a, b = [np.asarray(compose.build(r, self.dir, guard=g)[0]) for g in (False, True)]
        self.assertTrue(np.array_equal(a, b))



class Starts(unittest.TestCase):
    def test_every_starting_point_is_one_picture_with_one_ground(self):
        for p in sorted((config.ROOT / 'recipes').glob('*.json')):
            r = json.loads(p.read_text(encoding='utf-8'))
            if glow.glowing(r):                                                                            # a graphic cover: one figure on a coloured ground, no photo
                self.assertEqual(r['one_picture'], {'light': False, 'finish': False}, p.name)
            else:
                self.assertIs(r.get('one_picture'), True, p.name)
            for L in r['layers']:
                self.assertFalse(L['kind'] == 'picture' and L.get('fade_bottom'), p.name)       # nothing sharp that melts into another photo below it
        self.assertTrue(config.settings()['one_picture'])


if __name__ == '__main__':
    unittest.main()
