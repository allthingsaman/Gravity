"""What the video is about, from the folder EditKaro left for it (read only; nothing there is changed).
EditKaro already understood the video while editing: what it is, its mood, its main point, its best lines, every film
and character in it, and the title it wrote. Gravity reads that, so nobody has to explain the video again.
Writes about-the-video.md into the video's thumbnail folder and prints it."""
import json
from pathlib import Path


def _load(p):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


def text_of(project):
    """What the video is about, as text (nothing is printed or saved)."""
    project = Path(project)
    pj = _load(project / 'project.json')
    if pj is None:
        raise SystemExit(f'{project} is not a video folder made by EditKaro (no project.json). '
                         'For any other video: tell Claude the title, what the video is about and its main point.')
    reader = _load(project / 'read' / 'reader.json') or {}
    brief = _load(project / 'brief.json') or {}
    post = _load(project / 'final' / 'post-texts.json') or {}
    v = reader.get('video') or {}
    L = [f'# About the video: {pj.get("video_name") or pj.get("title") or project.name}', '']
    title = ((post.get('youtube') or {}).get('title')) or ''
    L += [f'- **The title (from the posting texts):** {title or "not written yet: ask for the exact title before choosing words"}']
    film = pj.get('film') or {}
    if film.get('title'):
        L += [f'- **The film or show:** {film["title"]}' + (f' ({film["year"]})' if film.get('year') else '')]
    L += [f'- **Kind of video:** {pj.get("genre") or "?"}; {pj.get("language") or "?"}; {round((pj.get("duration") or 0) / 60)} minutes']
    for key, label in (('about', 'What it is'), ('main_point', 'The main point'), ('mood', 'Mood'), ('tone', 'Tone'), ('audience', 'For whom')):
        if v.get(key):
            L += [f'- **{label}:** {v[key]}']
    if brief.get('understood'):
        L += [f'- **As understood before the edit:** {brief["understood"] if isinstance(brief["understood"], str) else json.dumps(brief["understood"], ensure_ascii=False)[:600]}']
    if reader.get('hooks'):
        L += ['', '## The strongest lines (ideas for the words: say what the title does not)']
        L += [f'- {h.get("why")}' for h in reader['hooks']]
    subjects = reader.get('subjects') or []
    if subjects:
        L += ['', '## Who and what is in it (most moments first; real pictures: `python run.py stills`)']
        for s in sorted(subjects, key=lambda s: -len(s.get('moments') or []))[:14]:
            L += [f'- **{s.get("name")}** ({s.get("kind")}' + (f', {s["actor"]}' if s.get('actor') else '') + f'): {len(s.get("moments") or [])} moments']
        if len(subjects) > 14:
            L += [f'- and {len(subjects) - 14} more, each named once or twice']
    if reader.get('notes'):
        L += ['', '## Notes from the reading', str(reader['notes'])[:900]]
    has_faces = (project / 'read' / 'face-hands.json').exists()
    L += ['', '## His face', ('EditKaro measured his feelings in this video: `python run.py faces "' + str(project) + '"` makes the frames.')
          if has_faces else 'No reading of his face in this folder: use the face bank.']
    return '\n'.join(L) + '\n'


def about(project, out=None):
    project, text = Path(project), text_of(project)
    out = Path(out) if out else project / 'final' / 'thumbnail' / 'about-the-video.md'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding='utf-8')
    print(text)
    print(f'(saved: {out})')
    return text
