# Layouts

Layouts seen working on big channels in December 2026 (15 film, gaming and anime channels, about 130 thumbnails
looked at as pictures), and which ones Gravity can build today. A layout is a start, not a rule: the idea chooses it.

| # | Layout | When | What is in it | Gravity today |
|---|---|---|---|---|
| 1 | Face and the thing | reviews, reactions, "what is that" | a big face on one side, ONE thing on the other (a villain's mask, a product, a monster), soft dark background, 0-4 words low on the face's side | yes: `recipes/face-and-thing.json` |
| 2 | Two faces | hero against villain, a comparison | two real close-ups from stills, facing each other, melted into each other in the middle | yes: `recipes/two-stills.json` |
| 3 | The what-if scene | theories, explainers | one invented scene with 1-2 big faces, one colour, no words | partly: the scene from the picture model, the heads real (`scene`, `headset`, `blend`) |
| 4 | One word on a strip | news, a death, a leak | a scene and one giant word, yellow on a black strip | yes: a `picture` layer and one word |
| 5 | The host holds the poster | reviews | the film's poster as a print, a tilted banner, the host's verdict face at the side | not yet (needs a hand photo from the face bank) |
| 6 | The host inside the scene | big explainers, story games | the host is an actor in the scene: hands on a thing, a look at a character | partly: as layout 3 |
| 7 | Reaction corner | daily news | the scene on two thirds, the host's reaction bottom right corner, a two-line box top right | yes: `picture` + `person` (keep the corner rule in mind) |
| 8 | Leak grid | leaks | four raw screenshots, no words | not yet (simple to add: four `picture` layers work today) |
| 9 | A subtitle line | a line of dialogue as the hook | a film-like frame and one subtitle line | yes: a `picture` layer and one `outline` word line |
| 10 | Series template | a game series, a live stream series | the same frame every episode: a top strip with the game's logo, the episode number, the host at the side over a bright scene | not yet (needs a logo layer and the number; planned with the gaming work) |
| 11 | Face right, thing left, words low left | gaming, live streams | the host's face as tall as the frame on the right, one thing on the left, 2-4 words bottom left, often an emoji | yes: layout 1 mirrored (`light_from: "left"`) |
| 12 | A giant against a tiny one | power against courage, "who wins" | one real close-up fills the frame, the other one stands small before it; no words needed | yes: `recipes/giant-and-tiny.json` |
| 13 | Half a head | a villain, a secret, a verdict | a face cut by the frame fills one half, the other half nearly empty, 0-2 words | yes: `recipes/half-head.json` (needs a still of 1920 dots or more) |
| 14 | Everything grey but one | "the only one who", a return, a death | the whole scene without colour, one thing or face with it | yes: `recipes/grey-but-one.json` |
| 15 | Strips, 1 against N | one against a team, a ranking | one big in front, 2-4 faces in strips beside him | yes: `recipes/strips-one-against-many.json` |

The counts behind these (which layouts the most watched Hindi film and gaming videos use, and how a live stream's
thumbnail differs from a video's) are in [what-works-india.md](what-works-india.md), sections 3 and 4. One more
layout from there: **the trio** (one big figure in the centre, a smaller face or a round ringed picture on each side,
3 words at the bottom): three `picture` layers and one word line; it needs no host.

## What the designers do (80 of their posts studied)

- They sketch first: an outline per figure, a cross on each face for where it looks, notes for the prop, the light
  and the feeling, and a background kept plain on purpose.
- Then the scene is made with a blank or stand-in face, in the right clothes, pose and light; the real face goes on
  after; about a tenth is finished by hand.
- Nearly always three depths: something very near the camera (an open hand, a fist, a weapon), the face, a soft
  simple background.
- Their words sit in a rounded, slightly tilted bar: yellow with black letters, or black with bright letters.
  Never the title.

## Recipes for a layout

A recipe is a small text file (`docs/recipes.md`). Copy the nearest one from `recipes/`, put the pictures beside it,
change the places and sizes, build, check, look, change again. Two or three rounds are normal.
