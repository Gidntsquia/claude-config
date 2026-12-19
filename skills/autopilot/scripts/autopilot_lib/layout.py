"""A report screen as an HTML page, and how much fits on one phone screen."""

import html
import os
import re
import textwrap

from .captures import png_size
from .files import read_json
from .wording import flat

SCREEN_H = 844  # one phone screen, css px
SCREENS_MAX = 16
PIC_TOP = 8  # css px of the margin and rule over a screen's picture
MORE_H = 98  # css px of the sentence under a picture
PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{name} - {number} of {total}</title><style>
html,body{{margin:0;padding:0;width:390px;background:#fff;color:#111;
font:18px/1.35 system-ui,-apple-system,"Segoe UI",sans-serif}}
.bar{{background:#1f3a5f;color:#fff;font-weight:700;font-size:19px;padding:14px 16px}}
h1{{font-size:27px;line-height:1.2;margin:22px 16px 14px}}
p{{margin:0 16px 13px;overflow-wrap:anywhere}}
p.ans b{{color:#1f3a5f}}
.ok h1{{color:#0a6b2b}}.bad h1{{color:#b00020}}
.pic{{margin-top:6px;border-top:2px solid #1f3a5f;overflow:hidden}}
.pic img{{display:block;width:100%}}
.pic+p{{margin-top:10px}}
</style></head><body class="{cls}"><div class="bar">{name} - {number} of {total}</div><h1>{title}</h1>
{lines}
</body></html>
"""


# How tall PAGE draws a thing, in css px, never under what a browser gives it: the characters per row are fewer than
# fit, so a screen filled by these numbers is at most one phone screen. The report checks the picture that comes back.
def _rows(text, width):
    return max(1, len(textwrap.wrap(str(text), width)))


def banner_height(name):
    return 28 + 26 * _rows(f"{name} - {SCREENS_MAX} of {SCREENS_MAX}", 26)


def title_height(title):
    return 36 + 33 * _rows(title, 18)


def answer_height(answer):
    # its label is bold, so a row holds fewer characters than a line's
    return 13 + 25 * _rows(f"Answer: {answer}", 29)


def _line_height(line):
    return 13 + 25 * _rows(line, 32)


def page(name, number, total, screen):
    """the HTML of one screen (a report.Screen)"""
    body = [f'<p class="ans"><b>Answer:</b> {html.escape(screen.answer)}</p>']
    body += [f"<p>{html.escape(line)}</p>" for line in screen.lines]
    if screen.picture:  # the sentence saying the output goes on stands under the output
        source = html.escape(os.path.basename(screen.picture))
        style = f"height:{screen.picture_height:g}px"
        body.append(f'<div class="pic" style="{style}"><img src="../gallery/{source}" alt="output"></div>')
    body += [f"<p>{html.escape(line)}</p>" for line in screen.after]
    return PAGE.format(
        name=html.escape(name),
        number=number,
        total=total,
        cls=screen.look,
        title=html.escape(screen.title),
        lines="\n".join(body),
    )


def pages(title, lines, top):
    """[(title, lines)]: lines split into screens no taller than a phone screen (`top`: the height over the lines that
    every screen has), between lines; a line taller than a whole screen goes on, after a clause, on the next. Nothing
    is cut."""
    room = SCREEN_H - top - title_height(f"{title} (9)")
    screens, current, used = [], [], 0
    for line in map(flat, lines):
        while line:
            height = _line_height(line)
            if used + height <= room:
                current.append(line)
                used += height
                break
            free_rows = (room - used - 13) // 25
            if height > room and free_rows >= 3:
                head, line = _cut_line(line, free_rows)
                current.append(head)
            screens.append(current)
            current, used = [], 0
    if current or not screens:
        screens.append(current)
    return [(f"{title} ({number})" if number > 1 else title, page) for number, page in enumerate(screens, 1)]


def _cut_line(line, free_rows):
    """(what of a line stands on this screen, the rest for the next)"""
    words = line.split()
    fitting = len(" ".join(textwrap.wrap(line, 32)[:free_rows]).split()) - 1
    cut = _clause_end(words, max(1, fitting))
    return " ".join(words[:cut]), " ".join(["Continued:", *words[cut:]])


def _clause_end(words, room):
    """how many of the words to keep where `room` fit: up to the last sentence end, else the last semicolon or colon,
    else the last comma, in the second half of the room; else all that fit"""
    for marks in (".!?", ";:", ","):
        for number in range(min(room, len(words)), max(1, room // 2) - 1, -1):
            if words[number - 1][-1] in marks:
                return number
    return room


def fit(title, lines, room, more, top, tail=()):
    """pages() of lines then tail, held to `room` screens: the lines that do not fit become one line, more(count),
    above the tail"""
    found = pages(title, [*lines, *tail], top)
    keep = len(lines)
    while len(found) > room and keep > 0:
        keep -= 1
        found = pages(title, [*lines[:keep], more(len(lines) - keep), *tail], top)
    return found


def picture_fit(pictures, room):
    """(css px of the output's first picture to show, whether the output goes on below that) for a screen with
    `room` css px left. The capture tool measured where the output may end without slicing a line or a table row
    (<n>.cuts.json beside the picture); a capture without those numbers ends where the room does."""
    first = pictures[0]
    width, height = png_size(first)
    if not width:
        return room, False
    part = height * 390.0 / width
    measured = read_json(re.sub(r"(-p\d+)?\.png$", "", first) + ".cuts.json", {})
    total = measured.get("height", part)
    if len(pictures) == 1 and total <= room:
        return min(part, total), False
    free = min(room - MORE_H, part)
    return max((cut for cut in measured.get("cuts", []) if 0 < cut <= free), default=free), True
