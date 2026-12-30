"""The titles and the description: made-up videos about the Ramayan, no internet. Run: python run.py test"""
import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gravity import cli, config, edit, texts, texts_page, video

SETTINGS = {'versions': ['without-face', 'with-face', 'trend'], 'texts': {'titles': 3, 'letters': 'roman', 'description_language': ''}}
SAID = [(1, 0.0, 'Namaste dosto aaj Lanka chalte hain'), (2, 5.0, 'yeh line kat gayi thi'), (3, 10.0, 'Nal ne matlab pul paanch din mein banaya'),
        (4, 30.0, 'Hanuman ne poori Lanka jala di'), (5, 45.0, 'Kumbhakarna ko kaun jagayega')]
GOOD = {'subject': ['Lanka Ka Pul', 'Ramayan'], 'kind': 'review',
        'youtube': {'titles': [{'text': 'Paanch Din Mein Samundar Paar | Ramayan', 'angle': 'moment', 'thumbnail': 'without-face', 'from': 'L3'},
                               {'text': 'Lanka Ka Pul Kaise Bana?', 'angle': 'search', 'thumbnail': 'with-face', 'from': ['L3', 'L4']},
                               {'text': 'Kumbhakarna Ko Kaun Jagayega 😴 | Ramayan', 'angle': 'question', 'thumbnail': 'trend', 'from': 5}],
                    'description': 'How was the bridge of the Ramayan built in five days?\n\nNal had a plan, the stones had other ideas, and somebody has to wake the giant.',
                    'hashtags': ['#Ramayan', '#LankaKaPul'], 'tags': ['ramayan', 'lanka ka pul']},
        'facebook': {'text': 'Five days, one bridge.'},
        'chapters': [{'at': 'L1', 'title': 'Coming up'}, {'at': 'L4', 'title': 'Lanka burns'}, {'at': 'L5', 'title': 'Wake him up'}]}


def said_words():
    """Every word half a second long, one after another."""
    words, sents = [], []
    for n, at, text in SAID:
        i0 = len(words)
        words += [{'w': w, 's': round(at + k * 0.5, 3), 'e': round(at + k * 0.5 + 0.5, 3)} for k, w in enumerate(text.split())]
        sents.append({'n': n, 's': at, 'e': words[-1]['e'], 'i0': i0, 'i1': len(words) - 1, 'text': text})
    return words, sents


def piece(rec_in, a, b):
    return {'rec_in': rec_in, 'rec_range': [a, b], 'rec_f': round(rec_in * 25), 'len_f': round((b - a) * 25)}


# Kept: 0-4 s, 10-11 s ("matlab" is cut out), 11.5-60 s. Before it a cold open of 2 s with 1 s heard only there, and 1 s of TV break; one stop of 3 s at 10 s.
TIMELINE = {'fps': '25/1', 'tracks': {'V1': [piece(0, 0, 4), piece(4, 10, 11), piece(5, 11.5, 60)]},
            'cold_open': {'len_f': 50, 'tail': [{'len_f': 25}], 'break': {'len_f': 25}}, 'stops': [{'f': 250, 'len_f': 75, 'path': 'gone.mp4'}]}


class Texts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'videos'
        self.dir = self.project('lanka')
        self.folder = self.dir / 'final' / 'thumbnail'
        self.set(SETTINGS)

    def set(self, s):
        p = mock.patch.object(config, 'settings', lambda: json.loads(json.dumps(s)))
        p.start()
        self.addCleanup(p.stop)

    def save(self, path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')

    def project(self, name):
        d = self.root / name
        words, sents = said_words()
        self.save(d / 'project.json', {'title': 'Lanka Ka Pul', 'genre': 'review', 'language': 'hinglish', 'duration': 60})
        self.save(d / 'timeline.json', TIMELINE)
        self.save(d / 'transcript' / 'words.json', words)
        self.save(d / 'transcript' / 'sentences.json', sents)
        return d

    def quiet(self, fn, *a):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            got = fn(*a)
        return got, out.getvalue()

    def run_check(self, change=None, target=None):
        """The check on GOOD after change(texts). -> (exit code, the facts that are not ok)."""
        t = json.loads(json.dumps(GOOD))
        if change:
            change(t)
        folder = target or self.folder
        self.save(folder / 'texts.json', t)
        code, self.said = self.quiet(texts.check, target or self.dir)
        facts = json.loads((folder / 'texts-check.json').read_text(encoding='utf-8'))['facts']
        return code, [(f['level'], f['about'], f['what'], f['value']) for f in facts if f['level'] != 'ok']

    def one(self, change, level, *words):
        """Exactly one thing is found, of this level, and it says these words."""
        code, found = self.run_check(change)
        self.assertEqual([f[0] for f in found], [level], found)
        self.assertEqual(code, 1 if level == 'must' else 0)
        for w in words:
            self.assertIn(w, ' '.join(found[0]))

    def none(self, change=None):
        self.assertEqual(self.run_check(change), (0, []))


class Lines(Texts):
    def test_a_line_plays_after_the_cold_open_its_break_and_the_stops_before_it(self):
        self.assertEqual([(x['n'], x['at']) for x in edit.lines(self.dir)], [(1, 4.0), (3, 8.0), (4, 30.5), (5, 45.5)])

    def test_a_line_that_was_cut_is_gone_and_a_cut_word_is_not_in_its_line(self):
        kept = {x['n']: x['text'] for x in edit.lines(self.dir)}
        self.assertNotIn(2, kept)
        self.assertEqual(kept[3], 'Nal ne pul paanch din mein banaya')

    def test_a_stop_exactly_at_a_line_plays_before_it(self):
        self.assertEqual((edit.stop_frames(TIMELINE, 249), edit.stop_frames(TIMELINE, 250)), (0, 75))

    def test_a_line_moved_forward_comes_first(self):
        t = json.loads(json.dumps(TIMELINE))
        t['tracks']['V1'] = [piece(0, 40, 60), piece(20, 0, 4)]
        self.save(self.dir / 'timeline.json', t)
        self.assertEqual([x['n'] for x in edit.lines(self.dir)], [5, 1])

    def test_the_length_is_the_exported_files_else_the_edits(self):
        self.assertAlmostEqual(edit.seconds(self.dir), 60.5, places=1)
        self.save(self.dir / 'project.json', {'resolve': {'finished': {'seconds': 61.2}}})
        self.assertEqual(edit.seconds(self.dir), 61.2)

    def test_chapters_get_their_times_and_what_youtube_refuses_is_said(self):
        rows, wrong = edit.chapters(self.dir, GOOD['chapters'])
        self.assertEqual(([r['time'] for r in rows], wrong), (['0:00', '0:30', '0:45'], []))
        for chapters, word in (([('L1', 'a'), ('L4', 'b')], 'at least'), ([('L1', 'a'), ('L3', 'b'), ('L4', 'c')], '8 s long'), ([('L1', 'a'), ('L5', 'b'), ('L4', 'c')], 'order'),
                               ([('L1', 'a'), ('L2', 'b'), ('L4', 'c'), ('L5', 'd')], 'L2 is not a line'), ([('L1', ''), ('L1', 'a'), ('L4', 'b'), ('L5', 'c')], 'no title')):
            wrong = edit.chapters(self.dir, [{'at': a, 'title': b} for a, b in chapters])[1]
            self.assertIn(word, ' '.join(wrong))

    def test_an_hour_long_video_has_hours_in_its_times(self):
        self.assertEqual([edit.stamp(65.9), edit.stamp(65, 4000), edit.stamp(3725)], ['1:05', '0:01:05', '1:02:05'])

    def test_the_credits_are_what_stands_after_the_last_chapter(self):
        self.assertEqual(edit.credits(self.dir), '')
        self.save(self.dir / 'final' / 'post.json', {'clips': [{'text': {'youtube': {'description': 'Text\n\n0:00 One\n0:30 Two\n\nMusic:\n"Veena" by Narad'}}}]})
        self.assertEqual(edit.credits(self.dir), 'Music:\n"Veena" by Narad')


class Titles(Texts):
    def title(self, text, k=0):
        return lambda t: t['youtube']['titles'][k].update(text=text)

    def test_good_texts_have_nothing_to_look_at(self):
        self.none()
        self.assertIn('0:08 "Nal ne pul paanch din mein banaya"', self.said)
        self.assertIn('39 letters', self.said)

    def test_what_youtube_refuses_is_a_must(self):
        self.one(self.title(''), 'must', 'empty')
        self.one(self.title('...'), 'must', 'empty')
        self.one(self.title('Samundar <paar> Ramayan'), 'must', '< and >')
        self.one(self.title('Ramayan ' + 'a' * 93), 'must', '101 letters')
        self.none(self.title('Ramayan ' + 'a' * 92))
        self.one(lambda t: t['youtube'].update(titles=[]), 'must', 'no title')

    def test_fewer_titles_than_the_setting(self):
        self.one(lambda t: t['youtube']['titles'].pop(), 'look', '2 of 3')

    def test_a_title_names_what_people_search_for_in_any_spelling(self):
        self.one(self.title('Paanch Din Mein Samundar Paar'), 'look', 'Lanka Ka Pul, Ramayan')
        self.none(self.title('Paanch Din Mein Samundar Paar #LankaKaPul'))
        self.one(lambda t: t.update(subject=[]), 'look', '"subject" is empty')

    def test_a_promise_needs_a_line_of_the_finished_video(self):
        self.one(lambda t: t['youtube']['titles'][0].pop('from'), 'look', '"from" is missing')
        self.one(lambda t: t['youtube']['titles'][0].update({'from': 'L2'}), 'look', 'not in the finished video', 'L2')

    def test_two_titles_that_are_nearly_the_same(self):
        self.one(self.title('Kumbhakarna Ko Ab Kaun Jagayega Bhai | Ramayan'), 'look', 'A and C', 'jagayega')

    def test_a_title_that_repeats_its_own_thumbnail(self):
        self.save(self.folder / 'thumbnail-v1-with-face.facts.json', {'words': [{'text': 'PUL KAISE'}, {'text': 'BANA?'}]})
        self.one(None, 'look', 'Title B', 'repeats', 'PUL KAISE / BANA?')
        new = self.folder / 'thumbnail-v2-with-face.facts.json'
        self.save(new, {'words': [{'text': 'PATTHAR TAIR GAYE'}]})
        os.utime(new, (2e9, 2e9))
        self.none()                                          # the newest one counts
        last = self.folder / 'thumbnail-v2-with-face-no-words.facts.json'
        self.save(last, {'words': []})
        os.utime(last, (2.1e9, 2.1e9))
        self.assertEqual(texts.words_on(self.folder, 'with-face'), ['PATTHAR TAIR GAYE'])
        self.assertEqual(texts.words_on(self.folder, 'without-face'), [])

    def test_the_number_of_an_episode_belongs_at_the_end(self):
        for bad in ('Episode 4: Samundar Paar Kaun Gaya | Ramayan', 'Ramayan Part 2: Samundar Paar Kaun Gaya', 'Ramayan Ep4 | Samundar Paar Kaun Gaya'):
            self.one(self.title(bad), 'look', 'before the hook')
        for fine in ('Samundar Paar Kaun Gaya | Ramayan Episode 4', 'Samundar Paar | Ep 4 | Ramayan Kahani', 'Top 5 Ramayan Yoddha', 'Ramayan Part 2'):
            self.assertEqual(texts.before_the_hook(fine, GOOD['subject']), '', fine)
        self.assertEqual(texts.before_the_hook('Dasha Part 2 Ka Raaz', ['Dasha Part 2']), '')      # a film's own name

    def test_capitals_count_only_outside_gaming_and_short_names_never(self):
        self.one(self.title('SAMUNDAR PAAR KAISE GAYE | Ramayan'), 'look', 'capitals', '4')
        self.none(lambda t: (self.title('SAMUNDAR PAAR KAISE GAYE | Ramayan')(t), t.update(kind='gaming')))
        self.none(self.title('GTA MCU DC IPL Mein Hanuman | RAMAYAN'))

    def test_more_than_two_emoji(self):
        self.one(self.title('Samundar Paar 😴💀🔥 | Ramayan'), 'look', 'emoji', '3')
        self.none(self.title('Samundar Paar 👨‍👩‍👧🇮🇳 | Ramayan'))      # a family and a flag are one each

    def test_hindi_letters_when_the_setting_is_roman(self):
        self.one(self.title('समुंदर पार Ramayan'), 'look', 'Hindi letters')
        self.set({**SETTINGS, 'texts': {'letters': 'any'}})
        self.none(self.title('समुंदर पार Ramayan'))
        self.assertTrue(texts.cut_names('रामायण की कहानी', ['रामायण'])[1])

    def test_one_title_is_enough_when_the_setting_says_so(self):
        self.set({**SETTINGS, 'texts': {'titles': 1}})
        self.none(lambda t: t['youtube'].update(titles=[{'text': 'Lanka Ka Pul Kaise Bana?', 'from': 'L3'}]))
        page = (self.folder / 'texts.html').read_text(encoding='utf-8')
        self.assertIn('How to test the thumbnails', page)
        self.assertNotIn('A with A', page)


class Description(Texts):
    def text(self, s):
        return lambda t: t['youtube'].update(description=s)

    def test_too_long_with_the_chapters_and_what_youtube_refuses(self):
        self.one(self.text('Ramayan ' + 'a' * 4950), 'must', '5000 at most')      # the chapters and hashtags push it over
        self.none(self.text('Ramayan ' + 'a' * 4800))
        self.one(self.text('Ramayan -> Lanka <3'), 'must', '< and >')

    def test_hashtags_and_tags(self):
        tags = lambda key, v: lambda t: t['youtube'].update({key: v})
        self.one(tags('hashtags', ['#Lanka Ka Pul']), 'must', 'space')
        self.one(tags('hashtags', [f'#Vanar{k}' for k in range(61)]), 'must', '61')
        self.one(tags('hashtags', ['#A1', '#B1', '#C1', '#D1']), 'look', 'more hashtags', '4')
        self.one(tags('tags', ['x' * 99] * 5 + ['yy']), 'must', '502 letters')
        self.none(tags('tags', ['x' * 99] * 5))
        self.assertEqual(texts.tags_length(['ram setu', 'nal']), 14)      # "ram setu",nal
        self.none(tags('hashtags', ['Ramayan']))                          # the # is put there by itself
        self.assertIn('\n\n#Ramayan', json.loads((self.folder / 'post-texts.json').read_text(encoding='utf-8'))['youtube']['description'])

    def test_anything_left_to_fill_in(self):
        self.one(lambda t: t['facebook'].update(text='Write to [YOUR EMAIL]'), 'must', '[YOUR EMAIL]')
        self.one(lambda t: t['chapters'][1].update(title='TODO'), 'must', 'TODO')
        self.none(lambda t: t['facebook'].update(text='SAB KUCH TODO, Hanuman [HINDI]'))      # "break it all", and a label

    def test_broken_chapters_are_a_must(self):
        self.one(lambda t: t['chapters'].pop(), 'must', 'at least')
        self.none(lambda t: t.update(chapters=[]))

    def test_the_first_two_lines_name_the_subject(self):
        self.one(self.text('Five days.\nOne bridge.\nThe Ramayan at its best.'), 'look', 'first two lines')
        self.none(self.text('Five days.\n\nThe Ramayan at its best.'))
        self.one(self.text(''), 'look', 'no description')

    def test_lines_of_another_video_beside_this_one(self):
        other = {'youtube': {'description': 'Namaste from the kingdom of Ayodhya!\nEvery week one story of the Ramayan, told in ten minutes or less.\nThe army of monkeys carries stones the whole night long.'}}
        self.save(self.root / 'ayodhya' / 'final' / 'post-texts.json', other)
        self.one(self.text('NAMASTE from the kingdom of Ayodhya\nA new Ramayan story.'), 'look', 'first line', 'ayodhya')
        two = '\n'.join(other['youtube']['description'].splitlines()[1:])
        self.one(self.text('The Ramayan again.\n' + two), 'look', 'more than half', 'ayodhya')
        self.none(self.text('The Ramayan again.\n' + two.splitlines()[0] + '\nAnd this long line was written only for this one video, really.'))
        self.save(self.root / 'ayodhya' / 'final' / 'post-texts.json', {})
        self.save(self.root / 'ayodhya' / 'final' / 'thumbnail' / 'texts.json', other)
        self.one(self.text('Namaste from the kingdom of Ayodhya!\nA new Ramayan story.'), 'look', 'first line')

    def test_hinglish_when_the_setting_is_english(self):
        hinglish = self.text('Ramayan ka sabse bada pul kaise bana, aur Nal ne yeh kaam paanch din mein kaise kiya?')
        self.none(hinglish)
        self.set({**SETTINGS, 'texts': {'description_language': 'english'}})
        self.one(hinglish, 'look', 'Hinglish')
        self.none()
        self.none(self.text('We ate litti chokha on the beach and watched "Lanka Ka Pul Kaise Bana", the best Ramayan play in town.'))


class Files(Texts):
    def test_the_file_for_editkaro(self):
        self.save(self.dir / 'final' / 'post-texts.json', {'youtube': {'title': 'Old'}, 'teaser': {'instagram': 'Full video: {youtube_link}'}})
        before = (self.dir / 'final' / 'post-texts.json').read_bytes()
        self.none()
        got = json.loads((self.folder / 'post-texts.json').read_text(encoding='utf-8'))
        self.assertEqual(got['youtube']['title'], GOOD['youtube']['titles'][0]['text'])
        self.assertTrue(got['youtube']['description'].endswith('giant.\n\n#Ramayan #LankaKaPul'))
        self.assertEqual(got['youtube']['tags'], ['ramayan', 'lanka ka pul'])
        self.assertEqual(got['youtube']['titles'][2], {'text': 'Kumbhakarna Ko Kaun Jagayega 😴 | Ramayan', 'thumbnail': 'trend'})
        self.assertEqual((got['facebook'], got['chapters'][1]), ({'text': 'Five days, one bridge.'}, {'at': 'L4', 'title': 'Lanka burns'}))
        self.assertEqual(got['teaser'], {'instagram': 'Full video: {youtube_link}'})
        self.assertEqual((self.dir / 'final' / 'post-texts.json').read_bytes(), before)      # never touched

    def test_with_a_must_nothing_is_handed_over(self):
        self.run_check(lambda t: t['youtube']['titles'][0].update(text=''))
        self.assertFalse((self.folder / 'post-texts.json').exists() or (self.folder / 'texts.html').exists())
        self.assertIn('were not written', self.said)

    def test_the_page_escapes_everything_and_shows_the_pairs(self):
        self.folder.mkdir(parents=True)
        (self.folder / 'thumbnail with-face #1.jpg').write_bytes(b'x')
        self.none(lambda t: t['facebook'].update(text='<script>alert("Lanka")</script>'))
        page = (self.folder / 'texts.html').read_text(encoding='utf-8')
        self.assertIn('&lt;script&gt;alert(&quot;Lanka&quot;)', page)
        self.assertNotIn('<script>alert', page)
        self.assertIn('src="thumbnail%20with-face%20%231.jpg"', page)
        self.assertEqual(page.count('not made yet'), 2)
        for part in ('0:30 Lanka burns', 'In the video at 0:45', 'EditKaro adds the music', 'A with A, B with B, C with C', 'ramayan, lanka ka pul'):
            self.assertIn(part, page)
        self.assertNotIn('Have a look at', page)

    def test_the_facebook_text_on_the_page_names_the_makers_too(self):
        self.save(self.dir / 'final' / 'post.json', {'clips': [{'text': {'youtube': {'description': 'Text\n\n0:00 One\n0:30 Two\n\nMusic:\n"Veena" by Narad'}}}]})
        self.run_check(lambda t: None)
        page = (self.folder / 'texts.html').read_text(encoding='utf-8')
        self.assertIn('Five days, one bridge.\n\nMusic:\n&quot;Veena&quot; by Narad', page)
        self.assertEqual(json.loads((self.folder / 'post-texts.json').read_text(encoding='utf-8'))['facebook'], {'text': 'Five days, one bridge.'})   # EditKaro adds them

    def test_a_title_with_quotes_and_curly_brackets_stays_as_it_is(self):
        pair = {'letter': 'A', 'title': '"Pul" & {{tags}} 😴', 'thumbnail': '', 'picture': None, 'said': []}
        page = texts_page.html([pair], 'Text', '', [], '', [{'about': 'Title A', 'what': 'many', 'value': '<3>'}])
        self.assertIn('<h2 id="title-A">&quot;Pul&quot; &amp; {{tags}} 😴</h2>', page)
        self.assertIn('many (&lt;3&gt;)', page)
        self.assertNotIn('http', page)                       # nothing from the internet

    def test_what_claude_reads_before_writing(self):
        self.save(self.folder / 'thumbnail-trend.facts.json', {'words': [{'text': 'UTHO BHAI'}]})
        self.save(self.dir / 'final' / 'post-texts.json', {'youtube': {'title': 'Pul ki kahani', 'description': 'One\n\nTwo'}})
        _, said = self.quiet(texts.write_input, self.dir)
        text = (self.folder / 'texts-input.md').read_text(encoding='utf-8')
        for part in ('# About the video', 'Title: Pul ki kahani', '- Two', 'trend: UTHO BHAI', 'with-face: not made yet', 'L4 0:30 Hanuman ne poori Lanka jala di', texts.RULES):
            self.assertIn(part, text)
            self.assertIn(part, said)
        self.assertNotIn('L2 ', text)

    def test_a_folder_that_is_not_an_edit(self):
        plain = self.root / 'phone-video'
        plain.mkdir()
        with self.assertRaises(SystemExit) as mine, contextlib.redirect_stdout(io.StringIO()):
            texts.write_input(plain)
        with self.assertRaises(SystemExit) as theirs:
            video.text_of(plain)
        self.assertEqual(str(mine.exception), str(theirs.exception))
        with self.assertRaises(SystemExit) as e:
            texts.check(plain)
        self.assertIn('no texts.json', str(e.exception))
        self.assertEqual(self.run_check(target=plain), (0, []))      # no lines to compare with: no LOOK about them
        self.assertEqual(self.said.count(edit.NO_TIMES), 1)
        self.assertNotIn('0:30', (plain / 'texts.html').read_text(encoding='utf-8'))
        self.assertTrue((plain / 'post-texts.json').exists())

    def test_a_project_without_a_timeline_still_works(self):
        (self.dir / 'timeline.json').unlink()
        self.assertEqual((edit.lines(self.dir), edit.seconds(self.dir)), ([], 0.0))
        self.assertIn(edit.NO_TIMES, self.quiet(texts.write_input, self.dir)[1])
        self.none()
        self.assertEqual(self.said.count(edit.NO_TIMES), 1)

    def test_a_broken_file_is_said_in_plain_words(self):
        self.folder.mkdir(parents=True)
        (self.folder / 'texts.json').write_text('{"subject": ["Ramayan",}', encoding='utf-8')
        with self.assertRaises(SystemExit) as e:
            texts.check(self.dir)
        self.assertIn('a comma or a quotation mark', str(e.exception))

    def test_the_command(self):
        self.save(self.folder / 'texts.json', GOOD)
        self.assertEqual(self.quiet(cli.main, ['texts', str(self.dir), '--check'])[0], 0)
        self.assertEqual(self.quiet(cli.main, ['texts', str(self.folder), '--check'])[0], 0)      # its thumbnail folder is fine too
        self.save(self.folder / 'texts.json', {})
        self.assertEqual(self.quiet(cli.main, ['texts', str(self.dir), '--check'])[0], 1)
        self.assertEqual(self.quiet(cli.main, ['texts', str(self.dir)])[0], 0)
        self.assertIn('texts <project or folder> --check', cli.HELP)

    def test_the_setting_is_there(self):
        self.assertEqual(json.loads((config.ROOT / 'settings.json').read_text(encoding='utf-8'))['texts'], SETTINGS['texts'])


if __name__ == '__main__':
    unittest.main()
