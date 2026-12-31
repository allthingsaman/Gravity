"""The scene writer's page: the three ideas for a video in `ideas.json`, checked before a picture is made, and turned into the
words for the picture model and the steps in their order.

"There is no meaning of just generating random thumbnail" (the owner, 31 Dec 2026). So Claude thinks first (the skill, step 2):
the idea in one sentence, who is in it with which feeling, the one thing that tells the story, what is behind, where the light
comes from, the words. Code asks for what is missing; what makes an idea good no code can say.

The words follow what worked in the trials (`knowledge/scene-words.md`): the scene first, without people; then the same scene
with a stand-in whose head faces as the real head does; never a word about what a known face looks like."""
import json
import re
from pathlib import Path

from . import config, mover

FILE = 'ideas.json'
KINDS = ('game', 'film', 'owner', 'extra')
SIDES = ('left', 'right', 'above', 'below', 'behind', 'front')
FACE_WORDS = re.compile(r"\b(beard|stubble|moustache|jaw\w*|nose|wrinkle\w*|bald|years? old|clean-shaven|(?:blue|brown|green|pale|dark|narrow) eyes|"
                        r"(?:short|long|dark|brown|black|gr[ae]y|blonde?|curly|slicked\S*) hair)\b", re.I)
SMALL = {'the', 'a', 'an', 'and', 'of', 'in', 'on', 'at', 'to', 'his', 'her', 'is', 'with', 'by', 'from', 'it', 'he', 'she', 'they', 'their', 'for'}
EXAMPLE = {
    'title': 'the exact title', 'about': 'What the video is about, in two sentences. Nothing about the thumbnail.', 'game': 'the game, or leave it out',
    'ideas': [{
        'version': 'without-face', 'idea': 'one sentence: the hero sees the bridge break behind him',
        'why': 'why a stranger clicks: the question the picture opens', 'promise': 'where the video shows it: 6:40, the bridge falls',
        'people': [{'who': 'Ram', 'kind': 'game', 'feeling': 'shock', 'pose': 'both hands on top of his head, elbows out', 'side': 'left', 'head': 0.45}],
        'story': {'what': 'a stone bridge that breaks in the middle, pieces fall into the sea', 'readable': ''},
        'behind': {'place': 'the sea and the far shore of Lanka', 'guide': 'pictures/place.jpg'},
        'light': {'from': 'right', 'colour': 'warm orange evening sun'}, 'colour': 'orange',
        'words': ['PUL', 'GAYA?!'], 'words_at': 'top left', 'layout': 3}]}


def versions(s=None):
    """The versions to make. Without photos of his own (settings "face_bank"), the one with his face becomes a second one without."""
    s = config.settings() if s is None else s
    bank = s.get('face_bank') or ''
    photos = bool(bank) and Path(bank).is_dir() and any(Path(bank).rglob('*.*'))
    return [v if v != 'with-face' or photos else 'without-face-2' for v in s.get('versions') or []]


def _bag(text):
    return set(re.findall(r'\w+', str(text).lower())) - SMALL


def _alike(a, b):
    a, b = [{w[:4] for w in _bag(t)} for t in (a, b)]                 # break, breaks, breaking
    return len(a & b) / max(1, min(len(a), len(b)))


def one(i, d, folder):
    """What one idea still lacks: (must it be fixed before a picture is made?, the sentence)."""
    out = []
    must, look = (lambda t: out.append((True, t))), (lambda t: out.append((False, t)))
    said = str(i.get('idea') or '').strip()
    if not said:
        must('the idea in one sentence is missing')
    elif len(said.split()) > 25 or re.search(r'[.!?]\s+\S', said):
        must('the idea needs more than one short sentence: then it is two thumbnails (rule 1)')
    if not i.get('why'):
        must('why would a stranger click? ("why": the question the picture opens)')
    if not i.get('promise'):
        must('where does the video show this? ("promise": the time or the line; never promise what is not in it, rule 5)')
    people = i.get('people') or []
    for n, p in enumerate(people):
        who = p.get('who') or f'person {n + 1}'
        if p.get('kind') not in KINDS:
            must(f'{who}: is it a "game" character, a "film" actor, the "owner", or an "extra" nobody knows? ("kind")')
        if not p.get('feeling'):
            must(f'{who}: which feeling is on the face?')
        elif p.get('kind') == 'game' and p['feeling'] not in list(mover.moves()['feelings']) + ['calm', 'smirk']:
            look(f'{who}: "{p["feeling"]}" is no feeling I can make (I know {", ".join(mover.moves()["feelings"])}): it must be on a real picture')
        if p.get('kind') in ('film', 'owner') and not (p.get('picture') and (folder / p['picture']).exists()):
            must(f'{who}: a real person needs the real photo or still that has the feeling already ("picture"); it is never moved or drawn')
        if p.get('kind') in ('game', 'extra') and not p.get('pose'):
            must(f'{who}: what does the body do? ("pose")')
        if FACE_WORDS.search(str(p.get('pose') or '')) and p.get('kind') != 'extra':
            must(f'{who}: "{FACE_WORDS.search(p["pose"]).group(0)}" describes the face. Say only what he does: words about a known face draw a stranger')
        if n == 0 and p.get('head') is not None and p['head'] < 0.33:
            look(f'{who}: a head of {p["head"]:.0%} of the height is small on a phone (a third or more, rule 9)')
    if len([p for p in people if p.get('kind') != 'extra']) > 2:
        look('more than two faces to read: only as a trio with one big one (rule 9)')
    story = i.get('story') or {}
    if not story.get('what'):
        must('what is the ONE thing that tells the story? ("story": {"what": ...})')
    if story.get('readable') and not i.get('readable_by_code'):
        look(f'"{story["readable"]}" must be readable: the picture model cannot write. Draw the thing empty and lay the letters on in the recipe')
    behind = i.get('behind') or {}
    if not behind.get('place'):
        must('what is behind? ("behind": {"place": ...})')
    elif d.get('game') and not (behind.get('guide') and (folder / behind['guide']).exists()):
        must(f'a place of the game needs its real picture as guide ("guide"): python run.py faces --game "{d["game"]}" --place "{behind["place"][:60]}"')
    light = i.get('light') or {}
    if light.get('from') not in SIDES or not light.get('colour'):
        must(f'where does the light come from, and in which colour? ("light": {{"from": one of {", ".join(SIDES)}, "colour": ...}})')
    words = ' '.join(i.get('words') or [])
    if len(words.split()) > 4:
        must(f'{len(words.split())} words on the picture: 4 at most')
    if words and d.get('title'):
        same = len(_bag(words) & _bag(d['title'])) / max(1, len(_bag(words)))
        if same >= 0.6:
            must(f'the words "{words}" are in the title already (rule 3)')
    if words and not i.get('words_at'):
        must('where do the words go? ("words_at"; never bottom right: the video\'s length sits there)')
    if 'bottom right' in str(i.get('words_at') or '').lower():
        must('the bottom right corner belongs to the video\'s length: put the words somewhere else (rule 22)')
    return out


def problems(d, folder):
    """[(version, must, sentence)] for the whole page."""
    out = []
    for key, ask in (('title', 'the exact title of the video is missing (the words must not repeat it)'),
                     ('about', 'what is the video about, in two sentences? The critic judges with it whether the thumbnail suits the video')):
        if not d.get(key):
            out.append(('all', True, ask))
    ideas = d.get('ideas') or []
    if not ideas:
        out.append(('all', True, 'no ideas yet'))
    for i in ideas:
        out += [(i.get('version') or '?', m, t) for m, t in one(i, d, folder)]
    for a in range(len(ideas)):
        for b in range(a + 1, len(ideas)):
            x, y = ideas[a], ideas[b]
            if _alike(x.get('idea'), y.get('idea')) > 0.6 or (x.get('layout') and x.get('layout') == y.get('layout')
                                                             and _alike((x.get('story') or {}).get('what'), (y.get('story') or {}).get('what')) > 0.6):
                out.append((y.get('version') or '?', True, f'nearly the same idea as "{x.get("version")}": three versions are three different ideas (rule 27)'))
    wanted = versions()
    if ideas and len(ideas) < len(wanted):
        out.append(('all', False, f'{len(ideas)} of {len(wanted)} ideas: {", ".join(wanted)} are wanted'))
    return out


def look_of(i, d):
    if i.get('look'):
        return i['look'].rstrip('.') + '.'
    if d.get('game'):
        return (f'Realistic 3D video game graphics, exactly the look of {d["game"]} while it is played, at the highest settings, like the reference '
                'picture. Not a drawing, not a cartoon.')
    return 'A real photograph, natural colours, sharp.'


def scene_words(i, d):
    """The scene without the known people. Where they will stand, only sky or ground is asked for."""
    people = [p for p in i.get('people') or [] if p.get('kind') != 'extra']
    extra = [p for p in i.get('people') or [] if p.get('kind') == 'extra']
    side = (people[0].get('side') if people else None) or ''
    away = {'left': 'right', 'right': 'left'}.get(side)
    L = [f'{str(i["story"]["what"]).strip().rstrip(".")}.', f'Behind it: {str(i["behind"]["place"]).strip().rstrip(".")}, like the place in the reference picture.'
         if i['behind'].get('guide') else f'Behind it: {str(i["behind"]["place"]).strip().rstrip(".")}.']
    if away:
        L.append(f'All of it is in the {away} half of the picture. The {side} third of the picture is empty: only {i["behind"].get("empty") or "open sky and far background"}.')
    L += [f'{p["who"]}: {p["pose"]}.' for p in extra]
    L.append(_light(i))
    L.append(look_of(i, d))
    if story_read(i):
        L.append('Every sign, bill or paper is blank, with nothing written on it.')
    L.append(('No other people, ' if extra else 'No people, ') + 'no text, no logo.')
    text = ' '.join(L)
    return text[0].upper() + text[1:]


def story_read(i):
    return (i.get('story') or {}).get('readable')


def _light(i):
    side = {'left': 'from the left', 'right': 'from the right', 'above': 'from above', 'below': 'from below', 'behind': 'from behind',
            'front': 'from the front'}[i['light']['from']]
    return f'The light: {i["light"]["colour"].strip().rstrip(".")}, {side}.'


def standin_words(i, p, d):
    """The same scene with a body for this person; his real head goes on afterwards, so the drawn one must face the same way."""
    side = {'left': 'on the left', 'right': 'on the right', 'middle': 'in the middle'}.get(p.get('side'), 'on the left')
    head = p.get('looks') or 'the head turned and tilted exactly as in the second picture'
    big = 'small' if (p.get('head') or 0.45) < 0.25 else 'large in the foreground'
    return (f'Add the person from the second picture {big} {side}, {p.get("frame") or "from the chest up"}, {head}, {p["pose"].strip().rstrip(".")}, '
            f'the face fully visible with nothing in front of it, the same clothes{" and the same expression" if p.get("feeling") != "calm" else ""}. {_light(i)} '
            f'It falls on the face and on the clothes. Keep the first picture as it is: {str(i["story"]["what"]).strip().rstrip(".")}. The same look for everything. No text.')


def _q(p):
    return f'"{Path(p).as_posix()}"'


def steps(i, d, folder):
    """The commands for one idea, in the order that keeps faces whole: the head first, then the scene, the join last."""
    v, run = i.get('version', 'idea'), 'python run.py '
    f = lambda name: _q(folder / 'pictures' / name)
    L = [f'# {v}: {i["idea"]}', '# One after the other; LOOK at every picture before the next step. Heavy steps never at the same time.', '']
    guide = i['behind'].get('guide')
    L += [f'{run}scene {_q(folder / f"{v}-scene.txt")} {f(f"{v}-scene.png")}' + (f' --ref {_q(folder / guide)}' if guide else ''),
          '# is it the event, and the place? If not: another --seed, or other words in the .txt', '']
    at, game = f'{v}-scene.png', d.get('game')
    for p in i.get('people') or []:
        who = _short(p.get('who') or 'person')
        if p.get('kind') == 'game':
            name = f'{v}-{who}'
            L += [f'{run}feel {p["feeling"]} {f(name + ".png")} --game "{game}" --who "{p["who"]}"',
                  '# it took a REAL picture as it is? Then the surer way: lay the real figure roughly into the scene first and set it back with --twin'
                  ' (docs/usage.md, "The surer way")',
                  f'{run}lift {f(name + "-head.png")} {f(name + "-big.png")} --game "{game}" --who "{p["who"]}"',
                  f'{run}cut {f(name + "-big.png")}',
                  f'{run}scene {_q(folder / f"{name}.txt")} {f(name + "-body.png")} --edit --ref {f(at)} --ref {f(name + "-head.png")}',
                  '# does the drawn head face as the real one does, and is nothing in front of the face? If not: another --seed',
                  f'{run}lift {f(name + "-body.png")} {f(name + "-body-big.png")} --scene --times 2',
                  f'{run}headset {f(name + "-body-big.png")} {f(name + "-big.png")} {f(name + "-big-cut.png")} {f(name + "-set.png")} --grow 1.0',
                  '# "turned about 9 degrees more": feel again with the --turn it names, then lift, cut and headset once more', '']
            at = f'{name}-set.png'
        elif p.get('kind') in ('film', 'owner'):
            L += [f'# {p["who"]}: the real picture as it is, never moved, never drawn. Laid in by the recipe ("person" for the owner, "picture" for a still)',
                  f'{run}cut {_q(folder / p["picture"])}', '']
    L += [f'# the recipe {v}.json: {Path(at).name} as a "picture" layer over the whole frame, then the words'
          + (f' {i["words"]} {i.get("words_at")}' if i.get('words') else ' (none)'),
          f'{run}build {_q(folder / f"{v}.json")}']
    for p in i.get('people') or []:
        if p.get('kind') == 'game':
            L.append(f'{run}gate "{p["who"]}" {_q(folder / f"thumbnail-{v}.jpg")} --game "{game}" --source {f(f"{v}-{_short(p["who"])}-head.png")}')
    return '\n'.join(L) + '\n'


def _short(name):
    return re.sub(r'[^a-z0-9]+', '-', str(name).lower()).strip('-') or 'person'


def load(folder):
    try:
        return json.loads((Path(folder) / FILE).read_text(encoding='utf-8'))
    except OSError:
        return None
    except ValueError as e:
        raise SystemExit(f'{Path(folder) / FILE} cannot be read: {e}')


def idea(folder, say=print):
    """Checks ideas.json; when nothing is missing, writes the words and the steps of each idea beside it."""
    folder = Path(folder)
    folder = folder.parent if folder.is_file() else folder                 # the page itself may be named too
    d = load(folder)
    if d is None:
        folder.mkdir(parents=True, exist_ok=True)
        example = folder / 'ideas-example.json'
        example.write_text(json.dumps(EXAMPLE, indent=1, ensure_ascii=False), encoding='utf-8')
        say(f'There is no {FILE} in {folder} yet. {example.name} shows what it holds; the versions wanted: {", ".join(versions())}.')
        return 1
    found = problems(d, folder)
    for v, must, text in found:
        say(f'{"FIX " if must else "LOOK"} {v}: {text}')
    if any(m for _, m, _ in found):
        say('Nothing is drawn before every FIX is answered.')
        return 1
    for i in d['ideas']:
        v = i.get('version', 'idea')
        (folder / f'{v}-scene.txt').write_text(scene_words(i, d) + '\n', encoding='utf-8')
        for p in i.get('people') or []:
            if p.get('kind') == 'game':
                (folder / f'{v}-{_short(p["who"])}.txt').write_text(standin_words(i, p, d) + '\n', encoding='utf-8')
        (folder / f'{v}-steps.txt').write_text(steps(i, d, folder), encoding='utf-8')
        say(f'{v}: {i["idea"]}\n  the words for the picture model and the steps: {v}-steps.txt')
    return 0
