# Covers for vertical videos (Shorts and Reels)

Researched on 31 December 2026, the designed covers counted on 1 January 2027. Check the first table again every few months: the platforms change it without telling.

> **On hold (1 January 2027): the counted covers below are no model.** The owner looked at them: most look made by a picture model. What was counted from them (where
> the words stand, how large the face is, the glow) says what such covers do, not what makes people click. Don't copy it and don't put these covers beside a new one.
> New examples come from him; then this page is written again.

## Honest first
**There is no measured proof that a cover changes how often a Short or a Reel is watched.** Most views come from the feed, where the video simply
starts and no cover is shown. A cover helps where people choose: on the channel's page, in a search, in the grid of a profile. It makes the
page look like one hand made it. So: a good cover costs little and does no harm; never promise views from it, and never hold a
clip back because its cover is not ready.

No platform lets you test two covers against each other. So there is **one cover for a clip, not three.**

## What each platform takes

| | YouTube Shorts | Instagram Reels | Facebook Reels |
|---|---|---|---|
| Your own picture | yes: in YouTube Studio, on the phone, and from a program once the video is processed | with a program only from a public link; in the usual way a frame of the video | yes |
| Size | 9:16, 2160 x 3840 advised, JPG or PNG | 9:16, JPEG, 8 MB | 10 MB |
| Where it is seen | home, search, the channel's page; not in the feed you swipe | the profile's grid (3:4), some feeds cut to 4:5 or a square | the sources do not agree |
| Two versions as a test | no | no | no |

Sources: [YouTube's help](https://support.google.com/youtube/answer/72431), [YouTube for programs](https://developers.google.com/youtube/v3/revision_history),
[Instagram for programs](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media),
[Facebook for programs](https://developers.facebook.com/docs/graph-api/reference/video/thumbnails/).

**With PostKaro:** at the clip, "Upload image" and the cover's JPG. YouTube and Facebook get the picture. **Instagram gets only a frame of the video:**
choose the frame there with "Use this frame"; the best frames are on the sheet `frames.jpg`, with their second.

## The part that is always seen
A cover is cut in the middle, and each place cuts it differently. On a picture of 1080 x 1920:

| Cut | Where | Keeps |
|---|---|---|
| 3:4 | the grid of a profile, a channel's page | y 240 to 1680 |
| 4:5 | some feeds | y 285 to 1635 |
| 1:1 | a square | y 420 to 1500 |

**So the face and the words sit between y 420 and 1500** (as parts of the height: 0.22 to 0.78). What is above and below may be beautiful, but
nothing may depend on it. These numbers are worked out, not published: the safe areas platforms do publish are for adverts while they
play. There is no length in the corner, so that rule does not hold here.

## What designed covers look like
**Counted on 99 covers that somebody made** (1 January 2027): 46 for games, 53 for films and entertainment, from 20 channels and search pages, nearly all
Indian. They were picked by eye out of about 2,800 covers of Shorts. The rest are frames the platform took from the clip, some with a caption on them, and a
frame says nothing about covers. That shows habits, not what wins: nobody has measured that.

| | Games (46) | Films (53) |
|---|---|---|
| The large words stand | in the top third 23, the middle 13, the bottom 8; none 2 | **in the middle 30**, the top 16, the bottom 7 |
| How many words in them | 3 in the middle of the list (half have 3 to 5) | 4 in the middle of the list (half have 2 to 7); 8 have a whole sentence of 10 to 16 |
| All words on the cover | up to 4: 26 covers, more than 8: 12 | up to 4: 21, more than 8: 18 |
| The largest letters | 8.5 % of the height (15 % of the width) | 8 % of the height |
| White and yellow together | 31 | 29 |
| The largest face | 27 % of the width, its middle at 53 % of the height | 29 % of the width, its middle at 27 % |
| The ground | a picture of the game or a place 35, black or nearly 7, one colour 4 | **two pictures with the words between them 25**, one picture 17, one colour 10, black 1 |
| Around the figure | a coloured light 7, a pale line 13, light of the scene from behind 8, nothing 18 | a coloured light 1, a pale line 1, light of the scene from behind 25, nothing 26 |
| Letters | English 36, Hindi in English letters 5, Hindi letters 3 | English 20, Hindi in English letters 14, Hindi letters 19 |

What that says, and what it does not:
- **Few makers stand behind these numbers.** 38 of the 46 covers for games come from four channels, 36 of the 53 for films from four others. 16 of the 23 games with the words on
  top are from two channels; so are 17 of the 25 films with two pictures and a band. Read the lines below as "this is done", not as "everybody does it".
- **Games: the words above, the host or the character below, a strong face.** His face sits lower than on a film's cover, because the words have the top.
- **Films: a picture above, the words as a band in the middle, a second picture below.** Or one large face with the title under it.
- **Few words are the habit, not a law.** 64 of the 97 covers with words have 1 to 4. The ones with a sentence look full at phone size.
- **A glow is a choice, not the rule.** 22 of 99 have a light or a line around the figure, 20 of them for games, and most of those come from two channels. So: take it when
  one figure stands on a plain or dark ground and would sink into it. Films do it with the scene's own light from behind instead.
- **Most of them ignore the cuts:** only 41 of 97 keep their words between 0.22 and 0.78 of the height; 39 begin above it. Ours stay inside, so nothing is cut anywhere.
- **The face is smaller than our mark:** 32 of 83 measured faces have 30 % of the width or more. We keep the mark; it is what reads at 160 dots.
- **Most channels make no cover at all.** Of the 8 newest Shorts of about 100 large channels, most of them Hindi, nearly every picture was a frame. A designed cover stands out there already.
- Many of these covers are drawn or redrawn by a picture model. We take the layout from them, never that look: real people and characters stay real pictures.

Collect more: `python run.py channel "<link to a Shorts page>" <folder>`, look at the sheets, then `python run.py channel <folder> --designed 2 5 6`: only those stand beside yours in `check` and on the page.

## Three ways to a cover

| | When | How |
|---|---|---|
| **A: the thing, the words, the host** | gaming, news, "look at this" | `recipes/cover-thing-words-face.json`: an official picture of the game above, 2 to 4 words in two lines, the host's own photo below |
| **B: the still behind, the host in front** | film reviews and theories | `recipes/cover-still-and-face.json`: a real still fills the frame, the host in front, no words |
| **C: the graphic cover** | one character is the whole story: a villain, a surprise guest, "who is that?" | `recipes/cover-glow-figure.json` (the figure above, the words on his chest) or `recipes/cover-glow-words-above.json` (the words above, the figure below): an official picture, cut out, on one colour with rays, with a soft glow |

**The best frame** (`python run.py cover <folder> --take 3`) is the way out when time is short or the clip's own picture is strong already. It is no designed cover. An older version of
this page called it "half of the big channels use nothing else": that was counted on frames nobody had chosen, and it is taken back.

What was learned while making the first two:
- **The host from the uncut recording.** A finished clip is a narrow piece of the recording: his shoulders end at its edges, and a cut-out would end in the air.
  `cover <folder> --wide 9` takes the same moment from the recording.
- **A phone's picture is worked over already.** With the usual contrast the brightest parts of the face burned out. A cover's face is large: `contrast` 1.04,
  `face_crisp` 0.08, and `clarity` and `sharpness` 0.14 in the finish.
- **The thing must survive the 3:4 cut,** or the channel's page shows half a sign.
- **The words stand free of the hair.** Touching it, they look like a hat.
- For a game's character the usual rule holds: official pictures of how the game looks while it is played, never a frame of a stream.
