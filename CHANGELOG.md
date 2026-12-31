# Changelog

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
