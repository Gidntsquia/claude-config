#!/usr/bin/env python3
"""Minimal markdown -> HTML body (stdlib only): # headings, -/*/1. lists (nested by indent), | tables |, ``` fences,
> quotes, --- rules, paragraphs; inline **bold**, *em*, `code`, [text](url), ~~del~~. Enough for reports, notes, EVAL.md.
An HTML comment outside a code fence is not shown. A line `<!-- part -->` marks the block under it `data-part`: phone-shot
starts a new picture there (phone-cuts.js). A paragraph that is one picture is `<p class="pic">`, as wide as the page.
usage: md2html.py [file.md]     reads standard input without a file"""

import html
import re
import sys

HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
RULE = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")
UNDER_TABLE_HEAD = re.compile(r"^\s*\|?\s*:?-{2,}")
LIST_ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
PART = "\x00part"  # stands for a `<!-- part -->` line


def inline(text):
    """the HTML of one line's text"""
    finished = []

    def set_aside(markup):
        finished.append(markup)
        return f"\x01{len(finished) - 1}\x02"

    def put_back(text):
        return re.sub("\x01(\\d+)\x02", lambda match: finished[int(match.group(1))], text)

    def code(match):
        return set_aside(f"<code>{match.group(1)}</code>")

    def attribute(text):
        return put_back(text).replace('"', "&quot;")

    def image(match):
        return set_aside(f'<img alt="{attribute(match.group(1))}" src="{attribute(match.group(2))}">')

    def link(match):
        return set_aside(f'<a href="{attribute(match.group(2))}">') + match.group(1) + "</a>"

    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", code, text)  # emphasis and links inside code are plain text
    text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", image, text)  # and so is a `_` or `*` inside an address
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"<em>\1</em>", text)
    text = re.sub(r"(?<!\w)_(?!\s)(.+?)(?<!\s)_(?!\w)", r"<em>\1</em>", text)
    text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)
    return put_back(text)


# Each function below reads the block that starts at lines[i] and returns its HTML and the number of the line after it.


def fence(lines, i):
    end = i + 1
    while end < len(lines) and not lines[end].startswith("```"):
        end += 1
    code = html.escape("\n".join(lines[i + 1 : end]))
    return f'<pre class="code"><code>{code}</code></pre>', end + 1


def heading(lines, i):
    marks, text = HEADING.match(lines[i]).groups()
    level = len(marks)
    text = re.sub(r"(^|\s+)#*\s*$", "", text)  # a closing run of # belongs to the mark, the one in "C#" does not
    return f"<h{level}>{inline(text)}</h{level}>", i + 1


def rule(_lines, i):
    return "<hr>", i + 1


def is_table_row(line):
    return line.strip().startswith("|")


def table_row(line, tag):
    line = line.strip()
    line = line[1:] if line.startswith("|") else line
    line = line[:-1] if line.endswith("|") else line
    cells = [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", line)]
    return "<tr>" + "".join(f"<{tag}>{inline(cell)}</{tag}>" for cell in cells) + "</tr>"


def table(lines, i):
    end = i + 2
    while end < len(lines) and is_table_row(lines[end]):
        end += 1
    body = "".join(table_row(line, "td") for line in lines[i + 2 : end])
    return f"<table><thead>{table_row(lines[i], 'th')}</thead><tbody>{body}</tbody></table>", end


def quote(lines, i):
    end = i
    while end < len(lines) and lines[end].startswith(">"):
        end += 1
    return f"<blockquote>{render([line[1:].lstrip() for line in lines[i:end]])}</blockquote>", end


def goes_on(lines, i, indent):
    """whether lines[i] belongs to the list item above it, whose mark stands at `indent`"""
    line = lines[i]
    if not line.strip() or line == PART:
        return False
    return line.startswith(" " * (indent + 2)) or not (is_table_row(line) or block_at(lines, i))


def item_body(text, more):
    nested = next((i for i, line in enumerate(more) if LIST_ITEM.match(line)), len(more))
    return inline(" ".join([text, *(line.strip() for line in more[:nested])])) + render(more[nested:])


def list_block(lines, i):
    spaces, mark, _ = LIST_ITEM.match(lines[i]).groups()
    indent, tag, start = len(spaces), "ul", ""
    if mark[0].isdigit():
        tag = "ol"
        start = "" if int(mark[:-1]) == 1 else f' start="{int(mark[:-1])}"'
    items = []
    while i < len(lines):
        item = LIST_ITEM.match(lines[i])
        if not item or len(item.group(1)) < indent:
            break
        if len(item.group(1)) > indent:  # one space deeper: too little for goes_on
            nested, i = list_block(lines, i)
            items[-1] += nested
            continue
        end = i + 1
        while end < len(lines) and goes_on(lines, end, indent):
            end += 1
        items.append(item_body(item.group(3), lines[i + 1 : end]))
        i = end
    return f"<{tag}{start}>" + "".join(f"<li>{item}</li>" for item in items) + f"</{tag}>", i


def paragraph(lines, i):
    end = i + 1
    while end < len(lines) and lines[end].strip() and lines[end] != PART and not block_at(lines, end):
        end += 1
    text = inline(" ".join(line.strip() for line in lines[i:end]))
    one_picture = ' class="pic"' if re.fullmatch(r"<img [^>]*>", text) else ""
    return f"<p{one_picture}>{text}</p>", end


def block_at(lines, i):
    """the function that reads the block starting at lines[i]; None inside a paragraph"""
    line = lines[i]
    if line.startswith("```"):
        return fence
    if HEADING.match(line):
        return heading
    if RULE.match(line):
        return rule
    if is_table_row(line) and i + 1 < len(lines) and UNDER_TABLE_HEAD.match(lines[i + 1]):
        return table
    if line.startswith(">"):
        return quote
    if LIST_ITEM.match(line):
        return list_block
    return None


def render(lines):
    blocks, i, starts_part = [], 0, False
    while i < len(lines):
        if lines[i] == PART:
            starts_part = True
            i += 1
        elif not lines[i].strip():
            i += 1
        else:
            read = block_at(lines, i) or paragraph
            block, i = read(lines, i)
            if starts_part:
                block = re.sub(r"^(<\w+[^>]*?)>", r"\1 data-part>", block, count=1)
                starts_part = False
            blocks.append(block)
    return "\n".join(blocks)


def without_frontmatter(text):
    return re.sub(r"^---\n.*?\n---\n", "", text, count=1, flags=re.S)


def without_comments(text):
    """the text without its HTML comments, a `<!-- part -->` line turned into PART; code fences are left alone"""
    pieces = re.split(r"(?m)(^```.*?^```[^\n]*$)", text, flags=re.S)  # every second piece is a fence
    for number in range(0, len(pieces), 2):
        piece = re.sub(r"(?m)^[ \t]*<!--\s*part\s*-->[ \t]*$", PART, pieces[number])
        pieces[number] = re.sub(r"[ \t]*<!--.*?-->", "", piece, flags=re.S)
    return "".join(pieces)


def file_body(path):
    """the HTML of a markdown file, its frontmatter left out"""
    with open(path, encoding="utf-8", errors="replace") as file:
        text = file.read()
    return render(without_comments(without_frontmatter(text.replace("\r", ""))).split("\n"))


def main():
    sys.stdout.write(file_body(sys.argv[1] if len(sys.argv) > 1 else "/dev/stdin"))


if __name__ == "__main__":
    main()
