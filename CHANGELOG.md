# Changelog

## 0.9.0 (1 Jan 2027): real covers as the measure, and the glow (GR-002, phase 6)

He looked at the covers of other channels beside ours and saw it at once: they were no covers, only frames of their clips.
- **Only covers somebody made stand beside yours,** in `check` and on the page: `channel <folder> --designed 2 5 6` names them by the numbers on the sheets. Nobody named any:
  none is shown, and `check` says so. A frame never stands in. The way back: `"designed_only": false`.
- **99 designed covers were collected and counted** (46 for games, 53 for films, nearly all Indian): where the words stand, how many, how large, how large the face, which ground, how many
  have a light around the figure ([knowledge/vertical.md](knowledge/vertical.md)). The old sentence "the best frame is an honest answer, half of the big channels use nothing else" is
  taken back: it was counted on frames.
- **The glow,** his wish, "where it looks good": `"glow"` on a figure that is cut out, in the ground's colour or one of your own, with its strength and width. And a ground for it:
  a backdrop's `"colour"`, one colour with rays, smoke and dark edges. Two starting points: `cover-glow-figure.json`, `cover-glow-words-above.json`. A slider on the page.
- **Never by itself:** a recipe that does not name it builds as before, dot for dot (held against 22 real recipes, pictures and facts, and by tests). With `"one_picture"`'s light it is
  refused in one sentence; white and grey are refused; `check` mentions it on a thumbnail or around more than one figure. The critic knows that it belongs to a graphic cover and is
  still a fault in front of a real place.
- **Mended after the first three critics** (7.5, 7.5 and 7.2): the glow is softer and wider and has no bright line at the edge any more; `shade` on a coloured ground goes into that colour
  instead of grey; where a figure sinks into the ground (`fade_bottom`) its light goes with it; `check` measures how much room a band between two pictures leaves the heads.

## 0.8.1 (1 Jan 2027): he sees it from 8.5 on

- **`"min_score"` is 8.5** (his word; before: 9.5). 9.5 stays the goal: `verdict` asks for the mark and what is missing beside every picture under it. A "must", a
  picture for another video or an unproved face still keeps it back. The critic is not told the mark for showing. The way back: `"min_score": 9.5`.

## 0.8.0 (1 Jan 2027): finish it by hand (GR-002, phase 5b)

The best pictures got 8 to 8.5 of 10, and he could change nothing himself.
- **`page "<the thumbnail's folder>"`** prints one address: the picture with its pieces. Click a piece, drag it, make it larger, mirror it, lighter or darker, bring it
  forward or back, hide it; type other words, give one word another colour. Beside it, always: phone size between other thumbnails, and a cover's cuts. A key for
  nearly everything (`?` lists them), undo as far as you like, Ctrl+S saves his own version beside the first one, in full size; the guards' findings stand on the page in
  simple words and stop nothing.
- **What he sees is what he gets:** the page has no drawing of its own, every picture on it comes from the builder at a small size. The builder keeps the picture up to
  every layer in memory (`shelf.py`), so a step takes about 0.3 seconds. It listens on this computer only and asks for a fixed key (`page.py`, `hand.py`, `web/page/`).
- **Four layouts:** `giant-and-tiny`, `half-head`, `grey-but-one`, `strips-one-against-many` in `recipes/`, with two new kinds of layer: **`grey`** (everything so far
  loses its colour) and **`strips`** (pictures side by side).
- **Words:** `"KAUN *JEETEGA?*"` = the word between stars takes a second colour (`second`); `fit` also takes a box, `0.44` or `[0.44, 0.3]`, and the dark edge counts.
- **In a recipe:** `"hide": true` on a layer or on words, `"mirror": true` on a person.
- **The sheet of best frames names a blurred hand** ("hand blurred", "hand soft").
- **`check` never puts the judged picture beside itself,** also when it lies among the neighbours at another size.
- A recipe that exists builds as before, dot for dot (held against 13 real recipes, pictures and facts, and by tests).

## 0.7.0 (1 Jan 2027): it looks like one photo (GR-002, phase 5a)

Four real pictures were held back for the same reason: every part was good, but one saw that they came from different cameras.
- **`"one_picture": true` in a recipe** (`one.py`): coloured speckles go out of the shadows of a dark still, before it is laid in; a person gets the light of the place
  behind him (measured: from where, how strong, which colour), darker on the far side and with a weak edge only where the light falls, nothing when the place has
  no clear side; the old room's colour goes from the edge of the hair; and at the end all parts get the same grain and the same black. Only brightness and colour
  change, never a shape. All recipes in `recipes/` have it.
- **`"ground": true` on a picture:** it goes on downwards by itself, softer and darker, like a wet street, so a cover needs no second photo below. `build` asks when a
  sharp picture fades out over another one, and the critic gets the question too.
- **Air is measured** (`air.py`): 40 dots (of 1080) between the words and a head, 30 between a head and another face.
- **The words' shadow** no longer ends in a straight line (its layer was too small). In recipes without `one_picture` it stays as it was.
- **Which frame of him** (`moment.py`): the sheet of best frames says beside each one where the eyes look, whether a screen is mirrored in the glasses and whether the
  mouth is caught in a word, and sorts the better ones first.
- **`"mode": "away"` on a light layer:** a small lamp or lens spot beside a face goes; the grain of the place stays.
- The way back: `"one_picture": false` in the settings. A recipe without the word is built as in 0.6.0, dot for dot (held against eight real recipes and by tests).

## 0.6.0 (1 Jan 2027): covers for Shorts and Reels (GR-002, phase 4)

- **`"shape": "vertical"` in a recipe:** a cover, 9:16, laid out as 1080 x 1920 and saved as 2160 x 3840. Laid out new, never a thumbnail squeezed: a lying picture
  behind it is cut at its sides (`anchor` says which part stays). Sizes go by the shorter side; soft edges, shadows and the guards too (`shape.py`).
- **`cover`:** a finished clip from ClipKaro's folder (setting `"clips"`, only read), an edit, or any video: what the clip says, and its best frames on a numbered sheet, from the
  copy without captions when there is one. `--take 3` = that frame as the cover, `--wide 3` = the same moment uncut from the recording, for a cut-out.
- **Two starting points:** `recipes/cover-thing-words-face.json` (gaming) and `recipes/cover-still-and-face.json` (film).
- **Words:** `"align": "middle"`; a line that would run out of a cover gets smaller, and `build` says so (`"fit"`).
- **The check for a cover:** on a channel's page among others (3:4), in a search (9:16), cut to 4:5 and to a square; it names every cut that takes a word or a
  piece of the face away. No corner rule. The critic has a part "A cover" with one more must (`cropped`). Covers are not asked about in `result`: no platform tests them.
- **`channel` takes a Shorts page:** the covers of a channel's vertical videos, the neighbours in the check.
- `knowledge/vertical.md`: what each platform takes, which part is always seen, what big Hindi channels do, and that nobody has measured that a cover brings views.
- A thumbnail is built as before, dot for dot (tests hold that).

## 0.5.0 (31 Dec 2026): no broken faces (GR-002, phase 3)

"My face got cut and blurred, so I didn't use that": such a thumbnail does not reach him any more.
- **The guards** (`guards.py`, setting `"guards"`): every `build` looks at each face that is laid in: a piece of the head missing (or a piece of
  the room hanging on it), a blurred face, a blurred hand, a photo that ends before the frame does and would be stretched into streaks, a face
  darker than what is behind it. STOP saves it as `...-stopped.jpg` with the line that says what to change; LOOK is a question, and the critic gets
  it too. `--anyway` builds it all the same. `guard <photo>` asks before a photo is used. The marks come from 504 faces, 38 cut-outs and 35 hands
  (`docs/research.md`).
- **A square corner on a head** with a straight edge under it is a question too (`guards.square`): a real head can look as if something of another
  picture hangs on it. It is asked only when the corner is seen in the finished picture.
- **Cut first, enlarge after:** `cut` says when a picture was enlarged already; `sharpen` and `lift` take a cut-out and let the picture and its
  shape grow together. The dark hair that was lost on 28 December stays.
- **Two ways to cut** (`cut <picture> --ways`), and the usual one is now `"cut_way": "auto"`: one look, and a closer look at the head when the guard finds a
  dent; the better one stays. A place for a second set of weights (`cutout_model_2`).
- **`sharpen` keeps a real picture real** (`"sharpen_real": 0.45`): the program left a straight line across a cheek, black shadows and skin like wax;
  the picture's own light, and part of its own grain, go back in.
- **The smoothing leaves hands alone** and is off for a photo that is soft already (`"keep_hands"`).
- **The critic** has two more musts, a cut head and a blurred face, sees every hand large, and answers what code is not sure of. An unanswered
  question or a guard's stop keeps a thumbnail from being shown (`verdict`).
- **One cut needed 18 GB of memory; now 7,** the same cut-out dot for dot. Only one big model runs at a time on the whole computer; a second one waits (`memory.py`).
- One more small model: the hand finder (4 MB, Apache 2.0), fetched by `install.py`.
- The way back: `"guards": false, "keep_hands": false, "cut_way": "once", "sharpen_real": 0` = 0.4.0, dot for dot (tests hold that for the builder).

## After 0.4.0 (31 Dec 2026): what the first real use asked for

- **`headset ... --twin`:** the real figure is laid roughly into the scene first, the model finishes that picture, and the real head goes back over
  its own drawing. The light goes over place by place, the skin gets one tint (a magenta patch of the drawing no longer comes along), the
  join runs where both look the same. `--whole` for a whole figure, `--at 0.8 0.35` to say whose face in a scene with two.
  `--fingers`: drawn hands on his head stay in front. A thin cold line of light on the skin (a nostril, the jaw) goes by itself.
- **`print`, a new layer in a recipe:** letters on a blank paper, sign or board in its own four corners; folds and shade stay on top of the ink.
  `bend` for a bent paper, `fingers` when a thumb lies on it.
- **Two faults mended:** a quite black dot in a drawing (a pupil) no longer spoils the light of `--twin`; the gate measures a head that was cut
  out of a picture or turned upright against that piece, not against the clearest other face in the whole picture.
- **Big letters with a dark edge** have no specks between their bars any more (an E next to a G): the picture behind looked through the gap.
- Everything made before stays the same: both are new words, no old one changed.

## 0.4.0 (31 Dec 2026): the real face with the right feeling, checked before you see it (GR-002, phase 2)

- **The gate** (`gate`, setting `"gate"`): a character everybody knows must be that character. The number (the mean of six looks; for a
  moved or sharpened face the one to its source, for a drawn face the one to the other real pictures), then a blind look at two
  faces without a name (the new `gravity-face-look` helper): under 95 of 100 it is dropped. A likeness sheet for the critic.
  A moved face is never its own witness: the gate goes back to the first real picture.
- **`faces --game "<game>" "<character>"`** and `--place`: the maker's own pictures, kept by game, sorted by feeling and size; drawn art is
  marked and never a guide for a face; the character is told from the others in the picture by the face match. One more
  small model (16 MB, which feeling is on a face), fetched by `install.py`.
- **`feel`:** the feeling the idea needs: a real picture first, else the nearest one moved; ten strengths, the strongest that is still them
  and does not look like rubber. `--turn` and `--nod` turn the head. Needs the optional face mover. Setting `"move_faces"`.
- **`lift`:** a head or a drawn scene 2 or 4 times bigger; only the fine detail is new, and a face that becomes another one is dropped. Needs the
  optional quality lift. Setting `"lift"`.
- **`headset`:** the clean join is the normal way now, and the head is lit like the body (`light`): the side and the colour of the scene's
  light, the same sharpness and grain. Drawn hands lie on the hair with their sleeves, the real jaw goes to its edge, the drawn
  collar lies in front of the neck, and a head that looks another way than the drawn one is said. All parts off: the picture of 0.3.0, dot for dot (tests hold that).
- **`idea`:** three ideas on one page before a picture is made: what is missing is asked for; then the words for the picture model and
  every step in its order. `scene` reads its words from a file too. `knowledge/scene-words.md`: what worked, what never did.
- **The critic** is told what the video is about and says first whether the thumbnail suits it and keeps its promise; he gets every face
  large and the likeness sheets. **`verdict`:** under `"min_score": 9.5` nothing is shown; it is fixed at most `"max_fix_rounds": 3` times,
  then one plain message with the best mark and what is missing.
- **Real people stay real:** every picture remembers where it comes from (`sources.json`). A film's actor and the owner's photo are refused by
  `feel` and `lift`, an actor also by `headset`. A warning before a soft pass over a face that was set in.
- **Three versions, three ideas:** without photos of the owner the one with his face becomes a second one without. **`result`:** the result of
  YouTube's test is asked for once and goes into the lessons.
- The way back: `"gate": false, "min_score": 0, "move_faces": false, "lift": false` and the parts of `"headset"` off.

## After 0.3.0 (31 Dec 2026): the measures of the trial (GR-002, phase 1)

- `alike <real pictures of the person> -- <picture> ...`: is it still the same person? A number from code. The pass mark is the
  lowest number the person's own pictures give among each other, never under 0.75; the picture it was made from is shown,
  not counted (`--source`); `--sheet` puts the faces side by side. One more small model (39 MB, Apache 2.0), fetched by
  `install.py`; settings `"tools"` -> `"face_match"` when it is already somewhere else. It says when the number should not
  decide alone (near the mark; or close to the source and under the mark with the others, as a strong feeling does).
- `headset` has four switches for a cleaner join of a real head and a drawn body: `--shirt` (the photo's own shirt is taken
  out by its colour), `--soft` (longer fades at the jaw and the sides), `--fingers` (drawn fingers stay in front of the
  hair), `--colour 0.4` (less colour change). Settings `"headset"`. All off: the same picture as 0.3.0, dot for dot (a
  test proves it against the old code).
- OpenCV's harmless warnings no longer fill the window.

## 0.3.0 (30 Dec 2026): titles and descriptions

Task GR-001, phase 4. Nothing about the thumbnails' building changed.

- `texts "<edit folder>"`: what Claude reads before writing: what the video is about, the thumbnails with their words, the
  texts there are, and every line of the finished video with its time.
- `texts ... --check`: YouTube's limits (`MUST`) and our rules (`LOOK`, you decide): a title that names no film or game, two
  titles that are nearly the same, words that stand on its own thumbnail already, a promise without a line of the video, first
  lines that don't say what the video is, text copied from another video, a leftover like "[YOUR EMAIL]", chapters. The
  length of a title is only shown.
- It makes `texts.html` (the three pairs, the description, the tags, each with a copy button, and how to put them into
  YouTube's test) and `post-texts.json` in the form EditKaro's `post` takes. EditKaro's own files are never changed.
- Settings `"texts"`: `titles` (3; 1 = one title as before), `letters` ("roman"), `description_language` ("" = not
  checked, "english").
- The `write-titles` skill, the `gravity-title-reader` helper (a stranger's look at the three titles),
  `knowledge/packaging-playbook.md` (the rules, each with where it comes from) and `knowledge/packaging.md` (what YouTube says, 1,926 titles of Hindi channels counted, what the big studies add).
- The owner's face in a gaming thumbnail is the usual choice, not a rule: one of the three is always without it.

## After 0.2.0 (28 Dec 2026): a bright scene

Found while making the first gaming thumbnails (a bright evening sky instead of a dark room). Two new keys;
recipes without them build exactly as before.

- A `picture` layer takes a `cutout` (the file `python run.py cut` made from the same picture): only the
  character's shape is laid in, so a game or film character can stand in a new scene without the still's own
  background around it.
- A `person` layer takes `shadow`: how strong the soft dark shape behind the person is (0.55 as before). On a
  bright sky that shape is a dirty cloud; about 0.10 there.

## 0.2.0 (24 Dec 2026): three thumbnails, and what works in India

The owner's ask: "we cannot depend on what we like, we have to find what the audience likes", and three thumbnails
for every video in YouTube's test.

- **Three versions for every video** (settings `"versions"`): without his face, with his face, and one that rides a
  trend of the moment in India. Three different ideas, never one layout with another face in it (the designer's
  rules 27-29, the skill).
- `trends "<film or game>" <folder>`: what India talks about this week, from four public pages without a login
  (memes about the video's own subject in the news of the last 7 days, the gaming videos trending on YouTube in
  India, new memes, the top searches). A list to choose from; `knowledge/trends.md` says when a trend fits a
  thumbnail, six ways to ride it, and the risks.
- `knowledge/what-works-india.md`: what the most watched thumbnails of big Hindi film and gaming channels look like
  (their thumbnails looked at as pictures, December 2026), what the studies say and do not say, and what that means
  for a small channel.
- `knowledge/youtube-facts.md` checked again: how the test ends (winner, the same, no result; the first upload
  stays), what stops it, what cannot be tested, the new changing thumbnails; "fewer words is better" corrected (the
  newer, bigger counts do not show it).
- `check --like movies` (or `gaming`): the phone-size neighbours come from the reference folders with that word in
  their name.

## 0.1.0 (24 Dec 2026): the start

The first working version, built from one long night of tests on a film review's thumbnail (task GR-001, phases 2
and 3 in part).

- `build`: a thumbnail from a recipe (`docs/recipes.md`). Layers: `backdrop` (the shapes of a real picture in one
  deep colour, never a flat colour), `picture` (a real still set by one point, edges melted), `person` (a photo and
  its cut-out made to belong: brightness, colour, the scene's light from one side, the background's colour on the
  edges, a soft shadow behind), `light` (a pool of light); one finish over everything; words last (bars and
  outlined letters).
- `check`: a sheet (big, phone size among other channels' thumbnails, grey, tiny) and measured facts (faces,
  brightness, light against dark, the bottom right corner, the words' number and size, words that repeat the title).
- `video`: what the video is about, read from the folder EditKaro left (title, main point, mood, strongest lines,
  who is in it).
- `faces`: his face by feeling from that folder (the sharpest of three frames around each strong moment), or a
  numbered sheet of a folder of photos. `frame`: one frame of a video.
- `stills`: a film's or show's official posters and stills as numbered sheets; `--get` downloads the chosen ones.
- `channel`: a channel's thumbnails, the most watched first, with how many times its usual views each got.
- `cut` (the cut-out model), `sharpen` (4 times bigger), `scene` and `blend` (the picture model on the graphics
  card), `headset` (his real head over a stand-in in a drawn scene).
- The `make-thumbnail` skill, the blind `gravity-critic` helper, the knowledge files (the designer's rules, the
  craft handbook of 186 rules, layouts, YouTube's facts, the lessons).
- Every thumbnail is made twice: with his face and without (settings `"versions"`).
- After the blind critic's first real look (24 Dec): the person's edge light is low by default (0.16; a bright line
  looked like a sticker) and the cut-out's edge is pulled in; the far side of the face gets clearly darker and the
  near side more of the light's colour (`side_shade`, `side_light`); clothes are calmed (video noise); a
  painted-over mic or hand takes the cloth's own colour; the `light` layer can also `lift` shadows and `shade` a part.
- Named Gravity on 24 Dec 2026 (the working name before was ThumbKaro).
