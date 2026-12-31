# The words for a drawn scene

Read this before `ideas.json` is written (the skill, step 2). Everything here was tried on this computer in December 2026,
about 60 pictures for two characters of a game, most of them bad. `python run.py idea` builds the words this way by itself; read
why, so that what you write into the page fits.

## The order that worked
1. **The place's real picture first** (`faces --game "<game>" --place "<place>"`, or a photo). It goes to the picture model as its
   guide. Without it "a house on stilts" became a wooden cabin; the game's house is glass and steel.
2. **The scene without people.** The event, large, on one side; the other third empty sky or ground for the person.
3. **The same scene with a stand-in**, a body in the right clothes and pose. Two guides: the finished scene, and the picture of the
   real head. The stand-in's head must face **as that picture does**: "turned and tilted exactly as in the second picture".
4. **The scene made larger** (`lift --scene`), then **the real head goes on last** (`headset`), at full size.
   **Surer, when a real picture has the feeling already** (31 Dec 2026): the real figure is laid roughly into the scene first, that rough
   picture is the model's only guide, and the real head goes back over its own drawing (`headset --twin`). The drawn head can't be turned
   another way, and neck and collar are his own.
5. **Words, numbers, signs** by the recipe (its `print` layer). The picture model cannot write; ask for blank signs and blank paper.

## Words that work
| Say | Not |
|---|---|
| what happens: "breaks off the cliff and tips over at a steep angle, half fallen" | "epic", "dramatic YouTube thumbnail" |
| where: "in the right half; the left third is only open sky" | nothing about the place: the event lands behind the person |
| the look: "realistic 3D video game graphics, exactly the look of <the game> while it is played. Not a drawing, not a cartoon" | "game art", "official artwork": that gives a cartoon |
| the light, its side and colour, for the scene AND for the body | "strong light" |
| what the body does: "both hands on top of the head, elbows out, the face fully visible" | hands or a phone in front of the face: nothing can be set there |
| "keep the first picture as it is: ..." and name what must stay | a new description of the whole scene in the second step |
| "blank white board" | the words that should stand on it |

## Never
- **Never say what a known face looks like.** "Stubble" drew a beard, "45 years old, square jaw" another man. Say only what he
  does. (`idea` refuses such words.)
- **Never let the model draw or change a known face**: not from guides, not with "change only his expression". Every try was a
  lookalike (0.52 to 0.79 against a mark of 0.77), however good it looked.
- **No soft pass of the model over a finished picture with a known face in it.** At strength 0.16 the face was somebody else.
- **No key art as a guide for a face** in a game that looks real while it is played.

## The feeling
- One feeling a face, and it must fit what the body does. Hands on the head with a shut mouth reads as "tired".
- **A real picture that has the feeling is always better** than a moved one: real teeth, real wrinkles.
- **Shock:** the shouting mouth with teeth, and wide eyes. The round open mouth without teeth stretches the face like rubber.
- **Fear alone reads as shock.** It needs a hand, the light, or the thing he is afraid of.
- **A grin** of a head that is turned away gets sly. Good for a trick, bad for joy.

## What still gives a picture away
- **The head's own light.** `headset` gives it the scene's side and colour, but it cannot throw a hard shadow of a nose or an arm.
  So choose a soft light (evening, haze, a cloudy sky) more often than a hard noon sun or one lamp from the side.
- **A head from a dark still in front of something bright.** Its dark side becomes a hard black shape, and the neck keeps the light of the
  other place: let the dark side of the head go into a dark part of the ground, and give the neck a soft shadow under the chin (`light`, mode `shade`).
- **A head turned another way than the neck.** `headset` says by how many degrees. Turn the character's head to the body (`feel --turn`),
  a little: every step costs likeness (0.86 moved and turned, 0.79 in the finished thumbnail, against a mark of 0.75).
- **The wrong clothes.** Start from a picture of the same mission or scene: it has the clothes and the hair of that moment, and its
  colour of shirt goes into the words for the stand-in.
- **The neck and the ears** when the drawn head was larger than the real one: something of it looks out. Another `--seed`.
- **Hands.** Count the fingers at full size.
- **A crowd of small things** (planks, dust, sparks) hides the one thing. At phone size only the biggest counts.
