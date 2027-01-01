"""Vertical covers (GR-002, phase 4), on made-up pictures (Ram of a made-up Ramayan film, drawn by code) and a made-up clip folder: the shape, what the
cuts take away, words that would run out, the check's sheet, the critic's job, a clip's best frames. No real pictures, no internet, no big models."""
import contextlib
import io
import json
import re
import unittest
from pathlib import Path
from unittest import mock

import cv2
import numpy as np
from PIL import Image

from gravity import channel, check, cli, compose, config, cover, feeling, shape, verdict, words
from gravity.pictures import read, write
from tests.test_guards import Guarded, photo

TALL = (540, 960)                    # a small cover: the same rules, less work


class Command(Guarded):
    def run_(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as s:
            r = cli.main([str(a) for a in args])
        return r, s.getvalue()


def tall_recipe(**person):
    return {'size': list(TALL), 'light': [255, 200, 150], 'finish': {'grain': 0, 'dark_corners': 0},
            'layers': [{'kind': 'backdrop', 'picture': 'sky.png', 'shapes': False, 'spot': None},
                       {'kind': 'person', 'who': 'Ram', 'picture': 'ram.png', 'cutout': 'ram-cut.png', 'eye_distance': 0.18, 'at': [0.5, 0.64], 'shadow': 0.1, **person}]}


class Shape(unittest.TestCase):
    def test_a_thumbnail_keeps_every_number_it_had(self):
        self.assertEqual(shape.size({}, [2560, 1440]), (2560, 1440))
        self.assertEqual(shape.size({'size': [1280, 720], 'shape': 'thumbnail'}, [2560, 1440]), (1280, 720))
        self.assertEqual((shape.unit(2560, 1440), shape.dots(2560, 1440), shape.dots(1280, 720), shape.look(2560, 1440)), (2560, 1.0, 1.0, (1280, 720)))

    def test_a_cover_is_9_by_16_and_measured_by_its_shorter_side(self):
        self.assertEqual(shape.size({'shape': 'vertical'}, [2560, 1440]), (2160, 3840))
        self.assertEqual((shape.unit(2160, 3840), shape.dots(2160, 3840), shape.look(2160, 3840)), (3840, 1.5, (720, 1280)))

    def test_a_shape_and_a_size_that_do_not_fit_together_are_told(self):
        for wrong in ({'shape': 'vertical', 'size': [2560, 1440]}, {'shape': 'thumbnail', 'size': [1080, 1920]}, {'shape': 'round'}):
            with self.assertRaises(SystemExit):
                shape.size(wrong, [2560, 1440])

    def test_what_every_cut_keeps(self):
        self.assertEqual([tuple(round(v) for v in shape.kept(1080, 1920, c)) for c in ('3:4', '4:5', '1:1')], [(240, 1680), (285, 1635), (420, 1500)])
        self.assertEqual(shape.cut_by([100, 450, 800, 900], 1080, 1920), [])
        self.assertEqual(shape.cut_by([100, 300, 800, 200], 1080, 1920), ['1:1'])
        self.assertEqual(shape.cut_by([100, 260, 800, 200], 1080, 1920), ['4:5', '1:1'])
        self.assertEqual(shape.cut_by([100, 1500, 800, 300], 1080, 1920), ['3:4', '4:5', '1:1'])
        self.assertEqual(shape.cut_by([200, 900, 1600, 1800], 2160, 3840), [])                    # the same rule at the size it is saved in


class Words(unittest.TestCase):
    def put(self, size, **w):
        img = Image.new('RGB', size, (90, 90, 90))
        return words.put_all(img, [{'text': 'LANKA MEIN AAG', 'style': 'outline', 'size': 0.2, 'at': [0.5, 0.3], **w}], 0)[0]

    def test_a_line_that_would_run_out_of_a_cover_gets_smaller_and_says_so(self):
        p = self.put(TALL, align='middle')
        self.assertLess(p['letters'], p['wanted'])
        self.assertGreaterEqual(p['box'][0], 0)
        self.assertLessEqual(p['box'][0] + p['box'][2], TALL[0])
        self.assertAlmostEqual(p['box'][0] + p['box'][2] / 2, TALL[0] / 2, delta=2)               # in the middle

    def test_a_line_that_starts_at_the_left_ends_before_the_right_edge(self):
        p = self.put(TALL, at=[0.08, 0.3])
        self.assertEqual(p['box'][0], int(TALL[0] * 0.08))
        self.assertLessEqual(p['box'][0] + p['box'][2], TALL[0])

    def test_a_short_line_keeps_its_size(self):
        self.assertNotIn('wanted', self.put(TALL, text='AAG', align='middle'))

    def test_a_thumbnail_and_a_switched_off_fit_stay_as_asked(self):
        self.assertNotIn('wanted', self.put((960, 540), at=[0.6, 0.3]))
        self.assertGreater(self.put(TALL, align='middle', fit=False)['box'][2], TALL[0] * 0.9)


class Building(Guarded):
    def sky(self):
        img = np.zeros((300, 800, 3), np.uint8)                                                   # a lying picture: left red, middle green, right blue
        img[:, :300], img[:, 300:500], img[:, 500:] = (40, 40, 200), (40, 180, 40), (200, 60, 40)
        cv2.circle(img, (400, 150), 60, (250, 250, 250), -1)
        write(self.dir / 'sky.png', img)

    def test_the_picture_behind_fills_a_cover_and_is_never_squeezed(self):
        self.sky()
        r = tall_recipe()
        r['layers'] = r['layers'][:1]
        img = np.asarray(compose.build(r, self.dir)[0])[..., ::-1].astype(int)
        self.assertEqual(img.shape, (960, 540, 3))
        ball = img.min(-1) > 190
        ys, xs = np.nonzero(ball)
        self.assertAlmostEqual((np.ptp(xs) + 1) / (np.ptp(ys) + 1), 1, delta=0.03)                # the ball is still round
        r['layers'][0]['anchor'] = [0.0, 0.5]
        left = np.asarray(compose.build(r, self.dir)[0])[480, 270]
        self.assertGreater(int(left[0]), int(left[2]) + 80)                                       # the part that was asked for: the red one

    def test_he_stands_whole_in_a_cover_and_a_photo_that_ends_early_stops(self):
        self.sky()
        self.assertFalse(self.found(tall_recipe(), ('stop',)))
        self.set(shirt='stripes')
        img, cut = read(self.dir / 'ram.png'), read(self.dir / 'ram-cut.png', cv2.IMREAD_UNCHANGED)
        write(self.dir / 'ram.png', img[:1150])
        write(self.dir / 'ram-cut.png', cut[:1150])
        self.assertIn(('end', 'stop'), self.found(tall_recipe(eye_distance=0.12, at=[0.5, 0.45])))

    def test_soft_edges_are_as_wide_on_a_cover_as_on_a_thumbnail(self):
        F = compose.Frame({'shape': 'vertical'}, self.dir)
        self.assertEqual((compose._k(F, 5).shape, compose._k(F, 1).shape), ((7, 7), (1, 1)))
        F = compose.Frame({'size': [1280, 720]}, self.dir)
        self.assertEqual(compose._k(F, 5).shape, (5, 5))


class Facts(unittest.TestCase):
    """What code measures on a cover: the face finder is a stand-in, so every number is known."""
    def facts(self, face=(300, 900, 480, 560), text=(100, 470, 880, 180), size=(1080, 1920), letters=150):
        img = np.random.default_rng(1).integers(0, 255, (size[1], size[0], 3), np.uint8)
        made = {'words': [{'text': 'LANKA!', 'box': list(text), 'letters': letters}]}
        with mock.patch.object(check, 'faces', return_value=[{'box': np.array(face, float)}]):
            return {what: (ok, val) for ok, what, val in check.facts_of(img, made, 'Ram')}

    def one(self, facts, part):
        return next(v for k, v in facts.items() if part in k)

    def test_words_and_face_inside_the_part_that_is_always_seen(self):
        f = self.facts()
        self.assertTrue(self.one(f, 'no app cuts')[0])
        self.assertTrue(self.one(f, '30 % of the width')[0])
        self.assertFalse(any('bottom right' in k for k in f))                                     # no length sits on a cover

    def test_every_cut_is_named(self):
        ok, said = self.one(self.facts(text=(100, 200, 880, 180)), 'no app cuts')
        self.assertFalse(ok)
        self.assertIn('"LANKA!" is cut at 3:4 and 4:5 and 1:1', said)
        ok, said = self.one(self.facts(face=(300, 1100, 480, 560)), 'no app cuts')
        self.assertEqual((ok, said), (False, 'the main face is cut at 4:5 and 1:1'))

    def test_words_out_of_the_frame_small_letters_and_a_wrong_shape(self):
        self.assertFalse(self.one(self.facts(text=(-20, 470, 1140, 180)), 'inside the frame')[0])
        self.assertFalse(self.one(self.facts(letters=60), 'smallest letters')[0])
        self.assertFalse(self.one(self.facts(size=(1080, 1500), face=(300, 500, 480, 560)), 'it is 9:16')[0])

    def test_a_thumbnail_still_has_its_corner_rule(self):
        f = self.facts(face=(300, 100, 300, 400), size=(1280, 720), text=(1000, 600, 250, 100), letters=80)
        self.assertFalse(self.one(f, 'bottom right')[0])
        self.assertFalse(any('no app cuts' in k for k in f))


class Checked(Command):
    def test_the_sheet_the_job_and_no_test_result_for_a_cover(self):
        paths = [write(self.dir / n, np.full(s, 120, np.uint8)) for n, s in (('cover-a.jpg', (960, 540, 3)), ('thumbnail-b.jpg', (540, 960, 3)))]
        s = dict(config.settings(), min_score=9.5, gate=False, references='')
        with mock.patch.object(config, 'settings', return_value=s), mock.patch('builtins.print') as said:
            check.check(paths[:1], title='Lanka', about='Ram builds a bridge.')
            self.assertEqual(read(self.dir / 'check.jpg').shape[0], 984)
            job = (self.dir / 'critic-job.txt').read_text(encoding='utf-8')
            self.assertIn('read "A cover" in your instructions', job)
            self.assertIn('9:16', job)
            row = {'score': 9.8, 'suits_video': {'yes': True}, 'keeps_promise': {'yes': True}, 'findings': []}
            (self.dir / 'critic.json').write_text(json.dumps({'thumbnails': [dict(row, file='cover-a.jpg')]}), encoding='utf-8')
            with mock.patch('gravity.results.remember') as asked:
                self.assertEqual(verdict.judge(self.dir, lambda *_: None)['cover-a.jpg']['do'], 'show')
                asked.assert_not_called()                                                         # no platform tests covers against each other
            check.check(paths[1:], title='Lanka', about='Ram builds a bridge.', out=self.dir / 'second.jpg')
            self.assertNotIn('A cover', (self.dir / 'critic-job.txt').read_text(encoding='utf-8'))
            self.assertEqual(len(check.check(paths, title='Lanka', out=self.dir / 'both.jpg')), 2)  # a cover and a thumbnail on one sheet
        self.assertIn('Is anything cut?', ' '.join(str(c.args[0]) for c in said.call_args_list if c.args))

    def test_the_critic_is_told_how_to_read_a_cover(self):
        text = (config.ROOT / '.claude' / 'agents' / 'gravity-critic.md').read_text(encoding='utf-8')
        self.assertIn('## A cover', text)
        self.assertIn('420 to 1500', text)

    def test_the_two_starting_points_are_covers_inside_their_safe_part(self):
        found = [p for p in sorted((config.ROOT / 'recipes').glob('cover-*.json')) if not p.name.startswith('cover-glow-')]       # those two: test_glow
        self.assertEqual(len(found), 2)
        for p in found:
            r = json.loads(p.read_text(encoding='utf-8'))
            self.assertEqual(shape.size(r, [2560, 1440]), (2160, 3840))
            who = next(L for L in r['layers'] if L['kind'] == 'person')
            self.assertGreaterEqual(who['eye_distance'], 0.15)
            self.assertTrue(420 <= who['at'][1] * 1920 <= 1500)
            for w in r.get('words') or []:
                self.assertGreaterEqual(w['at'][1] * 1920, 420)

    def test_a_cover_is_built_under_its_own_name_and_says_which_line_got_smaller(self):
        write(self.dir / 'sky.png', np.full((360, 640, 3), (200, 150, 90), np.uint8))
        r = {'shape': 'vertical', 'layers': [{'kind': 'backdrop', 'picture': 'sky.png', 'shapes': False, 'spot': None}],
             'words': [{'text': 'LANKA MEIN AAG LAGI', 'size': 0.2, 'align': 'middle', 'at': [0.5, 0.3]}]}
        with mock.patch.object(shape, 'COVER', TALL):
            (self.dir / 'aag.json').write_text(json.dumps(r), encoding='utf-8')
            code, said = self.run_('build', self.dir / 'aag.json')
        self.assertEqual(code, 0)
        self.assertEqual(read(self.dir / 'cover-aag.jpg').shape, (960, 540, 3))
        self.assertIn('got smaller to stay in the frame', said)


class Clips(Command):
    """A made-up folder of finished clips, as ClipKaro leaves it."""
    def setUp(self):
        super().setUp()
        self.clips = self.dir / 'clips-out' / 'lanka-story'
        for d in ('edited', 'clips'):
            (self.clips / d).mkdir(parents=True)
        img, _ = photo()
        calm = cv2.resize(img[150:1450, 230:961], TALL, interpolation=cv2.INTER_AREA)
        wide = np.full((960, 1700, 3), (225, 222, 215), np.uint8)
        wide[:, 580:1120] = calm
        self.film(self.clips / 'edited' / '01-bridge.mp4', [np.full((960, 540, 3), 90, np.uint8)] * 20)
        self.film(self.clips / 'clips' / '01-bridge.mp4', [cv2.GaussianBlur(calm, (0, 0), 9)] * 10 + [calm] * 10)
        self.film(self.dir / 'recording.mp4', [np.full_like(wide, 60)] * 20 + [wide] * 20)
        self.json(self.clips / 'clips.json', {'clips': [{'id': 1, 'title': 'The bridge', 'why': 'Ram builds it in a day', 'hook': 'Ek din mein', 'post': {'youtube': {'title': 'Lanka tak pul'}}}]})
        self.json(self.clips / 'project.json', {'video': str(self.dir / 'recording.mp4')})
        self.json(self.clips / 'clips' / '01-bridge.json', {'words': [{'w': 'Ek'}, {'w': 'din'}], 'parts': [[2.0, 4.0]]})
        for m in (mock.patch.object(feeling, 'guess', return_value={}), mock.patch.object(feeling, 'points', return_value=None)):
            m.start()
            self.addCleanup(m.stop)

    @staticmethod
    def json(p, d):
        p.write_text(json.dumps(d), encoding='utf-8')

    @staticmethod
    def film(p, frames, fps=10):
        out = cv2.VideoWriter(str(p), cv2.VideoWriter_fourcc(*'mp4v'), fps, frames[0].shape[1::-1])
        for f in frames:
            out.write(f)
        out.release()

    def before(self):
        return sorted((str(p), p.stat().st_size) for p in self.clips.rglob('*'))

    def test_what_a_finished_clip_says_and_where_its_clean_frames_are(self):
        c = cover.clip(self.clips / 'edited' / '01-bridge.mp4')
        self.assertEqual((c['title'], c['name'], Path(c['clean']).parent.name), ('Lanka tak pul', 'lanka-story-01', 'clips'))
        self.assertIn('Ram builds it in a day', c['about'])
        self.assertIn('Ek din', c['about'])
        self.assertEqual(cover.clip(self.clips)['name'], 'lanka-story-01')                        # one clip: no question
        self.assertEqual(cover.clip(self.clips, 1)['title'], 'Lanka tak pul')
        for wrong in (lambda: cover.clip(self.clips, 7), lambda: cover.clip(self.dir / 'nothing'), lambda: cover.clip(self.dir)):
            with self.assertRaises(SystemExit):
                wrong()
        self.assertEqual(cover.clip(self.dir / 'recording.mp4')['clean'], str(self.dir / 'recording.mp4'))      # any video

    def test_an_edit_gives_its_finished_video_and_a_folder_beside_it(self):
        edit = self.dir / 'edit'
        (edit / 'final').mkdir(parents=True)
        self.json(edit / 'project.json', {})
        with self.assertRaises(SystemExit):
            cover.clip(edit)
        (edit / 'final' / 'lanka.mp4').write_bytes(b'x')
        with mock.patch('gravity.video.text_of', return_value='# About'):
            c = cover.clip(edit)
        self.assertEqual((Path(c['video']).name, cover.where(c)), ('lanka.mp4', edit / 'final' / 'cover'))

    def test_from_the_clip_to_the_best_frame_as_a_cover(self):
        out, was = self.dir / 'mine', self.before()
        code, said = self.run_('cover', self.clips, out)
        self.assertEqual((code, self.before()), (0, was))                                         # nothing is written in his folder of clips
        rows = json.loads((out / 'frames.json').read_text(encoding='utf-8'))
        self.assertTrue(rows[0]['face'])
        self.assertGreaterEqual(rows[0]['time'], 0.9)                                             # the sharp half, not the blurred one
        self.assertTrue((out / 'frames.jpg').exists() and (out / 'about-the-clip.md').exists())
        self.assertIn('without its captions', said)
        with mock.patch.object(shape, 'COVER', TALL):
            code, said = self.run_('cover', out, '--take', 1)
        self.assertEqual(code, 0, said)
        self.assertEqual(read(out / 'cover-best-frame.jpg').shape, (960, 540, 3))
        with self.assertRaises(SystemExit):
            cover.recipe_of(out, 99)

    def test_the_uncut_moment_comes_from_the_recording(self):
        out = self.dir / 'mine'
        self.run_('cover', self.clips, out)
        with contextlib.redirect_stdout(io.StringIO()):
            p = cover.wide(out, 1)
        self.assertEqual(read(p).shape, (960, 1700, 3))
        self.assertGreater(read(p).mean(), 100)                                                   # the second part of the recording, not its dark start
        (self.dir / 'recording.mp4').unlink()
        with self.assertRaises(SystemExit):
            cover.wide(out, 1)

    def test_a_clip_made_of_several_pieces(self):
        parts = [[10, 12], [40, 45]]
        self.assertEqual([cover._at_source(parts, t) for t in (0, 1.5, 3, 7, 8)], [10, 11.5, 41, 45, None])

    def test_the_newest_finished_clips_are_listed(self):
        with mock.patch.object(config, 'settings', return_value=dict(config.settings(), clips=str(self.clips.parent))):
            self.assertEqual([r['title'] for r in cover.finished()], ['Lanka tak pul'])
            self.assertIn('Lanka tak pul', self.run_('cover')[1])
        with mock.patch.object(config, 'settings', return_value=dict(config.settings(), clips='')):
            self.assertIn('No finished clips found', self.run_('cover')[1])

    def test_a_blurred_frame_a_blink_and_a_calm_face_are_worth_less(self):
        good = {'face': True, 'sharp': 2.6, 'strong': 0.9, 'height': 0.25, 'awake': 1}
        m = cover.mark(good)
        self.assertGreater(m, 0.8)
        for worse in ({'sharp': 1.6}, {'strong': 0.1}, {'awake': 0.3}, {'height': 0.05}):
            self.assertLess(cover.mark({**good, **worse}), m * 0.95)
        self.assertEqual(cover.mark({**good, 'sharp': 1.2}), 0)


class Neighbours(Guarded):
    def test_a_shorts_page_gives_covers_and_the_check_takes_only_those(self):
        jpg = cv2.imencode('.jpg', np.full((960, 540, 3), 77, np.uint8))[1].tobytes()
        listed = mock.Mock(returncode=0, stdout=json.dumps({'entries': [{'id': 'aaa', 'view_count': 5}, {'id': 'bbb', 'view_count': 50}]}))
        asked = []
        with mock.patch.object(channel.subprocess, 'run', return_value=listed), contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.object(channel.urllib.request, 'urlopen', side_effect=lambda u, timeout: asked.append(u) or io.BytesIO(jpg)):
            rows = channel.fetch('https://example.org/@ram/shorts', self.dir / 'gaming-ram', 5)
            self.assertEqual([r['id'] for r in rows], ['bbb', 'aaa'])                            # the most watched first
            self.assertTrue(all('oardefault' in u for u in asked))
            channel.fetch('https://example.org/@ram/videos', self.dir / 'gaming-ram', 5)
            self.assertTrue((self.dir / 'gaming-ram' / 'thumbs' / 'aaa.jpg').exists())
        self.assertEqual(read(self.dir / 'gaming-ram' / 'sheet-1.jpg').shape[1], 1920)
        channel.mark(self.dir / 'gaming-ram', [1, 2], lambda *_: None)
        with mock.patch.object(config, 'settings', return_value=dict(config.settings(), references=str(self.dir))):
            tall, real = check._neighbours(3, 1, 'gaming', tall=True)
            self.assertEqual((real, tall[0].shape, int(tall[0].mean())), (True, (568, 320, 3), 77))
            self.assertEqual(check._neighbours(3, 1, 'gaming')[0][0].shape, (180, 320, 3))


class Designed(Command):
    """Only covers somebody made stand beside ours; a frame the platform took from a clip never does."""
    def setUp(self):
        super().setUp()
        for folder, names in (('gaming-ram', 'abcd'), ('movies-sita', 'ef')):
            for n, name in enumerate(names):
                write(self.dir / folder / 'covers' / f'{name}.jpg', np.full((96, 54, 3), 40 + 20 * n, np.uint8))
        write(self.dir / 'gaming-ram' / 'thumbs' / 't.jpg', np.full((90, 160, 3), 200, np.uint8))
        self.settings = mock.patch.object(config, 'settings', return_value=dict(config.settings(), references=str(self.dir), gate=False, designed_only=True))
        self.settings.start()
        self.addCleanup(mock.patch.stopall)

    def seen(self, n=4, **more):
        pics, real = check._neighbours(n, 1, tall=True, **more)
        return sorted(int(p.mean()) for p in pics), real

    def test_nobody_looked_yet_then_none_stands_there_and_it_is_said(self):
        self.assertEqual(self.seen(), ([40] * 4, False))                                          # empty places
        write(self.dir / 'mine' / 'cover-lanka.jpg', np.random.default_rng(3).integers(0, 255, (960, 540, 3), np.uint8))
        code, said = self.run_('check', self.dir / 'mine' / 'cover-lanka.jpg')
        self.assertIn('6 are collected, and nobody has said which ones somebody made', said)
        self.assertTrue(check._neighbours(1, 1)[1])                                               # thumbnails of long videos are made by somebody: as before

    def test_only_the_ones_that_were_named(self):
        code, said = self.run_('channel', self.dir / 'gaming-ram', '--designed', 2, 'd.jpg')      # without a sheet: in the order of their names
        self.assertIn('2 of 4 covers are designed', said)
        self.assertEqual(self.seen(), ([40, 40, 60, 100], True))
        self.assertEqual(self.seen(2, like='gaming'), ([60, 100], True))
        self.assertEqual(self.seen(2, like='movies'), ([60, 100], True))                          # none of a film is designed: rather another kind than a snapshot
        self.run_('channel', self.dir / 'gaming-ram', '--designed')
        self.assertFalse(self.seen()[1])
        self.assertEqual(channel.marks(self.dir / 'gaming-ram' / 'covers'), {'designed': [], 'looked_at': ['a.jpg', 'b.jpg', 'c.jpg', 'd.jpg']})

    def test_the_numbers_are_those_of_the_sheet(self):
        rows = [{'n': n, 'id': i} for n, i in enumerate('dacb', 1)]                                # the most watched first
        (self.dir / 'gaming-ram' / 'videos.json').write_text(json.dumps(rows), encoding='utf-8')
        channel.mark(self.dir / 'gaming-ram', [1, 3], lambda *_: None)
        self.assertEqual(channel.marks(self.dir / 'gaming-ram' / 'covers')['designed'], ['c.jpg', 'd.jpg'])
        for wrong in (lambda: channel.mark(self.dir / 'gaming-ram', [9]), lambda: channel.mark(self.dir / 'mine', [1]), lambda: self.run_('channel', self.dir)):
            with self.assertRaises(SystemExit):
                wrong()

    def test_the_way_back_shows_every_collected_one(self):
        config.settings()['designed_only'] = False
        pics, real = check._neighbours(6, 1, tall=True)
        self.assertEqual((sorted(int(p.mean()) for p in pics), real), ([40, 40, 60, 60, 80, 100], True))


class Told(unittest.TestCase):
    def test_the_page_about_covers_promises_no_views(self):
        text = (config.ROOT / 'knowledge' / 'vertical.md').read_text(encoding='utf-8').lower()
        self.assertIn('no measured proof', text)
        self.assertFalse(re.findall(r'\bguarantee|more views for sure', text))

