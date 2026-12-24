"""What people in India are talking about this week, for the third thumbnail (the one that rides a trend).

It reads four public pages that answer without a login and writes one short list to read:
  1. news of the last 7 days about the video's own subject with the word "meme" (the most useful: the trend and the
     topic are one);
  2. the gaming videos trending in India on YouTube right now;
  3. the newest entries of a meme encyclopedia;
  4. the top searches in India in the last hours.
It sends only the subject you type (a film, a game), never your name or your channel. A list is not a choice: a trend
is used only when it passes knowledge/trends.md (one picture, known without its caption, fits the video's verdict,
seen in two places this week)."""
import datetime
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

AGENT = {'User-Agent': 'Mozilla/5.0 (compatible; trend-reader/0.1)', 'Accept-Language': 'en-IN,en;q=0.8'}
NEWS = 'https://news.google.com/rss/search?q={q}&hl=en-IN&gl=IN&ceid=IN:en'
GAMING = 'https://www.youtube.com/gaming/trending'
MEMES = 'https://knowyourmeme.com/memes.rss'
SEARCHES = 'https://trends.google.com/trending/rss?geo=IN'


def _get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=30).read()


def feed_items(xml, most=12):
    """The items of a news feed: title, day, and how many searches when the feed says so."""
    out = []
    for it in ET.fromstring(xml).iter('item'):
        title = ' '.join((it.findtext('title') or '').split())
        if not title:
            continue
        searches = next((c.text for c in it if c.tag.endswith('approx_traffic')), None)
        out.append({'title': title, 'day': (it.findtext('pubDate') or '')[5:16].strip(), 'searches': searches})
        if len(out) >= most:
            break
    return out


def gaming_titles(page, most=30):
    """The video titles inside YouTube's gaming page (it carries them as data in the page itself)."""
    seen, out = set(), []
    for t in re.findall(r'"title":\{"runs":\[\{"text":"((?:[^"\\]|\\.){8,140})"\}\],"accessibility"', page):
        t = t.replace('\\"', '"').replace('\\u0026', '&').replace('\\/', '/')
        if t not in seen:
            seen.add(t)
            out.append(t)
        if len(out) >= most:
            break
    return out


def _try(what, make):
    try:
        return make(), None
    except Exception as e:      # one page down must not lose the others
        return [], f'{what}: no answer today ({type(e).__name__})'


def find(subject=None, out=None, gaming=True):
    today = datetime.date.today().strftime('%d %b %Y')
    lines = [f'# Trends in India, read on {today}', '',
             'A list to choose from, not a choice. Before a trend goes on a thumbnail it must pass '
             'knowledge/trends.md, and be seen in two places this week (a web search confirms it).', '']
    notes = []
    if subject:
        q = urllib.parse.quote(f'{subject} meme when:7d')
        items, note = _try('News about the subject', lambda: feed_items(_get(NEWS.format(q=q)), 15))
        notes.append(note)
        lines += [f'## "{subject}" and memes in the news, last 7 days', '']
        lines += [f'- {i["day"]}: {i["title"]}' for i in items] or ['- nothing found: the subject has no meme this week']
        lines.append('')
    if gaming:
        items, note = _try('Gaming on YouTube', lambda: gaming_titles(_get(GAMING).decode('utf-8', 'ignore')))
        notes.append(note)
        lines += ['## Gaming videos trending on YouTube in India now', '']
        lines += [f'- {t}' for t in items] or ['- nothing read']
        lines.append('')
    items, note = _try('New memes', lambda: feed_items(_get(MEMES), 12))
    notes.append(note)
    lines += ['## New memes (worldwide; check that your viewers know it)', '']
    lines += [f'- {i["day"]}: {i["title"]}' for i in items] or ['- nothing read']
    lines.append('')
    items, note = _try('Top searches', lambda: feed_items(_get(SEARCHES), 10))
    notes.append(note)
    lines += ['## Top searches in India in the last hours (mostly news; rarely a picture)', '']
    lines += [f'- {i["title"]}' + (f' ({i["searches"]} searches)' if i['searches'] else '') for i in items] or ['- nothing read']
    lines.append('')
    notes = [n for n in notes if n]
    if notes:
        lines += ['## Not read today', ''] + [f'- {n}' for n in notes] + ['']
    text = '\n'.join(lines)
    if out:
        out = Path(out)
        if out.suffix.lower() != '.md':
            out = out / 'trends.md'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding='utf-8')
        print(f'The list is in {out}' + (f' ({len(notes)} of the pages gave no answer today)' if notes else ''))
    else:
        print(text)
    return text
