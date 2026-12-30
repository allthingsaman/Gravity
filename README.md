# Gravity

**Thumbnails that pull the eye and hold it, made on your own computer.**

Gravity works inside Claude Code. You say "make a thumbnail for this video"; it reads what the video is about,
thinks of ideas, finds real pictures (the film's or game's official stills, your own face), builds the thumbnails,
checks them the way a viewer sees them (small, on a phone, between other thumbnails), lets a fresh critic look, and
shows you three different ideas: one without your face, one with it, and one that rides a trend of the moment.
You put all three into YouTube's own test, and the audience decides.

It is part of the Vishwakarma family of creator tools. A video edited there hands over what it already understood
(the title, the main point, who is in it, your expressions), so you explain nothing twice.

## What it does today (0.3.0)

- **Knows the video:** reads the edit's folder: the title, the main point, the mood, the strongest lines, every
  film and character named.
- **Real pictures only for real people:** official posters and stills of a film or show, numbered on a sheet to
  choose from. An actor or a character is never drawn by a model.
- **Your real face:** the frames where your feeling was strongest, cut out cleanly, lit like the scene.
- **One picture, not a collage:** a builder that follows working designers' craft: brightness first, then colour,
  the scene's light on one side, a background with depth, one finish over everything, the words last.
- **A thumbnail is a recipe:** a small text file beside its pictures. Change a word or a place and build again in
  seconds; the same recipe always gives the same picture.
- **Checks before you look:** at phone size among other channels' thumbnails, in grey, tiny; the face's size, the
  brightness, the words' size, the corner where the video's length sits, words that repeat the title.
- **A blind critic:** a fresh helper that is not told the idea and says what a viewer would see.
- **A picture model on your graphics card** (4 GB is enough) for what no real picture can give: a place, smoke, a
  prop. Nothing is sent anywhere.
- **The trend of the week:** what India talks about right now (memes about the video's own film or game, the
  gaming videos trending on YouTube, the top searches), read fresh for every video, for the third thumbnail.
- **Knows what works in India:** the most watched thumbnails of big Hindi film and gaming channels, looked at as
  pictures, and what the studies do and do not show.
- **Three titles and a description:** each title takes another road (the moment, what people search, a question), is true
  to a line of the video and goes with one of the three thumbnails. Code checks YouTube's limits and the rules, and makes
  a page with copy buttons.
- **It learns:** your verdict and every test's result are written down and read before the next thumbnail.

Not yet: the face bank from a posed clip, the series layout for games and live streams.

## Start

```
python install.py
python run.py
```

Then open Claude Code in this folder and say: **make a thumbnail for <your video>**, or **write the titles for
<your video>**.

- [docs/installation.md](docs/installation.md): the tools and where they go
- [docs/usage.md](docs/usage.md): every command
- [docs/recipes.md](docs/recipes.md): how a thumbnail is written down
- [docs/face-bank-guide.md](docs/face-bank-guide.md): how to record your expressions once
- [knowledge/](knowledge/): the designer's rules, the craft handbook, layouts, YouTube's facts, the lessons

## What it will not do

- Promise views. Nobody can.
- Draw a real person. Real people are real pictures.
- Send your photos anywhere. Everything runs on your computer; only the film database is asked for a film's
  pictures by the film's name.

Film stills and posters belong to their owners; in a review they are used as fair use / fair dealing, which is
decided case by case. Gravity warns, you decide.
