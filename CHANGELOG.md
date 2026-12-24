# Changelog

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
