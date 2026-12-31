"""Gravity's fast tests: made-up pictures, no big tools, no internet. Run: python run.py test"""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import cv2
import numpy as np

from gravity import check, cli, compose, config, trends, video, words
from gravity.pictures import read, sheet, write


def clouds(w=640, h=360, seed=1):
    """A made-up picture with soft light and dark shapes, like smoke."""
    rng = np.random.default_rng(seed)
    small = rng.random((9, 16, 3)).astype(np.float32)
    return (cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1) * 255).astype(np.uint8)


def recipe(**more):
    r = {'size': [640, 360], 'light': [77, 255, 107],
         'layers': [{'kind': 'backdrop', 'picture': 'smoke.jpg'},
                    {'kind': 'picture', 'picture': 'thing.jpg', 'width': 0.6, 'align': 'right', 'anchor': [0.5, 0.4],
                     'at': [0.7, 0.4], 'fade_left': 0.16, 'glow': [{'size': 0.1, 'strength': 0.3}]},
                    {'kind': 'light', 'mode': 'dodge', 'at': [0.3, 0.4], 'size': [0.1, 0.2], 'strength': 0.3}],
         'words': [{'text': 'BIG', 'style': 'yellow-bar', 'size': 0.165, 'at': [0.04, 0.60]}]}
    r.update(more)
    return r


class Folder(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        write(self.dir / 'smoke.jpg', clouds(seed=1))
        write(self.dir / 'thing.jpg', clouds(400, 500, seed=2))

    def tearDown(self):
        self.tmp.cleanup()


class Build(Folder):
    def test_a_recipe_becomes_a_picture_of_the_right_size(self):
        img, facts = compose.build(recipe(), self.dir)
        self.assertEqual(img.size, (640, 360))
        self.assertEqual(facts['words'][0]['text'], 'BIG')
        self.assertEqual(len(facts['anchors']), 1)

    def test_the_same_recipe_gives_the_same_picture(self):
        a, _ = compose.build(recipe(), self.dir)
        b, _ = compose.build(recipe(), self.dir)
        self.assertTrue((np.asarray(a) == np.asarray(b)).all())

    def test_words_are_on_the_picture_and_no_words_leaves_them_off(self):
        with_w, facts = compose.build(recipe(), self.dir)
        without, _ = compose.build(recipe(), self.dir, with_words=False)
        x, y, w, h = facts['words'][0]['box']
        a = np.asarray(with_w)[y:y + h, x:x + w].astype(int)
        b = np.asarray(without)[y:y + h, x:x + w].astype(int)
        yellow = ((a[..., 0] > 200) & (a[..., 1] > 170) & (a[..., 2] < 90)).mean()
        self.assertGreater(yellow, 0.2)
        self.assertLess(((b[..., 0] > 200) & (b[..., 1] > 170) & (b[..., 2] < 90)).mean(), 0.01)

    def test_a_picture_melts_into_the_background_on_its_faded_side(self):
        r = recipe(words=[], finish={'grain': 0, 'dark_corners': 0})
        with_thing, _ = compose.build(r, self.dir)
        r2 = recipe(words=[], finish={'grain': 0, 'dark_corners': 0})
        r2['layers'] = [r2['layers'][0]]
        alone, _ = compose.build(r2, self.dir)
        a, b = np.asarray(with_thing).astype(int), np.asarray(alone).astype(int)
        left = np.abs(a[:, :200] - b[:, :200]).mean()         # far left: only the background (and the light pool)
        right = np.abs(a[:, 500:] - b[:, 500:]).mean()        # far right: the picture
        self.assertLess(left, right)

    def test_a_missing_picture_is_said_in_plain_words(self):
        r = recipe()
        r['layers'][1]['picture'] = 'not-there.jpg'
        with self.assertRaises(SystemExit) as e:
            compose.build(r, self.dir)
        self.assertIn('not there', str(e.exception))

    def test_an_unknown_layer_and_an_unknown_word_style_are_named(self):
        r = recipe()
        r['layers'].append({'kind': 'sparkles'})
        with self.assertRaises(SystemExit) as e:
            compose.build(r, self.dir)
        self.assertIn('sparkles', str(e.exception))
        r = recipe(words=[{'text': 'X', 'style': 'rainbow', 'at': [0.1, 0.1]}])
        with self.assertRaises(SystemExit) as e:
            compose.build(r, self.dir)
        self.assertIn('rainbow', str(e.exception))

    def test_a_person_needs_a_real_cut_out(self):
        write(self.dir / 'me.png', clouds(seed=3))
        write(self.dir / 'me-cut.png', clouds(seed=3))          # no see-through part
        r = recipe()
        r['layers'].append({'kind': 'person', 'picture': 'me.png', 'cutout': 'me-cut.png', 'at': [0.3, 0.4]})
        with self.assertRaises(SystemExit) as e:
            compose.build(r, self.dir)
        self.assertIn('cut-out', str(e.exception))

    def test_a_picture_with_a_cut_out_lays_in_only_its_shape(self):
        cut = np.dstack([clouds(400, 500, seed=2), np.zeros((500, 400), np.uint8)])
        cut[:, :200, 3] = 255                                    # only the left half of the thing is the character
        write(self.dir / 'thing-cut.png', cut)
        r = recipe(words=[], finish={'grain': 0, 'dark_corners': 0})
        r['layers'] = [r['layers'][0], {'kind': 'picture', 'picture': 'thing.jpg', 'cutout': 'thing-cut.png',
                                        'width': 0.5, 'align': 'right', 'anchor': [0.5, 0.5], 'at': [0.7, 0.5]}]
        with_cut, _ = compose.build(r, self.dir)
        r2 = recipe(words=[], finish={'grain': 0, 'dark_corners': 0})
        r2['layers'] = [r2['layers'][0]]
        alone, _ = compose.build(r2, self.dir)
        a, b = np.asarray(with_cut).astype(int), np.asarray(alone).astype(int)
        self.assertLess(np.abs(a[:, 520:] - b[:, 520:]).mean(), 1)        # the see-through half: the background shows
        self.assertGreater(np.abs(a[:, 340:440] - b[:, 340:440]).mean(), 5)   # the character's half is laid in
        write(self.dir / 'thing-cut.png', clouds(400, 500, seed=2))        # no see-through part
        with self.assertRaises(SystemExit) as e:
            compose.build(r, self.dir)
        self.assertIn('cut-out', str(e.exception))

    def test_letters_are_printed_on_a_blank_board_and_only_make_it_darker(self):
        """The bill for the bridge to Lanka: the model draws the paper blank, code writes the number."""
        paper = np.full((360, 640, 3), 90, np.uint8)
        cv2.fillPoly(paper, [np.array([[200, 60], [430, 40], [450, 320], [210, 330]])], (235, 238, 240))
        write(self.dir / 'paper.png', paper)
        r = {'size': [640, 360], 'layers': [
            {'kind': 'backdrop', 'picture': 'paper.png', 'shapes': False, 'spot': None},
            {'kind': 'print', 'corners': [[200 / 640, 60 / 360], [430 / 640, 40 / 360], [450 / 640, 320 / 360], [210 / 640, 330 / 360]],
             'lines': [{'text': 'BILL', 'at': 0.2, 'size': 0.2}, {'rule': True, 'at': 0.4}, {'text': '10,000 PATTHAR', 'at': 0.65, 'size': 0.3, 'colour': [200, 20, 20]}]}],
             'finish': {'grain': 0, 'dark_corners': 0, 'clarity': 0, 'sharpness': 0, 'contrast': 1, 'shadow_colour': 0}}
        img, facts = compose.build(r, self.dir)
        r['layers'] = r['layers'][:1]
        blank, _ = compose.build(r, self.dir)
        a, b = np.asarray(img).astype(int), np.asarray(blank).astype(int)
        self.assertEqual(facts['printed'], [['BILL', '', '10,000 PATTHAR']])
        self.assertTrue((a <= b + 1).all())                                  # ink never makes anything brighter
        self.assertGreater((a.sum(-1) < b.sum(-1) - 150).sum(), 400)         # and it is there
        self.assertEqual(np.abs(a - b)[:, :190].max(), 0)                    # nothing beside the paper changes
        red = (a[..., 0] - a[..., 1] > 90)
        self.assertGreater(red.sum(), 100)
        ys, xs = np.nonzero(red)
        self.assertTrue(200 < xs.min() and xs.max() < 450)                   # a long line is made to fit
        r['layers'].append({'kind': 'print', 'lines': []})
        with self.assertRaises(SystemExit):
            compose.build(r, self.dir)

    def test_a_bent_paper_bends_the_lines_and_a_thumb_stays_in_front(self):
        paper = np.full((360, 640, 3), 90, np.uint8)
        paper[40:320, 200:440] = (225, 235, 240)
        cv2.ellipse(paper, (420, 180), (40, 18), 0, 0, 360, (90, 140, 210), -1)                       # a thumb on the paper's right edge
        write(self.dir / 'paper.png', paper)
        c = [[200 / 640, 40 / 360], [440 / 640, 40 / 360], [440 / 640, 320 / 360], [200 / 640, 320 / 360]]
        plain = {'grain': 0, 'dark_corners': 0, 'clarity': 0, 'sharpness': 0, 'contrast': 1, 'shadow_colour': 0}

        def ink(**more):
            layers = [{'kind': 'backdrop', 'picture': 'paper.png', 'shapes': False, 'spot': None},
                      {'kind': 'print', 'corners': c, 'lines': [{'rule': True, 'at': 0.5}], 'strength': 1, **more}]
            on, _ = compose.build({'size': [640, 360], 'layers': layers, 'finish': plain}, self.dir)
            off, _ = compose.build({'size': [640, 360], 'layers': layers[:1], 'finish': plain}, self.dir)
            return np.asarray(off).astype(int).sum(-1) - np.asarray(on).astype(int).sum(-1)
        row = lambda a, x: int(np.argmax(a[:, x]))
        straight, bent, thumb = ink(), ink(bend=0.1), ink(fingers=True)
        self.assertEqual(row(straight, 230), row(straight, 320))
        self.assertGreater(row(bent, 320) - row(bent, 230), 10)                                        # the middle hangs lower
        self.assertGreater(straight[176:184, 400:420].max(), 200)                                     # without it the line runs over the thumb
        self.assertLess(thumb[176:184, 390:425].max(), 30)
        self.assertGreater(thumb[176:184, 300:360].max(), 200)

    def test_every_word_style_draws(self):
        from PIL import Image
        for style in words.STYLES:
            img = Image.new('RGB', (640, 360), (20, 40, 20))
            placed = words.put_all(img, [{'text': 'HELLO', 'style': style, 'size': 0.15, 'at': [0.1, 0.3]}])
            self.assertGreater(np.asarray(img).max(), 200, style)
            self.assertEqual(placed[0]['letters'], 54)

    def test_nothing_looks_through_between_the_bars_of_big_letters(self):
        import cv2
        path = config.settings().get('font')
        try:
            words.ImageFont.truetype(path, 40)
        except OSError:
            self.skipTest('the font is not on this computer')
        box = words._box('EMI', 309, 'outline', path, 1440)
        a = np.asarray(box.split()[3]) > 128
        n, _ = cv2.connectedComponents((~a).astype(np.uint8))
        self.assertEqual(n, 2, 'letters, and one outside: no hole in between')


class Checks(Folder):
    def _facts(self, made=None, title=None):
        img = np.full((720, 1280, 3), 20, np.uint8)
        img[100:500, 100:500] = 220
        return {what: (ok, val) for ok, what, val in check.facts_of(img, made, title)}

    def test_words_in_the_bottom_right_corner_are_flagged(self):
        f = self._facts({'words': [{'text': 'OOPS', 'box': [1100, 640, 150, 60], 'letters': 60}]})
        corner = next(v for k, v in f.items() if 'corner' in k)
        self.assertFalse(corner[0])
        self.assertIn('OOPS', corner[1])
        f = self._facts({'words': [{'text': 'FINE', 'box': [40, 500, 300, 100], 'letters': 80}]})
        self.assertTrue(next(v for k, v in f.items() if 'corner' in k)[0])

    def test_too_many_words_too_small_and_the_title_repeated_are_flagged(self):
        made = {'words': [{'text': 'THE BIG FILM REVIEW TODAY', 'box': [40, 500, 600, 40], 'letters': 30}]}
        f = self._facts(made, title='The big film review | today')
        self.assertFalse(next(v for k, v in f.items() if 'few words' in k)[0])
        self.assertFalse(next(v for k, v in f.items() if 'smallest letters' in k)[0])
        self.assertFalse(next(v for k, v in f.items() if 'title does not' in k)[0])
        f = self._facts({'words': [{'text': 'EK GALTI', 'box': [40, 500, 400, 120], 'letters': 100}]}, title='The big film review')
        self.assertTrue(all(v[0] for k, v in f.items() if 'words' in k or 'letters' in k or 'title' in k))

    def test_the_sheet_is_made_for_two_thumbnails(self):
        a, b = self.dir / 'a.jpg', self.dir / 'b.jpg'
        write(a, clouds(1280, 720, 4)); write(b, clouds(1280, 720, 5))
        report = check.check([a, b])
        self.assertEqual(len(report), 2)
        sh = read(self.dir / 'check.jpg')
        self.assertEqual(sh.shape[:2], (2 * (540 + 270), 960 + 960))
        self.assertTrue((self.dir / 'check.json').exists())


    def test_neighbours_can_be_of_one_kind(self):
        import json as _json
        ref = self.dir / 'refs'
        for kind in ('movies-1', 'gaming-1'):
            (ref / kind / 'thumbs').mkdir(parents=True)
            for i in range(3):
                write(ref / kind / 'thumbs' / f'{i}.jpg', clouds(320, 180, seed=i))
        old = config.settings
        config.settings = lambda: dict(old(), references=str(ref))
        try:
            ref_files = lambda like: [p for p in sorted(ref.rglob('*.jpg')) if like in p.parent.parent.name]
            self.assertEqual(len(ref_files('movies')), 3)
            tiles, real = check._neighbours(9, 1, like='movies')
            self.assertTrue(real)
            self.assertEqual(len(tiles), 9)
        finally:
            config.settings = old

    def test_the_picture_that_is_judged_never_stands_beside_itself(self):
        ref = self.dir / 'refs' / 'movies-1' / 'thumbs'
        ref.mkdir(parents=True)
        pics = [clouds(1280, 720, seed=i) for i in range(4)]
        for i, p in enumerate(pics):
            write(ref / f'{i}.jpg', cv2.resize(p, (480, 270), interpolation=cv2.INTER_AREA), 60)     # saved again, small and poor
        with mock.patch.object(config, 'settings', return_value=dict(config.settings(), references=str(self.dir / 'refs'))):
            all_four, _ = check._neighbours(4, 1)
            self.assertTrue(any(check._same(t, pics[2]) for t in all_four))
            for seed in range(5):
                rest, _ = check._neighbours(4, seed, never=[pics[2]])
                self.assertFalse(any(check._same(t, pics[2]) for t in rest))
                self.assertEqual([t.shape for t in rest], [(180, 320, 3)] * 4)
                self.assertEqual(sum(t.std() > 1 for t in rest), 3)                                 # the other three are all there
            self.assertFalse(check._same(pics[2], np.zeros((960, 540, 3), np.uint8)))               # a cover is never a thumbnail


class Video(Folder):
    def test_what_the_video_is_about_comes_from_the_edit_folder(self):
        p = self.dir / 'my-review'
        (p / 'read').mkdir(parents=True); (p / 'final').mkdir()
        (p / 'project.json').write_text(json.dumps({'video_name': 'A film review', 'genre': 'review', 'language': 'hinglish',
                                                    'duration': 600, 'film': {'title': 'The Film', 'year': 2026}}), encoding='utf-8')
        (p / 'read' / 'reader.json').write_text(json.dumps({
            'video': {'about': 'A review', 'main_point': 'Good but short', 'mood': 'informative'},
            'hooks': [{'why': 'the line about one mistake'}],
            'subjects': [{'name': 'The Hero', 'kind': 'character', 'actor': 'An Actor', 'moments': [1, 2]},
                         {'name': 'The Film', 'kind': 'film', 'moments': [1]}]}), encoding='utf-8')
        (p / 'final' / 'post-texts.json').write_text(json.dumps({'youtube': {'title': 'Ek galti | The Film Review'}}), encoding='utf-8')
        text = video.about(p)
        for part in ('Ek galti | The Film Review', 'Good but short', 'The Hero', 'An Actor', 'one mistake', 'The Film (2026)'):
            self.assertIn(part, text)
        self.assertLess(text.index('The Hero'), text.index('**The Film** (film)'))       # most moments first
        self.assertTrue((p / 'final' / 'thumbnail' / 'about-the-video.md').exists())

    def test_a_folder_that_is_not_an_edit_says_so(self):
        with self.assertRaises(SystemExit) as e:
            video.about(self.dir)
        self.assertIn('EditKaro', str(e.exception))


class Commands(Folder):
    def test_build_writes_the_picture_and_its_facts_and_other_words(self):
        rp = self.dir / 'with-face.json'
        rp.write_text(json.dumps(recipe()), encoding='utf-8')
        self.assertEqual(cli.main(['build', str(rp), '--words', 'NEW']), 0)
        out = self.dir / 'thumbnail-with-face.jpg'
        self.assertTrue(out.exists())
        self.assertEqual(json.loads(out.with_suffix('.facts.json').read_text(encoding='utf-8'))['words'][0]['text'], 'NEW')
        self.assertEqual(cli.main(['build', str(rp), '--no-words']), 0)
        self.assertTrue((self.dir / 'thumbnail-with-face-no-words.jpg').exists())

    def test_an_unknown_command_lists_the_commands(self):
        self.assertEqual(cli.main(['dance']), 1)

    def test_a_missing_tool_is_said_in_plain_words(self):
        with self.assertRaises(SystemExit) as e:
            config.tool('a_tool_nobody_has')
        self.assertIn('settings.local.json', str(e.exception))

    def test_a_key_comes_from_the_environment_and_none_is_empty(self):
        os.environ['GRAVITYTEST_API_KEY'] = 'abc123'
        try:
            self.assertEqual(config.key('gravitytest'), 'abc123')
        finally:
            del os.environ['GRAVITYTEST_API_KEY']
        self.assertEqual(config.key('gravitytest'), '')

    def test_a_sheet_fills_its_last_row(self):
        s = sheet([clouds(seed=i) for i in range(4)], 3, size=(64, 36), labels=[1, 2, 3, 4])
        self.assertEqual(s.shape[:2], (72, 192))


class Trends(Folder):
    FEED = ('<rss xmlns:ht="https://trends.google.com/trending/rss"><channel>'
            '<item><title>A film  meme everyone shares</title><pubDate>Tue, 22 Dec 2026 10:00:00 GMT</pubDate>'
            '<ht:approx_traffic>500+</ht:approx_traffic></item>'
            '<item><title></title></item><item><title>Second</title></item></channel></rss>')
    PAGE = ('{"title":{"runs":[{"text":"A long gaming video title"}],"accessibility":{}},'
            '"title":{"runs":[{"text":"A long gaming video title"}],"accessibility":{}},'
            '"title":{"runs":[{"text":"Cats \\u0026 dogs play a game"}],"accessibility":{}}}')

    def test_a_feed_gives_titles_days_and_searches(self):
        items = trends.feed_items(self.FEED)
        self.assertEqual([i['title'] for i in items], ['A film meme everyone shares', 'Second'])
        self.assertEqual(items[0]['day'], '22 Dec 2026')
        self.assertEqual(items[0]['searches'], '500+')
        self.assertIsNone(items[1]['searches'])

    def test_gaming_titles_come_once_each(self):
        self.assertEqual(trends.gaming_titles(self.PAGE), ['A long gaming video title', 'Cats & dogs play a game'])

    def test_a_page_that_is_down_never_loses_the_others(self):
        def get(url):
            if 'news.google' in url:
                raise OSError('down')
            return self.PAGE.encode() if 'youtube' in url else self.FEED.encode()
        old, trends._get = trends._get, get
        try:
            trends.find('A film', self.dir)
        finally:
            trends._get = old
        text = (self.dir / 'trends.md').read_text(encoding='utf-8')
        self.assertIn('Cats & dogs play a game', text)
        self.assertIn('Not read today', text)
        self.assertIn('no meme this week', text)


if __name__ == '__main__':
    unittest.main()
