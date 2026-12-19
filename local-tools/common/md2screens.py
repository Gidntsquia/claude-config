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

import html
import json
import os
import pathlib
import re
import sys
from typing import NamedTuple

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from md2html import inline

# line_h: scripts outside this repo load this file and measure their screens with the same names
from phone_screen import SCREEN_H, ans_h, bar_h, line_h, pages, plain_rows, png_size, title_h  # noqa: F401

ID = re.compile(r"\b[bkcR][0-9]+\b")  # a builder, a kept build, a check or a requirement number
OPEN = re.compile(r"^(?:`|[\"“‘'*_(\[]*[A-Z0-9])")  # a sentence starts with a capital, a figure or a name in code
END = re.compile(r"[.!?][\"”’'`)\]*_]*$")  # and ends with a full stop, after which only quotes may close
ABBREVIATION = re.compile(r"\b(?:e\.g|i\.e|etc|vs|Mr|Ms|Dr|St|No)\.$")
HEADING = re.compile(r"^#{1,6} (.*)$")
ANSWER = re.compile(r"^\*\*Answer:\*\* (.+)$")
VERDICT = re.compile(r"^Verdict: \S")
CHECKBOX = re.compile(r"^- \[([ xX])\] (.*)$")
NUMBERED = re.compile(r"^([0-9]+)[.)] (.*)$")
BULLET = re.compile(r"^[-*+] (.*)$")
MIN_CARD_ROOM = 240  # css px under a card's Answer; less holds nothing worth a picture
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


class NotDrawn(Exception):
    """why there is no page, for the line `not screens: ...` or `not a card: ...`"""


class Screen(NamedTuple):
    title: str
    answer: str
    lines: list  # (class of its <p>, mark drawn before it, text)


def is_sentence(text):
    return bool(OPEN.match(text) and END.search(text))


def is_one_sentence(text):
    """a sentence with no second one after it (quoted words and abbreviations aside)"""
    bare = re.sub(r'"[^"]*"|“[^”]*”', '""', text)
    for match in re.finditer(r'[.!?]["”’)]*\s+["“‘(]*[A-Z]', bare):
        if not ABBREVIATION.search(bare[: match.start() + 1]):
            return False
    return is_sentence(text)


# ---- reading a file written as screens ---------------------------------------------------------------------------------


def label_and_title(heading, path):
    """what the banner says and the title of the first screen, of the file's first line without its #"""
    parts = [part.strip() for part in heading.split(" — ")]
    if len(parts) >= 3:
        return " ".join(parts[:2]), " — ".join(parts[2:])
    if len(parts) == 2:
        return parts[0], parts[1]
    return os.path.splitext(os.path.basename(path))[0], parts[0]


def split_at_answer(title, lines, may_skip):
    """(the answer, the lines under it); may_skip: lines for other agents may stand above it"""
    for number, line in enumerate(lines):
        answer = ANSWER.match(line)
        if answer and is_one_sentence(answer.group(1).strip()):
            return answer.group(1).strip(), lines[number + 1 :]
        if answer or (line.strip() and not may_skip):
            break
    raise NotDrawn(f'the "{title}" screen does not open with **Answer:** and one sentence')


def marked_line(line):
    """(class, mark, text) of a line with a mark of its own, else None"""
    checkbox, numbered, bullet = CHECKBOX.match(line), NUMBERED.match(line), BULLET.match(line)
    if checkbox:
        done = checkbox.group(1) != " "
        return "li ok" if done else "li bad", "✓" if done else "✗", checkbox.group(2).strip()
    if numbered:
        return "li", f"{numbered.group(1)}.", numbered.group(2).strip()
    if bullet:
        return "p", "", bullet.group(1).strip()
    return None


def screen_lines(lines):
    drawn, goes_on = [], False
    for line in lines:
        if not line.strip():
            goes_on = False
            continue
        marked = marked_line(line)
        if marked or not goes_on:
            drawn.append(marked or ("p", "", line.strip()))
        else:
            kind, mark, text = drawn[-1]
            drawn[-1] = kind, mark, f"{text} {line.strip()}"
        goes_on = True
    return drawn


def read_screens(title, lines):
    """the title's screen and one per heading"""
    sections = [(title, [])]
    for line in lines:
        heading = HEADING.match(line)
        if heading:
            sections.append((heading.group(1).strip(), []))
        else:
            sections[-1][1].append(line)
    screens = []
    for number, (name, section) in enumerate(sections):
        answer, rest = split_at_answer(name, section, may_skip=number == 0)
        screens.append(Screen(name, answer, screen_lines(rest)))
    return screens


def check_wording(screen):
    for _, _, text in screen.lines:
        if not is_sentence(text):
            raise NotDrawn(f'the "{screen.title}" screen has a line that is not a full sentence: "{text}"')
    for text in (screen.title, screen.answer, *(line[2] for line in screen.lines)):
        found = ID.search(text)
        if found:
            raise NotDrawn(f'the "{screen.title}" screen shows {found.group(0)} outside a comment')


def parse(path):
    """(the banner's label, the screens) of a file"""
    if not os.path.isfile(path):
        raise NotDrawn(f"{path} is not a file")
    with open(path, encoding="utf-8", errors="replace") as file:
        text = file.read().replace("\r", "")
    text = re.sub(r"^---\n.*?\n---\n", "", text, count=1, flags=re.S)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    lines = [line.rstrip() for line in text.lstrip("\n").split("\n")]
    while len(lines) > 1 and not lines[0]:
        lines.pop(0)
    if not re.match(r"^# \S", lines[0]):
        raise NotDrawn("the file does not start with a # title")
    label, title = label_and_title(lines[0][2:], path)
    if label.lower().startswith("eval") and not (len(lines) > 1 and VERDICT.match(lines[1])):
        raise NotDrawn("no Verdict: line under the title (other agents read it)")
    screens = read_screens(title, lines[1:])
    for screen in screens:
        check_wording(screen)
    return label, screens


# ---- drawing -----------------------------------------------------------------------------------------------------------


def section(label, place, title, answer, content):
    return (
        f'<section data-part><div class="bar">{html.escape(label, quote=False)} - {place}</div>'
        f"<h1>{html.escape(title, quote=False)}</h1>"
        f'<p class="ans"><b>Answer:</b> {inline(answer)}</p>{content}</section>'
    )


def page_of(label, sections):
    return PAGE.format(label=html.escape(label, quote=False), sections="\n".join(sections))


def line_html(kind, mark, text):
    if mark:
        return f'<p class="{kind}"><span class="mk">{html.escape(mark)}</span>{inline(text)}</p>'
    return f"<p>{inline(text)}</p>"


def render(label, screens):
    """(how many phone screens, the page)"""
    shown = []
    for screen in screens:
        for title, lines in pages(*screen, bar_h(label)):
            shown.append((title, screen.answer, "".join(line_html(*line) for line in lines)))
    sections = [section(label, f"{number} of {len(shown)}", *one) for number, one in enumerate(shown, 1)]
    return len(shown), page_of(label, sections)


# ---- one card ----------------------------------------------------------------------------------------------------------


class Picture(NamedTuple):
    """a picture and the size it is drawn at, in css px"""

    path: str
    width: float
    height: float


def check_card_text(label, title, answer):
    if not label.strip() or not title.strip():
        raise NotDrawn("the label and the title must not be empty")
    if not is_one_sentence(answer):
        raise NotDrawn(f'the Answer is not one full sentence: "{answer}"')
    for text in (title, answer):
        found = ID.search(text)
        if found:
            raise NotDrawn(f"the card shows {found.group(0)}, an id the reader cannot know")


def place_in_set(text):
    """ "2 of 5" for "2/5"; "" when the card stands alone"""
    if not text:
        return ""
    match = re.match(r"^([0-9]+)/([0-9]+)$", text)
    if not match or not 1 <= int(match.group(1)) <= int(match.group(2)):
        raise NotDrawn(f'the place in the set is "{text}", not K/N as in 2/5')
    return f"{match.group(1)} of {match.group(2)}"


def load_picture(path):
    """drawn at half its pixels (pictures are taken at 2x), never wider than the card"""
    width, height = png_size(path)
    if not width:
        raise NotDrawn(f"{path} is not a PNG picture")
    drawn_width = min(390.0, width / 2)
    return Picture(path, drawn_width, height * drawn_width / width)


def fit_one_picture(picture, room):
    """(the picture, the heights where it may be cut): a little too tall is drawn smaller, whole; much too tall goes on in
    further cards, which end on its rows of one colour"""
    if picture.height <= room:
        return picture, []
    if room / picture.height >= 0.6:
        return Picture(picture.path, picture.width * room / picture.height, room), []
    pixels_per_css = png_size(picture.path)[1] / picture.height
    return picture, sorted({round(row / pixels_per_css * 2) / 2 for row in plain_rows(picture.path)})


def split_height(total, room, cuts):
    """[(top, bottom)] of the parts of a content `total` tall, none taller than `room`, each ending at a cut if it can"""
    parts, top = [], 0.0
    while total - top > room:
        limit = top + room
        bottom = max((cut for cut in cuts if top + 40 < cut <= limit), default=limit)
        parts.append((top, bottom))
        top = bottom
    return [*parts, (top, total)]


def picture_html(picture):
    address = html.escape(pathlib.Path(os.path.realpath(picture.path)).as_uri())
    return f'<img src="{address}" style="width:{picture.width:g}px;height:{picture.height:g}px">'


def window_html(top, bottom, strip):
    """the stretch of the stacked pictures that one card shows"""
    return (
        f'<div class="win" style="height:{bottom - top:g}px">'
        f'<div class="strip" style="margin-top:{-top:g}px">{strip}</div></div>'
    )


def card(label, title, answer, place, cuts_file, paths):
    """the page of one card: banner, title, Answer, and the pictures as its content, in as many cards as it takes"""
    check_card_text(label, title, answer)
    place = place_in_set(place)
    room = SCREEN_H - bar_h(label) - title_h(f"{title} (9)") - ans_h(answer) - 8
    if room < (MIN_CARD_ROOM if paths else 0):
        raise NotDrawn("the title and the Answer leave no room for the content; shorten them")
    pictures, cuts = [load_picture(path) for path in paths], []
    if cuts_file:
        with open(cuts_file, encoding="utf-8") as file:
            cuts = json.load(file)["cuts"]
    elif len(pictures) == 1:
        pictures[0], cuts = fit_one_picture(pictures[0], room)
    strip = "".join(picture_html(picture) for picture in pictures)
    parts = split_height(sum(picture.height for picture in pictures), room, cuts)
    sections = []
    for number, (top, bottom) in enumerate(parts, 1):
        part_title = title if number == 1 else f"{title} ({number})"
        content = window_html(top, bottom, strip) if pictures else ""
        sections.append(section(label, place or f"{number} of {len(parts)}", part_title, answer, content))
    return page_of(label, sections)


def main(argv):
    for out in (sys.stdout, sys.stderr):  # Windows: cp1252 and CRLF otherwise
        out.reconfigure(encoding="utf-8", newline="\n")
    if argv[:1] == ["--card"]:
        if len(argv) < 6:
            print(
                'usage: md2screens.py --card <label> <title> <answer> <K/N or ""> <cuts.json or ""> [picture.png ...]',
                file=sys.stderr,
            )
            return 2
        try:
            sys.stdout.write(card(*argv[1:6], argv[6:]))
        except NotDrawn as why:
            print(f"not a card: {why}")
            return 1
        return 0
    check = argv[:1] == ["--check"]
    files = argv[1:] if check else argv
    if len(files) != 1:
        print("usage: md2screens.py [--check] <file.md>", file=sys.stderr)
        return 2
    try:
        count, page = render(*parse(files[0]))
    except NotDrawn as why:
        print(f"not screens: {why}")
        return 1
    if check:
        print(f"screens: {count}, each opening with its Answer")
    else:
        sys.stdout.write(page)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
