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
