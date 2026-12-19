#!/usr/bin/env python3
"""A Markdown file written as screens (plans/EVAL.md, docs/report-style.md) -> one HTML page of phone screens in the look
of an unattended run's report: each screen a <section data-part> (phone-shot.sh starts a picture there) holding a banner
"<label> - k of n", the screen's title, its **Answer:** line and its sentences.
  md2screens.py <file.md>            the page on stdout
  md2screens.py --check <file.md>    "screens: <n>, each opening with its Answer"
  md2screens.py --card <label> <title> <answer> <K/N or ""> <cuts.json or ""> [picture.png ...]
                                     one card in the same look (phone-shot.sh's `card` kind): the pictures, stacked, are
                                     its content; content taller than the room under the Answer goes on in further cards
                                     with the same banner. K/N numbers the card inside a set; without it the cards of
                                     this call are numbered. ONE line `not a card: <why>`, exit 1, when it cannot be drawn.
A file not written as screens: ONE line `not screens: <why>` on stdout, exit 1, no page.

The file: `# <label> — <date> — <title>` (or `# <label> — <title>`, or `# <title>`), then lines for other agents that no
screen draws (an EVAL.md's `Verdict:` line, which must be the next line), then the title screen's `**Answer:** <one
sentence>`. Each `## <title>` starts a screen whose first line is its `**Answer:**`. Under an Answer every line is a full
sentence: a `- ` line, a `1. ` line (drawn with its number), a `- [x]` or `- [ ]` line (drawn with a tick or a cross) or a
plain line; a line that is not blank and has no mark of its own goes on the line above. HTML comments are not drawn, and
an id (b1, k2, c13, R4) outside them is refused. A screen too tall for a phone goes on in "<title> (2)", which opens with
the same Answer."""
import html, json, os, pathlib, re, struct, sys, textwrap, zlib

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from md2html import inline  # noqa: E402

SCREEN_H = 844                                         # one phone screen, css px
ID = re.compile(r'\b[bkcR][0-9]+\b')                   # a builder, a kept build, a check or a requirement number
OPEN = re.compile(r'^(?:`|["“‘\'*_(\[]*[A-Z0-9])')    # a sentence starts with a capital or a figure, or with a name in code
END = re.compile(r'[.!?]["”’\'`)\]*_]*$')              # and ends with a full stop, after which only quotes may close
ABBR = re.compile(r'\b(?:e\.g|i\.e|etc|vs|Mr|Ms|Dr|St|No)\.$')
PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{label}</title><style>
html,body{{margin:0;padding:0;width:390px;background:#fff;color:#111;
font:18px/1.35 system-ui,-apple-system,"Segoe UI",sans-serif}}
section{{padding-bottom:1px}}
.bar{{background:#1f3a5f;color:#fff;font-weight:700;font-size:19px;padding:14px 16px}}
h1{{font-size:27px;line-height:1.2;margin:22px 16px 14px;overflow-wrap:anywhere}}
p{{margin:0 16px 13px;overflow-wrap:anywhere}}
p.ans b{{color:#1f3a5f}}
p.li{{padding-left:28px;text-indent:-28px}}
.mk{{display:inline-block;width:28px;text-indent:0;font-weight:700}}
.ok .mk{{color:#0a6b2b}}.bad .mk{{color:#b00020}}
code{{font-size:16px}}
.win{{overflow:hidden}}.strip img{{display:block;margin:0 auto}}
</style></head><body>
{sections}
</body></html>
"""


def no(why):
    print(f"not screens: {why}")
    sys.exit(1)


# How tall the page draws a thing, in css px, never under what a browser gives it (the same numbers as the run report's
# screens in autopilot.py): the characters per row are fewer than fit, so a screen filled by them is at most one phone
# screen.
def rows(text, per):
    return max(1, len(textwrap.wrap(str(text), per)))


def bar_h(label):
    return 28 + 26 * rows(f"{label} - 99 of 99", 26)


def title_h(title):
    return 36 + 33 * rows(title, 18)


def ans_h(answer):
    return 13 + 25 * rows("Answer: " + answer, 29)


def line_h(kind, text):
    return 13 + 25 * rows(text, 32 if kind == "p" else 29)


def clause_cut(w, n):
    """how many of the words w to keep on a full screen of n free words: up to the last sentence end, else the last
    semicolon or colon, else the last comma, in the second half of the room; else n"""
    for marks in (".!?", ";:", ","):
        for i in range(min(n, len(w)), max(1, n // 2) - 1, -1):
            if w[i - 1][-1] in marks:
                return i
    return n


def pages(title, answer, lines, top):
    """a screen's lines as screens no taller than a phone: between lines, and a line taller than a whole screen goes on,
    after a clause, on the next as "Continued: ..." """
    room = SCREEN_H - top - title_h(title + " (9)") - ans_h(answer)
    out, cur, used = [], [], 0
    for kind, mark, text in lines:
        while text:
            h = line_h(kind, text)
            if used + h <= room:
                cur.append((kind, mark, text))
                used += h
                break
            free = (room - used - 13) // 25
            if h > room and free >= 3:
                w = text.split()
                cut = clause_cut(w, max(1, len(" ".join(textwrap.wrap(text, 29)[:free]).split()) - 1))
                cur.append((kind, mark, " ".join(w[:cut])))
                kind, mark, text = "p", "", " ".join(["Continued:"] + w[cut:])
            out.append(cur)
            cur, used = [], 0
    if cur or not out:
        out.append(cur)
    return [(title if i == 0 else f"{title} ({i + 1})", p) for i, p in enumerate(out)]


def sentence(text):
    return bool(OPEN.match(text) and END.search(text))


def one_sentence(text):
    """a sentence with no second one after it (quoted words and abbreviations aside)"""
    bare = re.sub(r'"[^"]*"|“[^”]*”', '""', text)
    for m in re.finditer(r'[.!?]["”’)]*\s+["“‘(]*[A-Z]', bare):
        if not ABBR.search(bare[:m.start() + 1]):
            return False
    return sentence(text)


def parse(path):
    """the screens of the file: [(title, answer, [(kind, mark, text), ...]), ...] and the banner's label"""
    text = open(path, encoding="utf-8", errors="replace").read().replace("\r", "")
    text = re.sub(r'^---\n.*?\n---\n', '', text, count=1, flags=re.S)
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    lines = [ln.rstrip() for ln in text.split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines or not re.match(r'^# \S', lines[0]):
        no("the file does not start with a # title")
    parts = [p.strip() for p in lines[0][2:].split(" — ")]
    if len(parts) >= 3:
        label, title = " ".join(parts[:2]), " — ".join(parts[2:])
    elif len(parts) == 2:
        label, title = parts
    else:
        label, title = os.path.splitext(os.path.basename(path))[0], parts[0]
    if label.lower().startswith("eval") and not (len(lines) > 1 and re.match(r'^Verdict: \S', lines[1])):
        no("no Verdict: line under the title (other agents read it)")
    screens, cur, head = [], None, True
    for ln in lines[1:] + ["## "]:   # the last heading only ends the last screen
        h = re.match(r'^#{1,6} (.*)$', ln)
        if h:
            if cur is not None:
                if cur[1] is None:
                    no(f'the "{cur[0]}" screen does not open with **Answer:** and one sentence')
                screens.append(cur)
            elif head:
                no(f'the "{title}" screen does not open with **Answer:** and one sentence')
            cur, head = [h.group(1).strip(), None, []], False
            continue
        if head:   # the title screen: lines for other agents until its Answer
            a = re.match(r'^\*\*Answer:\*\* (.+)$', ln)
            if a:
                cur, head = [title, a.group(1).strip(), []], False
            continue
        if cur[1] is None:   # a screen opens with its Answer: blank lines may come first, nothing else
            if not ln.strip():
                continue
            a = re.match(r'^\*\*Answer:\*\* (.+)$', ln)
            if not a or not one_sentence(a.group(1).strip()):
                no(f'the "{cur[0]}" screen does not open with **Answer:** and one sentence')
            cur[1] = a.group(1).strip()
            continue
        if not ln.strip():
            cur[2].append(None)   # a blank line ends the line above
            continue
        c = re.match(r'^- \[([ xX])\] (.*)$', ln)
        n = re.match(r'^([0-9]+)[.)] (.*)$', ln)
        b = re.match(r'^[-*+] (.*)$', ln)
        if c:
            cur[2].append(["li ok" if c.group(1) != " " else "li bad", "✓" if c.group(1) != " " else "✗", c.group(2).strip()])
        elif n:
            cur[2].append(["li", n.group(1) + ".", n.group(2).strip()])
        elif b:
            cur[2].append(["p", "", b.group(1).strip()])
        elif cur[2] and cur[2][-1] is not None:
            cur[2][-1][2] += " " + ln.strip()
        else:
            cur[2].append(["p", "", ln.strip()])
    out = []
    for t, a, ls in screens:
        if a is None:
            no(f'the "{t}" screen does not open with **Answer:** and one sentence')
        if not one_sentence(a):
            no(f'the "{t}" screen does not open with **Answer:** and one sentence')
        ls = [tuple(x) for x in ls if x is not None]
        for kind, mark, s in ls:
            if not sentence(s):
                no(f'the "{t}" screen has a line that is not a full sentence: "{s}"')
        for s in [t, a] + [x[2] for x in ls]:
            m = ID.search(s)
            if m:
                no(f'the "{t}" screen shows {m.group(0)} outside a comment')
        out.append((t, a, ls))
    return label, out


def render(label, screens):
    top = bar_h(label)
    shown = [(tt, a, ll) for t, a, ls in screens for tt, ll in pages(t, a, ls, top)]
    n, secs = len(shown), []
    for k, (t, a, ls) in enumerate(shown, 1):
        body = "".join(f'<p class="{kind}"><span class="mk">{html.escape(mark)}</span>{inline(s)}</p>' if mark
                       else f'<p>{inline(s)}</p>' for kind, mark, s in ls)
        secs.append(f'<section data-part><div class="bar">{html.escape(label, quote=False)} - {k} of {n}</div>'
                    f'<h1>{html.escape(t, quote=False)}</h1><p class="ans"><b>Answer:</b> {inline(a)}</p>{body}</section>')
    return n, PAGE.format(label=html.escape(label, quote=False), sections="\n".join(secs))


def no_card(why):
    print(f"not a card: {why}")
    sys.exit(1)


def png_size(path):
    with open(path, "rb") as f:
        b = f.read(26)
    if len(b) < 24 or b[:8] != b"\x89PNG\r\n\x1a\n":
        no_card(f"{path} is not a PNG picture")
    return struct.unpack(">II", b[16:24])


def plain_rows(path, limit=60_000_000):
    """the rows of a PNG (8-bit RGB or RGBA) that hold one colour only, where a card may end without cutting through
    anything; [] for a picture of another kind or one too large to read here"""
    b, i, idat, head = open(path, "rb").read(), 8, [], None
    while i + 8 <= len(b):
        n, t = struct.unpack(">I4s", b[i:i + 8])
        d = b[i + 8:i + 8 + n]
        i += 12 + n
        if t == b"IHDR":
            head = struct.unpack(">IIBBBBB", d[:13])
        elif t == b"IDAT":
            idat.append(d)
    if not head or head[2] != 8 or head[3] not in (2, 6) or head[6] != 0:
        return []
    w, h, bpp = head[0], head[1], {2: 3, 6: 4}[head[3]]
    stride = w * bpp
    if stride * h > limit:
        return []
    raw, prev, out = zlib.decompress(b"".join(idat)), bytearray(stride), []
    for r in range(h):
        f, row = raw[r * (stride + 1)], bytearray(raw[r * (stride + 1) + 1:(r + 1) * (stride + 1)])
        if f == 1:
            for k in range(bpp, stride):
                row[k] = (row[k] + row[k - bpp]) & 255
        elif f == 2:
            row = bytearray((x + y) & 255 for x, y in zip(row, prev))
        elif f == 3:
            for k in range(stride):
                row[k] = (row[k] + ((row[k - bpp] if k >= bpp else 0) + prev[k]) // 2) & 255
        elif f == 4:
            for k in range(stride):
                a, up, c = (row[k - bpp] if k >= bpp else 0), prev[k], (prev[k - bpp] if k >= bpp else 0)
                q = a + up - c
                qa, qb, qc = abs(q - a), abs(q - up), abs(q - c)
                row[k] = (row[k] + (a if qa <= qb and qa <= qc else up if qb <= qc else c)) & 255
        if row == row[:bpp] * w:
            out.append(r)
        prev = row
    return out


def card(label, title, answer, of, cuts_file, pics):
    """the page of one card: banner, title, Answer, and the pictures as its content, in as many cards as it takes"""
    if not label.strip() or not title.strip():
        no_card("the label and the title must not be empty")
    if not one_sentence(answer):
        no_card(f'the Answer is not one full sentence: "{answer}"')
    for s in (title, answer):
        m = ID.search(s)
        if m:
            no_card(f"the card shows {m.group(0)}, an id the reader cannot know")
    m = re.match(r'^([0-9]+)/([0-9]+)$', of or "")
    if of and not (m and 1 <= int(m.group(1)) <= int(m.group(2))):
        no_card(f'the place in the set is "{of}", not K/N as in 2/5')
    room = SCREEN_H - bar_h(label) - title_h(title + " (9)") - ans_h(answer) - 8
    if pics and room < 240:
        no_card("the title and the Answer leave no room for the content; shorten them")
    # each picture is drawn at half its pixels (they are taken at 2x), never wider than the card
    sizes = [png_size(p) for p in pics]
    widths = [min(390.0, w / 2) for w, h in sizes]
    heights = [h * dw / w for (w, h), dw in zip(sizes, widths)]
    cuts = []
    if cuts_file:
        try:
            cuts = [float(c) for c in json.load(open(cuts_file, encoding='utf-8')).get("cuts", [])]
        except (OSError, ValueError):
            cuts = []
    elif len(pics) == 1 and heights[0] > room:
        if room / heights[0] >= 0.6:      # a little too tall: drawn smaller, whole
            widths[0] *= room / heights[0]
            heights[0] = room
        else:                             # much too tall: it goes on in further cards, ending on rows of one colour
            per = sizes[0][1] / heights[0]
            cuts = sorted({round(r / per * 2) / 2 for r in plain_rows(pics[0])})
    total = sum(heights)
    parts, y = [], 0.0
    while total - y > room:
        lim = y + room
        c = max((c for c in cuts if y + 40 < c <= lim), default=lim)
        parts.append((y, c))
        y = c
    parts.append((y, total))
    strip = "".join(f'<img src="{html.escape(pathlib.Path(os.path.realpath(p)).as_uri())}" style="width:{dw:g}px;height:{h:g}px">'
                    for p, dw, h in zip(pics, widths, heights))
    n, secs = len(parts), []
    for k, (top, bottom) in enumerate(parts, 1):
        num = f"{m.group(1)} of {m.group(2)}" if m else f"{k} of {n}"
        t = title if k == 1 else f"{title} ({k})"
        win = (f'<div class="win" style="height:{bottom - top:g}px"><div class="strip" style="margin-top:{-top:g}px">{strip}</div></div>'
               if pics else "")
        secs.append(f'<section data-part><div class="bar">{html.escape(label, quote=False)} - {num}</div>'
                    f'<h1>{html.escape(t, quote=False)}</h1><p class="ans"><b>Answer:</b> {inline(answer)}</p>{win}</section>')
    return PAGE.format(label=html.escape(label, quote=False), sections="\n".join(secs))


def main(argv):
    for out in (sys.stdout, sys.stderr):   # Windows: cp1252 and CRLF otherwise
        out.reconfigure(encoding="utf-8", newline="\n")
    if argv[:1] == ["--card"]:
        if len(argv) < 6:
            print('usage: md2screens.py --card <label> <title> <answer> <K/N or ""> <cuts.json or ""> [picture.png ...]', file=sys.stderr)
            return 2
        sys.stdout.write(card(*argv[1:6], argv[6:]))
        return 0
    check = argv[:1] == ["--check"]
    args = argv[1:] if check else argv
    if len(args) != 1:
        print("usage: md2screens.py [--check] <file.md>", file=sys.stderr)
        return 2
    if not os.path.isfile(args[0]):
        no(f"{args[0]} is not a file")
    n, page = render(*parse(args[0]))
    if check:
        print(f"screens: {n}, each opening with its Answer")
    else:
        sys.stdout.write(page)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
