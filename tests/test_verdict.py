"""Under the mark nothing is shown: the critic's job, the rounds, the gate's word, and the test's result asked for once. The critic
is played by the test."""
import datetime
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gravity import check, cli, config, gate, results, verdict
from gravity.pictures import write
from tests.test_gravity import clouds


def t(name, score, findings=(), suits=True, keeps=True):
    return {'file': name, 'score': score, 'suits_video': {'yes': suits, 'why': 'it is about something else'}, 'keeps_promise': {'yes': keeps, 'why': ''},
            'findings': list(findings)}


class Mark(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name) / 'thumbnail'
        self.dir.mkdir()
        self.said = []
        for m in (mock.patch.object(results, '_file', return_value=Path(self.tmp.name) / 'cache' / 'tests.json'),
                  mock.patch.object(config, 'settings', return_value={'min_score': 9.5, 'max_fix_rounds': 2, 'gate': True})):
            m.start()
            self.addCleanup(m.stop)
        self.a = self.dir / 'thumbnail-a.jpg'
        self.new(1)

    def tearDown(self):
        self.tmp.cleanup()

    def new(self, seed):
        """A new build of the thumbnail, checked again."""
        write(self.a, clouds(320, 180, seed=seed), 90)
        self.job = verdict.job(self.dir / 'check.jpg', [self.a], 'Lanka tak ka rasta', 'Ram builds a bridge. It breaks.')

    def critic(self, *rows):
        (self.dir / 'critic.json').write_text(json.dumps({'thumbnails': list(rows)}), encoding='utf-8')
        self.said.clear()
        return verdict.judge(self.dir, self.said.append)

    def test_the_critic_gets_the_video_and_never_the_makers_reasons(self):
        (self.dir / 'ideas.json').write_text(json.dumps({'ideas': [{'version': 'a', 'idea': 'SECRET IDEA', 'why': 'SECRET WHY'}]}), encoding='utf-8')
        self.new(2)
        text = self.job.read_text(encoding='utf-8')
        self.assertIn('Ram builds a bridge', text)
        self.assertIn('Lanka tak ka rasta', text)
        self.assertNotIn('SECRET', text)

    def test_the_mark_and_nothing_missing_means_show_and_its_test_is_remembered(self):
        r = self.critic(t('thumbnail-a.jpg', 9.6, [{'kind': 'polish', 'how_bad': 'could', 'what': 'a small seam', 'fix': ''}]))
        self.assertEqual(r['thumbnail-a.jpg']['do'], 'show')
        self.assertEqual(results._load()[0]['shown'], ['thumbnail-a.jpg'])

    def test_a_must_or_a_picture_for_another_video_is_never_shown(self):
        must = {'kind': 'pasted', 'how_bad': 'must', 'what': 'a line at the jaw', 'fix': 'softer fade'}
        self.assertEqual(self.critic(t('thumbnail-a.jpg', 9.8, [must]))['thumbnail-a.jpg']['do'], 'fix')
        self.assertIn('softer fade', ' '.join(self.said))
        self.assertEqual(self.critic(t('thumbnail-a.jpg', 9.8, suits=False))['thumbnail-a.jpg']['do'], 'fix')
        self.assertIn('does not suit', ' '.join(self.said))
        no_answer = t('thumbnail-a.jpg', 9.8)
        del no_answer['keeps_promise']
        self.assertEqual(self.critic(no_answer)['thumbnail-a.jpg']['do'], 'fix')

    def test_after_the_last_round_one_plain_message_with_the_best_mark(self):
        self.assertEqual(self.critic(t('thumbnail-a.jpg', 7))['thumbnail-a.jpg']['do'], 'fix')
        self.assertEqual(verdict.judge(self.dir, self.said.append)['thumbnail-a.jpg']['fix_rounds'], 0)          # asked twice is not a round
        self.new(2)
        self.assertTrue((self.dir / 'critic-1.json').exists())                                                 # the old review never counts for the new picture
        self.assertEqual(verdict.judge(self.dir, self.said.append), {})
        self.assertEqual(self.critic(t('thumbnail-a.jpg', 8.5))['thumbnail-a.jpg']['do'], 'fix')
        self.new(3)
        r = self.critic(t('thumbnail-a.jpg', 8, [{'kind': 'busy', 'how_bad': 'should', 'what': 'two things fight', 'fix': 'one goes'}]))['thumbnail-a.jpg']
        self.assertEqual((r['do'], r['best'], r['fix_rounds']), ('hold', 8.5, 2))
        self.assertIn('8.5 of 10', self.said[-1])
        self.assertIn('two things fight', self.said[-1])

    def test_from_the_mark_on_he_sees_it_with_what_is_missing_for_the_goal(self):
        with mock.patch.object(config, 'settings', return_value={'max_fix_rounds': 2, 'gate': False}):            # no setting: 8.5
            face = {'kind': 'flat', 'how_bad': 'should', 'what': 'the face is calm', 'fix': 'a livelier photo'}
            self.assertEqual(self.critic(t('thumbnail-a.jpg', 8.4, [face]))['thumbnail-a.jpg']['do'], 'fix')
            self.assertEqual(self.critic(t('thumbnail-a.jpg', 8.5, [face]))['thumbnail-a.jpg']['do'], 'show')
            self.assertIn('the face is calm', self.said[-1])
            self.assertIn('missing for 9.5', self.said[-1])
            self.critic(t('thumbnail-a.jpg', 9.5))
            self.assertNotIn('missing for', self.said[-1])
            self.assertEqual(self.critic(t('thumbnail-a.jpg', 9, [dict(face, how_bad='must')]))['thumbnail-a.jpg']['do'], 'fix')
        self.assertNotIn('8.5', (config.ROOT / '.claude' / 'agents' / 'gravity-critic.md').read_text(encoding='utf-8'))    # a critic that knows it rounds up

    def test_the_way_back_shows_everything(self):
        with mock.patch.object(config, 'settings', return_value={'min_score': 0, 'gate': False}):
            self.assertEqual(self.critic(t('thumbnail-a.jpg', 5, suits=False))['thumbnail-a.jpg']['do'], 'show')

    def test_a_picture_changed_after_the_review_waits(self):
        write(self.a, clouds(320, 180, seed=9), 90)
        self.assertEqual(self.critic(t('thumbnail-a.jpg', 9.9))['thumbnail-a.jpg']['do'], 'wait')

    def test_a_known_face_needs_the_gate(self):
        row = {'who': 'Ram', 'picture': str(self.a), 'crc': verdict._crc(self.a), 'number': 0.9, 'mark': 0.77, 'by_number': True, 'look': None, 'passes': None}
        f = self.dir / 'likeness-thumbnail-a-ram.json'
        f.write_text(json.dumps(row), encoding='utf-8')
        self.new(1)
        self.assertIn('likeness-thumbnail-a-ram.jpg', self.job.read_text(encoding='utf-8'))
        self.assertEqual(self.critic(t('thumbnail-a.jpg', 9.9))['thumbnail-a.jpg']['do'], 'fix')
        self.assertIn('blind look', ' '.join(self.said))
        f.write_text(json.dumps(dict(row, look={'same': 97, 'why': ''}, passes=True)), encoding='utf-8')
        self.assertEqual(self.critic(t('thumbnail-a.jpg', 9.9))['thumbnail-a.jpg']['do'], 'show')
        f.write_text(json.dumps(dict(row, look={'same': 97, 'why': ''}, passes=True, crc=1)), encoding='utf-8')
        self.assertEqual(self.critic(t('thumbnail-a.jpg', 9.9))['thumbnail-a.jpg']['do'], 'fix')
        f.unlink()
        (self.dir / 'ideas.json').write_text(json.dumps({'ideas': [{'version': 'a', 'people': [{'who': 'Ram', 'kind': 'game'}]}]}), encoding='utf-8')
        self.critic(t('thumbnail-a.jpg', 9.9))
        self.assertIn('not gone through the gate', ' '.join(self.said))

    def test_check_writes_the_job_only_when_the_video_is_named(self):
        (self.dir / 'critic-job.txt').unlink()
        check.check([self.a])
        self.assertFalse((self.dir / 'critic-job.txt').exists())
        (self.dir / 'ideas.json').write_text(json.dumps({'title': 'T', 'about': 'Ram builds a bridge.'}), encoding='utf-8')
        cli.main(['check', str(self.a)])                                        # what the page of ideas knows is not typed again
        self.assertIn('Ram builds a bridge', (self.dir / 'critic-job.txt').read_text(encoding='utf-8'))

    def test_the_tests_result_is_asked_for_once_and_goes_into_the_lessons(self):
        day = datetime.date(2026, 12, 1)
        results.remember(self.dir, 'Lanka tak ka rasta', ['thumbnail-a.jpg'], today=day)
        self.assertEqual(results.waiting(day + datetime.timedelta(days=3), self.said.append), [])
        self.assertEqual(len(results.waiting(day + datetime.timedelta(days=15), self.said.append)), 1)
        self.assertIn('Lanka tak ka rasta', self.said[-1])
        self.assertEqual(results.waiting(day + datetime.timedelta(days=30), self.said.append), [])               # never twice
        lessons = self.dir / 'lessons.md'
        lessons.write_text('# Lessons\n\n# Titles\n\n| a |\n', encoding='utf-8')
        for won in ('without-face', 'trend'):
            results.result(self.dir, 'a gaming video, a bridge breaks', won, (41, 33, 26), 'mast', 'the event beats the face', today=day, lessons=lessons,
                           say=self.said.append)
        rows = [l for l in lessons.read_text(encoding='utf-8').split('\n') if l.startswith('| 2026')]
        self.assertEqual(len(rows), 2)
        self.assertIn('41 % / 33 % / 26 %', rows[0])
        self.assertIn('trend', rows[1])
        with self.assertRaises(SystemExit):
            results.result(self.dir, 'Lanka tak ka rasta', 'trend', lessons=lessons)              # his title is not for a public file


if __name__ == '__main__':
    unittest.main()
