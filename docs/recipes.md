# Recipes: how a thumbnail is written down

A thumbnail in Gravity is a small text file, the **recipe**, beside its pictures. `python run.py build <recipe>`
makes the picture from it, the same every time. To change a thumbnail, change a number or a word in the recipe and
build again (about 5 seconds). Nothing is lost: the recipe is the thumbnail. Prefer the mouse? `python run.py page "<the folder>"` ([usage.md](usage.md), "Finish it by hand").

Places and sizes are **parts of the frame**, from 0 to 1: `"at": [0.27, 0.44]` is 27 % from the left and 44 % from
the top. So a recipe works at any size.

```json
{
  "size": [2560, 1440],
  "one_picture": true,
  "light": [77, 255, 107],
  "layers": [ ... ],
  "words": [ ... ],
  "tilt": 3
}
```

- **size**: the picture's width and height.
- **shape**: `"vertical"` instead of a size: a cover for a Short or Reel, 9:16, 2160 x 3840. Left out: a thumbnail.
- **one_picture**: `true` = the parts get one light, one grain and one black, so they look like one photo (the next chapter). Every new recipe has it.
  A recipe without the word is built exactly as before.
- **light**: the colour of the scene's light (red, green, blue, each 0 to 255). It tints the shadows, the glow, and
  the edge of a person that faces the light.
- **layers**: what the picture is made of, the bottom one first.
- **words**: put on last. Leave it out for no words.
- **tilt**: how much the words lean, in degrees.

## One picture
What gives a made picture away is that its parts come from different cameras. With `"one_picture": true` Gravity takes care of four things by itself, and
`build` leaves in the `.facts.json` what it did:
1. **Speckles:** a dark still that was made brighter shows red, green and blue dots in its shadows. The colour of the dots goes, the light and dark of
   every dot stays. A still without them is not touched.
2. **The light of the place:** Gravity looks at the picture behind a person: is one side clearly brighter, how much, in which colour? Then the side of him that
   faces away gets a little darker and cooler, and the edges that face the light (hair, ear, shoulder) get a weak warm shine that is gone by the middle of the
   head. Never a line all around him. No clear side: nothing is done. A real actor from a real still gets only a gentle darkening.
3. **The edge of the hair:** a bright fringe of his room that hangs on a cut-out takes the hair's own colour.
4. **One finish:** the grain of the main photo is measured, and every smoother part gets what it lacks. Blacks that are deeper than the main photo's are
   lifted a little. Grain is only added, nothing is smoothed away.

One of them off: `"one_picture": {"light": false}` (also `speckles`, `edge`, `finish`). Off for everything: `"one_picture": false` in the settings.
`"place_light": 1.4` on a person makes the light of the place stronger, `0` takes it away.

## The layers
Every layer takes `"hide": true` (left out, but still in the recipe; words too) and `who` (its name in the checks and on the page).

### backdrop: what is behind everything
| key | what it does |
|---|---|
| `picture` | a real picture with soft shapes (smoke, clouds, a room). Left out: a plain dark colour |
| `crop` | the part to use: left, top, right, bottom (0 to 1) |
| `anchor` | only for a cover: which point of the picture stays in the frame, `[0.72, 0.5]`. A lying picture is cut at its sides, never squeezed |
| `shapes` | `true` (the usual): only the light-and-dark shapes are kept, in one deep colour. `false`: the picture as it is (with `blur`, `brightness`) |
| `tone` | the deep colour (red, green, blue, 0 to 1) |
| `level` | how bright (0.20 is dark) |
| `blur`, `strength` | how soft the shapes are, how strong |
| `spot` | a little light behind the main face: `at`, `size`, `floor` (how dark far away), `gain`. `null`: none |
| `colour` | **the ground of a graphic cover:** one colour (red, green, blue, 0 to 255) with depth instead of a picture. With it only the next four keys and `brightness` count |
| ... `at` | where it is brightest: behind the head, `[0.5, 0.36]` |
| ... `rays`, `haze` | soft rays from that point, soft smoke (0.35 each; 0 = none) |
| ... `dark` | how dark the frame's edges are (0.78) |
| ... `seed` | another number = other rays and smoke; the same number always gives the same picture |

### picture: a real still, poster or prop
| key | what it does |
|---|---|
| `picture` | the file, beside the recipe |
| `crop`, `mirror` | the part to use; `true` flips it left to right (never when it has words or a logo in it) |
| `cutout` | the picture's cut-out (`python run.py cut`): only the character's shape is laid in, not the still's own background. For a game or film character who stands in a new scene |
| `width` or `height` | its size as a part of the frame's (1.34 = bigger than the frame: a close-up) |
| `anchor` | one point of the picture (an eye, a face's middle), as parts of the picture |
| `at` | where that point goes in the frame |
| `align` | `"right"` or `"left"`: stick to that edge of the frame instead of using `at`'s first number |
| `ground` | `true`: under the picture's last row it goes on by itself down to the frame's edge, softer and darker, the way a wet street shows what stands above it. For a thing above and him below: **one** place, not two photos that melt into each other. What a `crop` left away under it is used first. `{"dark": 0.6, "soft": 0.02}`: how much light is left at the bottom (0.55), how soft it gets (0.03) |
| `fade_left`, `fade_right`, `fade_top`, `fade_bottom` | melt that edge into what is under it (0.16 = over 16 % of the frame) |
| `brightness`, `contrast`, `saturation` | 1 = as it is |
| `toward_light` | lays the scene's colour over the picture's own (0.14 = a little), so two stills share one air |
| `glow` | **a soft light around the figure**, for a graphic cover: below, "The glow". A list of `size` and `strength` is the older word for something else: light that comes out of the anchor point (a glowing eye) |
| `has_face`, `who` | says a face is in it, for the checks |

### person: someone photographed apart (the owner)
| key | what it does |
|---|---|
| `picture`, `cutout` | the photo and its cut-out (`python run.py cut`) |
| `mirror` | `true` flips him left to right (his light and the soft shapes go with him). Not when there are letters on his shirt |
| `eye_distance` | the face's size: the distance between the eyes as a part of the frame's width (0.10 = a face about half the height) |
| `at` | where the face's middle goes |
| `light_from` | `"right"` or `"left"`: where the scene's light comes from. The far side of the face gets a little darker, the near edge gets the light's colour |
| `hide_mic`, `hide_hands` | paints dark cloth over a clip-on mic on the collar, and over hands cut by the bottom edge |
| `place_light` | only with `one_picture`: how strong the light of the place falls on him (1 = as measured, 0 = not) |
| `side_shade`, `side_light` | how much darker the far side of the face gets (0.24), how much of the light's colour the near side gets (0.20) |
| `edge_light`, `edge_glow`, `wrap` | the thin light on the edge that faces the light (0.16: keep it low, a bright line looks like a sticker), its glow, the background's colour on the edges |
| `shadow` | the soft dark shape behind the person (0.55 fits a dark scene). In a bright scene (a sky) set it low, about 0.10: there it looks like a dirty cloud |
| `brightness`, `contrast`, `saturation`, `face_lift`, `face_crisp` | fine tuning; the usual values work for a dark scene |

### The glow: a graphic cover only
`"glow": true` on a `picture` or a `person` that has a `cutout`: a soft light close to it and a wide weak one behind it, no line at the edge, drawn from the cut-out's own shape and laid under it. Where `fade_bottom` lets the figure sink into the ground its light goes too.
| key | what it does |
|---|---|
| `colour` | `"ground"` (the usual): the colour right around the figure, as a light. Or a colour of your own (red, green, blue): orange on blue, `[255, 168, 32]`. White and grey are refused: that looks like a sticker |
| `strength` | 1 = as usual, 0.5 = half, up to 2. 0 = none |
| `width` | how far it reaches: 1 = as usual, up to 2 |

It is a drawing trick, as on a poster. So it is never there by itself, `check` mentions a glow on a thumbnail or around more than one figure, and with `"one_picture": true` the
build stops with one sentence: in a picture that should look like one photo a light all around somebody gives it away. A graphic cover says `"one_picture": {"light": false, "finish": false}`
(the clean edge of the hair stays). Around your own face only when you ask for it.

### light: a pool of light painted on what is there
| key | what it does |
|---|---|
| `mode` | `"dodge"`: makes what is there brighter (a face that sits too dark). `"lift"`: opens the shadows (both eyes of a half-lit face). `"shade"`: makes a part darker (a room that competes); on a ground with a `colour` it goes into that colour, never to grey. `"screen"`: adds coloured light. `"away"`: takes a small spot of light out (a lamp mirrored in the camera, beside a face); its place takes the colour of what lies around it |
| `at`, `size`, `strength` | where, how wide and tall, how strong |
| `colour` | for `screen`: red, green, blue (0 to 255). Left out: the scene's light |

### print: letters on a paper, a sign or a board that is in the picture
The picture model cannot write, so it draws the paper blank and the letters are printed on it here. They only make the paper darker:
its folds and its shade stay.
| key | what it does |
|---|---|
| `corners` | the four corners of the place to print on: top left, top right, bottom right, bottom left |
| `lines` | the lines, each with `text`, `at` (how far down the sheet, 0 to 1), `size` (the letters' height as a part of the sheet's), `colour`, `align` (`"left"`, `"right"`, else in the middle), `font`; or `"rule": true` for a printed line across |
| `strength`, `soft` | how dark the ink is (0.92), how soft its edge (0.8) |
| `bend` | for a bent paper: the middle of every line lies lower than its ends (0.03 = by 3 % of the sheet's height; -0.03 = higher) |
| `fingers` | `true`: a thumb that lies on the paper stays in front of the letters |

### grey: everything so far loses its colour
Lay it after the things that shall be grey and before the one thing that keeps its colour: that thing is all a viewer sees. For a thing **inside** a still (a red
coat in a crowd): the still, then `grey`, then the thing's cut-out once more at the same place.
| key | what it does |
|---|---|
| `strength` | 1 = quite grey (the usual), 0.8 = a little colour is left |
| `tone` | a slight colour in the grey (red, green, blue, 0 to 1), `[0.95, 1, 1.05]` = a little cold |
| `brightness`, `contrast` | 1 = as it is |

### strips: "1 against N"
Pictures side by side, a thin dark line between them. Each photo fills its strip by itself and is cut at its sides, never squeezed. Up to 4 on a thumbnail: more
faces are too small on a phone.
| key | what it does |
|---|---|
| `strips` | the pictures, two or more, from the left. Each one takes `picture`, `crop`, `mirror`, `brightness`, `contrast`, `saturation`, `has_face`, `who`, `hide`, and the four below |
| ... `anchor` | the point of its photo that matters: the face's middle |
| ... `at` | where that point goes in its strip, as far as the photo reaches |
| ... `size` | 1 = just fills the strip (the usual), 1.4 = closer |
| ... `wide` | how wide this strip is beside the others (1; 1.5 = half as wide again) |
| `box` | the part of the frame they fill: left, top, right, bottom. Left out: the whole frame |
| `lean` | how much the lines lean: 0 = straight, 0.06 = a little |
| `gap`, `line` | how wide the line between them is (0.006), its colour (red, green, blue, 0 to 255) |
| `rows` | `true`: under each other instead of side by side (for a cover). With a wide `gap` (0.15) and a red `line` the words stand on a band between two stills: the most common form of a film's cover. A `gap` of 0.05 or more counts as a band: `check` says how much room it leaves each head (30 dots of 1080 or more) |
| `brightness`, `contrast`, `saturation` | for all of them; a strip's own number is stronger |

### Two photos that melt into each other
A sharp picture that fades out over another sharp picture looks like fog that nobody asked for. `build` asks about it ("do you see two places
melting into each other?"), and the critic gets the same question. The better way is `ground`, or one of the two as a soft `backdrop`.

## When the build stops
Every face and body that is laid in is looked at first ([usage.md](usage.md), "No broken faces"). The usual two and what to change in the recipe:
- **"the photo ends at 97 % of the height (bottom)"**: the person's last row would be stretched to the frame's edge. Make `at`'s second number
  larger (lower) or `eye_distance` larger, until the frame cuts the body. A `picture` with a `cutout`: the same with `at` and `height`.
- **"a straight edge of the still is seen"** (a question): `fade_left`, `fade_right`, `fade_top` or `fade_bottom` lets it melt.
- `who` on a layer gives the person's name in these lines.

## The words
| key | what it does |
|---|---|
| `text` | the words, in capitals usually. A `*word*` between stars takes a second colour: `"KAUN *JEETEGA?*"` |
| `second` | that second colour (red, green, blue, 0 to 255). Left out: the one that suits the style |
| `style` | `yellow-bar`, `black-bar`, `white-bar`, `red-bar` (letters on a rounded bar), `outline`, `outline-yellow` (big letters with a dark edge) |
| `size` | the letters' height as a part of the frame's shorter side: a thumbnail's height, a cover's width (0.165 = big, 0.084 = a second line) |
| `at` | the top left corner of the bar |
| `align` | `"middle"`: `at` is the middle of the top edge, so the line stands in the middle whatever it says |
| `fit` | `true`: a line that would run out of the frame gets smaller (and `build` says so). The usual: on a cover yes, on a thumbnail no. `0.44`: smaller until it fits a box this wide (a part of the frame's width). `[0.44, 0.3]`: this wide and this high. Its dark edge counts too; words never get larger by it |

## The finish
One grade over the whole picture: clarity, the light's colour in the shadows,
contrast, dark corners, a little grain. It has good usual values. To change one, add
`"finish": {"dark_corners": 0.4, "grain": 0.008, "contrast": 1.06, "clarity": 0.22, "sharpness": 0.22}`.

## Starting points
`recipes/face-and-thing.json` (a face and one thing) and `recipes/two-stills.json` (two real stills that meet). Since 0.8.0 four more:
- `recipes/giant-and-tiny.json`: one fills the frame, the other stands small before it. Both look at each other, or the small one looks up.
- `recipes/half-head.json`: a head cut by the frame fills one half, the other half is nearly empty: two words, or nothing. Only a still of 1920 dots or more is sharp enough.
- `recipes/grey-but-one.json`: everything grey except one thing.
- `recipes/strips-one-against-many.json`: one in front, the many in strips behind.

For a cover:
`recipes/cover-thing-words-face.json` (gaming: the thing above on its own ground, two lines of words, the host below) and `recipes/cover-still-and-face.json` (film: a still
fills the frame, the host in front). On a cover the face and the words stay between 0.22 and 0.78 of the height, and words do not lean (`"tilt"` is 0 there). 
`recipes/cover-glow-figure.json` (the figure above, the words on his chest, red ground) and `recipes/cover-glow-words-above.json` (the words above, the figure below, blue ground, orange
glow) are graphic covers: one official picture, cut out. Change `colour` to the game's or the film's own. All the others have `"one_picture": true`; with it the numbers `side_shade`, `side_light` and `edge_light` count only
where the place has no clear light side.
