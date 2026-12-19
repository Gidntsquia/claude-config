"""A report screen as an HTML page, and how much fits on one phone screen."""

import html
import os
import re
import sys

from .files import read_json
from .settings import LOCAL_TOOLS
from .wording import flat

sys.path.append(LOCAL_TOOLS)
import phone_screen  # noqa: E402 - one module for the two tools that draw such screens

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


def pages(title, answer, lines, top):
    """[(title, lines)]: the lines split into screens no taller than a phone screen (`top`: the banner's height)"""
    plain = [("p", "", flat(line)) for line in lines]
    return [(heading, [text for _, _, text in shown]) for heading, shown in phone_screen.pages(title, answer, plain, top)]


def fit(title, answer, lines, room, more, top, tail=()):
    """pages() of lines then tail, held to `room` screens: the lines that do not fit become one line, more(count),
    above the tail"""
    found = pages(title, answer, [*lines, *tail], top)
    keep = len(lines)
    while len(found) > room and keep > 0:
        keep -= 1
        found = pages(title, answer, [*lines[:keep], more(len(lines) - keep), *tail], top)
    return found


def picture_fit(pictures, room):
    """(css px of the output's first picture to show, whether the output goes on below that) for a screen with
    `room` css px left. The capture tool measured where the output may end without slicing a line or a table row
    (<n>.cuts.json beside the picture); a capture without those numbers ends where the room does."""
    first = pictures[0]
    width, height = phone_screen.png_size(first)
    if not width:
        return room, False
    part = height * 390.0 / width
    measured = read_json(re.sub(r"(-p\d+)?\.png$", "", first) + ".cuts.json", {})
    total = measured.get("height", part)
    if len(pictures) == 1 and total <= room:
        return min(part, total), False
    free = min(room - MORE_H, part)
    return max((cut for cut in measured.get("cuts", []) if 0 < cut <= free), default=free), True
