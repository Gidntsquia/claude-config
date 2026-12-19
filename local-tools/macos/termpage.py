#!/usr/bin/env python3
"""A terminal item as a static page, in the look of file-page.sh's pages.
usage: termpage.py <title> <tmux session> <out.html>   reads `tmux capture-pane -e -p -S -` text on stdin, colours kept"""

import datetime
import html
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "common"))
from ansi_html import ansi_html

ESCAPE = re.compile(r"\x1b\[[0-9;:?]*[A-Za-z]")
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title><style>
html{{background:#16181d}}body{{margin:0;color:#1b1b1b;font:17px/1.6 system-ui,sans-serif}}
header{{position:sticky;top:0;background:#f4f4f1;border-bottom:1px solid #d6d6d0;padding:7px 22px;font:13px/1.4 ui-monospace,Menlo,monospace;color:#444;overflow-wrap:anywhere}}
header b{{color:#111;font-weight:600}}
pre.term{{margin:0;padding:12px 16px 50px;background:#16181d;color:#d8d8d2;font:14px/1.35 ui-monospace,Menlo,Consolas,monospace;white-space:pre;overflow-x:auto;tab-size:8}}
</style></head><body><header><b>terminal {session}</b> &middot; snapshot taken {taken} &middot; {count} lines</header>
<pre class="term">{text}</pre></body></html>
"""


def without_empty_end(lines):
    """the empty rows under the prompt are no part of what the terminal shows"""
    while lines and not ESCAPE.sub("", lines[-1]).strip():
        lines.pop()
    return lines


def main():
    if len(sys.argv) != 4:
        print("usage: termpage.py <title> <tmux session> <out.html> < capture", file=sys.stderr)
        return 2
    title, session, page_path = sys.argv[1:4]
    capture = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    lines = without_empty_end([line.rstrip() for line in capture.split("\n")])
    now = datetime.datetime.now()  # Eastern: win.sh sets TZ to it
    page = PAGE.format(
        title=html.escape(title),
        session=html.escape(session),
        taken=f"{now:%Y-%m-%d} {now.hour % 12 or 12}:{now:%M:%S %p} ET",
        count=len(lines),
        text=ansi_html("\n".join(lines)),
    )
    with open(page_path, "w", encoding="utf-8") as file:
        file.write(page)
    return 0


if __name__ == "__main__":
    sys.exit(main())
