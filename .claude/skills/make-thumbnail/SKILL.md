---
name: make-thumbnail
description: Make YouTube thumbnails for one video with Gravity, start to end. Reads what the video is about (from the folder EditKaro left, or from the owner), writes three different ideas (without his face, with his face, one riding a trend in India), finds real pictures (a game's official ones, film stills, his own face), gives a game's character the feeling the idea needs, builds the scene, checks that every known face is that face, lets a fresh blind critic mark them, and shows only what reaches 9.5 of 10. Use when the owner says "make a thumbnail for <video>", "thumbnail for my review", "new thumbnail", "change the words on the thumbnail", "the test ended" or gives a verdict on a thumbnail. Also covers for vertical videos: "a cover for this Short", "a cover for this Reel", "covers for my clips".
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

## Step 2: the scene writer (no pictures yet)
Read `knowledge/scene-words.md` first. Write `ideas.json` into the folder (`python run.py idea "<folder>"` leaves an example
when there is none), one entry for each version:
- **the idea** in one short sentence ("the hero sees the bridge break behind him"), why a stranger clicks, and where the video
  shows it (the promise);
- **who** is in it: a game's character, a film's actor, the owner, or somebody nobody knows; what the body does; **the feeling on
  the face**; which side; how large the head is (a third of the height or more for the main one);
- **the one thing that tells the story,** and what must be readable on it (a number, a sign: code lays it on, the model draws it blank);
- **what is behind,** with the place's real picture as guide; **the light:** its side and its colour (a soft light is easier);
- **the words** (4 at most, not the title's) and where they go; the layout from `knowledge/layouts.md`.

The versions are **three different ideas**: (1) without his face, (2) with his face, (3) the trend one: something everyone in India
is using right now (a meme, a format, a phrase), fitted honestly to this video. Read `knowledge/what-works-india.md` for his kind of
video, and look for the trend fresh every time (`knowledge/trends.md`): a trend is over in days.
- **No photos of his in the face bank yet: three without his face** (never a frame of a video instead: those were soft and calm).
- Nothing trending fits honestly: say so, and make the third one an experiment: the strongest other idea. A forced meme is worse than none.
- What works for this kind of video now: `python run.py channel "<a channel's videos page>" <folder>` shows a
  channel's thumbnails by views (he names channels he admires; their sheets are also the neighbours in the check).
- `python run.py idea "<folder>"` until it has nothing to FIX. It then writes the words for the picture model and
  `<version>-steps.txt`: every command of the next two steps, in the order that keeps faces whole.
- Tell him the ideas in a few lines and go on (he can stop you). Ask only when you cannot find what an idea needs.

## Step 3: gather real pictures
- **A game's character:** `python run.py faces --game "<game>" "<character>"` (add `--from <a page with official pictures>` when the
  store page has too few). LOOK at `faces.jpg`: is every one marked "playing" really how the game looks while it is played? Put wrong
  ones right (`--art 3`, `--not-them 7`). The maker's own pictures only: never a frame of his stream, never a fan's drawing.
- **A place of the game:** `python run.py faces --game "<game>" --place "<place>" --from <page>`; copy the best one into `pictures/`.
- **A film or show:** `python run.py stills "<title>" "<folder>/pictures"` (add `--show` for a series). Look at
  `posters.jpg` and `stills.jpg`, choose by number, then `python run.py stills --get P7 S12 "<folder>/pictures"`.
  Choose pictures with a clear face or thing, the feeling the idea needs, enough pixels, and light from a side that fits. Pictures
  with words in them cannot be mirrored. **A real actor stays the real still:** never moved, never drawn, never set on a drawn body.
- **From the video itself** (a thing he shows, never a face): `python run.py frame <video> <seconds> <out.png>`.
- **His face:** only from the face bank (settings `face_bank`): `python run.py faces "<face bank>"`. Look at `faces.jpg`; choose the
  photo whose feeling fits the idea, whose head looks toward the other thing, and that is sharp. His face is used as it is: never moved,
  never drawn.
- **Every photo of a face, before it is used:** `python run.py guard <photo>`. It says when the face or a hand is blurred (a hand that
  waved is the usual one) and how far down the photo goes. STOP: take another photo. He turned a finished thumbnail down for exactly this:
  "my face got cut and blurred".
- **Cut first, enlarge after. Always in this order:** `python run.py cut <the FIRST picture>`, look at the `-see.jpg` (all the hair there?
  nothing of the wall hanging on it?), then `python run.py sharpen <the cut-out>` or `lift`: picture and shape grow together. An enlarged
  or brightened copy that is cut loses dark hair. `cut` says LOOK when a picture was enlarged already, and when a piece of the head is gone:
  then another picture, with something lighter behind the hair. A still that is laid in less than twice its size needs no sharpening at all: its
  own grain and skin are what makes it look real; look at the face at full size (a straight line across a cheek, skin like wax: use the first one). Unsure: `python run.py cut <picture> --ways` shows every way side by side.
- **Only what no real picture can give** (a place, smoke, a prop, a body in a pose): `python run.py scene`.
- Can't find a picture an idea needs? Ask him for it in one line and go on with the other idea meanwhile.
- One heavy job at a time: `cut`, `sharpen`, `scene`, `feel`, `lift` and `blend` never run together.

## Step 4: build (the order in `<version>-steps.txt`; look at every picture before the next step)
- **The feeling:** `feel` takes a real picture that has it. None: it moves the nearest one, tries ten strengths and keeps the
  strongest that is still the same person and does not look like rubber. LOOK at `-tries.jpg`: does it read at phone size? Shock that
  looks pulled: another start picture, or a real one with teeth.
- **A real picture has the feeling already: the surer way** (`docs/usage.md`, "The surer way"). Look through the character's pictures of
  THIS mission or scene first: the right clothes, the right light, often the very face the idea needs. Lay the real figures roughly into the
  scene (a recipe of its own), let the model finish that rough picture, then `headset ... --twin`. No step of it touches the face. The next
  points are for a face that had to be moved.
- **The head better:** `lift` (a small or moved head, the same face). Then `cut` it.
- **The scene:** without people, then the same with a stand-in whose head faces as the real one does. Not right: another `--seed`
  (two or three), then other words. Not after five tries: another idea.
- **The scene larger** (`lift --scene`), **then the head goes on last** (`headset`): it is lit like the body by itself. When it
  says "LOOK: the drawn head is turned ...", do what it names. Look at the jaw, the ears, the hair and the hands at full size. No `blend` over a known face afterwards.
- **A bill, a sign, a number:** the model draws it blank, the `print` layer writes on it.
- **The recipe:** copy the nearest one from `recipes/`, name the pictures, set the places (`docs/recipes.md` explains every key).
  `python run.py build "<folder>/<version>.json"` (about 5 seconds), look, change, build again. Two to four rounds are normal. Keep
  the file's name: the rounds are counted by it.
- **Six starting points:** `face-and-thing`, `two-stills`, `giant-and-tiny`, `half-head`, `grey-but-one`, `strips-one-against-many` (`knowledge/layouts.md` says when each one fits).
  The idea chooses the layout, never the other way round.
- **It must look like one photo.** A new recipe always has `"one_picture": true` (the ones in `recipes/` do): Gravity then takes the coloured speckles out of dark
  stills, gives a person the light of the place behind him, and gives all parts one grain and one black. Still yours to do:
  - **One ground.** Never two sharp photos that fade into each other. The thing above keeps its own picture downwards (`"ground": true`), or one of the two is a
    soft `backdrop`. `build` asks when it sees such a fade.
  - **Air.** 40 dots of background (of 1080) between the words and a head, and no hair over another face. `check` measures both; smaller words or a lower
    head, not a tighter stack.
  - **One colour rules.** `light` is the scene's colour; `"toward_light": 0.3` on a still pulls its sky and cloth towards it. Warm light only on the face.
  - A small lamp or lens spot beside a face: a `light` layer with `"mode": "away"`.
  - No clear light side in the background (the facts say `"strength": 0`): name `light_from`, `side_light`, `edge_light` yourself, all low.
- **The guards (no broken faces)** look at every build. **STOP** = it is not a thumbnail yet: it is saved as `...-stopped.jpg` and the line
  says what to change (a piece of a head missing, a face or a hand blurred, the photo ending before the frame does, a dark face in front of
  something bright). A photo that ends too early is moved lower or made larger, never stretched. **LOOK** = code is not sure: look yourself;
  the critic is asked the same. `--anyway` only when he wants to see it as it is. Never sharpen a blurred face to get past a guard.
- **A head from another picture gets the light of its new place:** its dark side goes into a dark part of the ground, and the neck lies in a soft shadow
  under the chin (`light` layers, mode `shade`). Two faces answer each other: at least one looks at the other.
- **The gate, for every known character:** `python run.py gate "<character>" <thumbnail> --game "<game>" --source <the head it was made
  from>`. The number under the mark: dropped. Over it: a fresh `gravity-face-look` helper gets the path of the `look-....txt` it
  names, and not one word more (no name, no reason); then `python run.py gate --look "<folder>"`. Under 95 of 100: dropped, make
  another. A dropped one is never shown.

## Step 5: check, then the critic
- `python run.py check <all versions>.jpg --title "<the exact title>" --about "<two sentences on what the video is about>" --like movies`
  (or `gaming`: the kind of channels it will stand between; title and sentences come from `ideas.json` by themselves). LOOK at
  `check.jpg`: the phone-size one among the others first. Fix every `LOOK` line or know why it is fine.
- Start a fresh `gravity-critic` helper with the path of `critic-job.txt` and **not one word more**: never the idea, never your
  reasons, never "I fixed the jaw".
- `python run.py verdict "<folder>"` says for each: **show**, **fix** (what, the worst first) or **hold**. He sees it
  from 8.5 on (settings `"min_score"`, his word of 1 Jan 2027); 9.5 stays the goal. Fix, build, gate, check again, a fresh critic: at most 3 rounds (`"max_fix_rounds"`). A round that only
  moves a number is wasted: when the critic names the idea, take another idea.

## Step 6: show him
- **Only what `verdict` says to show,** each with its mark and, under 9.5, what is missing. On hold: no picture, one plain message with the best mark it reached and what is missing. He may
  ask to see it anyway.
- The ones that passed with their full paths, each also built with `--no-words`. For each: the idea in one sentence, the critic's
  mark, and **what is weak**, honestly. Say which one you would pick and why.
- **Always with it: the page where he can change it himself.** Run `python run.py page "<folder>"` (a cover: its folder) and give him the address it prints, with one line:
  "Move things and change the words here; Ctrl+S saves your own version." The address works while this computer is on; later the same command brings it back.
- **A `...-by-hand.json` is his.** Never build over it, never "mend" it by a rule, also when a guard asks something about it: tell him what you see, he decides. When he asks for a
  change after he worked on it, start from his version, not from yours. What he changed is a lesson: say in one line what it was, and offer to keep it.
- Remind him: all of them go into YouTube's test, each with its own title (`python run.py texts "<project>" --check` makes the page
  with the pairs).
- A change he asks for touches only what he points at ("other words": `build ... --words "ONE" "TWO"`).

## A cover for this Short / Reel
A vertical video gets **one** cover (no platform tests two), 9:16, laid out new: never a thumbnail squeezed or cut. Read `knowledge/vertical.md` first.
1. **The clip:** `python run.py cover` lists his newest finished clips (settings `clips`). `python run.py cover "<finished clip | clip folder --clip 2 | edit folder>"`
   writes what the clip says (`about-the-clip.md`) and its best frames (`frames.jpg`) into a folder of its own; nothing is written beside his clips. LOOK at the sheet.
   Beside each frame it says where his eyes look, whether a screen is mirrored in his glasses and whether his mouth is caught in a word, and whether a hand is blurred; the good ones come first.
   Take one with a feeling, eyes to the viewer and clean glasses. None there: run `cover` on the whole recording, or on another recording of the same day; the
   better frame is worth the minutes. Code misses a soft lamp shine on the glasses: look at the frame at full size.
2. **Choose the way:** gaming or news = recipe A (the thing above, words in the middle, he below); a film = recipe B (a real still behind, he in
   front, no words); one character is the whole story = recipe C, the graphic cover (`cover-glow-figure.json`, `cover-glow-words-above.json`): an official picture cut out on
   one colour. What other creators' designed covers look like is counted in `knowledge/vertical.md`. Short of time = the best frame: `cover "<folder>" --take 3`.
   Say which and why in one line.
   **The glow** (`"glow"` on the figure) is his wish, "where it looks good", not on every cover: for ONE figure on a plain or dark ground that would sink into it. Build it with
   and without, look at both at phone size, take it only when it helps. Never around his own face unless he asks, never with a real place behind, never white.
3. **The pictures** as in step 3 above: the game's official ones, a film's real stills, his photos from the face bank. No face bank yet: the best frame of this
   very clip is fine for a cover. For a cut-out take it uncut from the recording: `cover "<folder>" --wide 9`, then `guard`, then `cut`.
4. **Build:** copy one of `recipes/cover-*.json` into the folder, name the pictures, `build`, look, change. The face and the words stay between y 0.22 and 0.78 of the
   height. A line that is too wide gets smaller by itself and says so: fewer words are larger words. The guards hold here too.
5. **Check and critic** as in step 5: `check <cover>.jpg --like gaming --about "<two sentences>"` (the title comes from the clip), a fresh `gravity-critic` with the job's path,
   `verdict`. The same mark: under 8.5 he does not see it; the best frame is then the honest answer, and it goes past the critic as well.
6. **Tell him how it gets there:** in PostKaro at the clip, "Upload image", for YouTube and Facebook. Instagram takes only a frame of the video: name the second of the best one.
   Never promise views: nobody has measured that covers bring any.

## Step 7: learn
- When he gives a verdict: add a row to `knowledge/lessons.md` (what it was, his words, the numbers), in the same turn. The file is
  public: no names, no scene of his.
- **The test's result is asked for once a video.** At the start of a thumbnail job: `python run.py result` (quiet when nothing is
  due). It names whom to ask about; his answer goes in with `python run.py result "<folder>" --what "..." --won <version> --share 41 33 26`.
- A wish of his own ("never ...", "always ...") goes into `CLAUDE.local.md` in his words.
- A lesson that would hold for every video: offer it as a rule for `knowledge/designer-rules.md`, and add it only
  with his yes.
