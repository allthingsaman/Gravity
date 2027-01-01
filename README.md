# Gravity

**Thumbnails that pull the eye and hold it, made on your own computer.**

Gravity works inside Claude Code. You say "make a thumbnail for this video"; it reads what the video is about,
thinks of ideas, finds real pictures (the film's or game's official stills, your own face), builds the thumbnails,
checks them the way a viewer sees them (small, on a phone, between other thumbnails), lets a fresh critic give a mark, and
shows you only what is good enough. Three different ideas: one without your face, one with it, and one that rides a trend of the moment.
You put all three into YouTube's own test, and the audience decides.

It is part of the Vishwakarma family of creator tools. A video edited there hands over what it already understood
(the title, the main point, who is in it, your expressions), so you explain nothing twice.

## What it does today (0.9.0)

- **Knows the video:** reads the edit's folder: the title, the main point, the mood, the strongest lines, every
  film and character named.
- **Real pictures only for real people:** official posters and stills of a film or show, numbered on a sheet to
  choose from. An actor or a character is never drawn by a model.
- **A game's character, really him:** the maker's own pictures of a character, sorted by feeling and size. The feeling your idea needs
  (shock, anger, a grin) comes from a real picture, or a real picture is moved, never drawn anew. Then two tests: a
  number from code, and a fresh pair of eyes that gets two faces and no name. Not him = you never see it.
- **A scene that does not exist:** the place of the game as guide, the event, a body in the right pose, and the real head set on
  it, in the same light, with the same sharpness and grain.
- **No broken faces:** code looks at every face that is laid in, yours, an actor's or a game's: a piece of the hair missing, a blurred face or
  hand, a photo that ends too early and would be stretched, a dark face in front of something bright. Then the build stops and says what
  to change. Where code cannot be sure (a cap, long hair, arms around the head) it asks the critic instead of stopping.
- **Thinks before it draws:** the idea in one sentence, the feeling, the one thing that tells the story, what the video really shows.
  Something missing = nothing is drawn.
- **Your real face:** the frames where your feeling was strongest, cut out cleanly, lit like the scene.
- **One picture, not a collage:** a builder that follows working designers' craft: brightness first, then colour,
  the scene's light on one side, a background with depth, one finish over everything, the words last. Since 0.7.0 it looks at the background and gives every part
  the light of the place, the same grain and the same black by itself, and a wide picture in a high cover keeps its own ground.
- **A thumbnail is a recipe:** a small text file beside its pictures. Change a word or a place and build again in
  seconds; the same recipe always gives the same picture.
- **Finish it by hand:** a page on your own computer where you drag, enlarge and mirror the pieces, change the words, and see it at phone size at once. What you see is
  what is saved; the first version stays.
- **Checks before you look:** at phone size among other channels' thumbnails, in grey, tiny; the face's size, the
  brightness, the words' size, the corner where the video's length sits, words that repeat the title.
- **A blind critic with a mark:** a fresh helper that knows what the video is about, not the idea. First question: does this
  thumbnail suit this video? Under 8.5 of 10 it is fixed, at most three times; still under, you get one honest message
  instead of a weak picture.
- **A cover for a Short or Reel:** laid out new in 9:16, never a thumbnail squeezed. It takes the finished clip, finds its best frames (sharp, a
  strong feeling, eyes to the viewer, no screen in the glasses), and makes the frame itself or a designed cover, with your face and the words where no app cuts them off. The check
  shows it on a channel's page, in a search and as a square, between covers that somebody really made.
- **A graphic cover, where it suits:** one character cut out on one colour with rays, and a soft light around the figure, like a poster. It is never there by itself: a recipe
  asks for it, or you move a slider. Never white, never in a picture that should look like one photo.
- **A picture model on your graphics card** (4 GB is enough) for what no real picture can give: a place, smoke, a
  prop. Nothing is sent anywhere.
- **The trend of the week:** what India talks about right now (memes about the video's own film or game, the
  gaming videos trending on YouTube, the top searches), read fresh for every video, for the third thumbnail.
- **Knows what works in India:** the most watched thumbnails of big Hindi film and gaming channels, looked at as
  pictures, and what the studies do and do not show.
- **Three titles and a description:** each title takes another road (the moment, what people search, a question), is true
  to a line of the video and goes with one of the three thumbnails. Code checks YouTube's limits and the rules, and makes
  a page with copy buttons.
- **It learns:** your verdict and every test's result are written down and read before the next thumbnail. It asks for the
  result of YouTube's test once, when it can be over.

**What it cannot do yet, honestly:**
- **9.5 is the goal, not a promise.** You see a thumbnail from 8.5 on, with its mark and what is missing. Sometimes the message will be "the best was 8".
- The light on a head that was set in follows the scene's side and colour, but not hard shadows. Close up, the join can be seen in some
  pictures; a soft evening light hides it, a hard sun does not.
- "One picture" makes the parts of one photo; it does not make two people look at each other, and it takes no grain away from a very grainy still.
- The guards against broken faces measure sharpness, shape and light. They do not see everything: a strange finger or a wrong
  shadow is still the critic's work, and yours.
- A moved face gets teeth that are invented, and no new wrinkles. A real picture with the feeling is better.
- Your own face: only from your own photos, as they are. The face bank from a posed clip is not built yet.
- Nobody has measured that a cover brings a Short or Reel more views: it makes your page look good, no more is promised. Instagram takes only a
  frame of the video, not a designed picture.
- A glow makes a figure stand out. Nobody has measured that it brings views either: of 99 designed covers we counted, 22 have a light or a line around the figure.
- No series layout for games and live streams.

## Start

```
python install.py
python run.py
```

Then open Claude Code in this folder and say: **make a thumbnail for <your video>**, or **write the titles for
<your video>**.

- [docs/installation.md](docs/installation.md): the tools and where they go
- [docs/usage.md](docs/usage.md): every command
- [knowledge/vertical.md](knowledge/vertical.md): covers for Shorts and Reels, and what nobody has proven about them
- [docs/recipes.md](docs/recipes.md): how a thumbnail is written down
- [docs/face-bank-guide.md](docs/face-bank-guide.md): how to record your expressions once
- [knowledge/](knowledge/): the designer's rules, the craft handbook, layouts, YouTube's facts, the lessons

## What it will not do

- Promise views. Nobody can.
- Draw a real person, or give one a feeling they don't have in the picture. Real people are real pictures.
- Send your photos anywhere. Everything runs on your computer; only the film database is asked for a film's
  pictures by the film's name, and a game's own pages for the game's pictures.

Film stills and posters belong to their owners; in a review they are used as fair use / fair dealing, which is
decided case by case. Gravity warns, you decide.
