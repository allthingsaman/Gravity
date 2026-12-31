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
| `frame <video> <seconds> <out.png>` | one frame of a video | 2 s |
| `stills "<film>" "<folder>"` | the film's official posters and stills as two numbered sheets (`--show` for a series, `--year 2026`) | 1 min |
| `stills --get P7 S12 "<folder>"` | downloads poster 7 and still 12 in full size | seconds |
| `channel "<videos page link>" <folder>` | a channel's thumbnails, the most watched first | 1 min |
| `trends "<film or game>" "<folder>"` | what India talks about this week, for the trend thumbnail: memes about the video's own subject in the news, the gaming videos trending on YouTube in India, new memes, the top searches; saved as `trends.md` (`--no-gaming` leaves the gaming list out). It sends only the subject you type | 10 s |
| `cut <picture>` | the person or thing cut out: `<name>-cut.png`, and `<name>-cut-see.jpg` to check the edges | 1 min |
| `sharpen <picture> <out.png>` | 4 times bigger and sharp | 10-60 s |
| `scene "<words>" <out.png>` | a scene from words (`--seed 12` for another try, `--size 1280x720`) | 1 min |
| `scene "<words>" <out.png> --ref a.jpg --ref b.jpg` | a scene that follows one or two given pictures | 1 min |
| `blend <picture> <out.png>` | one soft pass over a finished picture so its pieces share one light (`--strength 0.25`; 0.4 changes faces) | 20 s |
| `headset <scene> <photo> <cut-out> <out.png>` | your real head over the stand-in in a drawn scene | 5 s |
| `alike <real pictures of the person> -- <picture> ...` | is it still the same person? A number for each picture (1 = the same picture), against the lowest number the person's own pictures give among each other, never under 0.75. `--source <picture>`: the real picture it was made from (shown, not counted when there are others). `--sheet faces.jpg`: the faces side by side | 2 s |
| `build <recipe.json>` | the thumbnail from its recipe (`--no-words`, `--words "ONE" "TWO"`, `--out <file>`) | 5 s |
| `check <a.jpg> <b.jpg> <c.jpg> --title "<title>" --like movies` | the sheet `check.jpg` and the measured facts; `--like` picks the neighbours from reference folders with that word in their name (movies, gaming) | 5 s |
| `texts "<edit folder>"` | what Claude reads before it writes the titles and the description: what the video is about, the texts and thumbnails there are, every line of the finished video with its number and its time; saved as `texts-input.md` | 2 s |
| `texts "<edit folder or any folder>" --check` | the checks on `texts.json` (below); when nothing is broken it makes `texts.html`, the page to copy from, and `post-texts.json`, the file EditKaro can take | 2 s |
| `test` | Gravity's own tests | seconds |

## The settings
`settings.json` holds the usual values; your own go into `settings.local.json` (private).

| Key | Meaning |
|---|---|
| `size` | the thumbnail's size (2560 x 1440) |
| `font` | the words' font file |
| `versions` | which versions are made for every video: `["without-face", "with-face", "trend"]` |
| `texts.titles` | how many titles are written for a video: 3, one for each thumbnail; `1` = one title, as before |
| `texts.letters` | `"roman"`: Hindi is written in Roman letters, and the check tells you about Hindi letters; `"any"`: it says nothing |
| `texts.description_language` | `"english"`: the check tells you when the description reads as Hinglish; empty: any language |
| `tools` | the paths of the big tools (`docs/installation.md`) |
| `headset` | the four switches of a cleaner join (below, "His head in a drawn scene"); all off as before |
| `keys_file`, `key_names` | a file with your keys and the names to look for in it |
| `references` | the folder of other channels' thumbnails for the check |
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

## His head in a drawn scene
Only when an idea needs a scene no real picture gives, with you inside it.
1. `scene` with a stand-in person whose head looks the same way as your photo (say so in the words: "a man looking
   straight at the camera").
2. `cut` your photo; `headset <scene> <photo> <cut-out> set.png --grow 1.05`.
3. `blend set.png blended.png` (strength 0.25).
4. `headset <scene> <photo> <cut-out> set.png --core blended.png final.png`: your true eyes, nose and mouth go back.
5. Use `final.png` as a `picture` layer (or a `backdrop` with `"shapes": false`) in a recipe.

A cleaner join, four switches (all off = the picture is the same as before, dot for dot). In the command, or for good in
`settings.local.json` as `"headset": {"shirt": true, "soft": true, "fingers": true, "colour": 0.75}`:

| Switch | What it does | When |
|---|---|---|
| `--shirt` | the photo's own collar and shirt are taken out by their colour | the photo's shirt shows at the jaw |
| `--soft` | the fade at the jaw and at the sides is longer | a line shows at the jaw |
| `--fingers` | drawn fingers on the hair stay in front of it | the stand-in has his hands on his head |
| `--colour 0.4` | less of the drawn face's colour goes onto the real one (0.75 as before) | a small head in strongly coloured light turns blue or grey |

What fails: only the inner face pasted, a turned stand-in under a straight photo, anything held in front of the face.
