---
name: make-thumbnail
description: Make YouTube thumbnails for one video with Gravity, start to end. Reads what the video is about (from the folder EditKaro left, or from the owner), thinks of ideas, finds real pictures (official stills, his own face), builds three thumbnails with three different ideas (without his face, with his face, one riding a trend in India) from recipes, checks them at phone size, lets a fresh blind critic look, and shows them with what is weak. Use when the owner says "make a thumbnail for <video>", "thumbnail for my review", "new thumbnail", "change the words on the thumbnail", "the test ended" or gives a verdict on a thumbnail.
---

# Make a thumbnail

You are the designer. The owner is a creator, not a designer: he should not have to explain the craft again. Read
first, every time, before anything else:
1. `knowledge/designer-rules.md` (the rules) and `knowledge/lessons.md` (what went wrong before);
2. `CLAUDE.local.md` if it exists (his wishes come first);
3. when a person is set into a scene: `knowledge/craft-handbook.md`, topics 1 to 5.

Work in the video's thumbnail folder: `<the EditKaro project>/final/thumbnail/` (or a folder he names), with a
subfolder `pictures/` for sources. Nothing of it goes into this repo. Speak to him in simple words.

## Step 1: know the video
- A video edited with EditKaro: `python run.py video "<project folder>"`. It prints the exact title, the main
  point, the mood, the strongest lines and who is in it, and saves `about-the-video.md`.
- Any other video: ask once, in one message: the exact title, what the video is about, its main point or verdict.
- No title yet: write three with the `write-titles` skill first (title and thumbnail are planned as pairs). The words on
  the picture must not repeat their title. Titles there already (`texts.json` in the thumbnail folder): make the three
  thumbnails for those three.

## Step 2: think (no pictures yet)
- Write 3 ideas, each one sentence ("the hero afraid of the villain's eye"), each with: the two things that meet,
  the feeling, the colour that rules, the words (or none) and why a viewer would click.
- Choose the layout for each from `knowledge/layouts.md`.
- Plan the three versions, **three different ideas**: (1) without his face, (2) with his face, (3) the trend one:
  something everyone in India is using right now (a meme, a format, a phrase), fitted honestly to this video.
  Read `knowledge/what-works-india.md` for his kind of video, and look for the trend fresh every time
  (`knowledge/trends.md` says where to look): a trend is over in days.
- If nothing trending fits the video honestly, say so and make the third one the strongest other idea instead. A
  forced meme is worse than none.
- What works for this kind of video now: `python run.py channel "<a channel's videos page>" <folder>` shows a
  channel's thumbnails by views (he names channels he admires; their sheets are also the neighbours in the check).
- Tell him the ideas in a few lines and go on (he can stop you). Ask only when you cannot find what an idea needs.

## Step 3: gather real pictures
- **A film or show:** `python run.py stills "<title>" "<folder>/pictures"` (add `--show` for a series). Look at
  `posters.jpg` and `stills.jpg`, choose by number, then `python run.py stills --get P7 S12 "<folder>/pictures"`.
  Choose pictures with a clear face or thing, enough pixels, and light from a side that fits. Pictures with words
  in them cannot be mirrored.
- **From the video itself** (a game, a moment he shows): `python run.py frame <video> <seconds> <out.png>`.
- **His face:** from the face bank (settings `face_bank`) when it exists: `python run.py faces "<face bank>"`. Else
  from the video: `python run.py faces "<project folder>"`. Look at `faces.jpg`; choose the frame whose feeling fits
  the idea, whose head looks toward the other thing, and that is sharp. Then `python run.py cut <photo>` and look
  at the `-see.jpg`: hair and edges right?
- **A small picture:** `python run.py sharpen <in> <out.png>` (4 times bigger) before using it large.
- **Only what no real picture can give** (a place, smoke, a prop, a body in a pose): `python run.py scene "<words>"
  <out.png>`. Never a real person or character. His head into a drawn scene: `docs/usage.md`, "His head in a drawn
  scene" (the stand-in must look the same way as his photo).
- Can't find a picture an idea needs? Ask him for it in one line and go on with the other idea meanwhile.
- One heavy job at a time: `cut`, `sharpen`, `scene` and `blend` never run together.

## Step 4: build
- Copy the nearest recipe from `recipes/` into the folder as `with-face.json` and `without-face.json`, name the
  pictures, set the places (`docs/recipes.md` explains every key).
- `python run.py build "<folder>/with-face.json"` (about 5 seconds), look at the result, change, build again.
  Expect two to four rounds per version. Look at the picture every time: numbers alone design nothing.
- The light's colour (`"light"`) is the scene's own; the person's `light_from` is the side of the bright thing.

## Step 5: check, then the critic
- `python run.py check "<without>.jpg" "<with>.jpg" "<trend>.jpg" --title "<the exact title>" --like movies` (or `gaming`: the kind of channels it will stand between), then LOOK at `check.jpg`: the
  phone-size one among the others first. Fix every `LOOK` line or know why it is fine.
- Start a fresh `gravity-critic` helper. Give it only: the title, one or two sentences on what the video is about,
  the paths of `check.jpg` and `check.json`. Never the idea, never your reasons.
- Fix what it calls a must; think about each should. Build and check again. At most 2 rounds with the critic (a
  fresh helper each time); what is still open after that, tell him.

## Step 6: show him
- All three with their full paths, each also built with `--no-words`.
- For each: the idea in one sentence, and **what is weak**, honestly. Say which one you would pick and why.
- Remind him: all three go into YouTube's test, each with its own title (`python run.py texts "<project>" --check` makes
  the page with the pairs); ask him for the result when it ends.
- A change he asks for touches only what he points at ("other words": `build ... --words "ONE" "TWO"`).

## Step 7: learn
- When he gives a verdict, or a test ends: add a row to `knowledge/lessons.md` (what it was, his words, the
  numbers), in the same turn.
- A wish of his own ("never ...", "always ...") goes into `CLAUDE.local.md` in his words.
- A lesson that would hold for every video: offer it as a rule for `knowledge/designer-rules.md`, and add it only
  with his yes.
