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
| `build <recipe.json>` | the thumbnail from its recipe (`--no-words`, `--words "ONE" "TWO"`, `--out <file>`) | 5 s |
| `check <a.jpg> <b.jpg> <c.jpg> --title "<title>" --like movies` | the sheet `check.jpg` and the measured facts; `--like` picks the neighbours from reference folders with that word in their name (movies, gaming) | 5 s |
| `test` | Gravity's own tests | seconds |

## The settings
`settings.json` holds the usual values; your own go into `settings.local.json` (private).

| Key | Meaning |
|---|---|
| `size` | the thumbnail's size (2560 x 1440) |
| `font` | the words' font file |
| `versions` | which versions are made for every video: `["without-face", "with-face", "trend"]` |
| `tools` | the paths of the big tools (`docs/installation.md`) |
| `keys_file`, `key_names` | a file with your keys and the names to look for in it |
| `references` | the folder of other channels' thumbnails for the check |
| `face_bank` | the folder of your posed expressions |

## His head in a drawn scene
Only when an idea needs a scene no real picture gives, with you inside it.
1. `scene` with a stand-in person whose head looks the same way as your photo (say so in the words: "a man looking
   straight at the camera").
2. `cut` your photo; `headset <scene> <photo> <cut-out> set.png --grow 1.05`.
3. `blend set.png blended.png` (strength 0.25).
4. `headset <scene> <photo> <cut-out> set.png --core blended.png final.png`: your true eyes, nose and mouth go back.
5. Use `final.png` as a `picture` layer (or a `backdrop` with `"shapes": false`) in a recipe.

What fails: only the inner face pasted, a turned stand-in under a straight photo, anything held in front of the face.
