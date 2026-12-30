---
name: write-titles
description: Write the YouTube titles and the description for one video with Gravity. Three titles with three different angles, each paired with one of the three thumbnails and each true to a line of the video, a description whose first two lines say what the video is, chapters, hashtags and tags; checks them against YouTube's limits and the rules, and makes a page with copy buttons. Use when the owner says "write the titles", "a better title for <video>", "title and description for <video>", "I don't like the title", "other titles", when a thumbnail is asked for and the video has no title yet, or when a title test ended.
---

# Write the titles and the description

Read first, every time:
1. `knowledge/packaging-playbook.md` (the rules; the numbers behind them are in `knowledge/packaging.md`);
2. `knowledge/lessons.md`, the part "Titles" (what he liked and what the tests said);
3. `CLAUDE.local.md` if it exists: his wishes come first.

Everything is written into the video's thumbnail folder, `<the EditKaro project>/final/thumbnail/`. Nothing of it goes
into this repo, and nothing else in EditKaro's folder is changed. Speak to him in simple words.

## Step 1: know the video
- `python run.py texts "<project folder>"` writes `texts-input.md`: what the video is about, the thumbnails there are
  with their words, the texts written so far, and every line he says in the finished video with its number and time.
  **Read all the lines.** The best title is nearly always something that happens or is said there, not the summary.
- For a gaming video look at the pictures of the moments you think of (`python run.py frame <video> <seconds> <out.png>`):
  did it really happen as the line sounds? A game's character may have said it.
- A video that was not edited with EditKaro: ask once for the point of the video, its strongest moments and who it is for.

## Step 2: find the moments, then the titles
- Write down 6 to 10 moments for yourself: what is strange, funny, lost, at stake, or finally decided. Each with its line.
- From the best of them write about ten titles, in the video's language. Say each aloud as he would tell it to a friend.
  Throw away what explains, what could stand on any video, and what gives the ending away.
- Keep **three with three angles** (the playbook's table). For a film one is the plain searched title.
  Let their lengths differ. Put the one you would bet on first: with no winner in the test, the first one stays.
- **Pair each with a thumbnail** (`without-face`, `with-face`, `trend`): the picture shows one half, the title says the
  other. Thumbnails already made: choose the title that fits each. Not made yet: write in one line what the picture
  should show, for the make-thumbnail skill.

## Step 3: the description
- In the language he chose (settings `texts.description_language`). The first two lines say what the video is, with the
  game's or film's name; they may be funny. Then a few short lines, one question to the viewer, his fixed line about the
  channel. No ending given away. No chapters, credits or hashtags in the text: they are added.
- Chapters by line number (`{"at": "L46", "title": "3 stars already"}`), as small hooks. The first starts at 0:00.
- Up to 3 hashtags; tags in a minute.

## Step 4: write and check
- Write `texts.json` (the shape is in `docs/usage.md`, "Titles and the description"), every title with `angle`, `thumbnail`
  and `from` (the line its promise comes from).
- `python run.py texts "<project folder>" --check`. Change every `MUST`. Read every `LOOK` and decide: change it, or know
  why it stays. **Read the line printed beside each title: does the video keep that promise?**
- **A stranger reads them:** one fresh `gravity-title-reader` helper gets the three titles in mixed order and two or three
  sentences on what is in the video, nothing else. Change what it finds unclear or doubtful; its own wordings are ideas,
  not orders (it knows the video from three sentences: check each word against the lines). One round.
- The check then makes `texts.html` (his page) and `post-texts.json` (what EditKaro's `post` can take).

## Step 5: show him
- The three titles in your message, each with its angle, its thumbnail and the moment it comes from; which one goes first
  and why; what is weak. Then the page as a link he can click.
- He tests all three with their thumbnails in YouTube Studio (the page says how). Never promise views.
- He doesn't like one: ask nothing back, give three others with another idea, not the same one in other words.
- A video that is already in PostKaro or on YouTube keeps its texts until he says so.

## Step 6: learn
- His verdict or a test's result: a row in `knowledge/lessons.md`, "Titles", in the same turn (no names of other
  channels). A wish of his own goes into `CLAUDE.local.md` in his words. A rule for every video needs his yes.
