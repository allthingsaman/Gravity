'use strict';
/* The page to finish a thumbnail by hand. Every step goes to Gravity's builder and comes back as a picture; while the hand moves, a light copy of the piece
   and its outline go with it at once. */
const $ = id => document.getElementById(id), el = (tag, set = {}, ...kids) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(set)) k in e ? e[k] = v : e.setAttribute(k, v);
  e.append(...kids.filter(x => x !== null && x !== undefined));
  return e;
};
const pic = $('pic'), over = $('over'), g = over.getContext('2d'), RATIO = D.size[0] / D.size[1];
let pieces = [], chosen = null, under = null, drag = null, built = null, notes = [], saved = null, told = '', saving = false, info = {}, phone = null;
const svg = path => { const s = el('span'); s.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">${path}</svg>`; return s.firstChild; };
const SUN = '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/>';
const HALO = '<circle cx="12" cy="9" r="3.2"/><path d="M6.5 20v-1.5a5.5 5.5 0 0 1 11 0V20"/><path d="M5.2 13.6A8.3 8.3 0 1 1 18.8 13.6" stroke-dasharray="1.6 3"/>';
const of = id => pieces.find(p => p.id === id), now = () => of(chosen);

/* ---- talking with the builder: one step at a time, the newest of a movement wins */
const post = async (path, body = {}) => {
  const r = await fetch(path, {method: 'POST', headers: {'x-gravity': D.k, 'Content-Type': 'application/json'}, body: JSON.stringify({r: D.r, ...body})});
  if (!r.ok) throw new Error(await r.text());
  return r.json();
};
const LOST = 'Gravity\'s page is not running any more. Start it again: python run.py page';
let waiting = [], busy = false, later = 0;
function step(op) {
  const last = waiting[waiting.length - 1];
  if (last && op.hold && last.hold === op.hold && last.do === op.do) waiting[waiting.length - 1] = op; else waiting.push(op);
  told = '';
  pump();
}
async function pump() {
  if (busy) return;
  busy = true;
  clearTimeout(later);
  while (waiting.length) {
    const op = waiting.shift(), t = performance.now();
    let r;
    try { r = await post('/do', op); } catch (x) { told = LOST; waiting = []; break; }
    window.lastStep = performance.now() - t;
    await take(r, op);
  }
  busy = false;
  tell();
  later = setTimeout(look, drag ? 600 : 150);
}
async function take(r, op) {
  if (r.cannot) told = r.cannot;
  if (r.pieces) { pieces = r.pieces; info = r; }
  if (r.picture) { await put(r.picture); phoneIs(r.phone); }
  if (op && op.do === 'add') choose(pieces[pieces.length - 1].id, true);
  if (chosen && !of(chosen)) chosen = null;
  built = op;
  paint(); tools(); row();
}
async function look() {
  if (busy || drag) return;
  let r;
  try { r = await post('/look'); } catch (x) { return; }
  if (r.late || busy || drag || r.turn !== info.turn) return;
  if (r.cannot) { told = r.cannot; return tell(); }
  await put(r.picture); phoneIs(r.phone); notes = r.notes; cuts(r.cuts);
  window.looked = r.turn;
  paint(); tell();
}
const put = src => new Promise(done => { const i = new Image(); i.onload = i.onerror = () => { pic.src = src; pic.kept = i; done(); }; i.src = src; });

/* ---- drawing over the picture: the outline, the corners, the copy that follows the hand */
const line = (p, f) => { const w = over.clientWidth, h = over.clientHeight, s = new Path2D(); for (const c of p.lines || []) { c.forEach(([x, y], n) => { [x, y] = f(x, y); n ? s.lineTo(x * w, y * h) : s.moveTo(x * w, y * h); }); s.closePath(); } return s; };
const still = (x, y) => [x, y];
function ahead(p) {                       /* where the hand is, seen from the picture on the screen */
  if (!drag || drag.id !== p.id || !drag.op) return still;
  const a = drag.op, b = built && built.hold === a.hold ? built : {dx: 0, dy: 0, times: 1};
  if (a.do === 'move') return (x, y) => [x + a.dx - b.dx, y + a.dy - b.dy];
  const t = a.times / b.times, [px, py] = p.pivot;
  return (x, y) => [px + (x - px) * t, py + (y - py) * t];
}
let copy = null;                          /* the picture without what lies in front of the piece: its copy must not carry a second head or a second word along */
function alone(p, w, h) {
  if (copy && copy.of === pic.kept && copy.id === p.id) return copy.sheet;
  const c = document.createElement('canvas'), d = c.getContext('2d'), k = pic.kept.naturalWidth / w;
  c.width = pic.kept.naturalWidth; c.height = pic.kept.naturalHeight; d.drawImage(pic.kept, 0, 0); d.scale(k, k);
  d.globalCompositeOperation = 'destination-out'; d.lineWidth = 6; d.lineJoin = 'round';
  for (const q of pieces.slice(pieces.indexOf(p) + 1)) if (q.lines && !q.hidden) { const s = line(q, still); d.fill(s); d.stroke(s); }
  copy = {of: pic.kept, id: p.id, sheet: c};
  return c;
}
function paint() {
  const w = over.clientWidth, h = over.clientHeight, k = window.devicePixelRatio || 1;
  if (over.width !== Math.round(w * k) || over.height !== Math.round(h * k)) { over.width = Math.round(w * k); over.height = Math.round(h * k); }
  g.setTransform(k, 0, 0, k, 0, 0); g.clearRect(0, 0, w, h);
  const p = now(), u = under && under !== chosen ? of(under) : null;
  if (u && u.lines && !drag) edge(line(u, still), 1.5, 'rgba(255,255,255,.75)');
  if (!p || !p.lines || p.hidden) return;
  const f = ahead(p), s = line(p, f);
  if (f !== still && pic.kept) {
    const [x0, y0] = f(0, 0), [x1, y1] = f(1, 1);
    g.save(); g.clip(s); g.globalAlpha = .85; g.drawImage(alone(p, w, h), x0 * w, y0 * h, (x1 - x0) * w, (y1 - y0) * h); g.restore();
    for (const q of pieces.slice(pieces.indexOf(p) + 1)) if (q.lines && !q.hidden) { g.save(); g.clip(line(q, still)); g.drawImage(pic.kept, 0, 0, w, h); g.restore(); }      /* what is in front stays in front */
  }
  if (sliding) return;                     /* a slider is held: no frame over the edge, so the glow is seen */
  edge(s, 2, '#ffd21f');
  if (p.box) for (const [x, y] of corners(p).map(c => f(...c))) { g.fillStyle = '#ffd21f'; g.strokeStyle = '#17181a'; g.lineWidth = 2; g.beginPath(); g.rect(x * w - 6, y * h - 6, 12, 12); g.fill(); g.stroke(); }
}
const edge = (s, wide, colour) => { g.lineJoin = 'round'; g.strokeStyle = 'rgba(0,0,0,.55)'; g.lineWidth = wide + 2.5; g.stroke(s); g.strokeStyle = colour; g.lineWidth = wide; g.stroke(s); };
const corners = p => { const a = 7 / over.clientWidth, b = 7 / over.clientHeight, x = v => Math.min(1 - a, Math.max(a, v)), y = v => Math.min(1 - b, Math.max(b, v)), [l, t, r, d] = p.box; return p.kind === 'strip' ? [] : [[x(l), y(t)], [x(r), y(t)], [x(r), y(d)], [x(l), y(d)]]; };

/* ---- the mouse */
const at = e => { const b = over.getBoundingClientRect(); return [(e.clientX - b.left) / b.width, (e.clientY - b.top) / b.height]; };
const inside = (p, x, y) => (p.lines || []).some(c => { let on = false; for (let i = 0, j = c.length - 1; i < c.length; j = i++) if ((c[i][1] > y) !== (c[j][1] > y) && x < (c[j][0] - c[i][0]) * (y - c[i][1]) / (c[j][1] - c[i][1]) + c[i][0]) on = !on; return on; });
const front = (x, y) => [...pieces].reverse().find(p => !p.hidden && inside(p, x, y)) || pieces.find(p => p.kind === 'backdrop' && !p.hidden);
const corner = (x, y) => { const p = now(); return p && p.box && !p.hidden && corners(p).some(c => Math.hypot((c[0] - x) * over.clientWidth, (c[1] - y) * over.clientHeight) < 13); };
let holds = Date.now() % 1e6;
const fresh = () => 'h' + ++holds;
over.addEventListener('pointerdown', e => {
  if (e.button) return;
  over.setPointerCapture(e.pointerId);
  over.focus({preventScroll: true});
  const [x, y] = at(e), p = now();
  if (corner(x, y)) { drag = {id: p.id, how: 'size', x, y, hold: fresh(), from: far(p, x, y)}; return; }
  const t = front(x, y), mine = p && !p.hidden && inside(p, x, y);
  drag = {id: mine ? p.id : t && t.id, how: 'move', x, y, hold: fresh(), click: t ? t.id : null};
  if (!mine) choose(drag.click);
});
const far = (p, x, y) => Math.max(.03, Math.hypot((x - p.pivot[0]) * RATIO, y - p.pivot[1]));
over.addEventListener('pointermove', e => {
  const [x, y] = at(e);
  if (!drag) {
    const t = front(x, y), id = t && t.kind !== 'backdrop' ? t.id : null;
    over.style.cursor = corner(x, y) ? 'nwse-resize' : id ? 'move' : 'default';
    if (id !== under) { under = id; paint(); }
    return;
  }
  const p = of(drag.id);
  if (!p || !drag.op && Math.hypot((x - drag.x) * over.clientWidth, (y - drag.y) * over.clientHeight) < 4) return;
  if (p.kind === 'backdrop') return;
  drag.op = drag.how === 'size' ? {do: 'size', piece: p.id, times: far(p, x, y) / drag.from, hold: drag.hold} : {do: 'move', piece: p.id, dx: x - drag.x, dy: y - drag.y, hold: drag.hold};
  paint(); step(drag.op);
});
over.addEventListener('pointerup', () => {
  const d = drag;
  drag = null;
  if (d && !d.op && d.how === 'move') choose(d.click, true);
  paint();
  if (!busy) { clearTimeout(later); later = setTimeout(look, 150); }
});
over.addEventListener('pointercancel', () => { drag = null; paint(); });
over.addEventListener('pointerleave', () => { if (under) { under = null; paint(); } });

/* a burst of the wheel or of one key is one step for undo */
let burst = null;
function more(what, how) {
  const p = now();
  if (!p) return;
  if (!burst || burst.what !== what || burst.id !== p.id || performance.now() - burst.t > 700) burst = {what, id: p.id, hold: fresh(), dx: 0, dy: 0, times: 1};
  burst.t = performance.now();
  if (what === 'move') { burst.dx += how[0]; burst.dy += how[1]; step({do: 'move', piece: p.id, dx: burst.dx, dy: burst.dy, hold: burst.hold}); }
  else { burst.times = Math.min(40, Math.max(.03, burst.times * how)); step({do: 'size', piece: p.id, times: burst.times, hold: burst.hold}); }
}
over.addEventListener('wheel', e => { if (now() && now().kind !== 'backdrop' && !drag) { e.preventDefault(); more('size', Math.exp(-Math.max(-120, Math.min(120, e.deltaY)) * .0005)); } }, {passive: false});

/* ---- the keys */
const WAY = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]};
addEventListener('keydown', e => {
  const typing = e.target.matches('input[type=text]'), ctrl = e.ctrlKey || e.metaKey, k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
  if (ctrl && k === 's') { e.preventDefault(); return save(); }
  if (ctrl && (k === 'z' || k === 'y') && !e.altKey) { e.preventDefault(); burst = null; if (typing) e.target.blur(); return step({do: k === 'y' || e.shiftKey ? 'redo' : 'undo'}); }
  if (ctrl || e.altKey) return;
  if (k === 'Escape') { if (typing) return over.focus(); if (!$('keys').hidden) return help(); return choose(null); }
  if (typing) { if (k === 'Enter') over.focus(); return; }
  if (k === '?') return help();
  const p = now();
  if (!p) return;
  if (WAY[k]) { e.preventDefault(); const s = e.shiftKey ? .016 : .002; return more('move', [WAY[k][0] * s, WAY[k][1] * s * RATIO]); }
  if (k === '+' || k === '=') return more('size', 1.02);
  if (k === '-' || k === '_') return more('size', 1 / 1.02);
  if (e.repeat) return;
  if (k === 'm') step({do: 'mirror', piece: p.id});
  if (k === 'h') step({do: 'hide', piece: p.id});
  if (k === ']') step({do: 'order', piece: p.id, way: 1});
  if (k === '[') step({do: 'order', piece: p.id, way: -1});
  if (k === 'Enter' && p.kind === 'words' && e.target === over) { e.preventDefault(); write(); }
});

/* ---- choosing, and what can be done with the chosen piece */
function choose(id, typed = false) {
  chosen = id; burst = null; told = '';
  paint(); tools(true); row(); tell();
  if (typed && now() && now().kind === 'words') write();
}
const write = () => { const i = $('tools').querySelector('input[type=text]'); if (i) { i.focus(); i.setSelectionRange(i.value.length, i.value.length); } };
const rgb = c => `rgb(${c.join(',')})`;
let shown = '', sliding = false;
function tools(anew = false) {
  const p = now(), box = $('tools'), t = box.querySelector('input[type=text]');
  const key = p ? [p.id, p.kind, p.hidden, p.kind === 'words' ? JSON.stringify([p.words, p.colour]) : ''].join() : 'none' + info.first;
  if (!anew && key === shown) { for (const s of box.querySelectorAll('input[type=range]')) if (p && (told || document.activeElement !== s)) s.value = s.read(p); return; }
  shown = key;
  if (!p) {
    box.replaceChildren(el('span', {textContent: 'Click a piece to choose it.'}), info.first ? el('button', {type: 'button', className: 'back', textContent: 'Back to the first version', onclick: () => step({do: 'first'})}) : null || '');
    return;
  }
  if (p.kind === 'words') {
    const text = t && t.piece === p.id ? t : el('input', {type: 'text', maxLength: 80, value: p.text, spellcheck: false, autocomplete: 'off', oninput: e => step({do: 'text', piece: p.id, text: e.target.value, hold: 'text' + e.target.since})});
    if (text !== t) { text.piece = p.id; text.since = fresh(); text.setAttribute('aria-label', 'The words'); text.onblur = () => { text.since = fresh(); const q = of(text.piece); if (q) text.value = q.text; }; }
    else if (document.activeElement !== text) text.value = p.text;
    const line = p.words.map(([w, two], n) => el('button', {type: 'button', className: 'word', textContent: w, title: 'Give this word the second colour', style: two ? `border-bottom-color:${rgb(p.colour)}` : '', 'aria-pressed': two, onclick: () => step({do: 'colour', piece: p.id, word: n})}));
    const dots = p.words.some(w => w[1]) ? D.seconds.map(c => el('button', {type: 'button', className: 'dot', style: `background:${rgb(c)}`, 'aria-pressed': c.join() === p.colour.join(), 'aria-label': 'This colour', onclick: () => step({do: 'colour', piece: p.id, colour: c})})) : [];
    const keep = document.activeElement === text;
    if (keep) { [...box.children].forEach(c => c !== text && c.remove()); text.after(...line, ...dots); }
    else box.replaceChildren(text, ...line, ...dots);
    return;
  }
  if (p.hidden) return box.replaceChildren(el('b', {textContent: p.name}), el('span', {textContent: 'is hidden. H shows it again.'}));
  const slider = (min, max, read, op, back, title, name) => {
    const s = el('input', {type: 'range', min, max, step: 1, title, 'aria-label': name});
    let hold = fresh();
    const go = () => { sliding = true; paint(); step({...op(+s.value), piece: p.id, hold}); };
    const rest = () => { if (sliding) { sliding = false; paint(); } };
    s.read = read; s.value = read(p); s.oninput = go; s.onchange = () => { hold = fresh(); rest(); over.focus({preventScroll: true}); }; s.onblur = rest; s.ondblclick = () => { s.value = back; go(); rest(); };
    return s;
  };
  box.replaceChildren(el('b', {textContent: p.name}), svg(SUN), slider(-130, 130, q => Math.log2(q.light) * 100, v => ({do: 'light', times: 2 ** (v / 100)}), 0, 'Darker, lighter (double-click: as it was)', 'Darker or lighter'),
    ...(p.glow === undefined ? [] : [svg(HALO), slider(0, 150, q => q.glow * 100, v => ({do: 'glow', much: v / 100}), 0, 'A glow around it, for a graphic cover (double-click: none)', 'Glow')]));
}
function row() {
  const r = $('row'), left = r.scrollLeft;
  r.replaceChildren(...pieces.map(p => el('button', {type: 'button', textContent: p.name, className: p.hidden ? 'off' : '', 'aria-pressed': p.id === chosen, title: p.hidden ? 'Hidden' : '', onclick: () => { choose(p.id, true); if (p.kind !== 'words') over.focus({preventScroll: true}); }})),
    el('button', {type: 'button', textContent: 'T+', title: 'A new line of words', onclick: () => step({do: 'add'})}));
  r.scrollLeft = left;
}

/* ---- saving, and what is said below */
async function save() {
  if (saving) return;
  if (document.activeElement.matches('input[type=text]')) document.activeElement.blur();
  saving = true; saved = null; tell();
  while (busy || waiting.length) await new Promise(r => setTimeout(r, 60));
  try { saved = await post('/save'); } catch (x) { saved = {cannot: LOST}; }
  if (!saved.cannot) { info.changed = saved.changed; info.hand = true; saved.at = new Date().toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'}); }
  saving = false; tell();
}
function tell() {
  $('state').textContent = saving ? 'Saving at full size, about 20 seconds …' : info.changed ? 'Not saved yet (Ctrl+S)' : saved && saved.at ? 'Saved at ' + saved.at : info.hand ? 'Your version' : '';
  const out = told ? [el('p', {textContent: told})] : [];
  if (now() && now().covered) out.push(el('p', {textContent: `Nothing of "${now().name}" is seen: the others lie over it. The key ] brings it to the front.`}));
  if (saved && !saved.cannot && !info.changed) for (const [how, what] of saved.found) out.push(el('p', {className: how, textContent: what}));
  if (saved && saved.cannot) out.push(el('p', {className: 'stop', textContent: saved.cannot}));
  else if (saved && !info.changed) {
    out.push(el('p', {}, el('span', {className: 'good', textContent: 'Saved: '}), el('a', {href: '/saved.jpg?r=' + D.r + '&t=' + Date.now(), target: '_blank', textContent: saved.file}), ` (${saved.size.join(' x ')}). The first version is still there.`));
  }
  for (const n of notes) out.push(el('p', {textContent: n}));
  $('says').replaceChildren(...out);
}
addEventListener('beforeunload', e => { if (info.changed) e.preventDefault(); });

/* ---- beside it: as it is seen on a phone, among other channels */
function phoneIs(src) { if (src) { phone = src; document.querySelectorAll('.mine').forEach(i => i.src = src); } }
let cut = {};
function cuts(list) { if (list) list.forEach(([name, src]) => { cut[name] = src; const i = $('cut' + name); if (i) i.src = src; }); }
function beside(high) {
  const box = $('beside'), cols = D.tall ? 3 : innerWidth >= 1700 ? 2 : 1, rows = Math.max(1, Math.min(D.tall ? 3 : 4, Math.floor((high - 25) / (D.tall ? 219 : 186)))), n = Math.min(cols * rows, D.beside + 1);
  const key = cols + 'x' + rows;
  if (box.dataset.key === key) return;
  box.dataset.key = key; box.className = D.tall ? 'tall' : 'wide';
  const mine = D.tall ? 1 : Math.floor(n / 2) - (cols === 2 ? 1 : 0), all = [];
  for (let i = 0, o = 0; i < n; i++) all.push(el('img', i === mine ? {className: 'mine', src: phone || '', alt: 'Yours'} : {src: `/beside/${D.tall ? 'tall' : 'wide'}/${o++}.jpg`, alt: ''}));
  const grid = el('div', {className: 'grid', style: `grid-template-columns:repeat(${cols},max-content)`}, ...all);
  const parts = [el('div', {}, el('p', {textContent: D.real ? 'On a phone, among other channels' : D.tall ? 'On a phone (no designed covers of other channels here yet)' : 'On a phone (no other channels\' pictures here yet)'}), grid)];
  if (D.tall) parts.push(el('div', {className: 'cuts'}, ...[['3:4', 'Your page, 3:4', 173], ['4:5', 'A feed, 4:5', 163], ['1:1', 'Square', 130]].flatMap(([c, say, h]) => [el('p', {textContent: say}), el('img', {id: 'cut' + c, alt: say, src: cut[c] || 'data:,', style: `width:130px;height:${h}px`})])));
  box.replaceChildren(...parts);
}
function help() { const k = $('keys'); k.hidden = !k.hidden; $('beside').hidden = !k.hidden; $('help').setAttribute('aria-expanded', !k.hidden); }
$('help').onclick = help;

/* ---- the sizes: the picture as large as it can be, nothing over it */
function fit() {
  const high = innerHeight - 44 - 8, side = D.tall ? 492 + 18 + 130 : innerWidth >= 1700 ? 646 : 320;
  beside(high);
  document.querySelector('aside').style.width = side + 'px';
  const room = innerWidth - side - 32 - 20;
  const w = Math.floor(D.tall ? Math.max(200, Math.min(room - 220, high * RATIO)) : Math.max(420, Math.min(room, (high - 46 - 34 - 76) * RATIO)));
  $('stage').style.width = w + 'px'; $('stage').style.height = Math.round(w / RATIO) + 'px';
  $('left').style.width = (D.tall ? Math.min(room, w + 20 + 340) : w) + 'px';
  paint();
}
addEventListener('resize', fit);
document.body.classList.toggle('stands', D.tall);
$('tabs').replaceChildren(...D.tabs.map(([r, name]) => r === D.r ? el('b', {textContent: name}) : el('a', {href: '/?r=' + r, textContent: name})));
fit();
post('/show').then(async r => { await take(r); tell(); look(); }, () => { told = LOST; tell(); });
