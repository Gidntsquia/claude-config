#!/usr/bin/env python3
"""Builds one self-contained HTML page of a file (file-page.sh runs this, with TZ set to US Eastern).
usage: file_page.py <folder for the page> <path> <A-B or "">

A .md file is rendered (md2html.py): relative links point at the source's folder, relative images up to 5 MB are embedded,
larger ones linked. Anything else, and a .md with a line range, is text with line numbers. Every page starts with the source's
path and the time it was changed. Prints `page: <html path>|<title>`; the title, `<file name> fp-<6 random characters>`, is
of this build only, so a window is found by it. Beside the page stands `<page>.src`: the source's path and the first line shown.
"""

import base64
import collections
import datetime
import html
import mimetypes
import os
import re
import secrets
import shutil
import string
import subprocess
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from md2html import file_body

MAX_BYTES = int(os.environ.get("FILE_PAGE_MAX_BYTES") or 2 * 1024 * 1024)
TAIL_LINES = int(os.environ.get("FILE_PAGE_TAIL") or 5000)
MAX_IMAGE_BYTES = 5 * 1024 * 1024
MARK_LETTERS = string.ascii_lowercase + string.digits
CSS = """
html{background:#fff}body{margin:0;color:#1b1b1b;font:17px/1.6 system-ui,"Segoe UI",sans-serif}
header{position:sticky;top:0;background:#f4f4f1;border-bottom:1px solid #d6d6d0;padding:7px 22px;font:13px/1.4 ui-monospace,Consolas,monospace;color:#444;overflow-wrap:anywhere}
header b{color:#111;font-weight:600}header .note{display:block;color:#8a4b00;font-weight:600}
main.md{max-width:46em;margin:0 auto;padding:18px 26px 60px}
h1,h2,h3,h4{line-height:1.25;margin:1.4em 0 .5em}h1{font-size:1.75em;border-bottom:1px solid #ddd;padding-bottom:.2em}h2{font-size:1.38em;border-bottom:1px solid #e6e6e6;padding-bottom:.15em}h3{font-size:1.15em}
p,ul,ol,table,pre,blockquote{margin:.7em 0}li{margin:.2em 0}img{max-width:100%}a{color:#0b57b0}
code{font:.88em ui-monospace,Consolas,monospace;background:#f0f0ec;padding:.1em .3em;border-radius:3px}
pre.code{background:#f5f5f2;border:1px solid #e2e2dc;border-radius:5px;padding:10px 12px;overflow-x:auto;line-height:1.45}pre.code code{background:none;padding:0}
table{border-collapse:collapse;display:block;overflow-x:auto}th,td{border:1px solid #c9c9c2;padding:5px 9px;vertical-align:top;text-align:left}th{background:#eeeeea}
blockquote{margin-left:0;padding:.1em 1em;border-left:4px solid #c9c9c2;color:#444}hr{border:0;border-top:1px solid #ccc;margin:1.5em 0}
pre.text{margin:0;padding:10px 0 50px;font:14px/1.45 ui-monospace,Consolas,"Cascadia Mono",monospace;white-space:pre-wrap;overflow-wrap:anywhere;tab-size:4}
pre.text .n{display:inline-block;padding:0 12px 0 14px;margin-right:12px;color:#8a8a84;background:#f4f4f1;border-right:1px solid #deded8;user-select:none}
"""


class NotBuilt(Exception):
    """why there is no page, for the `not built:` line"""


def check_source(path):
    if not os.path.exists(path):
        raise NotBuilt(f"no such file: {path}")
    if os.path.isdir(path):
        raise NotBuilt(f"a folder, not a file: {path}")
    if not os.path.isfile(path):
        raise NotBuilt(f"not a regular file: {path}")
    try:
        with open(path, "rb") as file:
            start = file.read(8192)
    except OSError as error:
        raise NotBuilt(f"cannot read {path} ({error.strerror})") from error
    if b"\0" in start:
        raise NotBuilt(f"binary file: {path}")


def line_range(text):
    """(A, B) of "A-B"; None for no range"""
    if not text:
        return None
    match = re.fullmatch(r"(\d+)-(\d+)", text)
    if not match or not 1 <= int(match.group(1)) <= int(match.group(2)):
        raise NotBuilt(f"bad line range '{text}' (want A-B, 1 <= A <= B)")
    return int(match.group(1)), int(match.group(2))


# ---- a markdown file ---------------------------------------------------------------------------------------------------


def random_mark():
    """ends a page's title, so that its window is found among others of the same name"""
    return "".join(secrets.choice(MARK_LETTERS) for _ in range(6))


def file_url(path):
    """a URL the user's Firefox can load: under WSL that is a Windows program, which needs the \\\\wsl.localhost\\... form"""
    if shutil.which("wslpath"):
        answer = subprocess.run(["wslpath", "-w", path], capture_output=True, text=True, check=False)
        windows_path = answer.stdout.strip()
        if windows_path:
            return "file:///" + urllib.parse.quote(windows_path.replace("\\", "/"), safe="/:")
    return "file://" + urllib.parse.quote(path)


def embedded(path):
    """an image file as a data: URL; None when it is missing, too large or unreadable"""
    try:
        if not os.path.isfile(path) or os.path.getsize(path) > MAX_IMAGE_BYTES:
            return None
        with open(path, "rb") as file:
            data = base64.b64encode(file.read()).decode()
    except OSError:
        return None
    return f"data:{mimetypes.guess_type(path)[0] or 'application/octet-stream'};base64,{data}"


def with_resolved_links(body, folder):
    """the page is not written beside its source, so a relative link or image is looked up from the source's folder"""

    def is_relative(url):
        return not re.match(r"(?i)[a-z][a-z0-9+.-]*:|//|#", url)

    def target(url):
        name, _, fragment = html.unescape(url).partition("#")
        path = os.path.join(folder, urllib.parse.unquote(name))  # an absolute name stays as it is
        return os.path.normpath(path), f"#{fragment}" if fragment else ""

    def image(match):
        before, url, after = match.groups()
        if is_relative(url):
            path, _ = target(url)
            url = embedded(path) or html.escape(file_url(path))
        return before + url + after

    def link(match):
        before, url, after = match.groups()
        if is_relative(url):
            path, fragment = target(url)
            url = html.escape(file_url(path) + fragment)
        return before + url + after

    body = re.sub(r'(<img alt="[^"]*" src=")([^"]+)(")', image, body)
    return re.sub(r'(<a href=")([^"]+)(")', link, body)


# ---- a file shown as text ----------------------------------------------------------------------------------------------


def lines_of_range(file, path, first, last):
    rows, number = [], 0
    for number, line in enumerate(file, 1):
        if number > last:
            break
        if number >= first:
            rows.append((number, line))
    if not rows:
        raise NotBuilt(f"{path} has {number} lines, none in {first}-{last}")
    return rows, f"lines {rows[0][0]}-{rows[-1][0]}"


def last_lines(file):
    rows = collections.deque(enumerate(file, 1), maxlen=TAIL_LINES)
    return rows, f"showing last {len(rows)} of {rows[-1][0]} lines"


def text_body(path, wanted, too_big):
    """the file's lines as HTML, and the note over them"""
    try:
        with open(path, encoding="utf-8", errors="replace", newline="") as file:
            if wanted:
                rows, note = lines_of_range(file, path, *wanted)
            elif too_big:
                rows, note = last_lines(file)
            else:
                rows, note = list(enumerate(file, 1)), ""
    except OSError as error:
        raise NotBuilt(f"cannot read {path} ({error.strerror})") from error
    width = len(str(rows[-1][0])) if rows else 1
    shown = "".join(
        f'<span class="n">{number:>{width}}</span>{html.escape(line.rstrip(chr(13) + chr(10)), quote=False)}\n'
        for number, line in rows
    )
    return f'<pre class="text">{shown}</pre>', note


# ---- the page ----------------------------------------------------------------------------------------------------------


def changed_at(seconds):
    time = datetime.datetime.fromtimestamp(seconds)
    return f"{time:%Y-%m-%d} {time.hour % 12 or 12}:{time:%M %p} ET"


def write_page(folder, path, first_line, title, page):
    name, token = title.rsplit(" fp-", 1)
    target = os.path.join(folder, f"{re.sub(r'[^A-Za-z0-9._-]', '_', name)}.fp-{token}.html")
    try:
        with open(target, "w", encoding="utf-8") as file:
            file.write(page)
        with open(f"{target}.src", "w", encoding="utf-8") as file:
            file.write(f"{path}\n{first_line}\n")
    except OSError as error:
        raise NotBuilt(f"cannot write {target} ({error.strerror})") from error
    return target


def build(folder, source, range_text):
    path = os.path.abspath(os.path.expanduser(source))
    check_source(path)
    wanted = line_range(range_text)
    status = os.stat(path)
    name = os.path.basename(path)
    too_big = status.st_size > MAX_BYTES
    if name.lower().endswith((".md", ".markdown")) and not wanted and not too_big:
        body = f'<main class="md">{with_resolved_links(file_body(path), os.path.dirname(path))}</main>'
        note = ""
    else:
        body, note = text_body(path, wanted, too_big)
    title = f"{name} fp-{random_mark()}"
    note_line = f'\n<span class="note">{note}</span>' if note else ""
    page = (
        f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>'
        f"<style>{CSS}</style></head><body>"
        f"<header><b>{html.escape(path)}</b> &middot; modified {changed_at(status.st_mtime)}{note_line}</header>\n"
        f"{body}</body></html>\n"
    )
    return f"page: {write_page(folder, path, wanted[0] if wanted else '', title, page)}|{title}"


def main():
    try:
        print(build(*sys.argv[1:4]))
    except NotBuilt as why:
        print(f"not built: {why}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
