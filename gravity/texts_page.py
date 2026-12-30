"""Fills texts_page.html: the page the owner copies the titles, the description and the tags from. One file, no internet, opened by
a double click. Everything from the texts is escaped, and the buttons copy what stands on the page."""
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

TEMPLATE = Path(__file__).with_name('texts_page.html')


def _copy(target, what):
    return f'<button type="button" data-copy="{target}" aria-label="Copy {what}">Copy</button>'


def _pair(p):
    k, many = p['letter'], p['thumbnail'].replace('-', ' ')
    seen = (f'<img src="{escape(quote(p["picture"].name))}" alt="Thumbnail {k}">' if p['picture'] else '<div class="none">Thumbnail: not made yet</div>')
    said = ''.join(f'<p class="said">In the video at {x["time"]}: &ldquo;{escape(x["text"])}&rdquo;</p>' for x in p['said'])
    return (f'<article class="pair"><div class="seen">{seen}</div><div><p class="which"><b>{k}</b> {escape(many)}</p>'
            f'<h2 id="title-{k}">{escape(p["title"])}</h2><p class="row">{_copy(f"title-{k}", f"title {k}")}<span>{len(p["title"])} letters</span></p>{said}</div></article>')


def _block(name, key, text, note=''):
    if not text and not note:
        return ''
    return (f'<section><div class="head"><h3>{name}</h3>{_copy(key, name.lower()) if text else ""}</div>'
            + (f'<div class="text" id="{key}">{escape(text)}</div>' if text else '') + (f'<p class="note">{escape(note)}</p>' if note else '') + '</section>')


def _how(letters):
    """How to run YouTube's own test: the pairs, or only the thumbnails when there is one title."""
    many = len(letters) > 1
    steps = ['On a computer, open YouTube Studio and click your video.',
             'At the thumbnail choose &ldquo;Test &amp; compare&rdquo;, then &ldquo;' + ('Title and thumbnail' if many else 'Thumbnail only') + '&rdquo;.',
             (f'Put {", ".join(f"{k} with {k}" for k in letters)}.' if many else 'Put your three thumbnails in.') + ' The first one stays when there is no winner.',
             'Don\'t change the title or the thumbnail while the test runs: that stops it.']
    name = {2: 'both', 3: 'all three'}.get(len(letters), 'them all') if many else 'the thumbnails'
    return f'<section><h3>How to test {name}</h3><ol>' + ''.join(f'<li>{s}</li>' for s in steps) + '</ol></section>'


def html(pairs, description, note, tags, facebook, looks):
    look = ''.join(f'<li><b>{escape(x["about"])}:</b> {escape(x["what"])}' + (f' ({escape(x["value"])})' if x['value'] else '') + '</li>' for x in looks)
    parts = {'name': escape(pairs[0]['title']), 'pairs': ''.join(_pair(p) for p in pairs),
             'description': _block('Description', 'description', description, note), 'tags': _block('Tags', 'tags', ', '.join(tags)),
             'facebook': _block('Facebook', 'facebook', facebook),
             'look': f'<section class="look"><h3>Have a look at</h3><ul>{look}</ul></section>' if look else '', 'how': _how([p['letter'] for p in pairs])}
    return re.sub(r'\{\{(\w+)\}\}', lambda m: parts[m.group(1)], TEMPLATE.read_text(encoding='utf-8'))


def write(path, *what):
    Path(path).write_text(html(*what), encoding='utf-8')
