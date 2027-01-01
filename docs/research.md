# Research: what was chosen and why

Checked in December 2026. Tools change fast: check again before relying on a line here.

| Choice | Why | What else was looked at |
|---|---|---|
| Pictures of real people are real pictures (official stills) | A picture model draws a known face only as a lookalike, and hosted picture services refuse film stills or real faces. A real still is sharper, right, and what the owner wants | drawing the character with a model (rejected by the owner: it looked drawn) |
| The film database (TMDB) for stills | free key, hundreds of posters and stills per film in full size, sorted by votes | searching the web for pictures (uneven quality, unclear sources) |
| BiRefNet (general) for cut-outs | the sharpest free cut-out of hair and cloth found; one .onnx file; runs on the processor in about a minute | a video background model (soft, half-vanished edges on stills) |
| Real-ESRGAN (ncnn-vulkan) for sharpening | one small program, runs on any graphics card, good on film stills | none needed so far |
| stable-diffusion.cpp with Z-Image-Turbo and FLUX.2 klein 4B | both run on a 4 GB card (a scene in about a minute), both Apache 2.0, nothing leaves the computer, nothing is refused | hosted picture services: a free one worked but refused film stills as input; another ended its picture service in December 2026; the owner's free keys of a third make no pictures |
| His real head set over a stand-in | keeps his face exactly his; tested: works when both heads look the same way, then one soft model pass (0.25) and his true face core set back | the model drawing him from a photo ("40 % like me"); pasting only the inner face (looked pasted) |
| A thumbnail as a recipe (a text file) | the same picture every time, a change in seconds, nothing hidden in a chat | building each thumbnail with a one-off script (how the first four were made: nothing could be reused) |
| Three titles with three angles, no warning for a title's length (30 Dec 2026) | 1,926 titles of eleven Hindi channels counted: length, capitals, emoji and Hinglish against English make no difference worth a rule; the newest big study finds a few points in 100. YouTube tests three pairs itself | a score that predicts clicks (nobody can show that one works); "30 to 50 letters" as a rule (the studies disagree) |
| The face finder YuNet (through OpenCV) | 230 KB, fast, gives the eyes, nose and mouth corners that sizes and turns a face | none needed |
| The face match SFace (through OpenCV, 39 MB) for "is it still the same person?" (31 Dec 2026) | code and model file under Apache 2.0; it tells the pictures of one game hero (0.77 to 0.82) from another character (0.34 to 0.43) and from 19 of 21 lookalikes the picture model drew (0.27 to 0.68). Two drawn lookalikes passed (0.79, 0.80): a pass needs a look too | a look by eye alone (every maker finds his own picture alike); better known face models whose files may not be used for business |

## The trials of 31 December 2026: a known face with a new feeling
Can a laptop with a 4 GB graphics card and 14 GB of memory give a known face a new feeling and still be the same person, by measure? The
number is the face match above (1 = the same picture). The mark: what the person's own real pictures give among each other, never
under 0.75. Tested on two characters of a game (their maker's pictures) and on real photos. In Gravity only a game's character is moved.

| What was tried | What came out | So |
|---|---|---|
| Drawing the known face from guide pictures (about 40 tries, seven wordings) | 0.22 to 0.79: a cartoon, a stranger, a cousin. Two passed the number and were still not him | never; a drawn face also needs a look |
| **Moving** a real picture (LivePortrait) into shock, anger, a grin, fear | 0.82 to 0.95 to the picture it was made from, all 16 over the mark; half a second a try, 1.5 GB on the card, 9 s on the processor | `feel` |
| Where the movement comes from | the difference between a calm and a feeling stranger, both drawn by the picture model: nobody's photo is needed | `gravity/feelings.json` |
| How strong | a blind look found three of four shocks "pulled": the chin too long, a dark mouth without teeth. The shouting mouth with teeth and the wide eyes of the gasp, together: the face gets 1.10 to 1.16 times as long instead of 1.22 to 1.33, 0.88 to 0.92 | ten strengths, the strongest without rubber; eyes and mouth apart |
| Turning the head by 20 degrees, nodding by 10 | 0.86 to 0.97 | so it fits the drawn body |
| Real people's own strong feelings | 0.62 to 0.92 to their own calm picture | the number to the source decides, the others say "look twice" |
| One look or six | the same picture cut a little differently moves by 0.02, at worst 0.05; the mean of six looks half as much | the gate uses six |
| Making a head 4 times bigger: the sharpening program | right person, smooth as plastic | small things only |
| ... a light redraw by the picture model | up to 0.09 further from the person | never over a face |
| ... Kandinsky ImageSR 2.0 Flash, only its fine detail laid over the picture's own shapes | 0.00 to 0.03 further, pores and hair look real; a head in 17 to 45 s, 3.3 to 3.6 GB | `lift` |
| ... another restoring model | 54 to 140 s, loose hairs, leather skin | no |
| The head lit like the drawn body (`headset`, `light`) | the side, the strength and the colour of the light, the grain and the sharpness follow the body. The colour costs a little likeness: 0.82 without it, 0.79 with it | on. No hard shadows, no new shine |
| All steps after each other on one scene (moved and turned, enlarged, set in, lit, finished) | 0.86, 0.85, 0.79, 0.79 to the real picture; the mark is 0.75 | it passes, but not by much: turn the head only as far as needed |

**Licences** are the reason for two choices: the face mover's usual face finder may not be used by a channel that earns money, so
Gravity uses its own (YuNet) and the mover's points model; and only tools whose code **and** files may be used for business were tried.

## A film still made larger (31 December 2026)
The sharpening program works in tiles of 200 dots and wipes film grain away, and the skin with it. On a hero's still from an official page (his head 480 dots
high) one tile's border ran straight across the cheek, the shadow under it turned green-black, and the skin looked like wax. The guards' measure says the same:

| The hero's face, 1.8 times larger | Crispness | At full size |
|---|---|---|
| the program's picture (as in 0.4.0) | 2.02 | wax, a straight line on the cheek, black shadows |
| the still itself, simply larger | 2.46 | real skin, strong grain |
| **the program's edges, the still's own light and shade, 45 % of its own grain** | 2.18 | real skin, clean edges, no line: `sharpen` does this now |

## The guards' marks (31 December 2026)
A thumbnail was turned down because "my face got cut and blurred". Which numbers find that, and never stop a good one? Measured on 359
finished thumbnails of Hindi film and gaming channels (504 faces), 38 cut-outs, 35 hands of one recording, and the pictures of six real recipes,
the one that was turned down among them.

| What is measured | What came out | The mark |
|---|---|---|
| **How crisp a face is**, at 1280 dots wide: at the strongest edges, how much of the edge is fine (a clean step 2.8, blurred 1.6), in the direction where it is softest | 504 faces: the softest 1 of 100 under 1.77, 5 of 100 under 2.08, the middle one 2.72. The one turned down: 1.83 | under 1.90 stop, under 2.02 a question |
| **How crisp a hand is**, the same way. The usual measures of sharpness failed here: a hand that waves is sharp along its way and soft across it | the two hands turned down: 1.53 and 1.75. All 35 hands: every one under 1.86 was blurred, the still ones began at 1.92 | under 1.88 stop when the hand finder says it is a hand, else a question |
| **The head's outline**: the deepest dent above the ears, in lengths from eye to mouth, the head turned upright | whole heads 0.02 to 0.13; hair eaten by the ground 0.42 to 0.47; a piece of a shelf stuck to the hair 0.30 | over 0.25 stop, over 0.16 a question; always a question when the shape is wider than any head (arms, long hair) |
| **The top of the head** over the eyes | whole heads 1.35 and more, without its top 0.70 | under 1.15 stop |
| **A square corner** on the head with a long straight edge under it, in degrees (90 = a box) | 35 good cut-outs: 32 from 29 to 56; three over it (curls, a loose strand, hands on the head). A head whose top was cut off 91, hair eaten by the ground 91, and a real one that looked wrong 67 to 74 | over 61 a question, and only when the corner is seen in the finished picture |
| **The outline that has the ground's colour** (the model guesses there) | good cut-outs up to 0.18, dark hair in front of a dark wall 0.34 to 0.67 | over 0.35 a question |
| **Lines under the end of a photo**, across them, without the grain | plain cloth 0.0, a patterned shirt pulled to the frame's edge 20.3 | over 2.5 stop |
| **The face's light** (0 to 100) and the light around the head | on 342 faces a face darker than a bright ground is common and fine; a dark one is not | under 30 stop, under 40 a question, only when the ground is at least 10 lighter |

On the 359 finished thumbnails 16 (4.5 %) would have been stopped, nearly all because of a soft face. Code can be wrong, so what is near a mark is asked, not stopped.

**A whole head can still look broken** (found by the critic in the first film thumbnail made with the guards). An actor's own short hair makes a small square
step at the back of his head. In his dark still nobody sees it; in front of a bright cloud it looked like a black strip left over by the cut-out. Neither
the corner alone (half of the good heads have a tuft like that) nor the straight edge alone (nearly every head) says anything; both together do. The 504
faces could not help here: they have no cut-outs. What helped was not the cut but the light: that side of the head goes into a dark ground.

**Cut first, enlarge after.** One game picture of a dark-haired head in front of a dark wall: enlarged, brightened, then cut: a dent of 0.47,
one side of the hair gone. The small first picture cut: 0.12, all the hair there. So `cut` warns, and the enlarging programs take the cut-out.

**Two ways to cut, compared on six pictures** (one look at the whole picture; and the head once more by itself, seen larger):

| Picture | One look | And the head by itself | Better |
|---|---|---|---|
| a game's head, dark hair in front of a dark wall, turned | 0.12 | 0.36: half of the hair gone | one look |
| the same game, from the front | 0.07 | 0.08, but the top of the head cut off | one look |
| a real photo, a dark box on a shelf right behind the hair | 0.30: the box stays on the head | 0.22: gone | by itself |
| two more real photos, and a game's head in front of something light | 0.08, 0.06, 0.07 | 0.06, 0.06, 0.07 | no difference |

So neither wins every time, but the guard's number picks the right one each time: `"cut_way": "auto"` looks closer only when the first look has a dent.
Other weights of the same model (one for people, one for fine hair) are named in [installation.md](installation.md), not tried yet.

**The memory of one cut.** The model kept every step's memory until the end: 18 GB, on a computer with 15. Told to give it back at once
it needs 7 GB and gives the same cut-out dot for dot, in the same time (25 s).

## Covers for vertical videos (31 December 2026)
What the platforms take, the cuts and the habits of big channels, with the sources: [knowledge/vertical.md](../knowledge/vertical.md). What was decided here:

| Question | Decided | Why |
|---|---|---|
| Which size | 2160 x 3840, laid out in parts of 1080 x 1920 | YouTube advises it; PostKaro makes it smaller for the others |
| Which part is safe | y 420 to 1500 of 1920 | what is left after the cuts to 3:4, 4:5 and a square, worked out by us: no platform publishes numbers for covers |
| How large a face | 30 % of the width or more | at 160 dots wide (three beside each other on a phone) that is 48 dots; the thumbnail's rule, a third of the height, would fill a cover |
| How small letters may be | 12 dots at 160 wide | the same limit as for thumbnails, at the size a cover is seen |
| Is a cover measured by the same guards | yes, at 720 dots wide, the same shorter side as a thumbnail at 1280 | the marks for sharpness come from pictures at that scale |
| Which frame is the best one | sharpness first (a blurred frame counts nothing), then how strong the feeling is, how large the face, and whether the eyes are open | on his film clip of 26 seconds the first four all had a lively face with open eyes; 1 minute for 240 looks and 12 frames |
| Where the picture for a cut-out comes from | the recording, not the clip | a clip is a narrow piece of it: his shoulders ended at its edges, and the guard stopped the first try |

## One picture (1 January 2027)
Four finished pictures got 8.5, 8.2, 6.5 and 6.5 of 10. The parts were good; what held them back was the same each time: they did not look like one photo. What was
measured on their real parts, and what follows from it (`gravity/one.py`, `gravity/air.py`):

| Question | Measured | Decided |
|---|---|---|
| When does a still have coloured speckles | colour noise in the dark parts: dark film stills 0.45 to 0.66 (of 255), a clean still 0.04, phone and game pictures under 0.25 | over 0.34 the colour of the dots goes, their light and dark stays |
| How different is the grain of the parts | a film still 1.5, a game picture 0.06, him from a phone 0.4 to 0.9, a dark still that was made brighter 3.3 | measured in three sizes and four brightnesses in the photo that covers most; each part gets what it lacks. Never taken away: smoothing makes skin look like wax, so a very grainy still stays the grainiest |
| Has the place a light side | a low sun beside him 33 to 37 times brighter than the other side; lamps above him 2 to 4 times, from no side | from 1.55 times, and only when the light comes from a side. Then the far side about 18 % darker, a weak warm edge on what faces the light |
| A photo that fades out over another photo | the finished game cover: 0.130 of detail at the edge that fades; the soft smoke behind a poster 0.004 | a question from 0.015 when there is a photo under it too |
| Air | words on the hair: 0 dots; the good thumbnails 46 and more | 40 dots of 1080 to a head, 30 between two heads |

**One ground.** Three ways were possible under a wide picture in a high cover: another photo (two places, fog between them), a plain colour (a poster on a wall), or the picture
itself, turned over and getting softer and darker like a wet street. The third one needs no other picture and keeps the place's own colours.

**Is it the light or the edge?** A glowing line around a person is the first thing that says "cut out". So the light follows only the edges that face it, is weak, is gone by the
middle of the head, and is left out when the place has no side.

## Which frame of him (1 January 2027)
What the sheet of best frames can say, with the 203 points of the face mover's small model, checked by eye on 44 frames of two recordings and a clip:

| What | How | How sure |
|---|---|---|
| eyes to the viewer, aside, down | where the dark of the eye lies between its corners, together with how far the head is turned | "aside" and "down" were right every time; "to us" once called a look **up** past the camera so. Near the border it says nothing (8 of 44) |
| a screen in the glasses | bright, colourless patches on the lenses that are more than the white of the eye: clean lenses up to 0.014 of them, a small screen from 0.017, a large one 0.044 to 0.13 | right on all but one. A soft shine of the ceiling lamp is not seen by it |
| caught in a word | an open mouth, no smile, and eyes no wider open than usual in this video | a hint, not a proof: it needs at least four frames to know what is usual for him |
| calm brows | left out | a nod moves the brows as much as a feeling does |

The first real use: a recording of ten minutes had a screen in the glasses on nearly every frame; another one of 84 seconds from the same day had clean glasses all the way.
Two sheets, ten minutes, and the cover had a better face than any fixing could give.

**A hand blurred by moving** (0.8.0) is named on the whole frame too, before anything is cut out. Only a hand that the small hand finder sees **and** that has the
colour of his skin counts; a wall can have that colour. 21 hands on 44 frames, looked at one by one: under 1.82 every one was smeared, from 1.82 to 1.88 soft, over that
sharp. It takes a tenth of a second a frame. Fingertips at the frame's edge are not found.

## The page to finish it by hand (1 January 2027)
**One way of drawing.** A page that draws its own preview in the browser is quick, and sooner or later it shows something the builder does not make (another shadow, another
line of light). So the page asks the real builder for a small picture after every step. A light copy of the piece follows the hand meanwhile.

**Quick enough by remembering.** The builder keeps the picture up to every layer in memory (500 MB at most). A step builds only from the layer that changed:

| | time |
|---|---|
| a full build, 2560 wide | 3 to 28 s |
| the page's first picture | 2.6 to 3.6 s |
| a step: move, size, lighter or darker (640 wide; a cover 360) | 0.23 to 0.54 s |
| the first time a piece is mirrored | 0.9 s |
| words, undo, hide and show again | under 0.03 s |
| the sharper picture when the hand rests (1280 wide; a cover 720) | 1.0 to 2.5 s, up to 4.3 s right after the page was opened |
| saving, full size with the guards | 12 s |

**The small picture against the full one**, five real recipes: 2.4 to 3.1 steps of 255 apart, 0.7 to 1.1 without the finest dots. What differs is the grain (finer than a dot of
the small picture, so it is left out there) and half a dot at the letters' edges.

**The address:** ports 8900 to 8909, because EditKaro's own pages use 8700 and up. A fixed key, this computer only, and only pictures from the opened recipe's folder.

## Designed covers and the glow (1 January 2027)
The covers we had compared with were mostly no covers: of 70 collected ones only seven were made by somebody, the rest were frames of the clip. So they were collected again.

| Question | Found | Decided |
|---|---|---|
| Can code tell a designed cover from a frame | not reliably: a frame can have a caption, a title bar or a webcam in it, a designed cover can be one photo with a word | a person (or Claude) looks at the numbered sheets and names them: `channel <folder> --designed`. Nobody looked = it does not count |
| How many big channels make one | of the 8 newest Shorts of about 100 large channels nearly all were frames; most designed ones came from smaller channels found through search pages | 99 in all, at most 10 of one channel; about 2,800 covers looked through |
| How they look | counted cover by cover: [knowledge/vertical.md](../knowledge/vertical.md) | words above the face for games, a band between two pictures for films |
| A light around the figure | 22 of 99: 8 in a colour, 14 a pale thin line. 20 of the 22 for games, 17 from two channels | a choice, never the rule; never pale |

**How the glow is drawn.** One soft light looks either like a hard line (narrow) or like fog (wide). Two together read as light: a near one, 2 % of the shorter side; and a wide
one, 8 %. The first try was 0.75 % and 5 %, with the near one nearly solid: a fresh critic saw a thin bright line along the hair (7.5 of 10). Both come from the cut-out's own shape, so they follow every curl, and both lie under the figure, so nothing of it changes. The colour is taken from the ground right
around the figure and made as bright as it goes; a grey ground takes the scene's light. Time: under one second of an 18 second build at 2160 x 3840.

**Dark on a coloured ground.** A white coat that only gets darker turns grey, and grey on red looks like dirt. So `shade` mixes toward 16 % of the ground's colour there.

**Why not together with "one picture".** That part measures the light of the place and puts it on one side of a person. A light from all sides says the opposite. One of the two must go.

**Why the ground is a `backdrop` and no new kind:** everything that works on a background (the page, the order of the layers, brightness) works on it too.
