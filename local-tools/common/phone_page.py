#!/usr/bin/env python3
"""The pages phone-shot.sh takes pictures of, written to stdout.
usage: phone_page.py md <file>
       phone_page.py text <file> [A-B]          with line numbers; A-B = only these lines
       phone_page.py tmux <session>             reads the pane's text on stdin, its colours kept
       phone_page.py set <label> <page.html> <png>...
                                                writes the page itself, for a browser at phone width; prints its title"""

import html
import os
import pathlib
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from ansi_html import COLOURS, ansi_html
from file_page import random_mark
from md2html import file_body

# two blues and a magenta are darker than on a terminal's own page
PHONE_COLOURS = [{4: "#36c", 5: "#a3a", 12: "#59f"}.get(number, colour) for number, colour in enumerate(COLOURS)]
STYLE = (
    "body{margin:12px;font:15px/1.45 system-ui,sans-serif;color:#111;background:#fff;word-wrap:break-word}"
    "pre{font:12px/1.35 ui-monospace,Menlo,monospace;white-space:pre-wrap;word-break:break-all;margin:0}"
    "pre.term{background:#111;color:#ddd;padding:8px;border-radius:6px}"
    "h1,h2,h3{line-height:1.2}img{max-width:100%}p.pic{margin:0 -12px}p.pic img{display:block;width:100%}"
    "table{border-collapse:collapse}h1{font-size:22px}h2{font-size:18px}h3{font-size:16px}"
    "table{width:100%;table-layout:auto;font-size:11px;line-height:1.3;overflow-wrap:anywhere}"
    "td,th{border:1px solid #bbb;padding:2px 4px;vertical-align:top}th{background:#eee;text-align:left}"
    "code{font:12px ui-monospace,Menlo,monospace;background:#f3f3f3;padding:0 3px}pre code{background:none;padding:0}"
    "pre.code{background:#f3f3f3;padding:6px;border-radius:4px}"
    "blockquote{margin:0 0 0 8px;padding-left:8px;border-left:3px solid #ccc;color:#444}"
    # phone-shot.sh --desktop: text as large as on a slide, a terminal over the whole window
    "@media(min-width:1000px){body{zoom:1.7;max-width:860px;margin:24px auto}"
    "body:has(>pre.term){max-width:none;margin:0;background:#111}pre.term{border-radius:0}}"
)
SET_STYLE = "body{margin:0;background:#888}img{display:block;width:390px;margin:12px auto;box-shadow:0 0 6px #333}"


class NotDrawn(Exception):
    """why there is no page"""


def page(title, body, head=""):
    return (
        '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        f"<title>{html.escape(title)}</title>{head}<style>{STYLE}</style></head><body>{body}</body></html>"
    )


def markdown_page(path):
    """the page is written to a scratch folder: a picture the file links by relative path is looked up beside the file"""
    folder = pathlib.Path(os.path.realpath(path)).parent.as_uri()
    return page(os.path.basename(path), file_body(path), f'<base href="{html.escape(folder)}/">')


def lines_of_range(numbered, wanted):
    """the lines A-B, or the one line A"""
    match = re.fullmatch(r"(\d+)(?:-(\d+))?", wanted)
    first, last = (int(match[1]), int(match[2] or match[1])) if match else (0, 0)
    if not 1 <= first <= last:
        raise NotDrawn(f"bad line range '{wanted}' (want A-B, 1 <= A <= B)")
    if first > len(numbered):
        raise NotDrawn(f"no line {first}: the file has {len(numbered)} lines")
    return numbered[first - 1 : last]


def text_page(path, lines=""):
    with open(path, encoding="utf-8", errors="replace", newline="") as file:
        text = file.read()
    numbered = [f"{number:4d}  {line}" for number, line in enumerate(text.removesuffix("\n").split("\n"), 1) if text]
    title = os.path.basename(path)
    if lines:
        title += f" lines {lines}"
        numbered = lines_of_range(numbered, lines)
    body = "".join(line + "\n" for line in numbered)
    return page(title, f"<pre>{html.escape(body)}</pre>")


def terminal_page(session, capture):
    text = ansi_html(capture, PHONE_COLOURS).rstrip("\n")
    return page(f"tmux {session}", f'<pre class="term">{text}</pre>')


def write_set_page(label, page_path, pictures):
    """pictures drawn for 390 px, at that width: text on them is the size it has on a phone. Returns the page's title."""
    title = f"{label} cs-{random_mark()}"
    folder = os.path.dirname(os.path.abspath(page_path))
    images = ""
    for number, picture in enumerate(pictures, 1):
        # a browser on another system (Windows Firefox under WSL) cannot follow this system's absolute paths
        address = html.escape(urllib.parse.quote(os.path.relpath(picture, folder)))
        images += f'<img src="{address}" alt="card {number} of {len(pictures)}">'
    with open(page_path, "w", encoding="utf-8") as file:
        file.write(
            f'<!doctype html><meta charset="utf-8"><title>{html.escape(title)}</title><style>{SET_STYLE}</style>{images}\n'
        )
    return title


def main():
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    kind, *arguments = sys.argv[1:] or [""]
    if kind == "md":
        sys.stdout.write(markdown_page(*arguments))
    elif kind == "text":
        try:
            sys.stdout.write(text_page(*arguments))
        except NotDrawn as why:
            print(why)
            return 1
    elif kind == "tmux":
        sys.stdout.write(terminal_page(*arguments, sys.stdin.buffer.read().decode("utf-8", errors="replace")))
    elif kind == "set":
        label, page_path, *pictures = arguments
        print(write_set_page(label, page_path, pictures))
    else:
        print(__doc__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
