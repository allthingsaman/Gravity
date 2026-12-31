# Covers for vertical videos (Shorts and Reels)

Researched on 31 December 2026. Check the first table again every few months: the platforms change it without telling.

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

## What big Hindi channels do
Seen on the first 14 vertical videos of each of five channels, looked at as pictures. That shows habits, not what wins: the views were not in the list.
- **Gaming, talking to the camera:** about half have a designed cover, all in one form: the game's picture or the thing in the upper half,
  2 to 4 thick words in white and yellow in the middle, the host from the chest up in the lower half with a clear reaction. The rest are frames.
- **Gaming, cut from a stream:** no designed cover, a frame with the webcam above and the game below.
- **Gaming, only playing:** a title of 1 to 6 words on black above the picture, one word yellow.
- **Film, first channel:** always a sharp frame of the host with a lively face and one coloured light behind him; no words.
- **Film, second channel:** frames; the best ones show the film's still behind and the host in front.

## Three ways to a cover

| | When | How |
|---|---|---|
| **A: the thing, the words, the host** | gaming, news, "look at this" | `recipes/cover-thing-words-face.json`: an official picture of the game above, 2 to 4 words in two lines, the host's own photo below |
| **B: the still behind, the host in front** | film reviews and theories | `recipes/cover-still-and-face.json`: a real still fills the frame, the host in front, no words |
| **The best frame** | the clip's own picture is good already, or time is short | `python run.py cover <folder> --take 3`. An honest cover: half of the big channels use nothing else |

What was learned while making the first two:
- **The host from the uncut recording.** A finished clip is a narrow piece of the recording: his shoulders end at its edges, and a cut-out would end in the air.
  `cover <folder> --wide 9` takes the same moment from the recording.
- **A phone's picture is worked over already.** With the usual contrast the brightest parts of the face burned out. A cover's face is large: `contrast` 1.04,
  `face_crisp` 0.08, and `clarity` and `sharpness` 0.14 in the finish.
- **The thing must survive the 3:4 cut,** or the channel's page shows half a sign.
- **The words stand free of the hair.** Touching it, they look like a hat.
- For a game's character the usual rule holds: official pictures of how the game looks while it is played, never a frame of a stream.
