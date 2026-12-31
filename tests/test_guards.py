"""No broken faces: the guards on made-up pictures (Ram and Raavan of a made-up Ramayan game, drawn by code). A head with a bite, a blurred
face, a hand that moved, a photo that ends too early, a dark face; the smoothing that leaves hands alone; cut first, enlarge after.
No real pictures, no internet, no big models."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import cv2
import numpy as np

from gravity import check, cli, compose, config, cutout, guards, memory, model, origin, verdict
from gravity.pictures import faces, grow_shape, keep_real, read, write
from tests import builder_0_4_0
from tests.test_alike import drawn_face
from tests.test_headset import _finder_is_here

SKIN = (120, 160, 205)


def photo(shirt='plain', hand=None, ground=(225, 222, 215), soft=0):
    """Ram from the chest up in front of a wall, 1200 x 1500: (the photo, his shape)."""
    rng = np.random.default_rng(4)
    face = cv2.resize(drawn_face(w=1200, h=1440), (600, 720), interpolation=cv2.INTER_AREA)
    img = np.full((1500, 1200, 3), ground, np.uint8)
    shape = np.zeros((1500, 1200), np.uint8)
    cv2.ellipse(shape, (600, 1500), (520, 560), 0, 0, 360, 255, -1)                                    # the shoulders
    cloth = np.full_like(img, (60, 50, 150))
    if shirt == 'stripes':
        cloth[:, ::24] = (240, 240, 240)
        cloth = np.where((np.arange(1200) // 14 % 2)[None, :, None] > 0, np.uint8([[[235, 235, 235]]]), np.uint8([[[50, 40, 140]]])).repeat(1500, 0)
    img[shape > 0] = cloth[shape > 0]
    head = np.zeros((720, 600), np.uint8)
    cv2.ellipse(head, (300, 317), (186, 274), 0, 0, 360, 255, -1)
    cv2.rectangle(head, (205, 520), (395, 719), 255, -1)
    y, x = 330, 300
    img[y:y + 720, x:x + 600][head > 0] = face[head > 0]
    shape[y:y + 720, x:x + 600][head > 0] = 255
    img[y + 260:y + 266, x + 150:x + 450] = 20                                                       # his glasses: hard lines in every direction
    for cx in (230, 370):
        cv2.circle(img, (x + cx, y + 290), 46, (20, 20, 20), 5, cv2.LINE_AA)
    if hand:
        h = np.zeros((1500, 1200), np.uint8)
        cv2.ellipse(h, (900, 1330), (90, 120), 0, 0, 360, 255, -1)
        lay = img.copy()
        lay[h > 0] = SKIN
        for k in range(-3, 4):
            cv2.line(lay, (900 + k * 24, 1240), (900 + k * 24, 1330), (70, 95, 130), 3, cv2.LINE_AA)
        cv2.line(lay, (830, 1350), (970, 1350), (70, 95, 130), 3, cv2.LINE_AA)
        if hand == 'moved':
            lay = cv2.blur(lay, (61, 5))
            h = cv2.dilate(h, np.ones((5, 61), np.uint8))
        img = np.where(h[..., None] > 0, lay, img)
        shape[h > 0] = 255
    img = np.clip(img.astype(np.int16) + rng.integers(-2, 3, img.shape[:2])[..., None], 0, 255).astype(np.uint8)
    return (cv2.GaussianBlur(img, (0, 0), soft) if soft else img), shape


def bitten(shape):
    s = shape.copy()
    cv2.ellipse(s, (760, 420), (120, 130), 0, 0, 360, 0, -1)                                         # the hair on one side is gone
    return s


@unittest.skipUnless(_finder_is_here(), 'the small face finder is not on this computer')
class Guarded(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.set()
        for m in (mock.patch.object(config, 'hand_model', return_value=''),
                  mock.patch.object(cutout, '_session', side_effect=AssertionError('a test opened the real cut-out model'))):
            m.start()
            self.addCleanup(m.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def set(self, edit=lambda s: s, **more):
        img, shape = photo(**more)
        write(self.dir / 'ram.png', img)
        write(self.dir / 'ram-cut.png', np.dstack([img, edit(shape)]))

    def recipe(self, sky=(200, 150, 90), **layer):
        write(self.dir / 'sky.png', np.full((360, 640, 3), sky, np.uint8))
        return {'size': [1280, 720], 'light': [255, 220, 180], 'finish': {'grain': 0, 'dark_corners': 0},
                'layers': [{'kind': 'backdrop', 'picture': 'sky.png', 'shapes': False, 'spot': None},
                           {'kind': 'person', 'who': 'Ram', 'picture': 'ram.png', 'cutout': 'ram-cut.png', 'eye_distance': 0.075, 'at': [0.4, 0.60], 'shadow': 0.1, **layer}]}

    def found(self, recipe=None, kinds=('stop', 'ask')):
        _, facts = compose.build(recipe or self.recipe(), self.dir, guard=True)
        return {(f['guard'], f['how']) for f in facts['guards'] if f['how'] in kinds}


class Measures(unittest.TestCase):
    def test_a_clean_edge_is_crisp_and_a_blurred_one_is_not(self):
        g = np.zeros((200, 200), np.uint8)
        cv2.circle(g, (100, 100), 60, 200, -1, cv2.LINE_AA)
        all_ = np.ones(g.shape, bool)
        clean, soft = guards.crisp(g, all_), guards.crisp(cv2.GaussianBlur(g, (0, 0), 3), all_)
        self.assertGreater(clean, 2.0)
        self.assertLess(soft, 1.7)

    def test_a_thing_that_moved_sideways_counts_as_soft_although_its_other_edges_are_sharp(self):
        g = np.zeros((200, 200), np.uint8)
        cv2.rectangle(g, (50, 50), (150, 150), 200, -1)
        moved = cv2.blur(g, (15, 1))
        self.assertGreater(guards.crisp(g, np.ones(g.shape, bool)), 2.4)
        self.assertLess(guards.crisp(moved, np.ones(g.shape, bool)), 1.7)

    def test_nothing_to_measure_is_no_verdict(self):
        self.assertEqual(guards.crisp(np.full((50, 50), 90, np.uint8), np.ones((50, 50), bool)), 0.0)


class Heads(Guarded):
    def say(self, edit=lambda s: s, **more):
        img, shape = photo(**more)
        return [(f['guard'], f['how']) for f in guards.of_head(img, edit(shape), faces(img)[0]['points'], 'Ram')]

    def test_a_whole_head_passes(self):
        self.assertEqual(self.say(), [('head', 'ok')])

    def test_a_bite_out_of_the_hair_stops(self):
        self.assertIn(('head', 'stop'), self.say(bitten))

    def test_a_head_without_its_top_stops(self):
        def flat(s):
            s = s.copy()
            s[:560] = 0
            return s
        self.assertIn(('head', 'stop'), self.say(flat))

    def test_hands_on_the_head_are_a_question_and_no_verdict(self):
        def arms(s):
            s = s.copy()
            for side in (-1, 1):                                          # both elbows out, the hands on the hair
                cv2.line(s, (600 + side * 60, 380), (600 + side * 560, 640), 255, 70)
                cv2.line(s, (600 + side * 560, 640), (600 + side * 420, 1100), 255, 70)
            return s
        r = self.say(arms)
        self.assertIn(('head', 'ask'), r)
        self.assertNotIn(('head', 'stop'), r)

    def test_dark_hair_in_front_of_a_dark_wall_is_a_question(self):
        self.assertEqual(self.say(ground=(30, 35, 45)), [('head', 'ask')])

    def test_a_square_corner_at_the_side_of_the_head_is_a_question(self):
        def box(s):
            s = s.copy()
            s[455:800, 640:800] = 255                                     # a strip with a square top beside his hair
            return s
        img, shape = photo()
        said = guards.of_head(img, box(shape), faces(img)[0]['points'], 'Ram')
        self.assertEqual([f['how'] for f in said if 'square corner on the right' in f['what']], ['ask'])
        turn = guards.square(img, box(shape), faces(img)[0]['points'])[0][0]
        self.assertTrue(80 < turn < 100, turn)
        self.assertTrue(all(c[0] < guards.SQUARE for c in guards.square(img, shape, faces(img)[0]['points'])))
        dark = img.copy()
        dark[box(shape) == 0] = (22, 20, 20)                               # a ground as dark as the strip: nobody sees the corner
        dark[455:800, 640:800][shape[455:800, 640:800] == 0] = (22, 20, 20)
        p = faces(img)[0]['points']
        self.assertFalse([f for f in guards.of_head(img, box(shape), p, 'Ram', (dark, p)) if 'square' in f['what']])

    def test_no_head_in_the_shape_stops(self):
        self.assertEqual(self.say(lambda s: np.zeros_like(s)), [('head', 'stop')])


class Building(Guarded):
    def test_a_good_photo_passes(self):
        self.assertEqual(self.found(), set())

    def test_a_blurred_face_stops(self):
        self.set(soft=9)
        self.assertIn(('face', 'stop'), self.found())

    def test_a_bitten_head_stops(self):
        self.set(bitten)
        self.assertIn(('head', 'stop'), self.found())

    def test_a_photo_that_ends_early_stops_when_the_shirt_would_be_stretched(self):
        self.set(shirt='stripes')
        early = self.recipe(at=[0.4, 0.40], eye_distance=0.05)
        _, facts = compose.build(early, self.dir, guard=True)
        end = [f for f in facts['guards'] if f['guard'] == 'end']
        self.assertEqual([f['how'] for f in end], ['stop'])
        self.assertIn('bottom', end[0]['what'])
        self.assertEqual(self.found(self.recipe(at=[0.4, 0.66], eye_distance=0.05)), set())                # laid lower: the frame's edge cuts him
        self.set()                                                                    # plain cloth: nothing to see
        self.assertNotIn(('end', 'stop'), self.found(early))

    def test_a_cut_out_that_ends_in_the_air_stops(self):
        r = self.recipe()
        r['layers'][1] = {'kind': 'picture', 'who': 'Ram', 'picture': 'ram.png', 'cutout': 'ram-cut.png', 'height': 0.9, 'anchor': [0.5, 0.5], 'at': [0.5, 0.45]}
        self.assertIn(('end', 'stop'), self.found(r))
        r['layers'][1].update(height=1.2, at=[0.5, 0.62])
        self.assertNotIn(('end', 'stop'), self.found(r))

    def test_the_edge_of_a_still_is_a_question_unless_it_melts_or_something_lies_over_it(self):
        write(self.dir / 'still.png', np.full((400, 400, 3), 90, np.uint8))
        r = self.recipe()
        r['layers'][1] = {'kind': 'picture', 'picture': 'still.png', 'height': 1.2, 'align': 'left'}
        self.assertEqual(self.found(r), {('end', 'ask')})
        r['layers'][1]['fade_right'] = 0.2
        self.assertEqual(self.found(r), set())
        r['layers'][1].pop('fade_right')
        r['layers'].append({'kind': 'picture', 'picture': 'sky.png', 'width': 0.8, 'height': None, 'align': 'right', 'fade_left': 0.05})
        r['layers'][2].pop('height')
        self.assertEqual({f for f in self.found(r) if 'stop' in f}, set())

    def test_a_dark_face_in_front_of_a_bright_sky(self):
        r = self.recipe(sky=(250, 245, 240), brightness=0.30, contrast=1.0, face_lift=0)
        self.assertTrue(any(g == 'light' for g, _ in self.found(r)))
        self.assertFalse(any(g == 'light' for g, _ in self.found(self.recipe(sky=(250, 245, 240)))))
        self.assertFalse(any(g == 'light' for g, _ in self.found(self.recipe(sky=(5, 5, 5), brightness=0.45, contrast=1.0))))        # dark film, darker ground

    def test_a_hand_that_moved(self):
        self.set(hand='moved')
        low = self.recipe(at=[0.4, 0.40], eye_distance=0.05)                                               # the hand is in the frame
        self.assertIn(('hand', 'ask'), self.found(low))                               # without the hand finder: a question
        with mock.patch.object(guards, 'palms', side_effect=lambda img: [(0, 0, img.shape[1], img.shape[0])]), \
                mock.patch.object(guards, 'hands', side_effect=lambda *a, _h=guards.hands: [(m, True) for m, _ in _h(*a)]):
            self.assertIn(('hand', 'stop'), self.found(low))
        self.set(hand='still')
        self.assertFalse(any(g == 'hand' for g, _ in self.found(low)))


class Smoothing(Guarded):
    def build(self, recipe, **settings):
        s = dict(config.settings(), **settings)
        with mock.patch.object(config, 'settings', return_value=s):
            return np.asarray(compose.build(recipe, self.dir)[0]).astype(int)

    def test_with_the_switches_off_it_is_the_picture_of_0_4_0_dot_for_dot(self):
        self.set(hand='still', shirt='stripes')
        r = self.recipe(at=[0.4, 0.45], hide_mic=True)
        r['words'] = [{'text': 'LANKA!', 'size': 0.16, 'at': [0.05, 0.1]}, {'text': 'KAHAN?', 'style': 'outline', 'size': 0.1, 'at': [0.6, 0.7]}]
        old = np.asarray(builder_0_4_0.build(r, self.dir)[0]).astype(int)
        self.assertTrue(np.array_equal(old, self.build(r, keep_hands=False, guards=False)))
        self.assertFalse(np.array_equal(old, self.build(r)))

    def test_a_hand_keeps_its_detail_and_the_shirt_is_calmed_as_before(self):
        self.set(hand='still')
        r = self.recipe(at=[0.4, 0.40], eye_distance=0.05)
        new, old = self.build(r), self.build(r, keep_hands=False)
        diff = np.abs(new - old).sum(-1)
        ys, xs = np.nonzero(diff > 6)
        self.assertGreater(len(xs), 50)
        k = 1280 * 0.05 / 138                                                          # the photo's scale (the eyes are about 138 apart)
        self.assertGreater(xs.min(), 640 * 0.4 + 200 * k)                             # only on his hand's side, nothing on the face
        self.assertGreater(ys.min(), 0.40 * 720 + 300 * k)

    def test_a_soft_photo_is_not_smoothed_further(self):
        img, shape = photo(soft=9)
        g = np.clip(img / 255.0, 0, 1).astype(np.float32)
        self.assertEqual(guards.spare(g, shape / 255.0, faces(img)[0]['points']).max(), 0)
        img, shape = photo()
        self.assertGreater(guards.spare((img / 255.0).astype(np.float32), shape / 255.0, faces(img)[0]['points']).max(), 0.99)


class Command(Guarded):
    def run_(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as s:
            r = cli.main([str(a) for a in args])
        return r, s.getvalue()

    def test_a_broken_face_stops_the_build_and_says_what_to_do(self):
        self.set(bitten)
        rp = self.dir / 'with-face.json'
        rp.write_text(json.dumps(self.recipe()), encoding='utf-8')
        r, said = self.run_('build', rp)
        self.assertEqual(r, 1)
        self.assertFalse((self.dir / 'thumbnail-with-face.jpg').exists())
        self.assertTrue((self.dir / 'thumbnail-with-face-stopped.jpg').exists())
        self.assertIn('STOP Ram', said)
        self.assertIn('->', said)
        r, _ = self.run_('build', rp, '--anyway')                                        # he wants to see it
        self.assertEqual((r, (self.dir / 'thumbnail-with-face.jpg').exists()), (0, True))

    def test_guards_off_only_tells(self):
        self.set(bitten)
        rp = self.dir / 'with-face.json'
        rp.write_text(json.dumps(self.recipe()), encoding='utf-8')
        with mock.patch.object(config, 'settings', return_value=dict(config.settings(), guards=False)):
            r, said = self.run_('build', rp)
        self.assertEqual((r, (self.dir / 'thumbnail-with-face.jpg').exists()), (0, True))
        self.assertIn('STOP Ram', said)

    def test_a_photo_is_judged_before_it_is_used(self):
        self.assertEqual(self.run_('guard', self.dir / 'ram-cut.png')[0], 0)
        self.set(soft=12)
        r, said = self.run_('guard', self.dir / 'ram.png')
        self.assertEqual(r, 1)
        self.assertIn('blurred', said)

    def test_the_critic_gets_the_questions_and_a_stop_is_a_must(self):
        img = np.full((720, 1280, 3), 120, np.uint8)
        t = write(self.dir / 'thumbnail-a.jpg', img)
        ask = {'guard': 'head', 'how': 'ask', 'who': 'Ram', 'what': 'half of the outline has the colour of the wall', 'fix': 'another picture', 'number': 0.5, 'mark': 0.35}
        stop = dict(ask, how='stop', what='a piece of the head is missing')
        t.with_suffix('.facts.json').write_text(json.dumps({'words': [], 'guards': [ask, stop]}), encoding='utf-8')
        s = dict(config.settings(), min_score=9.5, gate=False)
        with mock.patch.object(config, 'settings', return_value=s), contextlib.redirect_stdout(io.StringIO()):
            check.check([t], title='Lanka', about='Ram builds a bridge.')
            job = (self.dir / 'critic-job.txt').read_text(encoding='utf-8')
            self.assertIn('half of the outline', job)
            self.assertNotIn('a piece of the head is missing', job)                       # code is sure: no need to ask
            row = {'file': 'thumbnail-a.jpg', 'score': 9.8, 'suits_video': {'yes': True}, 'keeps_promise': {'yes': True}, 'findings': []}

            def judge(asked):
                (self.dir / 'critic.json').write_text(json.dumps({'thumbnails': [dict(row, asked=asked)]}), encoding='utf-8')
                return verdict.judge(self.dir, lambda *_: None)['thumbnail-a.jpg']
            lacks = [w for _, w, _ in judge([])['missing']]
            self.assertTrue(any('a piece of the head' in w for w in lacks))
            self.assertTrue(any('did not answer' in w for w in lacks))
            t.with_suffix('.facts.json').write_text(json.dumps({'words': [], 'guards': [ask]}), encoding='utf-8')
            check.check([t], title='Lanka', about='Ram builds a bridge.')
            q = 'thumbnail-a.jpg: Ram: ' + ask['what']
            self.assertEqual(judge([{'question': q, 'broken': False, 'why': 'all the hair is there'}])['do'], 'show')
            self.assertEqual(judge([{'question': q, 'broken': True, 'why': 'the hair is gone on the right'}])['do'], 'fix')


class CutFirst(Guarded):
    def quiet(self, f, *a, **k):
        with contextlib.redirect_stdout(io.StringIO()) as s:
            r = f(*a, **k)
        return r, s.getvalue()

    def test_a_picture_that_was_enlarged_is_named(self):
        small = read(self.dir / 'ram.png')[300:1100, 200:1000]
        write(self.dir / 'raavan.png', small)
        self.assertEqual(cutout.enlarged(self.dir / 'raavan.png', small), '')
        big = cv2.resize(small, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
        write(self.dir / 'raavan-big.png', big)
        self.assertIn('raavan.png', cutout.enlarged(self.dir / 'raavan-big.png', big))       # its small one lies beside it
        write(self.dir / 'other.png', big)
        self.assertIn('no fine detail', cutout.enlarged(self.dir / 'other.png', big))
        origin.made(self.dir / 'other.png', self.dir / 'raavan.png', 'sharpen')
        self.assertIn('sharpen', cutout.enlarged(self.dir / 'other.png', big))               # written down: the surest

    def test_cut_warns_and_still_cuts(self):
        img, shape = photo()
        origin.made(self.dir / 'ram.png', write(self.dir / 'first.png', img[::3, ::3]), 'sharpen')
        with mock.patch.object(cutout, 'matte', return_value=bitten(shape).astype(np.float32) / 255):
            out, said = self.quiet(cutout.cut, self.dir / 'ram.png', way='once')
        self.assertIn('cut first, enlarge after', said)
        self.assertIn('a piece of the head is missing', said)
        self.assertEqual(read(out, cv2.IMREAD_UNCHANGED).shape[2], 4)

    def test_a_cut_out_is_enlarged_with_its_shape(self):
        img, shape = photo()
        img, shape = img[400:800, 400:800], shape[400:800, 400:800]
        write(self.dir / 'head-cut.png', np.dstack([img, shape]))

        def program(src, out, scale):
            write(out, cv2.resize(read(src), None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC))
            return out
        with mock.patch.object(model, '_sharpen', side_effect=program):
            self.quiet(model.sharpen, self.dir / 'head-cut.png', self.dir / 'head-big.png')
        big = read(self.dir / 'head-big.png', cv2.IMREAD_UNCHANGED)
        self.assertEqual(big.shape, (1600, 1600, 4))
        self.assertLess(np.abs((big[..., 3] > 127).mean() - (shape > 127).mean()), 0.01)
        self.assertEqual(origin.how(self.dir / 'head-big.png')[0], 'sharpen')

    def test_an_enlarged_picture_keeps_its_own_shade_and_skin(self):
        rng = np.random.default_rng(1)
        small = np.clip(np.full((200, 200, 3), 90.0) + rng.normal(0, 12, (200, 200))[..., None], 0, 255).astype(np.uint8)       # skin with grain
        big = np.full((800, 800, 3), 90, np.uint8)
        big[400:] = 60                                                                      # the program: smooth, and one tile darker than the other
        a = keep_real(small, big)
        self.assertLess(abs(float(a[300:390].mean()) - float(a[410:500].mean())), 9)          # 30 before
        self.assertGreater(a[:300].std(), 3)
        self.assertTrue(np.array_equal(keep_real(small, big, 0), big))

    def test_the_grown_shape_follows_the_edge_of_the_picture(self):
        small = np.full((60, 60, 3), 230, np.uint8)
        small[:, 30:] = 20
        big = cv2.resize(small, (240, 240), interpolation=cv2.INTER_NEAREST)
        shape = np.zeros((60, 60), np.uint8)
        shape[:, 30:] = 255
        a = grow_shape(cv2.GaussianBlur(shape, (0, 0), 1.2), small, big)
        plain = cv2.resize(cv2.GaussianBlur(shape, (0, 0), 1.2), (240, 240), interpolation=cv2.INTER_CUBIC)
        soft = lambda s: int(((s[120] > 25) & (s[120] < 230)).sum())
        self.assertLess(soft(a), soft(plain))
        self.assertLess(a[120, 100], 10)
        self.assertGreater(a[120, 140], 245)

    def test_the_closer_look_counts_from_the_chin_up(self):
        img, shape = photo()
        whole = bitten(shape).astype(np.float32) / 255

        def look(crop):                                                              # alone, the head is seen whole, and the body not at all
            self.assertLess(crop.shape[0], img.shape[0])
            near = np.zeros(crop.shape[:2], np.float32)
            near[:] = 0
            f = faces(crop)[0]['points']
            u = np.linalg.norm((f[0] + f[1] - f[3] - f[4]) / 2)
            c = (f[0] + f[1]) / 2
            cv2.ellipse(near, (int(c[0]), int(c[1])), (int(1.9 * u), int(2.6 * u)), 0, 0, 360, 1.0, -1)
            return near
        m = cutout.closer(img, whole, look)
        self.assertGreater(m[420, 760], 0.9)                                          # the hair is back
        self.assertGreater(m[1400, 600], 0.99)                                        # and the body is still the first look's
        self.assertEqual(cutout.closer(np.zeros((90, 90, 3), np.uint8), whole, look) is whole, True)

    def test_the_usual_way_looks_closer_only_when_the_head_looks_bitten_and_keeps_the_better_one(self):
        img, shape = photo()
        whole, looks = shape.astype(np.float32) / 255, []

        def matte(first, near):
            def look(crop, tool=''):
                looks.append(crop.shape)
                if crop.shape == img.shape:
                    return first
                f, g = faces(crop)[0]['points'][2], faces(img)[0]['points'][2]                 # where the crop lies, by the nose
                x, y = [max(0, int(round(v))) for v in g - f]
                return near[y:y + crop.shape[0], x:x + crop.shape[1]]
            return look
        bad = bitten(shape).astype(np.float32) / 255
        for first, near, way, n in ((whole, bad, '', 1), (bad, whole, 'closer', 2), (bad, bad, '', 2)):
            looks.clear()
            with mock.patch.object(cutout, 'matte', side_effect=matte(first, near)):
                _, said = self.quiet(cutout.cut, self.dir / 'ram.png', way='auto')
            self.assertEqual((len(looks), '(closer' in said), (n, way == 'closer'), said)

    def test_every_way_is_shown_side_by_side_and_the_second_weights_only_when_they_are_there(self):
        _, shape = photo()
        with mock.patch.object(cutout, 'matte', side_effect=lambda img, tool='': cv2.resize(shape, (img.shape[1], img.shape[0])).astype(np.float32) / 255):
            rows, _ = self.quiet(cutout.ways, self.dir / 'ram.png')
            self.assertEqual([r['way'] for r in rows], ['once', 'closer'])
            tools = dict(config.settings()['tools'], cutout_model_2='x.onnx')
            with mock.patch.object(config, 'settings', return_value=dict(config.settings(), tools=tools)):
                rows, _ = self.quiet(cutout.ways, self.dir / 'ram.png')
        self.assertEqual([r['way'] for r in rows], ['once', 'closer', 'second'])
        self.assertTrue((self.dir / 'ram-ways.jpg').exists())
        with self.assertRaises(SystemExit):
            cutout.cut(self.dir / 'ram.png', way='with an axe')


class OneAtATime(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        for m in (mock.patch.object(memory, 'LOCK', Path(self.tmp.name) / 'big.lock'), mock.patch.object(memory, '_held', {})):
            m.start()
            self.addCleanup(m.stop)
        self.addCleanup(lambda: [f.close() for f in memory._held.values()])

    def test_a_second_program_waits_until_the_first_is_done(self):
        first, said = memory._take(memory.LOCK), []
        self.assertIsNone(memory._take(memory.LOCK))
        with mock.patch.object(memory, 'free', return_value=(9.0, 20.0)):
            memory.alone(7, 'the cut-out', say=said.append, sleep=lambda s: first.close())
        self.assertEqual(len(said), 1)
        self.assertIn('another Gravity program', said[0])

    def test_no_memory_is_waited_for_and_then_said_plainly(self):
        said = []
        with mock.patch.object(memory, 'free', side_effect=[(1.2, 20.0), (9.0, 5.0), (9.0, 20.0)]):
            memory.alone(7, 'the cut-out', say=said.append, sleep=lambda s: None)
        self.assertIn('1.2 GB of memory are free', said[0])
        with mock.patch.object(memory, 'free', return_value=(1.0, 2.0)), self.assertRaises(SystemExit) as e:
            memory.alone(7, 'the cut-out', wait_s=-1, say=said.append, sleep=lambda s: None)
        self.assertIn('Close what you do not need', str(e.exception))

    def test_where_nobody_can_say_it_just_goes_on(self):
        with mock.patch.object(memory, 'free', return_value=(None, None)):
            memory.alone(7, 'the cut-out', say=self.fail, sleep=self.fail)


if __name__ == '__main__':
    unittest.main()
