// Measured inside the page by phone-shot.mjs (Chromium) and phone-bidi.py (Firefox): how tall the content is and where a
// picture of it may end without slicing anything. One expression; its value is a JSON string
//   {"height": <css px>, "cuts": [<css px>, ...], "parts": [[<top>, <bottom>], ...]}
// cuts: the places just above a text line, a table row or a picture, where nothing is cut through; a heading stays with
// the line under it. parts: the page in pieces of at most one phone screen (844 css px), each ending at such a place;
// only where one thing is taller than a screen does a part end at the screen's edge.
(() => {
  const SCREEN = 844, sy = window.scrollY, doc = document.documentElement, body = document.body;
  if (!body) return JSON.stringify({ height: 1, cuts: [], parts: [[0, 1]] });
  const atoms = [];   // [top, bottom] of each thing that must stay whole
  let low = 0;
  // what a box with hidden overflow hides is not on the page: only the part of r inside every such box above it counts
  const shown = (el, r) => {
    let top = r.top, bottom = r.bottom;
    for (let p = el; p && p !== body && p !== doc; p = p.parentElement) {
      if (getComputedStyle(p).overflowY === 'visible') continue;
      const b = p.getBoundingClientRect();
      top = Math.max(top, b.top);
      bottom = Math.min(bottom, b.bottom);
    }
    return { top, bottom, width: r.width, height: bottom - top };
  };
  const add = (el, rect, pad) => {
    const r = shown(el, rect);
    if (r.width < 0.5 || r.height < 0.5) return;
    low = Math.max(low, r.bottom + sy);
    if (r.height <= SCREEN) atoms.push([r.top + sy + pad(r.height), r.bottom + sy - pad(r.height)]);
  };
  // a text line's box is a little taller than its ink and overlaps the next line's at a tight line height
  const text = (h) => Math.min(3, h * 0.2), box = () => 0.5;
  const walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT), range = document.createRange();
  for (let n; (n = walker.nextNode());) {
    if (!n.nodeValue.trim()) continue;
    range.selectNodeContents(n);
    for (const r of range.getClientRects()) add(n.parentElement, r, text);
  }
  for (const el of body.querySelectorAll('tr,img,svg,canvas,video,hr,input,button,select,textarea')) add(el.parentElement, el.getBoundingClientRect(), box);

  const merge = (list) => {
    const out = [];
    for (const a of list.slice().sort((x, y) => x[0] - y[0])) {
      const l = out[out.length - 1];
      if (l && a[0] <= l[1]) l[1] = Math.max(l[1], a[1]); else out.push([a[0], a[1]]);
    }
    return out;
  };
  // how far down something is painted without being text or a picture: a box with a background or a border
  let painted = 0;
  for (const el of body.querySelectorAll('*')) {
    const cs = getComputedStyle(el);
    const bg = cs.backgroundImage !== 'none' || !/^(transparent|rgba\(.*,\s*0\))$/.test(cs.backgroundColor);
    if (!bg && !(parseFloat(cs.borderBottomWidth) > 0)) continue;
    const r = shown(el, el.getBoundingClientRect());
    if (r.width >= 0.5 && r.height >= 0.5) painted = Math.max(painted, r.bottom + sy);
  }
  const loose = merge(atoms);
  const glue = [];
  for (const h of body.querySelectorAll('h1,h2,h3,h4,h5,h6')) {
    const r = h.getBoundingClientRect();
    if (r.height < 0.5) continue;
    const next = loose.find((b) => b[0] >= r.bottom + sy - 3);
    if (next && next[0] - (r.bottom + sy) < 80) glue.push([r.top + sy, next[0] + 1]);
  }
  const tight = merge(atoms.concat(glue));
  const cutsOf = (blocks) => {
    const out = [];
    for (let i = 1; i < blocks.length; i++) {
      const gap = blocks[i][0] - blocks[i - 1][1];
      out.push(Math.round((blocks[i][0] - Math.min(4, gap / 2)) * 2) / 2);
    }
    return out;
  };
  const cuts = cutsOf(tight), cutsLoose = cutsOf(loose);

  const boxH = Math.ceil(Math.max(doc.getBoundingClientRect().bottom + sy, body.getBoundingClientRect().bottom + sy, low, 1));
  const scroll = Math.max(doc.scrollHeight, body.scrollHeight, 1);
  // scrollHeight is never under the viewport's height; the boxes are
  const height = scroll > window.innerHeight ? scroll : Math.min(scroll, boxH);

  const inside = (y, blocks) => blocks.some((b) => b[0] - 4 < y && y < b[1] + 4);   // 4: a line's ink reaches past its trimmed box
  const last = (list, lo, hi) => list.reduce((best, c) => (c > lo && c <= hi && c > best ? c : best), 0);
  // a block marked data-part starts a part of its own (a report's screen pictures: each begins at the top of a picture)
  const marks = [...body.querySelectorAll('[data-part]')].map((el) => Math.round((el.getBoundingClientRect().top + sy) * 2) / 2)
    .filter((y) => y > 0 && y < height).sort((a, b) => a - b);
  const parts = [];
  let y0 = 0;
  for (;;) {
    const mark = marks.find((y) => y > y0);
    if (mark !== undefined && mark - y0 <= SCREEN) {
      if (loose.some((b) => b[1] > y0 && b[0] < mark)) parts.push([y0, mark]);   // nothing above the mark: no empty part
      y0 = mark;
      continue;
    }
    if (height - y0 <= SCREEN) break;
    const lim = y0 + SCREEN;
    let c = lim;
    if (inside(lim, tight)) c = last(cuts, y0 + 40, lim) || (inside(lim, loose) ? last(cutsLoose, y0 + 40, lim) : lim) || lim;
    parts.push([y0, c]);
    y0 = c;
  }
  // a tail with nothing in it (no text, no picture, nothing painted) is left out; a page of marked parts ends under its
  // last thing, not under the page's margin
  if (!parts.length || low > y0 + 1 || painted > y0 + 1 || !atoms.length) parts.push([y0, marks.length && low > y0 + 1 ? Math.min(height, Math.ceil(low)) : height]);
  return JSON.stringify({ height, cuts: cuts.filter((c) => c < height), parts });
})()
