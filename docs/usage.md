# Usage

The usual way: open Claude Code in this folder and say **"make a thumbnail for <video>"**. Claude follows the
`make-thumbnail` skill and runs the commands below. You can run any of them yourself: `python run.py <command>`
(`python run.py` alone lists them).

A thumbnail's files live in the video's own folder: `<the edit's folder>/final/thumbnail/`, with `pictures/` for
the sources. Nothing of yours goes into this repo.

| Command | What it does | Time |
|---|---|---|
| `video "<edit folder>"` | prints what the video is about (title, main point, mood, strongest lines, who is in it) and saves `about-the-video.md` | 1 s |
| `faces "<edit folder>"` | your face by feeling: the strongest moments of each feeling as frames, a numbered sheet `faces.jpg`; `--each 5` for more | 1 min |
| `faces "<folder of photos>"` | a numbered sheet of the photos with what was measured (size, sharpness, which way you look) | seconds |
| `faces --game "<game>" "<character>"` | the maker's own pictures of a game's character: the store page's screenshots, and any page you name (`--from <link>`, several; they are remembered). Kept by game, sorted by feeling and size on `faces.jpg`: green = how the game looks while it is played, red = drawn art, never a guide for a face. Put wrong ones right: `--playing 2 5`, `--art 3`, `--not-them 7`. Slowly, small files, 30 at a time (`--most`) | 1-3 min |
| `faces --game "<game>" --place "<place>" --from <link>` | the real pictures of a place of the game, as a guide for a drawn scene | 1 min |
| `feel <feeling> <out.png> --game "<game>" --who "<character>"` | the feeling your idea needs (`shock`, `anger`, `grin`, `laugh`, `fear`, `calm`): a real picture that has it, else the nearest one moved. Below: "A game character's feeling" | 15 s |
| `lift <picture> <out.png> --game "<game>" --who "<character>"` | a small or old head 2 or 4 times bigger, the same face: only the fine detail is new. `--scene`: a drawn scene, before the heads go in | 20-45 s |
| `idea <folder>` | checks the three ideas in `ideas.json` (what is missing is asked for), then writes the words for the picture model and every step. Below: "The page of ideas" | 1 s |
| `frame <video> <seconds> <out.png>` | one frame of a video | 2 s |
| `stills "<film>" "<folder>"` | the film's official posters and stills as two numbered sheets (`--show` for a series, `--year 2026`) | 1 min |
| `stills --get P7 S12 "<folder>"` | downloads poster 7 and still 12 in full size | seconds |
| `channel "<videos page link>" <folder>` | a channel's thumbnails, the most watched first. A link to its Shorts page (`.../shorts`): the covers of its vertical videos | 1 min |
| `channel <that folder> --designed 2 5 6` | which covers on the sheets somebody made (the numbers on the sheets, or the files' names; `--designed` alone: none). Most covers of Shorts are only a frame of the clip, some with a caption on it: those never stand beside yours | 1 s |
| `trends "<film or game>" "<folder>"` | what India talks about this week, for the trend thumbnail: memes about the video's own subject in the news, the gaming videos trending on YouTube in India, new memes, the top searches; saved as `trends.md` (`--no-gaming` leaves the gaming list out). It sends only the subject you type | 10 s |
| `guard <photo> <photo> ...` | before a photo is used: is the face sharp, does a hand blur, is the head whole, how far down does the photo go? (`--cutout <its cut-out>`) | 2 s |
| `cut <picture>` | the person or thing cut out: `<name>-cut.png`, and `<name>-cut-see.jpg` to check the edges. **Cut first, enlarge after:** give it the first, small picture. It says so when a picture was enlarged already, and when a piece of the head is gone | 30-60 s |
| `cut <picture> --ways` | the same picture cut in every way there is, side by side on pink. `--way once` (or `closer`, `second`) takes one | 1-2 min |
| `sharpen <picture> <out.png>` | 4 times bigger and sharp. A cut-out stays one: the picture and its shape grow together. 45 % of the picture's own skin and grain stays, and all of its light and shade (`--real 0`: the program's smooth picture as it is). A still that is laid in less than twice as big needs no sharpening | 10-60 s |
| `scene "<words>" <out.png>` | a scene from words, or from a `.txt` file with the words (`--seed 12` for another try, `--size 1280x720`) | 1 min |
| `scene "<words>" <out.png> --ref a.jpg --ref b.jpg` | a scene that follows one or two given pictures | 1 min |
| `blend <picture> <out.png>` | one soft pass over a finished picture so its pieces share one light (`--strength 0.25`; 0.4 changes faces) | 20 s |
| `headset <scene> <photo> <cut-out> <out.png>` | a real head over the stand-in in a drawn scene, lit like the body | 10 s |
| `headset ... --twin` | the same when the scene was drawn from a rough picture with the real figure in it: his head goes back exactly over its own drawing. Below: "The surer way" | 5 s |
| `alike <real pictures of the person> -- <picture> ...` | is it still the same person? A number for each picture (1 = the same picture), against the lowest number the person's own pictures give among each other, never under 0.75. `--source <picture>`: the real picture it was made from (shown, not counted when there are others). `--sheet faces.jpg`: the faces side by side | 2 s |
| `gate "<character>" <thumbnail> --game "<game>" --source <the head it was made from>` | a character everybody knows must be that character: the number first, then the question for a blind look. `--drawn` when the face was drawn. `gate --look <folder>`: takes the answers in | 5 s |
| `build <recipe.json>` | the thumbnail from its recipe (`--no-words`, `--words "ONE" "TWO"`, `--out <file>`). A broken face stops it: below, "No broken faces". `--anyway`: build it all the same | 5 s |
| `page "<the thumbnail's folder, or its recipe>"` | the page where you finish a thumbnail by hand: it prints one address to click. `--open` opens the browser too, `--like gaming` picks whose thumbnails stand beside it, `--stop` closes it. Below: "Finish it by hand" | 2 s |
| `cover` | your newest finished clips (setting `clips`) | 1 s |
| `cover "<clip.mp4 or clip folder or edit folder>"` | step one of a cover for a Short or Reel: what the clip says, and its best frames on a numbered sheet (`--clip 2`: which clip of the folder; `--most 6`: fewer frames; a second path: where to). Below: "A cover for a Short or Reel" | 1 min |
| `cover "<a whole recording>" <folder> --most 18` | the same sheet from a recording: more frames to choose from | 4 to 6 min for 4K |
| `cover "<that folder>" --take 3` | frame 3 as the cover, 2160 x 3840 | 10 s |
| `cover "<that folder>" --wide 3` | the same moment uncut, from the recording the clip was made of: for a cut-out | 2 s |
| `check <a.jpg> <b.jpg> <c.jpg> --title "<title>" --like movies` | the sheet `check.jpg` and the measured facts; `--like` picks the neighbours from reference folders with that word in their name (movies, gaming). With `--about "<two sentences on the video>"` (or an `ideas.json`) also the critic's job, `critic-job.txt`, and every face and hand large, `check-faces.jpg` | 5 s |
| `verdict <folder>` | what the critic and the gate said: show it, fix it (what, the worst first), or hold it back | 1 s |
| `result` | whom to ask about YouTube's test today (each video once, after two weeks) | 1 s |
| `result <folder> --what "<kind of video>" --won <version> --share 41 33 26 --says "<words>"` | writes the test's result into `knowledge/lessons.md`. That file is public: no names, no links, not the title | 1 s |
| `texts "<edit folder>"` | what Claude reads before it writes the titles and the description: what the video is about, the texts and thumbnails there are, every line of the finished video with its number and its time; saved as `texts-input.md` | 2 s |
| `texts "<edit folder or any folder>" --check` | the checks on `texts.json` (below); when nothing is broken it makes `texts.html`, the page to copy from, and `post-texts.json`, the file EditKaro can take | 2 s |
| `test` | Gravity's own tests | seconds |

## The settings
`settings.json` holds the usual values; your own go into `settings.local.json` (private).

| Key | Meaning |
|---|---|
| `size` | the thumbnail's size (2560 x 1440) |
| `font` | the words' font file |
| `versions` | which versions are made for every video: `["without-face", "with-face", "trend"]`. While `face_bank` is empty, the one with your face becomes a second one without |
| `gate` | `true`: a known character must pass the number and the blind look before a thumbnail is shown; `false`: as in 0.3.0 |
| `guards` | `true`: a cut head, a blurred face or hand, a stretched photo or a face darker than its ground stops the build and is a "must" for `verdict`. `false`: they are only told |
| `one_picture` | `true`: a recipe that says `"one_picture": true` gets one light, one grain and one black for all its parts ([recipes.md](recipes.md), "One picture"). `false`: off for every recipe. A recipe without the word is always built as before |
| `keep_hands` | `true`: the smoothing of skin and cloth leaves hands alone, and a photo that is soft already gets none. `false`: as in 0.4.0, dot for dot |
| `cut_way` | `"auto"`: one look; the closer look too when the head seems bitten, and the better one stays. `"once"`: as in 0.4.0. `"closer"`, `"second"` (with `tools.cutout_model_2`) |
| `sharpen_real` | how much of a picture's own skin and grain `sharpen` keeps: `0.45`; `0` = as in 0.4.0 |
| `min_score` | the mark a thumbnail needs from the critic before it is shown: `8.5`, with its mark and what is missing beside it (the goal stays 9.5); `0` = everything is shown |
| `max_fix_rounds` | how often it is fixed and looked at again before it is held back: `3` |
| `move_faces` | `false`: `feel` takes only real pictures |
| `lift` | `false`: `lift` is off; `sharpen` enlarges as before |
| `games` | where the games' pictures are kept (empty: Gravity's cache folder) |
| `texts.titles` | how many titles are written for a video: 3, one for each thumbnail; `1` = one title, as before |
| `texts.letters` | `"roman"`: Hindi is written in Roman letters, and the check tells you about Hindi letters; `"any"`: it says nothing |
| `texts.description_language` | `"english"`: the check tells you when the description reads as Hinglish; empty: any language |
| `tools` | the paths of the big tools (`docs/installation.md`) |
| `headset` | the parts of the clean join (below, "A real head in a drawn scene"). They are on since 0.4.0; all `false` and `"colour": 0.75` = the picture of 0.3.0, dot for dot |
| `keys_file`, `key_names` | a file with your keys and the names to look for in it |
| `references` | the folder of other channels' thumbnails and covers for the check |
| `designed_only` | `true`: beside a cover of yours stand only covers somebody made (`channel <folder> --designed`); none named yet = none is shown, and `check` says so. `false`: every collected cover, frames of a clip too |
| `clips` | the folder where ClipKaro puts your finished clips: `cover` lists them. It is only read |
| `covers` | where covers are made, a folder for each clip (empty: Gravity's cache folder) |
| `face_bank` | the folder of your posed expressions |

## Titles and the description
Say **"write the titles for <video>"**. Claude reads `texts-input.md` and writes `texts.json` into the video's
`final/thumbnail/` folder (for a video that was not edited with EditKaro: into the folder you name):

```json
{"subject": ["Lanka Ka Pul", "Ramayan"],
 "kind": "review",
 "youtube": {
   "titles": [{"text": "Paanch Din Mein Samundar Paar | Ramayan", "angle": "moment", "thumbnail": "without-face", "from": "L170"},
              {"text": "Lanka Ka Pul Kaise Bana?", "angle": "search", "thumbnail": "with-face", "from": "L4"},
              {"text": "Kumbhakarna Ko Kaun Jagayega | Ramayan", "angle": "question", "thumbnail": "trend", "from": ["L221", "L223"]}],
   "description": "the text only: no chapters, no hashtags, no credits",
   "hashtags": ["#Ramayan"], "tags": ["ramayan", "lanka ka pul"]},
 "facebook": {"text": "..."},
 "chapters": [{"at": "L4", "title": "Nal has a plan"}]}
```

- `subject`: the names people search for; a title has to say one of them. `kind`: `gaming` allows capitals.
- `from`: the line of the video the title's promise comes from (one or several). The check prints that line beside the
  title, so you can see that the video keeps the promise.
- `chapters`: line numbers. The times in the finished video are worked out, with the opening and every stop counted.

`--check` says **MUST** when YouTube would refuse or ignore something, or when it is unfinished: an empty title or one over
100 letters, `<` or `>`, a description over 5,000 letters with everything in it, more than 60 hashtags or one with a
space, tags over 500 letters together, chapters YouTube would not show, a `[YOUR EMAIL]` left in. Then no page is made.
**LOOK** is a rule of ours and you decide: two titles that say the same, a title that repeats its thumbnail, a promise
without a line, "Episode 4" before the hook, a description copied from another video, and a few more. The length of a
title is only shown.

`texts.html` opens with a double click: the three titles beside their thumbnails, the description with its chapter times,
the tags and the Facebook text, each with a Copy button, and how to test all three in YouTube Studio. `post-texts.json`
is what EditKaro's `post` reads from the `final/` folder; Gravity never puts it there itself.

## Is it still the same person?
`python run.py alike ram-1.png ram-2.png ram-3.png -- my-try.png --source ram-1.png --sheet faces.jpg`

- Give it 3 to 5 real pictures of the person: a clear face, looking more or less at the camera.
- The pass mark comes from those pictures, not from taste: what they give among each other. On the first real test a game
  hero's own official pictures gave 0.77 to 0.82, another character of the game 0.34 to 0.43.
- "Under the mark" means **not proven**, not "another person": a strongly tilted head, dark glasses or a tiny face pull even
  a real picture down to 0.6 or 0.7.
- Two notes tell you when the number should not decide alone: **near the mark** (within 0.03: the same picture, cut a
  little differently, moves that much), and **close to the one it was made from** though under the mark with the others.
  That second one is normal for a strong feeling: real people filmed calm and then shocked, laughing or angry gave 0.62 to
  0.92 with themselves. The verdict stays the same; look at both pictures.
- A pass is not a proof by itself: two of 21 faces the picture model drew (close relatives, not him) got 0.79 and 0.80. Use
  it on a real face that was moved, sharpened or set in; for a drawn face always look at the two side by side as well.
- It measures who it is, nothing else: a face can pass and still look bent, blurred or pasted. Look at it too.

## The page of ideas (`ideas.json`)
Written before any picture is made. `python run.py idea "<folder>"` leaves an example. For each version: the idea in one
sentence, why a stranger clicks, where the video shows it, who is in it with which feeling and which pose, the one thing that
tells the story, what is behind (with the real picture of a game's place as guide), the side and colour of the light, the words
and where they go.

**FIX** has to be answered before anything is drawn: something is missing, more than 4 words, words that are in the title,
words that describe a known face (they draw a stranger), two versions with nearly the same idea. **LOOK** is yours to decide.
Then `<version>-steps.txt` holds every command in its order. Why the words are built as they are:
[knowledge/scene-words.md](../knowledge/scene-words.md).

## A game character's feeling
`python run.py feel shock ram.png --game "Lanka Ka Yudh" --who "Ram"`

1. A real picture that already has the feeling is taken as it is. Always better than anything made.
2. None: the nearest real picture is **moved** (brows, eyes, mouth), never drawn anew. Ten strengths are tried; the strongest one that
   is still the same person by the number and does not stretch like rubber stays. `-tries.jpg` shows all of them with the reason.
3. `ram-head.png` is the head for `lift`, `cut` and `headset`.

- `--turn 12 --nod -5` turns the head as well (at most 20 and 10 degrees); `calm` with `--turn` only turns it.
- `--from <picture>` starts from the picture you choose, for example one with the clothes he wears in this part of the game.
- `--move` moves even when a real picture has the feeling. `--strength 0.8` one strength instead of ten.
- It needs the face mover ([installation.md](installation.md)); without a graphics card add `--cpu` (about 9 s a try).
- **Weak:** the teeth are invented, and no new wrinkles come with the feeling. Fear reads as shock: it needs a hand or the scene.
- **Never for real people.** A film's actor and your own photo are refused: choose a real picture with the feeling.

## No broken faces
Since 0.5.0 code looks at every face that is laid in as it is (your photo, an actor's still, a game's picture), before you see anything.
**STOP**: the build is saved as `thumbnail-<name>-stopped.jpg` and the line says what to do. **LOOK**: code is not sure (a cap, a helmet, long hair,
arms around the head); nothing stops, and the critic is asked the same question.

| Looks at | Stops when | What helps |
|---|---|---|
| the head | its outline has a deep dent (a piece of the hair is gone, or a piece of the room hangs on it), or the top is missing. Hair as dark as its ground, and a square corner with a straight edge under it, are questions | cut the first picture, not an enlarged one; another picture with something lighter behind the hair |
| the face | it is blurred at the size it is seen | another photo. Sharpening does not bring a blurred face back |
| the hands | a hand is blurred: it moved while the photo was taken | another photo, or lay him lower, so that the hand is out of the picture |
| the photo's end | the photo ends before the thumbnail does, and its last row would be pulled into streaks, or a body ends in the air | move him lower or make him larger. It is never stretched |
| the light | a dark face in front of something brighter | a light on the face, or a shade behind it |

`python run.py guard my-photo.jpg` asks the same before a photo is used. Where the marks come from: [research.md](research.md), "The guards' marks".

**Cut first, enlarge after.** A picture that was enlarged or brightened and then cut lost the dark hair on one side; the same picture cut
first and enlarged afterwards keeps it. `cut` warns, and `sharpen` and `lift` take a cut-out and let the picture and its shape grow together.
One cut needs about 7 GB of memory: a second one waits until the first is done.

## Finish it by hand
`python run.py page "<the thumbnail's folder>"` prints one address. Click it. Nobody else can open it: it works only on this computer, and nothing is sent anywhere.
- **Choose a piece:** click it in the picture, or its name under the picture. **Move it:** drag. **Size:** the mouse wheel, or pull a corner.
- **Lighter or darker:** the slider under the picture. **A glow:** the second slider, for a person or thing that was cut out, on a graphic cover (double-click: none); while you hold it the
  frame around the piece goes away. In a picture that should look like one photo it says why not. **Words:** click them and type; click one word to give it another colour; `T+` adds a line.
- **The keys:** arrows move (with Shift more), `+` and `-` the size, `M` mirrors, `H` hides, `[` and `]` one step back or to the front, `Ctrl+Z` / `Ctrl+Y`
  undo and redo, `Ctrl+S` saves, `Esc` lets go. The `?` at the top shows this list.
- **Beside it** you always see it at phone size between other channels' thumbnails; a cover also as it is cut on your page (3:4), in a feed (4:5) and as a square.
- **Small grey lines** say what a designer would mention ("The words touch the head"). They never change anything: it is your picture.
- **Save** makes your own version beside the first one: `<name>-by-hand.json` and `thumbnail-<name>-by-hand.jpg` (a cover: `cover-...`), in full size; the page says
  where. The first version stays as it is. The next time the page opens with yours; "Back to the first version" brings the first one back (and Ctrl+Z yours).
  Saved again on another day, or after the page was closed: the one before is kept as `...-by-hand-1.json`.

The picture on the page comes from the same builder as the saved one, only smaller. Two things you see only in the saved picture: the fine grain, and hair as fine as one dot.
A face can be moved, sized, mirrored, made lighter or darker; it is never bent or redrawn. The light and the shade that lie on a piece go with it when you move it.
In a row of strips you move a photo inside its own strip; `[` and `]` change its place in the row. The row itself stays where the recipe puts it.
After the computer was off: run the command again, the address stays the same. The page closes by itself after 12 hours.

## A cover for a Short or Reel
Say **"a cover for this Short"**, or by hand:
1. `python run.py cover "<finished clip>"`. The frames come from the same clip without its captions when ClipKaro kept it, so no half sentence stands on
   them. Sorted by code: sharp, a strong feeling, open eyes, a large face. Without a face in the clip: the sharpest and most colourful ones.
   Beside each frame it says what weakens it: **eyes aside** or **eyes down**, **glasses mirror** (a bright screen in the glasses), **mid-word** (the mouth is
   open as in a word, without a smile), **hand blurred** (a hand that waved; **hand soft**: look at it). "eyes to us" is the good one. Nothing beside a frame: code could not say. A whole recording works too, and often has a better one.
2. The frame itself: `cover "<folder>" --take 3`. Or a designed one: copy `recipes/cover-thing-words-face.json` (gaming), `recipes/cover-still-and-face.json` (film)
   or a graphic cover, one character on one colour with a soft glow (`recipes/cover-glow-figure.json`, `recipes/cover-glow-words-above.json`),
   into the folder, put the pictures beside it, `python run.py build "<folder>/<name>.json"`: `cover-<name>.jpg`.
3. `python run.py check "<folder>/cover-<name>.jpg" --like gaming`: on a channel's page among others (3:4), in a search (9:16), cut to 4:5 and to a square, in grey,
   tiny. It says when a cut takes a word or a piece of the face away, when a word runs out of the frame, when letters are too small, and how much air there is:
   40 dots (of 1080) between the words and a head, 30 between a head and another face. For a mask it can say 0 although there is room: the face finder expects a chin lower down.
4. PostKaro: "Upload image" at the clip. YouTube and Facebook take it; Instagram takes only a frame of the video.

A cover is laid out new, 1080 x 1920 and saved twice as large; a lying picture behind it is cut at its sides, never squeezed. Nobody has measured
that a cover brings views; it makes your page look good. More: [knowledge/vertical.md](../knowledge/vertical.md).

## The gate, the critic and the mark
1. `gate`: the number to the real picture the face was made from (a drawn face: to the other real pictures). A moved or enlarged head
   is never its own witness: Gravity goes back to the first real picture. Under the mark: dropped.
2. A fresh helper gets two faces side by side, no name and no reason, and says how sure he is that it is one person. Under 95 of
   100: dropped.
3. `check --about`: the critic gets the video's title, two sentences and the sheets, never the maker's reasons. He says first
   whether the thumbnail suits this video and keeps its promise, then gives a mark. 9 = a professional channel would upload it.
4. `verdict`: 8.5 or more and no "must" = it is shown, with its mark and what is missing for 9.5. Else it is fixed and looked at again, at most three times. Then one plain message: the
   best mark, and what is missing. You can always ask to see it.

A strict mark means that some videos end with fewer than three thumbnails, or none, and the message says why.

## A real head in a drawn scene
Only when an idea needs a scene no real picture gives, with you or a game's character inside it. Never for a film's actor: a real
still is laid in as it is.
1. `scene` with a stand-in person whose head looks the same way as your photo (say so in the words: "a man looking
   straight at the camera").
2. `cut` the photo; `headset <scene> <photo> <cut-out> set.png --grow 1.05` (`--grow 1.0` for a game's character: his head is the
   drawn one's size already).
3. Read what it says. "LOOK: the drawn head is turned about 9 degrees more to our left": that shows. A game character's head can
   follow (it gives the numbers for `feel ... --turn`); for your own photo take another `--seed` of the body, or another photo.
4. Look at the jaw, the ears, the hair and the hands at full size, then use `set.png` as a `picture` layer (or a `backdrop` with
   `"shapes": false`) in a recipe.

**The surer way, when a real picture has the feeling already (`--twin`).** The real figure goes in first, roughly, and the model draws
around it:
1. `cut` the character's real picture (a wide crop: head, neck, clothes, no subtitles). Lay it into the scene with a recipe of its own
   (`picture` layers with `cutout`, no words, `"finish"` all 0) and roughly add what is missing (a white sheet for a bill, a line for a
   bat). `build rough.json --out rough.png`.
2. `scene "<words>" drawn.png --edit --ref rough.png`: "make this rough collage into one finished picture; keep both men exactly as they
   are and where they are", then what is new: the hand, the paper, the light.
3. `lift drawn.png drawn-big.png --scene --times 2`, then `headset drawn-big.png <real picture> <its cut-out> set.png --twin`. Two people:
   one after the other, `--at 0.8 0.35` says whose face (parts of the picture).

His head, neck and collar are drawn exactly where the real ones were, so the join runs through cloth that looks the same on both
sides, the light goes over place by place, and the skin gets one colour (a pink patch of the drawing stays behind). `--whole`: the whole
cut-out figure, for one with nothing in front of him. `--much 0.7`: less of the light, `--tint 0.4`: less of its colour (grey hair in
warm light). `--fingers`: hands drawn on his head stay in front of it. A thin cold line of light on a nostril or under the jaw, which
game pictures often have, goes by itself (small, it reads like a ring in the nose).

**A head that lies on its side in the real picture** (somebody falls, climbs, jumps) is turned upright first, the whole figure with it: the
model that measures faces only knows upright ones, and `lift` drops a tilted head although it is the right one. The turned piece (written down in
`sources.json` as `turned upright` or `cropped`) is then what the gate measures against: in the whole picture somebody else may be the clearest face.

**A new pose (hands on the head) in two passes.** The first drawing changes the head too. So: draw it, set the real head back roughly
(`--twin --fingers`), make that picture small again (1280 x 720) and give it to the model as the guide once more, with the words "keep the
man exactly as he is". The second drawing has his own head under the hands; then `lift`, and `--twin --fingers` for good.

The soft pass of 0.3.0 (`blend`, then `headset ... --core`) is still there, but no longer needed, and it draws over the face: not for
your own face or a known one.

The clean join is on by itself since 0.4.0. Its parts, each with its way back in the command (`--no-shirt`) or for good in
`settings.local.json` (`"headset": {"light": false}`). All off = the picture of 0.3.0, dot for dot:

| Part | What it does | What it is for |
|---|---|---|
| `light` | the real head loses its own light and gets the scene's: the side it comes from, how strong, its colour, measured on the drawn face; then the same sharpness and grain as the drawn body. It cannot throw a hard shadow or invent a shine, and it needs a stand-in whose head faces as the real one does. A soft evening light works best | a face lit flat in a sunset |
| `--shirt` | the photo's own collar and shirt are taken out by their colour | the photo's shirt shows at the jaw |
| `--soft` | the real jaw to its edge, the drawn collar in front of the neck, a longer fade at the sides | a line shows at the jaw |
| `--fingers` | drawn hands on the hair, with their sleeves, stay in front of it, and the hair ends behind them | the stand-in has his hands on his head |
| `--colour 0.4` | less of the drawn face's colour goes onto the real one (0.75 as before) | a small head in strongly coloured light turns blue or grey |

What fails: only the inner face pasted, a turned stand-in under a straight photo, anything held in front of the face, and a `blend`
after the head of somebody known is on (it redraws the face; Gravity warns).
