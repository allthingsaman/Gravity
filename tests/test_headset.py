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

from gravity import cli, config, feeling, headset, origin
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

    def test_the_clean_join_is_the_normal_way_and_every_part_can_be_switched_off(self):
        import json
        s = json.loads((config.ROOT / 'settings.json').read_text(encoding='utf-8'))['headset']
        self.assertEqual(s, {'shirt': True, 'soft': True, 'fingers': True, 'light': True, 'colour': 0.75})
        off = {'headset': {'shirt': False, 'soft': False, 'fingers': False, 'light': False, 'colour': 0.75}}
        args = ['headset', str(self.scene), str(self.photo), str(self.cut), str(self.dir / 'cli.png')]
        with contextlib.redirect_stdout(io.StringIO()):
            headset_0_3_0.set_head(self.scene, self.photo, self.cut, self.dir / 'old.png', 1.05)
            real = config.settings()
            with mock.patch.object(config, 'settings', return_value={**real, **off}):
                cli.main(args)                                              # the way back in the settings ...
            self.assertTrue(np.array_equal(read(self.dir / 'cli.png'), read(self.dir / 'old.png')))
            cli.main(args + ['--no-shirt', '--no-soft', '--no-fingers', '--no-light', '--colour', '0.75'])       # ... and in the command
            self.assertTrue(np.array_equal(read(self.dir / 'cli.png'), read(self.dir / 'old.png')))

    def test_a_films_actor_is_never_set_on_a_drawn_body(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.set()
        self.assertEqual(origin.of(self.dir / 'out.png').get('face'), str(self.photo))         # so a later soft pass can be warned about
        origin.mark(self.photo, **{'from': 'film'})
        with self.assertRaises(SystemExit) as e:
            self.set()
        self.assertIn('real actor', str(e.exception))

    def test_the_command_passes_the_switches_and_the_settings_on(self):
        with mock.patch.object(config, 'settings', return_value={'headset': {'soft': True, 'colour': 0.5}}), \
                mock.patch.object(headset, 'set_head') as f:
            cli.main(['headset', 's', 'p', 'c', 'o', '--shirt'])
            self.assertEqual(f.call_args.kwargs, {'shirt': True, 'soft': True, 'fingers': False, 'light': False, 'colour': 0.5})
            cli.main(['headset', 's', 'p', 'c', 'o', '--no-soft', '--colour', '0.4', '--fingers', '--light'])
            self.assertEqual(f.call_args.kwargs, {'shirt': False, 'soft': False, 'fingers': True, 'light': True, 'colour': 0.4})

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
        scene = np.where(self.scene_img == (60, 120, 200), (200, 170, 120), self.scene_img).astype(np.uint8)          # a blue sky
        face = face_points(self.scene_img)
        skin = np.median(self.scene_img[int(face[2][1]) - 6:int(face[2][1]) + 6, int(face[2][0]) - 40:int(face[2][0]) - 25].reshape(-1, 3), 0)
        plain = scene.copy()
        cv2.rectangle(scene, (590, 60), (650, 215), [int(v) for v in skin], -1)                   # a hand from above, down into the hair
        cv2.rectangle(scene, (676, 214), (686, 224), [int(v) for v in skin], -1)                  # a loose spot in the hair is no hand
        p, q = write(self.dir / 'hand.png', scene), write(self.dir / 'plain.png', plain)
        hand, spot = (slice(180, 208), slice(600, 640)), (slice(216, 222), slice(678, 684))
        off, on = self.set(scene=p), self.set(scene=p, fingers=True)
        far = lambda i, where: np.abs(i[where] - skin).mean()
        self.assertGreater(far(off, hand), 30)
        self.assertLess(far(on, hand), 8)
        self.assertGreater(far(on, spot), 30)
        self.assertTrue(np.array_equal(self.set(scene=q), self.set(scene=q, fingers=True)))          # no hand: nothing changes

    def test_a_sky_in_the_colour_of_skin_is_no_hand(self):
        self.assertTrue(np.array_equal(self.set(), self.set(fingers=True)))

    def test_a_cheek_in_coloured_shadow_is_no_shirt(self):
        him = read(self.photo)
        pts = face_points(him)
        him[250:330, 230:270] = (him[250:330, 230:270] * np.array([1.6, 0.8, 0.5])).clip(0, 255).astype(np.uint8)        # blue light on the jaw
        self.assertEqual(headset.shirt_of(him, pts)[250:300, 232:262].sum(), 0)

    def test_a_head_that_is_turned_another_way_is_named(self):
        points = np.array([[100, 100], [200, 100], [150, 150], [115, 200], [185, 200]], np.float32)
        turned = points + np.array([[0, 0], [0, 0], [20, 0], [0, 0], [0, 0]], np.float32)
        self.assertAlmostEqual(feeling.turned(points), 0, delta=0.1)
        self.assertGreater(feeling.turned(turned), 10)

    def test_a_smaller_colour_number_keeps_more_of_the_photos_colour(self):
        blue_light = self.scene_img.copy()
        blue_light[150:630, 440:840] = (blue_light[150:630, 440:840] * np.array([1.6, 0.8, 0.5])).clip(0, 255).astype(np.uint8)
        p = write(self.dir / 'blue.png', blue_light)
        cheek = (slice(400, 440), slice(620, 660))
        warm = lambda i: (i[cheek][..., 2] - i[cheek][..., 0]).mean()        # red over blue, as skin is
        self.assertGreater(warm(self.set(scene=p, colour=0.4)), warm(self.set(scene=p)) + 10)

    def sides(self, img):
        """How bright the left and the right cheek are."""
        points = face_points(self.scene_img)
        y = int((points[2][1] + points[3][1]) / 2)
        x, d = int(points[2][0]), int(np.linalg.norm(points[1] - points[0]) * 0.6)
        return img[y - 12:y + 12, x - d - 12:x - d + 12].mean(), img[y - 12:y + 12, x + d - 12:x + d + 12].mean()

    def test_light_puts_the_scenes_side_light_on_the_head(self):
        got = {}
        for name, ramp in (('left', np.linspace(1.5, 0.35, 1280)), ('right', np.linspace(0.35, 1.5, 1280))):
            x = np.linspace(0, 1, 1280)
            ramp = np.interp(x, [0, 0.34, 0.66, 1], [ramp[0], ramp[0], ramp[-1], ramp[-1]])
            p = write(self.dir / f'{name}.png', np.clip(self.scene_img * ramp[None, :, None], 0, 255).astype(np.uint8))
            got[name] = self.sides(self.set(scene=p, soft=True, light=True))
        self.assertGreater(got['left'][0], got['left'][1] * 1.25)
        self.assertGreater(got['right'][1], got['right'][0] * 1.25)

    def test_light_gives_the_head_the_bodys_sharpness_and_grain(self):
        texture = cv2.GaussianBlur(np.random.default_rng(5).normal(0, 40, (720, 1280, 1)).astype(np.float32), (0, 0), 0.8)[..., None]
        sharp = np.clip(self.scene_img + texture, 0, 255).astype(np.float32)
        core = np.zeros((720, 1280), bool)
        core[330:450, 580:700] = True
        head, said = headset.same_lens(sharp, self.scene_img, core)
        self.assertIn('softened', said)
        before, after = [cv2.Laplacian(i.astype(np.uint8), cv2.CV_64F)[core].std() for i in (sharp, head)]
        self.assertLess(after, before)
        noisy = np.clip(self.scene_img + np.random.default_rng(3).normal(0, 5, (720, 1280, 1)), 0, 255).astype(np.uint8)
        grainy, _ = headset.same_lens(self.scene_img.astype(np.float32), noisy, core)
        far = np.abs(grainy - self.scene_img)[core].mean()
        self.assertGreater(far, 1)
        self.assertLess(far, 8)

    # --- twin: the real figure was laid into the scene before the model drew it ---
    def twin(self, patch=False, **more):
        """The model's version of the very same Ram: lit from the right, softer, and (patch) with a pink cheek he doesn't have."""
        ram, shape = read(self.photo).astype(np.float32), read(self.cut, cv2.IMREAD_UNCHANGED)[..., 3:].astype(np.float32) / 255
        h, w = ram.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        his = ram * (0.45 + 0.75 * np.clip((xx - 80) / 240, 0, 1))[..., None]
        if patch:
            p = np.exp(-((xx - 260) ** 2 + (yy - 250) ** 2) / (2 * 22 ** 2))[..., None]
            his = his * (1 + p * np.array([0.5, -0.4, 0.4]))
        scene = np.full((720, 1280, 3), (60, 120, 200), np.float32)
        scene[150:150 + h, 440:440 + w] = np.clip(his, 0, 255) * shape + scene[150:150 + h, 440:440 + w] * (1 - shape)
        path = write(self.dir / 'twin.png', cv2.GaussianBlur(scene, (0, 0), 1.2).astype(np.uint8))
        said = []
        off = headset.set_twin(path, self.photo, self.cut, self.dir / 'out.png', say=said.append, **more)
        return read(path).astype(np.float32), read(self.dir / 'out.png').astype(np.float32), off, said

    def test_twin_gives_the_drawings_light_and_keeps_his_own_detail(self):
        drawn, out, off, said = self.twin()
        self.assertLess(off, 0.03)
        self.assertEqual(len(said), 1)
        face = lambda i, x: i[150 + 200:150 + 240, 440 + x:440 + x + 30].mean()
        ram = read(self.photo).astype(np.float32)
        self.assertGreater(face(out, 270) / face(out, 105), 1.35)                            # lit from the right, as drawn
        self.assertLess(ram[200:240, 270:300].mean() / ram[200:240, 105:135].mean(), 1.1)    # which his photo was not
        fine = lambda i: np.abs(i - cv2.GaussianBlur(i, (0, 0), 1.5))[150 + 170:150 + 330, 440 + 110:440 + 290].mean()
        self.assertGreater(fine(out), fine(drawn) * 1.2)                                     # his own sharp lines, not the soft drawing's
        self.assertLess(np.abs(out - drawn)[:, :400].max(), 2)                               # the scene beside him stays
        self.assertLess(np.abs(out - drawn)[600:, :].mean(), 3)                              # and so does the drawn body

    def test_a_quite_black_dot_in_the_drawing_does_not_spoil_the_light(self):
        real = np.full((200, 200, 3), 120, np.uint8)
        drawn = np.full((200, 200, 3), 150, np.uint8)
        drawn[90:110, 90:110] = 0          # a pupil without any light
        al, core = np.ones((200, 200), np.float32), np.zeros((200, 200), np.float32)
        core[60:140, 60:140] = 1
        out = headset.twin_light(real, drawn, al, core, 60)
        self.assertTrue(np.isfinite(out).all())
        self.assertGreater(out[30, 30].mean(), 125)          # and the light of the drawing went over

    def test_twin_leaves_a_pink_patch_of_the_drawing_behind(self):
        drawn, out, _, _ = self.twin(patch=True)
        pink = lambda i, x, y: float(np.median(i[150 + y - 8:150 + y + 8, 440 + x - 8:440 + x + 8, 2] / i[150 + y - 8:150 + y + 8, 440 + x - 8:440 + x + 8, 1]))
        self.assertGreater(pink(drawn, 260, 250) / pink(drawn, 140, 250), 1.6)
        self.assertLess(pink(out, 260, 250) / pink(out, 140, 250), 1.15)                     # one colour of skin

    def test_twin_says_when_the_drawing_is_another_head_and_never_takes_an_actor(self):
        said, bent = [], read(self.scene).astype(np.uint8)
        bent[150:630, 440:840] = cv2.resize(drawn_face(**RAM)[:, 60:340], (400, 480))                       # a much wider head than his
        off = headset.set_twin(write(self.dir / 'bent.png', bent), self.photo, self.cut, self.dir / 'out.png', say=said.append)
        self.assertGreater(off, 0.05)
        self.assertTrue(said[-1].startswith('LOOK'))
        origin.mark(self.photo, **{'from': 'film'})
        with self.assertRaises(SystemExit):
            headset.set_twin(self.scene, self.photo, self.cut, self.dir / 'out.png')

    def test_twin_keeps_the_drawn_hand_on_the_hair(self):
        scene = np.where(self.scene_img == (60, 120, 200), (200, 170, 120), self.scene_img).astype(np.uint8)          # a blue sky
        nose = face_points(self.scene_img)[2].astype(int)
        skin = np.median(self.scene_img[nose[1] - 6:nose[1] + 6, nose[0] - 40:nose[0] - 25].reshape(-1, 3), 0)
        cv2.rectangle(scene, (590, 60), (650, 215), [int(v) for v in skin], -1)                   # a hand from above, down into the hair
        path, hand = write(self.dir / 'hand.png', scene), (slice(180, 208), slice(600, 640))
        far = []
        for fingers in (False, True):
            headset.set_twin(path, self.photo, self.cut, self.dir / 'out.png', fingers=fingers, say=lambda s: None)
            out = read(self.dir / 'out.png').astype(int)
            far.append(np.abs(out[hand] - skin).mean())
            self.assertGreater(np.abs(out - scene)[nose[1] - 30:nose[1] + 30, nose[0] - 30:nose[0] + 30].mean(), 0.3)       # the real face is in
        self.assertGreater(far[0], 30)
        self.assertLess(far[1], 8)

    def test_a_thin_cold_line_on_the_skin_goes_and_a_wide_blue_mark_stays(self):
        ram = read(self.photo)
        q = headset.face_points(ram)
        nose = q[2].astype(int) + (34, 14)
        cold = ram.copy()
        cv2.ellipse(cold, tuple(int(v) for v in nose), (7, 9), 0, -70, 70, (235, 190, 170), 2)              # like a ring in the nose
        whole = np.ones(ram.shape[:2], bool)
        out = headset.no_cold_edge(cold, q, whole)
        at = np.abs(cold.astype(int) - ram).max(2) > 40
        self.assertGreater(at.sum(), 10)
        far = lambda i: np.abs(i.astype(int) - ram)[at].mean()
        self.assertLess(far(out), far(cold) * 0.45)
        np.testing.assert_array_equal(headset.no_cold_edge(cold, q, whole & False), cold)                   # not on him: not touched
        wide = ram.copy()
        cv2.circle(wide, tuple(int(v) for v in nose + (22, 20)), 24, (200, 120, 60), -1)                    # a painted mark
        kept = headset.no_cold_edge(wide, q, whole)
        self.assertLess(np.abs(kept.astype(int) - wide)[nose[1] + 14:nose[1] + 26, nose[0] + 16:nose[0] + 28].max(), 3)

    def test_in_a_scene_with_two_the_place_says_who(self):
        two = np.full((720, 1500, 3), (60, 120, 200), np.uint8)
        two[150:630, 100:500], two[150:630, 950:1350] = drawn_face(**RAAVAN), drawn_face(**RAM)
        self.assertGreater(headset._face_at(two, (0.8, 0.5))[:, 0].min(), 900)
        self.assertLess(headset._face_at(two, (0.2, 0.5))[:, 0].max(), 600)

    def test_light_keeps_who_it_is(self):
        from gravity import alike
        with contextlib.redirect_stdout(io.StringIO()):
            r = alike.alike([self.photo], [self.write_png('lit.png', self.set(shirt=True, soft=True, light=True))])
        self.assertGreater(r['pictures'][0]['best'], 0.85)

    def write_png(self, name, img):
        return write(self.dir / name, img.astype(np.uint8))


if __name__ == '__main__':
    unittest.main()
