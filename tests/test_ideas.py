"""The scene writer's page: what is missing is asked for before a picture is made; the words follow what worked."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from gravity import cli, config, ideas, model
from gravity.pictures import write

GOOD = {
    'title': 'Lanka tak ka rasta', 'about': 'A let\'s play of the bridge mission. The bridge breaks and Ram has to jump.', 'game': 'Lanka Ka Yudh',
    'ideas': [
        {'version': 'without-face', 'idea': 'Ram sees the bridge break behind him', 'why': 'does he fall?', 'promise': '6:40, the bridge falls',
         'people': [{'who': 'Ram', 'kind': 'game', 'feeling': 'shock', 'pose': 'both hands on top of the head', 'side': 'left', 'head': 0.45}],
         'story': {'what': 'a stone bridge breaks in the middle, pieces fall into the sea'}, 'behind': {'place': 'the far shore of Lanka', 'guide': 'place.jpg'},
         'light': {'from': 'right', 'colour': 'warm evening sun'}, 'words': ['PUL', 'GAYA?!'], 'words_at': 'top left', 'layout': 3},
        {'version': 'without-face-2', 'idea': 'Raavan laughs over a tiny boat', 'why': 'who is in the boat?', 'promise': '9:10, the boat',
         'people': [{'who': 'Raavan', 'kind': 'game', 'feeling': 'laugh', 'pose': 'leans over the sea', 'side': 'right', 'head': 0.6}],
         'story': {'what': 'a tiny wooden boat on black water'}, 'behind': {'place': 'a storm over Lanka', 'guide': 'place.jpg'},
         'light': {'from': 'left', 'colour': 'green lightning'}, 'words': [], 'layout': 1},
        {'version': 'trend', 'idea': 'Hanuman carries the wrong mountain', 'why': 'the wrong one?', 'promise': '12:00, the mountain',
         'people': [], 'story': {'what': 'a mountain with a price tag', 'readable': '99'}, 'behind': {'place': 'clouds over the sea', 'guide': 'place.jpg'},
         'light': {'from': 'above', 'colour': 'white noon sun'}, 'layout': 4}]}


class Page(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        write(self.dir / 'place.jpg', np.full((90, 160, 3), 120, np.uint8))
        self.d = copy.deepcopy(GOOD)
        self.said = []
        s = mock.patch.object(config, 'settings', return_value={'versions': ['without-face', 'with-face', 'trend'], 'face_bank': ''})
        s.start()
        self.addCleanup(s.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def found(self, must=True):
        return ' | '.join(t for _, m, t in ideas.problems(self.d, self.dir) if m == must)

    def test_a_whole_page_has_nothing_to_fix_and_a_thing_to_read_is_named(self):
        self.assertEqual(self.found(), '')
        self.assertIn('cannot write', self.found(must=False))

    def test_what_is_missing_is_asked_for(self):
        i = self.d['ideas'][0]
        for key, words in (('why', 'click'), ('promise', 'video show'), ('story', 'ONE thing'), ('behind', 'behind'), ('light', 'light')):
            kept = i.pop(key)
            self.assertIn(words, self.found(), key)
            i[key] = kept
        self.d.pop('about')
        self.assertIn('two sentences', self.found())

    def test_the_words_are_few_new_and_not_in_the_corner(self):
        i = self.d['ideas'][0]
        i['words'] = ['LANKA KA RASTA']
        self.assertIn('in the title', self.found())
        i['words'] = ['ek do teen char paanch']
        self.assertIn('4 at most', self.found())
        i.update(words=['GAYA'], words_at='Bottom right')
        self.assertIn('length', self.found())

    def test_a_known_face_is_never_described_and_a_real_person_needs_the_real_picture(self):
        p = self.d['ideas'][0]['people'][0]
        p['pose'] = 'a man with a grey beard holds his bow'
        self.assertIn('draw a stranger', self.found())
        p.update(kind='film', pose='stands')
        self.assertIn('never moved or drawn', self.found())
        p['picture'] = 'place.jpg'
        self.assertEqual(self.found(), '')

    def test_three_ideas_are_three_ideas(self):
        self.d['ideas'][1]['idea'] = 'Ram sees how the bridge breaks'
        self.assertIn('nearly the same idea', self.found())

    def test_a_place_of_the_game_needs_its_picture(self):
        self.d['ideas'][0]['behind'].pop('guide')
        self.assertIn('--place', self.found())
        self.d.pop('game')
        self.assertNotIn('--place', self.found())

    def test_without_photos_of_his_own_there_are_three_versions_without_his_face(self):
        self.assertEqual(ideas.versions(), ['without-face', 'without-face-2', 'trend'])
        self.assertEqual(ideas.versions({'versions': ['without-face', 'with-face'], 'face_bank': str(self.dir)}), ['without-face', 'with-face'])

    def test_the_words_for_the_model_and_the_steps(self):
        (self.dir / 'ideas.json').write_text(json.dumps(self.d), encoding='utf-8')
        self.assertEqual(ideas.idea(self.dir, self.said.append), 0)
        self.assertEqual(ideas.idea(self.dir / ideas.FILE, self.said.append), 0)          # the page itself may be named too
        scene = (self.dir / 'without-face-scene.txt').read_text(encoding='utf-8')
        self.assertIn('right half', scene)                              # he stands left, so everything else is right
        self.assertIn('No people', scene)
        self.assertNotIn('Ram', scene)
        body = (self.dir / 'without-face-ram.txt').read_text(encoding='utf-8')
        self.assertIn('exactly as in the second picture', body)
        self.assertIn('both hands on top of the head', body)
        steps = (self.dir / 'without-face-steps.txt').read_text(encoding='utf-8')
        order = [steps.index(' ' + w + ' ') for w in ('scene', 'feel', 'lift', 'cut', 'headset', 'build', 'gate')]
        self.assertEqual(order, sorted(order))
        self.assertIn('blank', (self.dir / 'trend-scene.txt').read_text(encoding='utf-8'))      # the number is laid on by code

    def test_something_to_fix_writes_no_words(self):
        self.d['ideas'][0]['why'] = ''
        (self.dir / 'ideas.json').write_text(json.dumps(self.d), encoding='utf-8')
        self.assertEqual(ideas.idea(self.dir, self.said.append), 1)
        self.assertFalse((self.dir / 'without-face-scene.txt').exists())

    def test_no_page_yet_an_example_is_left(self):
        self.assertEqual(ideas.idea(self.dir / 'new', self.said.append), 1)
        example = json.loads((self.dir / 'new' / 'ideas-example.json').read_text(encoding='utf-8'))
        self.assertIn('promise', example['ideas'][0])

    def test_scene_reads_its_words_from_a_file(self):
        f = self.dir / 'w.txt'
        f.write_text('a sea at night\n', encoding='utf-8')
        with mock.patch.object(model, 'draw') as draw:
            cli.main(['scene', str(f), 'o.png'])
            cli.main(['scene', 'a hill', 'o.png'])
        self.assertEqual([c.args[0] for c in draw.call_args_list], ['a sea at night', 'a hill'])


if __name__ == '__main__':
    unittest.main()
