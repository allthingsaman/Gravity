# The craft handbook

The hands-on craft of working thumbnail designers and photo-compositing teachers, as numbered rules with their
numbers: 186 rules from 28 tutorials and 10 articles, read in December 2026. Gravity's builder follows them
(`gravity/compose.py`), and whoever designs a thumbnail here reads them first.

How to read it:
- Pixel values are for the canvas the teacher used. Scale them with the picture.
- "(my value)" marks a starting number that came from no teacher. Test it before trusting it.
- Where each rule came from is kept with the research, outside this repo.

The one idea behind all ten topics: a pasted face looks pasted when its light, colour, sharpness and edges come from
another photo. Pros fix each of these one at a time, then put one shared finish over everything.

---

## 1. Making a pasted face or person belong in the scene

### 1a. Pick the right photo first (most failures start here)
1. Match the light direction before anything else. If the scene is lit from the left and the face from the right, flip one of them.
2. Match hard light with hard light and soft with soft. "Otherwise no matter how many adjustments you make, it just won't match."
3. For a face photo, use soft natural light with only small shadows, shot as a real photo (RAW if possible), not a frame from the video. Take several expressions.
4. Match the camera height. Find the horizon line of both pictures (where the parallel lines meet) and put them on the same level; scale the person from a point on that line.
5. Scale the person down, or the background up, never the person up: stretched pixels go soft.
6. Sometimes the correct perspective looks wrong. Then place by eye: "take the artistic route to look more realistic".

### 1b. Brightness: black point, white point, contrast
7. Take the colour away first. Put a grey fill in Color mode (or a black-and-white layer) on top, so only brightness shows. "If it looks real in black and white, it will look real in colour."
8. With Levels or Curves on the person only, make the person's darkest parts as dark as the scene's darkest parts, and the brightest as bright as the scene's brightest (not pure white if the scene has none).
9. A faded scene needs a faded person: lift the person's blacks when the background blacks are grey.
10. Set that layer to Luminosity so it changes brightness only, not colour.
11. It is the shadows that give a paste away, more than the highlights. Check them hardest.

### 1c. Colour temperature and colour cast
12. Sample the scene's shadow colour and its brightest non-blown colour, and push the person's shadows and highlights toward those two colours (Curves, auto options, "find dark and light colours"). Set the layer to Color; lower it to about 70 % if too strong.
13. Sample the highlight near where the person stands, not from far away in the picture.
14. The ambient-colour trick: copy the background, blur it until no detail is left (47 px in one example, 200 px on a big photo), clip it to the person, set it to Color, opacity 25 to 40 %. The person takes the colour of the air around them.
15. Warm light warms only the bright parts: add red and take out blue in the highlights, leave the shadows. Cool shadows get blue in the shadows only. Then lower each fix to 60-75 %.
16. To see a colour mismatch, put a fully saturated fill in Luminosity mode on top (a "colour map"), or a saturated fill in Saturation mode. Differences jump out.
17. Match saturation last. A dull scene needs a slightly dulled person.
18. A colour spill from the old background (green-screen green on skin) must be removed; a pro named this as his own amateur mistake eight months later.

### 1d. Sharpness, blur and grain
19. Match depth of field. If the person was shot with a blurred background, blur the new background too.
20. If the scene is softer than the person, blur the person a little: about 1 px, and only where they meet the soft area.
21. Blurring removes grain and "makes it look digital, fake". Add a little grain back over the whole picture.
22. One grain layer over everything hides the joins between edited and unedited areas. Keep it visible but quiet (noise layer at about 80 %; one recipe: grain intensity 25, contrast 50).
23. Far things have less contrast and less colour. Lower contrast and saturation of a background that should look far away, then blur it a little.

### 1e. Edges
24. Check every cut-out on a black fill, and on white. Mistakes around hair show at once.
25. Edge recipe from a working designer: raise Smooth, feather about 0.8 px, raise Contrast a little more than Smooth, shift the edge inward a little.
26. Or: contract the selection 1 px, then smooth it, then mask.
27. A pen-tool cut-out gets a 1 px feather.
28. Colour fringe: on a layer clipped to the person, in Hue mode, paint the hair's own colour over the fringe. Then, on a second clipped layer in Color mode, paint a little of the new background's colour along the edge.
29. A light halo in dark hair: darken it with a Curves layer pulled down, painted only on the hair edge.
30. Hair that cannot be masked: move the person so a similar tone is behind the hair, or paint new strands with a hair brush in the hair's colour and tuck them under the real hair.
31. Leave the fine edge work for last; sometimes the scene hides a rough edge and the work is not needed.

### 1f. Shadows, contact shadows, and the join at the neck
32. "When things look unrealistic, the best solution is to darken and blend": add shadows. "The whole game is shadows."
33. Three shadow layers, in this order: the cast shadow (soft, see-through), the contact shadow (small, much darker, right where two things touch), and a little shadow on the subject itself next to the contact.
34. Numbers from one worked example: cast shadow in Multiply at 50-65 %; contact shadow layer 1 at 34 %, layer 2 (the darkest core, painted at 2-10 % flow) at 65 %; darkness on the subject in Multiply at 46-50 %.
35. Shadows are not black. Sample the colour of a real shadow in the scene and use that.
36. A shadow is sharpest at the contact and softer further away (2 px blur near, 30 px far in the example).
37. Whatever sits on the person casts a shadow on the person (a bag strap, a collar, a chin on a neck). Paint it with a darkened Curves layer and a soft, low-flow brush.
38. For a head on another body: after an AI step the neck often comes out darker than the face. Lift the neck with a clipped Curves layer until neck and face match.
39. For a head turned or swapped: mask the old head, select the gap between head and neck, and let generative fill rebuild the join. It kept the face and hair and "just made the neck connect".
40. Elements beside a face get small soft shadows under them and one on the person's lower edge too.

### 1g. Light wrap (the scene's light spilling onto the edge)
41. What it is: a thin band inside the person's edge that carries the background's own blurred pixels. It must be so quiet that nobody notices it.
42. Recipe: select the person, expand 2 px, copy the background inside that shape; then cut away the person shape contracted by 5 px. A thin ring of background is left. Put it above the person, clipped, in Screen (or Linear Dodge), blur about 4 px, opacity about 40 %. Mask it off dark hair and off things the person sits on.
43. In a dark scene Screen is too bright: use Soft Light at low opacity.
44. The quick way (inner glow in Screen with a sampled light colour) fails when the light has two colours. Then paint the wrap by hand at 30 % brush opacity from a blurred copy of the background.
45. Wrap only the side that faces the light. A wrap all the way round is an outline, not light.

### 1h. The order pros use for one paste
46. Cut out, place by perspective, scale -> brightness -> colour -> ambient colour -> shadows -> light wrap and rim -> match blur and grain -> one global finish over everything (topic 5).
47. Take a break and look again: "we are in the image too long and miss mistakes".

---

## 2. Face retouch ("face RT")

48. There are two finished looks; choose one per channel. Clean and cartoon-like: smooth skin, flat even light, pure white eyes and teeth, read in an instant, fits a young audience. Real: skin texture kept, eyes and teeth not pushed to white, real outdoor light, fits viewers who value honesty.
49. Step 1, even the light (Camera Raw): contrast down, shadows well up, exposure up, whites and blacks up a little. It looks washed out; that is the base. Then warmer and a touch pink, vibrance up, texture up a little, clarity down a little, dehaze about +16.
50. Step 2, skin colour: reds and oranges brighter (luminance up), oranges slightly more saturated, yellows and magentas less. Shadows lean cyan, highlights lean orange, by tiny amounts.
51. Step 3, blemishes: spot healing, patch tool, or generative fill on a loose selection. Afterwards paint the original eyes back; the AI changes them.
52. Step 4, eyes and teeth: a Hue/Saturation layer with saturation fully down and lightness +25, painted on eye whites and teeth only, in Color mode at 65 %. A copy in Soft Light on the eyes only. Keep the pupils out of it.
53. Or: desaturate eye whites and teeth, then brighten them with Curves and lower the opacity until it looks natural. Brighten the lower half of the iris, where light lands.
54. Step 5, dodge and burn: two Curves layers (one up, one down) with black masks; paint with a soft brush, hardness 0, flow 1-2 % (others use 4 % or 10 %). Dodge at 65 % layer opacity, burn at 70 %.
55. Where to dodge: nose bridge, cheeks, under-eyes, lips, top of the hair, anything too dark. Where to burn: eyebrows, sides and underside of the nose, smile lines, beard, jawline, edges of the face. It pulls the eye to the middle of the face.
56. A structure trick from a designer who made many thumbnails for a big gaming creator: paint a slightly brighter area right next to each dark part of the face.
57. Step 6, skin smoothing, masked to skin only. Version A: a copy with noise reduction 65 and texture -5, painted in at 75 % flow. Version B: texture and clarity down, noise reduction 10, colour noise 5. Version C: mixer brush (wet 31, load 57, mix 59, flow 10; or wet 12, load 75).
58. The limit: never smooth eyes, eyebrows, teeth, lips or hair. "That makes the image look very, very fake."
59. Step 7, colour finish: Color Balance, highlights +2 / +2 / -2, midtones yellow -2. Selective Color on reds and yellows steers skin tone and "can make or break your face edits".
60. The crisp "HDR" look is made at the end, not the start: merge, then Camera Raw with sharpening and texture up, noise reduction up to keep it clean.
61. High-pass sharpening: on a merged copy set to Vivid Light, run High Pass at a radius judged from far away, then mask it to the face only. Close up it looks a bit pixelated; small, it looks right.
62. Clarity and dehaze pushed high make thick soft halos that look like bad masking. Keep clarity low on faces.
63. Darken and slightly desaturate the shirt so the face is the brightest, most colourful thing.
64. A raised face brightness can look overexposed at full size and correct at thumbnail size. Judge it zoomed out.
65. Expression: the pros pick it at the shoot (several faces per session), and now also ask an image model to change it, then repair the face from the real photo. None of them warps the face by hand.

---

## 3. Rim light, edge glow, outline stroke

66. A rim light must come from something in the picture: a sun, a screen, a glow. Put the light source where the photo's own bright edge already is.
67. Set-up: a black layer in a group set to Linear Dodge (or Screen), a Gradient Map above it (black on the left, the light's colour on the right), clipped to the person. Paint white on the black layer. Changing the gradient changes the light's colour later.
68. Brush: hardness 0, flow 15-60 %, small. Erase with a soft eraser for smooth fades.
69. Do not trace the outline at one thickness. "It makes the object look flat." The band is wide on planes turned to the light, thin or absent on planes turned away.
70. Light also lands on what sticks out inside the shape: nose, cheekbone, ear, shoulder top. Edge-only light is the common mistake. On round forms it fades off slowly.
71. Use Exposure, not brightness, for the lit area: brightness adds white and washes the colour out, exposure keeps it vivid. Colour it with a Hue/Saturation (colourise) layer under the exposure layer.
72. Use Blend If to keep the light out of the darkest tones, so skin and cloth texture show through.
73. Add bloom: copy the rim layer and blur it, or paint softly around the brightest edges with a colour in Linear Dodge.
74. Rim colour = the background's accent colour, or the text's colour; one designer shifted his glow toward yellow "so it blends better with the text".
75. Two rims in two colours (one each side) work when there are two light sources; a green rim should lean yellow so it does not turn blue-white when bright.
76. Quick rim: a copy of the person with fill at 0 %, Inner Glow in Color Dodge with the accent colour, then a second copy with a small white Inner Glow; mask both to the lit side only.
77. Glow behind the person: darken and desaturate the background first; then one or two clicks of a soft brush (hardness 0, flow 50 %) behind the person in Linear Dodge, and again in pure white for a hot centre. Paint a little of it over the shoulders so light seems to pass them.
78. A staggered glow: one big soft click, a smaller one on top, a smaller one again.
79. The hard white outline (a stroke plus drop shadow on the cut-out) is the older gaming look: 2021 source, still seen in gaming and reaction thumbnails. The 2025-26 sources all use painted light instead. Use the stroke only for a flat, sticker-like style, and never together with a realistic scene. vs

---

## 4. Depth

80. Three planes: something blurred in front, the sharp subject, a softer and darker background.
81. Background blur amounts used: Gaussian about 9 px on a 1920 px canvas for a studio backdrop; "blur it slightly instead of keeping it too dark".
82. Speed and energy: zoom radial blur, amount about 20, with its centre behind the subject; or motion blur on the background and on flying objects.
83. Tint and darken a backdrop with a dark solid colour in Multiply at reduced fill.
84. Foreground objects get blur and darkening "to create depth".
85. Elements behind the main one are smaller, blurred and lower in opacity; the front one is biggest, tilted a little, with a glow and a drop shadow. Stacked cards each cast a shadow on the next.
86. Put the subject partly in front of the text for an instant sense of depth.
87. Atmosphere: paint a light fog colour at 2-5 % flow over the far parts, then a little of the same fog over the subject so both sit in the same air.
88. Dust, smoke, sparks and particles sell the scene, in small amounts; watch for the hard edge of a pasted texture.
89. Vignette: a subtle one in the last Camera Raw step. No source gives a number; they say "slightly".

---

## 5. Colour and the final grade

90. Two dominant colours, opposite on the colour wheel (blue and orange is the usual pair). Use colour to point at one object. Keep everything else quiet.
91. Bright subject on a darker background, or complementary colours. Bright beats dark in the feed.
92. Avoid the site's own red, white and black as main colours; orange, teal, yellow and purple stand out.
93. Desaturate and darken the background, keep the subject's colour.
94. Remove stray hues that pull the eye (one designer removed all blue from inside a vehicle).
95. Fit each element to the scene first (brighter, warmer), then grade the whole. Never grade first.
96. The last step of every pro in this study: merge everything visible to one layer, make it a smart object, run Camera Raw over the whole image. "This is the secret sauce."
97. What goes in that last pass: white balance, a little vibrance, shadows and blacks, a little contrast, texture up a little, clarity restrained, slight vignette, slight grain. Do it with the text hidden, then show the text again.
98. Why it hides seams: after it, every pixel has been through the same curve, the same tint and the same grain, so the parts stop looking like they came from different cameras.
99. Other unifiers: a colour lookup table at about 50 % opacity; a Gradient Map built from the picture's own dark-to-light colours in Soft Light at low opacity; a Photo Filter on top.
100. Choose the grade for the story (cold blue for danger and night, warm for adventure), not by habit. The grade "creates the overall atmosphere".
101. A split thumbnail (before/after) gets two grades that fight on purpose: bright warm left, dark blue right. Before is always left.
102. Saturation level: no pro gives a number. One rule of thumb says 60-85 % saturation beats both dull and maximum. Unverified.

---

## 6. Text

103. Fonts the designers named: Montserrat ExtraBold/Black (white, one word in yellow), Burbank (the bold challenge-video look), Tungsten and American Captain (documentary), Roca One (calm, podcast).
104. Fonts from a 2026 font guide: Impact, Bebas Neue, Anton, Oswald Bold, Barlow Condensed Bold, Roboto Condensed Bold, Nunito ExtraBold, DIN Condensed Bold. Condensed fonts let the same words stand taller.
105. Never: scripts, thin weights, high-contrast serifs, novelty fonts. Their thin lines vanish when small.
106. Weight: the heaviest in the family. At most two fonts; the main one 2-3 times the size of the second.
107. Words: 1-3 heavy words beat 4 or more thin ones; breakout videos with text had a median of 5 and rarely more. Past 5-6 nothing is readable in the feed.
108. Size: no pro gave a percentage. One tool guide says the main text at least 120 px on a 720 px high canvas (about 17 % of the height).
109. Each word its own layer, so each can be placed, sized and coloured alone.
110. Colour: white or light on dark, dark on light, never mid-tones. One key word in yellow (or red on white) carries the point.
111. Stroke: 10 px on a 1920 x 1080 canvas (about 1 % of the height) in the older gaming style. Newer guides say avoid heavy outlines and use a soft shadow.
112. Shadow: drop shadow at about 75 % opacity with a small offset "so it looks part of the thumbnail"; a 2 px shadow is enough for white text on most photos; on busy pictures a heavier one, set by hand.
113. The "3D" look: a shadow under the text plus a glow on the key word. The block look: a black copy stepped down 2 px several times.
114. Gloss: a gradient overlay, a white inner glow in Overlay, diagonal light stripes clipped to the letters, or a grunge texture clipped in for documentaries.
115. Boxes: a white rounded box with dark text for a name tag; a yellow underline with round ends under the key words; a hand-drawn red underline.
116. Tilt and size show order: the most important card or word is the biggest, tilted a little, on top.
117. Placement: in the open part of the background, inside a 5 % margin, not in the lower third, never in the bottom-right corner.
118. The text adds to the title; it does not repeat it. Clear beats clever.
119. Let image models write text only for things inside the scene (a screen, a sign); cut it out and skew it onto the surface. Set headline text by hand.
120. Make one version with text and one without, and test both.

---

## 7. Composition

121. Sketch first. Ten rough ideas, keep the best three, then build one. Time spent on the idea is time saved in design.
122. Count the assets. A strong thumbnail can have four: the person, the subject, the text, a small logo.
123. The face close to the camera and as large as the frame allows; the body may run off the edge.
124. Face size, two opinions: a quarter to a third of the frame; or at least half the height.
125. Rule of thirds: the focal point (the eyes) on one of the four crossing points. Some pros lay a golden spiral over the canvas as a guide.
126. Fill empty space with the things that matter, made bigger, not with background detail.
127. The logo is never the main thing; small, in a corner.
128. Eye line: choose the photo whose eyes look at the text or the object. A wrong eye line weakens the whole picture.
129. Decide what the viewer sees first, second, third. If that is unclear, the layout is not done.
130. Time stamp: keep the bottom-right corner clear, about 215 x 100 px on a 1280 x 720 canvas (16.8 % x 13.9 %). Keep everything important 5 % inside every edge. A small badge can also sit bottom-left.
131. Arrows: they help when they show a change or a direction (from this to that, pattern onto shirt). One simple arrow, one colour (yellow). At most one or two arrows or circles in total.
132. An arrow that points at nothing, or a blur used only to tease, "feels a little bit cheap".
133. Keep the same look across videos (same backdrop, fonts, colours) so viewers know the channel at a glance.

---

## 8. Step order and final checklist

Order from blank canvas to export (the common path of the designers read):
134. Idea and rough sketch; title written with it.
135. Canvas 1280 x 720 or 1920 x 1080 (some work at 3840 x 2160 and scale down), sRGB, 8-bit.
136. Gather assets; every object on its own layer; real photos for the key objects, generated pictures for backgrounds.
137. Prepare the face photo: upscale if soft, cut out, check on black.
138. Background first: base colour, backdrop, darken, desaturate, blur.
139. Place the subject and the objects; fix perspective and scale.
140. Fit each element: brightness, colour, ambient colour.
141. Shadows: cast, contact, on the subject.
142. Face retouch (topic 2). Some do it before placing, on a black background.
143. Light: glow behind, rim light, highlights, bloom.
144. Text and graphic marks.
145. Particles, foreground blur, atmosphere.
146. Merge to one layer; whole-image Camera Raw: grade, vignette, grain; optional high-pass on the face.
147. Optional: upscale the finished image for extra detail, then paint the real face back in.
148. Save versions as v1, v2, v3; pros make 4 to 9 for one video.

Final checklist:
149. Zoom all the way out: can you still read the text and see the face?
150. The 2-second test: look for two seconds, look away. Can you say what the video is about?
151. The squint test: blur your eyes at normal size. Is the subject still clear?
152. The grey test: view without colour. Does the subject still separate from the background?
153. Preview at about 150 px wide (one guide says 120 px on a phone), and in a feed mock-up among other thumbnails.
154. Show it to someone of another generation: do they understand it?
155. Bottom-right corner clear; 5 % margins kept.
156. Export JPG at 85-90 % quality, sRGB, profile embedded; sharpen on downscale (bicubic sharper). Keep it under 2 MB to be safe; a typical file is 150-600 kB.

---

## 9. Amateur mistakes the pros point out

157. Light on the face from one side, light in the scene from the other.
158. A person brighter and more colourful than the scene they stand in, with no colour of the scene on them.
159. No contact shadow: "it looks like the leg is in the air".
160. Pure black shadows.
161. A razor-sharp cut-out on a soft or blurred background; no shared grain.
162. Green or blue spill left on skin and hair edges; the hard edge of a pasted texture left visible.
163. A rim light traced evenly round the whole outline; a glow with no light source.
164. Skin smoothed over eyes, brows and hair; teeth and eyes glowing white in a "real" style.
165. Trusting an upscaler or image model with the face: it changes eyes and expression. Always repair from the real photo.
166. Too many things; filling space with background clutter; the logo as the biggest thing.
167. The least interesting part of the video as the picture.
168. Text that cannot be read small; thin fonts; many fonts.
169. Before on the right and after on the left.
170. A thumbnail that only people who already know the channel understand.
171. A frame from the video where a real photo was possible.
172. Falling in love with your own design: test it on someone else.
173. Showing something that does not happen in the video.

---

## 10. AI-made parts

174. The common 2026 path: a chat model writes the picture prompt; an image model makes the scene from the prompt plus two or three reference photos of the person; Photoshop finishes it.
175. Feed screenshots of bad results back to the chat model and ask what is wrong; it fixes the prompt better than words alone.
176. Generate several pictures from the same prompt and combine the best parts (the scene from one, a hand from another, a laptop from a third). Same prompt means same light, so the parts fit.
177. Real things for key objects, generated things for backgrounds and for what cannot be photographed. "Generally for these types of things it's best to use the real imagery."
178. Generate the scene without people and leave open space for the text, then composite the real person.
179. Composite the creator's real face into the generated scene; a generated likeness often does not look like the person and costs trust.
180. Relighting a real face: ask the image model to change only the light ("midday outdoor direct sun, soft shadows on the face, change nothing else about the man"), then check the face against the original.
181. Upscaling: run the face or the finished image through a creative upscaler at low strength (one tool's "creativity 4"; input under 5 megapixels) for skin and light detail. Put the original under it and paint the original back wherever eyes, mouth, wrinkles or expression changed.
182. A designer shrinks the face photo (1000 x 1000) before upscaling on purpose: the upscaler then invents the crisp texture the look needs.
183. Remove the background before asking for a clothing change by generative fill; with the old background in view the model keeps copying its camera angle.
184. Generative fill on a selection changes only that region and keeps layers, so it is safer than regenerating the whole picture. Uses: remove an object, extend the background, change a shirt, turn the gaze to the camera, rebuild a neck join.
185. After every AI step: repaint the shadows the step removed, and run the normal fitting steps of topic 1. The AI part is an asset, not a finished picture.
186. Image models are still weak at headline text.

---

## What code can do of this

Each line is a designer step turned into an operation on pixels. Values marked (my value) are starting points of mine; the rest come from the rules above. Sizes are for a 1280 x 720 canvas.

Fitting a pasted face or person (topic 1):
- Brightness match (rules 7-10): work on L of LAB only. Measure the 2nd, 50th and 98th percentile of L in the scene region around the paste, and in the paste. Build a three-point curve that maps the paste's three values onto the scene's. Apply to L only.
- Colour match (12, 15): sample the mean a,b of the scene's darkest 10 % and brightest 10 % near the paste. Shift the paste's a,b toward those two colours, weighted by each pixel's L (dark pixels take the shadow tint, bright pixels the highlight tint). Strength 70 %.
- Simpler global version: LAB mean and standard-deviation transfer on a and b, at 40-70 % strength (my value), never 100 %: it must keep skin looking like skin.
- Ambient colour (14): Gaussian-blur the scene until no detail is left (sigma about 5 % of the width, my value), read its a,b under the paste, blend into the paste's a,b at 25-40 %. L untouched.
- Saturation match (17): scale the paste's chroma so its median chroma is no more than about 1.2 times the scene's (my value).
- Sharpness match (19-20): compare the variance of the Laplacian inside the paste and in the scene next to it. Blur the sharper one (Gaussian 0.5-1.5 px) until they are close.
- Shared grain (21-22): at the very end add one monochrome Gaussian noise layer to the whole image, sigma about 2-3 levels out of 255 (my value). It must be added after all blurs.
- Edge (25-27): erode the mask by 1 px, then feather it with a 0.8-1 px Gaussian. Composite with the alpha, not a hard cut.
- Defringe (28-29): in a 2-3 px band inside the mask edge, replace a,b with the a,b of pixels 4-6 px further inside (my value for the distances); pull L of light halo pixels in dark hair down toward the inner hair.
- Contact shadow (33-36): shadow = mask shifted away from the light and blurred; multiply the scene by it. Two passes: a wide soft one (blur about 30 px, 50 %) and a tight dark one hugging the contact line (blur about 2 px, 65 %). Tint with the scene's own shadow colour, not black.
- Shadow on the subject (34, 37): under a chin, collar or strap, multiply the paste by a soft dark band at about 46-50 %.
- Neck join (38): compare mean L and a,b of the lower face and the neck; shift the neck (or the face) so they meet; blend the seam with a soft 6-10 px alpha ramp (my value) or Poisson blending; then add the under-chin shadow.
- Light wrap (41-45): ring = dilate(mask, 2 px) minus erode(mask, 5 px), limited to inside the mask. wrap = blurred scene (4 px on the ring, scene itself blurred first). result = screen(paste, wrap * ring) at 40 %. Weight the ring by how much each edge faces the light. In dark scenes use soft-light instead.

Face retouch (topic 2), with a face-parsing mask for skin, eyes, teeth, brows, lips, hair:
- Even light (49): lift shadows (gamma on L below mid), lower global contrast about 10-15 % (my value).
- Skin smoothing (57-58): split into low and high frequency (Gaussian sigma 3-5 px, my value); smooth only the mid band on skin pixels; keep 100 % of the finest detail; exclude eyes, brows, lips, teeth, hair. Blend at 50-75 %.
- Eyes and teeth (52): inside those masks set chroma toward 0 and raise L by about 25 levels, blended at 65 %; keep the iris and pupil out.
- Dodge and burn (54-55): a program cannot paint by taste, but it can deepen what is there: add k * (L blurred at 10 px - L blurred at 40 px) to L on the face, k about 0.3-0.5 (my value). This brightens raised forms and darkens hollows. Optionally place fixed soft spots from face landmarks: nose bridge, cheekbones, under-eyes up; nose sides, jawline, brows down.
- Skin colour (50, 59): raise L and chroma a little for hues in the red-orange range; pull yellow and magenta chroma down.
- Dehaze +16 (49) is roughly: subtract a small haze floor and stretch contrast about 5-8 % (my value).
- Texture / clarity (60, 62): unsharp mask at two scales. "Texture": radius 2-4 px, amount 20-40 %. "Clarity": radius 30-60 px, amount 10-20 %, and near 0 on faces (my values). Watch for halos.
- High-pass sharpening (61): hp = image - Gaussian(image, 1.5-3 px); add hp * 1.0-1.5 to the face region only (my values); judge it on a 320 px wide copy.

Light, depth, finish (topics 3-5):
- Rim light (67-73): rim = (mask - erode(mask, w)) * max(0, edge normal . light direction), w from 3 to 12 px varying with that dot product; blur 2 px. Apply as exposure: pixel * (1 + gain * rim) in linear light, tinted with the accent colour. Bloom: add Gaussian(rim, 15 px) * 0.3 (my values).
- Glow behind (77): add a radial gradient of the accent colour, then a smaller white one, to the background layer before the subject is composited.
- Background (81, 83, 93): chroma * 0.6-0.8, L * 0.7-0.85 (my values), Gaussian blur about 6 px at 1280 wide (9 px at 1920 in the source). Zoom blur for energy.
- Global finish (96-99), on the flattened image without text: one S-curve, vibrance, split tone (shadows toward teal, highlights toward orange by 3-6 units of a,b, my value), vignette darkening corners 10-20 % (my value), grain. Or apply a 3D LUT at 50 %. Then draw the text.
- Text (103-117): render with a heavy font; stroke about 1 % of the height if the style wants one; drop shadow 75 % opacity, offset 2-6 px; test WCAG-style contrast against the pixels behind it; refuse any box that overlaps x > 1065, y > 620 (the time stamp) or leaves the 64 / 36 px margins.

Checks a program can run (topic 8):
- Shrink to 150 px wide and to 320 px wide and save both for a look.
- Grey test: mean L of the subject mask against mean L of a ring around it; flag a difference under about 15 levels (my value).
- Squint test: Gaussian blur of sigma about 2 % of the width, then the same contrast check.
- Seam test: along the paste edge, compare mean L, a, b and Laplacian variance inside and outside a 10 px band; large jumps mean topic 1 is not finished.
- Time-stamp and margin overlap of faces (from a face detector) and text boxes.
- File: JPG quality 85-90, sRGB, under 2 MB.

What code cannot do alone: choose the light direction of a photo with certainty, paint highlights with taste, judge an expression, or tell whether the face still looks like the owner. Those need a look at the result (the picture reader) and, for likeness, the owner.

---

## Gaps

- Nobody gave numbers for: vignette strength, text size as a share of the height, saturation level, rim width, or
  light-wrap width relative to the picture. The values offered for these are marked (my value).
- Light-wrap and shadow pixel values come from tutorials on photos of unknown size; scale by eye.
- The numbers were heard in automatic subtitles: a slider value heard wrong is possible. Where two teachers disagree
  (brush flow 1-2 % against 10 %), both are given.
- The corner sizes for the time stamp differ between guides (120 x 60 px up to 250 px); the larger is used here.
