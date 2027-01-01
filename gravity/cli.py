"""The commands. `python run.py` alone lists them."""
import argparse
import json
import sys
from pathlib import Path

HELP = """Gravity: thumbnails made on your own computer, from real pictures, and the titles and the description that go with them.

  python run.py video <EditKaro project folder>            what the video is about (EditKaro already understood it)
  python run.py faces <EditKaro project folder | folder of photos> [<out folder>]   your face: frames by feeling, to choose
  python run.py faces --game "<game>" "<character>" [--from <picture page>]   official pictures of a game's character, by feeling
  python run.py faces --game "<game>" --place "<place>" [--from <picture page>]   the real place of the game, as a guide for a scene
  python run.py frame <video> <seconds> <out.png>          one frame of a video as a picture
  python run.py stills "<film or show>" <folder> [--show] [--year 2026]   official posters and stills, as sheets
  python run.py stills --get P7 S12 <folder>               download the chosen ones in full size
  python run.py channel <link to a channel's videos page> <folder>   what works there: its thumbnails by views
  python run.py channel <that folder> --designed 2 5 6    which covers on its sheets somebody made: only those stand beside yours (the rest are frames of a clip)
  python run.py trends ["<film or game of the video>"] [<folder>] [--no-gaming]   what India talks about this week, for the trend thumbnail
  python run.py cut <picture> [<out.png>] [--way closer]   cut a person or a thing out of its background (cut first, enlarge after)
  python run.py cut <picture> --ways                       the same picture cut in every way there is, side by side
  python run.py guard <photo or cut-out> ... [--cutout <cut-out>]   may this photo be used? face and hands sharp, the head whole, the hair apart from its ground
  python run.py sharpen <picture> <out.png>                a small picture 4 times bigger and sharp
  python run.py lift <picture> <out.png> [--times 2] [--game "<game>" --who "<character>"] [--scene]
                                                           a small or old picture better, the same face: a game character's head, a drawn scene
  python run.py idea <folder>                              checks ideas.json (the three ideas), then writes the words for the picture model and the steps
  python run.py scene "<words>" | <words.txt> <out.png> [--edit --ref a.jpg --ref b.jpg] [--seed 7] [--size 1280x720]
                                                           a scene no real picture can give (never a real face)
  python run.py blend <picture> <out.png> [--strength 0.25] ["<words>"]   one soft pass so pieces share one light
  python run.py headset <scene> <your photo> <your cut-out> <out.png> [--grow 1.05] [--core <blended> <final>]
                                                           [--no-shirt] [--no-soft] [--no-fingers] [--no-light] [--colour 0.4]   the parts of the clean join (all off = 0.3.0)
  python run.py alike <pictures of the person> -- <picture> ... [--source <the one it was made from>] [--sheet faces.jpg]
                                                           is it still the same person? a number for each picture
  python run.py feel <feeling> <out.png> --game "<game>" --who "<character>"   the feeling the idea needs: a real picture, else a moved one
  python run.py feel <feeling> <out.png> --from <picture> [--turn 10] [--nod -5]   shock, anger, grin, laugh, fear, calm (only turned)
  python run.py gate "<character>" <picture> --game "<game>" | --real <official pictures> [--source <the one it was made from>] [--drawn]
                                                           a known character must be that character: the number, then a blind look
  python run.py gate --look <folder>                       what the blind looks said: passes, or dropped
  python run.py build <recipe.json> [--out <file.jpg>] [--no-words] [--words "ONE" "TWO"] [--anyway]
                                                           the thumbnail from its recipe; a broken face stops it (settings "guards")
  python run.py page <recipe.json | the thumbnail's folder> [--open] | --stop   finish it by hand: move, enlarge, mirror, the words, seen at phone size at once
  python run.py cover [<finished clip | clip folder | edit folder>] [<out folder>] [--clip 2]   a cover for a Short or Reel: what the clip says, its best frames
  python run.py cover <that folder> --take 3 | --wide 3    the chosen frame as the cover (9:16) | the same moment uncut, for a cut-out in a designed one
  python run.py check <thumbnail.jpg> [<another.jpg>] [--title "the video's title"] [--about "two sentences"] [--like movies]
                                                           the checks before you see it; with --about also the critic's job
  python run.py verdict <folder>                           show it, fix it, or hold it back: the critic's mark against settings "min_score"
  python run.py result [<folder> --what "..." --won ...]   the result of YouTube's test: whom to ask about it now, and into the lessons with it
  python run.py texts <EditKaro project folder>            what Claude reads before it writes the titles and the description
  python run.py texts <project or folder> --check          the checks on texts.json, then the page to copy from (texts.html)
  python run.py test                                       Gravity's own tests

Every video gets three thumbnails with three ideas: without your face, with it, and one that rides a trend (settings "versions").
No photos of you yet (settings "face_bank"): three without.
"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ('-h', '--help', 'help'):
        print(HELP)
        return 0
    cmd, rest = argv[0], argv[1:]
    p = argparse.ArgumentParser(prog=f'run.py {cmd}')

    if cmd == 'video':
        p.add_argument('project'); p.add_argument('--out')
        a = p.parse_args(rest)
        from . import video
        video.about(a.project, a.out)
    elif cmd == 'faces':
        p.add_argument('source', nargs='?'); p.add_argument('out', nargs='?'); p.add_argument('--each', type=int, default=3); p.add_argument('--raw')
        p.add_argument('--game'); p.add_argument('--place'); p.add_argument('--from', dest='pages', action='append', default=[])
        p.add_argument('--most', type=int, default=30)
        for word in ('--playing', '--art', '--not-them'):
            p.add_argument(word, type=int, nargs='+', default=[])
        a = p.parse_args(rest)
        if a.game:
            from . import gamefaces
            who = a.place or a.source
            if not who:
                raise SystemExit('Like this: python run.py faces --game "<game>" "<character>" --from <a page with pictures of them>')
            if a.playing or a.art or a.not_them:
                gamefaces.correct(a.game, who, a.playing, a.art, a.not_them)
            else:
                gamefaces.fetch(a.game, who, a.pages, a.most, bool(a.place))
            return 0
        if not a.source:
            raise SystemExit('Like this: python run.py faces "<edit folder or folder of photos>"')
        from . import faces
        src = Path(a.source)
        if (src / 'read' / 'face-hands.json').exists():
            faces.from_project(src, a.out or src / 'final' / 'thumbnail' / 'faces', a.each, a.raw)
        else:
            faces.from_folder(src, a.out)
    elif cmd == 'frame':
        p.add_argument('video'); p.add_argument('seconds', type=float); p.add_argument('out')
        a = p.parse_args(rest)
        from . import faces
        faces.frame(a.video, a.seconds, a.out)
        print(a.out)
    elif cmd == 'stills':
        p.add_argument('--get', action='store_true'); p.add_argument('--show', action='store_true'); p.add_argument('--year')
        p.add_argument('names', nargs='+')
        a = p.parse_args(rest)
        from . import stills
        if a.get:
            stills.get(a.names[:-1], a.names[-1])
        else:
            if len(a.names) != 2:
                raise SystemExit('Like this: python run.py stills "<film or show>" <folder>')
            stills.find(a.names[0], a.names[1], a.show, a.year)
    elif cmd == 'channel':
        p.add_argument('url'); p.add_argument('out', nargs='?'); p.add_argument('--most', type=int, default=36); p.add_argument('--designed', nargs='*')
        a = p.parse_args(rest)
        from . import channel
        if a.designed is not None:
            channel.mark(a.out or a.url, a.designed)
        elif not a.out:
            raise SystemExit('Like this: python run.py channel <link to a channel\'s page> <folder>')
        else:
            channel.fetch(a.url, a.out, a.most)
    elif cmd == 'trends':
        p.add_argument('subject', nargs='?'); p.add_argument('out', nargs='?'); p.add_argument('--no-gaming', action='store_true')
        a = p.parse_args(rest)
        from . import trends
        trends.find(a.subject, a.out, not a.no_gaming)
    elif cmd == 'cut':
        p.add_argument('picture'); p.add_argument('out', nargs='?'); p.add_argument('--ways', action='store_true'); p.add_argument('--way')
        a = p.parse_args(rest)
        from . import cutout
        if a.ways:
            cutout.ways(a.picture, a.out)
        else:
            cutout.cut(a.picture, a.out, a.way)
    elif cmd == 'guard':
        p.add_argument('pictures', nargs='+'); p.add_argument('--cutout')
        a = p.parse_args(rest)
        from . import guards
        return 0 if all(q['how'] != 'stop' for f in a.pictures for q in guards.photo(Path(f), a.cutout)) else 1
    elif cmd == 'sharpen':
        p.add_argument('picture'); p.add_argument('out'); p.add_argument('--real', type=float)
        a = p.parse_args(rest)
        from . import model
        model.sharpen(a.picture, a.out, real=a.real)
    elif cmd == 'lift':
        p.add_argument('picture'); p.add_argument('out'); p.add_argument('--times', type=int, choices=(1, 2, 4)); p.add_argument('--scene', action='store_true')
        p.add_argument('--game'); p.add_argument('--who'); p.add_argument('--real', nargs='+', default=[]); p.add_argument('--game-character', action='store_true')
        a = p.parse_args(rest)
        from . import lift
        return 0 if lift.lift(a.picture, a.out, a.times, a.scene, a.game_character, a.game, a.who, a.real) else 1
    elif cmd in ('scene', 'blend'):
        from . import model
        if cmd == 'scene':
            p.add_argument('words'); p.add_argument('out'); p.add_argument('--edit', action='store_true')
            p.add_argument('--ref', action='append', default=[])
        else:
            p.add_argument('picture'); p.add_argument('out'); p.add_argument('words', nargs='?', default='a sharp, detailed photograph, natural skin, cinematic light')
            p.add_argument('--strength', type=float, default=0.25)
        p.add_argument('--seed', type=int, default=7); p.add_argument('--size', default='1280x720')
        a = p.parse_args(rest)
        size = tuple(int(v) for v in a.size.lower().split('x'))
        if cmd == 'scene':
            if a.ref and not a.edit:
                a.edit = True
            if a.words.endswith('.txt') and Path(a.words).exists():
                a.words = Path(a.words).read_text(encoding='utf-8').strip()
            model.draw(a.words, a.out, 'edit' if a.edit else 'scene', size, a.seed, a.ref)
        else:
            model.draw(a.words, a.out, 'scene', size, a.seed, start=a.picture, strength=a.strength)
    elif cmd == 'headset':
        p.add_argument('scene'); p.add_argument('photo'); p.add_argument('cutout'); p.add_argument('out')
        p.add_argument('--grow', type=float, default=1.05); p.add_argument('--core', nargs=2)
        from . import config
        usual = config.settings().get('headset') or {}
        for name in ('shirt', 'soft', 'fingers', 'light'):
            p.add_argument('--' + name, action=argparse.BooleanOptionalAction, default=usual.get(name, False))
        p.add_argument('--colour', type=float, default=usual.get('colour', 0.75))
        p.add_argument('--twin', action='store_true'); p.add_argument('--whole', action='store_true'); p.add_argument('--at', nargs=2, type=float)
        p.add_argument('--much', type=float, default=1.0); p.add_argument('--tint', type=float, default=0.75)
        a = p.parse_args(rest)
        from . import headset
        if a.twin or a.whole:
            headset.set_twin(a.scene, a.photo, a.cutout, a.out, a.at, a.whole, a.much, a.tint, a.fingers)
            return 0
        headset.set_head(a.scene, a.photo, a.cutout, a.out, a.grow, *(a.core or (None, None)),
                         shirt=a.shirt, soft=a.soft, fingers=a.fingers, colour=a.colour, light=a.light)
    elif cmd == 'alike':
        if '--' not in rest or '-h' in rest or '--help' in rest:
            raise SystemExit('Like this: python run.py alike <real pictures of the person> -- <picture to judge> ... '
                             '[--source <the real picture it was made from>] [--sheet faces.jpg]')
        cut_at = rest.index('--')
        real, after = rest[:cut_at], rest[cut_at + 1:]
        p.add_argument('pictures', nargs='*'); p.add_argument('--source'); p.add_argument('--sheet')
        a, b = p.parse_args(real), p.parse_args(after)
        if not a.pictures or not b.pictures:
            raise SystemExit('Put the real pictures of the person before the --, and the pictures to judge after it.')
        from . import alike
        r = alike.alike(a.pictures, b.pictures, a.source or b.source, a.sheet or b.sheet)
        return 0 if all(x['same'] for x in r['pictures']) else 1
    elif cmd == 'idea':
        p.add_argument('folder')
        from . import ideas
        return ideas.idea(p.parse_args(rest).folder)
    elif cmd == 'feel':
        p.add_argument('feeling'); p.add_argument('out'); p.add_argument('--from', dest='picture'); p.add_argument('--game'); p.add_argument('--who')
        p.add_argument('--turn', type=float, default=0); p.add_argument('--nod', type=float, default=0); p.add_argument('--strength', type=float)
        p.add_argument('--move', action='store_true'); p.add_argument('--real', nargs='+', default=[]); p.add_argument('--cpu', action='store_true')
        p.add_argument('--game-character', action='store_true')
        a = p.parse_args(rest)
        from . import mover
        r = mover.feel(a.feeling, a.out, a.picture, a.game, a.who, a.move, turn=a.turn, nod=a.nod, strength=a.strength,
                       real=a.real, game_character=a.game_character, cpu=a.cpu)
        return 0 if r else 1
    elif cmd == 'gate':
        p.add_argument('who', nargs='?'); p.add_argument('picture', nargs='?'); p.add_argument('--real', nargs='+', default=[])
        p.add_argument('--source'); p.add_argument('--drawn', action='store_true'); p.add_argument('--out'); p.add_argument('--look'); p.add_argument('--game')
        a = p.parse_args(rest)
        from . import gate
        if a.game and a.who:
            from . import gamefaces
            a.real = a.real + gamefaces.guides(a.game, a.who)
        if a.look:
            return 0 if all(r['passes'] for r in gate.looks(a.look)) else 1
        if not a.who or not a.picture or not (a.real or a.source):
            raise SystemExit('Like this: python run.py gate "<character>" <picture> --real <official pictures> '
                             '[--source <the one it was made from>] [--drawn]')
        return 0 if gate.gate(a.who, a.picture, a.real, a.source, a.drawn, a.out)['by_number'] else 1
    elif cmd == 'build':
        p.add_argument('recipe'); p.add_argument('--out'); p.add_argument('--no-words', action='store_true')
        p.add_argument('--words', nargs='+'); p.add_argument('--anyway', action='store_true')
        a = p.parse_args(rest)
        from . import compose, guards
        rp = Path(a.recipe)
        recipe = json.loads(rp.read_text(encoding='utf-8'))
        if a.words:
            for w, text in zip(recipe.get('words') or [], a.words):
                w['text'] = text
            recipe['words'] = (recipe.get('words') or [])[:len(a.words)]
        kind = 'cover' if recipe.get('shape') == 'vertical' else 'thumbnail'
        out = Path(a.out) if a.out else rp.with_name(f'{kind}-{rp.stem}.jpg')
        if a.no_words:
            out = out.with_name(out.stem + '-no-words.jpg') if not a.out else out
        img, facts = compose.build(recipe, rp.parent, with_words=not a.no_words, guard=True)
        fine = guards.tell(facts['guards']) or not guards.on() or a.anyway
        old, out = out, out if fine else out.with_name(out.stem + '-stopped' + out.suffix)
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(out, quality=93, subsampling=0)
        out.with_suffix('.facts.json').write_text(json.dumps(facts, indent=1), encoding='utf-8')
        if not fine:
            print(f'STOPPED: a broken face is not a {kind}. {out.name} is only for you to look at; put the lines above right and build again.'
                  + (f' {old.name} is still the one from before.' if old.exists() else '') + ' (The owner wants to see it as it is: --anyway)')
            return 1
        for w in facts['words']:
            if w.get('wanted'):
                print(f'  "{w["text"]}" got smaller to stay in the frame: {w["wanted"]} -> {w["letters"]} dots high (fewer words are larger words)')
        print(f'{out} ({img.size[0]}x{img.size[1]}). Now: python run.py check "{out}"')
    elif cmd == 'page':
        p.add_argument('where', nargs='?'); p.add_argument('--open', action='store_true'); p.add_argument('--stop', action='store_true'); p.add_argument('--like')
        a = p.parse_args(rest)
        from . import page
        if a.stop:
            print('The page is closed.' if page.stop() else 'The page was not open.')
        elif not a.where:
            raise SystemExit('Like this: python run.py page "<the thumbnail\'s folder, or its recipe>"')
        else:
            page.show(a.where, a.like, a.open)
    elif cmd == 'cover':
        p.add_argument('source', nargs='?'); p.add_argument('out', nargs='?'); p.add_argument('--clip', type=int); p.add_argument('--take', type=int); p.add_argument('--wide', type=int)
        p.add_argument('--most', type=int, default=12)
        a = p.parse_args(rest)
        from . import cover
        if (a.take or a.wide) and not a.source:
            raise SystemExit('Like this: python run.py cover "<the cover\'s folder>" --take 3')
        if a.wide:
            cover.wide(a.source, a.wide)
            return 0
        if a.take:
            return main(['build', str(cover.recipe_of(a.source, a.take))])
        if not a.source:
            rows = cover.finished()
            print('The newest finished clips:' if rows else 'No finished clips found: put the folder of your finished clips into settings.local.json ("clips"), or name a video file.')
            for r in rows:
                print(f'  {r["title"] or "(no title)"}\n      {r["video"]}')
            return 0
        cover.start(a.source, a.out, a.clip, a.most)
    elif cmd == 'check':
        p.add_argument('pictures', nargs='+'); p.add_argument('--title'); p.add_argument('--out'); p.add_argument('--like')
        p.add_argument('--about')
        a = p.parse_args(rest)
        from . import check, ideas
        folder = Path(a.pictures[0]).parent
        page = ideas.load(folder) or {}
        if not page and (folder / 'cover.json').exists():
            page = json.loads((folder / 'cover.json').read_text(encoding='utf-8'))
        check.check(a.pictures, a.title or page.get('title'), a.out, a.like, a.about or page.get('about'))
    elif cmd == 'verdict':
        p.add_argument('folder')
        from . import verdict
        r = verdict.judge(p.parse_args(rest).folder)
        return 0 if r and all(v['do'] == 'show' for v in r.values()) else 1
    elif cmd == 'result':
        p.add_argument('folder', nargs='?'); p.add_argument('--what'); p.add_argument('--won'); p.add_argument('--share', type=float, nargs='+', default=[])
        p.add_argument('--says', default=''); p.add_argument('--learned', default='')
        a = p.parse_args(rest)
        from . import results
        if not a.folder:
            results.waiting()
        elif not a.what or not a.won:
            raise SystemExit('Like this: python run.py result "<folder>" --what "a gaming video, no names" --won without-face [--share 41 33 26] [--says "..."]')
        else:
            results.result(a.folder, a.what, a.won, a.share, a.says, a.learned)
    elif cmd == 'texts':
        p.add_argument('project'); p.add_argument('--check', action='store_true')
        a = p.parse_args(rest)
        from . import texts
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')       # titles hold emoji; a Windows window may not know them by itself
        if a.check:
            return texts.check(a.project)
        texts.write_input(a.project)
    elif cmd == 'test':
        import unittest
        root = Path(__file__).resolve().parent.parent
        suite = unittest.defaultTestLoader.discover(str(root / 'tests'), top_level_dir=str(root))
        return 0 if unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful() else 1
    else:
        print(f'There is no command "{cmd}".\n')
        print(HELP)
        return 1
    return 0
