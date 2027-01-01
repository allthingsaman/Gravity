# Gravity

This repo makes **YouTube thumbnails** on the owner's own computer, from real pictures: the film's or game's official
stills, the owner's own face, and (only for what no real picture can give) a scene from a picture model that runs on
his graphics card. It also writes the titles and the description. Named Gravity because a good thumbnail pulls
the eye and holds it.

When the owner asks for a thumbnail ("make a thumbnail for <video>", "thumbnail for my review", "a new thumbnail
idea"), **use the `make-thumbnail` skill** (`.claude/skills/make-thumbnail/SKILL.md`) and follow it end to end. When he asks for a
title or a description ("write the titles", "a better title", "I don't like the title"): **the `write-titles` skill**. "A cover for this Short / Reel": the
`make-thumbnail` skill too, its part about covers.

Status: **0.9.0 (1 Jan 2027; GR-002 phases 1 to 6).** Works: reading what the video is about from the folder EditKaro left
(`video`), his face by feeling from that folder (`faces`), official stills of a film or show (`stills`), a channel's
thumbnails by views (`channel`), cut-outs (`cut`), sharpening (`sharpen`), the picture model (`scene`, `blend`), his
real head into a drawn scene (`headset`), the builder (`build`: a thumbnail from a recipe), the checks (`check`),
the blind critic (`gravity-critic`), the trends of the week (`trends`), three titles and a description with their checks and
a page to copy from (`texts`, GR-001 phase 4). Since 0.4.0: the page of ideas before any picture (`idea`), official pictures of a game's
characters and places (`faces --game`), a feeling on a character's real picture (`feel`), better small pictures (`lift`), a head lit like the
body (`headset`), the gate for known faces (`gate`), the critic's mark (`verdict`: shown from 8.5 on, 9.5 is the goal) and the test's result asked for once (`result`). Since 0.5.0:
the guards against broken faces (`guards.py`, in every `build`; `guard` before a photo is used), cut first and enlarge after (`cut`, `sharpen`), one
big model at a time on the whole computer (`memory.py`: always load a big model through it, also in tests). Since 0.6.0: covers for Shorts and Reels
(`cover`, `"shape": "vertical"`; `shape.py` is the one place that knows which shape a picture has: ask it, never write 1280 or 16:9 anywhere else;
`knowledge/vertical.md`; one cover for a clip, never promise views). Since 0.7.0: one picture (`one.py`, `"one_picture": true` in every new recipe: speckles, the light of the
place, one grain; without the word a recipe builds dot for dot as before), `"ground"`, measured air (`air.py`), and which frame of him (`moment.py`). Since 0.8.0: the page to
finish a thumbnail by hand (`page "<folder>"`; `page.py`, `hand.py`, `web/page/`; every picture on it comes from `compose.build` at a small size, never a second way of drawing;
`shelf.py` keeps the layers; ports 8900 to 8909), his version is `<name>-by-hand.json` and no rule ever undoes what is in it, the layers `grey` and `strips`, `*word*`. Since 0.9.0: only
covers somebody made stand beside his (`channel <folder> --designed`, `designed.json`, `"designed_only"`; what they look like is counted in `knowledge/vertical.md`), and the
graphic cover (`glow.py`: a layer's `"glow"`, a backdrop's `"colour"`, `recipes/cover-glow-*.json`, a slider on the page): only when a recipe or he asks, never with
`"one_picture"`'s light, never white, never around his own face by itself. Not
yet: the face bank from his posed clip, the gaming series layout, letters for Hindi words. The plans: tasks GR-001 and GR-002 in Vishwakarma-HQ.

## The owner's standing rules (always)
1. **Research online first.** Before choosing a tool or model, or when a problem forces a choice, look up the
   current best options. Decide, and write down why (`docs/research.md`).
2. **Ask before changing behaviour.** Once something works, a change to what it does needs a short plain-words plan
   first (what changes, why, the way back, the cost). Wait for his yes.
3. **Never run `sudo` yourself.** Give him the exact commands in one block.
4. **Git: commit locally only.** He pushes himself. Never use `gh`, never push, never add an AI co-author line.
5. **Do only what was asked.** No big downloads or long jobs without his go-ahead.
6. **One heavy job at a time** (about 15 GB of memory, a 4 GB graphics card): the picture model, the cut-out model
   and the sharpening program never run together. Use the graphics card wherever a tool can.
7. **Warn, never block** (copyright, a risky picture): he decides.
8. **Simple words** in every doc and message: he is a creator, not a designer and not a programmer.
9. **No other creators', channels' or rival tools' names in this repo.** Comparisons and sources stay in the chat
   and in the private research folder. Tools Gravity actually uses are fine.
10. **Never commit or upload** his photos, his recordings, downloaded stills or finished thumbnails. They live
    outside the repo, in the video's own folder.
11. **Keys are never printed** and never written into a file in the repo (`keys.json` and `settings.local.json` are
    private). His own photos never leave the computer.

## The design rules (always)
Every thumbnail follows `knowledge/designer-rules.md`, after his own wishes in `CLAUDE.local.md`. In short:
- **One idea, one scene, a reason to click.** Read what the video is about and its exact title first; the words on
  the picture never repeat the title.
- **Real people and characters are real pictures,** never drawn by a model. His face is his real face. Only a game's character may be
  moved into a feeling (`feel`), and it passes the gate or it is not shown.
- **It must look like ONE picture:** one light, one colour, a background with depth; never a cut-out on a flat
  colour, never an outline of light all around a person.
- **Every video gets three thumbnails, three different ideas:** one without his face, one with it, and one that
  rides a trend of the moment in India. He puts all three into YouTube's test. What works for the audience
  decides, not what he or Claude likes: follow what is working, and say so when his own taste goes against it
  (he asked for that guidance: his own thumbnails were cluttered with hooks).
- **Judged at phone size among other thumbnails,** then by a fresh blind critic, before he sees it. Under 8.5 it is not shown: one plain
  message with the best mark and what is missing (`verdict`). Say honestly what is weak; never praise your own picture.
- **His verdict and the test's result go into `knowledge/lessons.md`** every time, so the same mistake is not made
  twice. A new rule for everyone needs his yes (rule 2). `python run.py result` at the start of a thumbnail job names whose YouTube test to ask about, each once.

## The rules for titles and descriptions (always)
`knowledge/packaging-playbook.md`, after his own wishes. In short: three titles with three angles, each paired with one
thumbnail whose words it doesn't repeat; each true to a line of the finished video; the strongest words first, the game or
film named; length is free up to 100 letters and gives no warning; no episode number in gaming; the first two lines of the
description say what the video is. His test decides. EditKaro's `final/` is never written: the texts wait in
`final/thumbnail/` in the form EditKaro takes.

## Project rules
- **New work is a task first** in Vishwakarma-HQ, cloned next to this folder (`../Vishwakarma-HQ`, folder
  `Gravity/`, task code GR). Pull it and read its `HOW-WE-WORK.md` first: it wins over these lines. Task and spec,
  his yes, then built in a fresh window opened in this folder. Small fixes and README work need no task.
- Run everything through `python run.py <command>` from the repo root (it uses `.venv`).
- A thumbnail's files live in the video's own folder, outside this repo: for a video edited with EditKaro,
  `<EditKaro output>/<project>/final/thumbnail/` (pictures, recipes, results); for any other video, a folder he
  names. Gravity reads EditKaro's folders and never changes anything in them outside `final/thumbnail/`.
- Gravity stands alone: no code imported from the other repos. Data is shared as files.
- The big tools (the cut-out model, the sharpening program, the picture model, the face mover, the quality lift) are on his D drive; their paths are
  in `settings.local.json`. C has little space: download nothing big to C.
- After changing code: `python run.py test`, and a test for what changed. Record changes in `CHANGELOG.md`.
- Keep the docs (`docs/`) in step with what the code does, in simple words.
- When he asks to add something to his preferences, add a line to `CLAUDE.local.md` in his own words.
