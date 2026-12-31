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
