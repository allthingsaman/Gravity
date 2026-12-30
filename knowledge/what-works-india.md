# What works in India (December 2026)

Read this in step 2 of every thumbnail. It holds what was SEEN on big Hindi channels and what was MEASURED by
studies, and says plainly how far each can be trusted. The owner's rule: what the audience clicks decides, not what
we like (rule 28). The full studies, with the channels' names, numbers per thumbnail and links, are in his private
research folder (`reports/india-*.md`). Check again every few months: `python run.py channel` fetches fresh sheets.

## 0. How far to trust this

- **Nobody has measured India.** No public count links thumbnail design to clicks for Hindi channels. "Indian viewers
  click busier, louder thumbnails" is said by sellers of thumbnail tools and measured by nobody. Common in the feed is
  not proof of what wins.
- **What we have instead:** (a) the 24 most watched recent thumbnails of each of five big Hindi film channels and
  seven big Hindi gaming channels, looked at one by one as pictures, the best eight against the rest; (b) the big
  world-wide counts ([youtube-facts.md](youtube-facts.md)); (c) from now on, his own tests: the only real numbers
  for his channel ([lessons.md](lessons.md)).
- The channels' sheets show what big channels do and what their hits look like. They cannot show why a video won.
  Words like "strong" below mean "seen in nearly every channel", not "proven to cause views".

## 1. The first truth: the topic and the day make the hit

- In four of the five film channels the most watched video was the same thing: the review or the ending of the one
  event film of the month. All six videos that got about 3 times their channel's usual views or more were about that
  film.
- The same thumbnail template sat at the top (3.7 times the usual) and at the bottom (1.0) of the same channel. The
  film made the difference, not the template.
- The hits' titles are plain search titles: "<film> Movie Review", "<film> Ending Explained", "Post Credit Scene
  Explained", in the film's first days.
- So: a clean thumbnail makes a good topic easy to click. It does not rescue a topic nobody is looking for. Tell the
  owner this honestly; never promise a hit from a picture.

## 2. Hindi film channels: what nearly all of them do

Seen on five channels, 120 thumbnails.

| What | How often | Does it separate the hits from the rest? |
|---|---|---|
| **The film's best-known face or figure, big, sharp, lit,** in its look from the new film | 118 of 120 | no: everybody does it. Missing it is the mistake |
| **Few words:** 2 to 5, one block; no hit has more than 7 | all five | a little: hits 3.3 words, the rest 4.1 |
| **The words are a reaction or a question, not the title** ("YEH KYA KAR DIYA", "MARR GAYA?", "WHAT HAPPENS NEXT?"). The title names the film; the picture says the feeling | 28 of 40 hits (9 repeat the title, 3 have no words) | not counted for the rest |
| **Hinglish in Latin capitals.** Hindi letters once in 120 | all five | no |
| **One story a picture.** Pictures with several stories (three panels with three captions, stars of different films mixed) never reached a channel's top eight | 13 such pictures, 0 at the top | yes, but those are also smaller topics (news round-ups) |
| **One colour leads,** dark behind, the subject glowing (the film's own colour) | all five | no |
| **One template a channel:** the same letters, the same place for the words, the same place for the host. You know the channel before reading | four of five | no. Its job is to be recognised |
| **The host's face** | three channels always, one sometimes, one never | **no:** on 65 % of hits and 68 % of the rest. The channel with no host at all reached 3.9 times its usual |
| Fewer things in the picture | | **no:** 5.2 things at the top, 5.2 below. Only the six biggest hits are simpler (3.8) |

**What none of them do** (this is where a creator designing for himself goes wrong):
- no sentence of text; no second line that names the kind of video ("Ending Explained", "Honest Review") under a
  hook. When those words are there, they are the only words;
- almost no arrows: about 7 pictures in 120, and the arrow points at something small you would miss, never at the
  biggest face;
- no mix of letter styles: one heavy font, at most two or three colours inside the one block;
- no soft or blurry picture, no screenshot of a website, no wall of logos;
- no "HINDI" flag, no channel name in words.

**When the host is there** he is never neutral (shock, tears, disgust, a face-palm): his face is the verdict. Size
goes from the whole height of the frame down to a small figure whose hands and pose do the work. A trick worth a
try: the host dressed or lit into the film's world (the film's colour in his eyes, a costume); 4 of 8 such pictures
were among their channel's top three. Too few to call it a rule.

## 3. Three layouts the hits use (film)

1. **Film figure and host reaction** (about 22 of 40 hits): the film's character on the left two thirds, the host
   reacting on the right, one block of 2-4 words in the channel's fixed place. The safe standard; as common among the
   ordinary videos. Gravity: `recipes/face-and-thing.json`.
2. **The trio** (about 7 of 40, and 3 of the 6 biggest hits): one big figure in the centre, a smaller face or a
   round ringed picture on each side, 3 words at the bottom. Needs no host. Gravity: three `picture` layers.
3. **One or two huge faces, 0-3 words** (about 5 of 40): a face filling the frame with a strong feeling (tears,
   shock). Gravity: `recipes/two-stills.json` or one `picture`.

**For the three versions:** without his face = the trio or the huge face; with his face = figure and reaction; the
trend one = [trends.md](trends.md), or one of the formats that repeat on these channels right now: the host holding
the film's poster like a review card; a "leak look" (rough stills on purpose); a subtitle line on a film still, like
a paused scene; one face hidden by pixels as a mystery; a crying face or crying emoji; one huge face with no words.

## 4. Hindi gaming channels and live streams

Seen on seven channels, 168 thumbnails, and one channel's 24 live streams. The owner's face is the usual
choice on his gaming and live thumbnails, not a rule: these seven channels always show the host, world-wide only about
one gaming thumbnail in five shows a real face, and one of his three is always without it (30 Dec 2026).

| What | How often | Does it separate the hits from the rest? |
|---|---|---|
| **The topic makes the hit:** a new game's first episode, a game's return, a game everyone is playing this week | 7 of 7 | yes, it is the only thing that does |
| **Episode 1 wins, later episodes slide with the same design** (one series: 9.0, 3.2, 2.6, 1.9 times the usual) | 5 of 7 | so the first episode of a series deserves the most work |
| **The host's face on every thumbnail,** one signature feeling, and ONE clear other thing beside it | 7 of 7; no faceless thumbnail in 192 | cannot be told: nobody leaves it out |
| **0 to 4 words, usually 3;** about 5 in 168 have more than 5 | 7 of 7 | no |
| **Latin letters only;** the face lit even in a dark scene | 7 of 7 | no |
| **The game's logo** in a corner | 5 of 7, and every live stream | no. It tells which game at a glance |
| **Bright and full of colour** | 5 of 7 | hardly |
| White and yellow or orange capitals with a dark edge or bar | 4 of 7 | no |
| A bigger face, fewer things, words against no words | | **not visible** |

- **Busy, but only two things are big:** a gaming thumbnail carries 3 to 6 things (logo, number, a badge), yet the
  eye gets the face and the subject. Small things may sit in corners; nothing may compete with the two.
- **None of them do:** a plain screenshot, a sentence, Hindi letters, a pale or empty picture, a group of small
  characters as the subject.
- **Without his face:** no big Hindi gaming channel does it, so there is nothing to learn from them, for or against.
  World-wide a face is on only about half of gaming thumbnails. His test (version 1 against version 2) is the answer.

**A gameplay video:**
- his real cut-out face at the left or right edge, the head 55 to 75 % of the height and about a third of the
  width, one strong feeling, looking at the scene, well lit;
- ONE subject from the game the viewer knows, in the game's real look, doing one thing, on the other 60 to 65 %;
- the game's logo in a top corner; "#7" or "PART 7" in a bottom corner for a series (not the bottom right: rule 22);
- 0 to 3 words (4 at most), thick capitals, white with yellow or orange, a dark edge or bar, never over the face;
- bright; for a horror game a dark scene with a lit face and one warm light.

**A live stream** (seen on one channel only: weaker):
- his face in the centre, the head 45 to 60 %, happy, not shocked, set into the game's world (simple: his cut-out
  over the game's own art);
- one or two of the game's lead characters, or the day's one object;
- a red LIVE badge in one top corner, the game's big logo in the other;
- no words, or 2 to 4 on a special day (the first stream, a challenge);
- bright daylight; no emoji, no arrows, no split screen.
- A scheduled live stream cannot be put into YouTube's test: it gets the one best thumbnail; its recording can be
  tested afterwards.

**Formats that repeat in gaming right now** (for the trend version; look again with `python run.py trends`): the
host standing between a new game's two heroes for its first episode; the host painted into the game's world; a
made-up store page of the game with a DELETE button; an opinion label over the game ("MID GAME"); a dark outline
with a red question mark.

## 5. The owner's own film channel, honestly (his 24 most watched, from 2022)

He said: "I think that we have to put more hooks on the thumbnail... there are lots of cluttered thumbnails". The
count says he is right, and says where the clutter is.

| | His (22 designed ones) | The five big channels |
|---|---|---|
| Words on the picture | about 10 | 3.7 |
| Separate messages | 2 or 3 on almost every one | 1 |
| Letter styles in one picture | 3 (a thin slanted line, a big heavy word, a cyan line at the bottom) | 1 |
| Pictures with arrows | 20 of 22, about 40 arrows | about 7 of 120 |
| A second line that names the kind of video or repeats the title | about 13 of 22 | almost never |
| Soft pictures, screenshots, logo walls | 4 | 0 |
| Things in the picture | 6.9 | 5.2 (the two busiest channels: 6.8 and 6.1) |

- **His clutter is words and arrows, not pictures.** The busy big channels are busy with the film's faces, which the
  eye takes in at once. He has three times the words, three messages where they have one, and arrows pointing at
  the face that is already the biggest thing there.
- **His two most watched videos had no hook on the picture at all:** a plain frame of a leaked scene (83 times his
  usual) and a clean single figure (16 times; a Short). That is the topic working, not the design. It does show
  that hooks on the picture were never what brought his views.
- **What is already good:** one big yellow keyword that reads on a phone; the same yellow and cyan every time, so
  the channel is recognised; mostly one clear face on the right. His best designed ones all have that keyword and a
  face at half the frame's height or more.
- His own best and the rest look alike in every count (8.9 words against 9.5): on his channel too the topic decided
  (endings, post-credit scenes, the next big team film at the top).

**Five changes, the biggest first:**
1. **One message of 2-4 words.** Keep the big keyword line; drop the thin lead-in line and the cyan bottom line.
   "Ending Explained" goes into the title. Exception: when the kind of video is what people search, it may be the
   only words.
2. **No arrows.** One arrow or circle only for a small hidden detail.
3. **One subject, big and sharp, on a dark or one-colour background.** Never a blurry frame, a screenshot or a wall
   of logos.
4. **One letter style in one place, every time.** His yellow is fine: it is already his.
5. **The picture says the feeling, the title says the name.** His own face with a real feeling is one of the three
   versions, because nothing here shows whether it helps: his test will.

## 6. What the world-wide counts add (see youtube-facts.md)

- How busy: the middle wins. Too plain and too busy both lose (the one study with real experiments).
- Words up to about 6 are fine; "fewer is always better" is not shown. So 2-4 words is the Hindi channels' habit,
  and 5-6 is not a mistake when the idea needs them.
- A face helps a little, and only on bigger channels. For a small channel the film's known face does the work.
- A scene made by a model that the video does not contain is a risk: YouTube closed two channels of made-up
  trailers in December 2025, and removes misleading thumbnails in India first. A what-if picture only when the video
  is about that what-if.

## 7. Still unknown: his tests will answer

Write each result into [lessons.md](lessons.md) and change this file when three tests agree.
- Does his face help on his channel? (version 1 against version 2, every video)
- Does a trend help, and for how long? (version 3)
- 0 words, 2-4 words or 5-6?
- Hinglish in Latin letters against Hindi letters (nobody has tested it in public).
- The same template every time against a new idea every time.
