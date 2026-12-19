// Measured inside the page by phone-shot.mjs (Chromium) and phone-bidi.py (Firefox): how tall the content is and where a
// picture of it may end without slicing anything. One expression; its value is a JSON string
//   {"height": <css px>, "cuts": [<css px>, ...], "parts": [[<top>, <bottom>], ...]}
// cuts: the places just above a text line, a table row or a picture, where nothing is cut through; a heading stays with
// the line under it. parts: the page in pieces of at most one phone screen (844 css px), each ending at such a place;
// only where one thing is taller than a screen does a part end at the screen's edge.
(() => {
  const SCREEN = 844;
  const doc = document.documentElement;
  const body = document.body;
  if (!body) return JSON.stringify({ height: 1, cuts: [], parts: [[0, 1]] });

  const visible = (rect) => rect.width >= 0.5 && rect.height >= 0.5;
  const round = (y) => Math.round(y * 2) / 2;
  const fromTop = (y) => y + window.scrollY;

  // what a box with hidden overflow hides is not on the page: only the part of rect inside every such box above it counts
  function shown(element, rect) {
    let { top, bottom } = rect;
    for (let box = element; box && box !== body && box !== doc; box = box.parentElement) {
      if (getComputedStyle(box).overflowY === 'visible') continue;
      const around = box.getBoundingClientRect();
      top = Math.max(top, around.top);
      bottom = Math.min(bottom, around.bottom);
    }
    return { top, bottom, width: rect.width, height: bottom - top };
  }

  // [[parent element, rect, how much to trim at its top and bottom]] of every text line, table row and picture
  function* wholeThings() {
    const walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT);
    const range = document.createRange();
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      if (!node.nodeValue.trim()) continue;
      range.selectNodeContents(node);
      // a text line's box is a little taller than its ink and overlaps the next line's at a tight line height
      for (const rect of range.getClientRects()) yield [node.parentElement, rect, (height) => Math.min(3, height * 0.2)];
    }
    for (const element of body.querySelectorAll('tr,img,svg,canvas,video,hr,input,button,select,textarea')) {
      yield [element.parentElement, element.getBoundingClientRect(), () => 0.5];
    }
  }

  // atoms: [top, bottom] of each thing that must stay whole; low: where the lowest of them ends
  function measureThings() {
    const atoms = [];
    let low = 0;
    for (const [parent, rect, trim] of wholeThings()) {
      const seen = shown(parent, rect);
      if (!visible(seen)) continue;
      low = Math.max(low, fromTop(seen.bottom));
      if (seen.height <= SCREEN) {
        atoms.push([fromTop(seen.top) + trim(seen.height), fromTop(seen.bottom) - trim(seen.height)]);
      }
    }
    return { atoms, low };
  }

  // how far down something is painted without being text or a picture: a box with a background or a border
  function lowestPaint() {
    let painted = 0;
    for (const element of body.querySelectorAll('*')) {
      const style = getComputedStyle(element);
      const clear = style.backgroundImage === 'none' && /^(transparent|rgba\(.*,\s*0\))$/.test(style.backgroundColor);
      if (clear && !(parseFloat(style.borderBottomWidth) > 0)) continue;
      const seen = shown(element, element.getBoundingClientRect());
      if (visible(seen)) painted = Math.max(painted, fromTop(seen.bottom));
    }
    return painted;
  }

  // overlapping stretches joined, from the top down
  function merge(stretches) {
    const blocks = [];
    for (const [top, bottom] of stretches.slice().sort((a, b) => a[0] - b[0])) {
      const last = blocks[blocks.length - 1];
      if (last && top <= last[1]) last[1] = Math.max(last[1], bottom);
      else blocks.push([top, bottom]);
    }
    return blocks;
  }

  // each heading with the line under it, as one stretch
  function headings(blocks) {
    const stretches = [];
    for (const heading of body.querySelectorAll('h1,h2,h3,h4,h5,h6')) {
      const rect = heading.getBoundingClientRect();
      if (rect.height < 0.5) continue;
      const bottom = fromTop(rect.bottom);
      const next = blocks.find((block) => block[0] >= bottom - 3);
      if (next && next[0] - bottom < 80) stretches.push([fromTop(rect.top), next[0] + 1]);
    }
    return stretches;
  }

  // the places between the blocks, close above the next one
  function cutsBetween(blocks) {
    return blocks.slice(1).map(([top], i) => round(top - Math.min(4, (top - blocks[i][1]) / 2)));
  }

  function pageHeight(low) {
    const scroll = Math.max(doc.scrollHeight, body.scrollHeight, 1);
    const boxes = [doc, body].map((element) => fromTop(element.getBoundingClientRect().bottom));
    // scrollHeight is never under the viewport's height; the boxes are
    return scroll > window.innerHeight ? scroll : Math.min(scroll, Math.ceil(Math.max(...boxes, low, 1)));
  }

  // tops of the blocks marked data-part, which start a part of their own (a report's screen pictures)
  function partMarks(height) {
    return [...body.querySelectorAll('[data-part]')]
      .map((element) => round(fromTop(element.getBoundingClientRect().top)))
      .filter((y) => y > 0 && y < height)
      .sort((a, b) => a - b);
  }

  // where a part that starts at `top` ends when the page goes on past a screen
  function endOfPart(top, tight, loose) {
    const limit = top + SCREEN;
    // 4: a line's ink reaches past its trimmed box
    const inside = (blocks) => blocks.some((block) => block[0] - 4 < limit && limit < block[1] + 4);
    const lastCut = (blocks) => Math.max(0, ...cutsBetween(blocks).filter((cut) => cut > top + 40 && cut <= limit));
    if (!inside(tight)) return limit;
    return lastCut(tight) || (inside(loose) && lastCut(loose)) || limit;
  }

  const { atoms, low } = measureThings();
  const painted = lowestPaint();
  const loose = merge(atoms);
  const tight = merge(atoms.concat(headings(loose)));
  const height = pageHeight(low);
  const marks = partMarks(height);

  const parts = [];
  let top = 0;
  for (;;) {
    const mark = marks.find((y) => y > top);
    if (mark !== undefined && mark - top <= SCREEN) {
      const empty = !loose.some((block) => block[1] > top && block[0] < mark);
      if (!empty) parts.push([top, mark]);
      top = mark;
    } else if (height - top <= SCREEN) {
      break;
    } else {
      const end = endOfPart(top, tight, loose);
      parts.push([top, end]);
      top = end;
    }
  }
  // a tail with nothing in it (no text, no picture, nothing painted) is left out; a page of marked parts ends under its
  // last thing, not under the page's margin
  if (!parts.length || low > top + 1 || painted > top + 1 || !atoms.length) {
    parts.push([top, marks.length && low > top + 1 ? Math.min(height, Math.ceil(low)) : height]);
  }
  return JSON.stringify({ height, cuts: cutsBetween(tight).filter((cut) => cut < height), parts });
})()
