"""The titles and the description of a video. `texts` writes what Claude reads before writing them (texts-input.md); Claude
writes texts.json beside it; `texts --check` looks at that file, and when nothing in it is broken it writes the file EditKaro
takes (post-texts.json) and a page to copy from (texts.html).

MUST: YouTube refuses or ignores it, or it is plainly unfinished. LOOK: a rule of ours, the owner decides. The length of a
title is only shown, and so are capitals in a gaming title."""
import json
import re
from pathlib import Path

from . import config, edit, texts_page, video

TITLE_MAX = 100                                            # YouTube's limits
DESC_MAX = 5000
TAGS_MAX = 500
HASHTAGS_MAX = 60                                          # with more, YouTube ignores all of them
HASHTAGS_FEW = 3                                           # it shows three by the title
SAME = 0.6                                                 # the share of words that makes two texts "the same", as in check.py
LONG_LINE = 40                                             # a line this long is a sentence of its own, not "Music:"
HINGLISH = 0.10                                            # measured: eight English descriptions 0 %, two Hinglish ones 15 % (with a long English
HINGLISH_WORDS = 4                                         # disclaimer in it) and 45 %; a Hindi name or a title in quotes is one to three words
RULES = 'knowledge/packaging-playbook.md'

WORD = re.compile(r'[\w\u0900-\u0963\u0966-\u097F]+')
HINDI_LETTERS = re.compile(r'[\u0900-\u097F]')
HASHTAG = re.compile(r'(?<![\w&/])#(?=\w*[^\W\d_])[\w\u0900-\u0963\u0966-\u097F]+')
_FACE = '[\U0001F000-\U0001F1E5\U0001F200-\U0001F3FA\U0001F400-\U0001FAFF\u2300-\u23FF\u2600-\u27BF\u2B00-\u2BFF]'
_ONE = _FACE + '[\uFE0F\u20E3\U0001F3FB-\U0001F3FF]*'
EMOJI = re.compile(f'[\U0001F1E6-\U0001F1FF]{{2}}|{_ONE}(?:\u200D{_ONE})*')        # a family or a flag is one emoji
LEFTOVERS = [re.compile(r'\[[^\[\]\n]*\b(?:YOUR|INSERT|E-?MAIL|LINK|NAME|TITLE|DATE|NUMBER|URL|HANDLE)\b[^\[\]\n]*\]'),
             re.compile(r'\[(?:your|insert|add|fill in)\b[^\[\]\n]*\]', re.I),
             re.compile(r'(?<![A-Z] )\bTODO\b|\bFIXME\b|\bTBD\b'),                  # "SAB KUCH TODO" is Hindi: break it all
             re.compile(r'\{\{.*?\}\}|lorem ipsum', re.I)]
EPISODE = {'episode', 'ep', 'part', 'chapter', 'bhaag', 'bhag'}
SERIES = EPISODE | {'gameplay', 'walkthrough', 'playthrough', 'live', 'stream', 'full', 'game', 'hindi', 'season', 'series'}

HINDI = set("""aa aaj aap aapka aapke aapki aapko aaya aayi ab abhi accha achha agar aisa aise aisi andar apna apne apni aur baad bahar
bahut batao bata bhai bhi bhar bilkul bina bohot bola bole bolo chahiye chalo dekh dekha dekhna dekhne dekho dekhte dil diya diye dono
dosto ek fir gaya gaye gayi ghar hai hain hamare hamari ho hoga hogi hona hone hoon hota hote hoti hua hue hui hum isko iska iske iski
isme ismein itna itni jaise jaisa jab jao jata jati jo ka kab kabhi kahan kaise kaisa kaisi kar karke karna karne karo karta karte karti
kaun ke khud ki kis kisi kisko kiya kiye ko koi kuch kya kyon kyun kyunki lekin liya liye log magar matlab mein mera mere meri mujhe na
nahi nahin naya ne pata pehle pehli phir poora poori raha rahe rahi saare saari sab sabse saath sakta sakte sakti sirf tak tera tere teri
tha thi thoda thodi tum tumhara usne uska uske uski wahan wala wale wali woh yaar yahan ye yeh""".split())
SMALL = HINDI | set("""a an and are as at be but by did do for from had has have he her hi his how i if in into is it its me my no not of on
or our out par per se she so than that the their them then there they this to up us was we were what when who why will with you your""".split())


def _words(text):
    return WORD.findall(str(text or '').lower())


def _names(subject):
    s = subject if isinstance(subject, list) else [subject]
    return [str(x).strip() for x in s if _words(x)]


def cut_names(text, subject):
    """-> (the words of a text without the names people search for, was one of them there). "GTA 5", "gta5" and "#GTA5" are one."""
    left, found = _words(text), False
    for name in sorted(_names(subject), key=len, reverse=True):
        want, k = ''.join(_words(name)), 0
        while k < len(left):
            n = next((n for n in range(1, len(_words(name)) + 2) if ''.join(left[k:k + n]) == want), 0)
            if n:
                del left[k:k + n]
                found = True
            else:
                k += 1
    return left, found


def _share(a, b):
    """The share of a's words that are in b."""
    return len(a & b) / max(1, len(a))


# ---------------------------------------------------------------- where things are

def _where(target):
    """-> (the EditKaro project or None, the folder with texts.json)."""
    t = Path(target)
    t = t.parent if t.is_file() else t
    for p in (t, *(t.parents[1:2] if t.name == 'thumbnail' else [])):
        if (p / 'project.json').exists():
            return p, p / 'final' / 'thumbnail'
    return None, t


def _wanted():
    s = config.settings()
    return {'titles': 3, 'letters': 'roman', 'description_language': '', **(s.get('texts') or {}), 'versions': s.get('versions') or []}


def words_on(folder, version):
    """The words on the newest thumbnail of a version that has words ([] when there is none yet)."""
    files = [p for p in Path(folder).glob('thumbnail*.facts.json') if version and version in p.name]
    for p in sorted(files, key=lambda p: (p.stat().st_mtime, p.name), reverse=True):
        words = [str(w.get('text') or '') for w in (edit.load(p) or {}).get('words') or []]
        if any(words):
            return words
    return []


def picture_of(folder, version):
    """The newest thumbnail of a version (the one with its words, when there are both), or None."""
    files = [p for p in Path(folder).glob('thumbnail*') if version and version in p.name and p.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp')]
    return max(files, key=lambda p: ('no-words' not in p.name, p.stat().st_mtime, p.name), default=None)


# ---------------------------------------------------------------- what Claude reads before writing

def write_input(project):
    project = Path(project)
    about = video.text_of(project)
    want, folder, old = _wanted(), project / 'final' / 'thumbnail', edit.load(project / 'final' / 'post-texts.json') or {}
    L = [about.rstrip(), '', '## The texts there are already']
    yt = old.get('youtube') or {}
    if yt.get('title'):
        L += [f'- Title: {yt["title"]}'] + [f'- {r.strip()}' for r in str(yt.get('description') or '').splitlines() if r.strip()][:3]
    else:
        L += ['None yet.']
    L += ['', '## The thumbnails and the words on them (a title never says the same)']
    for v in want['versions']:
        words = words_on(folder, v)
        L += [f'- {v}: ' + (' / '.join(words) if words else 'made, no words on it' if picture_of(folder, v) else 'not made yet')]
    L += ['', '## How to write', f'The rules: `{RULES}`. Titles: {want["titles"]}. Letters: {want["letters"]}. '
          f'The description\'s language: {want["description_language"] or "as the video"}. Write `{folder / "texts.json"}` (its shape: docs/usage.md), '
          f'then: python run.py texts "{project}" --check']
    kept = edit.lines(project)
    total = edit.seconds(project)
    L += ['', '## Every line of the finished video (its number, its time in the finished video)']
    L += [f'L{x["n"]} {edit.stamp(x["at"], total)} {x["text"]}' for x in kept] or [edit.NO_TIMES]
    text = '\n'.join(L) + '\n'
    out = folder / 'texts-input.md'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding='utf-8')
    print(text)
    print(f'(saved: {out})')
    return text


# ---------------------------------------------------------------- the checks

class Facts(list):
    """What was found: {'about', 'level' (ok, look, must), 'what', 'value'}."""

    def add(self, about, level, what, value=''):
        self.append({'about': about, 'level': level, 'what': what, 'value': str(value)})

    def ask(self, about, fine, what, good, problem, bad):
        """ok with `what` and its value `good`, or LOOK with the `problem` in plain words and its value `bad`."""
        self.add(about, 'ok' if fine else 'look', what if fine else problem, good if fine else bad)

    def of(self, level):
        return [f for f in self if f['level'] == level]


def before_the_hook(title, subject):
    """"Episode 4: ..." -> 'episode 4'; '' when the number stands at the end, or there is none."""
    left = cut_names(title, subject)[0]
    for k, w in enumerate(left):
        if w in EPISODE and k + 1 < len(left) and left[k + 1].isdigit():
            said, after = f'{w} {left[k + 1]}', left[k + 2:]
        elif re.fullmatch(r'(ep|episode|part|e|s\d+e)\d+', w):
            said, after = w, left[k + 1:]
        else:
            continue
        hook = [[x for x in part if x not in SMALL | SERIES and not x.isdigit()] for part in (left[:k], after)]
        return said if hook[1] and not hook[0] else ''
    return ''


def shouted(title, subject):
    """The words in capitals, without the names people search for and short names (GTA, MCU, DC)."""
    names = {w for n in _names(subject) for w in _words(n)}
    return [w for w in WORD.findall(title) if w.isalpha() and w.isupper() and len(w) > 1 and w.lower() not in names
            and (len(w) > 3 or w.lower() in SMALL)]


def leftovers(data):
    """Every "[YOUR EMAIL]" or "TODO" anywhere in the file."""
    if isinstance(data, dict):
        data = list(data.values())
    if isinstance(data, list):
        return [x for d in data for x in leftovers(d)]
    return [m.group(0) for r in LEFTOVERS for m in r.finditer(data)] if isinstance(data, str) else []


def tags_length(tags):
    """As YouTube counts: the commas between them, and quotation marks around a tag of several words."""
    return sum(len(t) + (2 if ' ' in t else 0) for t in tags) + max(0, len(tags) - 1)


def hinglish(text):
    """The share of common Hindi words in Roman letters (0 for a few of them: a Hindi name in an English text)."""
    words = [w for w in _words(text) if not w.isdigit()]
    n = sum(w in HINDI for w in words)
    return n / len(words) if n >= HINGLISH_WORDS else 0.0


def others(folder):
    """{the video's name: the lines of its description} for the videos beside this one."""
    out, folder = {}, Path(folder).resolve()
    for name in ('final/post-texts.json', 'final/thumbnail/texts.json', 'texts.json'):
        for p in sorted(folder.parent.glob(f'*/{name}')):
            d = p.parents[len(Path(name).parts) - 1]
            if d.resolve() != folder:
                y = (edit.load(p) or {}).get('youtube') or {}
                out.setdefault(d.name, set()).update(' '.join(_words(r)) for r in str(y.get('description') or '').splitlines())
    return out


def _title_facts(f, t, about, data, want, folder, kept):
    title, subject, gaming = t['text'], data['subject'], data['kind'] == 'gaming'
    if not _words(title):
        f.add(about, 'must', 'the title is empty')
        return
    n = len(title)
    f.add(about, 'ok' if n <= TITLE_MAX else 'must', 'length', f'{n} letters' + ('' if n <= TITLE_MAX else f', YouTube takes {TITLE_MAX} at most'))
    if re.search('[<>]', title):
        f.add(about, 'must', 'YouTube refuses < and > in a title')
    if subject:
        f.ask(about, cut_names(title, subject)[1], 'names what people search for', '', 'does not name what people search for', ', '.join(subject))
    if kept is not None:
        at = {x['n']: x for x in kept}
        ns = edit.numbers(t.get('from'))
        for k in ns:
            f.ask(about, k in at, f'the promise comes from L{k}', f'{at[k]["time"]} "{at[k]["text"]}"' if k in at else '',
                  'the promise comes from a line that is not in the finished video', f'L{k}')
        if not ns:
            f.add(about, 'look', 'which line of the video keeps its promise?', '"from" is missing')
    if want['titles'] > 1:
        f.ask(about, t.get('thumbnail') in want['versions'], 'goes with a thumbnail', t.get('thumbnail'), 'which thumbnail does it go with?',
              f'"thumbnail" is {t.get("thumbnail") or "missing"}, it can be: {", ".join(want["versions"])}')
    on = words_on(folder, t.get('thumbnail'))
    if on:
        same = _share(set(_words(' '.join(on))), set(_words(title)))
        value = f'"{" / ".join(on)}", {same:.0%} of these words are in the title'
        f.ask(about, same < SAME, 'says something its thumbnail does not', value, 'repeats the words on its thumbnail', value)
    early = before_the_hook(title, subject)
    if early:
        f.add(about, 'look', 'the number of the episode comes before the hook', f'"{early}", better at the end')
    loud = shouted(title, subject)
    if loud:
        f.add(about, 'ok' if gaming or len(loud) <= 2 else 'look', 'words in capitals', f'{len(loud)} ({", ".join(loud)})' + ('' if gaming or len(loud) <= 2 else ', 2 are enough'))
    faces = EMOJI.findall(title)
    if len(faces) > 2:
        f.add(about, 'look', 'many emoji', f'{len(faces)}, 2 are enough')
    if want['letters'] == 'roman' and HINDI_LETTERS.search(title):
        f.add(about, 'look', 'Hindi letters', 'your setting is Roman letters')


def _description_facts(f, data, want, project, folder, full):
    about, text, subject = 'Description', data['description'], data['subject']
    rows = [r.strip() for r in text.splitlines() if _words(r)]
    if not rows:
        f.add(about, 'look', 'there is no description yet')
    f.add(about, 'ok' if len(full) <= DESC_MAX else 'must', 'length with chapters, hashtags and credits', f'{len(full)} letters' + ('' if len(full) <= DESC_MAX else f', YouTube takes {DESC_MAX} at most'))
    if re.search('[<>]', full):
        f.add(about, 'must', 'YouTube refuses < and > in a description')
    if rows and subject:
        f.ask(about, any(cut_names(r, subject)[1] for r in rows[:2]), 'the first two lines name what people search for', '',
              'the first two lines do not name what people search for', ', '.join(subject))
    mine = [' '.join(_words(r)) for r in rows]
    long = [m for m, r in zip(mine, rows) if len(r) >= LONG_LINE]
    beside = others(project or folder) if rows else {}
    first = [name for name, theirs in beside.items() if mine[0] in theirs]
    most = [name for name, theirs in beside.items() if long and sum(m in theirs for m in long) > len(long) / 2]
    if first or most:
        f.add(about, 'look', 'the first line is the same as in' if first else 'more than half of it is the same as in', ', '.join((first or most)[:3]))
    elif beside:
        f.add(about, 'ok', 'written for this video', f'compared with {len(beside)} beside it')
    if want['letters'] == 'roman' and HINDI_LETTERS.search(text + data['facebook']):
        f.add(about, 'look', 'Hindi letters', 'your setting is Roman letters')
    if want['description_language'] == 'english' and rows:
        share = hinglish(text)
        f.ask(about, share < HINGLISH, 'in English', '', 'reads as Hinglish', f'{share:.0%} Hindi words, your setting is English')


def _tag_facts(f, data, full):
    about = 'Hashtags and tags'
    for h in data['hashtags']:
        if re.search(r'\s', h):
            f.add(about, 'must', 'a hashtag has a space', h)
    everywhere = max((len(HASHTAG.findall(t['text'])) for t in data['titles']), default=0) + len(HASHTAG.findall(full))
    own = len(data['hashtags']) + len(HASHTAG.findall(data['description']))
    if everywhere > HASHTAGS_MAX:
        f.add(about, 'must', 'too many hashtags', f'{everywhere}: over {HASHTAGS_MAX} YouTube ignores all of them')
    else:
        f.ask(about, own <= HASHTAGS_FEW, 'hashtags', own, 'more hashtags than YouTube shows', f'{own}, it shows {HASHTAGS_FEW} by the title')
    n = tags_length(data['tags'])
    f.add(about, 'ok' if n <= TAGS_MAX else 'must', 'the tags together', f'{n} letters' + ('' if n <= TAGS_MAX else f', YouTube takes {TAGS_MAX} at most'))


def _twins(f, data):
    sets = [set(cut_names(t['text'], data['subject'])[0]) - SMALL for t in data['titles']]
    for i, a in enumerate(sets):
        for j in range(i + 1, len(sets)):
            small, big = sorted((a, sets[j]), key=len)
            if small and _share(small, big) >= SAME:
                f.add('Titles', 'look', f'{_letter(i)} and {_letter(j)} are nearly the same', f'both say: {", ".join(sorted(small & big))}')


def _letter(k):
    return chr(65 + k) if k < 26 else str(k + 1)


def read(path, kind=''):
    """texts.json with every part in its place, whatever is missing in it."""
    try:
        raw = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    except ValueError as e:
        raise SystemExit(f'{path} cannot be read, a comma or a quotation mark is wrong: {e}')
    raw = raw if isinstance(raw, dict) else {}
    part = lambda k: raw[k] if isinstance(raw.get(k), dict) else {}
    many = lambda v: [str(x).strip() for x in (v if isinstance(v, list) else [v]) if str(x or '').strip()]
    yt = part('youtube')
    titles = yt.get('titles') or yt.get('title') or []
    titles = [t if isinstance(t, dict) else {'text': t} for t in (titles if isinstance(titles, list) else [titles])]
    return {'raw': raw, 'subject': _names(raw.get('subject') or []), 'kind': str(raw.get('kind') or kind or '').strip().lower(),
            'titles': [{**t, 'text': str(t.get('text') or '').strip()} for t in titles], 'description': str(yt.get('description') or '').strip(),
            'hashtags': [h if h.startswith('#') else '#' + h for h in many(yt.get('hashtags'))], 'tags': many(yt.get('tags')),
            'facebook': str(part('facebook').get('text') or '').strip(), 'chapters': [c for c in raw.get('chapters') or [] if isinstance(c, dict)]}


def check(target):
    """-> 1 with a MUST, else 0 (and then post-texts.json and texts.html are written)."""
    project, folder = _where(target)
    src = folder / 'texts.json'
    if not src.exists():
        raise SystemExit(f'There is no texts.json in {folder}. Claude writes it there first (docs/usage.md shows its shape).')
    want = _wanted()
    data = read(src, (edit.load(project / 'project.json') or {}).get('genre') if project else '')
    kept, rows, wrong, total = None, [], [], 0
    if project and edit.timeline_of(project):
        total = edit.seconds(project)
        kept = [{**x, 'time': edit.stamp(x['at'], total)} for x in edit.lines(project)]
        rows, wrong = edit.chapters(project, data['chapters'], kept)
    body = '\n\n'.join(x for x in (data['description'], ' '.join(data['hashtags'])) if x)
    credit = edit.credits(project) if project else ''
    full = '\n\n'.join(x for x in (body, '\n'.join(f'{c["time"]} {c["title"]}' for c in rows), credit) if x)

    f = Facts()
    if not data['titles']:
        f.add('Titles', 'must', 'there is no title')
    elif want['titles'] > 1 or len(data['titles']) > 1:
        f.ask('Titles', len(data['titles']) >= want['titles'], 'how many', len(data['titles']), 'fewer than your setting', f'{len(data["titles"])} of {want["titles"]}')
    if not data['subject']:
        f.add('Titles', 'look', 'what do people search for?', '"subject" is empty, so the titles cannot be checked for it')
    _twins(f, data)
    for k, t in enumerate(data['titles']):
        _title_facts(f, t, f'Title {_letter(k)}', data, want, folder, kept)
    _description_facts(f, data, want, project, folder, full)
    _tag_facts(f, data, full)
    for x in wrong:
        f.add('Chapters', 'must', 'YouTube would not show the chapters', x)
    if rows and not wrong:
        f.add('Chapters', 'ok', 'times', ', '.join(c['time'] for c in rows))
    for x in dict.fromkeys(leftovers(data['raw'])):
        f.add('Everything', 'must', 'something is left to fill in', x)
    _print(f, data, kept)

    musts, looks = f.of('must'), f.of('look')
    (folder / 'texts-check.json').write_text(json.dumps({'must': len(musts), 'look': len(looks), 'facts': f}, indent=1, ensure_ascii=False), encoding='utf-8')
    if musts:
        print(f'\n{len(musts)} MUST, {len(looks)} LOOK. post-texts.json and texts.html were not written'
              + (' (the ones there are from an earlier check)' if (folder / 'texts.html').exists() else '') + ': put the MUST lines right in texts.json first.')
        return 1
    handover = for_editkaro(data, body, (edit.load(project / 'final' / 'post-texts.json') or {}) if project else {})
    (folder / 'post-texts.json').write_text(json.dumps(handover, indent=1, ensure_ascii=False), encoding='utf-8')
    by = {x['n']: x for x in kept or []}
    pairs = [{'letter': _letter(k), 'title': t['text'], 'thumbnail': t.get('thumbnail') or '', 'picture': picture_of(folder, t.get('thumbnail')),
              'said': [by[n] for n in edit.numbers(t.get('from')) if n in by]} for k, t in enumerate(data['titles'])]
    notes = ['EditKaro adds the music and clip credits when it hands the video over.'] if project and not credit else []
    notes += [edit.NO_TIMES] if kept is None else []
    facebook = '\n\n'.join(x for x in (data['facebook'], credit) if x) if data['facebook'] else ''      # EditKaro adds the credits there too
    texts_page.write(folder / 'texts.html', pairs, full, ' '.join(notes), data['tags'], facebook, looks)
    print(f'\nNo MUST, {len(looks)} LOOK. The page to copy from: {folder / "texts.html"}\nFor EditKaro: {folder / "post-texts.json"}')
    return 0


def _print(f, data, kept):
    names = {f'Title {_letter(k)}': f' ({t.get("thumbnail") or "no thumbnail named"}): {t["text"]}' for k, t in enumerate(data['titles'])}
    if kept is None:
        print(edit.NO_TIMES)
    for about in dict.fromkeys(x['about'] for x in f):
        print(f'\n{about}{names.get(about, "")}')
        for x in f:
            if x['about'] == about:
                print(f'  {dict(ok="ok  ", look="LOOK", must="MUST")[x["level"]]} {x["what"]}' + (f': {x["value"]}' if x['value'] else ''))


def for_editkaro(data, body, old):
    """What EditKaro's `post` takes from final/post-texts.json. It adds the chapter times and the credits itself."""
    out = {'youtube': {'title': data['titles'][0]['text'], 'description': body, 'tags': data['tags'],
                       'titles': [{'text': t['text'], 'thumbnail': t.get('thumbnail') or ''} for t in data['titles']]},
           'facebook': {'text': data['facebook']},
           'chapters': [{'at': ''.join(f'L{n}' for n in edit.numbers(c.get('at'))[:1]), 'title': c.get('title')} for c in data['chapters']]}
    if old.get('teaser'):
        out['teaser'] = old['teaser']
    return out
