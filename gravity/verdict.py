"""The mark: under `"min_score": 8.5` a thumbnail is not shown to the owner (his word, 1 Jan 2027; before that 9.5). 9.5 stays the GOAL: what is
shown under it comes with its mark and what is missing. The critic is never told the mark for showing, so it has no reason to round up.

`check --about` writes the critic's job: what the video is about, the check sheet, the likeness sheets, never the maker's reasons.
The critic writes critic.json. Then this file says for every thumbnail one of three things:

  show   the critic gives the mark, sees no "must", says it suits the video and keeps its promise, and every known face passed the gate
  fix    not yet, and there are rounds left (`"max_fix_rounds": 3`): what to change, the worst first
  hold   the rounds are used up: one plain message with the best mark and what is missing; the picture only when he asks

`"min_score": 0` shows everything, as before 0.4.0. Nothing here is a taste of code's own: the mark is the critic's, the faces are the gate's."""
import json
import zlib
from pathlib import Path

from . import config, gate, guards, ideas

JOB = 'critic-job.json'
GOAL = 9.5                    # what every thumbnail aims at; settings "min_score" only says from where on he sees it
BAD = {'must': 0, 'should': 1, 'could': 2}
TEXT = """You are the gravity-critic helper: your instructions are in {agent}.

The video's title: {title}
What the video is about: {about}

{kind}Look at:
{files}
{asked}Write your answer to: {answer}
"""


def _load(p, other=None):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return other


def _crc(p):
    return zlib.crc32(Path(p).read_bytes())


COVERS = """This is a cover for a vertical video (9:16), not a thumbnail: read "A cover" in your instructions.

"""


def job(sheet, pictures, title, about, extra=(), asked=(), covers=()):
    """The critic's job beside the check sheet. A review of older pictures is put aside (critic-1.json ...), so it never counts for new
    ones. Returns the path of the text a fresh helper gets, and nothing else."""
    sheet = Path(sheet)
    folder, stem = sheet.parent, sheet.stem
    old = _load(folder / JOB) or {}
    answer = folder / 'critic.json'
    n, files = old.get('round', 0), {Path(p).name: _crc(p) for p in pictures}
    if answer.exists() and (old.get('files') != files or not old):
        n = max(n, 1)
        answer.replace(folder / f'critic-{n}.json')
        n += 1
    n = max(n, 1)
    how = ('every cover big, on a channel\'s page among others (3:4), in a search (9:16), cut to 4:5 and to a square, in grey, tiny; the marks beside the big '
           'one show what each cut keeps') if covers else 'every thumbnail big, at phone size among others, in grey, tiny'
    lines = [f'- {sheet}: {how}', f'- {sheet.with_suffix(".json")}: what code measured']
    lines += [f'- {p}' for p in extra]
    likeness = [r for p in pictures for r in gate.of_picture(p)]
    lines += [f'- {r["sheet"]}: a character everybody knows, the real pictures over the face in {Path(r["picture"]).name}. Is it him or her?' for r in likeness]
    (folder / JOB).write_text(json.dumps({'round': n, 'files': files, 'title': title, 'about': about, 'sheet': stem, **({'covers': list(covers)} if covers else {})}, indent=1, ensure_ascii=False), encoding='utf-8')
    out = folder / 'critic-job.txt'
    out.write_text(TEXT.format(agent=config.ROOT / '.claude' / 'agents' / 'gravity-critic.md', title=title, about=about, kind=COVERS if covers else '', files='\n'.join(lines),
                               asked='Code is not sure about these. Look, and answer each one in "asked":\n' + '\n'.join(f'- {q}' for q in asked) + '\n'
                               if asked else '', answer=answer), encoding='utf-8')
    return out


def missing(t, faces, broken=()):
    """Everything that keeps this thumbnail from being shown, the worst first: (how bad, the sentence, what to do). `broken`: what the
    guards found (a cut head, a blurred face): a stop is a must, a question needs the critic's answer."""
    out = [('must', f'{q["who"]}: {q["what"]}', q['fix']) for q in broken if q['how'] == 'stop']
    for r in faces:
        if r.get('stale'):
            out.append(('must', f'{r["who"]}: {r["stale"]}', 'python run.py gate ...'))
        elif r['passes'] is not True:
            out.append(('must', f'{r["who"]}: {gate.verdict(r)}', 'another real picture of the face, or another feeling' if r['passes'] is False
                        else 'start the blind look, then: gate --look'))
    if t is None:
        return out + [('must', 'the critic has not looked at it', 'start a fresh gravity-critic with critic-job.txt')]
    for key, words in (('suits_video', 'it does not suit this video'), ('keeps_promise', 'it promises something the video does not have')):
        a = t.get(key)
        if isinstance(a, dict) and a.get('yes') is False:
            out.append(('must', f'{words}: {a.get("why", "")}'.rstrip(': '), a.get('fix') or 'another idea'))
        elif a is None:
            out.append(('must', f'the critic did not answer "{key}"', 'ask a fresh one'))
    said = t.get('asked') or []
    for q in broken:
        if q['how'] == 'ask':
            a = next((a for a in said if q['what'] in str(a.get('question', ''))), None)
            if a is None:
                out.append(('must', f'the critic did not answer: {q["who"]}: {q["what"]}', 'ask a fresh one'))
            elif a.get('broken'):
                out.append(('must', f'{q["who"]}: {a.get("why") or q["what"]}', q['fix']))
    out += sorted(((f.get('how_bad', 'should'), f.get('what', ''), f.get('fix', '')) for f in t.get('findings') or []), key=lambda f: BAD.get(f[0], 1))
    return out


def known(folder, name):
    """The gate's answers for one thumbnail; also a known character of ideas.json that never went through it."""
    p = folder / name
    out = [dict(r, stale='the picture changed after the gate: once more' if r.get('crc') not in (None, _crc(p)) else '') for r in gate.of_picture(p)]
    been = {gate.short(r['who']) for r in out}
    for i in (ideas.load(folder) or {}).get('ideas') or []:
        if name == f'thumbnail-{i.get("version")}.jpg':
            out += [{'who': q['who'], 'passes': None, 'stale': 'has not gone through the gate'} for q in i.get('people') or []
                    if q.get('kind') == 'game' and gate.short(q['who']) not in been]
    return out


def judge(folder, say=print):
    """Reads critic.json and the gate's answers. Returns {thumbnail: {'do': 'show' | 'fix' | 'hold' | 'wait', ...}}."""
    folder = Path(folder)
    s, j = config.settings(), _load(folder / JOB)
    least, most = float(s.get('min_score', 8.5)), int(s.get('max_fix_rounds', 3))
    if not j:
        raise SystemExit(f'No critic\'s job in {folder} yet: python run.py check <thumbnails> --title "..." --about "..."')
    critic = _load(folder / 'critic.json')
    if critic is None:
        say(f'The critic has not answered yet. A fresh gravity-critic gets {folder / "critic-job.txt"} and not one word more.')
        return {}
    past = _load(folder / 'rounds.json', {})
    broken = {r['file']: r.get('guards') or [] for r in _load(folder / f'{j.get("sheet", "check")}.json', []) or []} if guards.on() else {}
    seen = {t.get('file'): t for t in critic.get('thumbnails') or []}
    out = {}
    for name, crc in j['files'].items():
        t = seen.get(name)
        if (folder / name).exists() and _crc(folder / name) != crc:
            say(f'{name}: changed since the critic saw it. Check it again (python run.py check ... --about).')
            out[name] = {'do': 'wait'}
            continue
        lacks = missing(t, known(folder, name) if gate.on() else [], broken.get(name, ()))
        score = float((t or {}).get('score') or 0)
        rows = [r for r in past.get(name, []) if r['crc'] != crc] + [{'crc': crc, 'score': score}]        # one row a picture the critic saw
        past[name] = rows
        fixes, best = len(rows) - 1, max(r['score'] for r in rows)
        good = least <= 0 or score >= least and not any(b == 'must' for b, _, _ in lacks)
        do = 'show' if good else 'fix' if fixes < most else 'hold'
        out[name] = {'do': do, 'score': score, 'best': best, 'fix_rounds': fixes, 'missing': lacks}
        if do == 'show':
            say(f'{name}: SHOW it. {score:g} of 10 (the mark is {least:g}).' + (' Still open: ' + '; '.join(w for _, w, _ in lacks[:3]) if lacks else '')
                + (f' Tell him the mark and what is missing for {GOAL:g}.' if 0 < least <= score < GOAL else ''))
        elif do == 'fix':
            say(f'{name}: {score:g} of 10, the mark is {least:g}. Not shown. Fix round {fixes + 1} of {most}:')
            for b, what, fix in lacks[:5] or [('should', 'nothing named: ask the critic what a 9.5 would need', '')]:
                say(f'  {b}: {what}' + (f' -> {fix}' if fix else ''))
        else:
            say(f'{name}: NOT shown. Tell him in one plain message: "The best this one reached is {best:g} of 10 after {fixes} rounds of fixes; '
                f'{least:g} is wanted. What is missing: ' + ('; '.join(w for _, w, _ in lacks[:3]) or 'see critic.json') + '. Do you want to see it anyway?"')
    (folder / 'rounds.json').write_text(json.dumps(past, indent=1), encoding='utf-8')
    if len(out) > 1 and all(r['do'] == 'hold' for r in out.values()):
        say('None reached the mark: ONE message for all of them, no picture.')
    from . import results
    shown = [n for n, r in out.items() if r['do'] == 'show' and n not in (j.get('covers') or [])]        # no platform tests covers
    if shown:
        results.remember(folder, j.get('title', ''), shown)
    return out
